# 完工结算规则表 — 方案设计文档（主子表结构 · 白名单）

> 需求单号：2026184345
> 日期：2026-06-04
> 规则维护方：业务侧
> 🆕 **业务确认**：规则表定位为**白名单**——满足规则的工单允许进入结算，优先级高于厨热一刀切兜底逻辑
> **参考文件**：笃实方案《进入结算明细逻辑说明.docx》《特殊考核标准逻辑说明.docx》（注意时效性，非最新版本）

---

## 一、背景

CSS系统中完工是否进入结算，当前存在 **两段硬编码/配置化控制**，缺乏灵活性：

1. **厨热产品一刀切**：代码里写死 `if (产品分类 == "厨热") → 不结算` → **保留作为兜底逻辑**
2. **PC完工安全结算产品分类配置**：系统设置中维护品类编码列表（太阳能平板集热器、新能源水箱、采暖炉等），命中列表的产品PC完工不结算 → **删除，由规则表承接**

业务侧需要根据不同区域市场策略、不同完工方式动态调整是否进入结算，且后续可能扩展到网点等其他维度。统一收归到规则表管理，**规则表优先级高于兜底逻辑**。

## 二、现有结算逻辑参考（笃实方案，注意时效性）

> 以下为笃实方案文档中的核心结算链路，可能与当前系统实际情况有差异。

### 2.1 结算前置条件

```
服务单完工
    ├── 测试单？→ 不结算
    ├── 含异常标签(snMaChongFuAnZhuang/snMaYiChang/wuSnZhaoPian)？→ 不结算
    ├── 投诉单关联工单类型为空？→ 不结算
    ├── 结算产品系列 = 电热水龙头？→ 不结算
    ├── 付款对象 = 客户？→ 不结算  ← 核心判断
    ├── 付款对象 = 厂家？→ 进入结算 ← 核心判断
    ├── 网点编号为空？→ 不结算
    └── 服务结果 = 取消服务？→ 不结算
```

### 2.2 付款对象判定（部分工单类型）

| 工单类型 | 条件 | 付款对象 |
|---------|------|:---:|
| 测量单 | APP完工 | 厂家 |
| 测量单 | PC完工 | 厂家 |
| 安装单 | 上门含"安装" | 厂家 |
| 安装单 | 上门不含"安装" | 客户 |
| 清洗单 | 虚拟产品 | 厂家 |
| 清洗单 | 实体产品 | 客户 |
| 维修单 | 产品保内 | 厂家 |
| 维修单 | 产品保外 | 客户 |

> **关键**：旧硬编码在付款对象=厂家的基础上额外拦截厨热PC完工。去掉硬编码后，厨热PC完工默认付款对象=厂家→正常结算。**白名单规则表用于控制：哪些品类/地区/完工方式的工单允许进入结算。**

### 2.3 PC完工硬编码的拦截位置

```
服务单完工
    ↓
① 判定付款对象（厂家/客户）
    ↓
② 【优先】查白名单规则表（本方案）
    ├── 命中 → ✅ 白名单放行，允许进入结算（覆盖兜底逻辑）
    └── 未命中 → ③ 走原有逻辑（含厨热一刀切兜底）
                  ├── 厨热产品PC完工 → 不结算（兜底）
                  └── 其他情况 → 按付款对象判定
```

> **优先级**：规则表 > 厨热一刀切兜底 > 付款对象判定

---

## 二、方案对比

| 维度 | 方案一：新增完工结算规则表（主子表·白名单） | 方案二：改造特殊结算标准 |
|------|-----------------------------------|------------------------|
| 实现方式 | 新建主表 + 明细表 + log 表，定位为白名单 | 改造现有特殊结算标准，增加{是否进入结算}执行动作 |
| 逻辑语义 | **匹配规则 → 允许进入结算** | 匹配规则 → 控制结算行为 |
| 维度支持 | 是否PC完工 × 产品分类 × 地址，一条规则可挂多条明细 | 受限于特殊结算标准现有维度结构 |
| 历史留痕 | **有** — log 表 before/after JSON 快照 | **无** — 规则变更不记录历史 |
| 扩展性 | 明细表新增字段即可扩展 | 需调整特殊结算标准结构 |
| 历史兼容 | 新表上线，白名单放行 | 历史特殊结算标准默认"进入结算" |

**选型结论：方案一**（方案二无历史留痕，不满足审计追溯要求）。

---

## 三、代码改造：保留厨热一刀切兜底，删除品类配置，新增规则表查询

当前服务单完工时，存在 **两段** 控制PC完工是否进入结算的硬编码逻辑：

- **厨热产品一刀切** → ✅ **保留**，作为兜底逻辑
- **PC完工安全结算产品分类配置** → ❌ **删除**，由规则表承接其功能

### 3.1 硬编码一：厨热产品一刀切 — 保留（兜底逻辑）

```java
// 【保留 — 作为兜底逻辑】
// 当规则表未命中时，厨热产品PC完工仍默认不结算
if ("厨热".equals(order.getProductCategory()) && "PC完工".equals(order.getCompleteWay())) {
    order.setPaymentTarget("客户");
    order.setIsIntoSystem(false);
    clearPaymentExceptionApply(order);
}
```

> **保留理由**：作为兜底安全网，规则表未覆盖的厨热PC完工场景仍走默认不结算逻辑，避免规则表配置遗漏导致误结算。

### 3.2 硬编码二：PC完工安全结算产品分类配置 — 删除（由规则表承接）

```java
// 【删除 — 由规则表承接】
// 原配置中的品类（太阳能平板集热器、新能源水箱、采暖炉、热泵热水器、壁挂炉）
// 上线时需作为初始白名单数据录入规则表
List<String> safeCategories = configService.getStringList("pc_settlement_safe_categories");
if ("PC完工".equals(order.getCompleteWay()) && safeCategories.contains(order.getProductCategoryCode())) {
    order.setPaymentTarget("客户");
    order.setIsIntoSystem(false);
    clearPaymentExceptionApply(order);
}
```

> **删除理由**：该配置本质是厨热一刀切的例外清单，现由白名单规则表统一管理，更灵活可扩展。

### 3.3 改造后：优先查白名单规则表，未命中走兜底

```java
// 【改造后代码 — 优先查白名单规则表】
// 服务单完工时触发
boolean isPcComplete = order.getGongDanBiaoQian() != null
    && order.getGongDanBiaoQian().contains("PC完工");

// ① 优先匹配白名单规则明细
CompletionSettlementRuleDetail detail =
    completionSettlementRuleDetailMapper.match(
        isPcComplete,
        order.getProductCategoryCode(),
        order.getProvinceCode(),
        order.getCityCode()
    );

if (detail != null) {
    // ✅ 命中白名单 → 允许进入结算（覆盖兜底逻辑）
    order.setPaymentTarget("厂家");
    order.setIsIntoSystem(true);
    // 记录白名单命中日志
    CompletionSettlementRule rule =
        completionSettlementRuleMapper.selectById(detail.getRuleId());
    completionSettlementRuleLogMapper.insertHitLog(rule.getId(), order.getId());
} else {
    // ② 未命中白名单 → 走原有逻辑（含厨热一刀切兜底）
    // 厨热产品PC完工 → 不结算（兜底，原有代码保留）
    // 其他情况 → 按付款对象判定
}
```

**改造要点**：
- ✅ **保留**厨热一刀切硬编码，作为兜底逻辑
- ❌ **删除**PC完工安全结算产品分类配置及对应代码
- 🔄 规则表**优先级高于**兜底逻辑：命中规则表 → 直接进入结算，不走兜底
- 📋 原PC完工安全结算产品分类的品类需作为**初始数据**录入规则表
- R05/R07/R09/R12 等其他拦截逻辑不动

---

## 四、表结构设计（主子表）

### 4.1 `dos_completion_settlement_rule` — 完工结算规则主表

存规则的公共信息。规则表本身就是白名单——**命中即放行结算**，无需额外控制字段。

```sql
CREATE TABLE dos_completion_settlement_rule (
    id              BIGINT AUTO_INCREMENT PRIMARY KEY  COMMENT '主键',
    rule_code       VARCHAR(50)  NOT NULL              COMMENT '规则编码，唯一',
    rule_name       VARCHAR(100) NOT NULL              COMMENT '规则名称',
    remark          VARCHAR(500) DEFAULT NULL          COMMENT '备注说明',
    status          TINYINT(1)  NOT NULL DEFAULT 1    COMMENT '状态：0=禁用 1=启用',
    effective_start DATE        DEFAULT NULL           COMMENT '生效时间',
    effective_end   DATE        DEFAULT NULL           COMMENT '失效时间，NULL=永久有效',
    created_by      VARCHAR(50)  DEFAULT NULL          COMMENT '创建人',
    created_time    DATETIME     DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_by      VARCHAR(50)  DEFAULT NULL          COMMENT '修改人',
    updated_time    DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '修改时间',
    
    UNIQUE KEY uk_rule_code (rule_code),
    KEY idx_status_effective (status, effective_start, effective_end)
) COMMENT '完工结算规则主表（白名单：命中规则即允许进入结算）';
```

### 4.2 `dos_completion_settlement_rule_detail` — 规则关联维度明细表

一条规则下可挂多条明细，每条明细是一个维度组合。

```sql
CREATE TABLE dos_completion_settlement_rule_detail (
    id              BIGINT AUTO_INCREMENT PRIMARY KEY  COMMENT '主键',
    rule_id         BIGINT       NOT NULL              COMMENT '关联规则主表ID',
    
    -- 维度字段（NULL = 不限该维度）
    is_pc_complete  TINYINT(1)   DEFAULT NULL          COMMENT '是否PC完工：0=非PC完工 1=PC完工 NULL=不限',
    product_category_code VARCHAR(50)  DEFAULT NULL    COMMENT '产品分类编码',
    product_category_name VARCHAR(100) DEFAULT NULL    COMMENT '产品分类名称（冗余）',
    address_match_level    TINYINT     DEFAULT 2       COMMENT '地址匹配级别：1=省 2=市 3=区/县',
    province_code   VARCHAR(20)  DEFAULT NULL          COMMENT '省份编码',
    province_name   VARCHAR(50)  DEFAULT NULL          COMMENT '省份名称（冗余）',
    city_code       VARCHAR(20)  DEFAULT NULL          COMMENT '城市编码',
    city_name       VARCHAR(50)  DEFAULT NULL          COMMENT '城市名称（冗余）',
    district_code   VARCHAR(20)  DEFAULT NULL          COMMENT '区/县编码',
    district_name   VARCHAR(50)  DEFAULT NULL          COMMENT '区/县名称（冗余）',
    
    created_time    DATETIME     DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_time    DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '修改时间',
    
    KEY idx_rule_id (rule_id),
    KEY idx_is_pc_complete (is_pc_complete),
    KEY idx_product_category (product_category_code),
    KEY idx_province (province_code),
    KEY idx_city (city_code),
    KEY idx_composite (is_pc_complete, product_category_code, province_code, city_code)
) COMMENT '完工结算规则关联维度明细表';
```

### 4.3 `dos_completion_settlement_rule_log` — 完工结算规则操作日志

```sql
CREATE TABLE dos_completion_settlement_rule_log (
    id          BIGINT AUTO_INCREMENT PRIMARY KEY  COMMENT '主键',
    rule_id     BIGINT       NOT NULL              COMMENT '关联规则表ID',
    op_type     VARCHAR(20)  NOT NULL              COMMENT '操作类型：ADD / MODIFY / DISABLE / DELETE',
    before_data JSON         DEFAULT NULL          COMMENT '变更前快照（含主表+关联明细）',
    after_data  JSON         DEFAULT NULL          COMMENT '变更后快照（含主表+关联明细）',
    op_by       VARCHAR(50)  DEFAULT NULL          COMMENT '操作人',
    op_time     DATETIME     DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
    op_remark   VARCHAR(500) DEFAULT NULL          COMMENT '操作备注',
    
    KEY idx_rule_id (rule_id),
    KEY idx_op_time (op_time)
) COMMENT '完工结算规则操作日志';
```

---

## 五、业务执行流程（改造后·白名单优先 + 厨热兜底）

```
服务单完工
    ↓
① 取工单标签 → 是否PC完工？
② 取产品分类 + 联系地址(省/市/区)
    ↓
【优先】查 dos_completion_settlement_rule_detail（白名单查询）
  WHERE (is_pc_complete = #{isPcComplete} OR is_pc_complete IS NULL)
    AND (product_category_code = #{categoryCode} OR product_category_code IS NULL)
    AND (province_code = #{provinceCode} OR province_code IS NULL)
    AND (city_code = #{cityCode} OR city_code IS NULL)
    ↓
命中明细？
    ├── 是 → ✅ 白名单放行：付款对象=厂家，正常结算
    │
    └── 否 → 走兜底逻辑
              ├── 厨热产品PC完工 → ❌ 不结算（厨热一刀切兜底）
              └── 其他情况 → 按付款对象判定
                              ├── 付款对象=厂家 → 进入结算
                              └── 付款对象=客户 → 不进入结算
```

> **优先级**：白名单规则表 > 厨热一刀切兜底 > 付款对象判定

---

## 六、配置示例（白名单视角）

### 示例1：武汉、长沙、南昌的厨热PC完工 → 允许结算（覆盖厨热一刀切）

**主表**：

| rule_name |
|-----------|
| 强势城市厨热PC完工白名单 |

**明细表**：

| 完工方式 | 产品分类 | 地址 |
|:---:|------|------|
| PC完工 | 厨热 | 湖北省-武汉市 |
| PC完工 | 厨热 | 湖南省-长沙市 |
| PC完工 | 厨热 | 江西省-南昌市 |

> 效果：这三个城市厨热PC完工 → ✅ 白名单命中 → 正常结算（覆盖厨热一刀切兜底）；其他城市厨热PC完工 → 未命中 → ❌ 厨热一刀切兜底不结算

### 示例2：原"PC完工安全结算产品分类"迁移为白名单规则（上线初始数据）

**主表**：

| rule_name |
|-----------|
| PC完工安全结算品类白名单 |

**明细表**：

| 完工方式 | 产品分类 | 地址 |
|:---:|------|------|
| PC完工 | 太阳能平板集热器 | 不限 |
| PC完工 | 新能源水箱 | 不限 |
| PC完工 | 采暖炉 | 不限 |
| PC完工 | 热泵热水器 | 不限 |
| PC完工 | 壁挂炉 | 不限 |

> 效果：这些品类PC完工 → ✅ 白名单命中 → 正常结算；替换原硬编码品类配置

---

## 七、菜单配置

| 菜单层级 | 名称 | 权限 | 说明 |
|---------|------|------|------|
| 一级菜单 | 结算管理 | — | |
| 二级菜单 | **完工结算规则（白名单）** | 业务侧维护角色 | 规则主表列表页 |
| 功能按钮 | 新增规则 / 编辑 / 详情 / 启用/禁用 / 日志 | — | |

---

## 八、后续扩展预留

| 扩展场景 | 操作方式 |
|---------|---------|
| 新增网点维度 | 明细表加 `wang_dian_code` / `wang_dian_name` 字段 |
| 精细到 SKU 级别 | 明细表加 `sku_code` 字段 |
| 新增完工方式枚举 | `is_pc_complete` 扩展为 `complete_type` VARCHAR |
| 批量导入明细 | 支持 Excel 导入维度明细 |

---

## 九、待业务确认

| # | 确认项 | 选项 |
|---|--------|------|
| 1 | 产品分类用服务单哪个字段？ | 需确认主表字段名 |
| 2 | 地址匹配到哪一级？ | 省 / 市 / 区 |
| 3 | 历史工单是否重跑结算？ | 是 / 否 / 部分 |
| 4 | 规则生效日期从哪天起？ | 上线当日 / 指定日期 |
| 5 | 未命中白名单时走"厨热兜底+付款对象判定"还是兜底"不结算"？ | 厨热兜底+付款对象判定（当前方案）/ 兜底不结算 |
| 6 | 初始白名单数据谁来录入？ | 业务侧录入 / 产研协助导入 |
| 7 | 明细是否支持批量导入导出？ | 是 / 否 |
| 8 | 原"PC完工安全结算产品分类"的5个品类确认完整？ | 太阳能平板集热器、新能源水箱、采暖炉、热泵热水器、壁挂炉 |

---

## 十、开发清单

| # | 任务 | 说明 |
|---|------|------|
| 1 | 建表 DDL | 主表 + 明细表 + 日志表 |
| 2 | 保留厨热一刀切 | 厨热产品一刀切代码保留，作为兜底逻辑 |
| 3 | 删除品类配置代码 | 移除PC完工安全结算产品分类配置及对应代码 |
| 4 | 新增规则表查询 | 完工时优先查白名单规则表，命中→放行结算，未命中→走兜底 |
| 5 | 规则 CRUD 接口 | 主表增删改查 + 明细表增删改查 |
| 6 | 前端菜单 + 页面 | 规则列表（标注白名单）+ 主表表单 + 明细子表格 |
| 7 | 日志写入 | 规则变更自动写 log（含主表+明细快照） |
| 8 | 初始数据导入 | 原"PC完工安全结算产品分类"的5个品类录入规则表 |
| 9 | 删除旧配置项 | 移除"PC完工安全结算产品分类"配置项 |
| 10 | 联调测试 | 验证白名单匹配 + 未命中走厨热兜底逻辑 |
