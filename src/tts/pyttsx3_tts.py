"""pyttsx3 TTS实现"""
import pyttsx3
from typing import Optional
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))
from .base import BaseTTS
from utils.logger import get_logger


class Pyttsx3TTS(BaseTTS):
    """pyttsx3语音合成实现"""
    
    def __init__(
        self,
        voice: Optional[str] = None,
        rate: int = 150,
        volume: float = 1.0,
    ):
        """初始化pyttsx3 TTS
        
        Args:
            voice: 语音名称（可选）
            rate: 语速（单词/分钟）
            volume: 音量（0.0-1.0）
        """
        self.logger = get_logger("Pyttsx3TTS")
        self.engine = pyttsx3.init()
        
        # 设置语速
        self.engine.setProperty('rate', rate)
        
        # 设置音量
        self.engine.setProperty('volume', volume)
        
        # 设置语音
        if voice:
            voices = self.engine.getProperty('voices')
            for v in voices:
                if voice in v.name or voice in v.id:
                    self.engine.setProperty('voice', v.id)
                    break
        
        self.logger.info("pyttsx3 TTS初始化完成")
    
    def speak(self, text: str, async_mode: bool = False):
        """语音合成并播放"""
        self.logger.info(f"开始合成语音: {text[:50]}...")
        try:
            self.engine.say(text)
            
            if async_mode:
                self.engine.startLoop(False)
                self.engine.iterate()
            else:
                self.logger.info("正在播放语音...")
                self.engine.runAndWait()
                self.logger.info("语音播放完成")
        except Exception as e:
            self.logger.error(f"语音合成或播放失败: {e}", exc_info=True)
            raise
    
    def save_audio(self, text: str, filename: str):
        """保存音频文件"""
        self.logger.debug(f"保存音频到: {filename}")
        self.engine.save_to_file(text, filename)
        self.engine.runAndWait()

