"""TTS基础接口"""
from abc import ABC, abstractmethod
from typing import Optional


class BaseTTS(ABC):
    """语音合成基础接口"""
    
    @abstractmethod
    def __init__(self, **kwargs):
        """初始化语音合成模块"""
        pass
    
    @abstractmethod
    def speak(self, text: str, async_mode: bool = False):
        """语音合成并播放
        
        Args:
            text: 要合成的文本
            async_mode: 是否异步播放
        """
        pass
    
    @abstractmethod
    def save_audio(self, text: str, filename: str):
        """保存音频文件
        
        Args:
            text: 要合成的文本
            filename: 保存的文件路径
        """
        pass

