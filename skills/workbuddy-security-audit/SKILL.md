---
name: workbuddy-security-audit
version: 1.0.0
description: 配置安全审计 — 扫描 WorkBuddy 配置文件、SKILL.md、MEMORY 中的敏感信息泄露风险。基于 ECC AgentShield 设计理念。
trigger_words:
- 安全审计
- 安全扫描
- 配置安全
- 密钥泄露
- 敏感信息检查
- 安全巡检
- security audit
- secret scan
- AgentShield
agent_created: true
update_date: '2026-07-06'
last_verified: '2026-07-06'
data_source: "WorkBuddy 安装 / 自研"
---

# WorkBuddy 安全审计

> 基于 ECC AgentShield (102 条静态分析规则 / 14 种密钥模式 / 1282 测试) 的设计理念，适配 WorkBuddy 原生架构的配置安全审计。
> 核心哲学：**配置安全是第一道防线，泄露在先补救在后。**

---

## 触发场景

以下情况应主动调用本 Skill：

1. **定期巡检** — 与 skill-maintenance / evolution-core 联动，每 30 天执行一次全量安全扫描
2. **Skill 安装时** — 安装新 Skill 后立即执行敏感信息检查
3. **用户主动要求** — "扫一下有没有密钥泄露"、"做安全审计"、"检查配置安全"
4. **协作事项产出后** — 生成了包含配置/脚本的文件后，做一次快速安全验证

---

## 检测范围

| 扫描目标 | 路径 | 检测内容 |
|---------|------|---------|
| SKILL.md 文件 | `~/.workbuddy/skills/**/SKILL.md` | 脚本段、命令段中的硬编码凭据 |
| Skill 脚本 | `~/.workbuddy/skills/**/scripts/*` | Python/JS/Bash 中的硬编码密钥 |
| 用户级 MEMORY | `~/.workbuddy/MEMORY.md` | 意外写入的密钥/token/密码 |
| 模型配置 | `~/.workbuddy/models.json` | API endpoint、API Key 暴露 |
| MCP 配置 | `~/.workbuddy/mcp.json` | 硬编码的 server 凭证 |
| 项目 MEMORY | `**/.workbuddy/memory/MEMORY.md` | 同用户级 MEMORY |
| Session 状态 | `**/.workbuddy/memory/SESSION-STATE.md` | 会话中暂存的敏感信息 |
| 环境配置文件 | `~/.workbuddy/.env*`, `**/.env*` | 经典 .env 泄露 |

---

## 检测规则（14 种模式）

参考 AgentShield 的 14 种密钥模式，适配 WorkBuddy 场景：

### Critical 级别（必须立即修复）

| 编号 | 模式 | 正则 | 说明 |
|------|------|------|------|
| 1 | API Key | `(sk-|api[-_]?key|apikey)[=:]["']?\w{20,}` | OpenAI / 各类 AI API Key |
| 2 | GitHub Token | `gh[pousr]_[A-Za-z0-9_]{20,}` | GitHub 个人访问 token |
| 3 | 私钥 | `-----BEGIN\s*(RSA\|EC\|DSA\|PRIVATE)\s*KEY-----` | SSH / TLS 私钥块 |
| 4 | 数据库连接串 | `(mysql\|postgres\|mongodb\|sqlserver)://\w+:\w+@` | 带明文密码的数据库 URL |
| 5 | 云服务凭证 | `(AKIA\|ASIA)[A-Z0-9]{16}` | AWS Access Key |

### High 级别（建议尽快处理）

| 编号 | 模式 | 正则 | 说明 |
|------|------|------|------|
| 6 | JWT Token | `eyJ[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,}` | JSON Web Token |
| 7 | 密码明文 | `password\s*[=:]\s*["']?[^"'\s]{4,}` | 配置文件中的明文密码 |
| 8 | 连接字符串 | `connection[-_]?string\|connstr\s*[=:]["'].*[Pp]assword=` | 连接字符串中的密码 |
| 9 | Token 变量 | `token\s*[=:]\s*["'][A-Za-z0-9_\-.]{20,}` | 各类 token 直接赋值 |
| 10 | 内网 API endpoint | `https?://\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}:\d{2,5}` | 内网 IP + 端口暴露 |

### Medium 级别（建议审查）

| 编号 | 模式 | 正则 | 说明 |
|------|------|------|------|
| 11 | Base64 编码块 | `[A-Za-z0-9+/]{40,}={0,2}` | 疑似 base64 编码的证书/token |
| 12 | 邮箱+密码对 | `\w+@\w+\.\w+\s*[/:=]\s*["']?\w{4,}` | 邮箱后的疑似密码 |
| 13 | 环境变量硬编码 | `export\s+\w+_KEY\|export\s+\w+_SECRET\|export\s+\w+_TOKEN` | 不在 .env 而在脚本中的环境变量 |

### Info 级别（仅告知）

| 编号 | 模式 | 正则 | 说明 |
|------|------|------|------|
| 14 | 注释中 URL | `//.*http\|#.*http` | 注释中的外部 URL（可能暴露 endpoint） |

---

## 扫描流程

### 前置条件
- 无（纯文件扫描，离线可用，不调用外部 API）

### 执行步骤

1. **确定扫描范围**（默认全量，用户可指定路径）

2. **扫描**：对每个文件逐行匹配 14 种检测模式的 Regex

3. **过滤白名单**：
   - 已知的测试密钥（`test-key`, `example`, `placeholder`）
   - README 中的示例代码段
   - 注释中明确标注的示例

4. **风险分级**：按最高命中级别定级

5. **输出报告**：

```
📋 WorkBuddy 安全审计报告
━━━━━━━━━━━━━━━━━━━━━━
扫描时间: 2026-07-06 14:30
扫描范围: ~/.workbuddy/
文件扫描: 47 个
━━━━━━━━━━━━━━━━━━━━━━

🔴 CRITICAL (N 处)
  ├─ ~/.workbuddy/skills/xxx/SKILL.md:24  → API Key 模式匹配
  └─ 建议: 替换为环境变量引用 $API_KEY

🟡 HIGH (N 处)
  └─ ...

🟠 MEDIUM (N 处)
  └─ ...

ℹ️ INFO (N 处)
  └─ ...

━━━━━━━━━━━━━━━━━━━━━━
🟢 安全评级: [A/B/C/D/F]
建议: [摘要]
━━━━━━━━━━━━━━━━━━━━━━
```

### 安全评级定义

| 评级 | 条件 | 行动 |
|------|------|------|
| A 🟢 | 无 CRITICAL/High | 无需处理 |
| B 🟡 | High ≤ 3 处 | 下次维护时处理 |
| C 🟠 | High > 3 或 CRITICAL ≤ 2 | 建议近期处理 |
| D 🔴 | CRITICAL > 2 | 尽快处理 |
| F 🔴🔴 | CRITICAL > 5 或私钥泄露 | 立即处理 |

---

## 与现有体系联动

### 与 skill-maintenance 联动
skill-maintenance 的手动检查清单中新增一步："运行安全审计"。
调用方式：`Skill("workbuddy-security-audit")`，设扫描路径为 `~/.workbuddy/`。

### 与 evolution-core 联动
evolution-core 每 30 天巡检时，在执行步骤中插���安全扫描。如果发现 CRITICAL 或 F 级风险，在巡检报告中作为独立块报告。

### 与 proactive-protocol 联动
在 PostToolUse 自检中增加一条：写完 Bash/Python/Skill 文件后 → 对新文件执行快速安全扫描（仅扫描新增/修改的文件）。

---

## 自审清单

执行完本 Skill 后，检查以下内容：
- [ ] 报告中的每条检测结果都验证了误报率
- [ ] 误报已加入白名单（comment-based 或 known-false-positive）
- [ ] CRITICAL 结果已反馈用户确认处理
- [ ] 本 Skill 自身的 SKILL.md 不触发任何检测规则

---

## 重要限制

- **本 Skill 不发送数据到外部** — 纯本地离线扫描，不调用 API
- **不扫描二进制文件** — 仅文本/代码文件
- **误报容忍** — 证书示例代码、文档中的示例密钥会被白名单过滤，但仍可能有误报
- **不是实时监控** — 扫描是触发式/定时式，不是文件系统监听
