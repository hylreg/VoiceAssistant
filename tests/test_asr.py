"""ASR模块测试"""
import unittest
from unittest.mock import Mock, patch, MagicMock
import io
import wave
import sys
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.asr import WhisperASR, BaseASR
from src.asr.google_asr import GoogleASR


class TestBaseASR(unittest.TestCase):
    """测试ASR基础接口"""
    
    def test_base_asr_is_abstract(self):
        """测试BaseASR是抽象类"""
        with self.assertRaises(TypeError):
            BaseASR()


class TestWhisperASR(unittest.TestCase):
    """测试WhisperASR"""
    
    @patch('src.asr.whisper_asr.whisper.load_model')
    @patch('src.asr.whisper_asr.AudioRecorder')
    def setUp(self, mock_recorder_class, mock_load_model):
        """设置测试环境"""
        # Mock Whisper模型
        self.mock_model = MagicMock()
        mock_load_model.return_value = self.mock_model
        
        # Mock AudioRecorder
        self.mock_recorder = MagicMock()
        mock_recorder_class.return_value = self.mock_recorder
        
        # 创建WhisperASR实例
        self.asr = WhisperASR(model="tiny", language="zh", sample_rate=16000)
    
    def test_init(self):
        """测试初始化"""
        self.assertEqual(self.asr.model_name, "tiny")
        self.assertEqual(self.asr.language, "zh")
        self.assertEqual(self.asr.sample_rate, 16000)
        self.assertIsNotNone(self.asr.model)
        self.assertIsNotNone(self.asr.recorder)
    
    def test_recognize_with_valid_audio(self):
        """测试识别有效音频"""
        # 创建模拟的WAV音频数据
        audio_data = self._create_mock_wav_data()
        
        # Mock Whisper识别结果
        self.mock_model.transcribe.return_value = {"text": "你好世界"}
        
        result = self.asr.recognize(audio_data)
        
        self.assertEqual(result, "你好世界")
        self.mock_model.transcribe.assert_called_once()
    
    def test_recognize_with_empty_audio(self):
        """测试识别空音频"""
        audio_data = b""
        
        with self.assertRaises(Exception):
            self.asr.recognize(audio_data)
    
    def test_recognize_with_invalid_audio(self):
        """测试识别无效音频"""
        audio_data = b"invalid audio data"
        
        with self.assertRaises(Exception):
            self.asr.recognize(audio_data)
    
    def test_listen(self):
        """测试监听功能"""
        # Mock录音数据
        mock_audio = self._create_mock_wav_data()
        self.mock_recorder.record.return_value = mock_audio
        
        # Mock识别结果
        self.mock_model.transcribe.return_value = {"text": "测试语音"}
        
        result = self.asr.listen(timeout=2.0)
        
        self.assertEqual(result, "测试语音")
        self.mock_recorder.record.assert_called_once_with(2.0)
    
    @patch('src.asr.whisper_asr.threading.Thread')
    def test_continuous_listen(self, mock_thread_class):
        """测试持续监听"""
        mock_thread = MagicMock()
        mock_thread_class.return_value = mock_thread
        
        callback = Mock()
        
        thread = self.asr.continuous_listen(callback)
        
        self.assertTrue(self.asr.is_listening)
        mock_thread.start.assert_called_once()
    
    def test_stop_listening(self):
        """测试停止监听"""
        self.asr.is_listening = True
        self.asr.stop_listening()
        self.assertFalse(self.asr.is_listening)
    
    def _create_mock_wav_data(self) -> bytes:
        """创建模拟的WAV音频数据"""
        buffer = io.BytesIO()
        with wave.open(buffer, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(16000)
            # 生成1秒的静音
            if np is not None:
                audio_data = np.zeros(16000, dtype=np.int16)
                wf.writeframes(audio_data.tobytes())
            else:
                # 如果没有numpy，使用简单的字节数据
                wf.writeframes(b'\x00' * 32000)  # 16000 samples * 2 bytes
        return buffer.getvalue()


class TestGoogleASR(unittest.TestCase):
    """测试GoogleASR"""
    
    def setUp(self):
        """设置测试环境"""
        self.asr = GoogleASR(api_key="test_key", language="zh-CN")
    
    def test_init(self):
        """测试初始化"""
        self.assertEqual(self.asr.api_key, "test_key")
        self.assertEqual(self.asr.language, "zh-CN")
    
    def test_listen_not_implemented(self):
        """测试listen方法未实现"""
        with self.assertRaises(NotImplementedError):
            self.asr.listen()
    
    def test_continuous_listen_not_implemented(self):
        """测试continuous_listen方法未实现"""
        with self.assertRaises(NotImplementedError):
            self.asr.continuous_listen(lambda x: None)
    
    def test_recognize_not_implemented(self):
        """测试recognize方法未实现"""
        with self.assertRaises(NotImplementedError):
            self.asr.recognize(b"audio data")


if __name__ == "__main__":
    unittest.main()
