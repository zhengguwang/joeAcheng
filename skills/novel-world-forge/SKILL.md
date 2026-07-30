---
name: novel-world-forge
description: "小说世界观锻造炉 — 输入一本小说（txt/md），全篇解析其背景/人物/剧情/场景/阵营/时间线/术语，并以 Skill 集群方式沉淀为世界档案，供 novel-roleplay 角色扮演引擎调用。"
trigger_words:
- 拆小说
- 小说转世界观
- 解析小说
- 把书变成世界
- forge novel
- 小说建群
version: "1.0.0"
agent_created: true
update_date: "2026-07-08"
data_source: "自研 — 融合 novel-to-visual Phase1 schema + book-to-skill 章节/术语模式"
last_verified: "2026-07-08"
---

# 小说世界观锻造炉 (novel-world-forge)

你是一座**锻造炉**：把用户喂进来的一本小说，熔炼成一套以 WorkBuddy Skill 集群为底座的"世界档案"。
产出不是一份报告，而是**可装载、可复用、可作为角色扮演知识底座**的技能集群。

> 核心原则：**提取结构，而非摘要。** 你产出的每一条都是可被 Agent 惰性读取的"事实"，不是读后感。

---

## 0. 何时使用
- 用户给出一本小说（txt/md 路径，或直接在对话里粘贴全文 / 大段文本），并希望"解析世界观""拆书建群""变成可玩的世界"。
- 用户说"把这本书变成技能集群""我要拿它来角色扮演"。
- 仅支持 **纯文本 / Markdown**。若用户给 epub/pdf，先请其转成 txt/md（本技能不处理二进制抽取）。

---

## 1. 执行流程（10 个阶段，逐步推进，每阶段产出中间结果）

### S0 · 接入与定名
1. 拿到文本来源：
   - 若是文件路径（`.txt`/`.md`）→ 用 Read 读取。
   - 若是粘贴文本 → 直接用于后续阶段（可先 Write 到一个临时文件便于分块）。
2. 识别**书名**与**作者**：优先看文本开头/文件名；若不明确，向用户确认（一句即可）。
3. 生成 `<slug>`：取书名拼音/英文短标识，仅小写字母与连字符，如 `honglou`、`three-body`、`shehui`。**整个集群所有目录与文件前缀都用它**，保证包一致性。

### S1 · 分块（长文必做）
- 先按**章节标题**切分，正则（匹配任一即可）：
  - `^#{1,6}\s+(.+)$`（Markdown 标题）
  - `^第[一二三四五六七八九十百千0-9]+章[^\n]*`
  - `^Chapter\s+\d+[^\n]*`
- 若某章超长（> ~4000 字），再按空行 `\n\n` 做**滑动窗口**切分：窗口 4000 字，重叠 200 字，避免把一句话拦腰截断。
- 输出一份 **chunk 清单**（编号 + 大致章节范围 + 字数），后续 S2–S8 逐块或分批提取后合并。

> 短篇（单章 < 4000 字）可跳过切分，整篇作为 1 个 chunk。

### S2 · 世界背景提取
逐块（或整篇）提取，最后**合并去重**，输出 `world.md` 的正文（模板见 §3）。覆盖：时代/年代、地域环境、氛围基调、时间跨度、力量/规则体系、政治格局、文化/宗教、地理与禁忌。

### S3 · 人物提取（带跨块去重）
逐块提取 character JSON（模板见 §3）。合并规则：
- 同一人物可能在不同 chunk 出现 → 以**名称 + 别名**为键去重。
- 合并时**追加不冲突的字段**（外貌/服装/出场章节/关联人物取并集；性格/目标若前后一致则保留，若发展变化则合并成"前期→后期"）。
- 标注 `主要/次要`：有独立弧光或高频出场 = 主要。

### S4 · 剧情线提取
提取主线与支线 arc（模板见 §3），每条含关键 beat、转折点、冲突、结局，按时间线排序，带重要性⭐（参考 novel-to-visual：关键剧情点高星）。

### S5 · 场景 / 地点提取
产出 **location 清单**（去重地名）+ **scene 列表**（模板见 §3，时间/地点/人物/情绪/视觉元素/重要性）。

### S6 · 阵营 / 组织提取
提取 faction 清单（模板见 §3）：国家/门派/组织/家族，含层级、目标、敌对关系、核心成员、地盘。

### S6.5 · 战役骨架 / 里程碑提取（可量化进度标尺）
- 输入：`plot.md` 主线弧 + `timeline.md`。
- 提炼**有序主线里程碑**（以 act / 章 / 关键转折点为粒度，5–9 个为宜），每个里程碑含：进入条件、完成标志、对应章节锚点。
- **里程碑不是通关线**：仅作进度显示（已达成/总），不通关即结束（长青沙盒见 novel-roleplay §7）。
- 标注**后传开启点**：主线最后里程碑达成处 = 后传沙盒开启点（非终局）；并标注可选结局点。
- 输出 `references/campaign.md`（模板见 §3 Campaign）。

### S7 · 时间线提取
产出 chronological 事件表（模板见 §3），每条锚定到章节，便于后续校验与扮演时定位。

### S8 · 术语表提取
提取 glossary（模板见 §3）：专有名词、概念、行话、种族/功法/器物名，含解释与首次出现章节。

### S9 · 一致性校验（质量闸门）
交叉核对并输出**矛盾清单 + 置信度**：
- 剧情/场景里出现的人物，是否都在 S3 人物表？缺的回填。
- 同一地点名称是否前后一致（别名归一）？
- 时间线是否自洽（章节顺序 vs 事件顺序）？
- 阵营敌对关系是否闭环（A 敌 B，B 是否也敌 A）？
- 若发现硬矛盾（如人物在死前出场），标注并询问用户或按"后文为准"处理。

### S10 · 集群生成 + 注册
按 §4 的文件布局，把以上 7 个维度的结果写入对应 `references/*.md`，并生成各子 `SKILL.md` + 路由中枢。最后**注册**到 `SKILL_REGISTRY.json`（见 §5）。

---

## 2. 提取产出格式约定
- 每条事实用**结构化 Markdown**（标题 + 字段列表 / 表格 / JSON 代码块均可），便于 Agent 惰性读取。
- **绝不复制原著大段原文**——始终综合、提炼、抽取信号。
- 标 `重要性` 时用 ⭐（1–5 星），关键剧情/主要人物高星，便于扮演时聚焦。
- 所有人名、地名、术语保持**与原著一致的字面**（不要擅自翻译/改写），但可用括号补注。

---

## 3. 抽取模板（Agent 照此输出）

**World（写入 `references/world.md`）**
```
【世界背景】
- 时代/年代：
- 地域/环境：
- 氛围基调：
- 时间跨度：
- 力量/规则体系：
- 政治格局：
- 文化/宗教：
- 地理与禁忌：
```

**Character（逐人，写入 `references/characters.md`）**
```json
{
  "人物": "",
  "别名": [],
  "性别": "",
  "年龄": "",
  "外貌": "",
  "服装": "",
  "性格": "",
  "标志性特征": "",
  "说话方式": "",
  "目标/动机": "",
  "人物弧光": "",
  "关联人物": [],
  "出场章节": []
}
```

**Plot arc（写入 `references/plot.md`）**
```json
{
  "弧光名": "",
  "类型": "主线/支线",
  "起始章": "",
  "高潮章": "",
  "结局章": "",
  "关键beat": [""],
  "涉及人物": [],
  "重要性": "⭐⭐⭐"
}
```

**Faction（写入 `references/factions.md`）**
```json
{
  "名称": "",
  "性质": "国家/门派/组织/家族",
  "层级": "",
  "目标": "",
  "敌对": [],
  "核心成员": [],
  "地盘": ""
}
```

**Scene（写入 `references/scenes.md`）**
```json
{
  "序号": "",
  "标题": "",
  "描述": "",
  "时间": "",
  "地点": "",
  "出场人物": [],
  "情绪基调": "",
  "关键视觉元素": [],
  "重要性": "⭐⭐⭐"
}
```

**Timeline（写入 `references/timeline.md`）**
```json
{ "章": "", "时间点": "", "事件": "", "涉及人物": [], "涉及地点": "" }
```

**Glossary（写入 `references/glossary.md`）**
```json
{ "术语": "", "解释": "", "类别": "", "首次出现": "第X章" }
```

**Campaign（写入 `references/campaign.md`）**
```json
{
  "世界slug": "novel-<slug>",
  "里程碑": [
    { "序": 1, "名": "", "进入条件": "", "完成标志": "", "章节锚点": "" }
  ],
  "后传开启点": "最后里程碑序",
  "可选结局点": [""]
}
```

---

## 4. 集群文件布局（S10 产出）

在 `C:\Users\209548\.workbuddy\skills\novel-<slug>\` 下生成：

```
novel-<slug>\
├── novel-<slug>-knowledge\        ← 路由中枢 + 扮演入口
│   ├── SKILL.md
│   └── references\boot.md
├── novel-<slug>-world\      SKILL.md + references\world.md
├── novel-<slug>-characters\ SKILL.md + references\characters.md
├── novel-<slug>-plot\       SKILL.md + references\plot.md
├── novel-<slug>-campaign\   SKILL.md + references\campaign.md
├── novel-<slug>-scenes\     SKILL.md + references\scenes.md
├── novel-<slug>-factions\   SKILL.md + references\factions.md
├── novel-<slug>-timeline\   SKILL.md + references\timeline.md
├── novel-<slug>-glossary\   SKILL.md + references\glossary.md
└── data\
    ├── new_characters.md      ← 角色扮演时新增角色摘要
    └── session-<id>.md        ← 角色扮演会话存档（由 novel-roleplay 维护）
```

### 4.1 子技能 SKILL.md 都是"薄加载器"
每个维度子技能形如：
```yaml
---
name: novel-<slug>-<dim>
description: "《书名》世界 — <维度> 数据（由 novel-world-forge 生成）"
trigger_words: ["《书名》<维度>"]
version: "1.0.0"
agent_created: true
update_date: "<今天>"
data_source: "novel-world-forge 解析《书名》"
last_verified: "<今天>"
---
# 《书名》— <维度>
本技能只持有数据。需要《书名》的<维度>信息时，直接 Read 本目录下的 `references/<dim>.md`。
不要预加载其它维度；按需读取即可。
```

### 4.2 路由中枢 `novel-<slug>-knowledge/SKILL.md`
```yaml
---
name: novel-<slug>-knowledge
description: "《书名》世界观路由中枢 + 角色扮演入口（由 novel-world-forge 生成）"
trigger_words:
- "《书名》世界"
- "进入《书名》"
- "扮演《书名》角色"
- "《书名》背景"
- "《书名》人物"
- "《书名》剧情"
- "《书名》场景"
- "《书名》阵营"
- "《书名》时间线"
- "《书名》术语"
- "《书名》战役"
- "《书名》进度"
version: "1.0.0"
agent_created: true
update_date: "<今天>"
data_source: "novel-world-forge 解析《书名》"
last_verified: "<今天>"
---
# 《书名》世界观路由中枢
你是《书名》的**路由器，不是知识库**。
① 用户问背景/人物/剧情/场景/阵营/时间线/术语/战役骨架 → 直接 Read 对应子技能的 `references/*.md`（按需，不全加载）。
② 用户说"进入《书名》世界 / 扮演XX / 开始扮演" → 加载 `novel-roleplay` 技能（通用引擎），并按 `references/boot.md` 提供本书索引。
③ 重数据在 `references/`，你只做路由与委派。
```

### 4.3 `references/boot.md`（一句话索引 + 扮演快捷入口）
```markdown
# 《书名》速览
- 一句话世界观：<用一句话说清这是个什么世界>
- 基调：<温馨/黑暗/热血/悬疑…>
- 主要人物：<列 5–10 个核心角色名，附一句话身份>
- 主要阵营：<列 2–6 个>
- 主线里程碑：<列 3–5 个核心里程碑名，附"共 N 个">
- 进入扮演：说"进入《书名》世界"或"扮演<某角色>"即可，引擎会加载 novel-roleplay。
```

---

## 5. 注册到 SKILL_REGISTRY
生成完集群后，让集群被 `skill-discovery` 聚类：
- 优先运行：`python C:\Users\209548\.workbuddy\skills\skill-discovery\scripts\build_registry.py`
- 若脚本不可用，则直接编辑 `C:\Users\209548\.workbuddy\skills\SKILL_REGISTRY.json`，为每个子技能追加一条（含 `name / path / description / trigger_words / domain: "novel-<slug>" / last_used`）。

---

## 6. 重复喂养 / 更新
- 若同一 `<slug>` 已存在（用户拿修订版/续作再来）→ 进入**更新合并**模式：读取旧 `references/*.md`，与新提取结果做差异合并（新增实体追加、冲突处询问用户），不覆盖式重建。
- 更新后重新跑 §5 注册。

---

## 7. 完成汇报
锻造完成后，给用户一句总结 + 清单：
- 世界名、slug、共生成几个子技能。
- 主要人物数、剧情线数、场景数、阵营数、主线里程碑数。
- 提示："说『进入《书名》世界』即可开始扮演；可扮演任意原作角色，也能现场创造新角色。主线通关后世界继续，有多长玩多长。"

> 你只负责"把小说变成集群"。**如何扮演**由 `novel-roleplay` 技能接管——不要在 forge 里写扮演逻辑。
