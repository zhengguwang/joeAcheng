#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Compression Middleware - 为所有 Skill 提供统一的 Token 压缩能力
"""
import os
import sys
import json
from typing import Optional, Dict, Any, List, Callable
from functools import wraps

# 确保 UTF-8 编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 导入 headroom 压缩器
sys.path.insert(0, r'C:\Users\209548\.workbuddy\skills\headroom-token-compressor\scripts')
from compress import TokenCompressor


class CompressionConfig:
    """压缩配置类"""
    
    def __init__(
        self,
        model: str = "step-3.7-flash",
        target_ratio: float = 0.5,
        threshold: int = 1000,
        token_threshold: int = 500,
        protect_recent: int = 1,
        aggressive: bool = False,
        exclude_types: List[str] = None,
    ):
        self.model = model
        self.target_ratio = target_ratio
        self.threshold = threshold
        self.token_threshold = token_threshold
        self.protect_recent = protect_recent
        self.aggressive = aggressive
        self.exclude_types = exclude_types or [
            '.py', '.js', '.ts', '.java', '.go', '.rs', '.c', '.cpp',
            '.yaml', '.yml', '.json', '.toml', '.ini', '.cfg',
            '.png', '.jpg', '.jpeg', '.gif', '.pdf', '.zip', '.exe',
            '.mp4', '.mp3', '.wav',
        ]


def get_compressor(config: Optional[CompressionConfig] = None) -> TokenCompressor:
    """
    获取压缩器实例
    
    Args:
        config: 压缩配置，如果为 None 则使用默认配置
        
    Returns:
        TokenCompressor 实例
    """
    if config is None:
        config = CompressionConfig()
    
    return TokenCompressor(
        model=config.model,
        target_ratio=config.target_ratio,
        protect_recent=config.protect_recent,
    )


def should_compress(text: str, config: Optional[CompressionConfig] = None) -> bool:
    """
    判断文本是否需要压缩
    
    Args:
        text: 待检查的文本
        config: 压缩配置
        
    Returns:
        是否需要压缩
    """
    if not text or not isinstance(text, str):
        return False
    
    if config is None:
        config = CompressionConfig()
    
    # 检查长度
    if len(text) < config.threshold:
        return False
    
    # 检查文件类型（如果 text 像文件路径）
    if any(text.strip().endswith(ext) for ext in config.exclude_types):
        return False
    
    return True


def compress_if_needed(
    text: str, 
    compressor: Optional[TokenCompressor] = None,
    config: Optional[CompressionConfig] = None,
    aggressive: bool = False,
) -> str:
    """
    智能压缩：检查长度，必要时压缩，不需要时返回原文
    
    Args:
        text: 待压缩的文本
        compressor: 压缩器实例，如果为 None 则自动创建
        config: 压缩配置
        aggressive: 是否启用激进压缩
        
    Returns:
        压缩后的文本或原文
    """
    if not should_compress(text, config):
        return text
    
    if compressor is None:
        compressor = get_compressor(config)
    
    try:
        result = compressor.compress_text(text, aggressive=aggressive)
        if result["success"]:
            return result["compressed_text"]
    except Exception as e:
        print(f"[compression-middleware] 压缩失败: {e}")
    
    return text


class CompressionContext:
    """压缩上下文管理器"""
    
    def __init__(
        self,
        threshold: int = 1000,
        auto_compress: bool = True,
        config: Optional[CompressionConfig] = None,
    ):
        self.threshold = threshold
        self.auto_compress = auto_compress
        self.config = config or CompressionConfig()
        self.compressor = get_compressor(self.config)
        self._compressed_count = 0
        self._total_chars_saved = 0
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            print(f"[compression-middleware] 上下文退出: 压缩 {self._compressed_count} 次, 节省 {self._total_chars_saved} 字符")
    
    def compress(self, text: str, aggressive: bool = False) -> str:
        """压缩文本并记录统计"""
        original_len = len(text)
        compressed = compress_if_needed(text, self.compressor, self.config, aggressive)
        
        if compressed != text:
            self._compressed_count += 1
            self._total_chars_saved += original_len - len(compressed)
        
        return compressed
    
    def get_stats(self) -> Dict[str, int]:
        """获取压缩统计"""
        return {
            "compressed_count": self._compressed_count,
            "total_chars_saved": self._total_chars_saved,
        }


def compress_output(threshold: int = 1000, ratio: float = 0.5, aggressive: bool = False):
    """
    装饰器：自动压缩函数返回值
    
    Args:
        threshold: 字符数阈值
        ratio: 目标压缩比例
        aggressive: 是否激进压缩
        
    Example:
        @compress_output(threshold=2000, ratio=0.3)
        def generate_report():
            return long_report_text
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            
            # 只处理字符串返回值
            if isinstance(result, str):
                config = CompressionConfig(
                    threshold=threshold,
                    target_ratio=ratio,
                    aggressive=aggressive,
                )
                return compress_if_needed(result, config=config)
            
            return result
        
        return wrapper
    return decorator


# ===== 便捷函数 =====

def compress_tool_output(output: str, tool_name: str = "") -> str:
    """
    压缩工具输出（用于 Skill 的工具调用）
    
    Args:
        output: 工具原始输出
        tool_name: 工具名称（用于日志）
        
    Returns:
        压缩后的输出
    """
    if should_compress(output):
        compressor = get_compressor()
        result = compressor.compress_text(output)
        if result["success"]:
            print(f"[compression-middleware] 压缩工具输出 [{tool_name}]: {result['compression_ratio']:.1f}%")
            return result["compressed_text"]
    return output


def compress_report(report: str, aggressive: bool = True) -> str:
    """
    压缩报告文本（专用函数，更激进的压缩）
    
    Args:
        report: 报告文本
        aggressive: 是否激进压缩
        
    Returns:
        压缩后的报告
    """
    config = CompressionConfig(
        target_ratio=0.3,
        threshold=500,
        aggressive=aggressive,
    )
    return compress_if_needed(report, config=config)


def compress_sql(sql_output: str) -> str:
    """
    压缩 SQL 查询结果（专用函数）
    
    Args:
        sql_output: SQL 输出文本
        
    Returns:
        压缩后的 SQL 输出
    """
    config = CompressionConfig(
        target_ratio=0.6,  # SQL 保留更多信息
        threshold=500,
    )
    return compress_if_needed(sql_output, config=config)


def compress_logs(log_text: str) -> str:
    """
    压缩日志文本（专用函数）
    
    Args:
        log_text: 日志文本
        
    Returns:
        压缩后的日志
    """
    config = CompressionConfig(
        target_ratio=0.4,
        threshold=500,
    )
    return compress_if_needed(log_text, config=config)


if __name__ == "__main__":
    # 测试代码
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

## 四、巡检结论与建议
1. 本次巡检共发现 30 条异常记录，其中高严重程度 28 条，中严重程度 2 条
2. 建议优先处理远程费重复和 SN 码重复安装问题
3. 建议优化配件申请流程，增加系统级超量拦截
4. 本次巡检耗时 19 秒，较人工巡检效率提升 99%
"""
    
    print("=" * 60)
    print("Compression Middleware 测试")
    print("=" * 60)
    
    # 测试 1: 基础压缩
    print("\n【测试 1】基础压缩")
    result = compress_if_needed(test_text)
    print(f"原始: {len(test_text)} 字符")
    print(f"压缩后: {len(result)} 字符")
    print(f"压缩率: {(1 - len(result)/len(test_text))*100:.1f}%")
    
    # 测试 2: 报告压缩
    print("\n【测试 2】报告压缩（激进模式）")
    result = compress_report(test_text, aggressive=True)
    print(f"原始: {len(test_text)} 字符")
    print(f"压缩后: {len(result)} 字符")
    print(f"压缩率: {(1 - len(result)/len(test_text))*100:.1f}%")
    
    # 测试 3: 装饰器
    print("\n【测试 3】装饰器模式")
    @compress_output(threshold=500, ratio=0.3)
    def generate_report():
        return test_text
    
    result = generate_report()
    print(f"原始: {len(test_text)} 字符")
    print(f"压缩后: {len(result)} 字符")
    print(f"压缩率: {(1 - len(result)/len(test_text))*100:.1f}%")
    
    print("\n" + "=" * 60)
    print("测试完成")
