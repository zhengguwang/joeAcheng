---
name: "skills-router"
version: "1.3.0"
description: "多领域路由中枢 — 汇总所有领域路由中枢和通用技能的入口，判断问题领域并加载对应路由中枢。支持静态路由 + 动态发现双模式。"
trigger_words: ["技能路由", "多领域路由", "路由中枢", "找 Skill"]
agent_created: true
update_date: "2026-07-15"
data_source: "自研多领域路由中枢方案"
last_verified: "2026-07-16"
---

# 多领域路由中枢

> 🧭 **你是所有领域的入口路由器。你的职责是先做静态路由匹配，若未命中则调用 `skill-discovery` 做动态发现。**

---

## 使用方式

> **⚠️ 强制前置检查：协作档案必须先于任何业务路由加载**

**Step 0 — 协作档案前置检查（硬性规则，不可跳过）**

在匹配任何业务路由之前，必须先判断当前任务是否为**协作事项**（可交付产出的任务，如方案设计、代码开发、数据分析、文档生成、HTML/UI 制作等）。

判断依据：
- 用户请求最终会产出一个**可交付的产物**（文件、方案、数据、代码、页面）→ 是协作事项
- 纯粹问问概念、闲聊、查个简单信息 → 不是协作事项

**判定为协作事项后**：
1. **立即加载 `collaboration-archive` skill**，完成前置记录
2. 至少记录一条前置 note（可通过 notesmd-cli 或直接调用 `collaboration-archive` 的流程）
3. **记录完成后再执行 Step 1 的业务路由**

**判定为简单问答时**：跳过 Step 0，直接进入 Step 1

> 🚨 **血泪教训**：已因跳过此步骤导致协作事项遗漏记录 4 次。此规则为硬闸门，不以任何理由跳过（包括 Plan 模式、Craft 模式、任务紧急、用户未提及等）。

**Step 1 — 静态路由**：用户提问 → 匹配下方「领域路由表」→ 命中则直接加载对应 Skill
**Step 2 — 动态发现**：未命中或置信度 < 0.7 → 调用 `skill-discovery` → 按置信度处理（见下方协议）
**Step 3 — 缓存更新**：动态发现命中后，将会话级补充到路由表（下次直接静态命中）

---

## 动态发现协作协议

> 当静态路由无法匹配时，按以下流程处理：

```
静态路由匹配？
  ↓ YES → 直接加载对应 Skill
  ↓ NO
  → 调用 skill-discovery
  → 返回 Top-5 匹配结果（含置信度）
  → 置信度 >= 0.7  → 自动加载该 Skill
  → 置信度 0.4-0.7 → 向用户确认后加载
  → 置信度 < 0.4 → 告知用户"未找到相关 Skill"
```

### 动态发现后的处理

- 如果 `skill-discovery` 发现了新的匹配 Skill，**立即将其补充到本文件的「领域路由表」**（会话级缓存，不需要修改磁盘文件）
- 如果同一个问题被动态发现多次，在下次对话时**直接加入静态路由表**（修改磁盘上的 SKILL.md）

---

## 领域路由表

> **前置说明**：以下所有业务路由在执行前，必须先经过「使用方式.Step 0」的协作档案前置检查。

| 用户问题特征 | 所属领域 | 加载路由中枢 / Skill |
|-------------|---------|----------------------|
| 工单/结算/扣罚/网点/配件/辅材/三包/客服 | 售后领域（CSS） | `after-sales-knowledge` |
| 代码查询/代码路径/哪个类/哪个文件/代码实现/调用链/代码关系/代码定位 | 通用技能 | `graphify-query` |
| 报价/订单/BOM/出货/报关/收款/中信保/客商 | 外销领域（OMS） | `outer-sales-knowledge` |
| 互联网平台读取/搜索（Twitter/YouTube/Reddit等） | 通用技能 | `common-agent-reach` |
| AI API接入/问题排查/生图/生视频 | 通用技能 | `common-agnes-ai-support` |
| 产品经理方法论/需求优先级/发现周期/策略 | 通用技能 | `common-pm-skills` |
| 认知中枢搭建/知识体系搭建/Skill 体系搭建方法论 | 通用技能 | `common-pm-knowledge-system` |
| 运行记忆查询/帮我记住/图扩散搜索/自检修复 | 通用技能 | `cognitive-core` |
| 工作履历/汇报总结/协作记录 | 通用技能 | `collaboration-archive` |
| 视频分镜脚本/场景检测/色彩分析 | 通用技能 | `common-video-script-generator` |
| 流程图解析/drawio | 通用技能 | `common-drawio-parser` |
| 知识整合/重复知识去重 | 通用技能 | `common-knowledge-merger` |
| Skill维护/巡检/废弃检测 | 通用技能 | `common-skill-maintenance` |
| 进化中枢/调用追踪/定期巡检 | 通用技能 | `common-evolution-core` |
| 深度思考/结构化思考/方案设计前推理 | 通用技能 | `cuinian` |
| HTML/UI/前端设计（强制） | 通用技能 | `impeccable` → 代码级前端规范 |
| 高保真设计原型/5维评审/动画演示 | 通用技能 | `huashu-design` → 设计稿原型生成 |
| 前端设计品质提升/反AI味 | 通用技能 | `taste-skill` → 设计品质约束规则 |
| 软件CLI化/生成CLI | 通用技能 | `CLI-Anything` |
| AI生成PPT/演示文稿 | 通用技能 | `html-presentation` |
| Office文档生成/处理（Word/Excel/PPT/模板合并） | 通用技能 | `officecli` |
| 技术图表/架构图/流程图/时序图/数据流 | 通用技能 | `archify` |
| 生成图片/生成视频/图片编辑 | 通用技能 | `agnes-image-video` |
| Obsidian笔记/知识库/走查笔记/Obsidian vault操作 | 通用技能 | `obsidian` |
| 条码履历查询/产品追溯/条码SN查询 | 通用技能 | `mysql-vwll` |
| 网页访问/浏览器操作/联网搜索/页面内容抓取 | 通用技能 | `web-access` |
| HTML编辑/修复/预览/调整 | 通用技能 | `html-mender` |
| 文档解析/PDF提取/发票识别/MinerU文档引擎 | 通用技能 | `mineru` |
| 文件转Markdown/PDF转Markdown/内容提取 | 通用技能 | `markitdown` |
| 数据库查询/SQL查询/查数据库/dospaas查询/售后数据库/执行SQL | 通用技能 | `css-db-connect` |
| 同步 workbuddy/多电脑共用/跨设备同步 workbuddy 配置/备份 workbuddy | 通用技能 | `workbuddy-sync` |

---

## 领域架构

> 📁 **按需读取**：完整领域子 Skill 清单见 [references/domain-architecture.md](references/domain-architecture.md)
> 
> 日常路由判断 **不需要** 读取该文件。仅在需要了解领域全貌或调试路由问题时读取。

---

## For AI Agents

1. **协作档案前置检查（最高优先级）**：路由到任何业务 Skill 之前，必须判断是否为协作事项。是则先加载 `collaboration-archive` 完成前置记录，再执行业务路由。此规则高于所有其他规则。
2. **静态路由优先**：总是先匹配「领域路由表」，不要直接跳到动态发现
3. **置信度判断**：`>= 0.7` 自动加载；`0.4-0.7` 向用户确认；`< 0.4` 视为未命中
4. **索引过期检查**：如果发现 `skill-discovery` 返回结果明显遗漏（已知 Skill 未被发现），先执行 `python ~/.workbuddy/skills/skill-discovery/scripts/build_registry.py` 重建索引
5. **新领域登记**：如果发现用户问题属于全新领域（现有路由表完全没有对应），在加载 Skill 后补充到「领域路由表」（修改本文件磁盘版本，而不仅是会话缓存）
6. **触发词补充**：如果动态发现的 Skill 的 `trigger_words` 明显缺少某些关键词，建议用户补充，减少下次对动态发现的依赖

---



## 请勿使用

- 请勿用于具体业务数据的查询（此技能聚焦路由/发现逻辑）。

## 使用示例

**示例 1：路由查询**
用户："多领域路由中枢怎么用？"
→ 技能应回答：按路由/配置流程说明输出。

---

## 使用示例（Examples）

1. 用户问"工单状态异常" → 匹配售后领域 → 加载 `after-sales-knowledge`
2. 用户问"帮我生成一个宣讲PPT" → 匹配通用技能 → 加载 `html-presentation`
3. 用户问"这个页面设计太丑了" → 匹配通用技能 → 加载 `taste-skill`

--- 

*多领域路由中枢 v1.3.0 | 2026-07-15 | 新增协作档案强制前置检查（Step 0），修复4次遗漏记录*
