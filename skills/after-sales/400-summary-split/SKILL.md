---
name: 400-summary-split
version: "1.0.0"
description: "400 客服热线弹屏报单 AI 总结分流方案。当用户需要了解或配置扣子（Coze）与万和内部 AIGC 之间的分流逻辑、灰度比例、降级策略时触发。涵盖语音转写文本 AI 总结的双路分流架构。"
trigger_words: ["400弹屏", "AI总结", "扣子分流", "Coze迁移", "AI总结比例"]
agent_created: true
update_date: "2026-06-04"
data_source: "CSS 售后系统内部方案"
last_verified: "2026-06-09"
---

# 400 弹屏报单 AI 总结分流方案

> 此方案已定稿，下面记录完整设计，供后续开发落地及方案回顾使用。

## 一、需求背景

400 客服热线弹屏报单后，语音转写文本需 AI 总结。此前 100% 走扣子（Coze），扣子消费较高。
万和内部 AIGC 大模型已部署就绪，需逐步迁移以降低成本，同时必须保留动态切换能力。

核心要求：
- 分流比例可在系统后台实时调整，**无需发版**
- 双方任一方失败时自动降级到另一方

## 二、分流架构

```
语音转写文本
    ↓
读取系统配置 coze_ratio（扣子占比，默认 80）
    ↓
生成随机数 1~100
    ↓
├── ≤ coze_ratio → 调用扣子总结 → source = 'coze'
├── > coze_ratio  → 调用内部AIGC → source = 'wanhe_aigc'
    ↓
双方任一失败 → 自动降级到另一方 → source = 'xxx_fallback'
    ↓
写入工单总结字段（已有） + 来源标记 + 时间
```

## 三、系统配置项

配置键：`aigc_summary_coze_ratio`，存入系统配置表（如 `dos_base_xi_tong_pei_zhi`）

| 字段 | 值 |
|------|-----|
| config_key | `aigc_summary_coze_ratio` |
| config_value | `80`（1-100，其余走内部 AIGC） |
| config_name | AI 总结扣子调用占比 |
| remark | 占比=扣子调用百分比；设 100=全部扣子，0=全部内部 AIGC |

运维：
| 场景 | 操作 | 效果 |
|------|------|------|
| 正常灰度 | `80` | 80% 扣子 + 20% 内部 AIGC |
| 内部 AIGC 出问题 | 改 `100` | **秒级回滚全量扣子** |
| 扣子出问题/省钱 | 改 `0` | 全量走内部 AIGC |
| 扩大灰度 | `50` → `20` → `0` | 逐步迁移到全量内部 |

## 四、代码实现

```java
public String generateSummary(String voiceText, String orderId) {
    int cozeRatio = configService.getInt("aigc_summary_coze_ratio", 80);
    cozeRatio = Math.max(0, Math.min(100, cozeRatio));

    int random = ThreadLocalRandom.current().nextInt(1, 101);
    String summarySource;
    String summary;

    try {
        if (random <= cozeRatio) {
            summary = callCozeSummary(voiceText);
            summarySource = "coze";
        } else {
            summary = callWanheAIGCSummary(voiceText);
            summarySource = "wanhe_aigc";
        }
    } catch (Exception e) {
        if ("coze".equals(summarySource)) {
            summary = callWanheAIGCSummary(voiceText);
            summarySource = "wanhe_aigc_fallback";
        } else {
            summary = callCozeSummary(voiceText);
            summarySource = "coze_fallback";
        }
    }

    // summary_text 字段已存在，只新增 summary_source + summary_time
    saveOrderSummary(orderId, summary, summarySource);
    return summary;
}
```

配置读取：每次实时查，不缓存，保证改配置即时生效。

## 五、工单表改造

400 弹屏报单主表已有总结内容字段（`summary_text`），只新增 2 个字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| `summary_source` | VARCHAR(30) | 来源：`coze` / `wanhe_aigc` / `coze_fallback` / `wanhe_aigc_fallback` |
| `summary_time` | DATETIME | 总结生成时间 |

## 六、业务后台配置界面

在「业务设置」→「工单管理设置」页新增一条：
- **配置项名称**：AI 总结扣子调用占比
- **当前值**：80
- **单位**：%
- 编辑即入数值 1-100，保存即时生效

## 七、灰度推进计划

| 阶段 | coze_ratio | 观察周期 | 目的 |
|------|-----------|---------|------|
| 第一阶段 | 80 | 1~2 周 | 小流量验证内部模型质量 |
| 第二阶段 | 50 | 1~2 周 | 质量无问题，扩大灰度 |
| 第三阶段 | 20 | 1~2 周 | 进一步验证 |
| 第四阶段 | 0 | 长期 | 全量内部 AIGC，关停扣子 |

任意阶段出问题 → 后台改 `100` → 秒级回滚全量扣子。

## 八、待确认项（给开发）

| # | 确认项 |
|---|--------|
| 1 | 400 弹屏报单主表表名 |
| 2 | 语音转写文本字段名 |
| 3 | 扣子 API 调用方式 |
| 4 | 内部 AIGC 接口地址 + 鉴权方式 |
| 5 | 系统配置表确认 |
| 6 | AI 总结超时时间建议 5~10 秒 |

## 九、关联文件

- 技术方案文档：`400 弹屏报单 AI 总结分流方案.md`
- 业务方案概述：`业务方案概述_400 弹屏 AI 总结分流.md`

---

*方案定稿 | 2026-06-04 | 需求单号：待补充*

---

## 请勿使用

- 请勿用于查询具体的语音转写文本内容（此方案只描述分流逻辑，不存储转写数据）。
- 请勿用于非 400 热线业务渠道的分流策略（如在线客服、微信渠道）。

## 使用示例

**示例 1：分流比例查询**
用户："现在扣子和 AIGC 的分流比例是多少？"
→ 技能应回答：读取系统配置 `coze_ratio`（扣子占比），如 coze_ratio=80 表示 80% 走扣子、20% 走万和 AIGC。

**示例 2：降级判断**
用户："如果扣子挂了怎么办？"
→ 技能应回答：任一方失败时自动 100% 降级到另一方，灰度比例可在后台实时调整无需发版。



---

------

------

---
