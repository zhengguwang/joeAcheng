---
name: drawio-parser
version: 1.0.0
description: 解析 drawio 流程图文件（HTML 格式），提取节点、边和流程关系
trigger_words:
  - drawio
  - 流程图
  - 流程图解析
  - 流程节点
  - 业务流程图
  - 流程梳理
agent_created: true
update_date: 2026-06-08
data_source: CSS 售后系统项目 | 2026-06-08
last_verified: 2026-06-09
---

# drawio 流程图解析 Skill

> 用于解析系统导出的 drawio 流程图 HTML 文件，提取节点、边、流程关系

---

## 概述

本 Skill 用于解析 drawio 导出的 HTML 格式流程图文件，提取完整的节点和边关系，支持：
- 提取所有节点（状态节点、审批节点、排他分支等）
- 提取所有边（流程连线、条件分支）
- 识别节点类型和属性
- 支持复杂压缩编码的 drawio 文件（base64 + zlib）

---

## 技术原理

### drawio 文件结构

drawio 导出的 HTML 文件采用以下编码方式：
1. **第一层**：JSON 格式，包含 `xml` 字段
2. **第二层**：Base64 编码的压缩 XML
3. **第三层**：Zlib 压缩的 URL 编码 XML

### 解压流程

```
HTML 文件 → 提取 data-mxgraph → JSON 解析 → Base64 解码 → Zlib 解压 → URL 解码 → XML 解析
```

---

## 完整解析代码

```python
import re
import html
import json
import xml.etree.ElementTree as ET
import base64
import zlib
from urllib.parse import unquote

def parse_drawio_file(file_path):
    """
    解析 drawio 流程图文件，提取节点和边
    
    Args:
        file_path: drawio HTML 文件路径
    
    Returns:
        nodes: 节点列表 [(id, value), ...]
        edges: 边列表 [(source_id, target_id, value), ...]
    """
    
    # 1. 读取 HTML 文件
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 2. 提取 data-mxgraph 中的 JSON
    m = re.search(r'data-mxgraph="([^"]+)"', content)
    if not m:
        raise ValueError("未找到 data-mxgraph 字段")
    
    raw = m.group(1)
    decoded = html.unescape(raw)
    
    # 3. 解析 JSON
    data = json.loads(decoded)
    xml_str = data.get('xml', '')
    
    # 4. 解析 XML 获取 diagram 内容
    root = ET.fromstring(xml_str)
    diagram = root.find('diagram')
    
    if diagram is None:
        raise ValueError("未找到 diagram 节点")
    
    # 5. Base64 解码
    decoded_bytes = base64.b64decode(diagram.text)
    
    # 6. Zlib 解压（关键：使用 -15 窗口大小）
    decompressed = zlib.decompress(decoded_bytes, -15).decode('utf-8')
    
    # 7. URL 解码
    actual_xml = unquote(decompressed)
    
    # 8. 解析 XML 提取节点和边
    inner_root = ET.fromstring(actual_xml)
    cells = inner_root.findall('.//mxCell')
    
    nodes = []
    edges = []
    
    for cell in cells:
        cid = cell.get('id')
        parent = cell.get('parent')
        
        # 判断是节点还是边
        is_edge = cell.get('edge') == '1'
        
        if is_edge:
            # 提取边的信息
            source = cell.get('source')
            target = cell.get('target')
            value = cell.get('value', '')
            
            edges.append((cid, source, target, value))
        else:
            # 提取节点信息
            value = cell.get('value', '')
            style = cell.get('style', '')
            
            # 解析节点属性
            node_type = extract_node_type(style)
            
            nodes.append({
                'id': cid,
                'value': value,
                'style': style,
                'type': node_type,
                'parent': parent
            })
    
    return nodes, edges

def extract_node_type(style):
    """
    根据 style 提取节点类型
    
    Args:
        style: mxCell 的 style 属性
    
    Returns:
        节点类型：'state'/'approval'/'decision'/'start'/'end'
    """
    if 'start' in style.lower():
        return 'start'
    elif 'end' in style.lower():
        return 'end'
    elif 'decision' in style.lower() or 'diamond' in style.lower():
        return 'decision'
    elif 'approval' in style.lower() or '审批' in style:
        return 'approval'
    else:
        return 'state'

# 使用示例
if __name__ == '__main__':
    nodes, edges = parse_drawio_file('E:/服务单.drawio.html')
    
    print(f"节点数：{len(nodes)}")
    print(f"边数：{len(edges)}")
    
    # 统计节点类型
    from collections import Counter
    types = Counter(n['type'] for n in nodes)
    print("节点类型分布:", types)
    
    # 输出节点信息
    for node in nodes:
        print(f"{node['id']}: {node['value']} ({node['type']})")
    
    # 输出边信息
    for edge in edges:
        print(f"{edge[1]} → {edge[2]}")
```

---

## 解析结果示例

### CSS 服务单流程解析结果

**文件**: `E:\服务单.drawio.html`

**提取结果**:
- 节点数：164
- 边数：163
- 状态节点：34 个
- 审批节点：4 个（R11/R12/R21/R22）
- 排他分支：多个

### 节点类型分布

| 类型 | 数量 | 说明 |
|------|:--:|------|
| 状态节点 | 34 | 001-033 等编号状态 |
| 审批节点 | 4 | R11/R12（安装维修退回）、R21/R22（退换机退回） |
| 开始节点 | 1 | 建单 |
| 结束节点 | 1 | 完结 |
| 排他分支 | 多 | 条件分流点 |

---

## 流程阶段分组

基于解析结果，可将流程分为 9 个阶段：

| 阶段 | 节点数 | 核心内容 |
|------|:--:|---------|
| 建单分流 | 7 | 001→6 路排他拆分 |
| 网点派工 | 1 | 004→5 路分流 |
| 师傅预约 | 1 | 005→5 路分流 |
| 上门打卡 | 1 | 007→5 路分流 |
| 师傅完工 | 1 | 009→8 路分流（最复杂） |
| 审核审批 | 5 | 029-030-033+R11/R12/R21/R22 |
| 回访完结 | 6 | 008 多渠道汇入→完结 |
| 退换机子流程 | 12 | 013→024 全链路 |
| 取消/付款 | 4 | 027-028 取消 + 032 付款 |

---

## 关键问题与解决方案

### 问题 1：JSON 解析失败

**原因**：HTML 中的 data-mxgraph 值包含特殊字符

**解决**：使用 `html.unescape()` 解码特殊字符

### 问题 2：压缩内容无法解码

**原因**：未正确处理 zlib 窗口大小

**解决**：使用 `zlib.decompress(decoded_bytes, -15)`，-15 表示原始数据流（无 header/footer）

### 问题 3：中文乱码

**原因**：URL 编码未解码

**解决**：使用 `unquote()` 进行 URL 解码

---

## 使用场景

1. **业务流程梳理**：从 drawio 流程图提取完整流程
2. **开发文档生成**：基于解析结果生成业务文档
3. **流程对比分析**：对比不同版本的流程图
4. **节点关系分析**：分析节点依赖和流转关系

---

## 注意事项

1. **文件大小限制**：超大流程图（>1000 节点）可能需要分块处理
2. **编码问题**：确保文件为 UTF-8 编码
3. **版本兼容**：不同版本的 drawio 可能有不同的编码格式
4. **权限问题**：确保有文件读取权限

---

## 关联文件

- `CSS 服务单_业务流程与数据交互文档.md` - 完整业务流程文档
- `服务单业务流程_完整版.xlsx` - Excel 流程表
- `parse_drawio.py` - 解析脚本

---

*版本信息 | 更新日*  
v1.0.0 | 2026-06-08



---

------

------

---
