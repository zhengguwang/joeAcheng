---
name: evolution-core
version: 2.0.0
description: 进化中枢 — Skill 自动化生命周期管理（调用追踪/定时巡检触发/废弃提示/知识蒸馏/Pattern-Key重复检测/Simplify-Harden Feed）。与 skill-maintenance（手动检查清单/模板）互补：evolution-core 负责自动化巡逻，skill-maintenance 负责人工深度审查。
  Feed）
trigger_words:
- 进化中枢
- Skill巡检
- Skill健康检查
- 知识蒸馏
- 调用追踪
- Pattern-Key
- 重复模式检测
- Simplify Hard
- 学习提升
- learnings
agent_created: false
update_date: '2026-07-16'
data_source: common-evolution-core | 2026-06-30
---

# 进化中枢 — 认知中枢 v2.0 的 Skill 生命周期管理者

> **职责**：维护整个 Skill 体系的活跃状态，确保知识体系持续进化
> **所属**：认知中枢 v2.0 体系

## 架构定位

```
L1 决策层 — PM 大脑（你）                    ← 最终决策者
L1.5 进化中枢（本 Skill）                    ← 自动维护，你负责判断
L2 路由层 — after-sales-knowledge           ← 智能路由中枢
L3 执行层 — 24 个独立 Skill                  ← 具体业务执行
L4 沉淀层 — 记忆文件 + Skill 索引 + .learnings/  ← 知识持续进化
```

## 核心功能

### 1. 调用追踪（自动）

每次调用任何 Skill 后，执行：
1. 读取 `SKILL_INDEX.md`
2. 更新该 Skill 的 `最后使用` 日期为今天
3. 将状态从 `INACTIVE` 改为 `ACTIVE`
4. 记录调用场景到当日工作日志

**示例**：
```
用户：帮我查京东完工数
→ 路由到 css-order-routing
→ 完成后更新 SKILL_INDEX: css-order-routing 最后使用 = 2026-06-09
→ 追加日志：2026-06-09.md "调用 css-order-routing，场景=查询京东完工数"
```

### 2. 定期巡检 + 置信度分析（每 30 天）

执行步骤：
1. 读取 `SKILL_INDEX.md`
2. 检查所有 Skill 的 `最后使用` 日期，计算使用频次
3. 给每个 Skill 打置信度标签（基于频次+活跃度）
4. 标记超过 30 天未使用的 Skill 为 `INACTIVE`
5. 向 PM 大脑报告：

#### 置信度评分标准

| 标签 | 条件 | 含义 |
|------|------|------|
| 🟢 高频 (Confidence ≥ 0.8) | 7 天内使用过 | 核心 Skill，积极维护 |
| 🟡 中频 (Confidence 0.5-0.7) | 8-30 天内有使用 | 按需使用，功能正常 |
| 🟠 低频 (Confidence 0.2-0.4) | 31-60 天内有使用 | 可能过时，建议审查触发词 |
| 🔴 衰减 (Confidence < 0.2) | 60 天以上未使用 | 废弃候选，需要确认 |

#### 置信度变化规则
- **上升**：被调用 → Confidence +0.1（上限 0.9）
- **下降**：超过 7 天未使用 → 每多 7 天 -0.1（下限 0.0）
- **重置**：用户主动使用 → 立即重置为 0.6（"再次启用"）
- **跨项目提升**：同一 Skill 在 2+ 工作区被调用 → Confidence +0.2

**报告模板**：
> 📋 **Skill 健康巡检报告**
> 
> 本次巡检日期：{date}
> 总 Skill 数：{count}
> 
> 🟢 高频使用（Confidence ≥ 0.8，7 天内）：
> - skill-a（最后使用：YYYY-MM-DD，置信度：0.9）
> - skill-b（最后使用：YYYY-MM-DD，置信度：0.8）
> 
> 🟡 中频使用（Confidence 0.5-0.7，8-30 天）：
> - skill-c（最后使用：YYYY-MM-DD，置信度：0.5）
> 
> 🟠 低频使用（Confidence 0.2-0.4，31-60 天）：
> - skill-d（最后使用：YYYY-MM-DD，置信度：0.3）
> 
> 🔴 衰减 / 建议废弃（Confidence < 0.2，60 天+）：
> - skill-e（最后使用：YYYY-MM-DD，置信度：0.1）
> 
> **建议行动**：
> - 确认废弃：skill-e（60 天+ 未使用）
> - 审查触发词：skill-d（31-60 天未使用，可能丢失触发场景）
> - 保持：其余 {count} 个 Skill 状态正常
> 
> > 📋 **.learnings/ 状态摘要**：
> > - LEARNINGS.md：X 条 pending（其中 Y 条 high 优先级）
> > - ERRORS.md：X 条 pending
> > - FEATURE_REQUESTS.md：X 条 pending

### 3. 废弃处理（人工确认）

- 只有 PM 大脑明确确认后，才执行删除
- 删除前：备份 Skill 目录到 `.workbuddy/memory/backups/`
- 删除后：更新 `SKILL_INDEX.md` 状态为 `DEPRECATED`
- 被废弃的 Skill 保留 90 天，可随时恢复

### 4. 定期蒸馏（每 90 天）

执行步骤：
1. 读取所有 `YYYY-MM-DD.md` 日志文件
2. 将有价值的内容归类到 `MEMORY.md`
3. 删除超过 90 天的日志文件
4. 更新 `MEMORY.md` 的索引

### 5. 结构化知识摄入（每次 Session — 从 .learnings/ 摄入）

从 `$HOME/.workbuddy/.learnings/` 摄入结构化学习条目，与 proactive-protocol 联动。

执行步骤：
1. 读取 `LEARNINGS.md` → 扫描 `Status: pending` 且 `Priority: high | critical` 的条目
2. 读取 `ERRORS.md` → 扫描 `Status: pending` 的条目
3. 读取 `FEATURE_REQUESTS.md` → 扫描 `Status: pending` 的条目
4. 汇总并向 PM 大脑报告："有 N 条待处理的 .learnings 条目"

### 6. Pattern-Key 重复模式检测（每次写入 .learnings/ 时）

配合 proactive-protocol 的"重复模式检测协议"，在每次 .learnings/ 有新写入时检查重复度。

执行步骤：
1. 搜索 `.learnings/LEARNINGS.md` + `ERRORS.md` 中同名 Pattern-Key
2. 匹配到 → 递增 Recurrence-Count，更新 Last-Seen，考虑升优先级
3. 未匹配到 → 创建新条目，Recurrence-Count: 1

提升判定条件（同时满足）：
| 条件 | 阈值 |
|:---|:---|
| Recurrence-Count | ≥ 3 |
| 跨不同任务 | ≥ 2 个独立任务 |
| 时间窗口 | 30 天内 |

满足提升条件 → 交由 PM 大脑确认是否提升到 MEMORY.md / SOUL.md / 抽 Skill

### 7. Simplify & Harden Feed（自动）

当 .learnings/ 中出现以下信号时，主动触发简化/硬化流程：
- 同一 Pattern-Key 的 Recurrence-Count ≥ 2
- 同一命令/工具重复报错
- PM 大脑手动触发 "简化/硬化" 命令

处理流程：
1. 搜索 `.learnings/` 中相关历史条目
2. 匹配到已有 Pattern-Key → 增量更新（递增计数 + 更新最后出现时间）
3. 未匹配到 → 创建新条目
4. 如果 Recurrence-Count ≥ 3 → 触发提升评估
5. 提升后更新原条目状态为 `promoted`

### 8. .learnings/ 健康检查（与技能巡检同步）

在每 30 天技能巡检时，同步检查：
- `LEARNINGS.md` 是否有超过 30 天未处理的 critical 条目
- `FEATURE_REQUESTS.md` 是否有过期/不再相关的条目
- `.learnings/` 目录是否存在（如果丢失 → 重建模板文件）

### 9. HOT/WARM/COLD 三阶降级策略（.learnings/ 条目自动升降级）

> 源自 Self-Improving + Proactive Agent (v1.2.16, ivangdavila) 的记忆分层设计。
> 核心思想：常用条目 HOT（始终加载），偶尔用 WARM（按需加载），过期 COLD（存档）。

#### 三阶定义

| 层级 | 容量 | 行为 | 位置 |
|:---|:---:|:---|:---|
| **HOT** | ≤ 10 条 | 始终加载（每次 Session 自动审查） | `.learnings/LEARNINGS.md` 顶部 |
| **WARM** | ≤ 30 条 | 按主题标签按需加载 | `.learnings/LEARNINGS.md` 中部 |
| **COLD** | 不限 | 仅明确查询时加载 | `.learnings/archive/` |

#### 自动升降级规则

| 事件 | 操作 |
|:---|:---|
| 同一条目 **3 次应用成功（7 天内）** | 升级：COLD → WARM 或 WARM → HOT |
| 同一条目 **30 天未引用** | 降级：HOT → WARM |
| 同一条目 **90 天未引用** | 降级：WARM → COLD（移动到 `.learnings/archive/`） |
| HOT 区超容（> 10 条） | 移除最低优先级的条目到 WARM |

#### 组织方式

```
LEARNINGS.md
├── [HOT 区] 第 1-10 条     ← 高价值、反复使用的教训
├── [WARM 区] 第 11-40 条   ← 偶尔使用、按需加载
└── [COLD 区标记] → 链接到 archive/

archive/
├── 2026-01-15_LRN-001.md
├── 2026-02-20_LRN-003.md
└── ...
```

在 `LEARNINGS.md` 中用标题分隔：

```markdown
## — HOT 区（高优先级，始终加载）—

## LRN-20260617-001 best_practice: 先写文件再回复
...

## — WARM 区（中优先级，按需加载）—

## LRN-20260615-002 correction: 使用 pnpm 而非 npm
...

> 查看 COLD 存档：`.learnings/archive/`
```

## 10. Instinct 本能学习模型（参考 continuous-learning-v2）

> 整合自 affaan-m/ECC continuous-learning-v2 的 instinct-based 学习架构。
> 核心思想：从每一次会话中自动提取原子化的"本能（instinct）"行为单元，累积置信度后进化成完整 Skill。

### 10.1 Instinct 模型定义

一个 instinct = **一个触发器 + 一个动作 + 置信度评分**

```
# instinct 示例
trigger: "当编写新功能时"
action: "优先使用函数式风格而非类式"
confidence: 0.7     # 0.3-0.9
domain: "code-style" # 领域标签
scope: project       # project 或 global
```

**属性说明：**
- **原子化** — 一个触发器，一个动作
- **置信度加权** — 0.3（试探性）、0.5（适度）、0.7（强推荐）、0.9（接近确定）
- **领域标签** — code-style, testing, git, debugging, workflow, sql, etc.
- **证据驱动** — 追踪哪些观察创建了它
- **作用域** — project（项目级）或 global（全局级）

### 10.2 观察 vs 分析的分离（核心架构理念）

这是 continuous-learning-v2 最关键的架构洞察：

| | v1（旧方式）| v2（推荐方式）|
|---|-----------|-------------|
| **观察** | Skill 层（概率性 ~50-80%） | Hook 层（100% 可靠） |
| **分析** | 主线程中做 | 后台代理做（Haiku） |
| **粒度** | 完整 Skill | 原子 instinct |
| **存储** | 全局 | 项目隔离 + 全局提升 |

**对现有进化中枢的增强建议：**
- 写入 `.learnings/` 使用 PreToolUse/PostToolUse 级别的确定性捕获（而非依赖于 Skill 调用后更新）
- 分析（Pattern-Key 检测、重复模式）与写入分离到不同步骤

### 10.3 本能进化路径

```
Instincts → 聚类 → Skill / Command / Agent
```

- `/evolve`：将相关本能聚类为完整技能（已有 evolution-core 的 Simplify-Harden 对应此功能）
- `/promote`：将项目级本能提升为全局级

### 10.4 项目隔离机制（v2.1 增强）

| 作用域 | 存储位置 | 行为 |
|--------|---------|------|
| **project** | 项目 `.workbuddy/memory/.learnings/` | 只在该项目内生效 |
| **global** | `~/.workbuddy/.learnings/` | 所有项目共享 |

**提升条件：** 同一 instinct 出现在 2+ 项目且平均置信度 ≥ 0.8 → 自动推荐提升为全局

### 10.5 置信度变化规则

| 事件 | 置信度变化 |
|------|-----------|
| 模式被重复观察到 | 增加 |
| 用户未纠正建议的行为 | 增加 |
| 用户明确纠正该行为 | 减少 |
| 长时间未观察到该模式 | 减少 |
| 出现矛盾证据 | 减少 |

---

### 11. PreAct 验证闸门（质量门禁）

> 参考 ai-agent-book 第 8 章 PreAct (arXiv:2606.17929)：存前验证，防止坏知识/Skill 被自动复用传播。

在以下操作前必须经过验证闸门：
- 将 .learnings/ 提升为 Skill
- 将工作流录制为自动化工具
- 将 Pattern-Key 提升到 MEMORY.md / SOUL.md
- PM 大脑主动触发 "验证" 命令

**验证流程（5 步闸门）：**

```
1. ⚪ 模拟执行：在新环境/工作区重放目标流程
2. ⚪ 自动验证：评判器（judge）确认真实成功，非"空字段假成功"
3. ⚪ 权威源检查：经验来源能否追溯到原始成功轨迹
4. ⚪ 安全扫描：检查路径穿越、命令注入、敏感信息泄露
5. 🟢 通过 → 进入创建流程
   🔴 失败 → 回退并标记"质量校验未过"到 .learnings/ 对应条目
```

**闸门规则：**
- 验证失败 3 次的模式直接标记 `SUSPICIOUS`，不再自动推荐提升
- **存前验证（PreAct 严格模式）**：重置环境从头回放，评判器确认真做成才存入知识库
- 所有闸门日志追加到 `.learnings/ERRRORS.md`（加 `gate: failed` 标签）
- 与 `skill-auditor` 联动：验证失败的模式纳入下次审计清单

---

### 12. 三产物分流决策表（知识/工具/Skill 创建判据）

> 参考 ai-agent-book 第 8 章"外部化三产物"：纯事实→知识库；常用+参数复杂→代码；常变+策略→Skill。

当系统识别到可复用的经验/模式时（Pattern-Key Recurrence-Count ≥ 2），按以下决策树判断沉淀形态：

| 输入特征 | 推荐形态 | 示例 |
|---------|---------|------|
| 纯事实（谁、什么、多少、何时） | 知识库（MEMORY.md / fault-knowledge-base） | "客户 X 的收费标准是 Y" |
| 常重复、参数明确、不变的操作 | 代码工具（Python/SQL 脚本） | "每日结算数据导出" |
| 常变、涉及策略判断、多分支逻辑 | Skill（SKILL.md + 执行器） | "结算审核规则" |
| 一次性调试/排查 | 日志条目，不沉淀 | "今天排查的某个奇怪 bug" |

**触发条件：**
- Pattern-Key Recurrence-Count ≥ 2 时自动执行
- PM 大脑手动触发 `/evolve` 命令

**输出格式：**
```markdown
## 分流推荐

推荐形态：[知识库 / 代码工具 / Skill / 不沉淀]

原因：[具体分析：是事实/重复操作/策略判断/一次性]

建议操作：[如"写入 fault-knowledge-base"、"创建为 xxx Skill"等]
```

---

## 自动化规则

| 触发条件 | 动作 | 通知 PM 大脑 |
|---------|------|-------------|
| 调用任何 Skill | 更新索引 + 日志 + 置信度+0.1 | 不通知 |
| 30 天未使用的 Skill 累积 ≥ 5 个 | 生成巡检报告（含置信度分析） | 立即通知 |
| 60 天未使用的 Skill | 标记建议废弃 + 置信度<0.2 | 等待确认 |
| 置信度从 0.8 降至 0.5（连续 3 次巡检） | 标记"老化中"，建议审查 | 通知 |
| 置信度从 0.2 回升至 0.6+ | 标记"重新激活"，移除废弃候选 | 通知 |
| 90 天蒸馏周期 | 日志归集 | 通知结果 |
| .learnings/ 有新的 pending 条目 | 读取并汇总 | 通知 |
| 同一 Pattern-Key ≥ 3 次 | 触发提升评估 | 等待确认 |
| 每次巡检 | 同步检查 .learnings/ 健康 | 通知结果 |
| 条目 3 次应用成功（7 天内） | WARM → HOT 升级 | 不通知 |
| 条目 30 天未引用 | HOT → WARM 降级 | 通知 |
| 条目 90 天未引用 | WARM → COLD 归档（移至 archive/） | 通知 |

## Skill 索引文件

路径：`.workbuddy/memory/SKILL_INDEX.md`

该文件由进化中枢自动维护，PM 大脑可定期审查。

---

## 使用示例（Examples）

### 示例 1：调用追踪（自动执行）
```
用户：帮我查京东完工数
  → 路由到 css-order-routing
  → 执行完成后，evolution-core 自动：
    1. 读取 SKILL_INDEX.md
    2. 更新 css-order-routing 的 `最后使用` = 2026-06-15
    3. 状态改为 ACTIVE
    4. 追加日志：`- 调用 css-order-routing，场景=查询京东完工数`
```

### 示例 2：定期巡检（每 30 天）
```
进化中枢定时触发：
  → 读取 SKILL_INDEX.md
  → 检查所有 Skill 的 `最后使用` 日期
  → 标记超过 30 天未使用的为 INACTIVE
  → 生成巡检报告，向 PM 大脑报告
```

### 示例 3：知识蒸馏（每 90 天）
```
进化中枢定时触发：
  → 读取所有 YYYY-MM-DD.md 日志
  → 将有价值的内容归类到 MEMORY.md
  → 删除超过 90 天的日志文件
  → 通知 PM 大脑蒸馏结果
```

---

## 输出格式（Output）

### 巡检报告
```markdown
## Skill 健康巡检报告

**巡检日期**：2026-06-15
**巡检范围**：全部 66 个 Skill

| Skill 名称 | 最后使用 | 置信度 | 频次 | 状态 | 建议 |
|-----------|---------|--------|------|------|------|
| `css-order-routing` | 2026-06-15 | 🟢 0.9 | 高频 | ACTIVE | 正常 |
| `xxx` | 2026-05-01 | 🟠 0.3 | 低频 | INACTIVE | 考虑废弃或补充触发词 |
| `yyy` | 2025-12-01 | 🔴 0.0 | 衰减 | INACTIVE | 废弃候选 |

**操作记录**：
- 置信度上升：12 个 Skill
- 置信度下降：3 个 Skill（已标记老化）
- 标记 INACTIVE：3 个
- 生成废弃报告：1 个
- 更新 SKILL_INDEX.md：已完成
```

### 废弃确认请求
```markdown
## Skill 废弃确认

以下 Skill 已超过 60 天未使用，建议废弃：

1. `old-skill-a`（最后使用：2026-04-10）
2. `old-skill-b`（最后使用：2026-03-20）

**废弃前将执行**：
- 备份到 `.workbuddy/memory/backups/`
- 更新 SKILL_INDEX.md 状态为 DEPRECATED
- 保留 90 天，可随时恢复

**请确认是否废弃以上 Skill？**
```

---

## For AI Agents

1. **调用追踪是强制的**：每次调用任何 Skill 后，必须执行追踪四步（更新索引 + 日志），不可跳过
2. **巡检不要误删**：标记 INACTIVE 前，先检查 `last_used` 字段是否真的超过阈值
3. **废弃必须人工确认**：只有 PM 大脑明确确认后，才执行删除（进化中枢不负责任意删除）
4. **备份在删除前**：删除 Skill 前必须备份到 `.workbuddy/memory/backups/`，避免误删无法恢复
5. **蒸馏要及时**：日志文件超过 90 天未清理 → 立即蒸馏到 MEMORY.md，避免进化中枢判断失误
6. **索引与磁盘同步**：如果发现 SKILL_INDEX.md 与磁盘实际文件不一致，先重建索引（`python build_registry.py`）
7. **.learnings/ 摄入是新数据源**：每次 Session 检查 `.learnings/` 的高优先级条目，作为进化中枢的输入
8. **Pattern-Key 是去重核心**：写入 .learnings/ 前先搜索同名 Pattern-Key，避免重复条目
9. **提升确认后再执行**：检测到 Recurrence-Count ≥ 3 只是"建议提升"，需 PM 大脑确认后才提升
10. **简化硬化的阈值**：同一模式出现 3 次再考虑提升，避免过度工程

---

*进化中枢 v2.0.0 | 2026-06-17 | 新增 Pattern-Key 重复检测 / Simplify-Harden Feed / .learnings 结构化摄入 / 健康同步检查 / HOT-WARM-COLD 三阶降级策略*