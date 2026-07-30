---
name: compression-middleware
version: 1.0.0
description: 'Token 压缩中间件层 — 为所有 Skill 提供统一的 Token 压缩能力，基于 headroom-token-compressor'
trigger_words:
- compression
- middleware
- 集成接口
- API
agent_created: false
update_date: '2026-06-30'
data_source: compression-middleware | 2026-06-30
---

# Compression Middleware Skill

> **版本**: v1.0  
> **创建日期**: 2026-06-22  
> **状态**: ACTIVE  
> **依赖**: headroom-token-compressor

---

## 功能概述

Compression Middleware 是一个**基础设施层 Skill**，为所有其他 Skill 提供统一的 Token 压缩能力。

### 核心特性
- ✅ **自动压缩**：工具输出、报告、对话历史自动压缩
- ✅ **零侵入集成**：其他 Skill 只需一行代码即可接入
- ✅ **统一配置**：所有压缩配置集中在 middleware 层管理
- ✅ **阈值控制**：只压缩超过阈值的内容，避免过度压缩
- ✅ **排除机制**：自动排除代码、配置、二进制文件

---

## 架构设计

```
所有 Skill 调用
       │
       ▼
Compression Middleware（中间件层）
       │
       ├── 检查内容长度
       ├── 判断是否排除
       ├── 调用 headroom-token-compressor
       └── 返回压缩结果
       │
       ▼
headroom-token-compressor（执行层）
       │
       ▼
LLM API（Step 3.7 / DeepSeek / OpenAI）
```

---

## 快速集成

### 方式 1：装饰器模式（推荐）

```python
import sys
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_output

@compress_output(threshold=1000, ratio=0.5)
def execute_tool(tool_name, args):
    # 你的原有逻辑
    raw_output = call_tool(tool_name, args)
    return raw_output
```

### 方式 2：上下文管理器

```python
from middleware import CompressionContext

with CompressionContext(threshold=1000, auto_compress=True) as ctx:
    # 在这个上下文中的所有输出都会被自动压缩
    result = execute_sql(query)
    report = generate_report()
    # 自动压缩长输出
```

### 方式 3：手动调用

```python
from middleware import get_compressor

compressor = get_compressor()

# 压缩前检查
if compressor.should_compress(text):
    result = compressor.compress(text)
    if result["success"]:
        return result["compressed_text"]
return text
```

---

## 配置规范

### 默认配置（从 MEMORY.md 读取）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `model` | `step-3.7-flash` | 使用的 LLM 模型 |
| `target_ratio` | `0.5` | 目标压缩比例 |
| `threshold` | `1000` | 字符数阈值，超过才压缩 |
| `token_threshold` | `500` | Token 数阈值 |
| `protect_recent` | `1` | 保护最近 N 条消息 |
| `exclude_types` | `[".py", ".js", ".yaml", ".json", ".png", ".jpg"]` | 排除的文件类型 |

### 自定义配置

```python
from middleware import CompressionConfig

config = CompressionConfig(
    model="deepseek-v4-flash",
    target_ratio=0.3,
    threshold=2000,
    token_threshold=1000,
    protect_recent=2,
    exclude_types=[".log", ".csv"],  # 额外排除
)

compressor = get_compressor(config=config)
```

---

## 集成到现有 Skill

### 在 Skill 脚本头部添加

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Skill 描述
"""
import sys

# ===== 自动加载压缩中间件 =====
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import get_compressor, compress_if_needed

compressor = get_compressor()  # 自动读取配置
# =================================

def main():
    # 原有逻辑...
    output = process_data()
    
    # 自动压缩
    output = compress_if_needed(output, compressor)
    
    return output
```

### 在 Skill 的 SKILL.md 中添加

````markdown
## 强制规则

### Token 压缩（COMPRESS-001）

本 Skill 遵循全局 Token 压缩规范：

```python
import sys
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\compression-middleware\scripts')
from middleware import compress_if_needed, get_compressor

compressor = get_compressor()

# 在返回长输出前自动压缩
output = generate_report()
output = compress_if_needed(output, compressor)
```

**触发条件**：输出长度 > 1000 字符或 token 数 > 500  
**排除**：代码文件（.py/.js/.ts）、配置文件（.yaml/.json）、二进制文件
````

---

## API 参考

### `get_compressor(config=None)`

获取压缩器实例，自动读取全局配置。

```python
compressor = get_compressor()
compressor = get_compressor(config=my_config)
```

### `compress_if_needed(text, compressor=None)`

智能压缩：检查长度，必要时压缩，不需要时返回原文。

```python
compressed = compress_if_needed(long_text)
```

### `CompressionContext(threshold=1000, auto_compress=True)`

上下文管理器，自动压缩块内所有输出。

```python
with CompressionContext() as ctx:
    result1 = execute_tool1()
    result2 = execute_tool2()
    # 自动处理压缩
```

### `@compress_output(threshold=1000, ratio=0.5)`

装饰器，自动压缩函数返回值。

```python
@compress_output(threshold=2000, ratio=0.3)
def generate_report():
    return long_report_text
```

---

## 排除规则

以下内容**不会**被压缩：

1. **代码文件**：`.py`、`.js`、`.ts`、`.java`、`.go`、`.rs`
2. **配置文件**：`.yaml`、`.yml`、`.json`、`.toml`、`.ini`
3. **二进制文件**：`.png`、`.jpg`、`.pdf`、`.zip`、`.exe`
4. **已压缩内容**：检测到 `compressed: true` 标记
5. **短内容**：长度 < 阈值（默认 1000 字符）

---

## 故障排查

### 压缩未生效

检查清单：
1. ✅ 是否已安装 `headroom-ai` 包？
2. ✅ 环境变量 `OPENAI_API_KEY` 是否设置？
3. ✅ 内容长度是否超过阈值？
4. ✅ 文件类型是否在排除列表中？

### 压缩率过低

- 尝试 `aggressive=True` 模式
- 降低 `target_ratio`（如 0.3）
- 检查内容类型（结构化数据压缩率天然较低）

### 中文乱码

脚本已自动处理 UTF-8 编码，如果仍有问题：
```python
import sys
sys.stdout.reconfigure(encoding='utf-8')
```

---

## 更新日志

### v2.0 (2026-06-30)
- 新增 headroom-proxy v4 智能路由参考
- Headroom 代理现支持：故障转移链、粘性会话、升级式冷却、速率限制、健康检查、链路追踪

### v1.0 (2026-06-22)
- 初始版本
- 提供装饰器、上下文管理器、手动调用三种集成方式
- 自动读取全局配置（MEMORY.md 中的 COMPRESS-001 规则）
- 支持文件类型排除、长度阈值控制

---

## 相关资源

- [headroom-token-compressor](../headroom-token-compressor/SKILL.md)
- [COMPRESS-001 规则](../../../.workbuddy/MEMORY.md)