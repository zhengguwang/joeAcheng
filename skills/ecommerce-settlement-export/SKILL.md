---
name: ecommerce-settlement-export
description: "CSS 售后系统电商渠道安装单财务结算明细导出。当用户要求导出电商渠道（京东/天猫/抖音/苏宁/拼多多/O2O/班牛）的安装单结算数据时触发。每月导出一次，ASK模式询问用户时间范围后执行。"
agent_created: true
update_date: "2026-07-02"
data_source: "WorkBuddy 安装 / 自研"
version: "1.0.0"
trigger_words: ["ecommerce", "settlement"]
---

# 电商安装单结算明细导出 Skill

## 功能

从 CSS 售后系统数据库导出**电商渠道 + 安装单**的财务结算明细，输出为 35 列标准 Excel 文件。

**筛选条件固定为：**
- ✅ 仅安装单（`jie_suan_lei_xing = 'I'`）
- ✅ 7 个电商来源：京东订单转单、天猫订单转单、抖音订单转单、苏宁订单转单、拼多多订单转单、O2O转单、班牛转单
- ✅ 时间范围由用户指定（完工时间）

## 触发条件

当用户表达以下意图时触发此 skill：
- "帮我导一下电商安装单的结算数据"
- "导出上个月的电商安装结算"
- "做一份电商渠道安装单结算表"
- "导出结算明细，只要电商的安装单"
- 任何提及"电商 + 安装 + 结算导出"或"O2O/班牛 + 结算导出"的请求

## 工作流

### Step 1: 询问时间范围（ASK 模式）

**必须先问用户，不要猜测时间。** 用以下方式提问：

> 要导出哪个时间段的电商安装结算数据？
> 
> 1. 指定完工月份（如：2025年6月）
> 2. 指定起止日期（如：2025-06-01 ~ 2025-06-30）
> 3. 无需筛选完整月份也可指定任意起止日期

如果用户只给了月份（如 "2025年6月"），则计算：
- `start_date` = `{year}-{month}-01`
- `end_date` = 下个月 1 号（作为 SQL 的 `<` 条件，等价于 6月30日 23:59:59）

### Step 2: 执行导出脚本

```bash
cd C:\Users\209548\.workbuddy\skills\ecommerce-settlement-export
"C:\Users\209548\.workbuddy\binaries\python\envs\default\Scripts\python.exe" scripts/export_script.py <start_date> <end_date> <output_path>
```

参数说明：
- `start_date`: 开始日期，格式 YYYY-MM-DD（如 2025-06-01）
- `end_date`: 结束日期（不含），格式 YYYY-MM-DD（如 2025-07-01 表示到6月底）
- `output_path`: 输出 Excel 文件路径

**输出路径约定：** 导出到当前工作区目录，文件名格式：
`财务结算明细_<年月>_电商安装_师傅完工.xlsx`

例如 2025年6月：
`C:\Users\209548\WorkBuddy\<工作区>/财务结算明细_202506_电商安装_师傅完工.xlsx`

### Step 3: 验证结果

脚本执行完成后，检查输出文件中：
- 行数是否合理（通常每月 10~15 万行）
- 列数是否为 35 列
- 时间范围是否在用户指定范围内

### Step 4: 呈现给用户

```python
present_files(["<output_path>"])
```

## 输出文件说明

**35 列：**

| # | 列名 | 来源表 | 类型 |
|---|------|--------|------|
| 1 | 所属月份 | settlement | 文本 |
| 2 | 关联业务编号 | settlement | 文本 |
| 3 | 师傅用户名 | settlement | 文本 |
| 4 | 师傅姓名 | settlement | 文本 |
| 5 | 师傅电话 | settlement | 文本 |
| 6 | SN码 | settlement | 文本 |
| 7 | 产品名称 | settlement | 文本 |
| 8 | 产品编号 | settlement | 文本 |
| 9 | 结算状态 | settlement | 文本 |
| 10 | 结算时间 | settlement | 日期 |
| 11 | 工单服务费 | settlement | 金额 |
| 12 | 远程费 | settlement | 金额 |
| 13 | 好评激励费 | settlement | 金额 |
| 14 | 扣罚费 | settlement | 金额 |
| 15 | 费用总计 | settlement | 金额 |
| 16 | 应结服务费 | settlement | 金额 |
| 17 | 应结远程费 | settlement | 金额 |
| 18 | 应结费用总计 | settlement | 金额 |
| 19 | 结算标签 | settlement | 文本 |
| 20 | 结算备注 | settlement | 文本 |
| 21 | 是否异常 | settlement | 整数 |
| 22 | 扣罚原因 | settlement | 文本 |
| 23 | 考核标准 | settlement | 文本 |
| 24 | 财务扣罚金额 | settlement | 金额 |
| 25 | 一级网点 | settlement | 文本 |
| 26 | 服务中心 | settlement | 文本 |
| 27 | 品牌 | settlement | 文本 |
| 28 | 结算类型 | settlement | 文本 |
| 29 | 师傅完工时间 | fu_wu_dan | 日期 |
| 30 | 网点名称 | fu_wu_dan | 文本 |
| 31 | 联系电话 | fu_wu_dan | 文本 |
| 32 | 客户地址 | fu_wu_dan | 文本 |
| 33 | 省 | fu_wu_dan | 文本 |
| 34 | 市 | fu_wu_dan | 文本 |
| 35 | 区 | fu_wu_dan | 文本 |

## 技术细节

### SQL 核心

```sql
SELECT {35列}
FROM dos_settlement_cai_wu_jie_suan_ming_xi_history s
INNER JOIN dos_order_fu_wu_dan_history f ON s.guan_lian_ye_wu_bian_hao = f.case_number
WHERE s.gong_dan_lai_yuan IN ('jingDongDingDanZhuanDan', 'tianMaoDingDanZhuanDan', ...)
  AND s.jie_suan_lei_xing = 'I'
  AND f.shi_fu_wan_gong_shi_jian >= '{start_date}'
  AND f.shi_fu_wan_gong_shi_jian < '{end_date}'
```

### 已知约束

- **历史表**: 时间超过 3 个月的数据都在 `_history` 表（11M+ 行），当前表（73万行）仅存近期数据
- **Join key**: `settlement.guan_lian_ye_wu_bian_hao` = `fu_wu_dan.case_number`
- **DB**: `dospaas` @ `readonly-cluster-l3.mysql.rds.aliyuncs.com:3306`
- **用户**: `dev_readonly` / 密码存在 `C:\Users\209548\CodeBuddy\20260523163443\.env`
- **时间字段**: 使用 `fu_wu_dan_history.shi_fu_wan_gong_shi_jian`（师傅完工时间）
- **来源字段**: 结算表自身有 `gong_dan_lai_yuan` 字段（拼音码，非中文显示名）

### 电商来源映射

| 拼音码 | 中文名 |
|--------|--------|
| jingDongDingDanZhuanDan | 京东订单转单 |
| tianMaoDingDanZhuanDan | 天猫订单转单 |
| douYinDingDanZhuanDan | 抖音订单转单 |
| suNingDingDanZhuanDan | 苏宁订单转单 |
| pinDuoDuoDingDanZhuanDan | 拼多多订单转单 |
| o2oZhuanDan | O2O转单 |
| banNiuDingDanZhuanDan | 班牛转单 |

### 性能说明

- 查询涉及 11M+15M 两张大表 INNER JOIN，通常耗时 30~60 秒
- 返回 ~13万 行（一个月），输出 Excel ~32MB
- 建议在非高峰时段执行
