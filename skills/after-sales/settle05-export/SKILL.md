---
name: settle05-export
version: 1.0.0
description: 当用户需要导出导出 CSS时触发。导出 CSS 售后系统 SETTLE_05 远程费重复清单为 Excel（含省市区地址）
trigger_words:
- 远程费重复清单
- SETTLE_05
- 导出远程费清单
- 结算异常重复
agent_created: true
update_date: '2026-06-04'
data_source: CSS 售后系统数据库（dospaas）
last_verified: '2026-06-09'
---

# SETTLE_05 远程费重复清单导出

> ⚠️ **时效性说明**：远程费重复检测逻辑可能随系统变更，最后验证时间：2026-06-04

导出 `dos_settlement_cai_wu_jie_suan_ming_xi` 表中上月远程费重复的工单明细。

## 触发条件

- 用户要求导出远程费重复清单
- 用户提到 SETTLE_05 或结算异常重复
- 用户要求给清单加地址列

## 执行脚本

脚本位于 `scripts/export_settle05_v2.py`，直接运行：

```bash
python scripts/export_settle05_v2.py
```

## 脚本说明

1. **数据源**：阿里云 RDS 只读库 `dospaas`
2. **重复判断逻辑**：按 `shi_fu_yong_hu_ming` + `gong_dan_lian_xi_dian_hua` + `DATE(shi_fu_wan_gong_shi_jian)` 分组 HAVING COUNT(*) > 1
3. **关联表**：`dos_settlement_cai_wu_jie_suan_ming_xi` ↔ `dos_order_fu_wu_dan_history`（`guan_lian_ye_wu_bian_hao` = `case_number`）
4. **输出 14 列**：师傅、手机号、完工日、工单号、SN 码、远程费、费用合计、结算状态、网点、产品、省份、城市、区县、乡镇

## 地址字段编码转换

数据库地址字段存的是 GB/T 2260 12 位行政区划代码：
- `lian_xi_di_zhisheng` — 省
- `lian_xi_di_zhishi` — 市
- `lian_xi_di_zhiqu` — 区

脚本内置完整映射表，覆盖约 100 个常用代码。如需补充，在 `ADMIN_CODE_MAP` 字典中添加新条目。

## 注意事项

- 默认查询上月数据
- 所有重复均为 `daiShenHe`（待审核）状态
- 表 `dos_order_fu_wu_dan_history` 无独立乡镇字段



---

------

------

## 请勿使用

- 请勿用于非 CSS 售后系统的同类业务判断。
- 请勿用于实时数据查询（此技能聚焦规则/方案/流程说明）。

## 使用示例

**示例 1：规则查询**
用户："导出有什么规则？"
→ 技能应回答：读取该业务的规则配置和流程说明，按业务逻辑输出。

**示例 2：问题排查**
用户："导出遇到异常怎么办？"
→ 技能应回答：按该业务的异常处理流程逐步排查。

---
