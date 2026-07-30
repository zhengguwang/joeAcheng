---
name: "skill-discovery"
description: "运行时动态发现 Skill。当静态路由（skills-router）未命中或置信度低于阈值时，扫描技能仓库返回最匹配的 Skill。支持精确触发词匹配、语义相似度排序、自动更新注册索引。"
trigger_words:
  - "找 Skill"
  - "有没有关于"
  - "动态发现"
  - "搜索 Skill"
  - "skill 发现"
  - "哪个 Skill 可以"
version: "1.0.0"
agent_created: true
update_date: "2026-06-18"
data_source: "自研运行时 SKill 发现引擎"
last_verified: "2026-06-18"
---

# skill-discovery

运行时动态发现并加载 Skill。

## 核心能力

| 能力 | 说明 |
|------|------|
| 静态索引查询 | 读取 `SKILL_REGISTRY.json`，毫秒级返回匹配结果 |
| 磁盘热扫描 | 当索引过期（>1天）时，重新扫描 `~/.workbuddy/skills/` 下所有 SKILL.md |
| 多维匹配 | trigger_words 精确匹配 > description 语义相似度 > name 模糊匹配 |
| 自动注册 | 发现新 Skill 后自动写入 `SKILL_REGISTRY.json` |

## 使用方式

### 由 skills-router 自动调用
```
skills-router 静态路由未命中（置信度 < 0.7）
  → 自动调用 skill-discovery
  → 返回 Top-5 匹配 Skill
  → skills-router 加载最匹配的 Skill
```

### 用户手动调用
```
用户：有没有关于"数据库表结构"的 Skill？
  → 触发 skill-discovery
  → 返回：css-database-schema（置信度 0.95）
```

## 发现算法

### Step 1：加载索引
```python
# 伪代码
if SKILL_REGISTRY.json exists and last_scan < 1 day:
    return load_json(SKILL_REGISTRY.json)
else:
    return scan_disk_and_build_registry()  # 调用 build_registry.py
```

### Step 2：多维匹配（对用户输入 query）
```python
results = []
for skill in registry:
    score = 0
    
    # 优先级1：trigger_words 精确匹配（权重 1.0）
    for word in skill.trigger_words:
        if word in query:
            score += 1.0
    
    # 优先级2：description 语义相似度（权重 0.6）
    semantic_score = cosine_similarity(query_embedding, skill.description_embedding)
    score += semantic_score * 0.6
    
    # 优先级3：name 模糊匹配（权重 0.3）
    if fuzzy_match(skill.name, query) > 0.8:
        score += 0.3
    
    results.append((skill, score))

return sorted(results, by score, reverse=True)[:5]
```

### Step 3：返回格式
```markdown
## 动态发现结果

| 排名 | Skill 名称 | 路径 | 匹配原因 | 置信度 |
|------|-----------|------|----------|--------|
| 1 | `css-database-schema` | `~/.workbuddy/skills/after-sales/...` | trigger_words 命中 "表结构" | 0.95 |
| 2 | `mysql-vwll` | `~/.workbuddy/skills/mysql-vwll/...` | description 语义相似 | 0.72 |
```

## 与 skills-router 的协作协议

```
skills-router 执行静态路由
  ↓
命中？且置信度 >= 0.7？
  ↓ YES                         ↓ NO
直接返回                      调用 skill-discovery
                                  ↓
                          返回 Top-5 + 置信度
                                  ↓
                          置信度 >= 0.7？
                                  ↓ YES
                          加载该 Skill       ↓ NO
                                           返回"未找到相关 Skill"
```

## 注册索引格式

`~/.workbuddy/skills/SKILL_REGISTRY.json`：

```json
{
  "version": "1.0",
  "last_scan": "2026-06-15T16:00:00",
  "skills": [
    {
      "name": "after-sales-knowledge",
      "path": "~/.workbuddy/skills/after-sales/after-sales-knowledge/SKILL.md",
      "description": "PM 数字大脑（路由中枢）...",
      "trigger_words": ["售后", "CSS", "工单"],
      "domain": "after-sales",
      "last_used": "2026-06-15"
    }
  ]
}
```

## 输出格式

### 成功发现
```markdown
## 动态发现结果

已在技能仓库中找到相关 Skill：

**最匹配**：`css-database-schema`
- 路径：`~/.workbuddy/skills/after-sales/css-database-schema/SKILL.md`
- 匹配原因：触发词 "数据库" 精确匹配
- 置信度：0.95
- 建议：立即加载此 Skill 以获取完整能力
```

### 未发现
```markdown
## 动态发现结果

未找到与"XXX"相关的 Skill。

**建议**：
1. 检查拼写或换用更通用的关键词
2. 如需创建新 Skill，参考 `SKILL.md` 模板
3. 可手动将新 Skill 放入 `~/.workbuddy/skills/` 对应目录，下次自动发现
```

## For AI Agents

1. **不要跳过静态路由**：总是先调用 `skills-router`，只在未命中时才调用本 Skill
2. **置信度阈值**：`>= 0.7` 可直接加载；`0.4-0.7` 需向用户确认；`< 0.4` 视为未命中
3. **索引过期处理**：如果 `SKILL_REGISTRY.json` 的 `last_scan` 超过 1 天，先调用 `build_registry.py` 重建索引再查询
4. **新 Skill 注册**：发现磁盘上有新 SKILL.md 但索引里没有时，自动执行 `python build_registry.py --incremental` 增量更新
5. **跨域 Skill 处理**：如果一个 Skill 的 `trigger_words` 跨多个域，在返回结果里标注所有相关域

## 注意事项

- `SKILL_REGISTRY.json` 是缓存文件，不需要手动编辑，由 `build_registry.py` 自动维护
- 如果发现结果有误（匹配了错误的 Skill），在 `skills-router` 里补充对应的 `trigger_words` 以避免下次依赖动态发现
- 动态发现是**补充机制**，不是替代静态路由——静态路由（skills-router）的精确度和速度都优于动态发现

## 相关 Skill

- `skills-router` — 静态路由，优先使用
- `evolution-core` — Skill 生命周期管理（注册/废弃）
- `build_registry.py` — 索引构建脚本（位于 `~/.workbuddy/skills/skill-discovery/scripts/`）



---

------

------

---
