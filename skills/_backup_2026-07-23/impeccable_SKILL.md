---
name: impeccable
version: 1.0.0
description: 'Create distinctive, production-grade frontend interfaces with high design quality.'
agent_created: false
update_date: "2026-07-03"
data_source: "Marketplace impeccable skill | 2026-07-03"
last_verified: "2026-07-03"

  - polish, finishing touches, pre-launch QA, 打磨, 最终检查

  '
trigger_words:
- UI设计
- 前端设计
- 界面设计
- 网页设计
- landing page
- dashboard
- React组件
- 动画动效
- 微交互
- 响应式布局
- 性能优化
- UX文案
display_name: impeccable
display_name_en: impeccable
version: 1.0.0
agent_created: true
update_date: '2026-07-16'
data_source: skill_2053082862415904768 | 2026-07-16
hallmark_merged: true
hallmark_gates_imported: 58
---

## 反模式检测体系（Hallmark 58 Gates 集成）

本 skill 集成了 Hallmark v1.1.0 的 58 道反模式检测门，体系化地消除 AI 痕迹。

### 快速导航

| 文件 | 用途 |
|------|------|
| `references/anti-patterns-gates.md` | 58 道门完整参考（含严重级别 + CSS 检测点） |
| `references/check.md` | Pre-emit 六轴前置自评清单（写代码前执行） |
| `references/audit.md` | 技术审计（按 Gate 优先级扫描） |
| `references/critique.md` | 设计评审（AI Slop 检测整合 Gate 分类） |

### 工作流

**写任何 HTML/CSS 代码前的强制流程**:
1. 运行 `references/check.md` 六轴自评 — **任一轴 < 3 分 → 重新设计方向**
2. 通过后开始编码
3. 完成设计后运行 `references/anti-patterns-gates.md` 自检
4. 需要深度审计时运行 `/audit`（整合门分类）
5. 需要设计评审时运行 `/critique`（AI Slop 检测精准定位）

