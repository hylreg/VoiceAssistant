"""Whisper ASR实现"""
import io
import wave
import numpy as np
from typing import Optional, Callable
import whisper
from .base import BaseASR
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))
from utils.audio import AudioRecorder
from utils.logger import get_logger


class WhisperASR(BaseASR):
    """Whisper语音识别实现"""
    
    def __init__(
        self,
        model: str = "base",
        language: str = "zh",
        sample_rate: int = 16000,
    ):
        """初始化Whisper ASR
        
        Args:
            model: Whisper模型大小 (tiny, base, small, medium, large)
            language: 语言代码
            sample_rate: 采样率
        """
        self.logger = get_logger("WhisperASR")
        self.model_name = model
        self.language = language
        self.sample_rate = sample_rate
        
        self.logger.info(f"加载Whisper模型: {model}")
        self.model = whisper.load_model(model)
        self.recorder = AudioRecorder(sample_rate=sample_rate)
        self.logger.info("Whisper模型加载完成")
    
    def listen(self, timeout: Optional[float] = None) -> str:
        """监听并识别语音，返回文本"""
        self.logger.info("开始录音...")
        audio_data = self.recorder.record(duration=timeout or 5.0)
        self.logger.info("录音完成，开始识别...")
        return self.recognize(audio_data)
    
    def continuous_listen(self, callback: Callable[[str], None]):
        """持续监听，回调处理识别结果"""
        import threading
        import time
        
        self.logger.info("开始持续监听...")
        self.is_listening = True
        
        def listen_loop():
            while self.is_listening:
                try:
                    # 录制固定时长的音频
                    audio_data = self.recorder.record(duration=3.0)
                    if audio_data:
                        text = self.recognize(audio_data)
                        if text and text.strip():
                            callback(text)
                except Exception as e:
                    self.logger.error(f"持续监听错误: {e}")
                time.sleep(0.1)
        
        thread = threading.Thread(target=listen_loop, daemon=True)
        thread.start()
        return thread
    
    def recognize(self, audio_data: bytes) -> str:
        """识别音频数据"""
        try:
            # 将WAV字节转换为numpy数组
            buffer = io.BytesIO(audio_data)
            with wave.open(buffer, 'rb') as wf:
                frames = wf.getnframes()
                sample_rate = wf.getframerate()
                audio_bytes = wf.readframes(frames)
                audio_np = np.frombuffer(audio_bytes, dtype=np.int16)
                audio_float = audio_np.astype(np.float32) / 32768.0
            
            # 使用Whisper识别
            result = self.model.transcribe(
                audio_float,
                language=self.language if self.language != "auto" else None,
            )
            
            text = result["text"].strip()
            self.logger.debug(f"识别结果: {text}")
            return text
            
        except Exception as e:
            self.logger.error(f"识别错误: {e}")
            return ""
    
    def stop_listening(self):
        """停止持续监听"""
        self.is_listening = False

