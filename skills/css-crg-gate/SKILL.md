---
name: css-crg-gate
description: CSS 售后系统 CRG 代码审查门禁。包装 code-review-graph 的变更风险分析、爆炸半径、增量更新功能，作为 graphify 的增值门禁工具。
version: 1.0.0
agent_created: true
trigger_words:
- 门禁
- 审改动
- 审PR
- CRG 分析
- 爆炸半径
- 风险评分
- 测试缺口
- 代码审查
- 代码巡检
- 变更影响
- 代码风险评估
- 代码门禁
update_date: '2026-07-22'
data_source: code-review-graph v2.3.7 on CSS 4 repos
---

# CSS CRG 代码审查门禁

## 概述

本 Skill 将 CRG（code-review-graph）的三大功能包装为对话中可直接调用的命令：

| 命令 | 功能 | 依赖 |
|------|------|------|
| `门禁` / `审改动` | 变更风险分析：风险分 + 测试缺口 + Token 节省 | 仓库需有 git + 已建 CRG 图 |
| `爆炸半径 <类名/路径>` | 指定改动波及分析：N 跳内节点/文件数 | 已建 CRG 图 |
| `爆炸半径 <类名/路径> N跳` | 指定深度爆炸半径 | 已建 CRG 图 |
| `刷新图 [repo名]` | 增量更新图谱（git 改动的文件并入） | 仓库需有 git + 已建 CRG 图 |
| `CRG 状态` | 查看所有 repo 的 CRG 图构建状态 | — |

## 触发方式

### 对话触发
用户说任何含上述触发词的句子时加载本 Skill：

```
用户: "帮我看下这个改动的门禁"
→ 加载本 Skill → 自动对当前上下文关联的 repo 跑 detect-changes --brief

用户: "爆炸半径 OrderFuWuDanService 2跳"
→ 加载本 Skill → 自动解析类名→文件路径→跑 impact

用户: "刷新 css-web 的图"
→ 跑 code-review-graph update（先 git add 当前改动，再 update）
```

### 自动路由（当前 Skill 在 vs detect-changes 直接命令）

| 场景 | 推荐方式 |
|------|---------|
| 快速看一眼风险 | 直接说出 `门禁` |
| 分析特定文件的波及范围 | `爆炸半径 <路径/类名>` |
| 已有一段对话上下文 | 直接说相关操作，Skill 自动选用 |
| 批量/自动化场景 | 参考下方 CLI 命令脚本 |

## 使用方法

### 命令 1：门禁 / 审改动

对仓库跑 `detect-changes --brief`，输出变更影响面板：
- 改了哪些文件和函数/类
- 是否有测试覆盖
- 整体风险评分（0~1）
- Token Savings 对比

**支持条件**：仓库必须有 git 提交历史（用于计算 diff）。

目前 css-cloud-api 支持，其余 3 个需初始化 git 基线后才可用。

### 命令 2：爆炸半径

对指定文件或类名跑 `impact`，输出 N 跳内波及范围：

```
"爆炸半径 SettlementCaiWuJieSuanService 3跳"
→ 解析 SettlementCaiWuJieSuanService 的文件路径
→ 跑 impact --files <路径> --depth 3
→ 输出波及节点数 + 文件数 + 具体列表
```

类名会自动：
1. 在 4 个 repo 的 `.code-review-graph/graph.db` 的 `nodes` 表中按 `name` 搜索
2. 匹配到文件路径后执行
3. 必配到唯一路径（通常一个类只在 1 个文件中定义）

### 命令 3：刷新图

对指定 repo 跑增量更新。先执行 `git add` 将当前改动提交到 git 暂存区（`detect-changes` 依赖 git diff），然后跑 `code-review-graph update`。

```
"刷新图" → 更新当前 repo
"刷新图 css-web" → 更新 css-web
```

### 命令 4：CRG 状态

遍历 4 个 repo 的 `.code-review-graph` 目录，输出各 repo 的 CRG 图构建状态（节点数/边数/时间）。

## 实现逻辑

本 Skill 的 wrapper 脚本在 `scripts/` 目录：

| 脚本 | 功能 |
|------|------|
| `run-gate.py` | detect-changes 入口：遍历有 git+图 的 repo → 汇总面板 |
| `run-impact.py` | impact 入口：类名→文件路径解析 → impact 命令执行 |
| `run-update.py` | update 入口：git add → code-review-graph update |
| `status.py` | 遍历 repo 输出图构建状态 |

路径规则：
- 所有路径读 `references/repo-paths.md`
- VENV 路径硬编码：`C:/Users/209548/.workbuddy/binaries/python/envs/default/Scripts/python.exe`
- CRG 模块：`code_review_graph`

## 限制

- `detect-changes` 依赖 git 仓库。css-cloud-api 有 git；其余 3 个无 git → 需初始化 `git init && git add . && git commit -m "baseline"` 后才支持
- `impact` 不依赖 git，所有有图的 repo 都可使用
- 如果 CRG 图被修改过但未 `update`，分析可能不包含最新改动（只读模式）
