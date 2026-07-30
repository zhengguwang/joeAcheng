---
name: "cli-anything"
description: "CLI-Anything：让所有软件变成 AI Agent 可直接调用的 CLI 工具。给定软件源码，自动生成生产级 CLI + 配套 SKILL.md，7 阶段全自动化流水线。对应三支柱框架的 CLI 化层。"
trigger_words:
  - "CLI-Anything"
  - "生成 CLI"
  - "软件 CLI 化"
  - "让 Agent 调用"
  - "cli-anything"
  - "系统 CLI 化"
version: "1.0.0"
agent_created: true
update_date: "2026-06-18"
data_source: "自研 CLI-Anything 框架 v1.0"
last_verified: "2026-06-18"
---

# CLI-Anything Skill

将任意软件自动转换为 AI Agent 可直接调用的 CLI 工具。

## 理念

> "Making ALL Software Agent-Native" — 让所有软件原生支持 AI Agent 调用

这与三支柱框架的**第一支柱（系统 CLI 化）**完全对齐。

## 7 阶段自动化流水线

```
Phase 1: 分析（Analyze）    → 扫描源码，映射 GUI 操作与底层 API
Phase 2: 设计（Design）     → 架构命令行分组、状态模型、输出格式
Phase 3: 实现（Implement）  → 基于 Click 框架构建 CLI，内置 REPL + JSON 输出
Phase 4: 测试规划（Plan）   → 生成 TEST.md
Phase 5: 编写测试（Test）   → 实现完整测试套件
Phase 6: 文档更新（Doc）    → 更新 TEST.md + 用户文档
Phase 6.5: SKILL.md 生成   → 自动生成技能描述文件（Agent 可发现）
Phase 7: 发布（Publish）    → pip install 安装到系统 PATH
```

## 使用方式

### 为本地软件生成 CLI
```bash
# 在支持 AI 编码 Agent 中执行
/cli-anything ./path/to/software-source
```

### 为 GitHub 仓库生成 CLI
```bash
/cli-anything https://github.com/owner/repo
```

### 增量扩展 CLI 能力
```bash
# 全量分析能力缺口
/cli-anything:refine ./software-source

# 定向优化
/cli-anything:refine ./software-source "I want more CLIs on batch processing"
```

## 生成的 CLI 特性

| 特性 | 说明 |
|------|------|
| 双模式交互 | REPL（多轮会话）+ 子命令（脚本/流水线）|
| `--json` 输出 | 所有命令支持结构化 JSON 输出，供 Agent 解析 |
| `--help` 自描述 | Agent 可自主发现能力 |
| 统一 REPL 界面 | 品牌化 Banner、命令历史、进度指示器 |
| pip 安装 | `pip install cli-anything-xxx`，Agent 可通过 `which` 发现 |

## 与设计文档的对比

详见项目根目录 `CLI-Anything与三支柱框架对比分析.md`。

**核心启示**：如果你们内部有 proprietary 系统的源码访问权限（如 CSS 售后系统后端），可以参照此思路**自动化生成该系统的 CLI 接口和配套 SKILL.md**，而非手动维护 57 个 Skill。

## 适用场景

| 场景 | 说明 |
|------|------|
| 内部系统 CLI 化 | 为 CSS 售后系统、外销系统等生成 CLI，供 Agent 直接调用 |
| 开源软件接入 | 为 Blender/Inkscape/LibreOffice 等生成 CLI（已完成 18+ 款）|
| Skill 自动生成 | 用 Phase 6.5 自动生成 SKILL.md，减少手动编写工作量 |

## 参考资料

- 原仓库：`https://github.com/HKUDS/CLI-Anything`
- 架构图：`https://github.com/HKUDS/CLI-Anything/raw/main/assets/architecture.png`
- 已支持软件：GIMP/Blender/Inkscape/LibreOffice/OBS Studio/Draw.io 等 18+ 款
- cli-hub：中央 CLI 仓库，Agent 可自主发现和安装所需 CLI



---

------

------

---
