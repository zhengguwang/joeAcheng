---
name: book-to-skill
description: "将书籍/文档（PDF/EPUB/DOCX/Markdown/HTML等）转化为结构化的 Agent Skill，提取框架、思维模型、原则、技术和反模式。"
trigger_words: ["拆书", "book-to-skill", "把书变skill", "书籍转skill", "提取方法论", "书转技能"]
version: "1.0.0"
agent_created: true
update_date: "2026-07-02"
data_source: "SkillsMP book-to-skill by virgiliojr94 → 移植到 WorkBuddy"
last_verified: "2026-07-02"
---

# Book-to-Skill — 书籍/文档 → 可执行 Skill

将书籍和文档中沉淀的框架、思维模型、原则和技术提取为结构化的 Agent Skill。核心原则：**提取结构，而非摘要。**

---

## 触发条件

- 用户说"拆书"、"把这本书变成 Skill"、"booktoskill"
- 用户上传 PDF/EPUB/TXT/MD 文件并询问如何处理
- 用户想从书籍中提取可复用的方法论/框架/操作指南
- 用户想在工作中应用某本书的思维模型
- 用户想从文档构建可复用的知识库

---

## 工作模式

| 模式 | 触发 | 输出 |
|------|------|------|
| **完整转换**（默认） | 提供文档路径，无特殊说明 | 完整 Skill：SKILL.md + chapters/ + glossary + patterns + cheatsheet |
| **仅分析** | 说"analyze"或"先看看" | 结构化提取报告（框架、原则、技术） |
| **从已有分析生成** | 已有分析笔记 | 从分析生成 Skill 文件 |
| **更新/合并** | 提供新文档路径 + 已有 Skill | 合并新内容到已有 Skill |

---

## 核心理念

1. **提取结构，而非摘要** — Skill 不是读书报告，是工具箱：
   - 命名框架（有明确应用场景的思维模型）
   - 可操作原则（指导决策的规则）
   - 技术方法（分步方法）
   - 反模式（应避免什么及原因）
   - 语态校准（作者的思考与表达方式）

2. **保留作者的精确性** — "5 Whys" ≠ "问为什么多次"，保留精确表述

3. **分层适当** — 简单书→简单 Skill；复杂书（10+框架）→ Skill 含参考文件

---

## 工作流程

### Step 0：范围检查
确认输入的文档路径有效，支持的格式：PDF、EPUB、DOCX、TXT、MD、HTML、RTF

### Step 1：识别内容类型
询问用户内容类型：技术类（有代码/表格/公式）还是文本为主？

### Step 2：提取文本
读取文件内容，提取全文

### Step 3：分析书籍结构
读取前 8000 字符，识别书名、作者、章节结构、核心主题

**仅分析模式**：生成提取报告并停止：
```
## 提取报告 — <书名>
### 核心框架
### 关键原则
### 技术与方法
### 反模式
### 建议 Skill 名称
### 检测到的章节
```

### Step 4：询问目的
- 工作中应用作者框架 → `DEPTH=study`
- 仅做参考查阅 → `DEPTH=reference`

### Step 5：确定 Skill 名称
按 `{作者}-{核心概念}` 格式命名（如 `cialdini-influence`）

### Step 6：生成章节摘要
每章一个文件，按 Token 预算规则：
| | DEPTH=reference | DEPTH=study |
|---|---|---|
| text | 800-1,200 tokens | 1,000-1,800 |
| technical | 1,200-1,800 | 2,000-3,000 |

章节文件结构：
```
# Chapter N: <完整标题>

## Core Idea（一句话核心）
## Frameworks Introduced（框架列表 + 应用场景 + 步骤）
## Key Concepts（5-10个关键术语）
## Mental Models（思维模型）
## Anti-patterns（反模式）
## Code Examples（技术类书籍）
## Worked Example（DEPTH=study 模式）
## Key Takeaways（3-7条）
## Connects To（关联章节）
```

### Step 7：生成支持文件
- **glossary.md** — 所有重要术语，按字母排序，最大 1,500 tokens
- **patterns.md** — 所有具体技术/设计模式，最大 2,000 tokens
- **cheatsheet.md** — 快速参考，最重要的是决策规则/决策树/权衡矩阵，最大 1,200 tokens

### Step 8：生成主 SKILL.md
保持 SKILL.md 正文在 4,000 tokens 以内，最重要的内容放在最前面。

### Step 9：清理和报告
报告生成的 Skill 路径、文件清单、使用提示。

---

## 质量规则

1. **提取结构，而非摘要** — 捕获命名框架、精确表述、反模式
2. **保留作者的精确性** — 保持精确命名
3. **密度胜过完整度** — 1,000 token 摘要优于 10,000 token 摘录
4. **从业者语态** — 写"当 X 时使用 Y"，而非"书中解释 X"
5. **SKILL.md 前置加载** — 最重要的内容放在最前
6. **章节文件按需加载** — 直到加载前不计入 Skill 预算
7. **绝不复制原始书籍文本** — 始终综合、总结、提取信号
8. **主题索引至关重要** — 这是 Agent 导航到正确章节文件的途径
