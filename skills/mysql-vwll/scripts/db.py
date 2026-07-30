"""
VWLL MySQL 数据库连接工具
阿里云 RDS: rm-wz9dn7f4xk4viuj39oo.mysql.rds.aliyuncs.com
数据库: vwll | 表数: 256
"""
import pymysql

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
import sys
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

DB_HOST = "rm-wz9dn7f4xk4viuj39oo.mysql.rds.aliyuncs.com"
DB_PORT = 3306
DB_USER = "chengjunjie"
DB_PASS = "tZ3q6l27V#"
DB_NAME = "vwll"
DB_CHARSET = "utf8mb4"


def get_conn(database=None):
    """获取数据库连接"""
    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASS,
        database=database or DB_NAME,
        charset=DB_CHARSET,
        connect_timeout=10,
        read_timeout=30,
        cursorclass=pymysql.cursors.DictCursor,
    )


def exec_query(conn, sql, params=None):
    """执行查询，返回列表"""
    cursor = conn.cursor()
    cursor.execute(sql, params or ())
    rows = cursor.fetchall()
    cursor.close()
    return rows


def exec_query_one(conn, sql, params=None):
    """执行查询，返回第一行"""
    cursor = conn.cursor()
    cursor.execute(sql, params or ())
    row = cursor.fetchone()
    cursor.close()
    return row


def list_tables(conn):
    """列出数据库中所有表及注释"""
    sql = """
        SELECT TABLE_NAME AS table_name, TABLE_COMMENT AS comment
        FROM information_schema.TABLES
        WHERE TABLE_SCHEMA = %s AND TABLE_TYPE = 'BASE TABLE'
        ORDER BY TABLE_NAME
    """
    return exec_query(conn, sql, (DB_NAME,))


def describe_table(conn, table_name):
    """查询表结构（字段名、类型、注释、主键）"""
    sql = """
        SELECT COLUMN_NAME AS column_name, DATA_TYPE AS data_type,
               COLUMN_KEY AS column_key, COLUMN_COMMENT AS comment
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
        ORDER BY ORDINAL_POSITION
    """
    return exec_query(conn, sql, (DB_NAME, table_name))


def get_shard_tables(conn, prefix):
    """根据前缀查找所有分片表（如 as_v_i_service_jhp -> as_v_i_service_jhp_0 ~ _9）"""
    tables = list_tables(conn)
    shards = [t for t in tables if t['table_name'].startswith(prefix)]
    return shards
