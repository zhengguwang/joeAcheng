# 领域架构参考

> 本文档是 `skills-router` 的附录，列出所有领域子 Skill 的详细清单。
> **仅在需要了解领域全貌时读取**，日常路由判断不需要加载本文档。

---

## 售后领域（after-sales）

路径：`~/.workbuddy/skills/after-sales/`

| 技能 | 职责 | 触发词 |
|------|------|--------|
| `after-sales-knowledge` | 售后路由中枢 | 售后路由/CSS售后/售后知识库 |
| `css-settlement-rules` | 结算全量规则（R04/R05/R07-R10/R12/R13） | 结算规则/扣罚引擎/发票管理 |
| `css-order-routing` | 工单流转逻辑（R01-R03/R06/R11） | 工单流转/电商对接/服务单流程 |
| `css-database-schema` | 数据库表结构（888张表、23个模块） | 数据库表/有哪些表/模块表分布 |
| `css-menu-extractor` | 17一级菜单+200+二级菜单树 | 菜单/导航/页面在哪 |
| `css-parts-flow` | 配件管理流程（核销/申请/调拨/退回） | 配件流程/核销/申请 |
| `css-parts-return-filter` | 配件归还回退过滤规则（6条拦截+FIFO） | 配件归还/回退过滤 |
| `css-settlement-fee-standard` | 费用计算（远程费/保险费/扣罚公式） | 费用标准/远程费/保险费率 |
| `css-sn-code-management` | SN码/条码全生命周期+重复安装判定 | SN码/条码/重复安装 |
| `css-third-party-material` | 辅材管控（购买/出库/消耗） | 辅材/安装材料 |
| `css-three-guarantee-return` | 三包退换全流程 | 三包退换/退换机流程 |
| `css-outlet-management` | 网点全生命周期（签约/开户/绑卡/电子签章） | 网点/签约/开户/绑卡 |
| `css-paddleocr-sn` | PaddleOCR SN码离线识别方案 | PaddleOCR/SN码识别/离线OCR |
| `completion-settlement-rule` | 完工结算白名单规则 | 完工结算/进入结算/白名单 |
| `settle05-export` | 远程费重复清单导出 | SETTLE_05导出/远程费重复 |
| `400-summary-split` | 400客服热线弹屏报单AI总结分流 | 400弹屏/AI总结分流 |
| `css-efficiency-analysis` | 员工服务效能分析 | 效能分析/师傅效能 |
| `after-sales-douyin-virtual-number` | 抖音订单700虚拟号段接入 | 抖音虚拟号/700号段 |

---

## 外销领域（outer-sales）

路径：`~/.workbuddy/skills/outer-sales/`

| 技能 | 职责 | 触发词 |
|------|------|--------|
| `outer-sales-knowledge` | 外销路由中枢 | 外销路由/OMS路由/外销知识库 |
| `outer-sales-quotation` | 报价管理（报价单创建/审批/价格计算） | 报价/报价单 |
| `outer-sales-sales-order` | 销售订单管理（订单创建/OPL导入/版本管理） | 销售订单/OPL |
| `outer-sales-order-review` | 订单评审（评审单创建/正式料号回写/SKU评审） | 订单评审/SKU评审 |
| `outer-sales-bom` | 订单BOM管理（场景分类/改制/全套散件） | BOM/订单BOM/散件 |
| `outer-sales-shipping` | 出货管理（出货单/装柜/船务） | 出货/装柜/船务 |
| `outer-sales-receivable` | 收款管理（收款单/发票/应收） | 收款/发票/应收 |
| `outer-sales-credit-insurance` | 中信保/商业保险（投保/出口信用保险） | 中信保/出口信用保险 |
| `outer-sales-credit-limit` | 客户信用额度管理（审批/额度控制） | 信用额度/额度控制 |
| `outer-sales-merchant` | 客商管理（客户/供应商创建/客商注册） | 客商/客户创建/供应商 |
| `outer-sales-public-sea` | 公海客户管理（公海池/客户分配/回收机制） | 公海/客户分配 |
| `outer-sales-material` | 料品管理（料品创建/产品主数据/编码规则） | 料品/产品主数据 |
| `outer-sales-org` | 组织管理（组织架构/部门设置/权限管理） | 组织/部门/权限 |
| `outer-sales-integration` | 系统集成接口（U9/APS/WMS/EDI数据交互） | 系统集成/U9/APS/WMS |
| `outer-sales-sn-code` | 序列号管理（SN码管理/产品追溯） | 序列号/SN码 |
| `outer-sales-key-account` | 大客户模式（大客户管理/定制化服务） | 大客户/定制化 |
| `outer-sales-full-kit` | 全套散件业务（散件出口/CKD/SKD） | 散件/CKD/SKD |
| `outer-sales-main-flow` | 全局流程串联（LTC报价到收款） | 主流程/LTC |
| `outer-sales-expense` | 费用管理（费用付款申请/成本费用模型） | 费用/付款申请 |
| `outer-sales-customs` | 报关关务（报关流程/出口单证） | 报关/出口单证 |

---

*最后更新：2026-06-15*
