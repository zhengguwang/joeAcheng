---
name: settlement-similar-address-clustering
description: CSS售后结算数据 — 相似地址聚合分析。基于零售/工程结算汇总CSV，对同一网点的不同工单进行模糊地址匹配聚类，当同一相似地址簇的产品数量合计≥100且至少有2个不同工单时标记高亮。输出3个Sheet的Excel文件。触发词：相似地址聚合、地址聚类、同一网点不同工程合并、批量安装地址去重、标黄相似地址。
agent_created: true
version: 1.0.0
trigger_words:
- settlement
- similar
- address
- clustering
- 结算分析
- 费用管理
- 扣罚规则
update_date: '2026-06-30'
last_verified: '2026-06-30'
data_source: settlement-similar-address-clustering | 2026-06-30
---

# Settlement Similar Address Clustering

## Overview

基于CSS售后系统的零售结算汇总和工程结算汇总CSV文件，对同一网点下不同工单的地址进行模糊匹配聚类，找出相似地址的批量安装记录。当满足条件时（同一地址簇的产品数量合计≥100且至少有2个不同工单），对相关行进行黄色高亮标记。

输出一个包含3个Sheet的Excel文件：
1. **工程-相似地址聚合** — 仅工程单数据
2. **零售-相似地址聚合** — 仅零售单数据
3. **合并-相似地址聚合** — 工程+零售合并，带"来源"列区分

## 输入要求

- **两个CSV文件**（utf-8-sig编码，含BOM）：
  - 工程单汇总：列名为 `网点名称, 工单编号, 客户电话, 客户地址, 详细地址, 安装日期, 安装数量, 应结服务费, 实结服务费`
  - 零售单汇总：列名为 `网点名称(服务商), 工单编号, 客户电话, 客户地址, 详细地址, 安装日期, 安装数量, 应结服务费, 实结服务费`
- 两个文件路径通过全局变量 `LATEST_RETAIL` 和 `LATEST_ENG` 指定

## 工作流程

### Step 1: 确定输入文件路径

找到 `output/` 目录下最新的CSV文件。通常遵循命名模式：
- `零售单汇总_YYYYMMDD_HHMMSS.csv`
- `工程单汇总_YYYYMMDD_HHMMSS.csv`

### Step 2: 加载数据

用 `csv.reader` 读取两个CSV（`utf-8-sig` 编码），提取表头。

### Step 3: 地址标准化和相似度计算

```python
# 标准化：去除空白、分隔符
normalize(s):
  s.strip → re.sub(r'\s+', '') → 移除/、\、·

# 提取详细地址（'|'后面的部分）
get_detail_addr(full_addr):
  如果有'|'，取后半部分 → normalize
```

两种聚类算法，按数据量自动切换：

#### 小规模（网点行数≤50）：SequenceMatcher
```python
addr_sim(a, b):
  get_detail_addr(a) vs get_detail_addr(b) → SequenceMatcher.ratio
  threshold ≥ 0.65 → 判定为相似
```

#### 大规模（网点行数>50）：4-gram倒排索引
```python
cluster_addresses_fast(addresses, threshold=3):
  1. 对每个地址的详细部分提取所有4-gram子串
  2. 构建子串→地址索引的倒排索引
  3. 共享≥3个不同4-gram的两个地址 → 判定为相似（Union-Find合并）
```

### Step 4: 聚类和标记逻辑

每个网点内独立聚类。对每个聚类簇：
1. 计算簇内所有行的 `安装数量` 合计
2. 统计簇内 **不同工单编号** 的数量
3. 标记条件：`合计数量 ≥ 100` **且** `不同工单数 ≥ 2`
4. 满足条件的行在写入Excel时用黄色背景（`FFFF00`）填充

不满足条件的行正常写入，不标色。

### Step 5: 排序

每个Sheet按以下字段升序排列：
1. `网点名称`
2. `客户地址`
3. `详细地址`
4. `安装日期`（如为日期区间"YYYY-MM-DD ~ YYYY-MM-DD"，取起始日期排序）

### Step 6: 输出Excel

- 使用 `openpyxl`
- 表头：深蓝色背景（`4472C4`）+ 白色粗体字
- 数据行：`thin` 边框
- 符合条件的行：黄色背景（`FFFF00`）
- 自动列宽（中文字符按2倍宽度计算，最大80字符）
- 冻结首行

## 可复用脚本

`scripts/similar_address_cluster.py` — 完整的处理脚本，包含所有逻辑。
直接运行即可生成3个Sheet的Excel输出文件。

使用方法：
```bash
python scripts/similar_address_cluster.py
```

脚本会自动读取 `output/` 目录下最新的 `零售单汇总_*.csv` 和 `工程单汇总_*.csv` 进行处理。

## 注意事项

- 不要将单个工单的高数量标黄（必须存在多个不同工单）
- 不要修改原始CSV数据，只读不写
- Excel输出文件保存在 `output/` 目录下，命名格式 `相似地址聚合_YYYYMMDD_HHMMSS.xlsx`