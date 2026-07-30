---
name: skill-auditor
description: 用 mattpocock/skills 的 writing-great-skills 失败模式词典，对用户级 Skill 集合做质量体检。当用户要求"审计 Skill""Skill 质量体检""检查 Skill 写法""给 Skill 做体检"时触发。输出结构指标 CSV + 逐条评级报告 + 优先级改进清单。
agent_created: true
last_verified: 2026-07-16
update_date: "2026-07-22"
data_source: "WorkBuddy 安装 / 自研"
version: "1.0.0"
trigger_words: ["skill", "auditor"]
---

# Skill 质量体检（skill-auditor）

用 **writing-great-skills**（mattpocock/skills）的方法论，对用户级 Skill 集合做系统性质量体检。
核心原则：Skill 的美德是**可预测性**——让 Agent 每次都走同一套流程，而非产出相同答案。

## 何时用
- 用户说"审计/体检/检查我的 Skill""Skill 写法质量""给 76 个 Skill 做体检"等。
- 也可由 `evolution-core` 定时巡检触发（推荐每月一次）。

## 审计 Rubric（10 维度 = 失败模式词典）
1. **完成判据** completion criterion：step 是否写明"怎样算做完"（可勾选 `- [ ]`）？缺 → premature completion
2. **Sprawl** 臃肿：总行数 >400 或词数 >6000，即使每行都"活"
3. **Sediment** 沉积：只加不改的过时冗余层（已废弃技能仍在、TODO 空壳、`价值：待补充`、版本史只加不改）
4. **Duplication** 重复：同一含义在多处出现（跨文件尤甚）
5. **No-op** 空操作：模型默认就 obey 的废话（"仔细"/"务必"/"be thorough"）
6. **Negation** 否定反噬：用禁止句 steering（"不要…"/"禁止…"/"never"）而非正向行为
7. **Leading words** 锚词：用预训练紧凑概念词锚定行为、兼作触发钩子
8. **渐进披露** progressive disclosure：reference 是否外推到子文件（context pointer），还是全内联
9. **调用模式** invocation：纯手工触发的技能应设 `disable-model-invocation: true`（user-invoked）省上下文；description 应前置锚词、每分支一词、无重复触发
10. **单一事实源** single source of truth：每含义仅一处权威定义，其余 `→` 引用
11. **反例与示例完整性** counter-example & example completeness：description 是否含"Use when / Don't use when"边界 + 真实调用示例？缺反例易误触发，缺示例可预测性差。参考 ai-agent-book 第 2 章"工具描述的艺术"：带边界反例 + 1~5 真实示例准确率 72%→90%。

| 等级 | 标准 |
|------|------|
| A | description 含"Use when / Don't use when" + ≥1 反例 + ≥1 真实示例（含具体参数） |
| B | 含"Use when" 或 有示例但无反例 |
| C | 仅有功能描述，无反例无示例 |
| D | 无 description 或仅一两句话 |

- 审计逻辑：`grep 'Don.t\\|不要\\|不建议\\|Use when' SKILL.md` + Examples 段落存在性检查。每缺一项扣一级。
- 优先级：先审 business domain P0 技能（CSS/售后/结算/外销等 20+ 个），其余做结构扫描。

## 执行步骤
### 1. 结构扫描（脚本，只读）
遍历 `~/.workbuddy/skills/**/SKILL.md`，提取指标 → CSV：路径、类别、行数、词数、has_description、invocation 模式、完成判据标记数、否定句命中、No-op 候选、reference 链接数、标题数/深度、description 摘要。
- 优先级分类：业务域核心=P0，自研通用/元=P1，导入/市场=P2。
- 阈值参考：行数>400 标 sprawl 嫌疑；ref_links=0 标渐进披露缺失；invocation 全 model-invoked 标上下文负载偏高。

### 2. 语义精审（分桶并行 Agent，只读）
按 P0/P1/P2 分桶，用 general-purpose 子代理并行读取 SKILL.md，按 10 维度给等级 A/B/C/D + 证据引用 + 改进建议。
- 必查项：空 `For AI Agents`/`Examples`/`Output` TODO 模板（沉积）；跨文件重复（破坏单源）；明文密码/凭据（安全，立即上报）；已废弃却强制写入（矛盾）。
- 每个子代理输出：`文件名 | 等级 | 关键问题(引证据) | 建议` + `SYSTEMIC PATTERNS` 段。

### 3. 汇总报告
写 `SKILL_AUDIT.md`：
- TL;DR（最该做的 5 件事，按风险/收益排序，安全类置顶）
- 方法论 + 等级定义
- 总览统计（总数/优先级分布/各失败模式命中数）
- 系统性病灶（8 条，每条映射失败模式 + 证据）
- 优先级改进清单（P0 立即 / P1 高 / P2 中）
- 重点技能逐条评级表
- 附：与 writing-great-skills 的对照启示

### 4. 交付
`present_files` 同时给出 `SKILL_AUDIT.md` 与指标 `CSV`。

## 关键纪律
- **只读扫描**：脚本与 Agent 均不得编辑任何 Skill 文件；报告只指出问题，修改动作交由用户/后续 Skill 执行。
- **安全零容忍**：发现明文密码/密钥立即在报告中标红并给出脱敏处理建议，不复述明文。
- **证据导向**：每条发现必须附文件路径+行号+原文片段，禁止空泛断言。
- **别过度**：P2 导入/市场类仅做结构扫描，不深审；novel-* 等生成物 stub 按设计如此，低优先级。

## 参考
- 失败模式词典来源：mattpocock/skills · `writing-great-skills` SKILL.md
- 关联 Skill：`evolution-core`（定时巡检触发）、`skill-maintenance`（执行整改）、`skills-router`（调用模式复核）
