-- ============================================================
-- 服务中心调整 — 大区运营划分表 SQL 模板
-- 核心表：dos_station_da_qu_yun_ying_hua_fen
-- ============================================================

-- 1. 查询当前配置（确认当前数据状态）
SELECT id, suo_shu_da_qu, suo_shu_cheng_shi, ge_qu_fu_wu_fen_bu,
       yun_ying_fu_ze_ren, yun_ying_zhuan_yuan
FROM dos_station_da_qu_yun_ying_hua_fen
WHERE suo_shu_da_qu IN ('${OLD_CENTER_IDS}')
ORDER BY suo_shu_cheng_shi;

-- 2. 新增新中心大区行
INSERT INTO dos_station_da_qu_yun_ying_hua_fen (
    id, suo_shu_da_qu, suo_shu_cheng_shi, ge_qu_fu_wu_fen_bu,
    yun_ying_fu_ze_ren, yun_ying_zhuan_yuan,
    create_time, update_time
) VALUES (
    '${NEW_CENTER_UUID}',
    '${NEW_CENTER_NAME}',
    '${CENTER_CITY}',            -- 新中心总部参考城市
    '',                          -- 无上级（或填上级分部ID）
    '${CENTER_MANAGER}',         -- 运营负责人
    '${CENTER_SPECIALIST}',      -- 运营专员
    NOW(), NOW()
);

-- 3. 将旧中心原有城市行的 ge_qu_fu_wu_fen_bu 指向新中心（软聚合）
UPDATE dos_station_da_qu_yun_ying_hua_fen
SET ge_qu_fu_wu_fen_bu = '${NEW_CENTER_UUID}',
    update_time = NOW()
WHERE suo_shu_da_qu IN ('${OLD_CENTER_IDS}');

-- 4. 验证聚合效果
-- 查询新中心时应能同时看到旧中心的城市归属
SELECT suo_shu_da_qu, suo_shu_cheng_shi, ge_qu_fu_wu_fen_bu
FROM dos_station_da_qu_yun_ying_hua_fen
WHERE ge_qu_fu_wu_fen_bu = '${NEW_CENTER_UUID}'
   OR suo_shu_da_qu = '${NEW_CENTER_UUID}'
ORDER BY suo_shu_da_qu, suo_shu_cheng_shi;
