#!/usr/bin/env python3
"""
CSS 售后系统数据库连接工具模块

提供统一的数据库连接方法和常用查询函数。
所有脚本通过此模块连接 dospaas 只读库。

用法:
    from css_db import CSSDatabase

    # 获取连接
    with CSSDatabase.get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1")

    # 直接查询到 DataFrame
    df = CSSDatabase.query_to_dataframe("SELECT * FROM dos_admin_schedule LIMIT 5")
"""

import os
from pathlib import Path
from typing import Optional, Any

__all__ = ["CSSDatabase"]

DB_HOST = "readonly-cluster-l3.mysql.rds.aliyuncs.com"
DB_PORT = 3306
DB_USER = "dev_readonly"
DB_NAME = "dospaas"
DB_CHARSET = "utf8mb4"
DB_TIMEOUT = 10
DB_READ_TIMEOUT = 30

ENV_VAR = "CSS_DB_READONLY_PWD"
CREDENTIALS_FILE = Path.home() / ".workbuddy" / "credentials" / ".env"


def _get_password() -> str:
    """从环境变量或凭据文件获取数据库密码"""
    pwd = os.environ.get(ENV_VAR)
    if pwd:
        return pwd
    if CREDENTIALS_FILE.exists():
        with open(CREDENTIALS_FILE) as f:
            for line in f:
                line = line.strip()
                if line.startswith(ENV_VAR):
                    return line.split("=", 1)[1].strip()
    raise RuntimeError(
        f"无法获取数据库密码。请设置环境变量 {ENV_VAR} "
        f"或确保凭据文件存在: {CREDENTIALS_FILE}"
    )


class CSSDatabase:
    """CSS 售后系统数据库连接工具类"""

    DB_CONFIG = {
        "host": DB_HOST,
        "port": DB_PORT,
        "user": DB_USER,
        "database": DB_NAME,
        "charset": DB_CHARSET,
        "connect_timeout": DB_TIMEOUT,
        "read_timeout": DB_READ_TIMEOUT,
    }

    @classmethod
    def get_connection(cls):
        """获取 dospaas 数据库连接"""
        import pymysql
        config = {**cls.DB_CONFIG, "password": _get_password()}
        return pymysql.connect(**config)

    @classmethod
    def execute_query(cls, sql: str, params: Optional[list] = None) -> list[dict]:
        """执行查询，返回字典列表"""
        conn = cls.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, params or [])
                columns = [desc[0] for desc in cursor.description]
                return [dict(zip(columns, row)) for row in cursor.fetchall()]
        finally:
            conn.close()

    @classmethod
    def query_to_dataframe(cls, sql: str, params: Optional[list] = None) -> Any:
        """执行查询并返回 pandas DataFrame"""
        rows = cls.execute_query(sql, params)
        try:
            import pandas as pd
            return pd.DataFrame(rows)
        except ImportError:
            return rows

    @classmethod
    def ping(cls) -> bool:
        """测试数据库连接是否正常"""
        try:
            conn = cls.get_connection()
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1")
            conn.close()
            return True
        except Exception:
            return False
