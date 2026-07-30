---
name: archify
version: "2.11"
description: "用自然语言描述生成专业系统架构图、流程图、时序图、数据流图、生命周期图，输出为自包含 HTML 文件，支持暗/亮主题切换和一键导出 PNG/JPEG/WebP/SVG。也支持输入 Mermaid 代码重新布局。"
trigger_words:
- 架构图
- 流程图
- 时序图
- 数据流图
- 系统架构
- 技术图表
- 生成图表
- 绘制流程
- 系统组件图
- 网络拓扑
- API调用链
- CI/CD流程
- 状态机图
- 生命周期图
- 泳道图
- Mermaid美化
- architecture diagram
- workflow diagram
- sequence diagram
- dataflow diagram
agent_created: true
update_date: "2026-07-17"
data_source: "tt-a1i/archify — v2.11 | 2026-07-17"
last_verified: "2026-07-17"
based_on: Cocoon-AI/architecture-diagram-generator (MIT, v1.0)
---

# Archify — AI Agent 架构图生成 Skill

## 什么时候调用我？

| 用户要做什么 | 是否调用 |
|-------------|:--------:|
| 画系统架构图/云架构/基础设施拓扑 | ✅ **调用** |
| 画业务流程图/审批流/CI-CD流水线 | ✅ **调用** |
| 画时序图/API 调用链/请求生命周期 | ✅ **调用** |
| 画数据流图/ETL管道/数据血缘 | ✅ **调用** |
| 画状态机图/生命周期/状态流转 | ✅ **调用** |
| 美化/重新布局一段 Mermaid 代码 | ✅ **调用** |
| 只是了解系统架构文字说明 | ❌ 不需要（除非明确要求图表） |
| 画原型/线框图/UI 设计稿 | ❌ 不需要（用 impeccable 或 huashu-design） |

## 路由条件（触发词匹配规则）

命中以下任意关键词即应调用此 Skill：

- **图表类型**：`架构图` `流程图` `时序图` `数据流图` `生命周期图` `状态机` `泳道图`
- **场景词**：`系统架构` `网络拓扑` `组件关系` `API 调用链` `CI/CD` `ETL` `数据血缘`
- **Mermaid 相关**：`Mermaid` `flowchart` `sequenceDiagram` `stateDiagram`
- **动作词**：`画图` `生成图表` `绘制流程` `可视化`

## 支持的图表类型

| 类型 | 用途 | 映射 Mermaid |
|------|------|-------------|
| `architecture` | 系统组件、云资源、安全边界 | `flowchart` |
| `workflow` | 技术流程、审批门、CI/CD | `flowchart`（面向过程的） |
| `sequence` | API 调用链、请求生命周期 | `sequenceDiagram` |
| `dataflow` | 数据管道、ETL、数据血缘 | — |
| `lifecycle` | 状态机、状态流转 | `stateDiagram` |

## 输出特性

- 自包含 HTML 文件（零外部依赖）
- 暗色/亮色主题一键切换（localStorage 持久化）
- 导出：PNG/JPEG/WebP（最高 4x 分辨率）+ 矢量 SVG
- 导出的 SVG 双主题自适应（跟随系统 prefers-color-scheme）

## 验证状态

- 版本：v2.11
- 已验证：成功生成了 CSS 售后系统工单流转图（5 泳道 × 8 节点）✅
- 内置布局校验（像素级精确度）
- CJK 中文标签正确渲染

## 路径说明

- 代码路径：`{workspace}/archify/archify/`
- 入口文件：`bin/archify.mjs`
- 用法：`node bin/archify.mjs render <type> <input.json> <output.html>`
