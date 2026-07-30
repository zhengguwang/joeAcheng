---
name: "skill-maintenance"
version: "1.0.0"
description: "Skill 体系维护。检查、更新、清理 WorkBuddy Skill。"
trigger_words: ["Skill 维护", "Skill 检查", "清理 Skill"]
agent_created: true
update_date: "2026-06-04"
data_source: "WorkBuddy Skill 体系最佳实践 | 2026-06-04"
last_verified: "2026-06-09"
---

# Skill 体系维护工作流

## 概述

本 Skill 提供 WorkBuddy Skill 体系的维护标准流程，包括月度检查、季度 review、年度优化，确保 Skill 体系持续高质量运行。

---

## 维护周期

| 周期 | 任务 | 优先级 | 执行方式 |
|------|------|:--:|---------|
| **月度** | 时效性检查（last_verified） | P1 | 自动化脚本 + 人工确认 |
| **月度** | 触发词覆盖率检查 | P1 | 调用分析 + 补充触发词 |
| **月度** | 废弃 Skill 清理 | P2 | 使用统计 + 人工确认 |
| **季度** | 元数据标准化检查 | P1 | 模板对照 + 批量更新 |
| **季度** | Skill 文档格式统一 | P2 | 格式检查 + 重写 |
| **季度** | 跨 Skill 知识去重 | P2 | 内容扫描 + 合并 |
| **年度** | 架构优化重构 | P1 | 整体评估 + 重构 |
| **年度** | 废弃技能彻底删除 | P2 | 历史数据归档后删除 |

---

## 一、元数据完整性检查（月度必做）

### 检查清单

每个 Skill 必须包含以下字段：

| 字段 | 必填 | 说明 | 示例 |
|------|:--:|------|------|
| `name` | ✅ | Skill 标识符 | `css-settlement-rules` |
| `version` | ✅ | 版本号 | `1.0.0` |
| `description` | ✅ | 一句话说明职责 | "CSS 售后系统结算全量规则..." |
| `trigger_words` | ✅ | 触发关键词 | `["结算", "扣罚", "发票"]` |
| `agent_created` | ✅ | 是否 AI 创建 | `true` |
| `update_date` | ✅ | 最后更新日期 | `2026-06-04` |
| `data_source` | ✅ | 数据来源 | "CSS 售后系统内部方案 | 2026-06-03" |
| `last_verified` | ⚠️ | 最后验证时间（时效敏感类） | `2026-06-04` |

### 检查脚本（Python 示例）

```python
import yaml
import os

REQUIRED_FIELDS = ['name', 'version', 'description', 'trigger_words', 'agent_created', 'update_date', 'data_source']
SKILLS_DIR = os.path.expanduser('~/.workbuddy/skills')

def check_skill_metadata(skill_path):
    with open(skill_path, 'r', encoding='utf-8') as f:
        frontmatter = yaml.safe_load(f)
    
    missing = [f for f in REQUIRED_FIELDS if f not in frontmatter]
    issues = []
    
    if missing:
        issues.append(f"❌ 缺少字段：{missing}")
    
    if not frontmatter.get('version'):
        issues.append("❌ version 缺失或为空")
    else:
        version_parts = frontmatter['version'].split('.')
        if not all(p.isdigit() for p in version_parts):
            issues.append("⚠️ version 格式不规范：应为 x.y.z")
    
    if not frontmatter.get('trigger_words') or not isinstance(frontmatter['trigger_words'], list):
        issues.append("❌ trigger_words 应为数组格式")
    elif len(frontmatter['trigger_words']) == 0:
        issues.append("❌ trigger_words 不能为空数组")
    elif len(frontmatter['trigger_words']) < 2:
        issues.append("⚠️ trigger_words 建议至少 2 个关键词")
    
    if not frontmatter.get('update_date'):
        issues.append("❌ update_date 缺失")
    else:
        try:
            from datetime import datetime
            update_dt = datetime.strptime(frontmatter['update_date'], '%Y-%m-%d')
            if update_dt < datetime.now() - timedelta(days=90):
                issues.append(f"⚠️ update_date 超过 90 天：{frontmatter['update_date']}")
        except:
            issues.append("❌ update_date 格式错误")
    
    if not frontmatter.get('data_source'):
        issues.append("❌ data_source 缺失")
    elif len(frontmatter['data_source']) < 10:
        issues.append("⚠️ data_source 描述过短，建议补充来源和日期")
    
    return issues

# 批量检查
for skill_folder in os.listdir(SKILLS_DIR):
    skill_path = os.path.join(SKILLS_DIR, skill_folder, 'SKILL.md')
    if os.path.exists(skill_path):
        issues = check_skill_metadata(skill_path)
        if issues:
            print(f"\n{skill_folder}:")
            for issue in issues:
                print(f"  {issue}")
```

---

## 二、时效性检查（月度必做）

### 时效性分级

| 等级 | 类型 | 说明 | 检查频率 |
|------|------|------|---------|
| **P0 极高** | 数据库结构、表名、字段名 | 随系统变更频繁 | 每周 |
| **P1 高** | 业务规则、R 规则、结算逻辑 | 业务调整较频繁 | 每月 |
| **P2 中** | 菜单结构、UI 布局 | 3-6 个月可能变动 | 每季度 |
| **P3 低** | 历史方案、已废弃功能 | 基本不变 | 半年 |

### 需要标注 `last_verified` 的场景

1. **数据库相关**：表名、字段名、数据量、索引
2. **业务规则**：结算规则、R 规则、扣罚逻辑
3. **对接接口**：API 接口、电商对接、外部系统
4. **时效方案**：灰度计划、时间敏感配置

### 过时处理流程

```
检测到过时 → 标注⚠️ → 通知产品经理 → 确认是否更新 → 更新 data_source
                                      ↓
                               确认不更新 → 标注"已废弃"并归档
```

---

## 三、触发词覆盖率优化（月度必做）

### 触发词设计原则

1. **覆盖用户提问习惯**：中英文、口语化、专业术语
2. **至少 2-3 个触发词**：避免单词触发遗漏
3. **避免过于宽泛**：如"数据库"应改为"数据库表结构"

### 触发词优化示例

**优化前**：
```yaml
trigger_words: ["菜单"]
```

**优化后**：
```yaml
trigger_words: ["菜单", "导航", "菜单结构", "一级菜单", "二级菜单", "页面在哪", "哪个模块"]
```

### 补充触发词方法

1. **回顾用户历史提问**：统计高频词
2. **竞品对比**：参考类似技能触发词
3. **中文口语化**：增加"在哪""什么""有哪些"等口语词

---

## 四、冗余清理（季度必做）

### 冗余判断标准

| 类型 | 判断标准 | 处理方式 |
|------|---------|---------|
| **功能重复** | 2 个 Skill 职责重叠>70% | 保留一个，另一个归档 |
| **知识重复** | 相同知识点分散在多个 Skill | 统一到核心 Skill，其他引用 |
| **版本过时** | 旧版 Skill 未标注已废弃 | 删除旧版，归档历史 |
| **临时方案** | 一次性需求的临时 Skill | 删除（任务完成后） |

### 合并流程

```
发现冗余 → 确认核心 Skill → 迁移知识 → 更新引用 → 标注旧 Skill 已废弃 → 删除
```

---

## 五、文档格式统一（季度必做）

### 标准结构

```markdown
---
# Frontmatter（YAML，必填字段）
---

# Skill 名称

> 简要说明或版本信息

## 概述

核心职责和使用场景

## 核心内容

### 模块 1
...

### 模块 2
...

## 使用示例

**用户问**: "xxx"  
**回答**: "xxx"

## 版本历史

| 版本 | 变更 | 日期 |
|------|------|------|
| v1.0.0 | 初始版本 | 2026-06-04 |

## 关联文件

- 相关文件 1
- 相关文件 2

---

*版本信息 | 更新日*
```

---

## 六、架构优化（年度必做）

### 架构评估维度

| 维度 | 评估点 | 目标 |
|------|--------|------|
| **覆盖度** | 是否覆盖所有业务域 | 100% 覆盖 |
| **职责清晰** | 每个 Skill 职责单一 | 单一职责原则 |
| **依赖关系** | Skill 间是否存在循环依赖 | 无循环依赖 |
| **使用频率** | 高频 Skill 是否被正确调用 | 路由准确 |
| **维护成本** | 更新难度、更新频率 | 易于维护 |

### 优化方向

1. **拆分过大的 Skill**：职责 > 3 个，考虑拆分
2. **合并过小的 Skill**：职责 < 2 个，考虑合并
3. **补充缺失领域**：业务新增，对应 Skill 缺失
4. **重构路由逻辑**：PM 大脑路由准确率提升

---

## 七、执行模板（可复制使用）

### 月度检查报告模板

```markdown
# Skill 体系月度检查报告 - 2026-06

## 检查时间
2026-06-04

## 检查概览
- Skill 总数：10
- 元数据完整度：100%
- 时效性达标率：90%
- 触发词覆盖率：100%

## 发现的问题
1. `css-database-schema`：data_source 缺少日期 → 已补充"2026-05-27"
2. `settle05-export`：last_verified 缺失 → 已补充"2026-06-04"

## 处理结果
✅ 所有问题已修复

## 待跟进事项
无

---
下次检查时间：2026-07-04
```

### 季度 review 模板

```markdown
# Skill 体系季度 review - Q2 2026

## Review 时间
2026-06-04

## 核心指标
- Skill 总数：10（新增 1 个）
- 平均使用频次：XX 次/月
- 用户满意度：XX%

## 新增 Skill
- `completion-settlement-rule`（2026-06-04）

## 优化记录
1. 元数据标准化：10 个 Skill 100% 补齐
2. 触发词优化：5 个 Skill 补充中文触发词
3. 时效性标注：2 个时效敏感 Skill 补充 last_verified

## 待优化事项
- 知识库去重：建议合并 `xxx` 和 `xxx` 中的重复知识点

## 下季度计划
- 补充使用统计数据
- 建立自动化检查脚本
```

---

## 八、自动化工具建议

### 自动化检查脚本（待开发）

可开发 Python 脚本实现：
1. **自动扫描所有 Skill**：检查元数据完整性
2. **时效性预警**：自动标记 90 天未更新的 Skill
3. **触发词分析**：统计使用频率，建议优化
4. **冗余检测**：基于关键词相似度检测重复
5. **批量更新**：支持批量补充元数据字段

### 集成方案

```
┌─────────────────────────────────────┐
│  自动化检查脚本（每月定时运行）      │
├─────────────────────────────────────┤
│  1. 扫描所有 Skill                    │
│  2. 检查元数据完整性                  │
│  3. 检查时效性                        │
│  4. 生成报告                          │
└─────────────────────────────────────┘
         ↓
┌─────────────────────────────────────┐
│  人工确认 → 批量修复 → 更新记录        │
└─────────────────────────────────────┘
```

---

## 相关资源

- **元数据标准化**：本文档的"一、元数据完整性检查"
- **时效性管理**：本文档的"二、时效性检查"
- **文档模板**：本文档的"五、文档格式统一"
- **检查报告**：本文档的"七、执行模板"

---



---

------

------

---

*Skill 体系维护 v1.0 | 2026-06-04*
