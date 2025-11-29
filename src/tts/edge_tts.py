"""Edge TTS实现"""
import asyncio
import edge_tts
import tempfile
import os
from typing import Optional
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))
from .base import BaseTTS
from utils.logger import get_logger
from utils.audio import AudioPlayer


class EdgeTTS(BaseTTS):
    """Edge TTS语音合成实现"""
    
    def __init__(self, voice: str = "zh-CN-XiaoxiaoNeural"):
        """初始化Edge TTS
        
        Args:
            voice: 语音名称，默认使用中文语音
        """
        self.logger = get_logger("EdgeTTS")
        self.voice = voice
        self.player = AudioPlayer()
        self.logger.info(f"Edge TTS初始化完成，语音: {voice}")
    
    def speak(self, text: str, async_mode: bool = False):
        """语音合成并播放"""
        self.logger.info(f"开始合成语音: {text[:50]}...")
        
        async def _speak():
            # 使用临时文件保存音频
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                tmp_path = tmp_file.name
            
            try:
                self.logger.debug(f"正在生成语音文件...")
                communicate = edge_tts.Communicate(text, self.voice)
                await communicate.save(tmp_path)
                
                if not os.path.exists(tmp_path) or os.path.getsize(tmp_path) == 0:
                    raise RuntimeError("生成的音频文件为空")
                
                self.logger.info(f"语音文件已生成: {tmp_path} ({os.path.getsize(tmp_path)} bytes)")
                
                # 播放音频文件
                self.logger.info("正在播放音频...")
                self.player.play_file(tmp_path)
                self.logger.info("音频播放完成")
            except Exception as e:
                self.logger.error(f"语音合成或播放失败: {e}", exc_info=True)
                raise
            finally:
                # 清理临时文件
                if os.path.exists(tmp_path):
                    try:
                        os.unlink(tmp_path)
                    except Exception as e:
                        self.logger.warning(f"清理临时文件失败: {e}")
        
        if async_mode:
            asyncio.create_task(_speak())
        else:
            asyncio.run(_speak())
    
    def save_audio(self, text: str, filename: str):
        """保存音频文件"""
        self.logger.debug(f"保存音频到: {filename}")
        
        async def _save():
            communicate = edge_tts.Communicate(text, self.voice)
            await communicate.save(filename)
        
        asyncio.run(_save())

