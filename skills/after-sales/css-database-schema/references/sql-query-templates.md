# 常用 SQL 查询参考

> 本文档包含 CSS 售后系统常用 SQL 查询模板。按需读取。

---

## 3.1 工单查询

### 工单主表查询
```sql
-- 查询工单主表
SELECT * FROM dos_order_ding_dan_biao 
WHERE create_time >= '2026-01-01' 
LIMIT 100;

-- 工单 + 商品明细关联
SELECT a.*, b.* 
FROM dos_order_ding_dan_biao a
LEFT JOIN dos_order_ding_dan_shang_pin_ming_xi b ON a.id = b.order_id
LIMIT 100;
```

### 全量工单查询（在途 + 历史）
```sql
-- 全量工单查询模板
SELECT * FROM dos_order_fu_wu_dan
WHERE input_time BETWEEN '2026-01-01' AND '2026-01-31'
UNION ALL
SELECT * FROM dos_order_fu_wu_dan_history
WHERE input_time BETWEEN '2026-01-01' AND '2026-01-31';
```

**⚠️ 重要提醒：**
- `dos_order_fu_wu_dan_history` 约 1500 万行，**必须加时间过滤**
- 推荐索引：`input_time` + `fu_wu_dan_id`

---

## 3.2 配件查询

### 配件基础信息
```sql
-- 配件基础信息
SELECT id, pei_jian_bian_hao, pei_jian_ming_cheng, ling_shou_jia, 
       qu_dao_jia, cai_gou_jia, cai_wu_cheng_ben_jia
FROM dos_base_pei_jian_ji_chu_xin_xi
WHERE pei_jian_ming_cheng LIKE '%关键词%'
LIMIT 50;

-- 配件库存
SELECT * FROM dos_warehouse_ku_cun_xin_xi
WHERE pei_jian_id IN (SELECT id FROM dos_base_pei_jian_ji_chu_xin_xi WHERE ...);
```

**配件价格字段参考：**
- `ling_shou_jia` — 零售价（DECIMAL(11,2)）
- `qu_dao_jia` — 网点价
- `cai_gou_jia` — 采购价
- `cai_wu_cheng_ben_jia` — 财务成本价
- `wang_dian_jia` — 网点价格（已废弃）
- `shou_hou_cheng_ben` — 售后成本

---

## 3.3 结算查询

```sql
-- 财务结算明细
SELECT * FROM dos_settlement_cai_wu_jie_suan_ming_xi
WHERE settlement_time BETWEEN '2026-01-01' AND '2026-05-31';
```

---

## 3.4 客户查询

```sql
-- 客户信息 + 服务权益
SELECT a.ke_hu_ming_cheng, a.lian_xi_dian_hua, b.*
FROM dos_customer_ke_hu_xin_xi a
LEFT JOIN dos_customer_ke_hu_fu_wu_quan_yi b ON a.id = b.ke_hu_id;
```

---

## 工单来源查询

```sql
-- 查询工单来源
SELECT fu_wu_dan_id, gong_dan_lai_yuan, input_time
FROM dos_order_fu_wu_dan
WHERE gong_dan_lai_yuan LIKE '%京东%'
LIMIT 100;

-- 历史表来源查询（主表可能为空）
SELECT a.*, b.gong_dan_lai_yuan
FROM dos_order_fu_wu_dan a
LEFT JOIN dos_order_fu_wu_dan_history b ON a.fu_wu_dan_id = b.fu_wu_dan_id
WHERE b.gong_dan_lai_yuan = '京东订单转单';
```

**⚠️ 技术要点：**
- 工单来源通过 `gong_dan_lai_yuan` 字段判断
- 该字段存储的是**显示名称**（如 "京东订单转单"），不是 ID
- 新增来源只需改字典，不用改代码
- 京东工单用专用时间字段：`shi_fu_wan_gong_shi_jian`（其他来源用 `input_time`）
