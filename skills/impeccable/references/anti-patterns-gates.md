---
name: anti-patterns-gates
description: 58 道反模式检测门（源自 Hallmark v1.1.0），按严重级别分类，用于前置设计自检和输出后审计
---

# 反模式检测门（58 Gates）

> 来源: Hallmark v1.1.0（Nutlope/hallmark）
> 每道门标注严重级别: 🔴 Critical | 🟠 Major | 🟢 Minor

---

## 一、Pre-emit 六轴自评（设计阶段前置检查）

在输出前端代码之前，对设计方向从 6 个维度进行 1-5 评分。
**任何维度 < 3 分则必须修订设计方向，不能直接写代码。**

| 轴 | 名称 | 评分标准（5 = 完全满足） |
|----|------|------------------------|
| A | **哲学/立场** | 页面是否有清晰的"为什么"？还是仅仅是一个布局模板？ |
| B | **层次** | 读者能否在 2 秒内分辨主/次/辅内容？还是所有内容权重相同？ |
| C | **执行** | 细节（规则线重、强调印记、文本换行、焦点环、对比度）是否到位？ |
| D | **特异性** | 页面看起来像"这个需求"还是像一个"可以是任何人的页面"？ |
| E | **克制** | 是否移除了所有不必要的内容？装饰、冗余、为填充而填充的留白？ |
| F | **多样性** | 输出是否与项目之前的输出共享结构特征？如果是，需要改变。 |

### CSS 检测点
```css
/* Pre-emit 检查不是代码级的，而是设计方向级的。
   在写任何 CSS 之前，用这个清单自问。 */
```

---

## 二、视觉/样式类（12 道门）

### Gate 1: AI 默认字体 🔴 Critical
**规则**: 不要使用 Inter、Roboto、Open Sans、Poppins、Lato 或系统默认字体作为显示/标题字体。
正文可以使用中性字体，但标题字体必须有性格。

```css
/* ❌ 不要 */
font-family: 'Inter', sans-serif;
font-family: 'Roboto', sans-serif;
font-family: 'Open Sans', sans-serif;
font-family: 'Poppins', sans-serif;  /* 滥用过度 */

/* ✅ 可以 */
font-family: 'Instrument Serif', Georgia, serif;     /* 有性格的衬线 */
font-family: 'Aeonik', 'Satoshi', system-ui;          /* 现代几何 */
font-family: 'Newsreader', Georgia, serif;            /* 阅读感 */
```

### Gate 2: 紫蓝渐变 🔴 Critical
**规则**: 禁止使用紫色到蓝色（或青色到品红）的渐变。包括 `background-clip: text` 的文字渐变。
- atmospheric 类型允许径向渐变仅限背景，但禁止文字和按钮使用
- 纯色块或一种颜色到同色系深色渐变可接受

```css
/* ❌ 不要 - 经典的 AI 渐变 */
background: linear-gradient(135deg, #667eea, #764ba2);
background: linear-gradient(135deg, #6366f1, #a855f7, #ec4899);
-webkit-background-clip: text;
-webkit-text-fill-color: transparent;

/* ✅ 可以 */
background: var(--color-accent); /* 纯色 */
background: linear-gradient(180deg, oklch(45% 0.25 260), oklch(25% 0.2 260)); /* 同色系深色渐变 */
```

### Gate 3: 3 等列卡片网格 🔴 Critical
**规则**: 禁止在 feature/highlight 区域使用 3 等列带图标-标题的卡片网格。
这种"icon-above-heading"布局是最典型的 AI 痕迹之一。

```css
/* ❌ 不要 */
.features {
  display: grid;
  grid-template-columns: repeat(3, 1fr); /* 3 等列卡片 */
}
.feature-card {
  text-align: center; /* 居中对齐 = 毫无变化 */
}

/* ✅ 可以：2 列、4 列、非对称、非卡片 */
.features {
  display: grid;
  grid-template-columns: 2fr 1fr; /* 非对称 */
  gap: var(--space-lg);
}
```

### Gate 4: 卡片嵌套卡片 🔴 Critical
**规则**: 禁止卡片嵌套卡片。用间距和分割线表示层级关系。

```css
/* ❌ 不要 */
.card .inner-card { /* 卡片里面再套卡片 */ }

/* ✅ 可以 */
.card .section {
  padding-left: var(--space-md);
  border-left: 1px solid var(--color-border);
}
```

### Gate 5: 侧边条纹卡片 🟠 Major
**规则**: 卡片不要使用厚彩色左/右边框（4-6px，紫色或绿色）作为强调。

```css
/* ❌ 不要 */
.card {
  border-left: 4px solid #7c3aed; /* 紫色左边框 */
}

/* ✅ 可以 */
.card {
  background: var(--surface-2); /* 用背景色表示层级 */
}
```

### Gate 6: Hero 区全屏居中 🔴 Critical
**规则**: Hero 区不要 `min-height: 100vh` 且全部居中对齐。
不要眉标、标题、导语和 CTA 全部堆叠在同一居中垂直轴线上。
atmospheric 和 playful 类型可例外。

```css
/* ❌ 不要 */
.hero {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
}

/* ✅ 可以 */
.hero {
  display: grid;
  grid-template-columns: 1fr 1fr; /* 分栏或错位布局 */
  align-items: start;
}
```

### Gate 7: 纯黑纯白 🔴 Critical
**规则**: 不要使用纯 `#000` 或纯 `#fff` 作为基色。
modern-minimal 类型允许纯 `#fff` 纸张背景。

```css
/* ❌ 不要 */
--bg: #ffffff;
--text: #000000;

/* ✅ 可以 */
--bg: oklch(99% 0.002 250);   /* 带一丝冷调的"白" */
--text: oklch(12% 0.005 250); /* 纯黑太刺眼，用深灰 */
```

### Gate 22: 零色度中性色 🟠 Major
**规则**: 中性色/表面颜色不要使用 `oklch(... 0 ...)`（零色度）。
纯灰色显得扁平。需向锚色方向偏移至少 0.005 色度。
modern-minimal 类型允许零色度中性色。

```css
/* ❌ 不要 */
--neutral-100: oklch(95% 0 0); /* 零色度，死灰 */

/* ✅ 可以 */
--neutral-100: oklch(95% 0.01 60); /* 微暖 */
--neutral-100: oklch(95% 0.01 250); /* 微冷 */
```

### Gate 23: 强调色过度使用 🟠 Major
**规则**: 强调色覆盖不要超过 ~5% 的视口面积。
atmospheric 类型允许强调色径向光晕覆盖 ~20%。

```css
/* 检查: 计算强调色实心区域 */
/* 大面积强调色背景通常是有问题的 */
```

### Gate 24: 间距值不属命名体系 🟠 Major
**规则**: 所有 `padding/gap/margin` 必须使用命名间距体系，不能随意填数字。

```css
/* ❌ 不要 */
padding: 17px; /* 不在体系上 */
gap: 13px;

/* ✅ 可以 */
padding: var(--space-md); /* 4pt 倍数体系 */
gap: var(--space-sm);
```

### Gate 25: 正文容器宽度 🟢 Minor
**规则**: 正文容器的 `max-width` 应在 45-75ch 范围内。

```css
/* ✅ 可以 */
.article-body {
  max-width: 65ch; /* 舒适阅读宽度 */
}
```

### Gate 28: 演示视频 🟠 Major
**规则**: 演示视频不能带声音自动播放，必须有 poster 占位图，必须加 `fetchpriority="high"`。

```html
<!-- ✅ 正确 -->
<video poster="poster.jpg" fetchpriority="high" muted playsinline>
```

### Gate 29: 抽象背景 🟠 Major
**规则**: 抽象背景不要超过一种强调色、超过 ~5% 面积、或全页动画网格渐变。

```css
/* ❌ 不要 */
.hero-bg {
  background: radial-gradient(...)  /* 大面积抽象渐变背景 */
}

/* ✅ 可以 */
.hero-bg {
  background: /* 微妙纹理或单一强调色点缀 */
}
```

### Gate 30: 图标库杂糅 / emoji 作图标 🟢 Minor
**规则**: 不要混合两种以上图标库，不要使用 emoji（✨🚀⚡🔥🎯✅）作为功能卡片图标。

### Gate 31: Lottie 动画默认替代手绘 🟢 Minor
**规则**: 不要默认使用 Lottie 库，手绘 SVG 或纯 CSS 即可实现时优先用轻量方式。

---

## 三、结构/布局类（13 道门）

### Gate 8: 结构重复 🔴 Critical
**规则**: 不要重复使用相同的页面结构。页面间的结构指纹（Hero→3 features→CTA→footer）必须不同。

### Gate 9: 区域分隔方式单一 🟠 Major
**规则**: 各区域之间不要只靠相同的留白分隔。使用规则线、装饰、颜色变化来增加视觉节奏。

```css
/* ❌ 不要：所有区域仅靠 80px padding 分隔 */
section { padding: 80px 0; }

/* ✅ 可以：交替使用不同背景色、分割线、间距变化 */
section:nth-child(odd) { background: var(--surface-1); }
section:nth-child(even) { background: var(--surface-2); }
```

### Gate 34: 水平滚动 🔴 Critical
**规则**: 页面在 320px 到 1920px 的任何视口宽度下都不能水平滚动。

```css
/* ✅ 必须 */
html, body {
  overflow-x: clip;
}
```

### Gate 35: 文字高亮标记位置 🟠 Major
**规则**: 高亮标记带必须落在 x-height 区域，不是基线位置。

```css
/* ✅ 正确 */
.highlight {
  background: linear-gradient(
    180deg,
    transparent 38%,
    var(--color-accent) 38%,
    var(--color-accent) 92%,
    transparent 92%
  );
}
```

### Gate 36: 交互栏垂直居中 🟢 Minor
**规则**: 导航栏、工具栏、CTA 行等需 `align-items: center` 显式垂直居中。

```css
/* ✅ 必须 */
.nav-bar {
  display: flex;
  align-items: center; /* 显式垂直居中 */
}
```

### Gate 44: Hero 视觉比例 🟠 Major
**规则**: (a) `padding-block-end` ≥ 1.3x `padding-block-start`；(b) 1280×800 下 Hero 核心内容无需滚动即可看到。

```css
/* ✅ 推荐 */
.hero {
  padding-block-start: var(--space-xl);
  padding-block-end: calc(var(--space-xl) * 1.3);
}
```

### Gate 45: 无目的装饰 🟠 Major
**规则**: Hero 区不能包含无语义锚点的装饰元素（光标、扫描线、渐变斑点、抽象形状等）。

### Gate 50: 含图片网格列 🟢 Minor
**规则**: 含有 `<img>/<picture>` 的网格列应为 `minmax(0, 1fr)` 而非纯 `1fr`。

```css
/* ✅ 正确 */
grid-template-columns: minmax(0, 1fr) 1fr;
```

### Gate 51: 显示标题长词换行 🟢 Minor
**规则**: 显示大小文本元素必须设置溢出换行控制。

```css
/* ✅ 必须 */
.display-heading {
  overflow-wrap: anywhere;
  min-width: 0;
}
```

### Gate 52: 移动端折叠 🟢 Minor
**规则**: 主题特定的多列区头必须在移动端回退到 1fr。

### Gate 53: CSS 单选滚动跳跃 🟢 Minor
**规则**: 使用 `input[type="radio"] + :checked` 实现标签页时，radio 需 `position: absolute; top: 0` 且配合 JS 防护。

---

## 四、微交互/动效类（11 道门）

### Gate 10: transition-all 🔴 Critical
**规则**: 不要使用 `transition: all`。必须指定具体属性。

```css
/* ❌ 不要 */
transition: all 0.3s ease;

/* ✅ 可以 */
transition: opacity 0.3s ease, transform 0.3s ease;
```

### Gate 11: 通用 hover:scale-105 🟠 Major
**规则**: 不要在多个不相关元素上应用相同的 hover 放大效果。

```css
/* ❌ 不要：所有卡片相同 hover */
.card:hover { transform: scale(1.05); }
.button:hover { transform: scale(1.05); }

/* ✅ 可以：不同类型的元素有不同的交互反馈 */
```

### Gate 12: 弹跳/过冲缓动 🟠 Major
**规则**: UI 状态变化（按钮、模态框、提示框）不要使用过冲缓动。仅物理交互允许。

```css
/* ❌ 不要 */
transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); /* 弹跳 */

/* ✅ 可以 */
transition: transform 0.3s cubic-bezier(0.25, 1, 0.5, 1); /* 缓和减速 */
```

### Gate 13: 多个 hover 效果 🟠 Major
**规则**: 任意元素不能同时有超过一个 hover 效果。

```css
/* ❌ 不要：太多变化 */
.card:hover {
  transform: translateY(-4px) scale(1.02);
  box-shadow: 0 8px 24px rgba(0,0,0,0.12);
  color: var(--color-accent);
}

/* ✅ 可以：一次只变一个维度 */
.card:hover {
  transform: translateY(-2px);
}
```

### Gate 14: 动画化布局属性 🔴 Critical
**规则**: 不能动画化 `width/height/top/left/margin/padding` 中的任何一个。只动画化 `transform` 和 `opacity`。

```css
/* ❌ 不要 */
transition: width 0.3s;       /* 触发重排 */
transition: height 0.3s;
transition: top 0.3s;         /* 触发重排 */
transition: margin 0.3s;

/* ✅ 可以 */
transition: transform 0.3s;   /* GPU 加速 */
transition: opacity 0.3s;
```

### Gate 15: 焦点环不能过渡出现 🟠 Major
**规则**: 焦点环必须立即出现，不能渐入淡出。这是可访问性硬性要求。

```css
/* ❌ 不要 */
:focus-visible {
  transition: outline 0.2s; /* 淡入焦点环 */
}

/* ✅ 可以 */
:focus-visible {
  outline: 2px solid var(--color-accent);
  outline-offset: 2px;
}
```

### Gate 16: 庆祝性成功提示 🟠 Major
**规则**: 用户已看到效果的操作，不要显示庆祝性成功提示。沉默成功才是品味。

### Gate 17: 工具提示延迟 🟢 Minor
**规则**: hover 延迟 800-1000ms，focus 延迟 0ms。

### Gate 18: 自动轮播停驻 🔴 Critical
**规则**: 自动轮播必须 pause-on-hover 和 pause-on-focus（WCAG 2.2.2 违规）。

```css
/* ✅ 需要 JS 实现 */
.carousel:hover { --animation-play-state: paused; }
.carousel:focus-within { --animation-play-state: paused; }
```

### Gate 19: 占位名称 🟢 Minor
**规则**: 不要使用 "Jane Doe"/"John Smith" 或 "Acme"/"Nexus"/"Pulse" 等占位名。

### Gate 27: 动画缺少 reduced-motion 🔴 Critical
**规则**: 任何 `transform/animation` 必须有 `prefers-reduced-motion` 回退。

```css
/* ✅ 必须 */
@media (prefers-reduced-motion: reduce) {
  * {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

---

## 五、通用反模式类（22 道门）

### Gate 20: CSS 印章缺失 🟢 Minor
**规则**: 确保 CSS 文件包含设计上下文标记。

### Gate 21: Specimen 回退 🟠 Major
**规则**: 不要默认使用 editorial/foundry/specimen 风格。匹配需求场景。

### Gate 26: 交互元素缺少完整状态 🔴 Critical
**规则**: 每个交互都必须实现 default + hover + focus-visible + active + disabled 五种状态。

```css
/* ✅ 必须 */
.button { /* default */ }
.button:hover { /* hover */ }
.button:focus-visible { /* focus */ outline: 2px solid; }
.button:active { /* active */ }
.button:disabled { /* disabled */ opacity: 0.5; cursor: not-allowed; }
```

### Gate 32: 缺少变体差异 🟢 Minor
**规则**: 使用相同原型时，调整至少一个"旋钮"参数使输出不同。

### Gate 33: 装饰性元素无障碍标记 🟠 Major
**规则**: 纯视觉 SVG、CSS 艺术、装饰性图片必须添加 `aria-hidden="true"`。

```html
<!-- ✅ 必须 -->
<svg aria-hidden="true" focusable="false">...</svg>
```

### Gate 37: 超过三种字体系列 🟠 Major
**规则**: 页面不能使用超过三种不同的 font-family 系。

```css
/* ✅ 最大范围 */
--font-display: 'Instrument Serif', serif;
--font-body: 'Inter', sans-serif;
--font-outlier: 'JetBrains Mono', monospace; /* 最多一个 outlier */
```

### Gate 38: Outlier 字体使用过多 🟢 Minor
**规则**: Outlier 字体在页面上不超过两个槽位（点缀性角色）。

### Gate 38a: 斜体标题 🔴 Critical
**规则**: 标题或显示文本不能为斜体。斜体标题——尤其直立体标题中单个斜体词——是最高 AI 痕迹之一。

```css
/* ❌ 不要 */
h1 { font-style: italic; }
h2 em { font-style: italic; } /* 直立体标题中单个斜体强调 */

/* ✅ 可以 */
h1 { font-style: normal; }
```

### Gate 39: 输入字段状态错误 🟠 Major
**规则**: 输入框/文本域/选择框必须正确处理所有状态。

```css
/* ❌ 不要 */
border-width 变化作为聚焦指示 /* 引起布局跳动 */
focus 环用 border 而非 outline
禁用仅用 opacity

/* ✅ 可以 */
:focus-visible {
  outline: 2px solid var(--color-accent);
  outline-offset: 2px;
}
input:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
```

### Gate 40: 对比度不达标 🔴 Critical
**规则**: 正文 4.5:1，大文本 3:1，图标/聚焦环 3:1。

### Gate 41: 高发对比度缺陷 🟠 Major
**规则**: 按钮文本≈按钮填充（OKLCH < 5% 亮度差 + < 0.05 色度差）？`--color-accent-ink` 缺失？暗色段落颜色未切换？

### Gate 42: AI 默认导航栏 🔴 Critical
**规则**: 导航不能是"标志-左侧 + 4-5 个内联链接居中/右 + 按钮右侧 + 全宽 + 1px 底部分割线 + 白色背景"。

```css
/* ✅ 可尝试替代方案 */
/* 侧边栏导航、底部导航、隐藏式汉堡菜单、面包屑式 */
nav { border-bottom: none; /* 不要 1px 分割线 */ }
```

### Gate 43: AI 默认页脚 🔴 Critical
**规则**: 页脚不能是"4 列链接（Product/Company/Resources/Legal）+ 社交图标 + 版权 + 1px 分割线 + 灰色背景"。

```css
/* ✅ 可尝试替代方案 */
/* 极简版（仅版权）、单列竖向排列、品牌故事式页脚 */
```

### Gate 46: 虚构指标 🔴 Critical
**规则**: 不要包含用户未提供的量化声明（"10x faster"、"trusted by 50,000+ teams"等）。

### Gate 47: 重绘 UI 铬元素 🟠 Major
**规则**: 不要手建伪浏览器栏、伪手机框、伪代码窗口、伪终端框或伪 IDE 铬元素。

### Gate 48: 中间渲染临时拼凑 token 🔴 Critical
**规则**: 主题选定的 token 块之外，不能出现 `#hex`、`oklch(...)` 或 `font-family` 内联声明。

```css
/* ❌ 不要：主题选定后即兴创作 */
.special-section {
  color: #ff6600; /* 应使用 var(--color-accent) */
}

/* ✅ 可以 */
.special-section {
  color: var(--color-accent);
}
```

### Gate 49: 可点击文本换行两行 🟢 Minor
**规则**: 按钮/导航链接在 320-1920px 之间不能换行为两行以上。

### Gate 54: 区眉标/标签与标题并排 🟢 Minor
**规则**: 区眉标/标签必须在标题之上，不在左侧或右侧。

```html
<!-- ✅ 正确 -->
<span class="section-tag">Feature</span>
<h2>Title</h2>
```

### Gate 55: 全大写行高 < 1.0 🟢 Minor
**规则**: 全大写显示文本 `line-height` 不能 < 1.0。大写字母无下伸部分，低行高会导致碰撞。

```css
/* ✅ 必须 */
.uppercase-heading {
  line-height: 1.1; /* ≥ 1.0 */
}
```

### Gate 56: 多个粘性元素重叠 🟢 Minor
**规则**: 页面上除顶级导航栏外，其他元素不能使用 `position: sticky; top: 0`。

### Gate 57: 研究对象 DNA 被覆盖 🟢 Minor
**规则**: 之前有 study 诊断产出且用户未要求切换主题时，保留 studied-DNA。

---

## 严重级别速查表

| 级别 | 数量 | 影响 |
|------|:----:|------|
| 🔴 Critical | ~16 道 | 致命 AI 痕迹→必须修复 |
| 🟠 Major | ~19 道 | 显著问题→务必处理 |
| 🟢 Minor | ~8 道 | 细节优化→有余力时处理 |

## 快速自检流程

1. **Pre-emit**: 六轴评分，任何 < 3 分 → 重新设计方向
2. **视觉类**: 检查 Gate 1-7, 22-25, 28-31
3. **结构类**: 检查 Gate 8-9, 34-36, 44-45, 50-53
4. **动效类**: 检查 Gate 10-19, 27
5. **通用类**: 检查 Gate 20-21, 26, 32-33, 37-43, 46-49, 54-57
