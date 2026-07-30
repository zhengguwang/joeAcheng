#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Headroom Token 压缩核心脚本
支持 Library / Proxy / MCP Server 三种模式
"""
import os
import sys
import json
from typing import Optional, Dict, Any, List

# 确保 UTF-8 编码
if sys.platform == 'win32':
    sys.stdout = open(sys.stdout.fileno(), mode='w', encoding='utf-8', buffering=1)

from headroom import compress, CompressConfig


class TokenCompressor:
    """Token 压缩器封装类"""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        api_base: Optional[str] = None,
        model: str = "step-3.7-flash",
        target_ratio: float = 0.5,
        protect_recent: int = 1,
    ):
        """
        初始化压缩器
        
        Args:
            api_key: API Key，默认从环境变量读取
            api_base: API Base URL，默认从环境变量读取
            model: 使用的模型名称
            target_ratio: 目标压缩比例（0-1）
            protect_recent: 保护最近 N 条消息不压缩
        """
        # 配置环境变量
        if api_key:
            os.environ.setdefault('OPENAI_API_KEY', api_key)
        if api_base:
            os.environ.setdefault('OPENAI_API_BASE', api_base)
            
        self.model = model
        self.target_ratio = target_ratio
        self.protect_recent = protect_recent
        
    def compress_text(self, text: str, aggressive: bool = False) -> Dict[str, Any]:
        """
        压缩单段文本
        
        Args:
            text: 待压缩的文本
            aggressive: 是否启用激进压缩（target_ratio=0.3）
            
        Returns:
            包含原始文本、压缩后文本、压缩率、token 统计的字典
        """
        messages = [{"role": "user", "content": text}]
        
        config = CompressConfig(
            compress_user_messages=True,
            target_ratio=0.3 if aggressive else self.target_ratio,
            protect_recent=self.protect_recent,
        )
        
        try:
            result = compress(
                messages=messages,
                model=self.model,
                model_limit=200000,
                optimize=True,
                config=config
            )
            
            compressed = result.messages[-1]["content"]
            original_tokens = result.tokens_before
            compressed_tokens = result.tokens_after
            compression_ratio = result.compression_ratio
            
            return {
                "success": True,
                "original_text": text,
                "compressed_text": compressed,
                "original_length": len(text),
                "compressed_length": len(compressed),
                "original_tokens": original_tokens,
                "compressed_tokens": compressed_tokens,
                "compression_ratio": compression_ratio * 100,
                "token_savings": compression_ratio * 100,
                "transforms_applied": result.transforms_applied,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "original_text": text,
            }
    
    def compress_messages(self, messages: List[Dict[str, str]], aggressive: bool = False) -> Dict[str, Any]:
        """
        压缩消息列表（用于对话历史）
        
        Args:
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}]
            aggressive: 是否启用激进压缩
            
        Returns:
            包含压缩后消息列表和统计信息的字典
        """
        config = CompressConfig(
            compress_user_messages=True,
            compress_assistant_messages=True,
            target_ratio=0.3 if aggressive else self.target_ratio,
            protect_recent=self.protect_recent,
        )
        
        try:
            result = compress(
                messages=messages,
                model=self.model,
                model_limit=200000,
                optimize=True,
                config=config
            )
            
            original_tokens = result.tokens_before
            compressed_tokens = result.tokens_after
            compression_ratio = result.compression_ratio
            
            return {
                "success": True,
                "compressed_messages": result.messages,
                "original_message_count": len(messages),
                "compressed_message_count": len(result.messages),
                "original_tokens": original_tokens,
                "compressed_tokens": compressed_tokens,
                "token_savings": compression_ratio * 100,
                "transforms_applied": result.transforms_applied,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "original_messages": messages,
            }
    
    def compress_sql_output(self, sql_text: str) -> Dict[str, Any]:
        """
        专门压缩 SQL 查询结果
        
        Args:
            sql_text: SQL 查询结果文本
            
        Returns:
            压缩结果字典
        """
        # SQL 压缩使用较保守的比例，保留关键信息
        messages = [{"role": "user", "content": f"压缩以下 SQL 查询结果，保留所有关键数据（订单号、金额、异常数）：\n\n{sql_text}"}]
        
        config = CompressConfig(
            compress_user_messages=True,
            target_ratio=0.6,  # SQL 保留更多信息
            protect_recent=1,
        )
        
        try:
            result = compress(
                messages=messages,
                model=self.model,
                model_limit=200000,
                optimize=True,
                config=config
            )
            
            compressed = result.messages[-1]["content"]
            original_tokens = result.tokens_before
            compressed_tokens = result.tokens_after
            compression_ratio = result.compression_ratio
            
            return {
                "success": True,
                "original_text": sql_text,
                "compressed_text": compressed,
                "original_length": len(sql_text),
                "compressed_length": len(compressed),
                "original_tokens": original_tokens,
                "compressed_tokens": compressed_tokens,
                "compression_ratio": compression_ratio * 100,
                "token_savings": compression_ratio * 100,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "original_text": sql_text,
            }
    
    def compress_log_file(self, log_text: str) -> Dict[str, Any]:
        """
        专门压缩日志文件
        
        Args:
            log_text: 日志文本
            
        Returns:
            压缩结果字典
        """
        messages = [{"role": "user", "content": f"压缩以下日志，只保留关键事件和错误信息：\n\n{log_text}"}]
        
        config = CompressConfig(
            compress_user_messages=True,
            target_ratio=0.4,
            protect_recent=1,
        )
        
        try:
            result = compress(
                messages=messages,
                model=self.model,
                model_limit=200000,
                optimize=True,
                config=config
            )
            
            compressed = result.messages[-1]["content"]
            original_tokens = result.tokens_before
            compressed_tokens = result.tokens_after
            compression_ratio = result.compression_ratio
            
            return {
                "success": True,
                "original_text": log_text,
                "compressed_text": compressed,
                "original_length": len(log_text),
                "compressed_length": len(compressed),
                "original_tokens": original_tokens,
                "compressed_tokens": compressed_tokens,
                "compression_ratio": compression_ratio * 100,
                "token_savings": compression_ratio * 100,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "original_text": log_text,
            }


def main():
    """CLI 入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Headroom Token 压缩工具")
    parser.add_argument("input_file", help="输入文件路径（留空则从 stdin 读取）")
    parser.add_argument("-o", "--output", help="输出文件路径（留空则输出到 stdout）")
    parser.add_argument("--model", default="step-3.7-flash", help="使用的模型")
    parser.add_argument("--ratio", type=float, default=0.5, help="目标压缩比例")
    parser.add_argument("--aggressive", action="store_true", help="激进压缩模式")
    parser.add_argument("--type", choices=["auto", "sql", "log", "text"], default="auto", help="内容类型")
    
    args = parser.parse_args()
    
    # 读取输入
    if args.input_file:
        with open(args.input_file, 'r', encoding='utf-8') as f:
            text = f.read()
    else:
        text = sys.stdin.read()
    
    # 创建压缩器
    compressor = TokenCompressor(
        model=args.model,
        target_ratio=args.ratio,
    )
    
    # 根据类型选择压缩方法
    if args.type == "sql":
        result = compressor.compress_sql_output(text)
    elif args.type == "log":
        result = compressor.compress_log_file(text)
    else:
        result = compressor.compress_text(text, aggressive=args.aggressive)
    
    # 输出结果
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
