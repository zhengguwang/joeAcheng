---
name: css-code-map
description: CSS 售后系统代码映射 — 将业务领域（工单/结算/配件/网点/三包/SN码/AI/物联网/外部对接等）精确映射到 Java 后端类、Vue 前端文件。基于 4 个核心仓库实际代码分析，覆盖 520+ Controller、1000+ Vue 文件。
agent_created: true
version: 2.0.0
trigger_words:
- css
- code
- map
- 代码映射
- Java类
- Vue文件
- 后端代码
- 前端代码
- 代码定位
- 代码仓库
- 类路径
- controller
- AI
- 物联网
- IoT
- 外部对接
- 培训考试
- 回访
update_date: '2026-07-28'
last_verified: '2026-07-28'
data_source: css-code-map | 2026-07-28 | 4 repos synced (git pull + codebase-memory reindexed)
---

# CSS 售后系统 — 代码映射 Skill

## 概述

本 Skill 记录了 CSS 售后系统 4 个核心代码仓库的架构和业务→代码精确映射关系。
用于在讨论中精准定位代码文件，输出更精细的方案。

## 触发条件（什么情况下调用此 Skill）

当用户提问涉及以下场景时，**必须立即加载此 Skill**：

### 核心触发词
- 提到具体代码文件、类名、方法名：`"OrderFuWuDanService 的代码"`
- 询问实现细节：`"结算流程是怎么实现的"`、`"工单流转的代码逻辑"`
- 要求定位代码：`"这个功能在哪个文件"`、`"帮我找到XX的代码"`
- 跨层追溯：`"从前端页面到后端接口的全链路"`
- 代码评审/修改：`"帮我改一下XXX的代码"`
- 架构理解：`"售后系统的架构是什么"`、`"模块之间怎么调的"`
- 任何与 CSS 售后系统代码相关的方案输出

### 与 codebase-memory-mcp 配合

本 Skill 提供**代码路径映射**，codebase-memory-mcp（MCP 连接器）提供**代码结构搜索**。
两者配合使用效果最佳：

```
1. 加载 css-code-map Skill        → 找到精确的类名/文件路径
2. 调用 MCP 工具搜索代码结构       → trace_path / search_graph / get_code_snippet
3. 读取对应文件                    → 理解实现细节
4. 输出精准方案                    → 基于实际代码，而非猜测
```

### 触发决策树

```
用户提问
  ├── 涉及 CSS 售后系统？
  │     ├── 涉及代码/实现？      → 加载 css-code-map Skill（强制）
  │     ├── 涉及数据库结构？     → 加载 css-database-schema Skill
  │     ├── 涉及业务规则？       → 加载对应领域 Skill
  │     └── 都是                 → 全部加载
  └── 不涉售后系统              → 正常处理
```

## 代码同步与更新（重要）

> 当前代码是基于 `git clone --depth 1` 的快照版本。代码仓库更新后如果不重新同步，输出的代码分析将基于旧版本。

### 触发词

当用户说以下内容时，执行同步流程：
- `"代码更新了，同步一下"`、`"帮我拉取最新代码"`
- `"更新代码仓库"`、`"git pull"`
- 任何暗示代码版本已变更的表述

### 同步步骤

```bash
# Step 1: 拉取 4 个仓库的最新代码
REPOS_DIR="/c/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos"
for repo in css-cloud-api css-web css-service-hall css-app; do
  echo "=== Pulling $repo ==="
  cd "$REPOS_DIR/$repo" && git pull && cd ..
done

# Step 2: 重新索引（增量模式，秒级完成）
CBM="/d/codebase-memory-mcp/codebase-memory-mcp.exe"
for repo in css-cloud-api css-web css-service-hall css-app; do
  echo "{\"repo_path\": \"C:\\\\Users\\\\209548\\\\WorkBuddy\\\\2026-06-29-14-01-22\\\\css-repos\\\\$repo\"}" > /tmp/index.json
  "$CBM" cli index_repository "$(cat /tmp/index.json)"
done
```

### 说明

- 所有仓库分支均为 `master`
- 使用 Token 认证：`http://oauth2:{token}@idp-gitlab.vanward.com/operation-wh-as/{repo}.git`
- Token 存于 `~/.workbuddy/memory/SESSION-STATE.md`（如有更新需替换）
- codebase-memory-mcp 增量索引只处理变更部分，通常 1-3 秒完成
- 执行同步后告知用户："代码已同步到最新版本 ✅"

## 仓库目录结构

4 个核心仓库已在本地克隆（工作区 `2026-06-29-14-01-22`）：

| 仓库 | 本地路径 |
|------|---------|
| css-cloud-api (Java 后端) | `C:\Users\209548\WorkBuddy\2026-06-29-14-01-22\css-repos\css-cloud-api` |
| css-web (Vue 管理后台) | `C:\Users\209548\WorkBuddy\2026-06-29-14-01-22\css-repos\css-web` |
| css-service-hall (服务小程序) | `C:\Users\209548\WorkBuddy\2026-06-29-14-01-22\css-repos\css-service-hall` |
| css-app (万和匠 APP) | `C:\Users\209548\WorkBuddy\2026-06-29-14-01-22\css-repos\css-app` |

## 架构总览

### 后端微服务模块

| 服务 | 端口 | 模块路径 | 职责 |
|------|------|---------|------|
| gateway | 8001 | `doscs-gateway` | 路由分发/Token验证/XSS过滤/运维模式 |
| admin | 8002 | `doscs-service/doscs-admin` | 系统管理/用户角色/菜单工作流/三方对接 |
| application | 8003 | `doscs-service/doscs-application` | 呼叫中心/在线客服/知识库/考试培训/回访/论坛/师傅管理 |
| as2c | 8004 | `doscs-service/doscs-as2c` | **核心业务**：工单/结算/配件/网点/三包/SN码/AI/外部对接/IoT |
| as2c-data | 8005 | `doscs-service/doscs-as2c-data` | 报表/导入导出/数据处理/ES同步/SQL监控 |

### 后端主要 Maven 模块

```
css-cloud-api/
├── doscs-gateway/           # Spring Cloud Gateway
├── doscs-api/               # Feign 接口
│   ├── doscs-api-admin/
│   ├── doscs-api-application/
│   └── doscs-api-as2c/
├── doscs-common/            # 公共模块
│   ├── cache/redis/es/rabbitmq/security/swagger/datasource/
├── doscs-models/            # 实体
│   ├── admin/application/as2c/basic/
├── doscs-service/           # 核心服务
│   ├── doscs-admin/     → AdminApplication :8002
│   ├── doscs-application/ → AppApplication :8003
│   ├── doscs-as2c/       → As2cApplication :8004
│   ├── doscs-as2c-data/  → As2cDataApplication :8005
│   └── doscs-test/       → :8006
└── doscs-starter/           # 自定义注解框架
```

### 网关路由映射

| 路由 ID | 目标服务 | API 前缀 |
|---------|---------|---------|
| admin | `lb://admin` | `/myapi/admin/**`, `/myapi/wechat/**`, `/myapi/mail/**` |
| application | `lb://application` | `/myapi/callcenter/**`, `/myapi/chat/**`, `/myapi/crm/**`, `/myapi/knowledge/**`, `/myapi/file/**` 等 |
| as2c | `lb://as2c` | `/myapi/applet/**`, `/myapi/order/**`, `/myapi/settlement/**`, `/myapi/station/**`, `/myapi/warehouse/**` 等 |
| as2c-data | `lb://as2c-data` | `/myapi/as2c-data/**` |
| test | `lb://test` | `/myapi/test/**` |

## 业务→代码精确映射

### 工单流转（Order）

**后端 (doscs-as2c)**:
| 类名 | Java 包路径 |
|------|------------|
| OrderFuWuDanService | `doscs-service/doscs-as2c/.../order/service/OrderFuWuDanService.java` |
| OrderFuWuDanHistoryService | `.../order/service/OrderFuWuDanHistoryService.java` |
| OrderActiveService | `.../order/service/OrderActiveService.java`（状态流转核心） |
| OrderPaiDanGuiZeService | `.../order/service/OrderPaiDanGuiZeService.java`（排单规则） |
| OrderSplitService | `.../order/service/OrderSplitService.java`（工单拆分） |
| OrderEcommerceService | `.../order/service/OrderEcommerceService.java`（电商订单） |
| OrderApiService | `.../order/service/OrderApiService.java`（工单 API） |
| OrderDingDanBiaoService | `.../order/service/OrderDingDanBiaoService.java`（多渠道订单） |
| ServiceOrderUpdateService | `.../order/service/ServiceOrderUpdateService.java`（服务单批量更新，219 行） |
| DrillDownService | `.../order/service/DrillDownService.java`（数据下钻） |
| PersonalWorkbenchService | `.../order/service/PersonalWorkbenchService.java`（个人工作台） |
| OrderJingDongDingDanService | `.../order/service/impl/OrderJingDongDingDanServiceImpl.java`（京东订单处理） |

**Mapper**: `OrderFuWuDanMapper`, `OrderFuWuDanChanPinMingXiMapper`, `OrderTouSuDanMapper`

**前端 (css-web)**:
| 文件 | 路径 |
|------|------|
| 客服弹屏 | `src/views/crm/Popscreen.vue` |
| 工单监控 | `src/views/monitor/WorkOrderScreenMonitor.vue` |
| 派单规则 | `src/views/crm/SmartDispatch.vue` + `OrderSendRule.vue` |
| 工程工单 | `src/views/crm/WorkOrderContactInformation.vue` |

**服务小程序 (css-service-hall)**:
| 页面 | 路径 |
|------|------|
| 工单列表 | `src/pages/index/order` |
| 工单详情 | `src/pages/modules/order/orderDetail` |
| 预约服务 | `src/pages/modules/order/create` |
| 我的订单 | `src/pages/modules/orderForm/index` |

---

### 结算（Settlement）

**后端 (doscs-as2c)**:
| 类名 | 职责 |
|------|------|
| SettlementCaiWuJieSuanService | 财务结算主表（118 行更新） |
| SettlementFuKuanDanService | 付款单 |
| SettlementKouFaDanService | 扣罚单 |
| SettlementShenSuDanService | 申诉单 |
| **SettlementProcessTemplate** | **结算流程模板（抽象基类）** |
| SettlementAfterReplacementService | 换货后结算 |
| SettlementComplaintOrderService | 投诉单结算 |
| SettlementHeadquartersRepairServiceImpl | 总部返修结算 |
| SettlementPreSalesRepairServiceImpl | 售前维修结算 |
| SettlementDeductOrderSettlementServiceImpl | 扣罚结算 |
| SettlementProjectServiceImpl | 工程项目结算 |
| SettlementIncentivesServiceImpl | 激励结算 |
| SettlementJieSuanBiaoZhunService | 结算标准 |
| SettlementYuanChengFeiService | 远程费 |
| SettlementTeShuFeiYongService | 特殊费用 |
| SettlementOutletInvoiceService | 网点发票 |
| SettlementCaiWuJieSuanMingXiService | 结算明细（35 行更新） |

> **🆕 完工结算规则引擎**：见上方「完工结算规则引擎」独立章节。核心表 `dos_settlement_wan_gong_jie_suan_gui_ze`。 |

**后端 (doscs-as2c-data)**:
| Controller | 路径 |
|-----------|------|
| SettlementCaiWuJieSuanController | `.../controller/SettlementCaiWuJieSuanController.java` |
| SettlementFuKuanDanController | `.../controller/SettlementFuKuanDanController.java` |
| SettlementKaoHeMingXiController | 考核明细 |
| SettlementMonitorController | 结算监控 |
| SettlementJieSuanFeiYongJianKongController | 结算费用监控 |

---

### 配件管理（Parts/Warehouse）

**后端 (doscs-as2c)** — 30+ Controller/Service:
| 功能 | 类名 |
|------|------|
| 配件申请 | WarehousePeiJianShenQingService + Controller |
| 配件核销 | WarehousePeiJianHeXiaoService + Controller |
| 配件调拨 | WarehousePeiJianDiaoBoService + Controller |
| 配件退回 | WarehousePeiJianTuiHuiService + Controller |
| 配件退款 | WarehousePeiJianTuiKuanService + Controller |
| 报损 | WarehouseBaoSunService + Controller |
| 盘点 | WarehousePanDianService + Controller |
| 购买 | WarehousePeiJianGouMaiService + Controller |
| 品牌价格 | BasePeiJianPinPaiJiaGeService |
| 库存 | WarehousePeiJianKuCunService |

---

### 三包退换（Return/ThreeGuarantee）

**后端 (doscs-as2c)**:
| 类名 | 职责 |
|------|------|
| OrderShouHouTuiJiService | 售后退机 |
| OrderShouHouTuiJiHistoryService | 退机历史 |
| OrderShouQianTuiHuoService | 售前退货 |
| OrderShouQianWeiXiuService | 售前维修 |
| SettlementAfterReplacementService | 换货后结算（继承 SettlementProcessTemplate） |

---

### SN 码管理

**后端**:
| 类 | 模块 |
|----|------|
| BaseSnMaGuanLiController | as2c-data |
| BaseTiaoMaSaoMiaoJiLuEntity | as2c-models |

**前端 (css-web)**: `src/views/crm/ScanRecognition.vue`

---

### 网点管理（Outlet/Station）

**后端 (doscs-as2c)** — 40+ Service:
| 类名 | 职责 |
|------|------|
| WangDianJiChuXinXiService | 网点基础信息 |
| WangDianRenYuanXinXiService | 网点人员信息 |
| StationScoreService | 网点评分 |
| StationWangDianHeTongGuanLiService | 网点合同管理 |
| StationWangDianJiBieBianGengJiLuService | 网点级别变更 |
| StationWangDianYeJiKaoHeService | 网点业绩考核 |
| StationCashIncentiveService | 现金激励 |
| StationMasterStatisticsService | 师傅统计 |

---

### 辅材管控（Material）

**后端**:
| 类 | 模块 |
|---|------|
| BaseFuCaiJiChuXinXiEntity | as2c-models |
| WarehouseFuCaiShiYongMingXiMapper | as2c |
| OrderFeiYongYuSuanDanFuCai | 费用预估单辅材 |

---

### 故障知识库（Fault）

**后端**:
| 类 | 职责 |
|---|------|
| BaseGuZhangDaiMaService | 故障代码 |
| BaseGuZhangXianXiangService | 故障现象（109 行更新） |
| BaseGuZhangXianXiangController | 故障现象 API（新增） |
| OrderFuWuDanChanPinMingXi | 服务单产品明细中的故障记录 |

**关联 Skill**: `fault-knowledge-base`

**服务小程序**:
| 页面 | 路径 |
|------|------|
| 故障现象查询 | `src/pages/modules/faultQuery/`（合运销 H5 对接） |

---

### 系统管理（Admin）

**后端 (doscs-admin)**:
| Controller | 路由 |
|-----------|------|
| AdminUserController | 用户管理 |
| AdminRoleController | 角色管理 |
| AdminMenuController | 菜单管理 |
| AdminDepartmentController | 部门管理 |
| AdminDictController | 数据字典 |
| AdminConfigController | 系统配置 |
| AdminWorkflowController | 工作流引擎设计 |
| AdminWCenterFlowController | 中心流程 |
| AdminProcessEngineController | 流程引擎 |
| AdminWWorkitemController | 工作项/待办 |

**前端 (css-web)**: `src/views/admin/` 下各模块

---

### 呼叫中心（Callcenter）

**后端 (doscs-application / :8003)**:
`doscs-service/doscs-application/.../callcenter/` 下所有 Service

**前端 (css-web)**:
`src/views/callcenter/` 下 30+ 页面，包括：
- Agent.vue（坐席监控）
- CallRecords.vue（通话记录）
- Queue.vue（队列监控）
- IvrAllivr.vue（IVR 管理）

---

### 在线客服（Chat）

**前端 (css-web)**: `src/views/chat/IndexChat.vue`（219KB 核心文件）
集成腾讯 TRTC 音视频 + IM 即时通讯

---

### 师傅端 APP（css-app）

核心页面目录: `pages/order/` 和 `pages/menDian/`

| 功能 | 路径 |
|------|------|
| 服务工单 | `pages/order/service/` |
| 工程工单 | `pages/order/engineering/` |
| 鉴定工单 | `pages/order/identify/` |
| 配件流程 | `pages/order/parts/` |
| 退款 | `pages/order/refund/` |
| 潜力单 | `pages/order/potentialDanger/` |
| 门店铺面 | `pages/menDian/`（工单/订单/数据） |
| 考试培训 | `pages/modules/exam/` + `train/` |
| 知识库 | `pages/modules/knowledge/` |
| 排班 | `pages/modules/schedule/` |

---

### 服务小程序（css-service-hall）

**pages.json** 定义的子包路由:

| 子包 | 功能 |
|------|------|
| `pages/modules/order/` | 预约/退换/工单详情/服务报告/评价/费用预算 |
| `pages/modules/user/` | 关于/金卡/我的权益/个人信息 |
| `pages/modules/orderForm/` | 我的订单列表/详情 |
| `pages/modules/index/search/` | 网点查询/收费标准 |
| `pages/modules/index/myProduction/` | 我的产品/产品详情/说明书/真伪查询 |
| `pages/modules/coupon/` | 优惠券/兑换 |

---

### AI/智能助手（AIGC）

**后端 (doscs-as2c)**:
| 类名 | 职责 |
|------|------|
| AigcController | CSS-AI 助理入口 + AI 小助手 |
| OrderAiZongJieController | AI 工单总结（400 热线弹屏 AI 辅助填单） |
| OrderAiRenWuController | AI 任务管理 |
| IntelligentCustomerServiceController | 智能客服（机器人回访/通话记录/IVR 分析/智能派工） |

**前端 (css-web)**:
| 文件 | 路径 |
|------|------|
| AI 通话记录 | `src/views/crm/AICallLogChatContent.vue` |
| AI 通话详情 | `src/views/crm/AICallLogDetails.vue` |
| AI 服务方案 | `src/views/crm/AiServicePlan.vue` |
| AI 助手组件 | `src/components/AiAssistant/`（iframe 嵌入） |

**关联 Skill**: `400-summary-split`（400 热线 AI 总结分流方案）、`fault-knowledge-base`（故障知识库作为 AI 数据源）

---

### 完工结算规则引擎（WanGongJieSuanGuiZe）🆕 v2.0

> **2026-06-09 新增**，完整的完工结算规则配置与管理体系。

**后端 (doscs-as2c)**:
| 类名 | 职责 |
|------|------|
| SettlementWanGongJieSuanGuiZeController | 完工结算规则 CRUD |
| SettlementWanGongJieSuanGuiZeService | 规则业务逻辑 |
| SettlementWanGongJieSuanGuiZeServiceImpl | 规则实现（459 行） |
| SettlementWanGongJieSuanGuiZeMapper | 规则 Mapper |
| SettlementWanGongJieSuanGuiZeEntity | 规则实体（dos_settlement_wan_gong_jie_suan_gui_ze） |
| SettlementWanGongJieSuanGuiZeGuanLianWeiDuMingXiController | 关联维度明细 CRUD |
| SettlementWanGongJieSuanGuiZeGuanLianWeiDuMingXiService | 维度明细业务逻辑 |
| SettlementWanGongJieSuanGuiZeGuanLianWeiDuMingXiServiceImpl | 维度明细实现（235 行） |
| SettlementWanGongJieSuanGuiZeGuanLianWeiDuMingXiEntity | 维度明细实体 |
| ImportWanGongJieSuanGuiZeTask | 规则 Excel 导入任务（74 行） |

**核心字段**:
- `gui_ze_bian_ma` / `gui_ze_ming_cheng` — 规则编码/名称
- `shi_fou_jin_ru_jie_suan` — 是否进入结算
- 关联维度明细表支持多维度组合判定

**关联 Skill**: `completion-settlement-rule`（完工结算白名单规则）、`css-settlement-rules`

---

### CSS Query 查询框架（CssQuery）🆕 v2.0

> **公共模块新增**，统一 ES 查询 + MyBatis-Plus QueryWrapper 构建能力。

| 类名 | 行数 | 职责 |
|------|------|------|
| CssUI | 494 | UI 组件类型枚举 + 动态表单渲染 |
| CssEsQueryBuilder | 1003 | ES 查询构建器（统一 Elasticsearch 查询逻辑） |
| CssQueryWrapperBuilder | 715 | MyBatis-Plus QueryWrapper 构建器 |

**位置**: `doscs-common/doscs-common-core/.../util/css/cssquery/`

---

### 外部系统对接（External Integration）

**后端 (doscs-as2c)** — 8 个对接方：

| 对接方 | 包路径 | 职责 |
|--------|--------|------|
| 合运销 (HYX) | `as2c/hyx/` | 全渠道订单对接 |
| 法大大 (Fadada) | `as2c/fadada/` | 电子签章认证 |
| U9 ERP | `as2c/u9/` | ERP 系统数据同步 |
| 用友 (Yonxin) | `as2c/vwapi/yonxin/` | 用友直连 |
| 欧派 (Oupai) | `as2c/vwapi/oupai/` | 欧派产品/BOM 对接 |
| 钉钉 (Dingtalk) | `as2c/vwapi/dingtalk/` | 钉钉消息推送 |
| 德赞 (Dezan) | `as2c/applet/controller/dezan/` | 德赞小程序（6 个 Controller） |
| PLM | `as2c/vwapi/controller/PLMController.java` | 产品生命周期管理（BOM/配件基础信息同步） |

**前端 (css-web)**:
| 文件 | 路径 |
|------|------|
| 欧派客服中心 | `src/views/crm/OPPOCustomerServiceCenter.vue` |
| PLM 产品配件 | `src/views/vw/base/PlmProductPart2.vue` |

---

### Open API 开放平台

**后端 (doscs-as2c/openApi/)**:
| Controller | 职责 |
|-----------|------|
| LogisticsController | 物流轨迹查询 |
| ProductActivationController | 产品激活 |
| BarcodeDetectionController | 条码检测（190 行实现） |
| DataMigrationController | 数据迁移 |
| IotSystemController | 物联系统对接 |
| AsHistoryOrderController | 历史工单查询 |

---

### IoT 物联网

**后端 (doscs-as2c)**:
| 类 | 职责 |
|----|------|
| IotController | 设备远程调参 H5 页面 |

**前端 (css-app)**:
| 页面 | 路径 |
|------|------|
| 远程调参 | `pages/remoteTuning/` |

---

### 培训考试系统

**后端 (doscs-application / :8003)**:
| 模块 | 路径 |
|------|------|
| 课程管理 | `doscs-application/.../course/` |
| 考试管理 | `doscs-application/.../exam/` |
| 培训管理 | `doscs-application/.../train/` |

**前端 (css-web)**:
| 模块 | 文件数 | 路径 |
|------|--------|------|
| 课程管理 | 15 | `src/views/course/` |
| 考试管理 | 14 | `src/views/exam/` |
| 排班管理 | 3 | `src/views/schedule/` |

**师傅端 APP (css-app)**:
| 功能 | 路径 |
|------|------|
| 考试 | `pages/modules/exam/` |
| 培训课堂 | `pages/trainClassroom/` |

---

### 回访与论坛

**后端 (doscs-application / :8003)**:
| 模块 | 路径 |
|------|------|
| 回访管理 | `doscs-application/.../visit/` |

**前端 (css-web)**:
| 模块 | 文件数 | 路径 |
|------|--------|------|
| 回访管理 | 15 | `src/views/visit/` |
| 论坛 | 10 | `src/views/forum/` |

---

### 师傅金融（Master Finance）

**师傅端 APP (css-app)** — 完整的金融体系：
| 功能 | 路径 |
|------|------|
| 银行卡认证 | `pages/mine/bankCardAuth/` |
| 钱包 | `pages/mine/myPurse/` |
| 提现 | `pages/mine/withdraw/` |
| 现金激励 | `pages/mine/cashIncentives/` |
| 费用明细 | `pages/mine/chargeDetails/` |
| 消费记录 | `pages/mine/expenseRecord/` |
| 实名认证 | `pages/mine/realNameAuthentication/` |
| 身份认证 | `pages/mine/identityAuth/` |
| 师傅卡 | `pages/mine/masterCard/` |

---

### 前端新增模块总览（css-web）

> 共 1074 个 Vue 文件，以下为 Skill v1.0 未记录的新模块：

| 模块 | 文件数 | 典型文件 |
|------|--------|---------|
| customer/ | 1 | 客户信息管理 |
| express/ | 3 | 物流快递 |
| visit/ | 15 | 回访任务管理 |
| forum/ | 10 | 社区问答 |
| file/ | 16 | 文件管理 |
| course/ | 15 | 培训课程 |
| exam/ | 14 | 考试管理 |
| schedule/ | 3 | 排班 |
| kms/ | 58 | 知识库管理 |
| wechat/ | 2 | 微信二维码 |
| quality/ | 25 | 质检管理 |
| sms/ | 6 | 短信管理 |
| mobile/ | 3 | 移动端页面 |
| mail/ | 7 | 邮件管理 |

**CRM 模块新增关键页面**:
- 统计类：WorkOrderClassificationStatistics, WorkOrderSummaryStatistics, WorkOrderMonitor
- 分析类：ServiceQualityStatistics, ServiceSatisfactionAnalysis, ServiceTimelinessAnalysis, ServiceWorkloadStatistics, PerformanceAppraisal
- 打印类：PrintAddress, PrintPartsLabel, PrintOverseasLabel, SettlementPrinting 等 13 个
- 导出类：orderExport, WorkbenchExport, WarehouseSubformExport
- 其他：AfterpayDetails, BaoYangXunJian, MapDispatch, OnlineFeedback, ProductFailureReport, QrcodePay, SaleOldMachine, SpecialCharges

**监控模块新增**:
- AbnormalScreenMonitor, AbnormalWorkOrder, ComplainIndicators, EngineerWorkScreenMonitor
- lunBoJianKong, NationalIncomeLine, ResponsibilityIndicators, ServerState, ServerView
- ServiceActivities, ServiceIndicators, todayData

---

### 服务小程序更新（css-service-hall）

> 新增模块：

| 子包 | 功能 |
|------|------|
| `pages/modules/activity/` | 营销活动 |
| `pages/modules/faultQuery/` | 合运销 H5 故障现象查询 |
| `pages/modules/invoice/` | 电子发票 |
| `pages/modules/remoteCalc/` | 远程费计算 |
| `pages/modules/servicePolicy/` | 服务政策 |
| `pages/modules/contactRecord/` | 联系记录 |
| `pages/modules/address/` | 地址管理 |

---

### 师傅端 APP 更新（css-app）

> 新增工单模块：

| 功能 | 路径 |
|------|------|
| 采暖炉 | `pages/order/furnace/` |
| 机器管理 | `pages/order/machine/` |
| 导购 | `pages/order/shopGuide/` |
| 核销 | `pages/order/writeOff/` |
| 产品激活 | `pages/order/activateProduct.vue` |
| 扫码激活 | `pages/order/scanActivateProduct.vue` |
| 条码扫描 | `pages/order/barCodeScan.nvue` |
| 快递查询 | `pages/order/expressInquiry.vue` |
| 产品对比 | `pages/order/contrastProducts.vue` |
| 客户签字 | `pages/order/customerSign.vue` |
| 故障反馈 | `pages/order/feedback.vue` |

> 新增功能模块：

| 功能 | 路径 |
|------|------|
| 资质认证 | `pages/mine/certified/` |
| 收费标准 | `pages/mine/feeStandards/` |
| 库存管理 | `pages/mine/inventory/` |
| 配件维护 | `pages/mine/partMaintain/` |
| 好评 | `pages/mine/praise/` |
| 问题反馈 | `pages/mine/questionFeedBack/` |
| 扫码 | `pages/modules/scan/` |
| 服务标准 | `pages/mine/serverStandards/` |
| 服务政策 | `pages/mine/servicePolicy/` |
| 保修 | `pages/mine/warranty/` |
| WebView | `pages/mine/webView/` |

> 新增个人中心模块：

| 功能 | 路径 |
|------|------|
| 能力认证 | `pages/mine/abilityAuth/` |
| 等级 | `pages/mine/grade/` |
| 指南 | `pages/mine/guide/` |
| 积分 | `pages/mine/points/` |
| 服务评分 | `pages/mine/serviceScore/` |
| 店长管理 | `pages/mine/storeManager/` |
| 任务 | `pages/mine/task/` |
| 电子工牌 | `pages/mine/electronicWorkId/` |
| 打卡 | `pages/mine/clockIn/` |

---

## 使用方式

当用户提出涉及 CSS 售后系统的代码问题时：

1. 先判断用户问题属于哪个业务领域（工单/结算/配件/...）
2. 加载 `css-code-map` Skill 获取精确代码路径
3. 用 Read/Explore 工具读取对应代码文件
4. 给出基于实际代码的精准方案

**关联 Skill**: 本 Skill 与 `css-database-schema`（数据库层）配合使用效果最佳。

## 技术栈参考

| 组件 | 版本 |
|------|------|
| Spring Boot | 2.7.13 |
| Spring Cloud | 2021.0.8 |
| Spring Cloud Alibaba | 2021.0.5.0 |
| MyBatis-Plus | 3.5.0 |
| MySQL | 8.0.22 |
| Java | 1.8 |
| Druid | 1.2.16 |
| Nacos | 注册中心 + 配置中心 |
| Redis | 缓存 |
| RabbitMQ | 消息队列 |
| Vue | 2.x |
| Ant Design Vue | 1.7.3 |
| UniApp | DCloud |

## 仓库 Git 信息

```yaml
git_remote: http://idp-gitlab.vanward.com/operation-wh-as/
css-cloud-api: project_id=229, branch=master
css-web: project_id=223, branch=master
css-service-hall: project_id=258, branch=master
css-app: project_id=226, branch=master
token_format: http://oauth2:{token}@idp-gitlab.vanward.com/operation-wh-as/{repo}.git
```