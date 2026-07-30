# CSS Repo 路径映射 — 2026-07-22 构建完毕

| Repo | 类型 | 源码路径 | CRG 图 | 节点 | 边 | 图大小 |
|------|------|---------|--------|------|-----|-------|
| css-cloud-api | Java Spring Boot | `C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-cloud-api` | ✅ | 44,299 | 464,579 | 1.1 GB |
| css-web | Vue 管理后台 | `C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-web` | ✅ | 13,782 | 87,585 | 124 MB |
| css-service-hall | UniApp 小程序 | `C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-service-hall` | ✅ | 866 | 3,087 | 5.6 MB |
| css-app | UniApp 万和匠 APP | `C:/Users/209548/WorkBuddy/2026-06-29-14-01-22/css-repos/css-app` | ✅ | 5,438 | 26,306 | 42 MB |

## CRG 环境

- VENV: `C:/Users/209548/.workbuddy/binaries/python/envs/default/Scripts/python.exe`
- 模块: `code_review_graph`
- Graph 目录: `<repo>/.code-review-graph/graph.db`

## 功能支持矩阵

| Repo | detect-changes（门禁） | impact（爆炸半径） | update（增量） |
|------|----------------------|-------------------|---------------|
| css-cloud-api | ✅（有 git） | ✅ | ✅ |
| css-web | ✅（有 git） | ✅（Vue 解析有限） | ✅ |
| css-service-hall | ✅（有 git） | ✅（UniApp 解析有限） | ✅ |
| css-app | ✅（有 git） | ✅（UniApp 解析有限） | ✅ |

注：Vue/UniApp 的 impact 因 SFC 结构松散，爆炸半径结果可能较少。
