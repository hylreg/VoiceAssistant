"""ASR基础接口"""
from abc import ABC, abstractmethod
from typing import Optional, Callable


class BaseASR(ABC):
    """语音识别基础接口"""
    
    @abstractmethod
    def __init__(self, **kwargs):
        """初始化语音识别模块"""
        pass
    
    @abstractmethod
    def listen(self, timeout: Optional[float] = None) -> str:
        """监听并识别语音，返回文本
        
        Args:
            timeout: 超时时间（秒），None表示无限等待
            
        Returns:
            识别出的文本
        """
        pass
    
    @abstractmethod
    def continuous_listen(self, callback: Callable[[str], None]):
        """持续监听，回调处理识别结果
        
        Args:
            callback: 识别结果回调函数，接收文本作为参数
        """
        pass
    
    @abstractmethod
    def recognize(self, audio_data: bytes) -> str:
        """识别音频数据
        
        Args:
            audio_data: 音频数据（WAV格式字节）
            
        Returns:
            识别出的文本
        """
        pass

