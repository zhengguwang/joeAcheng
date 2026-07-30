---
name: css-paddleocr-sn
version: 1.0.0
description: 当用户需要查询或了解CSS时触发。CSS 售后系统 PaddleOCR SN 码离线识别方案（与百度OCR对比验证）
trigger_words:
- PaddleOCR
- SN码识别
- OCR识别
- 离线OCR
- SN码OCR
agent_created: true
update_date: '2026-06-05'
data_source: CSS 售后系统 PaddleOCR 评估实验 | 2026-06-05
last_verified: '2026-06-09'
---

# CSS 售后系统 PaddleOCR SN 码识别方案

> 离线 OCR 引擎，用于识别师傅完工时拍摄的设备 SN 码铭牌照片，与百度 OCR 互为备选。

---

## ⚠️ 性能评估结论（2026-06-05）

**PaddleOCR CPU 版本不适合当前 CSS 系统 SN 码识别业务**

| 指标 | PaddleOCR (CPU) | PaddleOCR (GPU 估算) | 百度 OCR |
|------|:--:|:--:|:--:|
| **识别速度** | **225-287 秒/张** | **3-5 秒/张** | **0.5 秒/张** |
| **日处理量** | 约 300 张 | 约 1.7 万张 | 约 17 万张 |
| **SN 准确率** | 100%（2/2 样本） | 预计 100% | 95.00%（71,449 样本） |
| **离线能力** | ✅ 纯本地 | ✅ 纯本地 | ❌ 需联网 |
| **推荐度** | ❌ 不适合 | ⚠️ 可考虑 | ✅ 适合 |

**建议**：短期保留百度 OCR（快 + 准），PaddleOCR 作为离线备选方案。

**详细评估报告**：见 [`results/PaddleOCR 性能评估报告.md`](results/PaddleOCR 性能评估报告.md)

---

## 环境架构

```
C:\Users\209548\WorkBuddy\2026-06-04-09-38-42\e\workbuddy-paddle\
├── venv\                          # Python 虚拟环境（PaddlePaddle + PaddleOCR 依赖）
│   └── Lib\site-packages\
│       ├── paddle/                # PaddlePaddle 3.3.1 CPU
│       ├── paddleocr/             # PaddleOCR 3.6.0
│       └── paddlex/               # PaddleX 推理框架
├── models\
│   └── .paddlex\                  # OCR 模型缓存（E 盘，避免占用 C 盘）
│       └── official_models\
│           ├── PP-OCRv5_server_det/    # 文本检测模型
│           └── en_PP-OCRv5_mobile_rec/ # 英文识别模型
├── launcher.py                    # PaddleOCR 管理器
├── test_complete.py               # 完整测试脚本
└── ocr_manager.py                 # 缓存管理工具
```

**关键设计决策：**
- 所有依赖安装在 **E 盘**（`e/workbuddy-paddle/`），避免占用 C 盘系统空间（C 盘仅剩 23GB）
- 模型缓存也配置在 E 盘，通过环境变量 `PADDLE_PDX_CACHE_HOME` 控制
- 使用 Python 3.13.12 管理版本：`C:\Users\209548\.workbuddy\binaries\python\versions\3.13.12\python.exe`

---

## 安装步骤（从零开始）

### 1. 创建虚拟环境

```powershell
# PowerShell
$PY = "C:\Users\209548\.workbuddy\binaries\python\versions\3.13.12\python.exe"
$WORK = "C:\Users\209548\WorkBuddy\2026-06-04-09-38-42"

& $PY -m venv "$WORK\e\workbuddy-paddle\venv"
& "$WORK\e\workbuddy-paddle\venv\Scripts\pip.exe" install --upgrade pip
```

### 2. 安装 PaddlePaddle CPU 版

```powershell
& "$WORK\e\workbuddy-paddle\venv\Scripts\pip.exe" install paddlepaddle -i https://pypi.tuna.tsinghua.edu.cn/simple
```

> 当前版本：PaddlePaddle 3.3.1。仅 CPU 版可用（无 NVIDIA GPU）。

### 3. 安装 PaddleOCR

```powershell
& "$WORK\e\workbuddy-paddle\venv\Scripts\pip.exe" install paddleocr -i https://pypi.tuna.tsinghua.edu.cn/simple
```

> 当前版本：PaddleOCR 3.6.0。会自动下载 PP-OCRv5 模型（首次使用时）。

### 4. 设置模型缓存目录（E 盘）

```powershell
mkdir -p "$WORK\e\workbuddy-paddle\models\.paddlex"
```

---

## 使用方法

### 基础调用模板

```python
import os, sys

# === 关键：必须在 import paddleocr 之前设置 ===
os.environ['PADDLE_PDX_CACHE_HOME'] = r'C:\Users\209548\WorkBuddy\2026-06-04-09-38-42\e\workbuddy-paddle\models\.paddlex'
os.environ['PADDLE_PDX_ENABLE_MKLDNN_BYDEFAULT'] = '0'  # 修复 oneDNN 推理 bug

sys.path.insert(0, r'C:\Users\209548\WorkBuddy\2026-06-04-09-38-42\e\workbuddy-paddle\venv\Lib\site-packages')

from paddleocr import PaddleOCR

# 初始化（lang='en' 适合 SN 码纯数字字母场景）
ocr = PaddleOCR(lang='en')

# 识别
result = ocr.predict('path/to/image.jpg')
r = result[0]
texts = r.get('rec_texts', [])   # 所有识别文本
scores = r.get('rec_scores', [])  # 置信度

for text, score in zip(texts, scores):
    print(f'[{score:.1%}] {text}')
```

### SN 码后处理

PaddleOCR 会识别图中所有文字，需要从中提取 SN 码：

```python
import re

def extract_sn(texts, scores):
    """从 OCR 结果中提取 SN 码（长数字串）"""
    sn_pattern = re.compile(r'\d{20,30}')  # SN 码：20-30 位数字
    for text, score in zip(texts, scores):
        m = sn_pattern.search(text)
        if m and score > 0.8:  # 置信度 > 80%
            return m.group()
    return None
```

---

## 数据库查询：获取 SN 照片

### 连接信息

| 项目 | 值 |
|------|-----|
| 主机 | `readonly-cluster-l3.mysql.rds.aliyuncs.com` |
| 端口 | 3306 |
| 用户 | `dev_readonly` |
| 密码 | 见本地凭据（环境变量 `CSS_DB_READONLY_PWD`，勿写入本文件） |
| 数据库 | `dospaas` |

> ⚠️ 凭据不入库：运行时从环境变量或 `~/.workbuddy/credentials/` 下的 `.env` 读取密码，**切勿在 SKILL.md 写明文**。

### 查询模板

```python
import os, pymysql, json

# 密码从本地环境变量读取，勿在 SKILL.md 写明文；
# 本地 .env 示例：CSS_DB_READONLY_PWD=**** （放 ~/.workbuddy/credentials/，不提交）
conn = pymysql.connect(
    host='readonly-cluster-l3.mysql.rds.aliyuncs.com',
    port=3306, user='dev_readonly', password=os.environ.get('CSS_DB_READONLY_PWD'),
    charset='utf8mb4', connect_timeout=30, database='dospaas'
)
cur = conn.cursor()

cur.execute("""
    SELECT id, chan_pin_ming_cheng, chan_pin_xing_hao, chan_pin_sn_ma,
           sn_ma_zhao_pian, ocr_sn, input_time
    FROM dos_order_fu_wu_dan_chan_pin_ming_xi
    WHERE fu_wu_jie_guo = 'wanChengFuWu'
      AND sn_ma_zhao_pian IS NOT NULL
      AND ocr_sn IS NOT NULL
    ORDER BY id DESC
    LIMIT 10
""")

for row in cur.fetchall():
    rid, name, model, sn, photo_json, ocr_sn, t = row
    photos = json.loads(photo_json)
    print(f"ID={rid} | {name} {model} | SN={sn} | OCR={ocr_sn}")
    for p in photos:
        print(f"  Photo: {p['filePath']}")

cur.close(); conn.close()
```

### 关键字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| `fu_wu_jie_guo` | varchar | `wanChengFuWu` = 完成服务 |
| `sn_ma_zhao_pian` | json | SN 码照片，格式 `[{"fileName":"...","filePath":"...",...}]` |
| `ma_zhua_pai_zhao_pian` | json | SN 码抓拍照片（备用） |
| `ocr_sn` | varchar | 百度 OCR 已识别的 SN 码结果 |
| `chan_pin_sn_ma` | varchar | 系统记录的 SN 码（标准值） |

> ⚠️ 照片路径是相对路径，需要 CSS 登录态才能下载（`https://css.vanward.com` + path）。
> 照片直连（无 Token）返回 404，`/api/image` 接口需要 `Access-Token`。

---

## 最新突破（2026-06-05 15:40）

### 数据源发现
用户导出的 Excel 文件提供了**可直接访问的图片 API**，无需登录态！

**Excel 位置**：`E:\20250601SN 码照片以及百度 OCR 识别结果.xlsx`

**数据量**：9,756 条记录

**API URL 格式**：
```
https://css.vanward.com/myapi/admin/api/download?type=download&filePath=/public/order/order_fu_wu_dan_chan_pin_ming_xi/sn_ma_zhao_pian/2026/06/01/2026060122521000001.jpg
```

### 测试验证
```python
import requests

url = 'https://css.vanward.com/myapi/admin/api/download?type=download&filePath=/public/...'
headers = {'User-Agent': 'Mozilla/5.0...', 'Referer': 'https://css.vanward.com/'}
r = requests.get(url, headers=headers, timeout=15, verify=False)
# Status: 200, Content-Type: image/jpeg, Size: 128KB ✅ 成功
```

### 批量对比测试结果（暂停）
| 样本数 | 匹配数 | 匹配率 | 单张耗时 |
|--------|--------|--------|---------|
| 2/20 | 2/2 | **100%** | 225-287 秒 |

**样本详情**：
| 工单编号 | 百度 OCR | PaddleOCR | 置信度 | 耗时 | 匹配 |
|---------|----------|-----------|--------|------|------|
| AZ2026060121052393 | 251090002626102104010000026 | 251090002626102104010000026 | 100% | 225.4s | ✓ |
| AZ2026053120968484 | 266036000918000000102110123 | 266036000918000000102110123 | 100% | 287.4s | ✓ |

**结论**：
- ✅ PaddleOCR 准确率 **100%**（小样本）
- ⚠️ 速度太慢：单张 3-5 分钟（CPU 版 PaddlePaddle）
- ✅ 可用 Excel API 直接下载，无需登录态

**下一步建议**：
1. 先用现有数据决策：百度 OCR 95% + PaddleOCR 100%（2 样本）
2. 如需更大样本，建议用 GPU 服务器加速（目前 CPU 太慢）

**核心脚本**：
- `scripts/excel_compare.py` - 从 Excel 下载图片 + PaddleOCR 对比（已暂停）

---

## 已知问题与解决方案

### 问题 1：oneDNN 推理 bug

**现象：**
```
NotImplementedError: ConvertPirAttribute2RuntimeAttribute not support
[pir::ArrayAttribute<pir::DoubleAttribute>]
(at onednn_instruction.cc:118)
```

**原因：** PaddlePaddle 3.x CPU 版的 oneDNN 推理引擎不支持 PIR 格式的某些操作。PP-OCRv5 模型使用 PIR 格式。这是 PaddlePaddle >= 3.2 的已知回归问题。

**解决方案：** 在 `import paddleocr` 之前设置：
```python
os.environ['PADDLE_PDX_ENABLE_MKLDNN_BYDEFAULT'] = '0'
```

> 参考：[博客园文章](https://www.cnblogs.com/zmm521/p/18684355)

### 问题 2：沙盒禁止访问 C:\Users\209548\

**现象：** PaddleOCR/EasyOCR 尝试在 `C:\Users\209548\.paddlex` 或 `C:\Users\209548\.EasyOCR` 创建缓存目录时被沙盒拦截。

**解决方案：**
- PaddleOCR：设置 `PADDLE_PDX_CACHE_HOME` 指向 E 盘
- EasyOCR：设置 `model_storage_directory` 和 `user_network_directory` 参数

### 问题 3：参数名变更

**现象：** `ValueError: Unknown argument: log_level`

**原因：** PaddleOCR 3.6.0 去掉了 `log_level` 参数。

**解决方案：** 不使用 `log_level` 参数。`show_log` 和 `use_angle_cls` 也已废弃。

### 问题 4：OCRResult 对象结构

**现象：** `AttributeError: 'OCRResult' object has no attribute 'rec_texts'`

**原因：** OCRResult 是 dict-like 对象，不是普通对象。

**解决方案：** 使用字典语法：`r.get('rec_texts', [])` 而不是 `r.rec_texts`。

### 问题 5：内网 IP 不可达

**现象：** 连接 `192.168.99.94` 超时。

**原因：** 那是 CSS 内网数据库，沙盒环境无法直接访问。

**解决方案：** 使用阿里云 RDS 只读库 `readonly-cluster-l3.mysql.rds.aliyuncs.com`。

### 问题 6：CSS 系统 SN 码图片下载 404 — 已解决

**现象：**
```bash
# Python urllib 下载图片
HTTP Error 404: Not Found
```

**根本原因**：CSS 系统的图片存储在需登录态的私有服务器上，外部无法直连。

**解决方案**：使用用户导出的 Excel 文件中的 API URL 格式，可直接下载，无需登录态。

---

## 问题 7：满核 OCR 把机器卡死 —— 必须限速

**现象：**
批量识别几十张满版中文图片（如 PPT 截图、PDF 页面）时，PaddlePaddle CPU 推理默认占满所有核心，导致用户机器完全卡死，不得不强制停止任务。

**原因：**
PaddlePaddle CPU 后端默认使用全部可用的 OpenMP/MKL 线程；对高分辨率、文字密集的整页图片做检测+识别时，CPU 会被拉满。

**解决方案：**
严格限制线程数 + 降低进程优先级 + 复用 OCR 实例：

```python
import os, sys, ctypes

# 1. 限制 OpenMP / MKL 线程
os.environ['OMP_NUM_THREADS'] = '2'
os.environ['MKL_NUM_THREADS'] = '2'
os.environ['OPENBLAS_NUM_THREADS'] = '2'

# 2. 把当前进程降到 Windows IDLE 优先级（不卡前台）
try:
    ctypes.windll.kernel32.SetPriorityClass(-1, 0x00000040)  # IDLE_PRIORITY_CLASS
except Exception:
    pass

# 3. 限制 Paddle 内部线程
import paddle
paddle.set_num_threads(2)

from paddleocr import PaddleOCR

# 4. 复用同一个实例，不要每张图都初始化
ocr = PaddleOCR(lang='ch')
for img in imgs:
    result = ocr.predict(img)
```

**推荐做法：**
- 单任务最多只跑 **1–2 张** 高分辨率整页图并行，其余排队；
- 把批量 OCR 放到后台，并告知用户"机器会慢一点但不会卡死"；
- 对超过 20 张的整版文档，优先考虑 MinerU 等带版面分析的文档 OCR，或切换至多模态模型直接读图。

---

## 维护操作

### 清理模型缓存

```powershell
# 模型缓存位置
C:\Users\209548\WorkBuddy\2026-06-04-09-38-42\e\workbuddy-paddle\models\.paddlex\

# 删除后重新下载（下次使用自动触发）
rm -r .../models/.paddlex/official_models/
```

### 更新依赖

```powershell
$PY = "C:\Users\209548\.workbuddy\binaries\python\versions\3.13.12\python.exe"
& $PY -m pip install --upgrade paddlepaddle paddleocr -i https://pypi.tuna.tsinghua.edu.cn/simple
```

---

*2026-06-05 | PaddleOCR 3.6.0 + PaddlePaddle 3.3.1 CPU | E 盘部署 | 评估结论：CPU 太慢，不建议商用*

*2026-07-15 更新：新增"满核 OCR 卡死"限速方案（问题 7），避免批量识别时占满 CPU。*

> 外部数据处理规则（OCR 结果→外部来源标记）参见 `../shared/external-data-defense.md`



---

------

------

## 请勿使用

- 请勿用于非 CSS 售后系统的同类业务判断。
- 请勿用于实时数据查询（此技能聚焦规则/方案/流程说明）。

## 使用示例

**示例 1：规则查询**
用户："CSS有什么规则？"
→ 技能应回答：读取该业务的规则配置和流程说明，按业务逻辑输出。

**示例 2：问题排查**
用户："CSS遇到异常怎么办？"
→ 技能应回答：按该业务的异常处理流程逐步排查。

---
