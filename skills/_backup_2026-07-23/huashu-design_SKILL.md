---
name: huashu-design
description: 高保真设计原型生成 Skill。支持 HTML 原型/幻灯片/动画/MP4 导出，内置 20 条设计哲学 + 5 维评审体系。与 impeccable（代码级前端规范）和 taste-skill（设计品质规则）互补——huashu 偏设计稿原型、impeccable 偏代码执行、taste-skill 偏品质约束。
trigger_words:
- 做设计
- 交互原型
- 设计稿
- 高保真
- PPT 设计
- 动画演示
- 5 维评审
- 设计评审
- 反 AI slop
version: 1.0.0
agent_created: true
update_date: '2026-06-30'
data_source: 自研画术设计系统 v1.0
last_verified: '2026-06-18'
---

# 画述设计（huashu-design）

高保真设计原型生成 Skill，内置 20 条设计哲学和 5 维评审体系。

## 核心能力

| 能力 | 说明 |
|------|------|
| HTML 原型生成 | 生成可交互的高保真 HTML 设计原型 |
| 幻灯片生成 | 生成演讲用 PPT（HTML 格式，可导出 MP4）|
| 动画制作 | 60 秒动画，支持导出 MP4 和 GIF |
| 5 维评审 | 对设计稿做哲学一致性/视觉层级/细节执行/功能性/创新性评审 |

## 设计哲学（20 条核心）

> 完整内容见 `references/design-philosophies.md`

关键原则（反 AI Slop）：
- 禁止使用紫渐变、emoji 图标、圆角+左侧边框强调
- 禁止 SVG 画人脸、Inter 字体做展示用字体
- 强制使用 `text-wrap: pretty` + CSS Grid + 精心选择衬线展示字体 + oklch 色彩空间

## 5 维评审体系

| 维度 | 评分 | 输出 |
|-------|------|------|
| 哲学一致性 | 0-10 | 雷达图 |
| 视觉层级 | 0-10 | Keep / Fix / Quick Wins |
| 细节执行 | 0-10 | 可操作修复清单 |
| 功能性 | 0-10 | — |
| 创新性 | 0-10 | — |

## 使用方式

### 生成设计原型
```
用户：做一份 AI 心理学的演讲 PPT，推荐 3 个风格方向让我选
```

### 5 维评审
```
用户：帮我对这个设计做一个 5 维度评审
```

## 与 impeccable 的关系

| 对比项 | impeccable | huashu-design |
|---------|-------------|----------------|
| 定位 | 生产级前端界面设计 | 高保真设计原型生成 |
| 输出 | 可直接交付的 HTML | 设计稿（需进一步开发） |
| 评审体系 | critique.md（AI Slop 检测） | 5 维评审（设计质量） |
| 适用场景 | 正式产品/宣讲材料 | 设计探索/原型/演示 |

**建议**：正式交付物用 impeccable，设计探索阶段用 huashu-design。

## 参考资料

- `references/design-philosophies.md` — 20 条设计哲学完整版
- `references/critique-guide.md` — 5 维评审评分细则
- `references/style-library.md` — 40 种 HTML 原生风格库



---

------

------

## For AI Agents

1. **TODO**: Add key rules for AI agents using this skill
2.