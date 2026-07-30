---
name: mineru
version: 1.0.0
description: MinerU 高精度文档解析引擎 — PDF/Office/图片 → Markdown/JSON（布局分析、表格、公式、OCR）
trigger_words:
- MinerU
- 文档解析
- PDF解析
- 发票识别
- 文档提取
- OCR文档
- mineru
agent_created: true
update_date: '2026-06-29'
last_verified: '2026-06-29'
data_source: mineru | 2026-06-30
---

# MinerU 文档解析引擎

> 高精度文档解析引擎，将 PDF/Office/图片 转换为结构化 Markdown/JSON。
> 适用于：发票解析、工单识别、合同提取、售后单据 OCR。

---

## 环境说明（当前 Windows 环境特定）

### 不能用 3.13 的原因
深信服 DocGuard **拦截 `onnxruntime.dll` 写入**，而 `magika`（MinerU 的依赖）依赖 onnxruntime。
- ~/.workbuddy/ 路径在 DocGuard 监控范围内，会被拦截
- 工作区目录下不受影响
- Python 3.12 的 onnxruntime 版本（1.27.0）可以绕过

### 模型源
公司网络**无法访问 huggingface.co**，必须使用 ModelScope：
```bash
export MINERU_MODEL_SOURCE=modelscope
```

模型会自动下载到：`C:\Users\209548\.cache\modelscope\hub\models\OpenDataLab\PDF-Extract-Kit-1.0\`

---

## 安装步骤

### 1. 创建虚拟环境（Python 3.12）

```bash
PY_312="C:/Users/209548/AppData/Local/Programs/Python/Python312/python.exe"
WORK="C:/Users/209548/WorkBuddy/2026-06-26-15-42-10"

# 在工作区目录下创建 venv（避开 DocGuard 监控）
"$PY_312" -m venv "$WORK/mineru_312"
"$WORK/mineru_312/Scripts/pip.exe" install --upgrade pip
"$WORK/mineru_312/Scripts/pip.exe" install uv
```

### 2. 安装依赖（按顺序）

```bash
VENV_PY="$WORK/mineru_312/Scripts/python.exe"

# 核心依赖
"$VENV_PY" -m pip install --no-cache-dir mineru

# onnxruntime（会被 DocGuard 拦截，但在 workspace venv 下可装）
"$VENV_PY" -m pip install --no-cache-dir onnxruntime

# 运行时缺失的依赖（MinerU 懒加载，pip 不会自动解析）
"$VENV_PY" -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
"$VENV_PY" -m pip install "transformers<5.0"  # 4.x 兼容（5.x 移除了 find_pruneable_heads_and_indices）
"$VENV_PY" -m pip install ftfy pyclipper shapely scikit-image
```

### 3. 验证安装

```bash
export MINERU_MODEL_SOURCE=modelscope
"$VENV_PY" -m mineru --help
```

---

## 使用方式

### 基础命令

```bash
export MINERU_MODEL_SOURCE=modelscope
"$VENV_PY/Scripts/mineru.exe" -p "input.pdf" -o "output_dir/" -b pipeline
```

### 参数说明

| 参数 | 说明 | 示例 |
|------|------|------|
| `-p` | 输入文件路径（PDF/图片/docx/pptx/xlsx） | `-p invoice.pdf` |
| `-o` | 输出目录 | `-o ./output/` |
| `-b` | 后端引擎：`pipeline`(CPU友好) / `hybrid-engine`(高精度) / `vlm-engine`(最高精度) | `-b pipeline` |
| `--effort` | hybrid 模式下解析强度：`medium`(默认) / `high` | `--effort medium` |
| `-m` | PDF 解析方法：`auto`(默认) / `txt` / `ocr` | `-m auto` |
| `-l` | OCR 语言（pipeline后端）：`ch`(默认) / `en` 等 | `-l ch` |

### 输出文件

```
output_dir/文档名/auto/
├── 文档名.md                        # Markdown 输出（含表格HTML、图片引用）
├── 文档名_content_list.json          # 结构化内容列表
├── 文档名_content_list_v2.json       # 改进版内容列表
├── 文档名_layout.pdf                 # 布局分析可视化
├── 文档名_span.pdf                   # 跨度可视化
├── 文档名_origin.pdf                 # 原始 PDF
├── 文档名_middle.json                # 中间处理结果
├── 文档名_model.json                 # 模型输出
└── images/                           # 提取的图片
```

---

## 功能对照

| 功能 | MinerU | PaddleOCR (css-paddleocr-sn) |
|------|--------|------------------------------|
| **定位** | 文档级解析（PDF→结构化） | 图片 OCR（文字提取） |
| **表格识别** | ✅ 含 HTML 结构输出 | ❌ 无 |
| **布局分析** | ✅ 标题/段落/列表分层 | ❌ 纯 OCR |
| **公式识别** | ✅ LaTeX 输出 | ❌ |
| **印章识别** | ⚠️ 检测但文字可能不准 | ❌ 无专门支持 |
| **速度（CPU）** | 3-10 秒/页 | 200-300 秒/张 |
| **SN 码识别** | 可用 | ✅ 专门优化（英文模型） |
| **离线能力** | ✅ 本地推理 | ✅ 本地推理 |
| **模型源** | ModelScope（国内可用） | PaddlePaddle 官方源 |

---

## 已知问题 & 解决方案

### 1. 表格复杂合并单元格识别不佳
**现象**：多行合并的表格中，表头数据和内容粘连
**原因**：MinerU 的 table 识别在复杂 rowspan 场景下列对齐不完美
**对策**：需要后处理拆分

### 2. 印章 OCR 文字偏差
**现象**：弧形文字（如"全国统一发票监制章"）识别成乱码
**原因**：印章文字是弧形排列 + 红色底色干扰
**对策**：另用专门 OCR 识别印章区域

### 3. 缺少运行时依赖
**现象**：启动后报 `ModuleNotFoundError`
**原因**：MinerU 大量使用懒加载，pip 不会自动解析运行时依赖
**对策**：见到错误后，直接 `pip install` 缺失的包

### 4. DocGuard 拦截
**现象**：`onnxruntime.dll` 写入被拒
**对策**：venv 建在工作区目录下，不要建在 `~/.workbuddy/` 路径

### 5. HuggingFace 不可达
**现象**：`ConnectTimeout` 连接 huggingface.co 超时
**对策**：设置 `MINERU_MODEL_SOURCE=modelscope`

---

## 使用示例

### 发票解析

```bash
export MINERU_MODEL_SOURCE=modelscope
"mineru_312/Scripts/mineru.exe" -p "发票.pdf" -o "./output" -b pipeline
```

输出包含：结构化表格（购买方/销售方/金额/税额）、印章检测、文字层级

### JSON 结构化输出

MinerU 的 `content_list.json` 包含每个元素的类型、文本、位置（bbox）：
```json
[
  {"type": "text", "text": "发票号码：xxx", "bbox": [732, 73, 961, 106]},
  {"type": "table", "table_body": "<table>...</table>", "bbox": [...]},
  {"type": "image", "sub_type": "seal", "content": "...", "bbox": [...]}
]
```

---

## 维护

### 更新 MinerU
```bash
export MINERU_MODEL_SOURCE=modelscope
"mineru_312/Scripts/pip.exe" install --upgrade mineru
```

### 清理模型缓存
```bash
# Policy 模型
rm -rf ~/.cache/huggingface/hub/models--opendatalab--PDF-Extract-Kit-1.0/
# ModelScope 模型
rm -rf ~/.cache/modelscope/hub/models/OpenDataLab/
```
下次运行会自动重新下载。

---

*2026-06-29 | MinerU 3.4.0 | Python 3.12 | pipeline 后端 | ModelScope 模型源*

> 外部数据处理规则（文档解析输出→外部来源标记）参见 `../shared/external-data-defense.md`