# -*- coding: utf-8 -*-
"""导出 SETTLE_05 远程费重复清单 → Excel (带省市区明文)"""

# ===== 自动加载压缩中间件 (COMPRESS-001) =====
import sys
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor
compressor = get_compressor()
# ==============================================

import pymysql
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from datetime import datetime
from dateutil.relativedelta import relativedelta

# 加载四级行政区划映射表
import json, os
_map_file = os.path.join(os.path.dirname(__file__), 'admin_code_map_full.json')
with open(_map_file, 'r', encoding='utf-8') as f:
    ADMIN_CODE_MAP = json.load(f)

today = datetime.now()
settlement_month = (today - relativedelta(months=1)).strftime("%Y-%m")

conn = pymysql.connect(
    host="readonly-cluster-l3.mysql.rds.aliyuncs.com", port=3306,
    user="dev_readonly", password="wBmc6%Ps",
    database="dospaas", charset="utf8mb4"
)

# 将行政区代码转明文
def code_to_name(code):
    if not code:
        return ""
    return ADMIN_CODE_MAP.get(code, code)

def q(sql, params=None):
    with conn.cursor() as cur:
        cur.execute(sql, params)
        cols = [d[0] for d in cur.description] if cur.description else []
        return cols, cur.fetchall()

print(f"查询 {settlement_month} 月远程费重复...")
cols1, dups = q(f"""
    SELECT a.shi_fu_yong_hu_ming, b.gong_dan_lian_xi_dian_hua, date(b.shi_fu_wan_gong_shi_jian), b.ke_hu_di_zhi
    FROM dos_settlement_cai_wu_jie_suan_ming_xi a
    INNER JOIN dos_order_fu_wu_dan_history b ON a.guan_lian_ye_wu_bian_hao=b.case_number
    WHERE a.suo_shu_yue_fen=%s AND a.yuan_cheng_fei>0
    GROUP BY a.shi_fu_yong_hu_ming, b.gong_dan_lian_xi_dian_hua, date(b.shi_fu_wan_gong_shi_jian), b.ke_hu_di_zhi
    HAVING COUNT(*)>1
""", (settlement_month,))

print(f"找到 {len(dups)} 组重复\n拉取明细...")

all_rows = []
for name, phone, dt, town_code in dups:
    _, details = q("""
        SELECT a.guan_lian_ye_wu_bian_hao, a.sn_ma, a.yuan_cheng_fei, a.fei_yong_zong_ji,
               a.jie_suan_zhuang_tai,
               b.wang_dian_ming_cheng, b.chan_pin_ming_cheng,
               b.lian_xi_di_zhisheng, b.lian_xi_di_zhishi, b.lian_xi_di_zhiqu, b.ke_hu_di_zhi
        FROM dos_settlement_cai_wu_jie_suan_ming_xi a
        INNER JOIN dos_order_fu_wu_dan_history b ON a.guan_lian_ye_wu_bian_hao=b.case_number
        WHERE a.shi_fu_yong_hu_ming=%s AND b.gong_dan_lian_xi_dian_hua=%s
          AND date(b.shi_fu_wan_gong_shi_jian)=%s AND a.suo_shu_yue_fen=%s AND a.yuan_cheng_fei>0
          AND (b.ke_hu_di_zhi=%s OR (b.ke_hu_di_zhi IS NULL AND %s IS NULL))
        ORDER BY date(b.shi_fu_wan_gong_shi_jian), a.guan_lian_ye_wu_bian_hao
    """, (name, phone, dt, settlement_month, town_code, town_code))
    for row in details:
        all_rows.append((name, phone, str(dt)) + row)

print(f"共 {len(all_rows)} 条明细")

# 将行政区代码转明文
def code_to_name(code):
    if not code:
        return ""
    return ADMIN_CODE_MAP.get(code, code)

# Excel
outpath = "远程费重复清单_202605_四级地址.xlsx"
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill

wb = openpyxl.Workbook()
ws = wb.active
ws.title = f"远程费重复_{settlement_month}"

headers = ["师傅","手机号","完工日","工单号","SN 码","远程费","费用合计","结算状态","网点","产品","省份","城市","区县","乡镇"]
hfont = Font(name="宋体",size=10,bold=True)
hfill = PatternFill(start_color="FFC7CE",end_color="FFC7CE",fill_type="solid")
tb = Border(left=Side("thin"),right=Side("thin"),top=Side("thin"),bottom=Side("thin"))
dfont = Font(name="宋体",size=10)
ca = Alignment(horizontal="center",vertical="center")
la = Alignment(horizontal="left",vertical="center")

for c,h in enumerate(headers,1):
    cell=ws.cell(row=1,column=c,value=h)
    cell.font=hfont; cell.fill=hfill; cell.alignment=ca; cell.border=tb

for r,row in enumerate(all_rows,2):
    name,phone,dt,case,sn,rf,tf,st,shop,prod,prov_code,city_code,district_code,town = row
    # 转换行政区代码为明文
    prov = code_to_name(prov_code)
    city = code_to_name(city_code)
    district = code_to_name(district_code)
    town_name = code_to_name(town) if town else ""
    vals=[name,phone,dt,case,sn,rf or 0,tf or 0,st or "",shop or "",prod or "",prov,city,district,town_name]
    for c,v in enumerate(vals,1):
        cell=ws.cell(row=r,column=c,value=v)
        cell.font=dfont; cell.border=tb
        cell.alignment=ca if c in(1,2,3,4,6,7,8) else la

for i,w in enumerate([14,15,12,28,20,12,14,12,22,22,12,12,12,12]):
    ws.column_dimensions[chr(65+i)].width=w

tr = len(all_rows)+2
ws.merge_cells(start_row=tr,start_column=1,end_row=tr,end_column=5)
ws.cell(row=tr,column=1,value=f"共 {len(dups)} 组重复，{len(all_rows)} 条明细").font=Font(name="宋体",size=10,bold=True)
c6=ws.cell(row=tr,column=6,value=sum(r[5] for r in all_rows))
c6.font=Font(name="宋体",size=10,bold=True); c6.number_format='#,##0.00'
c7=ws.cell(row=tr,column=7,value=sum(r[6] for r in all_rows if r[6]))
c7.font=Font(name="宋体",size=10,bold=True); c7.number_format='#,##0.00'

wb.save(outpath)
print(f"✅ Excel: {outpath}")
print(f"   远程费合计：¥{sum(r[5] for r in all_rows):,.2f}")

conn.close()

# 工单号清单（自动压缩长输出）
print("\n" + "="*60)
print("工单号清单：")
print("="*60)
case_numbers = sorted(set(r[3] for r in all_rows))
output_lines = [f"  {cn}" for cn in case_numbers]
print("\n".join(output_lines))
