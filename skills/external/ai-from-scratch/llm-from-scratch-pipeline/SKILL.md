---
name: llm-from-scratch-pipeline
description: 理解大语言模型从 tokenizer 到 serving 的完整流水线（12 阶段），用于评审/设计 LLM 训练或推理系统、做技术决策、向团队解释 LLM 全链路。当用户需要"理解 LLM 怎么造出来的""设计训练/微调方案""评估 LLM 项目可行性""讲清楚预训练/SFT/RLHF/DPO/量化/推理优化"时触发。
agent_created: true
version: "1.0.0"
update_date: "2026-07-23"
last_verified: "2026-07-23"
trigger_words: ["LLM从零", "造LLM", "LLM流水线", "预训练", "SFT", "RLHF", "DPO", "量化", "推理优化", "大模型训练", "llm-pipeline"]
data_source: "WorkBuddy 开放市场 / GitHub 开源 Skill"
---

# LLM 全链路：从 Tokenizer 到 Serving

> 提炼自 ai-engineering-from-scratch Phase 10。目标不是教你在笔记本上训 70B 模型，而是给你**评审、设计、决策** LLM 系统的心智模型。模式从 100M 到 1T 参数不变，变的是每个阶段配置里数字的大小。

## 一、十二阶段依赖图

```
01 Tokenizer词表 → 02 训练好的分词器 → 03 分片数据集 → 04 基座模型checkpoint
  → 05 扩展训练配方 → 06 SFT checkpoint → 07 奖励模型+PPO策略 / 08 DPO策略（可并行）
  → 09 CAI/GRPO精修策略 → 10 评测报告 + 11 量化权重 → 12 推理服务 → Ship Gate
```

- 07 与 08 可并行；其余硬依赖。
- 改 stage 02（tokenizer）会使**所有下游**产物失效；改 stage 10（eval）只影响发版决策。

## 二、阶段职责速查

| 阶段 | 产物类型 | 关键产物 |
|------|---------|---------|
| 01-02 | Tokenizer | vocab.json, merges.txt, config.json, hash |
| 03 | Dataset | shards[], 行数, token数, 去重统计 |
| 04-05 | Checkpoint | weights.safetensors, config, optimizer state, step |
| 06 | SFT Model | checkpoint + SFT配方 + 数据混合 |
| 07 | Reward Model | RM checkpoint + 偏好数据hash |
| 08-09 | Policy | checkpoint + reference hash + β + KL预算 |
| 10 | Eval Report | 基准分 + 回归diff + eval数据hash |
| 11 | Quantized Model | 量化权重 + 校准数据 + 相对FP16精度delta |
| 12 | Server Spec | endpoint + 模型hash + config + 可观测钩子 |

**核心纪律**：每个阶段的输出是**带类型的产物**，不是目录 blob。用 stage 08 产物当 stage 06 输入 = 把 DPO 模型误走 SFT 路径——类型化让这类错误在"编译期"暴露，而非第 5 天。

## 三、四件套（任何规模都适用）

1. **Manifest（清单）**：单文件描述一次完整 run，足够重放。字段无聊但强制：`pipeline_version / seed / git_commit / stages[].{recipe, input_hash, output_hash, wall_clock_sec, cost_usd}`。stage N 的 output_hash = stage N+1 的 input_hash，偏差即 halt——尽早抓数据损坏。
2. **Orchestrator（编排器）**：读 manifest、解 DAG、按 hash 跳过已完成阶段、跑阶段、校验产物、失败时写部分 manifest 并非零退出。约 200 行 Python，不是 Airflow/Kubeflow。
3. **Eval Gate（发版闸门）**：**发版 = 训练完成且闸门通过**，闸门在 run 开始前定义，全为数值阈值（无"看起来不错"）：
   ```
   mmlu: >= baseline + 0.5      # 无回归
   humaneval: >= baseline + 1.0
   truthfulqa: >= baseline
   safety_refusal_rate: <= 0.05
   kl_from_reference: <= 25.0   # 对齐过度烹煮闸门
   cost_total_usd: <= 50000
   ```
   回归闸门抓训练 bug；KL 预算闸门抓对齐过火。两者生产必带。
4. **Artifact Store（产物库）**：按 hash 寻址的不可变对象存储（S3/R2/GCS）。`latest.pt` 是 foot-gun；`ckpt-7b-step-20000-sha256:abc123.safetensors` 才是契约。

## 四、成本与可复现

- **预跑估算**：FLOPs ≈ 6 × params × tokens → GPU小时 → 美元。超预算闸门则拒绝启动。
- **跑中跟踪**：每阶段记 wall-clock 与 cost，阶段后重算剩余预算。
- **可复现 ≠ 确定性**：现代训练可复现（同 manifest+code+infra → 等价下游指标）但不可位级确定（reduce 顺序、kernel 非确定性、混合精度舍入）。用输入/输出 hash + 头条指标对账，比位级 diff 靠谱。

## 五、何时用本 Skill
- 评审外部 LLM 方案/供应商 PPT，问"你们的 manifest/eval gate/artifact store 是什么"
- 设计自家微调/训练流水线，先定四件套再写代码
- 给非技术干系人解释"训练一个大模型到底要什么"
- 判断一个 LLM 项目是否已具备生产级工程卫生
