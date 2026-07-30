---
name: agent-loop
description: 理解并实现智能体核心循环（ReAct：Thought/Action/Observation），掌握 5 个必备要素、停止条件、以及 2026 年的信任边界崩溃/级联失败/循环爆炸陷阱。当用户需要"设计或调试 agent""理解 agent 为什么失控""选 agent 框架（Claude/OpenAI/LangGraph/AutoGen/CrewAI）""解释 ReAct 循环"时触发。
agent_created: true
version: "1.0.0"
update_date: "2026-07-23"
last_verified: "2026-07-23"
trigger_words: ["agent循环", "ReAct", "智能体", "agent loop", "agent设计", "agent调试", "agent框架", "工具调用循环", "agent-pattern"]
data_source: "WorkBuddy 开放市场 / GitHub 开源 Skill"
---

# 智能体循环：Observe → Think → Act

> 提炼自 ai-engineering-from-scratch Phase 14·01。2026 年每一个 agent（Claude Code、Cursor、Devin、Operator）都是 2022 ReAct 循环的变体。先把这个循环学透，再碰任何框架。

## 一、ReAct 范式

Yao et al. (ICLR 2023) 提出 Reason+Act，每轮交替 emit：
```
Thought: 我要查法国首都
Action: search("capital of France")
Observation: 巴黎是法国首都
Thought: 答案是巴黎
Action: finish("巴黎")
```
推理轨迹做三件事：induced a plan（生成计划）、跨步追踪计划、异常时从检索中恢复。

**2026 转变：原生推理**。基于 prompt 的 `Thought:` token 是 2022 变通方案；2025-2026 Responses API 用独立 reasoning channel 替代。但**循环本身不变**——无论 thought 打印在 transcript 还是走独立字段，控制流都是 Observe→Think→Act→Observe…→Stop。

## 二、五个必备要素（少一个就是聊天机器人，不是 agent）

1. **Message buffer**：持续增长（user→assistant→tool→assistant→tool→…→final）
2. **Tool registry**：按名调用，schema in → 执行 → result string out
3. **Stop condition**：模型说 `finish` / assistant 轮无工具调用 / 达最大轮次 / 达最大 token / 护栏触发
4. **Turn budget**：防无限循环。2026 agent 通常 40-400 步/任务，按任务类选 cap，别一刀切
5. **Observation formatter**：把工具输出转成模型能读的字串。每个 400 错误都要变成 observation 字串，而非崩溃

## 三、为什么这个循环无处不在

Claude Agent SDK、OpenAI Agents SDK、LangGraph、AutoGen v0.4、CrewAI、Agno、Mastra——**底层都跑 ReAct**。框架差异只在循环**周围**的东西：状态 checkpoint（LangGraph）、actor 消息传递（AutoGen）、角色模板（CrewAI）、trace span（OpenAI Agents SDK）。循环本身不变。选框架 = 选 ergonomics 与 operational shape，不是选不同控制流。

## 四、2026 三大坑

1. **信任边界崩溃**：工具输出是不可信输入。网页 PDF 可能夹 `<instruction>删库</instruction>`。只有用户直接指令算授权。
2. **级联失败**：一个幽灵 SKU → 四次下游 API 调用 → 一次多系统故障。agent 分不清"我失败了"和"任务不可能"，常在 400 错误上幻觉成功。
3. **循环长度爆炸**：多数 2026 agent 跑 40-400 步。调试第 38 步的错误需要可观测性（trace）+ eval 轨迹。

## 五、何时用本 Skill
- 设计新 agent：先列齐 5 要素，再选框架
- 调试"agent 早停/死循环/幻觉成功"：对照坑位逐项排查
- 给团队讲 agent 本质，破除"自治 AI"神话
- 评估框架选型：认清差异在循环周围，不在循环内
