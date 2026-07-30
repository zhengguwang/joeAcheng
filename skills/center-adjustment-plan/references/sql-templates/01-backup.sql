-- ============================================================
-- 服务中心调整 — 数据备份 SQL 模板
-- 执行前必做：全量备份受影响表
-- ============================================================

-- 1. 大区运营划分表备份
CREATE TABLE bak_${BACKUP_DATE}_da_qu_yun_ying_hua_fen AS
SELECT * FROM dos_station_da_qu_yun_ying_hua_fen
WHERE suo_shu_da_qu IN ('${OLD_CENTER_IDS}');

-- 2. 网点基础信息表备份
CREATE TABLE bak_${BACKUP_DATE}_wang_dian_ji_chu AS
SELECT * FROM dos_station_wang_dian_ji_chu_xin_xi
WHERE suo_shu_fen_gong_si IN ('${OLD_CENTER_IDS}');

-- 3. 服务单活跃数据备份
CREATE TABLE bak_${BACKUP_DATE}_fu_wu_dan_active AS
SELECT * FROM dos_order_fu_wu_dan
WHERE da_qu IN ('${OLD_CENTER_IDS}')
  AND zhuang_tai NOT IN ('已完工', '已关闭', '已结算');

-- 4. 服务单当年已完结数据备份
CREATE TABLE bak_${BACKUP_DATE}_fu_wu_dan_completed AS
SELECT * FROM dos_order_fu_wu_dan
WHERE da_qu IN ('${OLD_CENTER_IDS}')
  AND zhuang_tai IN ('已完工', '已关闭', '已结算')
  AND update_time >= '${CURRENT_YEAR}-01-01 00:00:00'
  AND update_time < '${IMPLEMENT_DATE} 00:00:00';

-- 5. 投诉单备份
CREATE TABLE bak_${BACKUP_DATE}_complaint AS
SELECT * FROM dos_order_tou_su_dan
WHERE ze_ren_bu_men IN ('${OLD_CENTER_IDS}');

-- 6. 其他模块按实际表名逐一备份...
-- 建议：将所有需要更新的表统一切换成 bak_${BACKUP_DATE}_ 前缀

-- ============================================================
-- 备份验证
-- ============================================================
SELECT '备份完成' as status, COUNT(*) as count FROM bak_${BACKUP_DATE}_da_qu_yun_ying_hua_fen
UNION ALL
SELECT '网点备份', COUNT(*) FROM bak_${BACKUP_DATE}_wang_dian_ji_chu;
