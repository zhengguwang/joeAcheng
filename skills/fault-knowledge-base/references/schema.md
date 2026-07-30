# CSS 售后系统 · 故障知识库数据源 Schema

## 1. dos_order_fu_wu_dan_chan_pin_ming_xi

> 服务单产品明细表（188字段，~22.4M行）

**核心故障字段：**

| 字段名 | 类型 | 说明 |
|--------|------|------|
| `fu_wu_dan_chan_pin_bian_hao` | varchar(32) | 主键ID |
| `guan_lian_gong_dan_bian_hao` | varchar(64) | 🔗 关联工单编号（JOIN到配件表） |
| `chan_pin_xing_hao` | varchar(64) | 产品型号 |
| `chan_pin_ming_cheng` | varchar(128) | 产品名称 |
| `chan_pin_fen_lei` | varchar(64) | 产品分类 |
| `chan_pin_pin_lei` | varchar(256) | 产品品类 |
| `chan_pin_lei_bie` | varchar(256) | 产品类别 |
| `chan_pin_sn_ma` | varchar(64) | 产品SN码 |
| `gu_zhang_xian_xiang` | varchar(256) | 故障现象（如"报E1/10故障"） |
| `gu_zhang_yuan_yin` | text | 故障原因（详细描述） |
| `yi_ji_gu_zhang` | varchar(256) | 一级故障原因 |
| `er_ji_gu_zhang` | varchar(256) | 二级故障原因 |
| `san_ji_gu_zhang` | varchar(256) | 三级故障原因 |
| `fu_wu_cuo_shi` | varchar(256) | 服务措施（维修方案） |
| `fu_wu_cuo_shi_bei_zhu` | text | 服务措施备注 |
| `wei_xiu_fang_shi` | varchar(256) | 维修方式（如shangMenWeiXiu） |
| `wei_xiu_pei_jian` | text | 维修配件描述 |
| `wei_xiu_cheng_du` | varchar(256) | 维修程度 |
| `gu_zhang_lei_bie` | varchar(64) | 故障类别 |
| `shi_fu_wan_gong_shi_jian` | datetime | 完工时间（判断是否已完工） |
| `shi_fu_xing_ming` | varchar(64) | 师傅姓名 |
| `shi_fu_dian_hua` | varchar(64) | 师傅电话 |
| `wang_dian_ming_cheng` | varchar(64) | 网点名称 |
| `input_time` | datetime | 创建时间 |

**索引信息：**
- `fu_wu_dan_chan_pin_bian_hao` = PRIMARY KEY
- `guan_lian_gong_dan_bian_hao` = INDEX

## 2. dos_warehouse_pei_jian_shi_yong_ming_xi

> 配件使用明细表（44字段，~635K行）

| 字段名 | 类型 | 说明 |
|--------|------|------|
| `id` | int | 主键 |
| `guan_lian_gong_dan_bian_hao` | varchar(64) | 🔗 关联工单编号（JOIN到产品明细表） |
| `pei_jian_bian_hao` | varchar(64) | 配件编号 |
| `pei_jian_ming_cheng` | varchar(64) | 配件名称 |
| `pei_jian_xing_hao` | varchar(64) | 配件型号 |
| `pei_jian_fen_lei` | varchar(256) | 配件分类 |
| `shi_yong_shu_liang` | int | 使用数量 |
| `pei_jian_dan_jia` | decimal(13,4) | 配件单价 |
| `pei_jian_xiao_ji` | decimal(13,4) | 配件小计金额 |
| `he_xiao_zhuang_tai` | varchar(256) | 核销状态 |
| `gu_zhang_lei_bie` | varchar(256) | 故障类别 |
| `gu_zhang_xian_xiang` | varchar(256) | 故障现象 |
| `pei_jian_bao_nei_wai` | varchar(256) | 保内/保外 |
| `shifu_xing_ming` | varchar(64) | 师傅姓名 |
| `wang_dian_ming_cheng` | varchar(64) | 网点名称 |
| `input_time` | datetime | 创建时间 |

## 3. 数据关联关系

```sql
-- 核心JOIN查询：产品明细 ↔ 配件使用
SELECT p.*, w.*
FROM dos_order_fu_wu_dan_chan_pin_ming_xi p
LEFT JOIN dos_warehouse_pei_jian_shi_yong_ming_xi w
    ON p.guan_lian_gong_dan_bian_hao = w.guan_lian_gong_dan_bian_hao
```

## 4. 数据库连接信息

- **Host:** readonly-cluster-l3.mysql.rds.aliyuncs.com
- **Port:** 3306
- **User:** dev_readonly
- **Password:** wBmc6%Ps
- **Database:** dospaas
- **Charset:** utf8mb4
