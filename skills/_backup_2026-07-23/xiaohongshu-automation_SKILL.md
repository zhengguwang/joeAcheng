---
name: xiaohongshu-automation
description: '小红书内容自动生成 + 上传工作流。每天/每周自动生成图文笔记草稿，
  保存到本地目录。支持浏览器自动上传（需用户扫码登录）。

  触发词：小红书、发笔记、内容创作、自媒体、图文、涨粉、内容规划'
trigger_words:
- 小红书
- 内容创作
- 自媒体
- 发笔记
- 复盘
- 数据抓取
- 爬数据
display_name: 小红书内容自动化
display_name_en: Xiaohongshu Content Automation
version: 2.1.0
agent_created: true
update_date: '2026-07-03'
change_log:
  - '2026-07-03 v2.1.0: 新增 Step 0 强制检查 — 生成内容前必须先查 Obsidian 协作档案，确认协作事项真实经验，禁止虚构内容'
  - '2026-07-03 v2.0.0: 数据复盘工作流全面升级 — 新增 Chrome CDP 自动抓取模式（硬性规则）、登录态持久化、3天复盘周期、分析维度体系化、保存数据快照+复盘报告双文件'
  - '2026-07-02 v1.1.0: 新增3个固定标签策略、置顶评论互动采集闭环、2-3篇/周频率要求、
    数据支撑强制要求、更新数据复盘工作流为浏览器自动抓取+人工补充双模式'
---

# 小红书内容自动化 Skill

生成高质量的小红书图文笔记，自动输出到本地目录，可选上传到小红书。

## 账号人设

**昵称**：小澄的AI笔记（备选：AI打工指南）
**一句话定位**：在制造业做IT的 AI 实战派，分享知识管理和效率提升的真实经验
**简介**：
- 🏭 制造业IT人 | AI实战派
- 📝 分享 AI 提效和知识管理
- 🧠 拒绝纸上谈兵，只讲真实经验

**写作人设**：
- 身份：一线IT从业者，不是AI知识博主
- 语气：真实、务实、有温度，像一个靠谱的同事在分享经验
- 禁忌：不装逼、不贩卖焦虑、不模仿"AI赚钱"的浮躁风
- 差异化：强调"在制造业做IT"的背景，区别于互联网圈AI博主

## 输出结构

所有生成的内容保存到 `{workspace}/xiaohongshu-output/`：

```
xiaohongshu-output/
├── drafts/              ← 待发布的草稿（按日期分组）
│   └── YYYY-MM-DD/
│       ├── post.md      ← 文案（标题+正文+标签）
│       └── image-*.jpg  ← 配图（由 ImageGen 生成）
├── published/           ← 已发布的（手动移入）
└── topics.md            ← 选题库
```

## 内容生成规则

### 发布频率
- 保持 2-3 篇/周的稳定输出
- 如果某周因故较少，次周补回
- 宁可少发也不要发没有真实数据的凑数内容

### 标签策略：3个固定标签
每篇笔记的标签中，**必须包含以下3个固定标签**（建立用户认知锚点）：
- `#制造业IT` — 差异化定位，区别于互联网AI博主
- `#AI实战` — 定义内容属性，不说空话
- `#小澄笔记` — 个人品牌标签，搜索聚合

在此基础上再加 2-3 个本篇相关的精准标签（如 #AI智能体 #售后服务 #知识管理 等），总标签数 5-6 个。

### 数据支撑强制要求
每一篇内容**必须包含至少一组真实数据**：
- 数字（如"240条需求"、"30个AI Agent"、"4182个产品型号"）
- 时间跨度（如"跑了一个季度"、"花了两个月"）
- 成本/收益对比（如"内部1200/人天 vs 供应商2000/人天"）
- 禁止使用"很多"、"大量"、"非常"等模糊修饰词替代具体数字

### 置顶评论 → 问题采集闭环
置顶评论不仅要引导互动，还要充当需求采集入口：

**标准结尾句式**（每篇选用一个）：
- 「你在XX方面遇到过什么坑？评论区聊聊 👇」
- 「你工作中最想用AI帮你干的事是什么？」
- 「上面说的XX问题你有同感吗？说说你的经历」

**每次内容生成时，在 post.md 末尾追加一个空白区块：**

```
## 粉丝高频问题采集
- Q1：
- Q2：
- Q3：
```

发布后，Boss 在评论区看到有价值的提问，填入此处。
每次生成新内容前，先检查此文件——粉丝问得最多的方向 = 下一篇选题 + 未来付费产品方向。

### 热点对齐要求（重要）

生成内容前，必须用 WebSearch 搜索当前 AI 圈热门话题（搜索词："2026年AI热点 最新趋势"），确认生成的主题能跟至少一个热点挂钩。

当前（2026年7月）的核心热点：
1. **AI Agent / 数字员工** — 从助手变干将，自主干活（🔥🔥🔥）
2. **国内大模型反超** — 国产模型调用量超美国（🔥🔥🔥）
3. **AI务实赚钱** — 行业从"烧钱"变"赚钱"（🔥🔥）
4. **多智能体协同** — MCP/A2A 协议标准化（🔥🔥）
5. **AI全民普惠** — 普通人参与AI创业（🔥）
6. **具身智能量产** — 人形机器人落地（🔥）

选主题原则：优先选择 🔥🔥 以上的热点，热点+自身的真实经验才能出爆款。

### 实战经验要求（重要）

每一篇内容都必须包含**Boss的实际经验**，不能写网上一搜一大把的通用知识。具体可用的真实素材：
- 30+ WorkBuddy Skill 的搭建经验（工单处理、结算审核、配件管理等售后业务场景）
- 企业级AI工作流设计思路（业务理解→流程拆解→AI落地的完整方法）
- CSS 售后系统 / 外销 OMS 的企业系统认知（知道企业系统怎么运作的）
- 制造业IT视角（区别于互联网AI博主的核心差异化）
- 日常用AI干活的真实场景和具体案例

### 🔍 素材来源强制规则 — 先查 Obsidian 协作档案

每次生成内容前，必须先查询 Obsidian 协作档案：

1. 用 `notesmd-cli search-content "关键词"` 搜索对应协作事项
2. 找到匹配的记录 → 以记录中的真实任务/产出物/经验为素材
3. 没有匹配 → 浏览近期记录列表，看看 BOSS 最近干了什么实际工作
4. **禁止**凭空编造场景和数据 — 如果找不到真实素材，宁可换选题

可用命令：
```bash
~/.workbuddy/bin/notesmd-cli.exe search-content "关键词"
~/.workbuddy/bin/notesmd-cli.exe list "小澄协作/记录"
```

### 文案风格

1. **标题**：抓眼球，带数字/冲突/疑问/场景感
   - 好：✗「AI知识管理入门」→ ✓「花了3个月搭好知识库，我后悔没早点做」
   - 好：✗「如何用Obsidian」→ ✓「我的第二大脑养成记｜Obsidian使用1年复盘」
   - 字数：15-25字最佳

2. **正文**：口语化、有温度、有具体场景
   - 用"我"第一人称
   - 配场景描述（"上周有个同事问我…"）
   - 有干货（具体的方法/步骤/工具）
   - 段落短（每段2-4行，不要大段文字）
   - 适当用 emoji 点缀，不要满屏emoji
   - 控制在 300-800 字

3. **标签**：3-6个，覆盖大词+精准词
   - #AI效率工具 #知识管理 #Obsidian #工作效率 #副业 #数码好物

4. **正文结构模板**：
   ```
   [场景引入 / 痛点描述]
   
   [核心内容 / 方法分享]
   
   [具体步骤 / 工具推荐]
   
   [总结 / 升华 / 互动引导]
   
   #标签1 #标签2 #标签3
   ```

5. **置顶评论**：每篇笔记附一条置顶评论，追加在 post.md 末尾。作用：
   - 补充正文没展开的细节（干货延伸）
   - 引导互动（提问或请读者分享自己的经验）
   - 拉高评论区数据（小红书权重指标）
   
   置顶评论模板参考：
   - **互动引导型**：「你工作中最想用AI帮你干的重复性工作是什么？评论区聊聊👇」
   - **干货补充型**：「补充一下：文中说的XX工具是我的日常组合，有疑问直接问」
   - 前几篇优先用互动引导型，积累评论量
   - 不要在前3篇置顶评论里放任何引流转私域的内容

### 配图风格

1. 每篇配 1-3 张图
2. 风格：简约、干净、偏莫兰迪色系
3. 类型可以是：
   - 文字卡片（提炼核心观点做成卡片图）
   - 截图（工具界面截图 + 文字标注）
   - 流程示意图
4. 尺寸：3:4 竖屏（小红书最佳显示比例）
5. 文字覆盖在图片上时，保持可读性

## 执行流程

当用户说"生成一篇小红书笔记"或自动化触发时：

```
Step 0 (强制): 查 Obsidian 工作档案，确认协作事项
  → notesmd-cli search-content "选题关键词"
  → 如果匹配到已有协作记录 → 以该记录的真实经验为内容核心
  → 如果没有直接匹配 → 浏览近期协作记录找可内容化的方向
  → 禁止凭空虚构内容

Step 1: 从 topics.md 选题库选一个未发布主题（或用户指定）
Step 2: 生成文案（post.md）→ 必须包含3个固定标签+真实数据+置顶评论+问题采集区
Step 3: 调用 ImageGen 生成配图
Step 4: 生成豆包封面图提示词（doubao-prompt.md）
Step 5: 保存到 xiaohongshu-output/drafts/YYYY-MM-DD/
Step 6: 检查 xiaohongshu-output/faq.md 的粉丝高频问题，看是否有相关选题可做
Step 7: 更新 topics.md（标记该主题为"已生成"）
Step 8: 告知用户，并提供上传方式及豆包提示词
Step 9: 可选 — 启动 agent-browser 上传流程
```

## 上传方式

### 方式A：手动上传（推荐，最稳定）
1. 打开 xiaohongshu-output/drafts/ 的今日文件夹
2. 把图片传到手机
3. 打开小红书App → 发布 → 复制文案 → 发布
4. 发布后把文件夹移入 published/

### 方式B：浏览器自动上传（需先登录）
1. 首次使用用 agent-browser 打开 creator.xiaohongshu.com
2. 用短信验证码登录
3. 后续使用可以自动上传已生成的草稿
4. 脚本路径：`scripts/upload.sh`

## 数据复盘闭环

### 完整流程

```
发文 ──→ 数据采集（Chrome CDP 自动抓取） ──→ 
复盘分析 ──→ 优化策略 ──→ 调整选题/标题/标签 → 下一轮发文
```

**数据复盘**每3天 20:00 自动执行（通过独立自动化调度）。
详见参考资料 `references/review-workflow.md`。

### ⚡ Chrome 浏览器配置（硬性规则）

所有浏览器自动化操作必须使用以下配置：

```
Chrome 路径: D:\Program Files\Chrome\App\chrome.exe
远程调试端口: --remote-debugging-port=9222
允许来源: --remote-allow-origins=*
用户数据: --user-data-dir=$env:TEMP\chrome-debug-9222（独立实例，避免冲突）
必要附加: -no-first-run --disable-logging --disable-breakpad --no-report-upload
```

启动命令示例（PowerShell）：
```powershell
$chrome = "D:\Program Files\Chrome\App\chrome.exe"
$tempDir = "$env:TEMP\chrome-debug-9222"
$args = @(
    "--user-data-dir=$tempDir",
    "-no-first-run",
    "--disable-logging",
    "--disable-breakpad",
    "--no-report-upload",
    "--remote-debugging-port=9222",
    "--remote-allow-origins=*",
    "https://creator.xiaohongshu.com/creator/data-center/content"
)
Start-Process -FilePath $chrome -ArgumentList $args
```

> ⚠️ 如果已有 Chrome 实例运行，不加 `--user-data-dir` 会导致新实例无法启动。
> ⚠️ 缺少 `--remote-allow-origins=*` 会导致 CDP WebSocket 连接被 403 拒绝。

### 登录态持久化

首次启动后用户需手动登录（短信验证码），登录后保存 cookies：

```python
# 通过 CDP Network.getAllCookies 获取 cookies
# 保存到 ~/.workbuddy/xiaohongshu-auth/auth-state.json
```

后续恢复方式：
1. 启动 Chrome 后，通过 CDP `Network.setCookies` 注入保存的 cookies
2. 或直接使用相同的 `--user-data-dir`（本地持久化，但 temp 目录可能被清理）

### 数据采集方式

**方式A：Chrome CDP 自动抓取（首选，自动化执行）**

步骤：
1. 启动 Chrome（带 remote debugging 参数），或检测已有实例
2. 通过 CDP WebSocket 连接 `localhost:9222`
3. 点击侧边栏「笔记管理」导航到 note-manager 页面（SPA 跳转）
4. 等待页面加载完成后，从 DOM 提取每篇笔记的数据
5. 数据格式：
   - 笔记标题
   - 发布时间
   - 小眼睛（观看数）
   - 点赞数
   - 收藏数
   - 评论数
   - 涨粉数
6. 同时抓取首页账号概况数据（近7日曝光/观看/互动等）
7. 保存为 `xiaohongshu-output/reviews/YYYY-MM-DD-数据快照.json`

关键 CDP 命令：
```
/ HTTP API: curl http://localhost:9222/json  → 获取页面列表
/ WebSocket: ws://localhost:9222/devtools/page/{pageId}  → CDP 命令通道
/ navigate: Page.navigate → 跳转页面
/ evaluate: Runtime.evaluate → 执行 JS 获取 DOM/text
/ screenshot: Page.captureScreenshot → 截图验证
/ cookies: Network.getAllCookies → 获取 cookies
```

**方式B：用户粘贴（备用，零门槛）**
自动化执行时如果浏览器抓取失败，直接问用户要数据，格式：
```
标题：XXX
小眼睛：XXX
点赞：XXX
收藏：XXX
评论：XXX
涨粉：XXX
```

### 复盘分析维度

1. **基础健康度**
   - 互动率 = (赞+藏+评)/小眼睛 × 100%
   - 标记 < 5% 的笔记（内容不够吸引人）
   - 标记小眼睛 < 500 的笔记（标题/封面有问题）

2. **热点匹配**
   - A级：直接命中热点（AI Agent、数字员工、多智能体等）
   - B级：挂靠热点
   - C级：无关话题

3. **实战密度**
   - 高：含具体数字、实际场景、一手经验
   - 中：有部分经验但偏通用
   - 低：通用知识

4. **最佳公式提取**
   - 表现最好的笔记 → 标题公式、内容结构、标签组合
   - 表现最差的笔记 → 问题诊断

### 复盘产出
每次复盘会产生：
1. 数据快照 `xiaohongshu-output/reviews/YYYY-MM-DD-数据快照.json`
2. 复盘报告 `xiaohongshu-output/reviews/YYYY-MM-DD-复盘.md`
3. topics.md 的更新（高方向追加🔥、低方向标记❌）
4. 直接向用户报告结论和建议

### 复盘周期
- **每3天**：自动化执行，覆盖自上次复盘以来发布的所有笔记
- **每次执行先尝试 CDP 抓取**，失败则降级为问用户要数据
