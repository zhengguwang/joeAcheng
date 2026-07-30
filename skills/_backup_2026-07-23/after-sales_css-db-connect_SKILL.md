---
name: "css-db-connect"
version: "1.0.0"
description: "CSS 售后系统 dospaas 数据库连接工具。当用户需要连接 dospaas 数据库执行 SQL 查询时触发。提供统一的数据库连接方法，包含只读库连接参数、凭据加载方式、公共查询函数。所有需要连接 dospaas 数据库的任务必须先加载此 Skill。"
trigger_words: ["css 数据库", "dospaas 连接", "售后数据库", "css db", "售后 sql", "sql 查询", "查数据库", "执行SQL", "数据库查询"]
agent_created: true
update_date: "2026-07-22"
data_source: "CSS 售后系统数据库配置 + 企业安全策略"
last_verified: "2026-07-22"
---

# CSS 数据库连接工具

> 🗄️ **数据库连接工具，不是查询执行器。** 提供统一的连接参数和可复用的 Python 模块。

---

## 数据库连接参数

| 参数 | 值 |
|------|-----|
| Host | `readonly-cluster-l3.mysql.rds.aliyuncs.com` |
| Port | `3306` |
| User | `dev_readonly` |
| Password | 环境变量 `CSS_DB_READONLY_PWD` |
| Database | `dospaas` |
| Charset | `utf8mb4` |

**凭据文件**：`~/.workbuddy/credentials/.env`

```
CSS_DB_READONLY_PWD=wBmc6%Ps
```

---

## 使用方式

### 方式 1：加载 Python 工具模块（推荐）

```python
# 1. 加载此 Skill 后，直接 import 工具模块
from scripts.css_db import CSSDatabase

# 2. 获取连接
with CSSDatabase.get_connection() as conn:
    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM dos_admin_schedule")
        print(cursor.fetchone())
```

### 方式 2：直接使用 pymysql

```python
import os, pymysql
from pathlib import Path

# 加载凭据
pwd = os.environ.get("CSS_DB_READONLY_PWD")
if not pwd:
    env_path = Path("~/.workbuddy/credentials/.env").expanduser()
    with open(env_path) as f:
        for line in f:
            if line.startswith("CSS_DB_READONLY_PWD"):
                pwd = line.split("=", 1)[1].strip()

conn = pymysql.connect(
    host="readonly-cluster-l3.mysql.rds.aliyuncs.com",
    port=3306,
    user="dev_readonly",
    password=pwd,
    database="dospaas",
    charset="utf8mb4",
    connect_timeout=10,
    read_timeout=30
)
```

### 方式 3：Shell（临时查询）

```bash
# 用环境变量方式
set -o allexport
source ~/.workbuddy/credentials/.env
set +o allexport

mysql -h readonly-cluster-l3.mysql.rds.aliyuncs.com \
      -P 3306 \
      -u dev_readonly \
      -p"$CSS_DB_READONLY_PWD" \
      dospaas \
      -e "SELECT COUNT(*) FROM dos_admin_schedule;"
```

---

## 注意事项

1. **只读权限**：`dev_readonly` 用户仅有只读权限，无法执行 INSERT/UPDATE/DELETE
2. **凭据安全**：密码存放在 `~/.workbuddy/credentials/.env`，**不要在回复或文件中明文输出**
3. **历史表查询**：业务流水表（工单/结算/配件）必须 `UNION ALL` 历史表，详见 `css-database-schema` skill
4. **超时配置**：连接超时 10s，读取超时 30s，适用于批量查询

---

## 关联 Skill

| Skill | 用途 |
|-------|------|
| `css-database-schema` | 表结构参考（888 张表、模块划分、字段说明） |
| `css-code-map` | 代码映射（业务→Java/Vue 文件） |
| `mysql-vwll` | 条码履历平台（vwll 数据库，256 张表） |

---

## 使用示例（Examples）

```python
# 查定时任务状态
from scripts.css_db import CSSDatabase

with CSSDatabase.get_connection() as conn:
    df = CSSDatabase.query_to_dataframe("""
        SELECT schedule_name, status, prev_fire_time, next_fire_time
        FROM dos_admin_schedule
        WHERE status = 1
        ORDER BY list_order
    """)
    print(df)
```

---

*CSS 数据库连接工具 v1.0.0 | 2026-07-22 | 由 Boss 提议创建，避免反复询问数据库连接信息*
