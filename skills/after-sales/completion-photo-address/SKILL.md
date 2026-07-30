---
title: 完工拍照四级地址打标方案
description: "CSS 售后系统完工照片地址处理方案。当用户需要了解完工拍照的地址规范、四级地址打标逻辑、远程费地址比对规则时触发。"
summary: CSS 售后系统 — 完工拍照地址省/市/区/乡镇打标技术方案。服务单新增 4 个字段用于财务核查远程费。
trigger_words:
  - 完工拍照地址
  - 四级地址
  - 远程费核查
  - 地址比对
  - wei_xiu_xie_yi 解析
  - 完工拍照省市区
domain: after-sales
status: ACTIVE
agent_created: true
last_verified: 2026-07-22
## 请勿使用

- 请勿用于非 CSS 售后系统的同类业务判断。
- 请勿用于实时数据查询（此技能聚焦规则/方案/流程说明）。

## 使用示例

**示例 1：规则查询**
用户："completion-photo-address有什么规则？"
→ 技能应回答：读取该业务的规则配置和流程说明，按业务逻辑输出。

**示例 2：问题排查**
用户："completion-photo-address遇到异常怎么办？"
→ 技能应回答：按该业务的异常处理流程逐步排查。
update_date: "2026-07-23"
data_source: "CSS 售后系统内部方案"
version: "1.0.0"
name: "completion-photo-address"
---

# 完工拍照四级地址打标方案

## 需求

服务单增加完工拍照省、市、区、乡镇四级地址的字段，用于财务核对远程费数据（SETTLE_05 规则：同一联系电话 + 同一天完工 + 同师傅 + 乡镇地址相同 → 只结算第一单远程费）。

## 数据库

服务单在途表 `dos_order_fu_wu_dan` 和历史表 `dos_order_fu_wu_dan_history`，各增加 4 个字段：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| `wan_gong_pai_zhao_sheng` | `VARCHAR(50)` | 完工拍照地址省 |
| `wan_gong_pai_zhao_shi` | `VARCHAR(50)` | 完工拍照地址市 |
| `wan_gong_pai_zhao_qu` | `VARCHAR(50)` | 完工拍照地址区 |
| `wan_gong_pai_zhao_xiang_zhen` | `VARCHAR(50)` | 完工拍照地址乡镇 |

> 完整地址直接用已有字段 `wei_xiu_xie_yi`，不重复新增。

```sql
ALTER TABLE `dos_order_fu_wu_dan`
    ADD COLUMN `wan_gong_pai_zhao_sheng`      VARCHAR(50) DEFAULT NULL COMMENT '完工拍照地址省',
    ADD COLUMN `wan_gong_pai_zhao_shi`        VARCHAR(50) DEFAULT NULL COMMENT '完工拍照地址市',
    ADD COLUMN `wan_gong_pai_zhao_qu`         VARCHAR(50) DEFAULT NULL COMMENT '完工拍照地址区',
    ADD COLUMN `wan_gong_pai_zhao_xiang_zhen` VARCHAR(50) DEFAULT NULL COMMENT '完工拍照地址乡镇';

ALTER TABLE `dos_order_fu_wu_dan_history`
    ADD COLUMN `wan_gong_pai_zhao_sheng`      VARCHAR(50) DEFAULT NULL,
    ADD COLUMN `wan_gong_pai_zhao_shi`        VARCHAR(50) DEFAULT NULL,
    ADD COLUMN `wan_gong_pai_zhao_qu`         VARCHAR(50) DEFAULT NULL,
    ADD COLUMN `wan_gong_pai_zhao_xiang_zhen` VARCHAR(50) DEFAULT NULL;
```

## 后端方案

系统当前使用高德地图（`GaudMapServiceImpl`），其逆地理编码接口 `/admin/map/getAddress` 已直接返回省、市、区、乡镇四级地址，可赋值于新加的四个字段。

| API 返回字段 | 说明 | 对应新字段 |
|-------------|------|-----------|
| `provinceName` | 省名称 | `wan_gong_pai_zhao_sheng` |
| `cityName` | 市名称 | `wan_gong_pai_zhao_shi` |
| `districtName` | 区名称 | `wan_gong_pai_zhao_qu` |
| `townName` | 乡镇名称 | `wan_gong_pai_zhao_xiang_zhen` |

后端无需改动地图 Service，APP 端调用 `getAddressDetail()` 时直接从 `res.result` 取这 4 个字段即可。

### 涉及修改的文件

| 文件 | 修改内容 |
|------|---------|
| `OrderFuWuDanEntity.java` | 新增 4 个字段映射 |
| `OrderFuWuDanHistory.java` | 新增 4 个字段映射 |
| `OrderCompleteReq.java` | 新增 4 个字段 |
| `CssMasterCompleteServiceImpl.java` | DataCreator 增加 4 个字段落库 |
| `uploadImg.vue` | `getAddressDetail()` 方法增加 emit 传递 4 个字段 |
| `finishCertificate.vue` | 增加 `onAddressDetail()` 接收地址，`@addressDetail` 事件绑定 |
| `ServiceOrderProductListDetails.vue` | Web 端服务单详情增加地址对照展示区 |

## 历史数据处理

从已有字段 `wei_xiu_xie_yi` 中，按"省/市/区/县/镇"等关键词分词提取，赋值到新增的四个字段。

如精度不够，可改为调逆地理编码 API 回补（控制每 50ms 一条，避免高德 QPS 限制）。
