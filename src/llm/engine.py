"""LLM引擎"""
from typing import Optional, List, Dict, Iterator
from .ollama_client import OllamaClient
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))
from utils.logger import get_logger


class LLMEngine:
    """LLM对话引擎"""
    
    def __init__(
        self,
        model: str = "qwen3:0.6b",
        base_url: str = "http://localhost:11434",
        temperature: float = 0.7,
        max_tokens: int = 1000,
        timeout: int = 60,
    ):
        """初始化LLM引擎
        
        Args:
            model: 模型名称
            base_url: Ollama服务地址
            temperature: 温度参数
            max_tokens: 最大token数
            timeout: 请求超时时间
        """
        self.logger = get_logger("LLMEngine")
        self.client = OllamaClient(
            base_url=base_url,
            model=model,
            timeout=timeout,
        )
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.logger.info(f"LLM引擎初始化完成: {model}")
    
    def chat(
        self,
        message: str,
        context: Optional[List[Dict[str, str]]] = None,
    ) -> str:
        """单次对话
        
        Args:
            message: 用户消息
            context: 对话上下文
            
        Returns:
            LLM回复文本
        """
        self.logger.debug(f"用户消息: {message}")
        response = self.client.chat(
            message=message,
            context=context,
            stream=False,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        self.logger.debug(f"LLM回复: {response[:100]}...")
        return response
    
    def stream_chat(
        self,
        message: str,
        context: Optional[List[Dict[str, str]]] = None,
    ) -> Iterator[str]:
        """流式对话
        
        Args:
            message: 用户消息
            context: 对话上下文
            
        Yields:
            LLM回复的文本片段
        """
        self.logger.debug(f"用户消息（流式）: {message}")
        for chunk in self.client.stream_chat(
            message=message,
            context=context,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        ):
            yield chunk
    
    def update_context(self, messages: List[Dict[str, str]]):
        """更新对话上下文（此方法主要用于兼容性，实际上下文由ConversationManager管理）"""
        self.logger.debug(f"更新上下文，消息数: {len(messages)}")
        # 上下文由ConversationManager管理，这里只是日志记录

