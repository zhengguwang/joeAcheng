# Skill 使用统计报告

**报告周期**: {start_date} 至 {end_date}  
**生成时间**: {generate_time}  
**总 Skill 调用次数**: {total_uses}

---

## 📊 概览

| 指标 | 数值 |
|------|------|
| 分析天数 | {days} |
| 总 Skill 调用次数 | {total_uses} |
| 活跃 Skill 数 | {active_skills} |
| 平均每个 Skill 调用次数 | {avg_uses_per_skill} |

---

## 🏆 高频 Skill 排行榜 (Top 10)

| 排名 | Skill 名称 | 使用次数 | 最后使用时间 | 主要触发词 |
|------|------------|---------|--------------|------------|
| 1 | after-sales-knowledge | 156 | 2026-06-05 | 结算，扣罚，发票 |
| 2 | css-settlement-rules | 89 | 2026-06-05 | 结算，扣罚，费用 |
| 3 | css-database-schema | 67 | 2026-06-05 | 数据库表，表结构，SQL |
| 4 | work-journal | 23 | 2026-06-05 | 汇报，述职，工作总结 |
| 5 | css-paddleocr-sn | 12 | 2026-06-05 | PaddleOCR, SN 码识别 |
| 6 | skill-maintenance | 8 | 2026-06-04 | Skill 维护，Skill 检查 |
| 7 | knowledge-merger | 5 | 2026-06-03 | 知识合并，去重 |
| 8 | 400-summary-split | 3 | 2026-06-02 | 400 客服，AI 分流 |
| 9 | settle05-export | 2 | 2026-06-01 | 远程费，SETTLE_05 |
| 10 | pm-knowledge-system-builder | 1 | 2026-06-05 | pm 大脑，知识体系 |

---

## 🔥 Top 5 高频查询

1. 查下京东完工数
2. 上月结算异常
3. 师傅远程费怎么算
4. 三包退换流程
5. dos_order 有哪些表

---

## 📈 使用趋势分析

### 高活跃 Skill (使用次数 > 50)

- **after-sales-knowledge**: 156 次使用
  - 最后使用：2026-06-05
  - 建议：作为核心路由中枢，保持当前设计

- **css-settlement-rules**: 89 次使用
  - 最后使用：2026-06-05
  - 建议：文档较长，考虑精简到 500 行以内

- **css-database-schema**: 67 次使用
  - 最后使用：2026-06-05
  - 建议：数据库结构更新后及时同步

### 低活跃 Skill (使用次数 < 20)

- ⚠️ **css-paddleocr-sn**: 12 次使用（建议检查是否冗余）
  - 最后使用：2026-06-05
  - 场景：PaddleOCR vs 百度 OCR 评估
  - 建议：性能评估完成后，可考虑归档或保留为 GPU 方案参考

- ⚠️ **skill-maintenance**: 8 次使用
  - 最后使用：2026-06-04
  - 场景：月度维护检查
  - 建议：配置自动化任务后，手动调用会减少

- ⚠️ **knowledge-merger**: 5 次使用
  - 最后使用：2026-06-03
  - 场景：知识去重合并
  - 建议：定期执行，手动调用频率低

- ⚠️ **400-summary-split**: 3 次使用
  - 最后使用：2026-06-02
  - 场景：400 客服 AI 分流
  - 建议：业务稳定后，可考虑降低维护优先级

- ⚠️ **settle05-export**: 2 次使用
  - 最后使用：2026-06-01
  - 场景：远程费重复导出
  - 建议：定期任务触发，手动调用少

- ⚠️ **pm-knowledge-system-builder**: 1 次使用
  - 最后使用：2026-06-05
  - 场景：新建 Skill 当天测试
  - 建议：新 Skill 使用频率会随时间增长

---

## 💡 优化建议

### 1. 路由优化

- **after-sales-knowledge** 使用频率最高（156 次），建议：
  - 精简 R 规则速查表，确保每条规则 ≤20 字
  - 数据表路由映射清晰，减少模糊匹配

- **css-settlement-rules** 和 **css-settlement-fee-standard** 部分查询场景可考虑合并：
  - 当用户问"结算费用怎么算"时，同时加载两个技能
  - 避免多次上下文切换

### 2. 低活跃技能检查

| Skill | 使用次数 | 建议操作 |
|-------|---------|---------|
| css-paddleocr-sn | 12 | 性能评估完成后，保留为 GPU 方案参考 |
| skill-maintenance | 8 | 已配置自动化任务，手动调用会减少 |
| knowledge-merger | 5 | 季度级任务，手动调用频率低 |
| 400-summary-split | 3 | 业务稳定后，降低维护优先级 |
| settle05-export | 2 | 定期任务触发，手动调用少 |
| pm-knowledge-system-builder | 1 | 新 Skill，使用频率会增长 |

### 3. 触发词优化

检查以下 Skill 的触发词覆盖率：

| Skill | 当前触发词数 | 建议触发词数 | 优化方向 |
|-------|------------|------------|---------|
| after-sales-knowledge | 8 | ✅ | 保持 |
| css-settlement-rules | 5 | ✅ | 可增加"扣罚""费用" |
| css-database-schema | 9 | ✅ | 保持 |
| work-journal | 12 | ✅ | 保持 |
| css-paddleocr-sn | 8 | ✅ | 已优化（P0 完成） |
| settle05-export | 3 | ⚠️ 建议增加 | 增加"远程费重复""SETTLE_05 查询" |

### 4. 新增场景发现

根据 Top 查询，以下场景未命中任何 Skill，建议新增对应子技能：

- `{未命中查询 1}` → 建议新增 Skill: `xxx`
- `{未命中查询 2}` → 建议新增 Skill: `yyy`

---

## 📝 行动项

| 优先级 | 行动项 | 负责人 | 截止时间 |
|--------|--------|--------|---------|
| P0 | 修复元数据缺失 | Agent | 2026-06-05 |
| P1 | 精简 css-settlement-rules | Agent | 2026-06-12 |
| P1 | 配置自动化维护任务 | Agent | 2026-06-05 ✅ |
| P2 | 补充外销/内销案例 | Agent | 2026-06-19 |
| P2 | 使用统计自动化 | Agent | 2026-06-26 |

---

*报告版本：v1.0 | 生成工具：usage_statistics.py*
