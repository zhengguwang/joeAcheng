-- ============================================================
-- 服务中心调整 — 回滚 SQL 模板
-- ⚠️ 回滚前确保所有数据已备份
-- ============================================================

-- 1. 大区运营划分表回滚
-- 删除新中心行
DELETE FROM dos_station_da_qu_yun_ying_hua_fen
WHERE id = '${NEW_CENTER_UUID}';

-- 清除旧中心的 ge_qu_fu_wu_fen_bu 聚合字段
UPDATE dos_station_da_qu_yun_ying_hua_fen
SET ge_qu_fu_wu_fen_bu = '',
    update_time = NOW()
WHERE suo_shu_da_qu IN ('${OLD_CENTER_IDS}');

-- 2. 网点信息表回滚
UPDATE dos_station_wang_dian_ji_chu_xin_xi
SET suo_shu_fen_gong_si = '${OLD_DEPARTMENT_1}',
    da_qu_fu_ze_ren = '${OLD_MANAGER_1}',
    update_time = NOW()
WHERE suo_shu_fen_gong_si = '${NEW_CENTER_UUID}'
  AND (条件：原属旧中心1的网点);

UPDATE dos_station_wang_dian_ji_chu_xin_xi
SET suo_shu_fen_gong_si = '${OLD_DEPARTMENT_2}',
    da_qu_fu_ze_ren = '${OLD_MANAGER_2}',
    update_time = NOW()
WHERE suo_shu_fen_gong_si = '${NEW_CENTER_UUID}'
  AND (条件：原属旧中心2的网点);

-- 3. 工单数据回滚
-- 方案 A：从备份表恢复（推荐）
TRUNCATE TABLE dos_order_fu_wu_dan;
INSERT INTO dos_order_fu_wu_dan SELECT * FROM bak_${BACKUP_DATE}_fu_wu_dan_active
UNION ALL
SELECT * FROM bak_${BACKUP_DATE}_fu_wu_dan_completed
WHERE id NOT IN (SELECT id FROM bak_${BACKUP_DATE}_fu_wu_dan_active);

-- 方案 B：逐个表手动恢复（不推荐，容易遗漏）
UPDATE dos_order_fu_wu_dan
SET da_qu = CASE
    WHEN yuan_shi_da_qu = '旧中心1' THEN 'OLD1_UUID'
    WHEN yuan_shi_da_qu = '旧中心2' THEN 'OLD2_UUID'
    ELSE da_qu
END
WHERE da_qu = '${NEW_CENTER_UUID}'
  AND yuan_shi_da_qu IS NOT NULL;

-- 4. 代码回滚
-- 撤销 SpecialRegion() 中新增的 case
-- 还原跨区完工豁免 R14 规则
-- （需要开发手动回退代码版本）

-- 5. 验证回滚结果
SELECT '回滚完成' as status, COUNT(*) as total
FROM dos_station_da_qu_yun_ying_hua_fen
WHERE suo_shu_da_qu = '${NEW_CENTER_UUID}';
-- 预期结果：查询不到新中心行，旧中心无 ge_qu_fu_wu_fen_bu 聚合
