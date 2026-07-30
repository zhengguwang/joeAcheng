---
name: collaboration-archive
version: 1.1.0
description: "跨会话协作档案 — 自动识别事项 vs 简单问答，前置记录 + 产出后更新。skills-router 的强制前置检查节点。"
trigger_words: ["协作事项", "工作记录", "协作档案", "记录工作"]
agent_created: true
update_date: "2026-07-15"
data_source: "自研协作档案方案 | 2026-07-02"
last_verified: 2026-07-15
---

# collaboration-archive

**跨会话协作档案** — 自动识别事项 vs 简单问答，前置记录 + 产出后更新。

## 触发条件

> **⚠️ 本 Skill 已注册为 skills-router 的强制前置检查节点。所有协作事项在执行前，必须先加载本 Skill 完成前置记录。**
> **⚠️ 同时注册为 proactive-protocol PostToolUse 自检第9项（入站闸门）—— 开始任何实质性工作前自动拦截，不论 Plan/Craft/Ask 模式。**

每次收到用户消息时，**在开始处理之前**执行分类判断：

1. 是**协作事项**（需要记录产出）？
2. 还是**简单问答**（无需记录）？

## 分类规则

### 判定为「协作事项」（需记录）的触发词

| 类别 | 触发词举例 |
|------|-----------|
| 数据处理 | 查一下、导出、统计、跑SQL、分析数据、查数据 |
| 方案设计 | 设计个方案、对比、怎么做、帮我规划 |
| 代码开发 | 写一个、开发、实现、加功能、改代码、修复 |
| 文档生成 | 生成文档、写报告、做材料、写PPT |
| HTML/UI | 做个页面、设计界面、演示页、看板 |
| 分析报告 | 分析一下、总结、梳理、调研 |
| 文件处理 | 读这个文件、解析、转换格式 |

**判断标准**：用户请求是否最终会产出一个**可交付的产物**（文件、报告、数据、代码、方案）？

- ✅ 会 → 协作事项（记录）
- ❌ 纯粹问问概念、问现在几点、闲聊 → 简单问答（不记录）

### 边界情况处理

- **追问/迭代**：若当前 session 已有进行中的协作事项 → 视为同一事项的延续，不重复创建新记录，但最终产出一并归入
- **多个子任务**：同一对话中的多个任务，逐条记录
- **跟进的"再试一次/换个方式"**：不单独记录，归入原始事项

## 记录流程

### 阶段 1：前置记录（收到事项时）

识别为协作事项后，**立即**通过 notesmd-cli 写入 Obsidian：

```bash
~/.workbuddy/bin/notesmd-cli.exe create "小澄协作/记录/YYYY-MM-DD-事项简称" --content "---
date: YYYY-MM-DD
type: <分类>
tags: [<标签>]
status: 进行中
task: '<用户请求简述>'
output: ''
skills_used: []
duration: ''
value: ''
---

## 背景

<用户请求原文摘要>

## 状态

⏳ 进行中 - 待产出
"
```

- 文件名用 `YYYY-MM-DD-事项简称`（6-12 字，中文）
- status 设为 `进行中`
- output 留空

### 阶段 2：完成更新（产出产物后）

在向用户交付最终产物**之后**，立即更新该记录：

> **⚠️ 中文笔记名工具坑（2026-07-22 实测）**：`notesmd-cli` 的 `create` / `frontmatter` / `print` 子命令对**含中文的笔记路径**解析失败——`create` 返回成功但实际**未落地文件**，`frontmatter`/`print` 报 `Cannot find note in vault`（`list`/`search` 能正常识别）。
> **正确做法**：直接用 **Write 工具创建**、**Edit 工具更新** vault 目录下的 `.md` 文件本体（`E:\Obsidian knowledge\小澄协作\记录\YYYY-MM-DD-事项简称.md`），不要依赖 `notesmd-cli` 的 create/frontmatter 子命令改中文笔记。

同时更新正文，追加产出物说明和关键决策。

### 阶段 3：统计聚合

- 每周日自动触发聚合脚本（或在用户询问时手动触发）
- 扫描 `小澄协作/记录/` 目录，按周/月/类型汇总

## 重要规则

1. **前置记录是必须的**：不要等用户说"完成了"才记录，收到事项就写
2. **产出后更新也是必须的**：不要忘了回填 output 字段
3. **同一个 session 内**：避免重复创建（先查今天是否已有进行中的同事项记录）
4. **补录历史**：如果用户从旧工作区发起新对话，先搜 `小澄协作/记录/` 看看是否有遗漏
5. **中文笔记名禁用 notesmd-cli 写操作**：`create`/`frontmatter`/`print` 子命令对中文路径解析失败（`create` 不落地、`frontmatter` 报找不到）。一律用 **Write/Edit 工具直写** `E:\Obsidian knowledge\小澄协作\记录\` 下的 `.md` 文件本体

## 工作档案查询规则

当用户问「查工作记录」「查工作档案」「看看记录了哪些工作」等查询请求时：

1. **优先查 Obsidian 小澄协作/记录/** — 所有工作记录的统一存储位置
2. 使用 `notesmd-cli search-content "日期"` 搜索目标日期范围
3. **work-journal skill 已废弃**（2026-07-02 起）— 历史记录已合并到 Obsidian，不要尝试加载 work-journal skill
4. 已在 Obsidian 的记录用 `notesmd-cli print "小澄协作/记录/文件名"` 查看详情

## 参考

- Obsidian vault: `E:\Obsidian knowledge\`
- notesmd-cli: `~/.workbuddy/bin/notesmd-cli.exe`
- 模板参考: `小澄协作/记录模板`
