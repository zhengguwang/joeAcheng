---
name: css-workbench-monitor-optimization
version: 1.0.0
description: 当用户需要查询或了解CSS时触发。CSS 售后系统个人工作台工单监控板优化方案 — 新增妥投未完工监控、待预约统计范围调整、监控项展示配置
trigger_words:
- 工单监控板
- 个人工作台
- 监控项配置
- 妥投未完工
- 妥投状态
- 待预约统计
- 工单监控展示
- dos_user_monitor_config
agent_created: true
update_date: '2026-06-30'
data_source: CSS 售后系统内部需求（需求描述 + 现场确认）
last_verified: '2026-06-25'
references:
- ~/.workbuddy/skills/after-sales/css-workbench-monitor-optimization/方案模板.md
- ~/.workbuddy/skills/after-sales/css-database-schema
- ~/.workbuddy/skills/after-sales/css-order-routing
## 请勿使用

- 请勿用于非 CSS 售后系统的同类业务判断。
- 请勿用于实时数据查询（此技能聚焦规则/方案/流程说明）。

---

# CSS 个人工作台工单监控板优化

## 概述

CSS 售后系统个人工作台工单监控板优化需求，涵盖三个维度：
1. 新增"妥投未完工"监控项（含 48H 内 / 超 48H 分时段 + 工单来源筛选）
2. 待预约监控项增加【待师傅预约】节点统计
3. 监控项展示可配置（用户级配置表）

## 核心数据资产

### 服务单表 `order_fu_wu_dan`

| 字段 | 类型 | 说明 |
|------|------|------|
| `tuoTouShiJian` | datetime | 妥投时间（物流签收时间），**不为空**即表示已妥投 |
| `tuoTouZhuangTai` | varchar | 妥投状态 |
| `liuChengZhuangTai` | varchar | 流程状态：待网点处理、待师傅预约、待师傅打卡、待师傅完工 等 |
| `gongDanLeiXing` | varchar | 工单类型：安装/报单安装、安装/换新安装 等 |
| `gongDanLaiYuan` | varchar | 工单来源：京东订单转单、天猫订单转单、抖音订单转单 等 |
| `wangDianId` | bigint | 所属网点 ID（用于数据权限过滤） |

> ⚠️ 字段命名注意：CSS 服务单表使用**驼峰命名**（如 `tuoTouShiJian`），不是下划线。

### 需求确认流程（必做步骤）

撰写 CSS 工单监控板优化方案时，按以下顺序进行：

1. **加载售后领域知识** → 调用 `after-sales-knowledge` skill 了解路由中枢，再按需加载 `css-order-routing`（工单状态）、`css-database-schema`（表结构）
2. **确认业务字段** → 联系开发/业务方确认关键字段所在的表、字段名、命名风格（驼峰/下划线）、是否有数据
3. **输出解决方案** → 按以下模板结构撰写

## 方案标准模板

### 1. 背景与目标
简述当前监控盲区 / 待优化点，明确需求目标。

### 2. 需求详述
每个子需求独立展开：
- **2.1 新增监控项** → 统计条件表格（流程状态、工单类型、时间字段约束）、数据权限（网点/中心）、分时段规则、明细窗口筛选
- **2.2 现有监控项调整** → 原逻辑 vs 新逻辑对比表
- **2.3 配置能力** → 配置入口、弹窗设计、配置项清单、存储方式（推荐 `dos_user_monitor_config` 表）、生效逻辑

### 3. 功能设计
- 整体流程（定时任务 / 预计算 / 缓存策略）
- 字段确认说明
- 数据权限 SQL 示意
- UI 交互说明

### 4. 数据设计
- 核心查询 SQL（汇总 + 明细，带分时段 + 来源筛选）
- 配置表 DDL（推荐结构见下方）
- 监控项标识字典

### 5. 影响范围
- 新增/修改清单（前端、后端 API、数据库）
- 风险点（性能、兼容性）
- 开放问题（待确认项）

## 配置表设计

```sql
CREATE TABLE `dos_user_monitor_config` (
    `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键',
    `user_id` BIGINT NOT NULL COMMENT '用户ID',
    `monitor_item_key` VARCHAR(50) NOT NULL COMMENT '监控项标识',
    `visible` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否可见：1-可见 0-隐藏',
    `sort_order` INT NOT NULL DEFAULT 0 COMMENT '排序序号',
    `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_user_item` (`user_id`, `monitor_item_key`),
    KEY `idx_user_id` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户工单监控配置表';
```

### 监控项标识字典

| Key | 中文名称 | 说明 |
|-----|---------|------|
| `pending_appointment` | 待预约 | 待网点处理 + 待师傅预约 |
| `pending_dispatch` | 待派工 | — |
| `overdue_unfinished` | 超时未完工 | 含 24H/72H/7D |
| `delivered_unfinished` | 妥投未完工 | **新增项**，含 48H内/超48H |
| `pending_followup` | 待回访 | — |
| `pending_complaint` | 待投诉处理 | — |

## 常见 SQL 片段

### 妥投未完工汇总

```sql
SELECT
    COUNT(*) AS total_count,
    SUM(CASE WHEN TIMESTAMPDIFF(HOUR, tuoTouShiJian, NOW()) <= 48 THEN 1 ELSE 0 END) AS within_48h,
    SUM(CASE WHEN TIMESTAMPDIFF(HOUR, tuoTouShiJian, NOW()) > 48 THEN 1 ELSE 0 END) AS exceed_48h
FROM order_fu_wu_dan
WHERE liuChengZhuangTai IN ('待网点处理', '待师傅预约', '待师傅打卡', '待师傅完工')
    AND gongDanLeiXing IN ('安装/报单安装', '安装/换新安装')
    AND tuoTouShiJian IS NOT NULL
    AND fuWuDanZhuangTai NOT IN ('已完成', '已结算')
    -- 数据权限根据角色追加
```

### 待预约统计（调整后）

```sql
SELECT COUNT(*) AS pendingAppointmentCount
FROM order_fu_wu_dan
WHERE liuChengZhuangTai IN ('待网点处理', '待师傅预约')
    AND fuWuDanZhuangTai NOT IN ('已完成', '已结算')
```

## 设计原则

1. **字段先确认再写方案** — 避免假设字段名/所在表导致方案不可用
2. **妥投字段直接查服务单表** — `order_fu_wu_dan` 上已有 `tuoTouShiJian`，无需跨表 JOIN
3. **分时段参考现有模式** — 超时未完工用 24H/72H/7D，妥投用 48H内/超48H
4. **数据权限复用现有逻辑** — 网点只看本网点，中心看所有下辖网点
5. **配置推荐用户级表存储** — 跨设备同步优于 localStorage
6. **默认全选** — 新人首次进入时不遗漏监控项

## 使用示例

### 示例 1：新增妥投未完工监控需求
```
用户：工单监控要增加妥投未完工监控
→ 加载本 Skill
→ 确认 tuoTouShiJian 字段有数据
→ 按模板输出：统计条件（流程状态+工单类型+妥投时间不为空）、数据权限、48H分时段、明细窗口来源筛选
→ 输出 SQL（直接查 order_fu_wu_dan，不需 JOIN ding_dan_biao）
```

### 示例 2：用户想配置监控项展示
```
用户：工控监控想自己选择显示哪些项
→ 加载本 Skill
→ 输出配置表设计 + 配置弹窗交互 + 读写 API
→ 推荐 dos_user_monitor_config 表存储
```