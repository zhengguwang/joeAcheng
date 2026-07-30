# Prompt 模板库

> 复制以下模板，替换方括号中的内容即可直接使用。

## 8.1 文生图 Prompt 模板

**通用结构公式：**
```
[主体] + [场景/背景] + [风格] + [光照] + [构图] + [质量要求]
```

**模板 1 — 电商产品图**
```
A clean product photo of a [产品] on a [背景颜色] studio background, soft shadows, high detail, professional commercial photography, 8K quality
```
*示例：A clean product photo of a wireless earbuds case on a pure white studio background, soft shadows, high detail, professional commercial photography, 8K quality*

**模板 2 — 社交媒体海报**
```
A vibrant social media poster featuring [主题], bold typography space at [位置], [风格] color palette, eye-catching composition, modern design, 4K
```
*示例：A vibrant social media poster featuring summer sale, bold typography space at top, tropical color palette, eye-catching composition, modern design, 4K*

**模板 3 — 人物肖像**
```
Portrait of a [年龄/性别] [职业/角色], [表情], wearing [服装], [场景背景], [风格] lighting, cinematic composition, highly detailed, professional photography
```
*示例：Portrait of a young female scientist, confident smile, wearing a white lab coat, modern laboratory background, soft natural lighting, cinematic composition, highly detailed, professional photography*

**模板 4 — 风景/场景**
```
A breathtaking [场景类型] at [时间], [天气/氛围], [风格] style, dramatic lighting, ultra-wide angle, 8K resolution, photorealistic
```
*示例：A breathtaking mountain lake at golden hour, misty atmosphere, fantasy art style, dramatic lighting, ultra-wide angle, 8K resolution, photorealistic*

**模板 5 — 图标/插画**
```
A minimalist [风格] icon of [对象], flat design, [主色调] color scheme, clean lines, white background, vector style, UI/UX design
```
*示例：A minimalist line art icon of a rocket launching, flat design, blue and orange color scheme, clean lines, white background, vector style, UI/UX design*

---

## 8.2 图生图编辑指令模板

**通用结构公式：**
```
[编辑动作] + [保留元素] + [目标风格/场景] + [光照] + [构图]
```

**模板 1 — 风格转换**
```
Transform this image into [目标风格] style while preserving the main subject and composition
```
*示例：Transform this image into a cinematic cyberpunk style while preserving the main subject and composition*

**模板 2 — 颜色替换**
```
Change the [对象] color to [颜色] while keeping the original lighting and shadows
```
*示例：Change the car color to matte black while keeping the original lighting and shadows*

**模板 3 — 背景替换**
```
Replace the background with [新背景], keep the foreground subject unchanged, match the lighting
```
*示例：Replace the background with a sunset beach scene, keep the foreground subject unchanged, match the lighting*

**模板 4 — 添加元素**
```
Add [元素] to the scene, maintain the original style and perspective, natural integration
```
*示例：Add floating lanterns to the scene, maintain the original style and perspective, natural integration*

**模板 5 — 季节/时间转换**
```
Change the scene to [季节/时间], adjust lighting and atmosphere accordingly, preserve architecture
```
*示例：Change the scene to winter night with snowfall, adjust lighting and atmosphere accordingly, preserve architecture*

---

## 8.3 视频生成 Prompt 模板

**文生视频通用结构：**
```
[主体] + [动作] + [场景] + [镜头运动] + [光照] + [风格] + [时长暗示]
```

**模板 1 — 产品展示视频**
```
A [产品] rotating slowly on a [背景] platform, smooth 360-degree product showcase, soft studio lighting, clean and minimal, professional commercial video
```
*示例：A luxury watch rotating slowly on a marble platform, smooth 360-degree product showcase, soft studio lighting, clean and minimal, professional commercial video*

**模板 2 — 人物动作视频**
```
A [人物描述] [动作], natural movement, [场景], [镜头运动], cinematic lighting, realistic style
```
*示例：A young woman walking through a cherry blossom garden, natural movement, petals falling around her, slow tracking shot, golden hour lighting, realistic style*

**模板 3 — 场景转换视频**
```
A smooth cinematic transition from [场景A] to [场景B], maintaining visual consistency, dramatic lighting change, wide angle
```
*示例：A smooth cinematic transition from a rainy city street to a sunny countryside road, maintaining visual consistency, dramatic lighting change, wide angle*

**图生视频通用结构：**
```
Animate [元素] with [动作], keep [需保持的元素] consistent, [风格]
```
*示例：Animate the character with subtle breathing motion, hair moving gently, while keeping the face and outfit consistent, realistic style*

**关键帧动画结构：**
```
Generate a smooth cinematic transition between keyframes, maintaining [元素] consistent, [风格]
```
*示例：Generate a smooth cinematic transition between keyframes, maintaining character appearance consistent, fantasy art style*

---

## 8.4 文本模型 Prompt 模板

**模板 1 — 代码生成**
```
Role: Senior [语言] Developer
Task: Write a [功能描述]
Context: [框架/库], [已有代码/约束]
Requirements: [具体要求，如错误处理、类型安全、性能]
Output: Complete code with comments
```

**模板 2 — 代码调试**
```
Role: Debugging Expert
Task: Fix the bug in the following code
Context: [语言/框架], [错误信息], [期望行为]
Code: [粘贴代码]
Requirements: Explain the root cause, provide the fix, suggest prevention measures
```

**模板 3 — 内容创作**
```
Role: Professional [领域] Writer
Task: Write a [内容类型] about [主题]
Target Audience: [受众描述]
Tone: [语气，如专业/轻松/权威]
Requirements: [字数、结构、SEO关键词等]
```

**模板 4 — 数据分析**
```
Role: Data Analyst
Task: Analyze the following data and provide insights
Data: [粘贴数据或描述]
Requirements: [分析维度], identify trends, suggest actionable recommendations
Output: Structured report with key findings
```

**模板 5 — Agent 任务**
```
Role: [Agent 角色]
Goal: [明确目标]
Tools Available: [可用工具列表]
Constraints: [限制条件，如时间、预算、格式]
Step-by-step plan required: Yes
```
