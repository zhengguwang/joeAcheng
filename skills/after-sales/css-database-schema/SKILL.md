---
name: css-database-schema
version: 1.2.0
description: 当用户需要查询或了解CSS时触发。CSS 售后系统数据库表结构参考（888张表、23个模块、核心表清单 + 历史表强制查询规则）
trigger_words:
- 数据库表
- 表结构
- 哪个表
- SQL查询
- 数据表
- 历史表
- _history
agent_created: true
update_date: '2026-06-29'
data_source: CSS 售后系统数据库（dospaas）| 2026-06-29 实际结构
last_verified: '2026-06-29'
---

# CSS 售后系统数据库表结构参考

> 数据库：**dospaas** | 总表数：**888 张** | 更新时间：2026-06-15

---

## 1. 模块总览

| 前缀 | 中文名称 | 表数 | 说明 |
|------|----------|------|------|
| `dos_order` | 工单/服务单管理 | 159 | 核心业务，工单生命周期、服务流程 |
| `dos_admin` | 系统管理/权限配置 | 119 | 系统配置、权限、审批流程、字典 |
| `dos_base` | 基础信息 | 97 | 产品、配件、故障码、品牌等基础数据 |
| `dos_settlement` | 结算管理 | 70 | 费用结算、财务审批、对账 |
| `dos_station` | 网点管理 | 69 | 服务网点、工程师管理 |
| `dos_warehouse` | 仓库/配件库存 | 68 | 配件入库、出库、库存、核销 |
| 其他模块 | 呼叫中心/CRM/培训/知识库等 | 325 | 详见官方文档 |
| **总计** | | **888** | |

---

## 2. 核心业务模块详解

### 2.1 dos_order — 工单/服务单管理（159 张）

**核心表：**
| 表名 | 说明 |
|------|------|
| `dos_order_ding_dan_biao` | 工单主表（核心） |
| `dos_order_ding_dan_shang_pin_ming_xi` | 工单商品/产品明细 |
| `dos_order_ai_ren_wu` | AI 任务 |
| `dos_order_ai_zong_jie` | AI 总结 |

### 2.2 dos_base — 基础信息（97 张）

**核心表：**
| 表名 | 说明 |
|------|------|
| `dos_base_chan_pin_ji_chu_xin_xi` | 产品基础信息 |
| `dos_base_pei_jian_ji_chu_xin_xi` | **配件基础信息表（43,735 条）** |
| `dos_base_chan_pin_bao_xiu_zheng_ce` | 产品保修政策 |
| `dos_base_gu_zhang_dai_ma` | 故障代码 |

> **配件价格字段参考**（dos_base_pei_jian_ji_chu_xin_xi）：
> - `ling_shou_jia` — 零售价（DECIMAL(11,2)）
> - `qu_dao_jia` — 网点价
> - `cai_gou_jia` — 采购价
> - `cai_wu_cheng_ben_jia` — 财务成本价

### 2.3 dos_settlement — 结算管理（70 张）

**核心表：**
| 表名 | 行数 | 说明 |
|------|------|------|
| `dos_settlement_cai_wu_jie_suan` | 1,862 | 财务结算（核心，主表） |
| `dos_settlement_cai_wu_jie_suan_history` | **32,294** | ⚠️ 财务结算历史（主表） |
| `dos_settlement_cai_wu_jie_suan_ming_xi` | **729,354** | 财务结算明细（当前） |
| `dos_settlement_cai_wu_jie_suan_ming_xi_history` | **11,177,059** | ⚠️⚠️⚠️ 财务结算明细历史（数据量巨大！） |

### 2.4 dos_warehouse — 仓库/配件库存（68 张）

**核心表：**
| 表名 | 说明 |
|------|------|
| `dos_warehouse_chu_ru_ku_ming_xi` | 出入库明细（核心） |
| `dos_warehouse_ku_cun_xin_xi` | 库存信息 |
| `dos_warehouse_pei_jian_he_xiao_ming_xi` | 配件核销明细 |

---

## 3. 数据库连接信息

- **数据库名称：** dospaas
- **连接方式：** 通过 `app.py` 中的 `db_engines` 字典管理
- **表总数：** 888 张
- **字符集：** UTF-8
- **引擎：** InnoDB

---

## 使用示例（Examples）

### 示例 1：查工单相关表
```
用户：查京东完工数，昨天到现在，涉及哪些表？
 → 命中 trigger_words "数据库表" + "SQL查询"
 → 返回：dos_order_fu_wu_dan（在途）+ dos_order_fu_wu_dan_history（历史）
 → 注意：历史表约 1500 万行，必须加 input_time 索引过滤
```

### 示例 2：结算明细查询
```
用户：上月结算费用异常的工单有哪些？
 → 执行：UNION ALL dos_settlement_cai_wu_jie_suan_ming_xi（在途 + 历史）
 → 返回：金额差异 > 100 的工单列表
```

---

## 输出格式（Output）

### 表结构查询
```markdown
## 数据库表查询结果

**目标表**：dos_order_fu_wu_dan
**所属模块**：dos_order（工单/服务单管理，159 张表）
**核心字段**：
- fu_wu_dan_id（工单 ID，主键）
- gong_dan_lai_yuan（工单来源，字典显示名称）
- shi_fu_wan_gong_shi_jian（完工时间，京东专用）
- input_time（录入时间，通用）
```

---

## For AI Agents

1. **历史表必须加时间过滤**：dos_order_fu_wu_dan_history 约 1500 万行，不加索引字段过滤会全表扫描
2. **工单来源用字典显示名称**：gong_dan_lai_yuan 字段存的是显示名称（如 "京东订单转单"），不是 ID
3. **京东工单用专用时间字段**：shi_fu_wan_gong_shi_jian（其他来源用 input_time）
4. **表总数 888 张，不要试图全部记住**：按模块查（dos_order/dos_settlement/...），用模块前缀缩小范围

### ⚠️ 核心警示：查询数据必查历史表（惨痛教训记录）

**问题现象**：每次查业务数据，如果只查当前表，会丢失大量历史数据。已多次因未查历史表导致结果严重不完整。

**必须遵守以下规则：**

| 当前表 | 对应的历史表 | 历史表行数 | 影响 |
|--------|-------------|-----------|------|
| `dos_order_fu_wu_dan` | `dos_order_fu_wu_dan_history` | ~1500 万 | ❌ 不查历史表丢 90%+ 工单 |
| `dos_settlement_cai_wu_jie_suan_ming_xi` | `dos_settlement_cai_wu_jie_suan_ming_xi_history` | **1117 万** | ❌ 当前只存近期，历史表才是主体 |
| `dos_settlement_cai_wu_jie_suan` | `dos_settlement_cai_wu_jie_suan_history` | 3.2 万 | ❌ 不查历史丢结算主表记录 |

**查询模板（强制使用）**：
```sql
SELECT ... FROM dos_xxx_table
WHERE ... IN (条件)
UNION ALL
SELECT ... FROM dos_xxx_table_history
WHERE ... IN (条件)
```

**触发条件**：任何时候 SQL 查询涉及工单、结算、配件等业务数据时，**必须**先检查是否有对应的 `_history` 表，有则 UNION ALL 覆盖。

**例外**：字典表、配置表、基础信息表无需查历史。仅限业务流水表（工单、结算明细、配件流转等）。

> 这条规则来自多次踩坑的经验沉淀。每次觉得"只查当前表就够了"的时候，恰恰就是遗漏数据最多的时候。

---

## 4. SQL 编写规范与最佳实践（整合自 SkillsMP 精华）

> 以下规则整合自 `mysql-patterns`（affaan-m/ECC）和 `sql-reporting`（apache/airflow）两个高星技能。

### 4.1 SQL 写作约定（整合自 sql-reporting）

| # | 规则 | 说明 |
|---|------|------|
| 1 | `SELECT` 显式列名，不用 `SELECT *` | 避免过度抓取，提升可维护性 |
| 2 | 先按分区/日期列过滤限定扫描范围 | 千万级表必须加时间谓词 |
| 3 | 聚合字段使用 snake_case 别名 | `order_count` 而非 `count(*)` |
| 4 | 探索性查询加 `LIMIT` | 除非聚合已压缩结果集 |
| 5 | 去重优先用 `COUNT(DISTINCT ...)` | 比子查询更高效 |

### 4.2 SQL 审查清单（每次返回查询前自检）

- [ ] 没有 `SELECT *`
- [ ] 存在日期或分区谓词
- [ ] 每个聚合有显式别名（`snake_case`）
- [ ] 查询只读取任务实际需要的表
- [ ] 最终 SQL 用 ` ```sql ` 代码块包裹
- [ ] 一行说明查询返回什么

### 4.3 MySQL 查询优化模式（整合自 mysql-patterns）

#### Keyset Pagination（替代深 OFFSET）

大规模分页时，**不要**使用深 OFFSET：

```sql
-- ❌ 坏做法：深 OFFSET 导致线性扫描
SELECT id, name, created_at FROM products ORDER BY created_at DESC LIMIT 50 OFFSET 10000;

-- ✅ 好做法：Keyset Paging
SELECT id, name, created_at
FROM products
WHERE (created_at, id) < (?, ?)
ORDER BY created_at DESC, id DESC
LIMIT 50;
```

需要伴随的索引：
```sql
CREATE INDEX idx_products_created_id ON products (created_at, id);
```

#### 复合索引「等值优先」原则

复合索引列顺序 = 等值谓词列优先 → 范围/排序列在后：

```sql
CREATE INDEX idx_orders_account_status_created
    ON orders (account_id, status, created_at);

SELECT id, total
FROM orders
WHERE account_id = ?
  AND status = 'pending'
  AND created_at >= ?
ORDER BY created_at DESC
LIMIT 50;
```

**注意：** 每个索引都增加写成本、迁移时间、备份大小、缓冲池压力。不要盲目加索引。

#### 事务死锁检查清单

CSS 的结算/工单并发场景尤其需要注意：

- [ ] 跨代码路径以**确定顺序**锁定行（如 `ORDER BY id`）
- [ ] 外部 API 调用在**事务之前**完成
- [ ] 为 UPDATE/DELETE/锁定读用到的谓词**加索引**
- [ ] 死锁时：回滚并以有界重试预算重试整个事务
- [ ] 死锁后尽快抓取 `SHOW ENGINE INNODB STATUS\G`（会被后续事件覆盖）

#### Skip Locked 的正确用途

仅用于队列类工作负载，不用作常规事务一致性：

```sql
START TRANSACTION;

SELECT id
FROM jobs
WHERE status = 'pending'
ORDER BY created_at
LIMIT 1
FOR UPDATE SKIP LOCKED;

UPDATE jobs SET status = 'processing' WHERE id = ?;

COMMIT;
```

### 4.4 MySQL/MariaDB 版本检查

MySQL 和 MariaDB 语法已分叉，操作前先确认版本：

```sql
SELECT VERSION();
SHOW VARIABLES LIKE 'version_comment';
```

主要差异：
- MySQL：row alias 替代 `VALUES(col)`，`VALUES(col)` 已废弃
- MariaDB：`VALUES(col)` 仍然是引用插入值的正确方式（跨引擎兼容性好）

### 4.5 反模式速查表

| 反模式 | 风险 | 正确做法 |
|--------|------|---------|
| `SELECT *` 在热路径中 | 过度抓取、脆弱客户端 | 选择显式列 |
| 深 `OFFSET` 分页 | 线性扫描、慢页面 | Keyset Pagination |
| 过长事务 | 锁等待、大 undo 日志 | 提交小工作单元 |
| 应用用户拥有管理员权限 | 高爆炸半径 | 最小权限运行时用户 |
| 无索引的 FK join | 慢连接、重锁删除 | 有意添加索引 |
| 副本读取后直接写 | 陈旧用户状态 | 读后写流路由到主库 |

---

## 📚 扩展参考（按需读取）

| 文档 | 路径 | 适用场景 |
|------|------|----------|
| SQL 查询模板 | `references/sql-query-templates.md` | 需要编写工单/配件/结算 SQL |

---

## 📌 前置依赖

在加载此 Skill 后，如果需要进行实际的数据查询（不仅仅是查阅表结构），请同时加载 `css-db-connect` skill 获取数据库连接参数和可复用的 Python 工具模块。

- `css-db-connect` → 数据库连接参数 + `CSSDatabase` 工具类
- `css-database-schema` → 表结构参考 + SQL 编写规范

## 请勿使用

- 请勿用于非 CSS 售后系统的同类业务判断。
- 请勿用于实时数据查询（此技能聚焦规则/方案/流程说明）。

## 使用示例

**示例 1：规则查询**
用户："CSS有什么规则？"
→ 技能应回答：读取该业务的规则配置和流程说明，按业务逻辑输出。

**示例 2：问题排查**
用户："CSS遇到异常怎么办？"
→ 技能应回答：按该业务的异常处理流程逐步排查。

---

*数据库结构参考 v1.2.0 | 最后更新：2026-06-29 | 总计 888 张表*
