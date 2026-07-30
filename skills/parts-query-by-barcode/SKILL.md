---
name: parts-query-by-barcode
version: "1.0.0"
description: 条码/型号查询适用备件及库存。输入产品型号或条码，自动查BOM表带出该型号所有适用配件，匹配实时库存。
trigger_words:
  - 条码查备件
  - 条码查配件
  - 条码查库存
  - 适用备件
  - 备件库存
  - 型号查配件
  - 配件适用
  - pei_jian_ku_cun
  - 查配件
agent_created: true
update_date: "2026-07-29"
data_source: "dospaas 数据库（dos_base_chan_pin_bom + dos_base_pei_jian_ji_chu_xin_xi + dos_warehouse_ku_cun_xin_xi）| 2026-07-29"
last_verified: "2026-07-29"
---

# 条码查适用备件+库存

> 由佘润球（备件支持）提出需求：发送条码，AI能带出所有该型号使用的备件和现有可用库存数量。

---

## ⚠️ 数据安全声明

| 级别 | 说明 | 可见范围 |
|:----:|------|---------|
| L1 | 配件名称、适用性 | 所有人 |
| L2 | 单价、库存数量 | 部门内+该仓库网点 |
| L3 | 全渠道仓库分布 | 备件支持+管理层 |
| L4 | 采购价、财务成本价 | 财务+采购 |

**默认行为**：仅返回 L1 配件清单。用户需说明区域/仓库后，返回对应范围的 L2 数据。
**限制字段**：`ling_shou_jia`（单价）默认展示，`cai_gou_jia`（采购价）不展示。
**部署备注**：若对接业务系统，需在应用层做行级数据过滤（按用户所属仓库/区域）

---

## 数据链路

```
用户输入 产品型号/条码
    │
    ▼
dos_base_chan_pin_ji_chu_xin_xi   ← 确认产品是否存在
    │ 通过 chan_pin_xing_hao 匹配
    ▼
dos_base_chan_pin_bom             ← 查BOM表获取该型号的全部配件
    │ 通过 guan_lian_pei_jian_bian_hao 关联
    ├── dos_base_pei_jian_ji_chu_xin_xi  ← 配件名称/型号/价格
    └── dos_warehouse_ku_cun_xin_xi      ← 实时库存（按仓库汇总）
    │ 通过 guan_lian_wu_pin_bian_hao = pei_jian_bian_hao
    ▼
输出：配件编号 | 配件名称 | 规格型号 | 单价 | 总库存 | 可用库存 | 仓库分布
```

## 查询SQL

### 查询A（默认L1）：仅配件适用性清单

```sql
SELECT 
    b.guan_lian_pei_jian_bian_hao AS 配件编号,
    b.pei_jian_ming_cheng AS 配件名称,
    b.pei_jian_xing_hao AS 配件型号,
    b.ling_shou_jia AS 单价
FROM dos_base_chan_pin_bom b
WHERE b.chan_pin_xing_hao = ?
ORDER BY b.id;
```

### 查询B（L2，指定仓库）：按仓库查库存

```sql
SELECT 
    b.pei_jian_ming_cheng AS 配件名称,
    b.ling_shou_jia AS 单价,
    COALESCE(SUM(k.ku_cun_shu_liang), 0) AS 库存数量,
    COALESCE(SUM(k.ke_yong_shu_liang), 0) AS 可用数量
FROM dos_base_chan_pin_bom b
LEFT JOIN dos_warehouse_ku_cun_xin_xi k 
    ON b.guan_lian_pei_jian_bian_hao = k.guan_lian_wu_pin_bian_hao
WHERE b.chan_pin_xing_hao = ?
  AND (k.cang_ku_ming_cheng IS NULL OR k.cang_ku_ming_cheng LIKE ?)
GROUP BY b.guan_lian_pei_jian_bian_hao, b.pei_jian_ming_cheng, b.ling_shou_jia
ORDER BY b.id;
-- ? 参数2示例: '%总部%', '%顺德%', '%深圳%'
```

### 查询C（L3，全渠道）：备件支持专用

```sql
SELECT 
    b.guan_lian_pei_jian_bian_hao AS 配件编号,
    b.pei_jian_ming_cheng AS 配件名称,
    b.pei_jian_xing_hao AS 配件型号,
    b.ling_shou_jia AS 单价,
    COALESCE(SUM(k.ku_cun_shu_liang), 0) AS 总库存,
    COALESCE(SUM(k.ke_yong_shu_liang), 0) AS 可用库存
FROM dos_base_chan_pin_bom b
LEFT JOIN dos_warehouse_ku_cun_xin_xi k 
    ON b.guan_lian_pei_jian_bian_hao = k.guan_lian_wu_pin_bian_hao
WHERE b.chan_pin_xing_hao = ?
GROUP BY b.guan_lian_pei_jian_bian_hao, b.pei_jian_ming_cheng, 
         b.pei_jian_xing_hao, b.ling_shou_jia
ORDER BY b.id;
```

### 按仓库明细查询（可选）

```sql
SELECT 
    b.pei_jian_ming_cheng AS 配件名称,
    k.cang_ku_ming_cheng AS 仓库,
    k.ku_cun_shu_liang AS 库存数量,
    k.ke_yong_shu_liang AS 可用数量,
    k.wu_pin_dan_wei AS 单位
FROM dos_base_chan_pin_bom b
LEFT JOIN dos_warehouse_ku_cun_xin_xi k 
    ON b.guan_lian_pei_jian_bian_hao = k.guan_lian_wu_pin_bian_hao
WHERE b.chan_pin_xing_hao = ?
  AND k.ku_cun_shu_liang > 0
ORDER BY b.id, k.ku_cun_shu_liang DESC;
```

### 产品存在性检查

```sql
SELECT chan_pin_bian_hao, chan_pin_ming_cheng, chan_pin_xing_hao
FROM dos_base_chan_pin_ji_chu_xin_xi
WHERE chan_pin_xing_hao = ?
   OR chan_pin_bian_hao = ?;
```

## 使用说明

### 支持的输入格式

| 输入类型 | 示例 | 说明 |
|---------|------|------|
| 产品型号 | `JSD20-10B-2` | 标准型号，查BOM |
| 产品编码 | `10111070011001` | 系统编码，先转型号再查 |
| SN码 | 从产品表查到型号再查BOM | 需关联服务单产品明细表 |

### 返回格式

**默认返回（L1，无库存数据）：**

```
型号 JSD20-10B-2 的适用配件清单（共43项）：
1. 成品薄膜袋600×1050
2. WHB.09-49/过滤网(冷水)
...

💡 如需查看实时库存，请说明所属区域或仓库
   （如："查JSD20-10B-2，总部仓的库存"）
```

**指定仓库后（L2）：**

```
型号：JSD20-10B-2 的适用配件清单（总部仓）：

1. 成品薄膜袋600×1050 (40801101006)
   单价：1.00元 | 库存：1,211 | 可用：1,211

...共43项
```

## 响应模板

```markdown
型号 **{chan_pin_xing_hao}** 的适用配件清单（共 {count} 项）：

| # | 配件编号 | 配件名称 | 单价 | 库存 | 可用 |
|---|---------|---------|:---:|:---:|:---:|
{rows}

⚠️ 数据范围：{region}。如需其他区域库存请说明。
```

## 关联Skill

| Skill | 用途 |
|-------|------|
| `css-database-schema` | 表结构参考 |
| `css-db-connect` | 数据库连接 |
| `css-parts-flow` | 配件管理流程 |
