---
name: mysql-vwll
version: 2.1.0
description: 条码履历平台生产数据库。连接 vwll RDS，查询 256 张表，追踪产品条码全生命周期。
trigger_words:
- 条码履历
- SN码查询
- 条码追踪
- 条码全生命周期
- vwll数据库
- mes数据
- 报修订单
- SN码
- vwll查询
- mes产品
- 安装信息
agent_created: false
update_date: '2026-06-30'
data_source: mysql-vwll | 2026-06-30
---

# VWLL 条码履历平台数据库查询技能

> **平台定位**：条码履历平台生产环境 — 追踪公司所有产品条码从生产→出库→物流→安装→售后的完整生命周期。
> **主表**：`rep_composite_order_0~9` — 大部分关键字段（SN码、销售区域、安装信息、经销商、物流等）都在这张表中。

---

## 1. 连接信息

| 项目 | 值 |
|------|----|
| 主机 | `rm-wz9dn7f4xk4viuj39oo.mysql.rds.aliyuncs.com` |
| 端口 | `3306` |
| 数据库 | `vwll` |
| 用户 | `chengjunjie` |
| 版本 | MySQL 5.7.44 |
| 表数 | 256 张 |
| 分片表组 | 17 组（`_0`~`_9`） |

## 2. 环境配置

```
C:\Users\209548\.workbuddy\binaries\python\envs\mysql-skill\Scripts\python.exe
```

依赖已安装：`pymysql`

## 3. 使用场景

### 场景 1：条码/序列号追溯查询（核心场景）

输入条码或 SN 码，追踪从生产→出库→物流→安装→售后的完整旅程。

**核心思路**：`rep_composite_order` 主表已包含绝大多数字段，直接查主表即可。

```
"帮我查下条码 XXXXXX 的全生命周期"
"这个 SN 码从生产到安装经历了什么？"
```

关联表：`rep_composite_order_*`（主表，90% 信息都在这里）→ `mes_productor_sn_detial`（SN 明细）

### 场景 2：安装信息关联查询

安装信息以 `as_` 开头，都在 rep_composite_order 主表中，也有独立表 `as_install_finish_*` 和 `as_v_i_service_jhp_*`。

```
"查一下单号 XXX 的安装信息"
"这个产品有没有安装记录？"
"查下安装师傅 RY27610 的工单"
```

关联表：
- `rep_composite_order_*` — 主表，包含 `as_doc_no`（安装单号）、`as_server_date`（安装时间）、`as_address`（安装地址）、`as_technical_code`（安装师傅工号）
- `as_install_finish_0~9` — 安装完成信息（382 万行）
- `as_v_i_service_jhp_0~9` — 综合服务信息（361 万行）

### 场景 3：销售区域/经销商查询

销售区域信息在 `rep_composite_order.cms_sales_area` 字段中，配置表是 `cms_sales_area_buyer_control`。

```
"查一下华南区域的条码数据"
"查下经销商 XXX 有多少订单"
"统计各销售区域的订单量"
```

关联表：
- `rep_composite_order_*` — 包含 `cms_sales_area`（销售区域）、`cms_buyer_name`（经销商名称）
- `cms_sales_area_buyer_control` — 销售区域买家控制表

### 场景 4：防伪/黑白名单验证

```
"查下这个条码在不在黑名单"
"验证 SN 码 XXXXX 的合法性"
```

关联表：`cms_sn_black_white_list`

### 场景 5：产品批次/物料追踪

```
"查一下物料号 XXXXX 的所有产品"
"查下批次 GLMO190901387 的订单"
```

关联表：`rep_composite_order.mes_pro_no`（产品批次号）、`mes_prodcutor_key_material_*`

### 场景 6：出库/物流查询

```
"查下这个条码的出库记录"
"物流订单 XXX 包含哪些条码"
```

关联表：`rep_composite_order.bc_out_order_no`（物流订单）、`bc_delivery_order_*`、`wms_*`

### 场景 7：异常排查

```
"查一下 XX 区域的安装异常"
"查下所有激活异常的条码"
```

关联表：`rep_composite_order.hq_status`（总部异常）、`is_exception`（综合异常）、`active_excption`（激活异常）

## 4. 使用方式

### 4.1 连接数据库

```python
import sys
sys.path.insert(0, r"C:\Users\209548\.workbuddy\skills\mysql-vwll\scripts")
from db import get_conn, exec_query, exec_query_one

conn = get_conn()
```

### 4.2 查询表列表

```python
from db import list_tables
tables = list_tables(conn)
print(f"共 {len(tables)} 张表")
```

### 4.3 查询表结构

```python
from db import describe_table
cols = describe_table(conn, "rep_composite_order_0")
for c in cols:
    print(f"{c['column_name']}: {c['data_type']} | {c['comment']}")
```

### 4.4 执行任意 SQL

```python
from db import exec_query
rows = exec_query(conn, "SELECT * FROM rep_composite_order_0 LIMIT 10")
for row in rows:
    print(dict(row))
```

## 5. 核心表结构详解

### 5.1 🌟 rep_composite_order_0~9 — 主表（每张 1262 万行）

**全 10 组分片，约 1.26 亿行数据。90% 的信息都在这里。**

| 字段 | 说明 | 示例值 |
|------|------|--------|
| `mes_sn` | **SN 码**（190800001510112190381016） | 190800001110112190381016 |
| `mes_u9_code` | U9 产品码 | 10112190381016 |
| `mes_pro_name` | 产品名称 | JSQ28-14G10...燃气热水器 |
| `mes_pro_type` | 产品型号 | JSQ28-14G10 |
| `mes_pro_no` | **产品批次号** | GLMO190901387 |
| `mes_pro_time` | 生产时间 | 2019-09-19 19:41:28 |
| `as_activated_state` | 激活状态（1=已激活） | 1 |
| `as_activate_date` | 激活时间 | 2019-11-16 11:54:44 |
| `as_is_check` | 是否核对（1=是） | 0 |
| `bc_in_order_no` | 入库单号 | GLDR190903567 |
| `bc_out_order_no` | **物流出库单号** | GLPS191000641 |
| `cms_sales_area` | **销售区域** | 华南经营管理中心 |
| `cms_sales_area_id` | 销售区域 ID | 03 |
| `cms_buyer_name` | **经销商名称** | 深圳xx科技有限公司 |
| `cms_buyer_id` | 经销商 ID | 106004.0135 |
| `bc_province_name` | 省 | 广东省 |
| `bc_city_name` | 市 | 深圳市 |
| `bc_aere_name` | 区/县 | 南山区... |
| `as_doc_no` | **安装单号** | 610019111601758 |
| `as_server_date` | 安装时间 | 2019-11-16 00:00:00 |
| `as_address` | 安装地址 | 广东省,深圳市,南山区... |
| `as_province_name` | 安装省 | 广东省 |
| `as_city_name` | 安装市 | 深圳市 |
| `as_area_name` | 安装区 | 南山区 |
| `as_technical_code` | **安装师傅工号** | RY27610 |
| `as_technical` | 安装师傅姓名 | 张三 |
| `as_unit_name` | 安装网点 | 深圳xx实业有限公司 |
| `as_center_name` | 服务中心 | 南山服务中心 |
| `o2o_order_no` | O2O 订单号 | - |
| `o2o_platform_name` | O2O 平台 | - |
| `hq_status` | 总部异常状态（0=正常） | 0 |
| `is_exception` | 综合异常（0=正常） | 0 |
| `active_excption` | 激活异常（0=正常） | 0 |
| `buy_area_status` | 买家区域异常 | 0 |
| `goods_type_id` | 产品品类 ID | 004 |
| `update_time` | 更新时间 | 2023-08-05 01:52:07 |

**数据规模**：
- `rep_composite_order_0`：1262 万行
- 10 组分片总计约 **1.26 亿行**
- 去重 SN 码：**1251 万**
- 去重安装单号：**350 万**
- 去重安装师傅：**6.7 万**
- 去重销售区域：**708**
- 去重经销商：**3440**

### 5.2 as_install_finish_0~9 — 安装完成信息（382 万行/组）

| 字段 | 说明 |
|------|------|
| `id` | 主键 |
| `doc_no` | 售后单号 |
| `css_id` | 售后系统ID |
| `consumer_name` | 客户名字 |
| `consumer_mobile` | 客户手机号 |
| `bar_code` | 条码 |
| `addr_province` | 省 |
| `addr_city` | 市 |
| `addr_area` | 区 |
| `addr_town` | 乡镇 |
| `address` | 详细地址 |

### 5.3 as_v_i_service_jhp_0~9 — 综合服务信息（361 万行/组）

| 字段 | 说明 |
|------|------|
| `doc_no` | 主键/单据号 |
| `css_id` | 售后系统ID |
| `server_date` | 服务时间 |
| `address` | 地址 |
| `province_name` | 省份 |
| `city_name` | 市 |
| `area_name` | 区县 |
| `town_name` | 乡镇 |
| `technical_code` | 技师工号 |
| `technical` | 技师名 |
| `unit_name` | 网点名 |
| `center_name` | 服务中心 |
| `bar_code` | 条码 |
| `rep_opt` | 服务类型 |
| `set_status` | 拉取状态 |

### 5.4 as_activity_info_0~9 — 活动信息（6.2 万行/组）

| 字段 | 说明 |
|------|------|
| `doc_no` | 售后单号 |
| `server_type` | 服务类型（1=安装 2=维修 3=抽检） |
| `bar_code` | 条码 |
| `part_bar_code` | 部件条码 |
| `lng` | 经度 |
| `lat` | 纬度 |
| `technical_code` | 技师工号 |
| `technical_name` | 技师名 |

### 5.5 mes_productor_sn_detial — SN 产品明细（3637 万行）

**非分片表，产品全生命周期 SN 明细。**

| 字段 | 说明 |
|------|------|
| `vwzt_id` | 履历平台ID |
| `part_code` | 产品物料号 |
| `lotid` | 批次ID |
| `id` | ID |

### 5.6 cms_sales_area_buyer_control — 销售区域买家控制

| 字段 | 说明 |
|------|------|
| `id` | 主键 |
| `sales_area` | **销售区域**（MUL 索引） |
| `sales_area_name` | 销售区域名称 |
| `area_status` | 区域状态（0=禁用 1=启用） |
| `buyer_status` | 经销商控制状态（0=禁用 1=启用） |
| `tenant_id` | 来源实例ID |
| `tenant_name` | 来源实例名称 |
| `role_code` | 角色权限 |
| `approve_status` | 审批状态 |

## 6. 常用查询模式

### 6.1 通过 SN 码查全部信息（主表）

```python
sn = '190800001110112190381016'

# 直接查主表，90% 信息都在这里
exec_query(conn, f"""
    SELECT mes_sn, mes_u9_code, mes_pro_name, mes_pro_type,
           mes_pro_no, mes_pro_time,  -- 产品信息
           cms_sales_area, cms_sales_area_id,  -- 销售区域
           cms_buyer_name, cms_buyer_id,  -- 经销商
           as_doc_no, as_server_date, as_address,  -- 安装信息
           as_technical_code, as_technical,  -- 安装师傅
           bc_out_order_no, bc_in_order_no,  -- 物流
           as_activated_state, as_activate_date,  -- 激活状态
           hq_status, is_exception, active_excption  -- 异常状态
    FROM rep_composite_order_0 
    WHERE mes_sn='{sn}'
    UNION ALL
    SELECT * FROM rep_composite_order_1 WHERE mes_sn='{sn}'
    UNION ALL ...  -- 跨 _0~_9
""")
```

### 6.2 通过销售区域查

```python
exec_query(conn, """
    SELECT cms_sales_area, cms_buyer_name, COUNT(*) as order_count
    FROM rep_composite_order_0 
    GROUP BY cms_sales_area, cms_buyer_name
    ORDER BY order_count DESC
    LIMIT 50
""")
```

### 6.3 通过安装单号查

```python
doc_no = '610019111601758'
exec_query(conn, f"""
    SELECT * FROM rep_composite_order_0 WHERE as_doc_no='{doc_no}'
    UNION ALL SELECT * FROM rep_composite_order_1 WHERE as_doc_no='{doc_no}'
    UNION ALL ...
""")
```

### 6.4 统计安装师傅的工单量

```python
exec_query(conn, """
    SELECT as_technical_code, as_technical, COUNT(*) as order_count
    FROM rep_composite_order_0 
    WHERE as_technical_code IS NOT NULL
    GROUP BY as_technical_code, as_technical
    ORDER BY order_count DESC
    LIMIT 100
""")
```

### 6.5 查异常订单

```python
# 查激活异常的
exec_query(conn, """
    SELECT mes_sn, mes_pro_name, cms_sales_area, cms_buyer_name,
           as_activate_date, active_excption, as_activated_state
    FROM rep_composite_order_0 
    WHERE active_excption != 0
    LIMIT 100
""")
```

## 7. 注意事项

- **主表优先**：`rep_composite_order_0~9` 是主表，90% 的信息都在这里面，优先查主表
- **分片表命名规范**：多数表使用 `_0`~`_9` 后缀分片，查询时需 `UNION ALL` 跨表
- **核心查询字段**：`mes_sn`（SN 码）、`as_doc_no`（安装单号）、`cms_sales_area`（销售区域）、`cms_buyer_name`（经销商）
- **安装信息**：以 `as_` 开头的字段都在主表中（`as_address`、`as_server_date`、`as_technical_code` 等）
- **密码已加密存储**：在 scripts/db.py 中，不要明文输出
- **连接超时**：read_timeout=30，大数据查询建议加 `LIMIT`
- **完整表结构文档**：见 `vwll_database_full_schema.md`（3952 行）



---

------

------

## For AI Agents

1. **TODO**: Add key rules for AI agents using this skill
2.