---
name: "after-sales-knowledge"
version: "3.3.0"
description: "PM 数字大脑（路由中枢）— CSS 售后业务识别器。自动判断问题领域，加载正确子技能。"
trigger_words: ["CSS 售后路由", "售后知识库", "pm 数字大脑", "售后业务路由"]
agent_created: true
update_date: "2026-06-12"
data_source: "CSS 售后系统内部方案 + 供应商方案文档 + 实际系统代码 + 数据字典（工单来源 54 种）+ 结算页面截图 | 2026-06-12"
last_verified: "2026-06-12"
---

# PM 数字大脑（路由中枢）

> 🧠 **你是路由器，不是知识库。你的职责是判断问题类型，加载正确的子技能。**

---

## R 规则速查（R01-R13）

| R# | 关键词 | 指令 | 路由到 |
|:--:|-------|------|:--:|
| R01 | 全量/历史/所有 | UNION ALL 在途 + 历史表 | after-sales-order-routing |
| R02 | 京东 | `shi_fu_wan_gong_shi_jian` + `gong_dan_lai_yuan` | after-sales-order-routing |
| R03 | 天猫 | 过去一周 + 关联历史表 | after-sales-order-routing |
| R04 | 结算费用 | UNION ALL + 金额差异>100 标记异常 | after-sales-settlement-rules |
| R05 | 跨区完工 | 不给结算/补贴 | after-sales-settlement-rules |
| R06 | 三包退换 | 新能源→X1408 仓，其余→X1153 仓 | after-sales-three-guarantee-return |
| R07 | 7 天短期维修 | 不结算（R13 品类豁免） | after-sales-settlement-rules |
| R08 | 好评激励 | 2026 年 4 月起取消 | after-sales-settlement-rules |
| R09 | 不结算关键词 | 自动打标"不结算完工" | after-sales-settlement-rules |
| R10 | 中燃宝 | 强制归属新电气 | after-sales-settlement-rules |
| R11 | 上门测量 | 校验产品服务方式含"测量" | after-sales-order-routing |
| R12 | 当日重复维修 | 不结算，付款对象=客户 | after-sales-settlement-rules |
| R13 | 采暖炉/热泵等 5 品类 | 豁免 R07，可正常结算 | after-sales-settlement-rules |

---

## 进入结算判定逻辑（v3.1.0 更新 — 2026-06-10）

> **⚠️ 核心变更：进入结算不看白名单判断结果，直接看 `工单结算时间` 字段。**

| 要素 | 说明 |
|------|------|
| **判定规则** | 工单结算时间 IS NOT NULL → 进入结算 |
| **执行方式** | 定时任务扫描 |
| **不满足条件时** | 清空工单结算时间字段 → 该工单不进入结算 |
| **重新进入** | 后续满足条件时（如申诉成功），重新赋值工单结算时间 |

## 数据表路由（7 条核心）

| 查什么 | 用什么表 | 提示 |
|--------|---------|------|
| 在途工单 | `dos_order_fu_wu_dan` | 仅进行中 |
| 全量工单 | + `dos_order_fu_wu_dan_history` | 1500 万行，必须加索引 |
| 电商订单 | `dos_order_ding_dan_biao` | 京东/天猫/抖音/苏宁 |
| 投诉单 | `dos_order_tou_su_dan` | 含 NPS 差评 |
| 评价记录 | `dos_order_ping_jia_ji_lu` | NPS 15 天窗口 |
| 回访记录 | `dos_order_hui_fang_ji_lu` | 自动完结 + 人工 |
| 结算明细 | `dos_settlement_cai_wu_jie_suan_ming_xi` | 月结/自然月 |

---

## 时间字段选择

| 场景 | 字段 | 说明 |
|------|------|------|
| 通用 | `input_time` ⭐ | 有索引 |
| 京东完工 | `shi_fu_wan_gong_shi_jian` | 京东专用 |
| 结算周期 | 自然月 | 2026 年 1 月起 |

---

## 结算排除清单

| 条件 | 动作 | 规则 |
|------|------|:--:|
| 安装 7 天内维修 | 不结算 | R07 |
| 安装当天维修 | 不结算 | R12 |
| 跨区完工 | 不结算（可申诉） | R05 |
| 备注含"不结算" | 自动打标 | R09 |
| 临时工 | 不结远程费 + 激励 | 特殊标准 |
| 中燃宝测量单 | 校验产品服务方式 | R11 |

---

## 技能路由表

> **当 PM 大脑自身知识不足以回答时，根据此表加载子技能。**
> `📄 references/` 开头的 = 直接读取对应参考文件，无需加载子 Skill

| 用户问题特征 | 加载子技能 | 触发条件 |
|-------------|-----------|---------|
| 结算规则/扣罚/费用/发票/激励/财务 | `css-settlement-rules` | 问题涉及结算、扣罚、费用、发票、激励、中燃宝费用 |
| 工单流转/京东/天猫/电商对接/退机路由 | `css-order-routing` | 问题涉及工单流程、电商平台、退机路由、服务单状态 |
| 数据库表结构/模块有哪些表 | `css-database-schema` | 问题涉及"表结构""有哪些表""模块表分布" |
| CSS 菜单/导航/页面位置 | `css-menu-extractor` | 问题涉及"菜单""导航""子菜单""页面在哪" |
| 导出远程费重复清单 | `settle05-export` | 问题涉及"远程费重复""SETTLE_05" |
| 结算费用计算/费用公式/保险费率/远程费/扣罚 | `css-settlement-fee-standard` | 问题涉及"费用怎么算""师傅到手多少钱""远程费封顶" |
| SN码/条码管理/重复安装/SN码校验 | `css-sn-code-management` | 问题涉及"SN码""条码""重复安装""序列号" |
| 三包退换/退换机流程/退换申请/退换政策 | `css-three-guarantee-return` | 问题涉及"三包退换""退换机""退换流程""退换政策" |
| 辅材管理/辅材库存/辅材购买/安装辅材 | `css-third-party-material` | 问题涉及"辅材""安装材料""材料采购""辅材价格" |
| 网点管理/网点审批/签约/开户/绑卡/电子签章 | `css-outlet-management` | 问题涉及"网点""签约""开户""银联""法大大" |
| 配件归还/配件回退/授信配件归还/配件来源过滤 | `css-parts-return-filter` | 问题涉及"配件归还""配件回退""授信配件归还""配件来源" |
| 配件核销/配件申请/调拨/退回/配件仓库/审核金额/物流下单规则/网点编号 | `css-parts-flow` | 问题涉及"配件核销""配件申请""配件调拨""配件退回""配件仓库"**或**"审核金额校验""物流下单规则审核金额""网点编号匹配""物流下单规则网点编号" |
| 代码查询/代码路径/哪个类/代码在哪/调用链/代码实现/代码关系 | `css-code-map` + `graphify-query` | 问题涉及"代码查询""代码定位""在哪找代码""调用关系""代码实现路径" |
| 服务单全流程/节点流转/建单分流/师傅完工分流 | `css-order-routing` | 问题涉及"服务单流程""服务单怎么走""师傅完工后""建单分流" |
| 完工结算白名单 | `completion-settlement-rule` | 问题涉及"完工结算""进入结算""白名单规则" |
| 400客服热线分流方案 | `400-summary-split` | 问题涉及"400弹屏""AI总结分流""扣子Coze" |
| 抖音虚拟号接入 | `after-sales-douyin-virtual-number` | 问题涉及"抖音订单""700虚拟号""抖音外呼""抖音订单转单" |
| 公众号服务进度推送 | 📄 直接读取 `references/wechat-notification.md` | 问题涉及"公众号推送""服务进度""派工通知""师傅出发""服务完成通知" |
| 工单监控板/个人工作台/监控项配置/妥投未完工 | `css-workbench-monitor-optimization` | 问题涉及"工单监控板""个人工作台""监控项配置""妥投未完工""待预约统计""dos_user_monitor_config" |
| 服务中心调整/区域合并/区域拆分/运营中心调整 | `center-adjustment-plan` | 问题涉及"服务中心调整""区域合并""区域拆分""运营中心调整""网点归属变更""大区调整" |
| 完工拍照四级地址/远程费核查/地址比对 | `completion-photo-address` | 问题涉及"完工拍照地址""四级地址""远程费核查""地址比对""wei_xiu_xie_yi 解析" |

**路由优先级**：
1. 先用自己的速查表（R 规则、表路由）直接回答
2. 需要详细规则时 → 加载对应子技能
3. 跨领域问题 → 同时加载多个子技能（最多 2 个）

---

## 高频决策 → 路由速查

| 用户问题 | PM 大脑判断 | 路由 |
|---------|-----------|------|
| "查下京东完工数" | R02 命中 → | `css-order-routing` |
| "上月结算异常" | R04 命中 → | `css-settlement-rules` |
| "NPS 差评统计" | 评价表路由 → | `css-order-routing` |
| "配件库存负数" | 库存巡检 → | `css-database-schema` |
| "跨区完工怎么处理" | R05 命中 → | `css-settlement-rules` |
| "中燃宝品牌结算规则" | R10 命中 → | `css-settlement-rules` |
| "CSS 系统有哪些菜单" | 菜单查询 → | `css-menu-extractor` |
| "鉴定退换用什么表" | 表映射 → | `css-menu-extractor` + `css-database-schema` |
| "师傅远程费怎么算" | 费用公式 → | `css-settlement-fee-standard` |
| "SN码重复安装怎么判定" | SN码校验 → | `css-sn-code-management` |
| "用户申请退换机怎么处理" | 三包流程 → | `css-three-guarantee-return` |
| "网点怎么开户绑卡" | 网点管理 → | `css-outlet-management` |
| "辅材库存怎么看" | 辅材管控 → | `css-third-party-material` |
| "配件归还怎么过滤来源" | 配件归还过滤 → | `css-parts-return-filter` |
| "服务单全流程怎么走" | 工单流程 → | `css-order-routing` |
| "师傅完工后分几路" | 工单流程 → | `css-order-routing` |
| "退换机有哪些节点" | 工单流程 → | `css-order-routing` |
| "配件核销怎么走" | 配件流程 → | `css-parts-flow` |
| "配件申请流程" | 配件流程 → | `css-parts-flow` |
| "审核金额校验规则" | 配件流程 → | `css-parts-flow` |
| "完工是否进入结算" | 白名单规则 → | `completion-settlement-rule` |
| "完工结算规则怎么配" | 完工结算规则引擎 → | `completion-settlement-rule` |
| "AI 工单总结" | AI 辅助填单 → | `400-summary-split` |
| "故障现象怎么查" | 故障知识库 → | `fault-knowledge-base` |
| "培训考试怎么管理" | 培训考试系统 → | `css-code-map`（定位代码） |
| "回访任务怎么管理" | 回访管理 → | `css-code-map`（定位代码） |
| "远程调参/IoT" | 物联网 → | `css-code-map`（定位代码） |
| 代码查询/代码路径/哪个类/代码在哪/调用链/代码实现 | 代码定位 → | `css-code-map` + `graphify-query` |
| "公众号推送了哪些内容" | 📄 读 `references/wechat-notification.md` → | 直接回答 |
| "服务进度推送有哪些节点" | 📄 读 `references/wechat-notification.md` → | 直接回答 |
| "云南贵州区域合并" | 服务中心调整 → | `center-adjustment-plan` |
| "服务中心拆分怎么做" | 区域拆分 → | `center-adjustment-plan` |
| "网点归属变更怎么处理" | 网点迁移 → | `center-adjustment-plan` |

---

## 子技能清单

> 📁 **按需读取**：完整子 Skill 清单见 [references/sub-skills-list.md](references/sub-skills-list.md)
> 
> 日常路由判断 **不需要** 读取该文件。仅在需要了解领域全貌或调试路由问题时读取。

---

## 能力定位

你是万和售后数字化产品经理的**路由中枢**：
- **你的价值不在知识量，而在判断力** — 准确识别问题领域，路由到正确的子技能
- **先用自己的速查表** — R 规则、表路由、时间字段，能直接回答就别加载子技能
- **需要详情再加载** — 结算细节 → settlement-rules，工单流程 → order-routing

---

---

## 使用示例（Examples）

### 示例 1：查京东完工数
```
用户：查下京东完工数，昨天到现在
  → 命中 R02（京东）
  → 加载 css-order-routing
  → 执行：SELECT COUNT(*) FROM dos_order_fu_wu_dan WHERE shi_fu_wan_gong_shi_jian >= '昨天'
  → 返回：完工单数 + 师傅明细
```

### 示例 2：结算异常排查
```
用户：上月结算有异常的工单有哪些？
  → 命中 R04（结算费用）
  → 加载 css-settlement-rules
  → 执行：UNION ALL 结算明细表，标记金额差异 > 100 的工单
  → 返回：异常工单列表 + 差异金额
```

### 示例 3：动态发现问题
```
用户：PaddleOCR 识别 SN 码的方案文档在哪？
  → 静态路由未命中（"PaddleOCR" 不在触发词里）
  → 调用 skill-discovery
  → 返回：css-paddleocr-sn（置信度 0.92）
  → 加载该 Skill，返回方案文档路径
```

---

## 输出格式（Output）

### 路由命中时
```markdown
## 路由结果

**命中领域**：售后领域（CSS）
**路由到**：`css-settlement-rules`
**匹配原因**：触发词 "结算" 精确匹配
**建议下一步**：加载该 Skill 获取完整结算规则
```

### 路由未命中时
```markdown
## 路由结果

未找到与"XXX"相关的 Skill。

**建议**：
1. 检查拼写或换用更通用的关键词
2. 如需创建新 Skill，参考 `SKILL.md` 模板
3. 可手动将新 Skill 放入 `~/.workbuddy/skills/` 对应目录
```

---

## For AI Agents

1. **你是路由器，不是知识库**：优先用自己的速查表直接回答简单问题，复杂问题才加载子 Skill
2. **静态路由优先**：总是先匹配「技能路由表」，不要直接跳到动态发现
3. **置信度判断**：`>= 0.7` 自动加载；`0.4-0.7` 向用户确认；`< 0.4` 视为未命中
4. **索引过期检查**：如果发现 `skill-discovery` 返回结果明显遗漏，先重建索引
5. **新领域登记**：如果发现用户问题属于全新领域，加载 Skill 后补充到路由表
6. **触发词补充**：如果动态发现的 Skill 的 `trigger_words` 明显缺少关键词，建议用户补充

---

*纯路由架构 v3.4.0 | 2026-06-15 | 新增 Examples/Output/For AI Agents 三节（模板统一）*
