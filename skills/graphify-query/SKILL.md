---
name: graphify-query
description: CSS 售后系统代码知识图谱查询 Skill。基于 4 个核心仓库（css-cloud-api/css-web/css-service-hall/css-app）的合并图谱，支持自然语言查询代码关系、调用链、最短路径等。
agent_created: true
version: 1.0.0
trigger_words:
- 代码图谱
- graphify
- 知识图谱
- 代码关系
- 调用链
- 代码路径
- 最短路径
- god node
- 社区
- 代码架构
- 模块关系
- 代码查询
update_date: '2026-07-28'
last_verified: '2026-07-28'
data_source: css 4 repos merged graph | code synced 2026-07-28 | codebase-memory reindexed
---

# Graphify 代码图谱查询 Skill

## 概述

本 Skill 提供对 CSS 售后系统 4 个代码仓库的**统一代码知识图谱**的查询能力。图谱由 Graphify 自动生成，基于 tree-sitter AST 解析，零 API 调用成本。

### 图谱规模

| 指标 | 数值 |
|------|------|
| 总节点数 | 108,640 |
| 总关系数 | 318,982 |
| 社区数 | 参见 GRAPH_REPORT.md |
| 覆盖仓库 | css-cloud-api (Java), css-web (Vue), css-service-hall (UniApp), css-app (UniApp) |
| 数据路径 | `{workspace}/graphify-out/merged/graph.json` |

## 触发条件

当用户提问涉及以下场景时，应加载本 Skill：

### 核心触发词
- 询问代码关系：`"A 类调用了哪些 B 类"`、`"结算流程从入口到数据库的调用链"`
- 寻址代码路径：`"找工单结算相关的所有类"`、`"OrderFuWuDanService 的调用者有哪些"`
- 架构理解：`"售后系统的代码架构"`、`"核心模块有哪些"`
- 代码路径：`"从 Vue 页面到后端 Controller 的完整路径"`
- 依赖分析：`"哪些类依赖于 SettlementService"`
- 关键词含：代码关系、调用链、代码路径、模块依赖、代码架构、graphify

## 使用方法

### 方式一：通过 MCP 服务器（推荐，实时查询）

MCP 服务器已配置为 WorkBuddy 连接器，提供 10 个工具：

| 工具 | 用途 |
|------|------|
| `query_graph` | 自然语言查询图谱（问关系、查节点） |
| `get_node` | 获取单个节点的详细信息 |
| `get_neighbors` | 获取节点的邻居（相邻节点和关系） |
| `shortest_path` | 查找两个节点间的最短路径 |
| `get_community` | 查看某个社区的所有节点 |
| `god_nodes` | 查看连接最多的核心节点 |
| `graph_stats` | 查看图谱整体统计信息 |
| `list_prs` | 列出 PR 影响范围（需集成 GitHub） |
| `get_pr_impact` | 查看 PR 影响分析 |
| `triage_prs` | PR 优先级排序 |

**示例**：
```
User: "工单流转涉及哪些后端类?"
→ 触发 query_graph，自动返回 OrderFuWuDanService, OrderActiveService 等节点及关系路径

User: "结算模块的核心类有哪些？"
→ 触发 query_graph，返回 SettlementCaiWuJieSuanService 等节点

User: "A 到 B 的代码调用路径"
→ 触发 shortest_path，返回 A→B 的最多 2 跳路径
```

### 方式二：通过 CLI 命令

```bash
# 激活虚拟环境
cd {workspace}
source .venv/Scripts/activate

# 自然语言查询
graphify query "工单结算流程" --graph graphify-out/merged/graph.json

# 两个节点间最短路径
graphify path "OrderFuWuDanService" "SettlementCaiWuJieSuanService" --graph graphify-out/merged/graph.json

# 单节点解释
graphify explain "OrderActiveService" --graph graphify-out/merged/graph.json

# 受影响节点（逆向遍历）
graphify affected "SettlementKouFaDanService" --graph graphify-out/merged/graph.json --depth 3

# 查看 God Nodes
graphify query "God Nodes" --graph graphify-out/merged/graph.json --budget 3000

# 图谱统计
graphify query "统计信息" --graph graphify-out/merged/graph.json --budget 1000
```

### 方式三：直接查询单个仓库图谱

如果问题只涉及特定仓库（如只问 Java 后端），可用独立的子图：

```bash
graphify query "结算规则" --graph graphify-out/css-cloud-api/graph.json
```

## MCP 服务器管理

MCP 服务器在 WorkBuddy 连接器面板中已注册为 `graphify-code-graph`。

### MCP 说明（自动可用）
- MCP 连接器一旦启用，**无需加载本 Skill** 即可在对话中自动调用图谱查询工具
- 本 Skill 提供 **CLI 命令参考** 和 **查询示例**，供需要手动查询时使用
- 如果用户的问题是"XX的代码在哪""XX和XX的调用关系"，MCP 的 `query_graph` 工具会优先响应

### 启动命令
```bash
python -m graphify.serve {workspace}/graphify-out/merged/graph.json --transport stdio
```

### 与 css-code-map 的分工
| 维度 | css-code-map | graphify-query |
|------|-------------|----------------|
| 定位 | 业务领域 → 代码路径的精确映射 | 代码关系 → 调用链的拓扑查询 |
| 输出 | "结算功能在 SettlementCaiWuJieSuanService" | "SettlementCaiWuJieSuanService calls → SettlementKouFaDanService" |
| 方式 | 手工维护的精确映射表 | 自动生成的 AST 知识图谱 |
| 典型问题 | "工单模块在哪个类" | "工单和结算之间的调用链" |
| **使用时机** | 先问 css-code-map 确定位置 | 再用 graphify-query 查关系路径 |

### 首次启用
1. 确保已安装 MCP 依赖：`pip install "graphifyy[mcp]"`
2. 打开 WorkBuddy 连接器管理页面 → 右上角自定义连接器入口
3. 找到 `graphify-code-graph` → 点击 **Trust** 启用

## 相关文件

| 文件 | 路径 | 说明 |
|------|------|------|
| 合并图谱 | `{workspace}/graphify-out/merged/graph.json` | 统一图谱数据 |
| 图谱报告 | `{workspace}/graphify-out/merged/GRAPH_REPORT.md` | 社区检测报告 |
| 独立子图 | `{workspace}/graphify-out/css-cloud-api/graph.json` | Java 后端 |
| 独立子图 | `{workspace}/graphify-out/css-web/graph.json` | Vue 管理后台 |
| 独立子图 | `{workspace}/graphify-out/css-app/graph.json` | 万和匠 APP |
| 独立子图 | `{workspace}/graphify-out/css-service-hall/graph.json` | 服务小程序 |
| POC 报告 | `{workspace}/graphify-poc-report.html` | 完整评估报告 |

## 查询示例

### 业务场景查询

```
Q: "工单模块的入口 Controller 有哪些？"
→ graphify query "order controller" --graph graphify-out/merged/graph.json

Q: "结算扣罚功能的代码实现路径"
→ graphify query "SettlementKouFa" --graph graphify-out/merged/graph.json

Q: "配件申请从 Vue 前端到后端的完整调用链"
→ graphify query "配件申请 前端 后端 调用链" --graph graphify-out/merged/graph.json

Q: "哪些 Service 类直接操作数据库？"
→ graphify query "Service Mapper" --graph graphify-out/merged/graph.json
```

### 架构分析查询

```
Q: "整个系统最核心的类有哪些？"
→ graphify query "god nodes" --graph graphify-out/merged/graph.json --budget 3000

Q: "结算模块和工单模块之间有哪些公共类？"
→ graphify query "结算 工单 公共" --graph graphify-out/merged/graph.json
```

## 更新与维护

### 增量更新（代码变更后）
```bash
cd {workspace}
source .venv/Scripts/activate
graphify update {css-repo-path} --no-cluster
# 然后重新合并
```

### 完全重建
```bash
cd {workspace}
source .venv/Scripts/activate
graphify extract {css-repo-path} --code-only
graphify cluster-only {css-repo-path} --no-label --no-viz
```

### 关联 Skill
- `css-code-map`：提供业务语义映射（"结算"→ SettlementCaiWuJieSuanService），与本 Skill 互补
- `css-database-schema`：数据库表结构参考
