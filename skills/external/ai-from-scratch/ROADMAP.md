# ai-engineering-from-scratch — 提炼产出路线图

> 源仓库：https://github.com/rohitg00/ai-engineering-from-scratch （503 课 / 20 阶段 / ~314h，MIT）
> 提炼方式：**提炼式学习**，非全 503 课复刻。聚焦 Boss 相关的 Phase 10–16，读取课件 `docs/en.md` + `code/` + `outputs/`，产出可直接用的 WorkBuddy Skill。
> 提炼日期：2026-07-23

## 已提炼阶段 → 产出 Skill

| 阶段 | 主题 | 读取的关键课 | 产出 Skill |
|------|------|------------|-----------|
| Phase 10 | LLMs from scratch | 13-building-complete-llm-pipeline（+01-12 结构） | `llm-from-scratch-pipeline` |
| Phase 13 | Tools & Protocols | 06-mcp-fundamentals, 07-building-an-mcp-server | `mcp-server-build` |
| Phase 14 | Agent Engineering | 01-the-agent-loop | `agent-loop` |
| Phase 16 | Multi-agent & Swarms | 05-supervisor-orchestrator-pattern | `multi-agent-orchestration` |

## 每个 Skill 覆盖的原课工件
- `llm-from-scratch-pipeline` ← 原课意图产出 `outputs/skill-*`（pipeline 编排器/清单/闸门）；本 Skill 固化为"评审+设计 LLM 系统"心智模型
- `mcp-server-build` ← 原课 `outputs/skill-mcp-server-scaffolder.md` + `skill-mcp-handshake-tracer.md`；合并为搭建+安全一体 Skill
- `agent-loop` ← 原课 `outputs/skill-agent-loop.md`；保留 ReAct 五要素+2026 陷阱
- `multi-agent-orchestration` ← 原课 `outputs/skill-supervisor-designer.md`；保留 supervisor 模式+部署清单

## 未提炼（仅标注，供后续拓展）
- Phase 11 LLM Engineering（推理优化/RAG/向量库）
- Phase 12 Multimodal AI（视觉/音频跨模态）
- Phase 13 余下安全课（08-20：MCP transports/security/OAuth2.1/A2A/OTel）
- Phase 14 余下（memory: MemGPT/Mem0、planning、LangGraph/AutoGen/CrewAI/Claude SDK 实战）
- Phase 15 Autonomous Systems、Phase 16 余下（communication protocols/handoffs/consensus/swarm optimization/MARL）
- Phase 17-19（生产基建/伦理对齐/顶石）——与 Boss 当前工作距离较远

## 使用建议
- 这 4 个 Skill 已装入 `~/.workbuddy/skills/external/ai-from-scratch/`，触发词见各 SKILL.md。
- 想继续拓展：按需读对应阶段 `phases/<phase>/<lesson>/docs/en.md`，照同样结构补 Skill。
- 源仓库已克隆在 `vendor/ai-engineering-from-scratch/`，可读 `code/` 拿可运行示例。
