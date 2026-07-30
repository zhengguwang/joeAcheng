#!/usr/bin/env python
# 本地凭据加载（不写明文到代码，从 .env 读取）
def _load_local_creds():
    import os
    p = os.path.expanduser('~/.workbuddy/credentials/.env')
    if os.path.exists(p):
        for line in open(p, encoding='utf-8'):
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                k, v = line.split('=', 1)
                os.environ.setdefault(k.strip(), v.strip())
_load_local_creds()


"""从数据库查询已完成服务的 SN 码照片"""
import pymysql, json, sys
import os


# 本地凭据加载：环境变量缺失时从 ~/.workbuddy/credentials/.env 读取（不写明文到代码）
if not os.environ.get('CSS_DB_READONLY_PWD'):
    _env_file = os.path.join(os.path.expanduser('~'), '.workbuddy', 'credentials', '.env')
    try:
        with open(_env_file, encoding='utf-8') as _ef:
            for _ln in _ef:
                _ln = _ln.strip()
                if _ln and not _ln.startswith('#') and '=' in _ln:
                    _k, _v = _ln.split('=', 1)
                    os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))
    except FileNotFoundError:
        pass

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

DB_CONFIG = {
    "host": "readonly-cluster-l3.mysql.rds.aliyuncs.com",
    "port": 3306,
    "user": "dev_readonly",
    "password": os.environ.get('CSS_DB_READONLY_PWD'),
    "charset": "utf8mb4",
    "connect_timeout": 30,
}

LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 5

conn = pymysql.connect(**DB_CONFIG, database="dospaas")
cur = conn.cursor()

cur.execute("""
    SELECT id, chan_pin_ming_cheng, chan_pin_xing_hao, chan_pin_sn_ma,
           sn_ma_zhao_pian, ma_zhua_pai_zhao_pian, ocr_sn, input_time
    FROM dos_order_fu_wu_dan_chan_pin_ming_xi
    WHERE fu_wu_jie_guo = 'wanChengFuWu'
      AND sn_ma_zhao_pian IS NOT NULL
      AND ocr_sn IS NOT NULL
    ORDER BY id DESC
    LIMIT %s
""", (LIMIT,))

rows = cur.fetchall()
print("Found: {} records".format(len(rows)))

results = []
for row in rows:
    rid, name, model, sn, sn_photo, ma_photo, ocr, t = row
    name = name or ''
    model = model or ''
    sn = sn or ''
    ocr = ocr or ''

    photos = []
    try:
        data = json.loads(sn_photo) if isinstance(sn_photo, str) else sn_photo
        if isinstance(data, list):
            photos = data
    except:
        pass

    record = {
        "id": rid,
        "product": "{} {}".format(name, model).strip(),
        "sn_system": sn,
        "ocr_baidu": ocr,
        "photos": [p.get("filePath", "") for p in photos],
        "time": str(t),
    }
    results.append(record)

    print("\n--- ID: {} ---".format(rid))
    print("Product: {}".format(record["product"]))
    print("SN(system): {}".format(sn))
    print("OCR(Baidu): {}".format(ocr))
    print("Photos: {}".format(len(photos)))
    for p in photos:
        print("  {}".format(p.get("filePath", "")))

cur.close()
conn.close()

# 输出 JSON
output = sys.argv[2] if len(sys.argv) > 2 else None
if output:
    with open(output, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("\nSaved to: {}".format(output))
