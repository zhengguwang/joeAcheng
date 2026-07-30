---
name: skill-scout
description: "创建新 Skill 前的搜索工作流 — 6 步搜索防止重复造轮子。搜索本地已安装 Skill、市场、GitHub、网络来源，排序后给出决策选项。"
trigger_words: ["skill-scout", "创建skill", "搜索skill", "skill搜索", "查找skill", "找skill"]
version: "1.0.0"
agent_created: true
update_date: "2026-07-02"
data_source: "SkillsMP skill-scout by affaan-m/ECC → 移植到 WorkBuddy"
last_verified: "2026-07-02"
---

# Skill Scout — 创建前的搜索工作流

在创建新的 Skill 之前，先搜索已有的 Skill 来源，避免重复造轮子。

---

## 何时触发

- 用户说"创建个 Skill"、"写个 Skill"、"做个 Skill"
- 用户问"有没有能做 X 的 Skill？"
- 用户描述一个工作流，你正要建议创建新 Skill
- 用户想要 Fork 或扩展已有 Skill

**如果用户明确说跳过搜索或从头创建**，承认后直接继续。

---

## 工作流

### Step 1：捕获意图

提取以下信息：
- Skill 要执行的任务
- 触发条件（何时使用）
- 涉及的领域、工具、框架或数据源
- 3-5 个搜索关键词 + 同义词

### Step 2：搜索本地来源

搜索已安装 Skill 和市场 Skill：

```
搜索 ~/.workbuddy/skills/ 中所有 SKILL.md
搜索 ~/.workbuddy/plugins/marketplaces/ 中所有 SKILL.md
按关键词 + 同义词匹配名称和描述
```

### Step 3：搜索远程来源

使用 WebSearch 搜索：
- `workbuddy skill <关键词>`
- `"SKILL.md" <关键词>`

### Step 4：审查外部匹配

在推荐外部 Skill 之前：
- 读取 SKILL.md 的 frontmatter 和指令
- 检查可疑的 shell 命令、文件写入、网络调用、凭据处理
- 检查仓库是否维护活跃
- 优先复制到本地审查后再采用

### Step 5：排序结果

排序优先级：
1. 名称精确关键词匹配
2. 描述中关键词或同义词匹配
3. 本地已安装或市场来源
4. 活跃维护的 GitHub 来源
5. 纯网络提及（最低优先级）

上限 10 个结果。

### Step 6：呈现决策选项

```markdown
| # | Skill | 来源 | 匹配原因 | 差距 |
|---|-------|------|---------|------|
| 1 | xxx | 本地 | 描述匹配 | 不覆盖 Y 场景 |
| 2 | yyy | GitHub | 关键词匹配 | 需安全审查 |
```

**选项：**
- ✅ **直接用** — 使用或安装匹配的 Skill
- 🔀 **Fork 改造** — 复制最近的 Skill 并修改
- ✨ **全新创建** — 确认无匹配后创建

只在用户选择该路径或搜索确认无匹配后才创建新 Skill。

---

## 反模式

- ❌ 不搜索就跳转到创建新 Skill
- ❌ 不读取 SKILL.md 就安装外部 Skill
- ❌ 给用户不排序的弱匹配长列表
- ❌ 把纯网络提及当可信来源
