"""Ollama客户端"""
import requests
from typing import Optional, List, Dict, Iterator
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))
from utils.logger import get_logger


class OllamaClient:
    """Ollama API客户端"""
    
    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "qwen3:0.6b",
        timeout: int = 60,
    ):
        """初始化Ollama客户端
        
        Args:
            base_url: Ollama服务地址
            model: 模型名称
            timeout: 请求超时时间
        """
        self.logger = get_logger("OllamaClient")
        self.base_url = base_url.rstrip('/')
        self.model = model
        self.timeout = timeout
        self.chat_url = f"{self.base_url}/api/chat"
        self.generate_url = f"{self.base_url}/api/generate"
    
    def chat(
        self,
        message: str,
        context: Optional[List[Dict[str, str]]] = None,
        stream: bool = False,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> str:
        """单次对话
        
        Args:
            message: 用户消息
            context: 对话上下文，格式: [{"role": "user", "content": "..."}, ...]
            stream: 是否流式返回
            temperature: 温度参数
            max_tokens: 最大token数
            
        Returns:
            LLM回复文本
        """
        messages = context or []
        messages.append({"role": "user", "content": message})
        
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": stream,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            }
        }
        
        try:
            response = requests.post(
                self.chat_url,
                json=payload,
                timeout=self.timeout,
                stream=stream,
            )
            response.raise_for_status()
            
            if stream:
                # 流式处理
                full_response = ""
                for line in response.iter_lines():
                    if line:
                        import json
                        data = json.loads(line)
                        if "message" in data and "content" in data["message"]:
                            content = data["message"]["content"]
                            full_response += content
                return full_response
            else:
                result = response.json()
                return result.get("message", {}).get("content", "")
                
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Ollama请求错误: {e}")
            return f"错误: 无法连接到LLM服务 ({e})"
    
    def stream_chat(
        self,
        message: str,
        context: Optional[List[Dict[str, str]]] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> Iterator[str]:
        """流式对话
        
        Args:
            message: 用户消息
            context: 对话上下文
            temperature: 温度参数
            max_tokens: 最大token数
            
        Yields:
            LLM回复的文本片段
        """
        messages = context or []
        messages.append({"role": "user", "content": message})
        
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": True,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            }
        }
        
        try:
            response = requests.post(
                self.chat_url,
                json=payload,
                timeout=self.timeout,
                stream=True,
            )
            response.raise_for_status()
            
            for line in response.iter_lines():
                if line:
                    import json
                    try:
                        data = json.loads(line)
                        if "message" in data and "content" in data["message"]:
                            content = data["message"]["content"]
                            yield content
                    except json.JSONDecodeError:
                        continue
                        
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Ollama流式请求错误: {e}")
            yield f"错误: 无法连接到LLM服务 ({e})"

