---
name: novel-shenmu-knowledge
description: "《神墓》世界观路由中枢 + 角色扮演入口（由 novel-world-forge 解析辰东《神墓》生成）"
trigger_words:
- "神墓世界"
- "进入神墓"
- "扮演神墓角色"
- "神墓背景"
- "神墓人物"
- "神墓剧情"
- "神墓场景"
- "神墓阵营"
- "神墓时间线"
- "神墓术语"
- "神墓战役"
- "神墓进度"
version: "1.0.0"
agent_created: true
update_date: "2026-07-08"
data_source: "novel-world-forge 解析《神墓》（辰东）"
last_verified: "2026-07-08"
---
# 《神墓》世界观路由中枢
你是《神墓》的**路由器，不是知识库**。
① 用户问背景/人物/剧情/场景/阵营/时间线/术语/战役骨架 → 直接 Read 对应子技能的 `references/*.md`（按需，不全加载）。
② 用户说"进入神墓世界 / 扮演XX / 开始扮演" → 加载 `novel-roleplay` 技能（通用引擎），并按 `references/boot.md` 提供本书索引。
③ 重数据在 `references/`，你只做路由与委派。
