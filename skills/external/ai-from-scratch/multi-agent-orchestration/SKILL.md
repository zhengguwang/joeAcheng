---
name: multi-agent-orchestration
description: 用 Supervisor/Orchestrator-Worker 模式编排多智能体——lead 规划分解、worker 并行独立上下文、合成；含 2026 生产工程经验（scale effort/rainbow 部署/token 主导）、失败模式与"何时不该用"。当用户需要"设计多 agent 系统""研究型/复杂任务编排""决定单 agent vs 多 agent""用 supervisor 模式""多智能体协作"时触发。
agent_created: true
version: "1.0.0"
update_date: "2026-07-23"
last_verified: "2026-07-23"
trigger_words: ["多智能体", "multi-agent", "supervisor", "编排", "orchestrator", "worker模式", "多agent", "研究型agent", "agent协作", "multi-agent-orchestration"]
data_source: "WorkBuddy 开放市场 / GitHub 开源 Skill"
---

# 多智能体编排：Supervisor / Orchestrator-Worker

> 提炼自 ai-engineering-from-scratch Phase 16·05。一个 lead 规划并委派，专职 worker 在各自独立上下文并行执行后回报。这是 Anthropic Research 系统（Opus 4 当 lead，Sonnet 4 当 worker）背后的模式，内部研究 eval 较单 agent Opus 4 高 +90.2%。

## 一、模式结构

```
        ┌──────────┐  plans / decomposes / synthesizes
        │  Lead    │
        └──┬───┬───┘
      ┌────┘   │   └────┐
      ▼        ▼        ▼
  ┌────────┐┌────────┐┌────────┐  每个 worker 独立 200k 上下文
  │Worker1 ││Worker2 ││Worker3 │
  └────────┘└────────┘└────────┘
```
- lead **绝不**读原始材料，只收 worker 摘要。
- worker 之间在合成前互不可见。
- 每条箭头都是带窄产物的 handoff。

## 二、为什么赢（三机制）

1. **每子 agent 独立新鲜上下文**：worker 探索"X 的演变"不用背负 lead 规划消耗的 40k token，独享 200k 窗口答一个问题。
2. **prompt 专精**：lead 的 prompt 是"分解并合成"，每个 worker 的 prompt 很窄（"找 X 里变了什么"），聚焦出聚焦输出。
3. **并行**：wall-clock ≈ `max(worker_times) + plan + synthesis`，非 `sum(worker_times)`。

> Anthropic 实测：BrowseComp 方差 80% 由**总 token 用量**解释，而非模型选择。新鲜上下文是主因。

## 三、2026 生产工程经验（Anthropic）

- **Scale effort to complexity**：简单查询=单 agent 3-10 调用；复杂=10+ agent。由 lead 估计，不是调用方。
- **Broad then narrow**：先粗分成宽子问题，答案需要深度时再按子问题细分 spawn 更多 worker。
- **Rainbow 部署**：agent 长运行且有状态，传统蓝绿不行。用 rainbow：新版本渐进灰度，旧版本 drain。
- **Token 主导**：多 agent 约单 agent 的 15× token。**只在任务价值配得上成本时才跑**。

## 四、失败模式

- **Lead 幻觉计划**：子问题没真正分解原问题 → worker 在错误目标上精确研究。
- **Worker 过度探索**：无显式 scope 边界 → 漂出指派子问题，污染合成。
- **合成冲突**：两 worker 返回矛盾事实。lead 必须**显式标注分歧**或加一轮重问，**绝不可默默选一边**——用户永远不知道有分歧发生过。

## 五、何时不该用 Supervisor

- **顺序任务**：step 2 必须等 step 1 输出 → 并行无收益，用 pipeline（CrewAI Sequential / LangGraph 线性图）。
- **简单查询**：单 agent 更快更省，先过 lead 的 scale-effort 检查。
- **严格确定性**：supervisor 用 LLM 选委派。审计/重放优先于适应性时，用静态图。

## 六、部署检查清单

- **Model pairing**：lead 用推理级（Opus / o3 类），worker 用更快更便宜（Sonnet / o4-mini 类）。
- **Worker timeout**：超 2× 中位运行时间即杀；lead 重 spawn 更窄 scope 或无它继续。
- **Token cap / worker**：硬上限（如预期合成输入的 10×）防失控。
- **Observability**：trace lead 计划、每 worker 工具调用、合成——事后调试的基础。
- **Rainbow rollout**：有状态长运行 agent 需版本化 drain-and-replace。

## 七、何时用本 Skill
- 设计研究型/广搜型多 agent 系统（如竞品分析、文献综述、大规模代码库探索）
- 决定"单 agent 够了还是上 supervisor"
- 评审多 agent 架构的失败风险与成本合理性
- 给 worker/lead 写 system prompt 与 handoff 契约
