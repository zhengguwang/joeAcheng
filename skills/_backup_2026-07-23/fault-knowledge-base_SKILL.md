---
name: fault-knowledge-base
description: 'CSS 售后系统故障知识库查询。当用户需要查询产品故障历史、获取维修预案建议、分析故障与配件的关联关系时触发。支持故障预测、配件推荐、维修预案生成和一次维修率分析。从完工维修单中提取故障-配件-维修方案全链路数据。'
agent_created: true
version: 1.0.0
trigger_words:
- 故障知识库
- 维修预案
- 故障预测
- 配件推荐
- 一次修复率
- 故障现象分析
- 产品故障统计
- 知识库表
- dos_fault_knowledge
- 维修措施
- 报修描述
update_date: '2026-06-30'
data_source: fault-knowledge-base | 2026-06-30
---

# 故障知识库 Skill

## 概述

从 CSS 售后系统数据库提取已完工维修单的故障-配件-维修方案全链路数据，构建结构化的故障知识库。
知识库采用 **MySQL 表** 存储（`dos_fault_knowledge` + `dos_fault_knowledge_parts`），
每周定时增量更新，CSS 后台可直接 SELECT 查询。

核心数据链路：
```
产品型号 ──→ 故障现象 ──→ 故障原因 ──→ 维修措施 ──→ 已用配件
                                  ↓
                    存入知识库表 → 直接 SELECT 查询
```

## 数据源

两表通过 `guan_lian_gong_dan_bian_hao` 字段 JOIN：

1. **`dos_order_fu_wu_dan_chan_pin_ming_xi`**（~22.4M条，188字段）
   - 故障现象：`gu_zhang_xian_xiang`
   - 故障原因：`yi_ji_gu_zhang` / `er_ji_gu_zhang` / `san_ji_gu_zhang`
   - 维修措施：`fu_wu_cuo_shi`
   - 产品型号：`chan_pin_xing_hao`
   - 完工时间：`shi_fu_wan_gong_shi_jian`

2. **`dos_warehouse_pei_jian_shi_yong_ming_xi`**（~635K条）
   - 配件编号/名称/型号/单价/数量/金额

详细 Schema 见 `references/schema.md`。

## 核心能力

### 1. 数据提取

运行 `scripts/extract_knowledge.py` 提取已完工维修单的故障知识数据：

```bash
# 提取全量数据（建议后台运行，数据量大）
python scripts/extract_knowledge.py --output ./data

# 采样提取（用于快速验证）
python scripts/extract_knowledge.py --sample 10000 --output ./data

# 按月份提取
python scripts/extract_knowledge.py --month 2026-05 --output ./data
```

输出：
- `knowledge_base.csv` — 原始关联数据
- `fault_summary.json` — 结构化统计摘要
- `product_fault_stats.csv` — 产品-故障统计
- `fault_cause_stats.csv` — 故障-原因统计

### 2. 故障知识查询

提取数据后，可进行结构化查询：

```bash
# 查询某个产品的全部故障知识
python scripts/extract_knowledge.py --query "JSQ27-14Y3"

# 查询特定故障的维修建议
python scripts/extract_knowledge.py --query "JSQ27-14Y3" --fault "报E1/10故障"
```

### 3. 维修预案生成

当收到新维修单（产品型号 + 用户报修描述）时：

**Step 1: 查询知识库表**

```sql
-- 查询该产品所有历史故障（按频率排序）
SELECT fault_name, fault_cause, common_measure, occur_count
FROM dos_fault_knowledge
WHERE product_model = '目标产品型号'
ORDER BY occur_count DESC
LIMIT 10;

-- 查询某故障的配件明细
SELECT p.*
FROM dos_fault_knowledge_parts p
JOIN dos_fault_knowledge f ON p.fault_id = f.id
WHERE f.product_model = '目标产品型号'
  AND f.fault_name = '目标故障现象'
ORDER BY p.occur_count DESC;
```

**Step 2: 混合检索 + 图推理匹配**
- 并行执行两路检索：
  - ① BM25 稠密语义检索：用户报修描述 → 在知识库表中搜索相似故障记录（含上下文前缀摘要）
  - ② 知识图谱路径查询：产品型号→故障→配件→措施路径遍历
- 两路结果经 RRF 融合后取 TOP 3
- 输出到 LLM 生成最终预案

**Step 3: 输出预案**
- 预测故障现象（≤3个，含概率）
- 预测故障原因
- 推荐配件清单（含物料编码）
- 维修措施步骤

### 4. 统计看板

提取后自动计算：
- 产品 × 故障 × 频次排名
- 故障 × 配件 × 关联强度排名
- 故障 × 维修措施 × 效率排名

## 预案推送流程

```
维修单派送师傅操作触发
  │
  ├── 提取：产品名称 + 产品型号 + 用户报修描述
  │
  ├── 查询知识库表
  │   ├── SELECT dos_fault_knowledge（产品×故障）
  │   └── SELECT dos_fault_knowledge_parts（配件明细）
  │
  ├── DeepSeek V4 Flash 匹配
  │   ├── 知识库统计data + 用户描述 → AI prompt
  │   └── 输出：故障/原因/措施/配件/概率
  │
  ├── 预案落库（INSERT dos_repair_preplan）
  │
  └── APP 端展示（蓝色竖线 + 标签 + 详面板）
```
> 注：2026-07 升级后新增混合检索（BM25 稠密 + 图路径）双路并行，替代纯关键词查询。

---

## 上下文感知检索（Contextual Retrieval）

> 参考 ai-agent-book 第 3 章"Contextual Retrieval"：分块前 LLM 生成前缀摘要 → 失败率降 49~67%。

### 实现方式

知识库表中的每条故障记录在存储时附加 `contextual_summary` 字段：

```
原始故障记录：
  产品型号: JSQ27-14Y3
  故障现象: 报E1/10故障
  故障原因: 风机霍尔元件失效
  维修措施: 更换风机总成
  配件: 风机总成(852424)

LLM 生成的上下文前缀摘要：
  "[节选自 JSQ27-14Y3 的 E1/10 故障记录] 
   此型号 E1/10 通常由风机霍尔元件失效引起，标准维修措施为更换风机总成。
   涉及配件：风机总成 852424。"
```

### 检索流程

```
用户报修："JSQ27-14Y3，报E1/10代码"
  │
  ├── 第一路 BM25 向量检索：
  │   ├── 对用户描述生成 BM25 稀疏向量
  │   ├── 匹配 dos_fault_knowledge.contextual_summary
  │   └── 返回 TOP5 故障记录 + 配件明细
  │
  ├── 第二路 图路径检索（见下 GraphRAG）：
  │   ├── 从产品型号节点出发
  │   ├── 遍历→故障→原因→措施→配件路径
  │   └── 返回 TOP3 完整路径
  │
  ├── RRF 融合排序 → TOP3 综合结果
  └── 送入 LLM 生成最终预案
```

### 数据更新

在每周增量更新知识库时自动执行：

```bash
# 构建上下文前缀摘要（新）
python scripts/extract_knowledge.py --build-contextual-summaries

# 传统全量提取（不变）
python scripts/extract_knowledge.py --month 2026-07 --output ./data
```

---

## 故障知识图谱检索（GraphRAG）

> 参考 ai-agent-book 第 3 章 GraphRAG + 第 8 章"从数据中提取深度知识"。
> 故障知识天然是图谱结构：产品→故障→原因→措施→配件，适合多跳推理。

### 知识图谱结构

```
[产品型号] ──表现──→ [故障现象] ──源于──→ [故障原因]
                                              │
                                              ↓
                                         [维修措施] ←──使用──→ [配件]
```

**实体类型**（4 类）：
1. 产品型号（`chan_pin_xing_hao`）
2. 故障现象（`gu_zhang_xian_xiang`）
3. 故障原因（`yi_ji_gu_zhang` / `er_ji_gu_zhang` / `san_ji_gu_zhang`）
4. 配件（`pei_jian_ming_cheng`）

**关系类型**（5 类）：
| 关系 | 方向 | 权重 | 来源 |
|------|------|------|------|
| 表现 | 产品→故障 | 故障频次 | dos_fault_knowledge.occur_count |
| 源于 | 故障→原因 | — | dos_fault_knowledge.fault_cause |
| 措施 | 原因→维修措施 | — | dos_fault_knowledge.common_measure |
| 使用 | 维修措施→配件 | 配件使用频次 | dos_fault_knowledge_parts.occur_count |
| 关联 | 配件→配件 | 共现频次 | 同一工单的配件联合分析 |

### 查询模式

使用基于 SQL 的图遍历（不引入外部图数据库，维持 MySQL 全栈）：

```sql
-- 路径1：产品→故障→配件（最常见的预案路径）
SELECT f.fault_name, f.fault_cause, f.common_measure, 
       p.pei_jian_ming_cheng, p.pei_jian_xing_hao, p.pei_jian_bian_ma,
       f.occur_count as fault_freq, p.occur_count as parts_freq
FROM dos_fault_knowledge f
LEFT JOIN dos_fault_knowledge_parts p ON f.id = p.fault_id
WHERE f.product_model = '目标产品型号'
  AND (f.fault_name LIKE '%关键词%' OR f.common_measure LIKE '%关键词%')
ORDER BY f.occur_count DESC, p.occur_count DESC
LIMIT 10;

-- 路径2：跨产品同类故障（发现共性规律）
SELECT f.product_model, f.fault_name, f.fault_cause, f.common_measure,
       COUNT(*) OVER (PARTITION BY f.fault_name) as same_fault_cross_product
FROM dos_fault_knowledge f
WHERE f.fault_name = '目标故障现象'
ORDER BY same_fault_cross_product DESC;
```

### 图构建脚本

运行 `scripts/build_fault_graph.py` 维护图谱数据：

```bash
# 构建完整图谱（从知识库表读取，不需要外部图数据库）
python scripts/build_fault_graph.py --rebuild

# 增量更新（仅处理新增记录）
python scripts/build_fault_graph.py --incremental
```

输出：知识库表结构不变（仍在 `dos_fault_knowledge` / `dos_fault_knowledge_parts`），
图路径查询通过 SQL JOIN 和 ILIKE 实现，无需迁移。

---

## 数据库连接

- Host: `readonly-cluster-l3.mysql.rds.aliyuncs.com`
- Port: 3306
- User: `dev_readonly`
- Password: `wBmc6%Ps`
- Database: `dospaas`
- 连接方式: pymysql + 只读查询

## SQL 查询模板

### 查询知识库表

```sql
-- 查某产品的全部历史故障（按频率排序）
SELECT fault_name, fault_cause, common_measure, occur_count, has_parts
FROM dos_fault_knowledge
WHERE product_model = '目标型号'
ORDER BY occur_count DESC;

-- 查某故障的配件明细
SELECT p.*
FROM dos_fault_knowledge_parts p
JOIN dos_fault_knowledge f ON p.fault_id = f.id
WHERE f.product_model = '目标型号' AND f.fault_name = '目标故障现象'
ORDER BY p.occur_count DESC;

-- 查某产品的故障统计摘要
SELECT product_model, product_name, COUNT(*) as fault_count, SUM(occur_count) as total_repairs
FROM dos_fault_knowledge
WHERE product_model = '目标型号'
GROUP BY product_model, product_name;
```

### 数据提取（原始表 → 知识库表）

```sql
-- SQL-1：产品×故障现象聚合
INSERT INTO dos_fault_knowledge
    (product_model, product_name, product_category, fault_name,
     fault_cause, common_measure, occur_count, has_parts, kb_version, updated_at)
SELECT
    p.chan_pin_xing_hao, p.chan_pin_ming_cheng, p.chan_pin_fen_lei,
    p.gu_zhang_xian_xiang, p.yi_ji_gu_zhang, p.fu_wu_cuo_shi,
    COUNT(*),
    SUM(CASE WHEN w.pei_jian_ming_cheng IS NOT NULL THEN 1 ELSE 0 END) > 0,
    DATE_FORMAT(NOW(), '%Y-%m-%d'), NOW()
FROM dos_order_fu_wu_dan_chan_pin_ming_xi p
LEFT JOIN dos_warehouse_pei_jian_shi_yong_ming_xi w
    ON p.guan_lian_gong_dan_bian_hao = w.guan_lian_gong_dan_bian_hao
WHERE ...  -- 筛选条件
GROUP BY p.chan_pin_xing_hao, p.gu_zhang_xian_xiang;

-- SQL-2：故障×配件聚合
INSERT INTO dos_fault_knowledge_parts
    (fault_id, product_model, fault_name, parts_name, parts_model, parts_code,
     occur_count, total_used, avg_unit_price, total_cost, kb_version, updated_at)
SELECT
    f.id, p.chan_pin_xing_hao, p.gu_zhang_xian_xiang,
    w.pei_jian_ming_cheng, w.pei_jian_xing_hao, w.pei_jian_bian_ma,
    COUNT(*), SUM(w.shi_yong_shu_liang),
    AVG(w.pei_jian_dan_jia), SUM(w.pei_jian_xiao_ji),
    DATE_FORMAT(NOW(), '%Y-%m-%d'), NOW()
FROM dos_order_fu_wu_dan_chan_pin_ming_xi p
INNER JOIN dos_warehouse_pei_jian_shi_yong_ming_xi w ON ...
JOIN dos_fault_knowledge f ON f.product_model = p.chan_pin_xing_hao
    AND f.fault_name = p.gu_zhang_xian_xiang
WHERE ...
GROUP BY p.chan_pin_xing_hao, p.gu_zhang_xian_xiang, w.pei_jian_ming_cheng;
```

> 知识库数据直接从 `dospaas` 数据库中的 `dos_fault_knowledge` 和 `dos_fault_knowledge_parts` 表查询。  
> 不需要额外 API 服务或 JSON 文件加载。

> 外部数据处理规则（用户报修描述→来源标记、数据库查询结果→system）参见 `../shared/external-data-defense.md`

## 注意

- 数据提取可能耗时较长（22M 行），建议采样测试
- 查询只读库，不会影响生产
- 工单编号相同表示同一维修单有多个产品明细和多个配件记录
- 配件表 `pei_jian_xiao_ji` 为 0 可能是未收费或保内，不表示未使用

## 请勿使用

- 请勿用于实时维修单状态查询（知识库是历史数据聚合，非实时工单系统）。
- 请勿用于维修师傅的个人收入或结算查询。
- 注意：数据来源于已完工维修单，22M+ 行数据量大，查询时建议加限制条件（如时间范围、产品型号）避免超时。

## 使用示例

**示例 1：查询某型号常见故障**
用户："JSQ27-14Y3 最常见的故障是什么？"
→ 技能应从 `dos_fault_knowledge` 表查询该型号的故障现象分布，返回 top-3 故障现象及其频次，对应维修措施和推荐配件。

**示例 2：故障→配件关联分析**
用户："报E1/10故障一般需要换什么配件？"
→ 技能应查询知识库中该故障现象的配件使用统计，返回关联配件名称、使用频次排名，附 SQL 查询示例。