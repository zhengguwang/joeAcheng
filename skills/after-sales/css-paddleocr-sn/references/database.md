# CSS 售后系统 SN 码照片相关表结构

## 核心表：dos_order_fu_wu_dan_chan_pin_ming_xi（服务单产品明细）

### 关键字段

| 字段名 | 类型 | 说明 |
|--------|------|------|
| `id` | int | 主键 |
| `fu_wu_dan_chan_pin_bian_hao` | varchar(32) | 服务单产品编号 |
| `chan_pin_ming_cheng` | varchar(128) | 产品名称 |
| `chan_pin_xing_hao` | varchar(64) | 产品型号 |
| `chan_pin_sn_ma` | varchar(64) | SN码（条形码，系统标准值） |
| `fu_wu_jie_guo` | varchar(32) | 服务结果：`wanChengFuWu`=完成，`quXiaoFuWu`=取消 |
| `sn_ma_zhao_pian` | json | SN码照片 |
| `ma_zhua_pai_zhao_pian` | json | SN码抓拍照片（备用） |
| `ocr_sn` | varchar(64) | 百度OCR识别的SN码 |
| `input_time` | datetime | 创建时间 |
| `shi_fu_wan_gong_shi_jian` | datetime | 师傅完工时间 |
| `wang_dian_bian_hao` | varchar(64) | 网点编号 |
| `wang_dian_ming_cheng` | varchar(64) | 网点名称 |

### sn_ma_zhao_pian JSON 格式

```json
[{
    "fileName": "photo_001.jpg",
    "filePath": "/public/order/order_fu_wu_dan_chan_pin_ming_xi/sn_ma_zhao_pian/2026/06/05/2026060511193400060.jpg",
    "fileSize": 152669,
    "fileType": "jpg"
}]
```

### 关联表

| 表名 | 关系 | 说明 |
|------|------|------|
| `dos_order_fu_wu_dan` | 父表 | 服务单主表（在途） |
| `dos_order_fu_wu_dan_history` | 父表 | 服务单历史表（约1500万行） |

### 数据库连接

```
Host: readonly-cluster-l3.mysql.rds.aliyuncs.com
Port: 3306
User: dev_readonly
Password: 见环境变量 CSS_DB_READONLY_PWD（勿写明文入库）
Database: dospaas
```

### 常用查询

```sql
-- 查最近已完成且有SN照片的明细
SELECT id, chan_pin_sn_ma, ocr_sn, sn_ma_zhao_pian
FROM dos_order_fu_wu_dan_chan_pin_ming_xi
WHERE fu_wu_jie_guo = 'wanChengFuWu'
  AND sn_ma_zhao_pian IS NOT NULL
ORDER BY id DESC LIMIT 10;

-- 按时间范围查询（近2天）
SELECT id, chan_pin_sn_ma, ocr_sn
FROM dos_order_fu_wu_dan_chan_pin_ming_xi
WHERE fu_wu_jie_guo = 'wanChengFuWu'
  AND input_time >= DATE_SUB(NOW(), INTERVAL 2 DAY)
  AND sn_ma_zhao_pian IS NOT NULL
ORDER BY id DESC LIMIT 10;
```
