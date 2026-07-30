---
name: markitdown
description: 使用 Microsoft markitdown 工具将 PDF、PowerPoint、Word、Excel 等文件转换为 Markdown
  格式，便于 AI 读取和理解文档内容。当用户需要读取 PDF、分析文档、提取文件内容时使用。
version: 1.0.0
trigger_words:
- 读取 PDF
- 分析 PDF
- PDF 内容
- 转换 PDF
- 提取文档
- 读取文档
allowed-tools: Bash, Read, Write
agent_created: false
update_date: '2026-06-30'
data_source: markitdown | 2026-06-30
---

# markitdown Skill

> 使用 Microsoft markitdown 工具将各种文档格式转换为 Markdown，让 AI 能够轻松读取和理解文档内容。

## 工具介绍

markitdown 是微软开源的文档转换工具，支持将以下格式转换为 Markdown：
- PDF（需要安装 `[pdf]` 依赖）
- PowerPoint（.pptx）
- Word（.docx）
- Excel（.xlsx）
- 图片（OCR 识别）
- 音频/视频（语音转文字）
- HTML
- CSV/TSV
- JSON
- XML

## 安装要求

### 基础安装
```bash
pip install markitdown
```

### 包含 PDF 支持的安装（推荐）
```bash
pip install "markitdown[pdf]"
# 或安装所有格式支持
pip install "markitdown[all]"
```

### 验证安装
```bash
python -c "import markitdown; print('markitdown installed successfully')"
```

## 使用方法

### 方法 1：命令行使用

```bash
# 基本用法：转换 PDF 并输出到标准输出
markitdown document.pdf

# 保存到文件
markitdown document.pdf -o output.md

# 使用 stdin
cat document.pdf | markitdown > output.md
```

### 方法 2：Python API 使用（推荐）

```python
from markitdown import MarkItDown

# 创建转换器
converter = MarkItDown()

# 转换文件
result = converter.convert("document.pdf")

# 获取 Markdown 内容
markdown_content = result.text_content

# 保存到文件
with open("output.md", "w", encoding="utf-8") as f:
    f.write(markdown_content)
```

### 方法 3：启用 OCR（用于扫描件 PDF）

```python
from markitdown import MarkItDown

# 启用 OCR
converter = MarkItDown(enable_ocr=True)

result = converter.convert("scanned_document.pdf")
print(result.text_content)
```

## 使用场景

| 场景 | 使用方法 |
|------|---------|
| 读取 PDF 文档 | `converter.convert("doc.pdf")` |
| 分析 PowerPoint | `converter.convert("presentation.pptx")` |
| 提取 Word 内容 | `converter.convert("document.docx")` |
| 读取 Excel 数据 | `converter.convert("data.xlsx")` |
| OCR 识别扫描件 | `MarkItDown(enable_ocr=True)` |

## 注意事项

1. **PDF 转换依赖** — 需要确保安装了 `markitdown[pdf]`，否则会报错
2. **OCR 支持** — 对于扫描件 PDF，需要启用 `enable_ocr=True`
3. **编码问题** — 转换后的 Markdown 内容使用 UTF-8 编码，保存时请注意
4. **大文件处理** — 对于大型 PDF，转换可能需要一些时间

## 示例：完整读取 PDF 流程

```python
from markitdown import MarkItDown
import os

# 确保 markitdown 已安装
try:
    import markitdown
except ImportError:
    print("markitdown 未安装，请运行：pip install 'markitdown[pdf]'")
    exit(1)

# 转换 PDF
pdf_path = "document.pdf"
output_path = "output.md"

converter = MarkItDown()
result = converter.convert(pdf_path)

# 保存结果
with open(output_path, "w", encoding="utf-8") as f:
    f.write(result.text_content)

print(f"转换完成！共 {len(result.text_content)} 字符")
print(f"结果已保存到：{output_path}")
```

## 故障排除

### 问题 1：PDF 转换失败

**错误信息**：
```
PdfConverter threw MissingDependencyException with message: 
PdfConverter recognized the input as a potential .pdf file, 
but the dependencies needed to read .pdf files have not been installed.
```

**解决方法**：
```bash
pip install "markitdown[pdf]"
```

### 问题 2：OCR 不可用

**解决方法**：
```bash
# 安装 Tesseract OCR
# macOS: brew install tesseract
# Ubuntu: sudo apt install tesseract-ocr
# Windows: 下载安装 Tesseract installer

# 然后启用 OCR
converter = MarkItDown(enable_ocr=True)
```

### 问题 3：输出为空

**可能原因**：
1. PDF 是纯图片（扫描件）— 需要启用 OCR
2. PDF 有加密 — 需要先解密
3. PDF 格式复杂 — 尝试使用其他工具

## 与其他工具对比

| 工具 | 优势 | 劣势 |
|------|------|---------|
| **markitdown** | 支持多种格式、输出 Markdown 易读 | 需要安装依赖 |
| **PyMuPDF** | 速度快、功能强大 | 输出格式较原始 |
| **pdfplumber** | 表格提取好 | 中文支持一般 |
| **pdfkit-py** | 功能全面（编辑、合并等） | 不适合单纯读取 |

## 推荐工作流

1. **优先使用 markitdown** — 当需要读取和理解文档内容时
2. **备用 PyMuPDF** — 当 markitdown 无法处理时
3. **使用 pdfkit-py** — 当需要编辑、合并、拆分 PDF 时

---

*markitdown Skill v1.0.0 | 2026-06-16 | Microsoft markitdown*