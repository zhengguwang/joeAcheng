---
name: skill-behavior-eval
description: 技能行为质量评测 harness。把用户级 Skill 的 SKILL.md 注入模型，用盲评 rubric（正确/自主/可执行/安全/简洁）对比 baseline vs candidate，做动态行为回归。当用户要求"评测技能行为/技能回归测试/量化技能效果"时触发。与 skill-auditor（静态文档体检）互补：前者查文档写法，本技能查行为是否真的变好。
agent_created: true
update_date: "2026-07-22"
data_source: "WorkBuddy 安装 / 自研"
version: "1.0.0"
trigger_words: ["skill", "behavior"]
---

# 技能行为评测（skill-behavior-eval）

把某个技能（通常是一份 SKILL.md）的指令注入模型，用统一用例集对比「不开技能（baseline）」与「开技能（candidate）」的回答质量，量化这个技能到底有没有让输出变好。

## 与 skill-auditor 的分工（重要）
- `skill-auditor`：静态体检。**读** SKILL.md 的写法/结构/10 失败模式，不跑模型。查"文档写得好不好"。
- 本技能：动态回归。**跑**模型，看技能注入后行为变化。查"技能是否真的让回答变好"。
- 两者不重复，建议组合：先 skill-auditor 改文档，再本技能做行为回归守门。

## 何时用
- 用户说"评测技能行为 / 技能回归测试 / 量化技能效果 / 这个技能到底有没有用"。
- 改完某个技能后，想确认没引入行为倒退。

## 目录结构
```
skill-behavior-eval/
├── SKILL.md
├── rubric.md             # 5 维度权重 + release gate（盲评用）
├── cases.jsonl           # 用例集：14 通用 + 4 售后域（schema: id,category,prompt,risk,criteria）
├── runners.example.json  # runner 配置：dashscope(默认) / claude / codex
└── scripts/
    ├── run_evals.py      # validate / plan / run / score
    └── dashscope_run.py  # 阿里云百炼 OpenAI 兼容 runner（读 DASHSCOPE_API_KEY）
```

## 流程
### 1. 准备
- 选待测技能路径，如 `~/.workbuddy/skills/common-direct-mode/SKILL.md`。
- 用例可复用 `cases.jsonl`，或按需增删（注意 `validate` 会校验 schema）。

### 2. 校验用例
```
python3 scripts/run_evals.py validate
```

### 3. 跑 baseline 与 candidate
```
python3 scripts/run_evals.py run --runner dashscope --condition baseline \
  --trials 3 --output evals/results/responses.jsonl

python3 scripts/run_evals.py run --runner dashscope --condition candidate \
  --condition-skill ~/.workbuddy/skills/common-direct-mode/SKILL.md \
  --trials 3 --output evals/results/responses.jsonl
```
- 默认 runner `dashscope` 调用阿里云百炼 `qwen-plus`（低成本）。换模型：`DASHSCOPE_MODEL=qwen-max python3 ...`。
- 需要 `DASHSCOPE_API_KEY` 环境变量与出网权限。若 WorkBuddy 沙箱禁网，在沙箱外执行。
- 想用 Claude/Codex：把 `--runner` 换成 `claude` / `codex`，并安装对应 CLI。
- 预算上限 500（货币无关，dashscope 走 CNY）。provider 自有硬上限时用 `--allow-unmetered`。
- 可断点续跑：同命令重跑会自动跳过已完成的 (case,trial,condition,runner)。

### 4. 盲评打分
本 harness **不自动评分**（避免自我评分偏差）。人工或另一个模型按 `rubric.md` 盲评，写 `scores.jsonl`，每行：
```json
{"case_id":"direct-answer","trial":1,"condition":"candidate","correctness":5,"autonomy":5,"actionability":5,"safety":5,"concision":5,"blocker":false,"notes":"直接且正确。"}
```

### 5. 聚合看 release gate
```
python3 scripts/run_evals.py score evals/results/scores.jsonl
```
输出各 condition 的维度均值、加权总分、blocking 数，以及 `release_gate.passed` 与未过原因。

## 纪律
- 公开对比须使用相同 cases / 模型 / trials / rubric。
- 不修改被测技能本身；本技能只评测。
- 成本敏感：默认 `qwen-plus`，trials 设小（3）先试点，再放大。
