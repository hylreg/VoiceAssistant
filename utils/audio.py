"""音频工具"""
import io
import wave
import numpy as np
from typing import Optional, List
import sounddevice as sd
import soundfile as sf


class AudioRecorder:
    """音频录制器"""
    
    def __init__(
        self,
        sample_rate: int = 16000,
        channels: int = 1,
        chunk_size: int = 1024,
    ):
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_size = chunk_size
        self.is_recording = False
    
    def record(self, duration: Optional[float] = None) -> bytes:
        """录制音频
        
        Args:
            duration: 录制时长（秒），None表示持续录制直到停止
            
        Returns:
            录制的音频数据（WAV格式字节）
        """
        if duration:
            # 固定时长录制
            audio_data = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype='float32'
            )
            sd.wait()
            
            # 转换为WAV格式
            buffer = io.BytesIO()
            with wave.open(buffer, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(2)  # 16-bit
                wf.setframerate(self.sample_rate)
                # 转换为16-bit PCM
                audio_int16 = (audio_data * 32767).astype(np.int16)
                wf.writeframes(audio_int16.tobytes())
            
            return buffer.getvalue()
        else:
            raise ValueError("duration must be specified")
    
    def start_recording(self):
        """开始持续录制"""
        self.is_recording = True
    
    def stop_recording(self) -> bytes:
        """停止录制并返回音频数据"""
        self.is_recording = False
        # 实际实现中需要维护录音缓冲区
        # 这里简化处理
        return b""
    
    def record_chunk(self) -> bytes:
        """录制一个音频块"""
        audio_data = sd.rec(
            self.chunk_size,
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype='float32'
        )
        sd.wait()
        
        buffer = io.BytesIO()
        with wave.open(buffer, 'wb') as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(2)
            wf.setframerate(self.sample_rate)
            audio_int16 = (audio_data * 32767).astype(np.int16)
            wf.writeframes(audio_int16.tobytes())
        
        return buffer.getvalue()


class AudioPlayer:
    """音频播放器"""
    
    def __init__(self, sample_rate: int = 16000):
        self.sample_rate = sample_rate
        import platform
        self.platform = platform.system()
    
    def play(self, audio_data: bytes):
        """播放音频数据（WAV格式）"""
        try:
            buffer = io.BytesIO(audio_data)
            data, sr = sf.read(buffer)
            sd.play(data, samplerate=sr)
            sd.wait()
        except Exception as e:
            print(f"使用sounddevice播放失败: {e}")
            raise
    
    def play_file(self, file_path: str):
        """播放音频文件"""
        import subprocess
        import os
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"音频文件不存在: {file_path}")
        
        try:
            # macOS 使用原生 afplay 命令，更可靠
            if self.platform == "Darwin":
                subprocess.run(["afplay", file_path], check=True)
            # Linux 使用 aplay 或 paplay
            elif self.platform == "Linux":
                # 尝试使用 aplay
                try:
                    subprocess.run(["aplay", file_path], check=True)
                except (subprocess.CalledProcessError, FileNotFoundError):
                    # 尝试使用 paplay
                    subprocess.run(["paplay", file_path], check=True)
            # Windows 使用 sounddevice
            else:
                data, sr = sf.read(file_path)
                sd.play(data, samplerate=sr)
                sd.wait()
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"播放音频文件失败: {e}")
        except Exception as e:
            raise RuntimeError(f"播放音频文件时出错: {e}")

