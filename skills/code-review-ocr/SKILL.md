---
name: code-review-ocr
description: 基于 Alibaba OpenCodeReview 的 AI 代码审查 Skill。使用委托模式（ocr delegate），OCR 做确定性工程（文件选择、规则匹配、智能打包），审查推理由 WorkBuddy LLM 完成。支持 diff 审查与全量扫描。触发词：代码审查/代码质量/代码巡检/安全检查/代码风险评估/全量扫描/ocr审查/代码门禁。
version: 1.0.1
agent_created: true
trigger_words:
- 代码审查
- code review
- 代码质量
- 代码巡检
- 安全检查
- 代码风险评估
- 代码门禁
- 审查代码
- 扫描代码
- 全量扫描
- ocr审查
update_date: '2026-07-28'
last_verified: '2026-07-28'
data_source: alibaba-group/open-code-review | 2026-07-28
allowed-tools: Read, Grep, Glob, Bash
---

# Code Review OCR — AI 代码审查（委托模式）

基于 OpenCodeReview（阿里巴巴开源）的委托模式，提供两种代码审查方式：
- **diff 审查**：对比 git 变更，审查当前改动
- **全量扫描**：无 git 依赖，审查整个目录/文件

## 工作模式

**委托模式**：OCR 负责确定性工程（智能文件选择、规则匹配、关联文件打包、反位置漂移），审查推理由 WorkBuddy 自身 LLM 完成。无需额外 API Key。

## 前置条件

OpenCodeReview 已通过 npm 全局安装：
```
安装路径：C:\Users\209548\.workbuddy\binaries\node\versions\22.22.2\node_modules\@alibaba-group\open-code-review\
入口脚本：C:\Users\209548\.workbuddy\binaries\node\versions\22.22.2\node_modules\@alibaba-group\open-code-review\bin\ocr.js
```

调用方式：
```bash
cd <git-repo> && C:\Users\209548\.workbuddy\binaries\node\versions\22.22.2\node.exe "C:\Users\209548\.workbuddy\binaries\node\versions\22.22.2\node_modules\@alibaba-group\open-code-review\bin\ocr.js" <command>
```

## 使用方法

### 命令 1：代码审查（diff 审查）

对当前 git 仓库的变更做审查：

```bash
# Step 1: 预览审查范围 — 哪些文件会被审，新增/删除行数
ocr delegate preview

# Step 2: 获取审查规则 — OCR 根据文件类型匹配内置规则（NPE/XSS/SQL注入/线程安全等）
ocr delegate rule <file1> <file2> ...

# Step 3: WorkBuddy 读文件内容 + 应用规则 → 推理审查结果
```

WorkBuddy 执行流程：
1. 跑 `ocr delegate preview` → 确定哪些文件改动了
2. 对改动文件跑 `ocr delegate rule <files>` → 获取对应规则
3. 依次读取每个改动文件的完整内容（Read 工具）
4. 结合规则 + 代码变更做推理审查
5. 输出结构化评论（沿用 🔴 blocker / 🟡 suggestion / 💭 nit 格式）

### 命令 2：全量扫描

对指定目录下的所有代码文件做全面审查。**无需 API Key**，由 WorkBuddy 的 LLM 完成推理。

```bash
# 发现代码文件 + 尝试获取规则（在有 git 的目录中可拿到规则）
python scripts/review.py scan --path <target-dir>

# 仅列出代码文件（不获取规则，更快）
python scripts/review.py scan --list-files <target-dir>
```

WorkBuddy 执行流程：
1. 跑 `python review.py scan --path <target>` → 获取文件清单 + 可用的审查规则
2. 依次读取每个代码文件的完整内容（Read 工具）
3. 结合审查清单 + OCR 规则（如有），对每个文件做推理审查
4. 输出结构化评论（🔴 blocker / 🟡 suggestion / 💭 nit）

**审查重点**（对每个文件）：
- 🔴 安全漏洞（注入、权限绕过、硬编码密钥）
- 🔴 数据风险（丢失、损坏、竞态）
- 🟡 输入验证、错误处理、命名规范
- 💭 代码风格、文档缺失、微小改进

**注意**：`ocr scan` 命令需要配置 LLM 端点（需 API Key）才能使用。当前环境使用委托模式 + WorkBuddy LLM 进行全量审查，等价效果。

## 审查评论格式

沿用现有 code-reviewer 的格式标准：
```
🔴 **Security: SQL Injection Risk**
Line 42: User input is interpolated directly into the query.

**Why:** An attacker could inject `'; DROP TABLE users; --` as the name parameter.

**Suggestion:**
- Use parameterized queries: `db.query('SELECT * FROM users WHERE name = $1', [name])`
```

优先级标记：
- 🔴 **Blocker**（必须修复）— 安全漏洞、数据丢失风险、竞态条件
- 🟡 **Suggestion**（建议修复）— 输入验证缺失、命名问题、性能问题
- 💭 **Nit**（可有可无）— 样式、小改进、替代方案

## 触发方式

| 用户说 | 动作 |
|--------|------|
| "审一下这段代码" / "代码审查" | diff 审查当前 git 变更 |
| "全量扫描" | 扫描整个目录 |
| "审查 safety issues" | 重点检查安全和数据风险 |

## 回退

若 `ocr` CLI 不可用（未安装），回退到纯人设审查模式（参考 `engineering/code-reviewer` 的审查清单）。
