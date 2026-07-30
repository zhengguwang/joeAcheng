# Graphify 查询速查手册

## 常用查询

```bash
# 快速查询
graphify query "你的问题" --graph graphify-out/merged/graph.json --budget 3000

# 精确查找两个节点关系
graphify path "节点A" "节点B" --graph graphify-out/merged/graph.json

# 解释某个节点
graphify explain "节点名称" --graph graphify-out/merged/graph.json

# 逆向遍历（查影响范围）
graphify affected "类名" --graph graphify-out/merged/graph.json --depth 3
```

## 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--graph` | graph.json 路径 | graphify-out/graph.json |
| `--budget` | 输出 token 上限 | 2000 |
| `--depth` | 遍历深度（仅 affected） | 2 |
| `--dfs` | 深度优先搜索（替代 BFS） | — |
| `--context` | 显式边过滤条件（可重复） | — |

## 指定图谱路径

```bash
# 合并图
graphify query "..." --graph graphify-out/merged/graph.json

# Java 后端单独
graphify query "..." --graph graphify-out/css-cloud-api/graph.json

# Vue 前端单独
graphify query "..." --graph graphify-out/css-web/graph.json
```

## MCP 工具速查

| 工具 | 用途 | 示例参数 |
|------|------|---------|
| query_graph | 自然语言查询 | `{ "question": "工单结算流程" }` |
| get_node | 获取节点详情 | `{ "label": "OrderFuWuDanService" }` |
| get_neighbors | 获取邻居节点 | `{ "label": "OrderFuWuDanService", "max_distance": 1 }` |
| shortest_path | 最短路径 | `{ "source": "OrderFuWuDanService", "target": "SettlementCaiWuJieSuanService" }` |
| get_community | 社区详情 | `{ "community_id": 0 }` |
| god_nodes | 核心节点 | `{ "top_k": 20 }` |
| graph_stats | 统计信息 | `{}` |
