---
name: officecli
version: "1.0.0"
description: "AI 原生 Office 套件 CLI 工具——无需安装 Office，单二进制读写 Word/Excel/PPT。支持模板合并（{{key}} 占位符）、350+ Excel 公式自动求值、HTML 渲染引擎、MCP 服务器集成。适合批量文档生成、结算报告自动化、模板填充等场景。"
trigger_words:
- 生成Word文档
- 生成Excel报表
- 生成PPT演示
- 批量处理Office文档
- 报告自动化
- 模板填充
- Office文档处理
- 结算报告生成
- 创建.docx
- 创建.xlsx
- 创建.pptx
- 文档批量生成
- 数据导出Excel
- 自动生成报告
- 模板合并
- officecli
agent_created: true
update_date: "2026-07-17"
data_source: "iOfficeAI/OfficeCLI — v1.0.136 | 2026-07-17"
last_verified: "2026-07-17"
---

# OfficeCLI — AI 原生 Office 套件 CLI

## 什么时候调用我？

| 用户要做什么 | 是否调用 |
|-------------|:--------:|
| 生成一个 Word 文档 / Excel 报表 / PPT 演示 | ✅ **调用** |
| 批量处理 Office 文件（批量替换、合并、格式调整） | ✅ **调用** |
| 用模板 + JSON 数据批量生成结算单/验收单/合同 | ✅ **调用** |
| 在 CI/CD 流水线中无头生成 Office 文档 | ✅ **调用** |
| 需要解读/分析 Excel 公式或数据透视表 | ✅ **调用** |
| 只是查看/预览一个 Office 文件的内容 | ⚠️ 可调用，但优先用轻量方式 |
| 简单的文本编辑 | ❌ 不需要（用普通文本工具即可） |

## 路由条件（触发词匹配规则）

命中以下任意关键词即应调用此 Skill：

- **文档类型关键词**：`Word 文档`、`Excel 报表`、`PPT`、`演示文稿`、`.docx`、`.xlsx`、`.pptx`
- **操作关键词**：`生成报告`、`导出报表`、`批量填充`、`模板合并`、`文档自动化`、`结算报告`
- **场景关键词**：`结算单`、`验收单`、`对账单`、`合同生成`、`工作报告`、`数据报表`
- **工具名**：`officecli`

## 能力列表

| 能力 | Word (.docx) | Excel (.xlsx) | PPT (.pptx) |
|------|:-----------:|:-------------:|:-----------:|
| 读取 | ✅ | ✅ | ✅ |
| 创建 | ✅ | ✅ | ✅ |
| 修改 | ✅ | ✅ | ✅ |
| 模板合并 ({{key}}) | ✅ | ✅ | ✅ |
| 公式计算 | — | ✅ (350+ 函数) | — |
| 数据透视表 | — | ✅ | — |
| 渲染为 HTML/PNG | ✅ | ✅ | ✅ |

## 验证状态

- 版本：v1.0.136
- 二进制路径：工作区 `officecli-test/officecli-win-x64.exe`（需根据项目设置调整路径）
- 已验证：创建/读取/修改 Excel 和 Word 文件均正常通过 ✅
- MCP 服务器：支持 (`officecli mcp` → 可集成到 WorkBuddy MCP 连接器)

## 文件说明

- 二进制文件 ~31.6 MB，单文件跨平台（Windows/macOS/Linux）
- 无需安装 .NET 或 Office
- 可在 Docker 容器中无头运行
