---
name: "css-parts-return-filter"
version: "1.0.0"
description: "CSS 售后系统配件归还/授信配件归还回退过滤规则。当用户需要了解配件归还时哪些来源的配件不允许归还、授信配件的 FIFO 批次匹配规则时触发。覆盖配件归还 2 条拦截规则和授信配件归还 6 条拦截规则。"
trigger_words: ["配件归还", "配件回退", "授信配件归还", "配件来源过滤", "配件FIFO"]
agent_created: true
update_date: "2026-06-05"
data_source: "配件归还回退过滤条件_方案设计.md | 2026-06-05"
last_verified: "2026-06-09"
---

# css-parts-return-filter - 配件归还/授信配件归还回退过滤规则

> **数据源**：`配件归还回退过滤条件_方案设计.md`
> **时效性**：P1（高）

---

## 一、需求概述

配件归还时，需追溯配件的入库来源。特定来源的配件**不允许发起归还**。

### 1.1 配件归还（2 条拦截规则）

| # | 过滤条件 | 逻辑 |
|---|---------|------|
| ① | 配件申请发货仓库非总部仓 | 查入库记录的关联申请单，发货仓库 ≠ 总部仓 → **不允许** |
| ② | 配件调拨来源 | 查入库记录，来源为调拨单 → **不允许** |

### 1.2 授信配件归还（6 条拦截规则）

| # | 过滤条件 | 逻辑 |
|---|---------|------|
| ③ | 期初导入库存来源 | 查入库记录，来源为期初导入 → **不允许** |
| ④ | 预存款额度申请来源 | 查入库记录，来源为预存款额度申请 → **不允许** |
| ⑤ | 配件申请发货仓库非总部仓 | 同规则 ① |
| ⑥ | 配件调拨来源 | 同规则 ② |

---

## 二、核心业务原则

### 2.1 先进先出（FIFO）匹配

```
用户端                              系统后台
  │                                    │
  ├─ 进入配件归还页面                  │
  ├─ 选择要归还的配件（库存维度）      │
  ├─ 填写归还数量                      │
  ├─ 点击"提交归还" ──────────────────→│
  │                                    ├─ ① 先进先出：按最早入库顺序
  │                                    │    匹配入库批次（dos_warehouse_chu_ru_ku_ming_xi）
  │                                    │
  │                                    ├─ ② 对匹配到的每个批次
  │                                    │    查关联单号判断来源类型
  │                                    │
  │                                    ├─ ③ 校验过滤规则
  │                                    │    ├── 配件申请→发货仓非总部仓？ ❌ 拦截
  │                                    │    ├── 配件调拨？❌ 拦截
  │                                    │    ├── 期初导入？❌ 拦截（仅授信归还）
  │                                    │    └── 预存款额度？❌ 拦截（仅授信归还）
  │                                    │
  │                                    ├─ ④ 任一匹配批次被拦截
  │                                    │    → 整单拒绝，返回拦截原因
  │  ← 弹窗："XX 配件来源为 XXX，     ←─│
  │          不允许归还"                │
  │                                    │
  │                                    ├─ ⑤ 全部通过 → 生成归还出库单
  │                                    │    创建 dos_warehouse_pei_jian_gui_huan
  │  ← 归还成功                        │
```

### 2.2 核心原则

> ⚠️ **用户选的是「配件 + 数量」，不是选「哪个批次的配件」**。
> 
> **FIFO 匹配后，任意一个匹配到的批次来源不符合规则 → 整单拦截**。

---

## 三、核心表与字段

| 表名 | 关键字段 | 用途 |
|------|---------|------|
| `dos_warehouse_ku_cun_xin_xi` | `guan_lian_cang_ku_bian_hao`, `ku_cun_id` | 查当前库存 |
| `dos_warehouse_chu_ru_ku_ming_xi` | `ku_cun_id`, `churu_ku`, `guan_lian_gong_dan_bian_hao`, `remark` | 追溯入库来源 |
| `dos_warehouse_pei_jian_shen_qing_dan_history` | `case_number`, `fa_huo_cang_ku_bian_hao`, `shen_qing_fang_shi` | 判断发货仓库 + 申请方式 |
| `dos_warehouse_pei_jian_tiao_bo_dan_history` | `case_number` | 判断是否调拨来源 |
| `dos_warehouse_cang_ku_xin_xi` | `cang_ku_bian_hao`, `cang_ku_lei_xing` 或 `shi_fou_zong_bu_cang` | 判断是否总部仓 |

---

## 四、实现逻辑

### 4.1 校验入口（提交归还单时触发）

```java
/**
 * 配件归还/授信配件归还 — 来源过滤校验
 * 触发时机：用户提交归还单时，系统已按 FIFO 匹配了入库批次
 * 
 * @param matchedBatches FIFO 匹配到的入库批次列表（按入库时间升序）
 * @param returnType     "normal"=配件归还 / "credit"=授信配件归还
 * @return 拦截列表；为空=全部通过
 */
public List<BlockedItem> validateReturnBatches(List<InboundBatch> matchedBatches, String returnType) {
    
    String hqWarehouse = getHQWarehouseCode(); // 总部仓编号
    List<BlockedItem> blocked = new ArrayList<>();
    
    for (InboundBatch batch : matchedBatches) {
        String sourceType = determineSourceType(batch);
        String faHuoCangKu = batch.getFaHuoCangKuBianHao();
        String blockReason = null;
        
        // 规则①⑤：配件申请发货仓库非总部仓
        if ("配件申请".equals(sourceType) && !faHuoCangKu.equals(hqWarehouse)) {
            blockReason = "配件申请发货仓库非总部仓（" + batch.getFaHuoCangKuName() + "）";
        }
        
        // 规则②⑥：配件调拨
        if ("配件调拨".equals(sourceType)) {
            blockReason = "配件来源为调拨库存";
        }
        
        // 仅授信配件归还
        if ("credit".equals(returnType)) {
            if ("期初导入".equals(sourceType)) {
                blockReason = "配件来源为期初导入库存";
            }
            if ("预存款额度".equals(sourceType)) {
                blockReason = "配件来源为预存款额度申请";
            }
        }
        
        if (blockReason != null) {
            blocked.add(new BlockedItem(batch, sourceType, blockReason));
        }
    }
    
    return blocked;
}
```

### 4.2 FIFO 批次匹配（提交归还单时执行）

```java
/**
 * 按先进先出匹配入库批次
 * 示例：用户要归还配件 A 10 个，库存有：
 *   批次 1（最早）：3 个 ← 先匹配这个
 *   批次 2：5 个 ← 凑不够，再匹配这个
 *   批次 3：4 个 ← 10 个凑够了，只取 2 个
 * 返回 [批次 1(3 个), 批次 2(5 个), 批次 3(2 个)]
 */
public List<InboundBatch> fifoMatch(String partCode, String warehouseCode, int returnQty) {
    // 查询该配件在该仓库的入库记录，按入库时间升序
    List<InboundRecord> inbounds = inboundMapper.findByPartAndWarehouse(
        partCode, warehouseCode, "ruKu", "wanCheng");
    
    List<InboundBatch> matched = new ArrayList<>();
    int remaining = returnQty;
    
    for (InboundRecord record : inbounds) {
        if (remaining <= 0) break;
        int qty = record.getAvailableQty(); // 该批次剩余可退数量
        int takeQty = Math.min(remaining, qty);
        matched.add(new InboundBatch(record, takeQty));
        remaining -= takeQty;
    }
    
    if (remaining > 0) {
        throw new BusinessException("库存不足");
    }
    
    return matched;
}
```

## 请勿使用

- 请勿用于查询配件库存数量或可用量（此技能只聚焦归还拦截规则，不涉及库存余量查询）。
- 请勿用于非 CSS 售后系统的配件管理规则判断。

## 使用示例

**示例 1：配件归还拦截判断**
用户："这批配件能不能还回去？"
→ 技能应检查入库记录：如果发货仓库非总部仓 → 不允许归还；如果来源为调拨单 → 不允许归还。

**示例 2：授信配件 FIFO 匹配**
用户："授信配件归还时按什么顺序扣减？"
→ 技能应回答：按 FIFO 顺序（最早入库最先出），从匹配的入库批次中依次试扣，先查申请发货仓库，再判断调拨来源。

### 4.3 来源类型判定

```java
private String determineSourceType(InboundRecord inbound) {
    String caseNumber = inbound.getGuanLianGongDanBianHao();
    
    // 配件申请单号格式：PJSQ***
    if (caseNumber.startsWith("PJSQ")) {
        ApplyRecord apply = applyHistoryMapper.findByCaseNumber(caseNumber);
        if ("预存款额度".equals(apply.getShenQingFangShi())) {
            return "预存款额度";
        }
        return "配件申请";
    }
    
    // 配件调拨单号格式：PJDB***（待确认）
    if (caseNumber.startsWith("PJDB")) {
        return "配件调拨";
    }
    
    // 期初导入：入库备注含"期初导入"
    if (inbound.getRemark() != null && inbound.getRemark().contains("期初导入")) {
        return "期初导入";
    }
    
    return "其他";
}
```

---

## 五、拦截提示参考

用户提交归还单时，FIFO 匹配 → 校验 → 拦截：

| 场景 | 弹窗提示 | 操作 |
|------|---------|------|
| 单品，单批次被拦截 | "配件 XX 来源为【配件申请·武汉仓（非总部仓）】，不允许归还" | 阻止提交 |
| 单品，多批次被拦截 | "配件 XX 包含来源为【配件申请·武汉仓】【配件调拨】的库存，不允许归还" | 阻止提交 |
| 多个配件均有拦截 | 列出所有被拦截的配件及原因 | 阻止提交 |
| 全部通过 | 正常生成归还出库单 | 放行 |

---

## 六、关键数据待确认

| # | 确认项 | 说明 |
|---|--------|------|
| 1 | 总部仓编号/编码？ | 确认仓库信息表中总部仓的唯一标识 |
| 2 | 配件归还主表表名？ | 是 `dos_warehouse_pei_jian_gui_huan` 还是其他 |
| 3 | 配件调拨单号前缀？ | 确认是 `PJDB***` 还是其他格式 |
| 4 | 期初导入的标识方式？ | 通过入库备注 `remark` 标记，还是有独立来源字段 |
| 5 | 预存款额度的判定方式？ | 通过申请方式字段还是其他 |
| 6 | 配件申请的发货仓库字段名？ | 确认 `fa_huo_cang_ku_bian_hao` 是否为准确字段名 |
| 7 | 无关联单号的入库记录来源？ | 截图里有些没有申请单号，属于什么来源？期初导入 / 直采 / 其他 |
| 8 | 部分拦截时如何处理？ | 比如要归还 10 个，FIFO 匹配到 3 个违规 +7 个合法 → 整单拦截还是只退 7 个？ |

---

## 七、版本历史

| 版本 | 日期 | 说明 |
|------|------|------|
| v1.0.0 | 2026-06-05 | 初始版本，包含 6 条拦截规则 + FIFO 匹配逻辑 |

---

## 八、关联 Skill

- `css-database-schema`：查询相关表结构
- `knowledge-merger`：知识合并归类

---

**最后验证时间**：2026-06-05  
**时效性标注**：P1（高）- 业务规则相对稳定，但关键字段待确认



---

------

------

---

---

## Common Rationalizations（反合理化）

| 借口 | 现实 |
|---|---|
| "配件归还很简单，直接退就行" | 归还/授信归还回退有严格过滤规则（拦截条件 + FIFO 批次匹配）。直接退会破坏库存准确性。 |
| "FIFO 批次匹配太复杂，按先进先出大概算一下" | FIFO 批次匹配是精确计算，不能大概算。批次错配会导致配件过期损耗核算错误。 |
| "授信归还不就是普通归还" | 授信归还有独立的回退过滤规则，与普通归还的拦截逻辑不同。混用会导致授信额度异常。 |
| "之前退过的配件不会再退了" | 每个归还操作独立判断。批次可能被部分退回后又再次申请，必须重新走 FIFO 匹配。 |

## Red Flags（红旗标志）

- 配件归还没有执行拦截条件检查
- 授信归还和普通归还用了同一套规则
- FIFO 批次匹配用了近似算法（应该精确匹配）
- 归还记录没有关联原始出库批次
- 部分退回的批次没有保留剩余数量

## Verification（验证清单）

- [ ] 归还操作已执行拦截条件过滤
- [ ] 授信归还和普通归还使用了各自的规则
- [ ] FIFO 批次匹配精确到出库批次
- [ ] 部分退回已正确更新批次剩余数量
- [ ] 归还后的库存数据与系统一致
