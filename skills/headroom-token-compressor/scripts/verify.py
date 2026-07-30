#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证 headroom-token-compressor skill 是否正常工作
"""
import sys
import os

sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\headroom-token-compressor\scripts')

# 配置 API
os.environ['OPENAI_API_KEY'] = '2pgjqUqbUMr9T4gY8IyKyTiaLbUaxs78cOQaBAynRYqWT8TE281rRI8JB1CfQ73gM'
os.environ['OPENAI_API_BASE'] = 'https://api.stepfun.com/v1'

from compress import TokenCompressor

# 测试文本（足够长以触发压缩）
test_text = """
# AI 巡检系统运行报告

## 一、巡检概况
本次 AI 巡检于 2026 年 6 月 22 日 10:00 自动启动，共执行 37 项检查规则，
涵盖结算规则（R04-R13）、工单流转规则（R01-R03/R06/R11）、SN 码管理、
配件管理四大模块。巡检对象为 CSS 售后系统全量数据（1,250 万行历史记录）。

## 二、检查结果汇总
| 规则编号 | 规则名称 | 检查项 | 异常数 | 严重程度 | 处理建议 |
|---------|---------|--------|--------|---------|---------|
| R04-01 | 远程费重复检测 | 师傅+手机号+完工日+乡镇四级地址 | 23 | 高 | 核实重复订单 |
| R11-01 | SN码重复安装 | 同一SN码多次安装 | 5 | 高 | 拦截重复安装 |
| R06-02 | 配件超量申请 | 单次申请超过月度限额 | 2 | 中 | 审核配件申请 |
| R05-03 | 保险费异常 | 保险金额与产品不匹配 | 0 | - | 无异常 |
| R07-01 | 服务费超标 | 服务费超过标准费率 | 0 | - | 无异常 |

## 三、详细分析
### 3.1 远程费重复检测（R04-01）
检测逻辑：以师傅姓名、手机号、完工日期、省市区乡镇四级地址为分组键，
统计同一分组下的订单数量。若订单数 > 1 且总远程费 > 100 元，则标记为疑似重复收费。

检测结果：
- 涉及师傅：12 人
- 涉及订单：47 个
- 涉及总金额：¥15,680.00
- 疑似重复收费：3 起，金额 ¥1,450.00

典型案例：
1. 张师傅（13800138000），2026-06-15，广东省佛山市顺德区大良街道
   订单 CSS202406150001/002/003，远程费合计 ¥450.00
   分析：同一师傅同一地址同一日产生 3 个订单，疑似重复提交

2. 李师傅（13900139000），2026-06-14，广东省广州市天河区天河街道
   订单 CSS202406140001/002，远程费合计 ¥380.00
   分析：同一师傅同一地址同一日产生 2 个订单，疑似重复提交

3. 王师傅（13700137000），2026-06-14，广东省深圳市南山区南山街道
   订单 CSS202406140003/004/005，远程费合计 ¥620.00
   分析：同一师傅同一地址同一日产生 3 个订单，疑似重复提交

### 3.2 SN 码重复安装检测（R11-01）
检测逻辑：统计同一 SN 码在系统中的安装记录数量，若安装次数 > 1，
则标记为重复安装。

检测结果：
- 涉及 SN 码：5 个
- 涉及订单：5 个
- 涉及机器：5 台

典型案例：
1. SN: VS202406150001，安装日期 2026-06-15，师傅：张师傅
   该 SN 码已被安装 2 次，第二次安装订单号 CSS202406150002
   分析：可能为系统录入错误或师傅重复安装

### 3.3 配件超量申请检测（R06-02）
检测逻辑：统计师傅单次配件申请数量，若超过该配件月度限额，
则标记为超量申请。

检测结果：
- 涉及申请单：2 个
- 涉及配件：3 个
- 超量比例：平均 150%

典型案例：
1. 申请单号：PJ202406150001，师傅：张师傅
   申请配件：燃气阀（限额 5 个/月），本次申请 8 个
   分析：超量 60%，需审核申请原因

## 四、巡检结论与建议
1. 本次巡检共发现 30 条异常记录，其中高严重程度 28 条，中严重程度 2 条
2. 建议优先处理远程费重复和 SN 码重复安装问题
3. 建议优化配件申请流程，增加系统级超量拦截
4. 建议财务部门核实重复收费订单，追回多收费用
5. 本次巡检耗时 19 秒，较人工巡检效率提升 99%
"""

print("=" * 60)
print("验证 headroom-token-compressor skill")
print("=" * 60)

compressor = TokenCompressor(model="step-3.7-flash")

print("\n测试 compress_text:")
result = compressor.compress_text(test_text, aggressive=True)
if result["success"]:
    print(f"✅ 压缩成功")
    print(f"   原始: {result['original_length']} 字符, {result['original_tokens']} tokens")
    print(f"   压缩后: {result['compressed_length']} 字符, {result['compressed_tokens']} tokens")
    print(f"   压缩率: {result['compression_ratio']:.1f}%")
    print(f"   Token 节省: {result['token_savings']:.1f}%")
    print(f"\n压缩后内容预览:")
    print(result['compressed_text'][:300])
else:
    print(f"❌ 压缩失败: {result.get('error', 'Unknown error')}")

print("\n" + "=" * 60)
print("验证完成")
