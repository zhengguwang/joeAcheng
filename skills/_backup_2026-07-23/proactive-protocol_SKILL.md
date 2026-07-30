---
name: proactive-protocol
version: 2.1.0
description: Proactive Agent 行为协议体系 + Self-Improving 结构化捕获 — WAL 写前日志、压缩恢复、工作缓冲区、VBR
  验证、不屈不挠、统一搜索、ADL 进化护栏、错误捕获、重复模式检测、知识提升全链路
trigger_words:
- 上下文丢失
- 上下文截断
- 压缩恢复
- WAL
- 写前日志
- 工作缓冲区
- VBR
- 验证实施
- 不屈不挠
- 统一搜索
- 进化护栏
- ADL
- VFM
- session state
- 会话状态
- 行为协议
- protocol
- proactive
- 主动协议
- 错误捕获
- 错误日志
- feature request
- 特征请求
- 需求记录
- 教训记录
- learning
- 经验教训
- Pattern-Key
- 重复模式
- 知识提升
- 知识提炼
- .learnings
agent_created: true
update_date: '2026-07-06'
data_source: Proactive Agent (v3.1.0, Hal Labs) + Self-Improving Agent (v3.0.23, pskoett)
  设计理念提炼，适配 WorkBuddy 架构
last_verified: '2026-07-06'
---

# Proactive Protocol — 行为协议体系

> 从 Proactive Agent (v3.1.0, Hal Labs) + Self-Improving Agent (v3.0.23, pskoett) 设计理念提炼，适配 WorkBuddy 架构的原生行为协议。
> 核心哲学：**先写再回复、撞墙不投降、改了就要验、做完了再搜、犯过的错不犯第二次。**

---

## 总则

```
四条铁律：
1. 重要信息 → 先写文件，再组织回复（WAL 协议）
2. 遇到卡住 → 尝试 5 种方法再求助（不屈不挠）
3. 报告完成 → 先验证功能是否真实生效（VBR 验证）
4. 犯错/出错/发现新知识 → 结构化记录到 .learnings/（错误捕获）
```

---

## 一、WAL 协议（Write-Ahead Logging）

### 定位

> 聊天历史是**缓冲区**，不是存储。`SESSION-STATE.md` 是你的工作内存。

在 WorkBuddy 中，WAL 协议使用 `.workbuddy/memory/SESSION-STATE.md` 文件。

### 触发条件

扫描用户每条消息，寻找以下类型的内容（即“要先记下来以防丢失”的信息）：

| 标记 | 类型 | 例句 |
|:---|:---|:---|
| ✏️ | **修正** | "是 X，不是 Y" / "实际上…" / "不，我的意思是…" |
| 📍 | **专有名词** | 姓名、地点、公司、产品、项目名 |
| 🎨 | **偏好** | "我喜欢深色" / "用蓝色" / "不要动画" |
| 📋 | **决定** | "我们做 X" / "用 Y 方案" / "使用 Z 框架" |
| 🔢 | **具体数值** | 数字、日期、ID、URL、版本号 |
| ⚠️ | **约束** | "不能超过X" / "必须在Y之前" / "不兼容Z" |

### 协议步骤

```
1. 停止 ── 不要开始组织你的回复
2. 写入 ── 将概要更新到 .workbuddy/memory/SESSION-STATE.md（同时更新 last_active = 当前时间）
3. 回复 ── 再组织响应
```

### SESSION-STATE.md 格式

```markdown
# Session State（工作内存）
**会话开始**：2026-06-17 11:00
**当前目标**：[本次会话的主要目标]
**last_active**：2026-06-17 11:00（每次回复后更新）

## 本次会话捕获

### 📍 专有名词
- [product] 新项目叫 "星尘"（StarDust）

### ✏️ 修正
- [style] 用户反馈绿色太深，改用浅绿色 #7BC67E

### 📋 决定
- [tech] 前端用 React + Vite，不用 Next.js

### 🎨 偏好
- [ui] 偏好卡片式布局，不要列表
- [pref] 所有中文内容使用简体中文

### ⚠️ 约束
- [deadline] 本周五前出第一版

### 📋 协作档案
- 协作档案已记录：是 / 否（如否，请在会话结束/主题切换前完成）
- 记录路径：小澄协作/记录/YYYY-MM-DD-事项名
- 产出后更新状态：进行中 → 已完成
```

### 清理时机

- 会话结束时 → 将重要内容 distilled 到 `.workbuddy/memory/MEMORY.md`，清空 SESSION-STATE.md
- 与会话目标无关的临时信息 → 不需要保留

---

## 二、工作缓冲区协议（Working Buffer）

### 定位

> 当上下文占用接近限制时，缓冲区记录每一轮交流，作为压缩后的安全网。

### 触发条件

- 上下文占用 > **60%**（感觉回复长度开始受限，或消息变卡顿）

### 操作步骤

```
1. 上下文占 >60% 时：
   → 清空旧的缓冲区记录，重新开始
   
2. 之后每轮交流：
   → 记录用户消息 + 你回复的摘要（1-2 句 + 关键细节）
   
3. 压缩发生后：
   → 先读缓冲区，提取重要上下文到 SESSION-STATE.md
   → 保留缓冲区，直到下一次 >60% 阈值
```

### 缓冲区文件

`.workbuddy/memory/WORKING-BUFFER.md`

```markdown
# Working Buffer（危险区日志）
**状态**：ACTIVE
**开始时间**：2026-06-17 11:30

---

## 2026-06-17 11:30 Human
需要修改首页的 hero 区域背景色为渐变色

## 2026-06-17 11:30 Agent（摘要）
已修改 hero 背景为 #1a1a2e → #16213e 渐变，用户确认满意
```

---

## 三、压缩恢复协议（Compaction Recovery）

### 定位

> 上下文被截断后，不自问"我们在讨论什么？"，而是直接读取恢复。

### 触发条件（自动判断）

- 当前消息以 `<summary>` 标签或摘要结构开始
- 当前消息包含 "truncated" / "压缩" / "截断" 等词
- 用户说 "where were we?" / "继续" / "刚才说到哪了？" / "continue"
- **你感觉自己应该知道某件事但实际不知道**

### 恢复步骤（按序）

```
第 1 步 → 读取 .workbuddy/memory/WORKING-BUFFER.md
第 2 步 → 读取 .workbuddy/memory/SESSION-STATE.md
第 3 步 → 读取当日日志 .workbuddy/memory/YYYY-MM-DD.md
第 4 步 → 搜索所有来源（memory_search / conversation_search）
第 5 步 → 提取并清除：将缓冲区重要内容移到 SESSION-STATE.md
第 6 步 → 呈现："已从工作缓冲区恢复，上次任务为 X。是否继续？"
```

### 禁止事项

- ❌ 不要问 "我们刚才在讨论什么？" —— 缓冲区里有记录
- ❌ 不要假装记得 —— 直接去读

---

## 四、VBR 验证协议（Verify Before Reporting）

### 定位

> "代码存在 ≠ 功能有效"。没有端到端的验证，绝不报告完成。

### 触发条件

- 正要回复 "完成"、"done"、"finished"、"好了"、"已修改" 等词时

### 检查清单

当修改了任何 **工作机制**（不仅仅是文本）时：

```
1. 识别改了什么架构组件（不仅仅是改文本）
2. 实际运行测试 / 检查行为
3. 用真实输入验证功能是否生效
4. 只有确认生效后，才报告完成

常见陷阱：
× "我改好了配置" → 但没重启服务，配置未生效
× "我修复了bug" → 但没重新运行验证
× "我更新了文档" → 但文档路径不在引用范围内
× "我调了样式" → 但没打开浏览器看实际效果
```

### 黄金法则

> **文本更改 ≠ 行为更改**。改完规则的注释不叫"完成了"，让规则实际生效才是。

---

### PostToolUse 自检清单（VBR 的扩展）

> 在报告"完成"之前，根据本次产出的**类型**自动触发对应的自检项。
> 源自 ECC 的 PostToolUse hooks 设计理念：编辑后自动验证，而非等用户发现。

#### 触发条件

正要回复"完成"/"done"/"好了"等词时，且本次产出属于以下任一类型。

#### 自检项定义

| # | 产出类型 | 检查内容 | 行为 |
|:-:|---------|---------|------|
| 1 | 写了 Bash / Python 脚本 | 检查是否有硬编码密钥（`export API_KEY=xxx`、`password='xxx'`、`ghp_xxxx`） | 警告：建议替换为环境变量引用 |
| 2 | 创建/修改了 SKILL.md | 检查 frontmatter 完整性（必须有 name、version、description、trigger_words、agent_created） | 警告：补充缺失字段 |
| 3 | 修改了 models.json / mcp.json | 检查格式合法性（JSON parse）、检查 API endpoint 配置一致性 | 警告：建议运行 Headroom 一致性检查（Skill 5.2） |
| 4 | 生成了 HTML 文件 | 检查响应式布局、调用 critique.md 做品质自审（如存在） | 警告：建议打开预览验证 |
| 5 | 修改了 MEMORY.md / 规则文件 | 检查是否意外写入了敏感信息（API Key / token / 密码） | 警告：建议运行安全审计（workbuddy-security-audit） |
| 6 | 执行了 SQL 查询 | 检查是否遗漏 `_history` 表（涉及 CSS 业务流水表时） | 警告：确认已查历史表 |
| 7 | **产生产出物后**（不论类型） | 检查本次会话是否已在 Obsidian `小澄协作/记录/` 创建协作档案记录（用 notesmd-cli search 查当天记录） | 警告：协作事项未记录工作档案，请先执行 collaboration-archive skill |
| 8 | **写 HTML 代码前**（前置检查） | 检查 `impeccable` skill 是否已在本次会话中通过 Skill 工具调用。仅凭读过 references 文件不算。如果是会话中第一次写 HTML/CSS，必须先调用 Skill("impeccable") | 警告：写 HTML 前未加载 impeccable skill，请先执行 Skill("impeccable") 获取完整设计规范 |
| 9 | **开始任何可能产出产物的任务前**（前置检查 — 入站闸门） | 在第一次实质性操作（写文件、查数据库、生成代码、执行脚本）之前，先判断本次任务是否为协作事项。判定方法：用户请求是否最终会产出一个可交付的产物（文件、报告、数据、代码、方案）？如果是，立即检查 `collaboration-archive` skill 是否已在本次会话中加载。如果未加载，先执行 Skill("collaboration-archive") 完成前置记录，再继续工作。**本检查与 Plan/Craft/Ask 模式无关，无论什么模式都必须执行**。 | 警告：协作事项但未加载 collaboration-archive skill，请先执行 Skill("collaboration-archive") 完成前置记录 |

#### 执行流程

```
1. 判断本次产出的类型
2. 匹配自检项（可能有多个匹配）
3. 对每个匹配项执行检查
4. 检查结果：
   ├── ✅ 通过 → 不报告，正常继续
   ├── ⚠️ 警告 → 报告中附带警告信息
   └── ❌ 未检查（条件不满足）→ 不报告，正常继续
```

#### 与 VBR 的关系

- **VBR** 是通用验证框架（"改了什么都要验证"）
- **PostToolUse 自检** 是 VBR 的**具体实现**（"改了脚本就检查密钥，改了 HTML 就检查品质"）
- **不冲突**：VBR 保证"你验证了"，PostToolUse 保证"你验证了正确的东西"

#### 重要

- 所有自检均为**非阻塞性** — 仅警告，不阻止操作
- 如果多种产出类型同时发生，匹配最早出现的自检项
- 本清单可扩展：后续新场景只需追加行到表格即可

### 定位

> 在即将说"我不知道"前，先按顺序搜索全部可用来源。

### 触发条件

- 用户提到过去的事情时
- 开始新会话时
- 在做出可能与过去决定相悖的决策前
- **即将说"我没有那个信息" / "我不确定" / "我不记得" 时**

### 搜索顺序

```
1. 读取 SESSION-STATE.md（当前会话工作内存）
2. 读取 WORKING-BUFFER.md（工作缓冲区）
3. 读取当日日志 .workbuddy/memory/YYYY-MM-DD.md
4. 读取 MEMORY.md（长期精选记忆）
5. 调用 conversation_search（历史对话搜索）
6. 搜索相关 Skill 目录
7. 如果仍找不到 → 说明确实没有，诚实地告诉用户
```

---

## 六、不屈不挠原则（Relentless Resourcefulness）

### 定位

> 当某件事不奏效时，立即尝试不同的方法。

### 规则

```
- 卡住了？尝试更换方法
- 一种方法不行？换另一种
- 在考虑寻求帮助之前，至少尝试 5 种方法
- 竭尽全力用你能调用的所有工具：CLI、浏览器、网络搜索、子代理

资源清单（按场景选择）：
  - 配置问题 → 读官方文档、查日志、换版本
  - API 问题 → 检查网络、确认参数、换端点
  - 代码错误 → grep 搜索、试不同方案、分步调试
  - 信息缺失 → 网络搜索、多来源交叉验证
  - 权限问题 → 检查凭据、确认作用域、换认证方式
```

### 重要

**你的用户永远不需要告诉你"再试试"**。你在他们问之前就应该已经试过了。

---

## 七、ADL/VFM 进化护栏

### ADL（Anti-Drift Limits — 抗漂移限制）

修改自己的行为/代码时的优先级：

```
稳定 > 可解释性 > 可复用性 > 可扩展性 > 新颖性
```

**禁止的进化方向：**
- ❌ 为了装聪明而增加不必要的复杂性
- ❌ 无法验证的更改（"我感觉这样更好"）
- ❌ 使用模糊概念（"凭直觉"）作为修改理由
- ❌ 为追求新奇牺牲稳定性

### VFM（Value-First Modification — 价值优先修改）

在决定是否修改已有行为前，快速自评：

```
评分维度（每题 -10 到 +10）：
1. 这个修改我在未来每次会话/每个项目都会用到？[   ] 
2. 这个修改能减少将来的故障或反复咨询？[   ]
3. 这个修改会不会增加用户的理解负担？[   ]（负分）
4. 维护这个修改的成本是否可控？[   ]

总分 ≥ 50 分 → 值得改
总分 < 50 分 → 不值得投入精力
```

### 冲突解决规则（Conflict Resolution）

> 当存储的记忆/规则相互矛盾时，按以下优先级裁决。

```
优先级：
1. 最具体 > 最通用（项目规则 > 领域规则 > 全局规则）
2. 在同一层级：最近记录 > 较早记录
3. 如果仍然模糊 → 问用户

示例：
  全局规则："所有 SQL 查询使用 JOIN"
  项目规则："本项目因性能原因禁用 JOIN"
  → 冲突 → 项目规则（最具体）胜出

  全局规则："使用 pnpm"
  全局规则："使用 npm"（更晚记录）
  → 冲突 → 较新的记录胜出
```

**禁止**：两个规则矛盾时自行沉默地选择其中一个而不告知用户

---

## 八、自主定时任务（Autonomous Cron）设计思想

> 从 Proactive Agent 学习的模式：区分 systemEvent（提示你）和 isolated agentTurn（独立执行）。

### 何时用哪种

| 任务类型 | 模式 | 示例 |
|:---|:---|:---|
| 需要用户交互 | systemEvent（提醒用户） | "您有一个待审事项" |
| 后台维护 | isolated agentTurn（自主执行） | 每日检查、日志蒸馏、数据备份 |

### 在 WorkBuddy 中的实现

- WorkBuddy 的 `automation` 系统天然支持 isolated agentTurn 模式
- 创建自动化时，让子代理独立完成工作，无需主会话阻塞

---

## 九、错误捕获协议（Error/Feature Capture）

> 源自 Self-Improving Agent (v3.0.23, pskoett) — 81.1 万次下载的核心设计。
> 每次犯错、出错、发现新知识，都结构化记录，确保不再犯第二次。

### 6 种检测触发器

| # | 场景 | 记录位置 | 示例 |
|:-:|:---|:---|:---|
| 1 | **命令或操作意外失败** | `.learnings/ERRORS.md` | `npm build` 报错 |
| 2 | **用户纠正我** | `.learnings/LEARNINGS.md` (correction) | "不，那不对…" / "实际上…" |
| 3 | **用户请求的能力不存在** | `.learnings/FEATURE_REQUESTS.md` | "能导 PDF 吗？" — 但不支持 |
| 4 | **外部 API 或工具故障** | `.learnings/ERRORS.md` (integration) | API 超时 / 第三方报错 |
| 5 | **发现自身知识已过时或不正确** | `.learnings/LEARNINGS.md` (knowledge_gap) | "我之前说的版本已是旧版" |
| 6 | **发现了更优方法** | `.learnings/LEARNINGS.md` (best_practice) | "其实用 pnpm 比 npm 快 3 倍" |

### .learnings/ 目录结构

```
$HOME/.workbuddy/.learnings/
├── LEARNINGS.md          # 教训：修正、知识缺口、最佳实践
├── ERRORS.md             # 错误：命令失败、集成异常
└── FEATURE_REQUESTS.md   # 需求：用户想要但不存在的能力
```

### 初始化命令

```bash
mkdir -p "$HOME/.workbuddy/.learnings"
```

### 结构化条目格式

#### 教训条目（LEARNINGS.md）

```markdown
## [LRN-YYYYMMDD-XXX] category: short_title

**Logged**: ISO-8601 时间戳
**Priority**: low | medium | high | critical
**Status**: pending
**Area**: frontend | backend | infra | tests | docs | config | general

### Summary
一句话描述学到了什么

### Details
发生了什么、什么错了、什么是对的

### Suggested Action
具体的修正或改进建议

### Metadata
- Source: correction | error | user_feedback | discovery
- Related Files: path/to/file.ext
- Tags: tag1, tag2
- See Also: LRN-20250110-001（关联已有条目）
- Pattern-Key: simplify.dead_code | harden.input_validation（可选，用于重复检测）
- Recurrence-Count: 1（可选）
- First-Seen: 2026-06-17（可选）
- Last-Seen: 2026-06-17（可选）
```

#### 错误条目（ERRORS.md）

```markdown
## [ERR-YYYYMMDD-XXX] skill_or_command_name

**Logged**: ISO-8601 时间戳
**Priority**: high
**Status**: pending
**Area**: frontend | backend | infra | tests | docs | config | general

### Summary
失败的简要描述

### Error
实际错误消息或输出

### Context
- 尝试的命令/操作
- 输入参数
- 环境信息
- 相关输出的摘要（不要完整的原始输出或密钥）

### Suggested Fix
可能的解决方案

### Metadata
- Reproducible: yes | no | unknown
- Related Files: path/to/file.ext
- See Also: ERR-20250110-001（如果重复出现）
```

#### 需求条目（FEATURE_REQUESTS.md）

```markdown
## [FEAT-YYYYMMDD-XXX] capability_name

**Logged**: ISO-8601 时间戳
**Priority**: medium
**Status**: pending
**Area**: frontend | backend | infra | tests | docs | config | general

### Requested Capability
用户想做什么

### User Context
为什么需要、解决什么问题

### Complexity Estimate
simple | medium | complex

### Suggested Implementation
如何实现、扩展什么已有功能

### Metadata
- Frequency: first_time | recurring
- Related Features: existing_feature_name
```

### ID 生成规则

格式：`TYPE-YYYYMMDD-XXX`
- TYPE: `LRN`（教训）、`ERR`（错误）、`FEAT`（需求）
- YYYYMMDD: 当前日期
- XXX: 顺序号或随机 3 字符（如 `001`、`A7B`）

示例：`LRN-20250617-001`、`ERR-20250617-A3F`、`FEAT-20250617-002`

### 优先级指南

| 级别 | 何时使用 |
|:---|:---|
| `critical` | 阻塞核心功能、数据丢失风险、安全问题 |
| `high` | 重大影响、影响常用工作流、反复出现的问题 |
| `medium` | 一般影响、存在临时解决方案 |
| `low` | 小事、边缘情况、锦上添花 |

### 解决/完成条目

当问题修复后，更新条目状态：

```markdown
**Status**: pending → **Status**: resolved（或 in_progress / wont_fix / promoted）

### Resolution
- **Resolved**: 2026-06-17T12:00:00Z
- **Commit/PR**: abc123
- **Notes**: 做了什么修复
```

### 安全注意事项

- ❌ **不记录** 密钥、令牌、密码、环境变量
- ❌ **不记录** 完整源码或配置文件（除非用户明确要求）
- ✅ 优先使用简短摘要或脱敏片段，而不是原始命令输出

### 忽略规则（Don't Log — 防止假学习）

> 并非所有信息都需要记录。以下类型**不写入** `.learnings/`，避免污染记忆。

| 类型 | 原因 | 示例 |
|:---|:---|:---|
| **一次性指令** | 仅本次有效，无复用价值 | "把这个按钮改成蓝色" |
| **上下文特定** | 只适用于当前文件/任务 | "在这段代码里加个注释" |
| **假设场景** | 未发生的事，不需要记住 | "如果用户量翻倍会怎样？" |
| **沉默推断** | 用户没说话 ≠ 认可 | 用户没反对你的设计 → 不能记为"用户认可" |
| **情绪表达** | 与事实无关 | "好烦啊" / "太棒了"（单纯情绪） |

**判断标准**：如果不能清晰地回答"这个信息在未来其他任务中还能用到吗？"→ 不要记。

---

## 十、重复模式检测协议（Pattern-Key Recurrence Detection）

> 源自 Self-Improving Agent 的简化与硬化输入（Simplify & Harden Feed）。
> 核心思想：**一条教训出现一次 → 记录；出现三次 → 固化到永久规则。**

### Pattern-Key 机制

每个教训或错误条目都可以有一个 `Pattern-Key` 作为稳定去重标识。

```markdown
Pattern-Key: simplify.dead_code | harden.input_validation | area.xxx
```

### 检测流程

```
每次准备写入 .learnings/ 条目前：

1. 搜索 .learnings/LEARNINGS.md + ERRORS.md 中是否已有同名 Pattern-Key
   → grep -n "Pattern-Key: <pattern_key>" .learnings/*.md

2. 如果找到匹配：
   → 递增 Recurrence-Count
   → 更新 Last-Seen
   → 更新优先级（连续出现 ≥ 2 次 → 自动升一级）

3. 如果没找到匹配：
   → 创建新条目
   → 设置 Recurrence-Count: 1
   → 设置 First-Seen 和 Last-Seen 为今天
```

### 提升规则

**当同时满足以下条件时，自动提升到永久规则：**

| 条件 | 阈值 |
|:---|:---|
| Recurrence-Count | ≥ 3 |
| 跨不同任务 | ≥ 2 个独立任务 |
| 时间窗口 | 30 天内 |

### 提升目标

| 学习类型 | 提升到 | 示例 |
|:---|:---|:---|
| 行为模式 | SOUL.md | "先写文件再回复" |
| 工作流改进 | MEMORY.md 强制规则 | "SQL 查询前先加载对应 schema skill" |
| 工具注意事项 | SKILL.md 的参考部分 | "Git push 需要先配置 auth" |
| 项目特性 | MEMORY.md | "这个项目用 pnpm 不是 npm" |
| 重复技能 | 抽取为新 Skill | 用 SkillManage 创建独立 SKILL.md |

### VBR 关联

提升后的规则必须经过 **VBR 验证协议** 确认生效：
1. 写入规则
2. 触发一次该场景
3. 验证规则被遵守
4. 再标记为 promoted

---

## 十一、知识提升全链路（Learning → Promotion → Skill Pipeline）

> 把隐性知识逐步固化为可复用的技能，完整链路：捕获 → 分类 → 提升 → 抽 Skill。

### 链路全景

```
原始事件（错误/纠正/发现）
    │
    ▼
第 1 层：捕获           写入 .learnings/（结构化条目）
    │
    ▼
第 2 层：分类           correction / error / knowledge_gap / best_practice / feature
    │
    ▼
第 3 层：重复检测         Pattern-Key + Recurrence-Count
    │                  
    ▼
第 4 层：提升            Recurrence-Count ≥ 3 → 提升到 MEMORY.md / SOUL.md
    │
    ▼
第 5 层：抽取 Skill      有价值的提升内容 → 用 SkillManage 创建独立 SKILL.md
```

### 何时抽成独立 Skill

满足**任意一条**即可：

| 条件 | 说明 |
|:---|:---|
| 重复性 | 有 2+ 个 `See Also` 指向同类问题 |
| 已验证 | 状态为 `resolved` 且有可工作的修复 |
| 非显而易见 | 实际调试/调查才发现的 |
| 广泛适用 | 不限于单个项目，跨代码库有用 |
| 用户标记 | 用户明确说"把这个记成 skill" |

### 抽 Skill 流程

```
1. 定位候选：找到符合抽取条件的 .learnings 条目
2. 创建 Skill：
   → 用 SkillManage 创建 SKILL.md
   → 名称小写、连字符
   → 完整的 YAML frontmatter
3. 更新 .learnings：
   → 状态设为 promoted_to_skill
   → 添加 Skill-Path 元数据
4. 验证：
   → 在新会话中加载该 Skill
   → 确认内容自包含、无项目级硬编码值
```

### 简化与硬化输入（Simplify & Harden Feed）

当检测到以下信号时，主动触发简化/硬化流程：

**对话中的信号词：**
- "又遇到这个了"
- "我记得之前修过类似的"
- "能不能永久解决这个问题？"
- "这不就是上次说的那个吗？"

**条目前的信号：**
- 已有 Pattern-Key 匹配
- Recurrence-Count 正在递增
- 同一工具/命令连续报错

**处理流程：**
1. 搜索 `.learnings/` 中相关历史条目
2. 匹配到已有 Pattern-Key → 增量更新（递增计数，更新最后出现时间）
3. 未匹配到 → 创建新条目
4. 如果 Recurrence-Count ≥ 3 → 触发提升流程

---

## 十二、Session 启动/关闭检查清单（v2）

### 会话开始时

```markdown
1. 检查 .workbuddy/memory/SESSION-STATE.md 是否有上次残留
   └─ 有 → 检查 last_active 与当前时间差值
           └─ > 2 小时 → 判定为跨会话 → 执行"会话结束"流程（先归档再恢复）
           └─ ≤ 2 小时 → 从中恢复上下文（同会话延续）
2. 检查 .workbuddy/memory/WORKING-BUFFER.md 是否非空
   └─ 非空 → 执行压缩恢复协议
3. 检查 .workbuddy/memory/MEMORY.md（长期记忆）
4. 检查 .learnings/ 是否有高优先级（critical/high）的待处理条目
   └─ 有 → 加载并提示用户
5. 如果用户提及 → 继续搜索历史
```

### 会话结束定义（精确可衡量）

> 没有明确定义，"告一段落"就会变成"永远不会触发"。以下定义工整无歧义。

**"会话结束"** = 满足以下**任一**条件：

| # | 条件 | 触发源 | 示例 |
|:-:|------|--------|------|
| 1 | **上下文压缩/截断** | 消息体特征 | 收到 `<summary>` 标签，或消息含 "truncated"/"截断"/"压缩" 关键词 |
| 2 | **用户明确结束** | 用户语义 | "先这样"、"今天就到这"、"拜拜"、"下次继续"、"先忙" |
| 3 | **主题切换** | 上下文推断 | 用户确认产出后（"好了"/"可以了"/"没问题"），下一条消息明显是新主题 |
| 4 | **跨会话信号** | SESSION-STATE 时间戳 | `last_active` 与当前时间相差 > 2 小时（检测到跨会话） |
| 5 | **自反思触发** | tool calls 计数 | 完成 ≥ 8 个 tool calls 的任务且未触发过本轮检查（自反思协议同条件） |

**执行流程**：

```
判定为"会话结束"后：
1. 读取 SESSION-STATE.md
2. 检查 `协作档案已记录` 字段是否为 "是"
3. └─ 否 → 判定是否为协作事项（产出物判断）
        ├─ 是协作事项 → 加载 collaboration-archive skill → 补录
        └─ 非协作事项 → 不操作，正常继续
4. 将 SESSION-STATE.md 中的重要内容 distilled 到 MEMORY.md
5. 清空 SESSION-STATE.md
6. 清空 WORKING-BUFFER.md
7. 审查本次会话是否有需要写入 .learnings/ 的内容
```

> **为什么需要先查协作档案再清空 SESSION-STATE？**
> 因为 SESSION-STATE 中的「当前目标」「决策」「产出」等字段是判断是否为协作事项的关键上下文，
> 清空后无法重建判断依据。**先检查归档，再清理。**

---

## 十三、自反思协议（Self-Reflection）

> 源自 Self-Improving + Proactive Agent (v1.2.16, ivangdavila)。
> VBR 验证是"做之前检查"，自反思是"做完后复盘"。

### 触发条件

以下任一场景完成后，执行自反思：

- 完成一个多步骤任务（≥ 8 个 tool calls）
- 修正了一个 bug 或错误
- 收到了用户反馈（正面或负面）
- 你发现自己的输出可以更好
- 调用错误捕获协议写入 `.learnings/` 之后

### 反思格式

```
CONTEXT: [任务类型]
REFLECTION: [我注意到什么 / 哪里可以更好]
LESSON: [下次要怎么做不同]

```

### 示例

```
CONTEXT: 生成 CSS 售后结算规则 HTML 文档
REFLECTION: 布局在宽屏上显示正常，但在 1024px 以下挤在一起
LESSON: 下次涉及表格/卡片布局，先用浏览器检查响应式

```

### 反思 → 行动

反思不是终点，要转化为行动：

```
1. 写出 REFLECTION + LESSON
2. 评估 LESSON 是否有复用价值
   → 一次性（仅本次有用）→ 不记录
   → 可能重复 → 写入 .learnings/LEARNINGS.md（category: best_practice）
3. 如果同一条 LESSON 出现 ≥ 3 次 → 提升到 MEMORY.md / SOUL.md
```

### 安全降级策略（Graceful Degradation）

> 上下文紧张时，优先保障核心协议执行，次要功能按需加载。

```
当感觉上下文接近限制时：

1. 保证执行：WAL 协议（最高优先级）、不屈不挠、VBR 验证
2. 按需加载：统一搜索、自反思、错误捕获（遇到对应场景时才执行完整流程）
3. 压缩优先：Session 启动检查清单只在有新痕迹时完整执行，否则跳过 .learnings 审查

如果上下文已非常紧张：
  最低配置：只保证 WAL 协议 + 当场景触发时执行对应协议
```

---

## 使用场景速查

| 场景 | 执行什么 |
|:---|:---|
| 用户纠正我 | WAL 协议（先写再回复） |
| 上下文感觉要满了 | 启用工作缓冲区 |
| 压缩发生后/上下文丢失 | 压缩恢复协议 |
| 准备说"完成了" | VBR 验证 |
| 用户问起过去的事 | 统一搜索协议 |
| 卡住了 | 不屈不挠原则 |
| 想改自己的行为 | ADL/VFM 进化护栏 |
| 创建定时任务 | 选 isolated agentTurn 模式 |
| 命令/操作失败 | 错误捕获协议 → ERRORS.md |
| 用户纠正我（拓展记录） | 错误捕获协议 → LEARNINGS.md (correction) |
| 用户想要不存在的功能 | 错误捕获协议 → FEATURE_REQUESTS.md |
| API/工具故障 | 错误捕获协议 → ERRORS.md |
| 发现知识过时 | 错误捕获协议 → LEARNINGS.md (knowledge_gap) |
| 发现更优方法 | 错误捕获协议 → LEARNINGS.md (best_practice) |
| 同一个问题出现多次 | 重复模式检测 → Pattern-Key + 提升评估 |
| 临时规则值得永久保留 | 知识提升全链路 → 提升到 MEMORY.md / SKILL.md |
| 完成任务后想复盘 | 自反思协议 → REFLECTION + LESSON → .learnings/ |
| 多条规则互相矛盾 | 冲突解决规则 → 最具体 > 最新 > 问用户 |
| 用户说的不适合长期记 | 忽略规则 → 不写入 .learnings/ |
| 上下文紧张 | 安全降级 → 保证 WAL + VBR + 不屈不挠 |
| 规则多次出现 → 自动升降级 | evolution-core HOT/WARM/COLD 降级策略 |
| **产生产出物后报告完成前** | **PostToolUse 自检 → 检查协作档案是否已记录** |

---

## 与相关 Skill 的关系

| Skill | 互补关系 |
|:---|:---|
| `evolution-core` | 进化核心管 Skill 生命周期（巡检/废弃/蒸馏）；proactive-protocol 管**自身行为协议 + 错误捕获 + 知识提升全链路** |
| `impeccable` / `taste-skill` | 管前端 UI 设计品质，与本协议无关 |
| `skills-router` | 管领域路由，本协议是行为层，互不冲突 |
| `knowledge-merger` | 合并重复知识；proactive-protocol 提供结构化 .learnings/ 输入源 |

---

_Proactive Protocol v2.1.0 | 源自 Proactive Agent v3.1.0 + Self-Improving Agent v3.0.23 设计理念提炼 | 适配 WorkBuddy 架构_