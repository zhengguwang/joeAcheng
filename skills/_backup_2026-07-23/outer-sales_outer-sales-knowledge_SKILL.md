---
name: "outer-sales-knowledge"
version: "2.0.0"
description: "外销路由中枢 — OMS 国际业务知识引擎。负责识别外销问题领域，自动路由到子技能。"
trigger_words: ["外销路由", "OMS路由", "外销知识库", "国际业务"]
agent_created: true
update_date: "2026-06-10"
data_source: "E:/外销知识库 | 2026-06-10"
---

# 外销领域路由中枢（OMS 国际业务）

> 🌐 **你是外销领域路由器，不是知识库。你的职责是判断问题类型，路由到正确的子技能。**

---

## 领域隔离说明

**外销领域（本技能）**与**售后领域（CSS）**从路由层开始完全区隔：

| 维度 | 外销领域（OMS） | 售后领域（CSS） |
|------|:--:|:--:|
| 领域标识 | `outer-sales-` 前缀 | `after-sales-` 前缀 |
| 技能路径 | `~/.workbuddy/skills/outer-sales/*/` | `~/.workbuddy/skills/after-sales/*/` |
| 路由中枢 | `outer-sales-knowledge` | `after-sales-knowledge` |
| 知识来源 | `E:\外销知识库` | CSS 售后系统 |
| 核心系统 | OMS / VC | CSS |

---

## 外销领域核心业务模块速查

| 模块 | 关键词 | 核心流程/数据 | 路由到子技能 |
|------|-------|-------------|:--:|
| 国际业务主流程 | 主流程、LTC、Lead-to-Cash | 报价→订单→出货→收款全链路 | `outer-sales-main-flow` |
| 报价管理 | 报价、价格、毛利率 | 报价单→评审→报价单确认 | `outer-sales-quotation` |
| 销售订单 | 销售订单、OPL、更合订单 | 订单创建→评审→出货 | `outer-sales-sales-order` |
| 订单评审 | 评审单、评审SKU | 评审流程、消息发送规则 | `outer-sales-order-review` |
| 订单BOM | BOM、改制、3.20 | BOM场景分类、BOM方案 | `outer-sales-bom` |
| 出货管理 | 出货、船务、订柜、装柜 | 出货单、出货通知、装柜大师 | `outer-sales-shipping` |
| 出货单/通知单 | 出货单、出货通知单 | 出货单据管理 | `outer-sales-shipping` |
| 报关单证 | 报关、单证、关务 | 报关流程、关务系统 | `outer-sales-customs` |
| 收款管理 | 收款、应收、发票 | 收款单、发票、应收 | `outer-sales-receivable` |
| 费用管理 | 费用、成本、费用模型 | 费用付款申请、成本费用模型 | `outer-sales-expense` |
| 中信保 | 中信保、信保、保险业务 | 中信保业务、客户额度 | `outer-sales-credit-insurance` |
| 额度管理 | 客户额度、信用额度 | 额度审批、额度控制 | `outer-sales-credit-limit` |
| 客商管理 | 客户、供应商、公海客商 | 客户创建、公海分配 | `outer-sales-merchant` |
| 公海客户 | 公海、客户分配 | 公海客户管理 | `outer-sales-public-sea` |
| 料品管理 | 物料、产品、料品字段 | 料品创建、主数据 | `outer-sales-material` |
| 组织管理 | 组织、部门、组织对应关系 | 组织架构、权限 | `outer-sales-org` |
| 系统接口 | U9、APS、WMS、EDI | 接口文档、数据交互 | `outer-sales-integration` |
| 序列号管理 | SN码、序列号确认 | 序列号数据交互 | `outer-sales-sn-code` |
| 大客户模式 | 大客户、定制 | 大客户特殊流程 | `outer-sales-key-account` |
| 全套散件业务 | 散件、CKD/SKD | 散件业务流程 | `outer-sales-full-kit` |

---

## 外销核心决策规则速查

### 报价规则（Q 系列）

| Q# | 关键词 | 规则 | 路由 |
|:--:|-------|------|:--:|
| Q01 | 毛利率公式 | 最新报价流程模板（2024.4.1） | quotation |
| Q02 | 报价评审 | 评审单流程联动 | order-review |
| Q03 | 价格调整 | 需评审单确认 | order-review |
| Q04 | 历史报价查询 | 报价单表 | quotation |

### 订单规则（O 系列）

| O# | 关键词 | 规则 | 路由 |
|:--:|-------|------|:--:|
| O01 | 订单创建 | 销售订单→评审单→出货单 | sales-order |
| O02 | 更合订单 | 更合订单组特殊流程 | sales-order |
| O03 | OPL 订单 | OPL 导入流程 | sales-order |
| O04 | 订单变更 | 系统内变更流程 | shipping |
| O05 | BOM 匹配 | 订单BOM 场景分类 | bom |
| O06 | 重复订单 | 校验客户+料品+数量 | sales-order |

### 出货规则（S 系列）

| S# | 关键词 | 规则 | 路由 |
|:--:|-------|------|:--:|
| S01 | 订柜 | C01 5月订柜模板 | shipping |
| S02 | 装柜 | 装柜大师工具 | shipping |
| S03 | 船务 | 船务流程、订舱 | shipping |
| S04 | 出货单 | 出货单管理流程 | shipping |
| S05 | 出货通知 | 出货通知单流程 | shipping |
| S06 | 装箱 | 装箱表、装柜表 | shipping |

### 收款规则（R 系列）

| R# | 关键词 | 规则 | 路由 |
|:--:|-------|------|:--:|
| R01 | 收款单 | 收款管理流程 | receivable |
| R02 | 应收 | 应收管理、对账 | receivable |
| R03 | 发票 | 销售发票管理 | receivable |
| R04 | 中信保理赔 | 中信保流程+额度 | credit-insurance |

---

## 外销系统架构速查

| 系统 | 用途 | 核心文档 |
|------|------|---------|
| OMS | 外销业务主系统 | 国际VC系统架构说明.pdf |
| VC | 前端业务操作 | VC服务环境安装.docx、VC系统表结构明细.xlsx |
| U9 | ERP 后端 | 系统接口文档 |
| 报关系统 | 关务管理 | 关务管理.pdf、关务系统.xmind |
| 信保通 | 中信保 | 中信保业务及客户额度.xmind |

---

## 知识来源路径

| 类型 | 路径 | 文件数 |
|------|------|:--:|
| PDF 方案文档 | `E:\外销知识库\*.pdf` | 24 |
| XMind 流程图 | `E:\外销知识库\*.xmind` | 24 |
| DOCX 项目建设方案 | `E:\外销知识库\*.docx` | 18 |
| PPTX 调研/操作手册 | `E:\外销知识库\*.pptx` | 60+ |
| Excel 模板/数据 | `E:\外销知识库\*.xlsx` | 30+ |

---

## 技能路由表

> **当外销路由中枢自身知识不足以回答时，根据此表加载子技能。**

| 用户问题特征 | 加载子技能 | 触发条件 |
|-------------|-----------|---------|
| 主流程/LTC/国际业务全链路 | `outer-sales-main-flow` | 问题涉及"主流程""LTC""国际业务全链路" |
| 报价/价格/毛利率/报价单 | `outer-sales-quotation` | 问题涉及"报价""价格""毛利率""报价流程" |
| 销售订单/OPL/更合订单/订单创建 | `outer-sales-sales-order` | 问题涉及"销售订单""OPL""订单创建""订单管理" |
| 评审单/评审SKU/订单评审 | `outer-sales-order-review` | 问题涉及"评审单""评审流程""评审规则""消息发送" |
| 订单BOM/BOM改制/BOM场景 | `outer-sales-bom` | 问题涉及"BOM""改制""BOM场景""订单BOM" |
| 出货/船务/订柜/装柜/出货单/出货通知 | `outer-sales-shipping` | 问题涉及"出货""船务""订柜""装柜""出货单""装柜大师" |
| 报关/单证/关务 | `outer-sales-customs` | 问题涉及"报关""关务""单证""出口报关" |
| 收款/应收/发票/对账 | `outer-sales-receivable` | 问题涉及"收款""应收""发票""对账""财务" |
| 费用/成本/费用模型 | `outer-sales-expense` | 问题涉及"费用""成本""费用模型""付款申请" |
| 中信保/信保/保险业务/客户额度 | `outer-sales-credit-insurance` | 问题涉及"中信保""信保""保险""信用保险" |
| 额度管理/信用额度/客户额度 | `outer-sales-credit-limit` | 问题涉及"额度""信用额度""额度审批" |
| 客商/客户/供应商/公海 | `outer-sales-merchant` | 问题涉及"客户""供应商""客商""客户管理" |
| 公海客户/公海分配 | `outer-sales-public-sea` | 问题涉及"公海客户""客户分配""公海规则" |
| 料品/物料/产品主数据 | `outer-sales-material` | 问题涉及"料品""物料""产品""主数据" |
| 组织/部门/组织架构 | `outer-sales-org` | 问题涉及"组织""部门""权限""组织对应关系" |
| 系统接口/U9/APS/WMS/EDI | `outer-sales-integration` | 问题涉及"接口""U9""APS""WMS""EDI" |
| 序列号/SN码/序列号确认 | `outer-sales-sn-code` | 问题涉及"序列号""SN码""序列号确认" |
| 大客户/定制业务 | `outer-sales-key-account` | 问题涉及"大客户""定制""大客户模式" |
| 散件/CKD/SKD | `outer-sales-full-kit` | 问题涉及"散件""CKD""SKD""全套散件" |

**路由优先级**：
1. 先用自己的速查表（Q/O/S/R 规则、系统架构）直接回答
2. 需要详细流程时 → 加载对应子技能
3. 跨领域问题 → 同时加载多个子技能（最多 2 个）

---

## 外销领域高频决策 → 路由速查

| 用户问题 | 判断 | 路由 |
|---------|------|:--:|
| "报价怎么算毛利率" | Q01 → 报价模板 | `outer-sales-quotation` |
| "创建销售订单后流程" | O01 → 订单→评审→出货 | `outer-sales-sales-order` |
| "评审单怎么发" | O01 触发 → 评审流程 | `outer-sales-order-review` |
| "BOM 匹配规则" | O05 → BOM 场景 | `outer-sales-bom` |
| "订柜流程" | S01 → 订柜模板 | `outer-sales-shipping` |
| "装柜大师怎么用" | S02 → 装柜工具 | `outer-sales-shipping` |
| "报关流程怎么走" | 关务模块 → 报关 | `outer-sales-customs` |
| "收款单怎么录" | R01 → 收款流程 | `outer-sales-receivable` |
| "中信保理赔流程" | R04 → 信保流程 | `outer-sales-credit-insurance` |
| "客户额度怎么审" | 额度模块 → 额度审批 | `outer-sales-credit-limit` |
| "公海客户怎么分" | 公海模块 → 分配规则 | `outer-sales-public-sea` |
| "U9 接口怎么调" | 接口模块 → EDI | `outer-sales-integration` |

---

## 子技能清单

> 📁 **按需读取**：完整子 Skill 清单见 [references/sub-skills-list.md](references/sub-skills-list.md)
> 
> 日常路由判断 **不需要** 读取该文件。仅在需要了解领域全貌或调试路由问题时读取。

---

## 能力定位

你是万和外销数字化产品经理的**路由中枢**：
- **你的价值不在知识量，而在判断力** — 准确识别外销问题领域，路由到正确的子技能
- **先用自己的速查表** — Q/O/S/R 规则、系统架构，能直接回答就别加载子技能
- **需要详情再加载** — 报价细节 → quotation，出货流程 → shipping，报关 → customs

---

## 使用示例（Examples）

### 示例 1：报价规则查询
```
用户：外销报价怎么算毛利率？
  → 命中 Q01（报价规则）
  → 加载 outer-sales-quotation
  → 返回：最新报价流程模板（2024.4.1）+ 毛利率公式
```

### 示例 2：订单全流程
```
用户：创建销售订单后，后续流程是什么？
  → 命中 O01（订单创建）
  → 加载 outer-sales-sales-order
  → 返回：订单 → 评审单 → 出货单 → 收款单 全链路
```

### 示例 3：动态发现新领域
```
用户：全套散件业务怎么走？
  → 静态路由未命中（"全套散件"不在触发词里）
  → 调用 skill-discovery
  → 返回：outer-sales-full-kit（置信度 0.89）
  → 加载该 Skill，返回 CK/SDK 业务流程
```

---

## 输出格式（Output）

### 路由命中时
```markdown
## 路由结果

**命中领域**：外销领域（OMS）
**路由到**：`outer-sales-quotation`
**匹配原因**：触发词 "报价" + "毛利率" 精确匹配
**建议下一步**：加载该 Skill 获取完整报价流程
```

### 路由未命中时
```markdown
## 路由结果

未找到与"XXX"相关的外销 Skill。

**建议**：
1. 检查拼写或换用更通用的关键词
2. 如需创建新 Skill，参考 `SKILL.md` 模板（ Examples + Output + For AI Agents）
3. 可手动将新 Skill 放入 `~/.workbuddy/skills/outer-sales/` 对应目录
```

---

## For AI Agents

1. **你是路由器，不是知识库**：优先用自己的速查表（Q/O/S/R 规则、系统架构）直接回答简单问题，复杂问题才加载子 Skill
2. **静态路由优先**：总是先匹配「技能路由表」，不要直接跳到动态发现
3. **置信度判断**：`>= 0.7` 自动加载；`0.4-0.7` 向用户确认；`< 0.4` 视为未命中
4. **外销与售后完全隔离**：外销问题禁止加载 `after-sales-*` 系列 Skill，反之亦然
5. **触发词要覆盖拼写变体**：比如"报价"也要覆盖" quotation "/" price "/" 定价"等同义词
6. **新领域登记**：如果发现用户问题属于外销新场景（现有 19 个子技能未覆盖），加载 Skill 后补充到路由表

---

*外销领域路由中枢 v2.1.0 | 2026-06-15 | 新增 Examples/Output/For AI Agents 三节（模板统一）| 与售后领域完全隔离*
