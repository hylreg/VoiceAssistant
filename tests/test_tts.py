"""TTS模块测试"""
import unittest
from unittest.mock import Mock, patch, MagicMock, mock_open
import sys
import os
import tempfile
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.tts import Pyttsx3TTS, EdgeTTS, BaseTTS


class TestBaseTTS(unittest.TestCase):
    """测试TTS基础接口"""
    
    def test_base_tts_is_abstract(self):
        """测试BaseTTS是抽象类"""
        with self.assertRaises(TypeError):
            BaseTTS()


class TestPyttsx3TTS(unittest.TestCase):
    """测试Pyttsx3TTS"""
    
    @patch('src.tts.pyttsx3_tts.pyttsx3.init')
    def setUp(self, mock_init):
        """设置测试环境"""
        self.mock_engine = MagicMock()
        mock_init.return_value = self.mock_engine
        
        self.tts = Pyttsx3TTS(rate=150, volume=1.0)
    
    def test_init(self):
        """测试初始化"""
        self.mock_engine.setProperty.assert_any_call('rate', 150)
        self.mock_engine.setProperty.assert_any_call('volume', 1.0)
    
    def test_init_with_voice(self):
        """测试使用指定语音初始化"""
        mock_voice = MagicMock()
        mock_voice.name = "测试语音"
        mock_voice.id = "test_voice_id"
        self.mock_engine.getProperty.return_value = [mock_voice]
        
        tts = Pyttsx3TTS(voice="测试语音", rate=150, volume=1.0)
        
        self.mock_engine.setProperty.assert_any_call('voice', "test_voice_id")
    
    def test_speak(self):
        """测试语音合成并播放"""
        test_text = "测试文本"
        
        self.tts.speak(test_text)
        
        self.mock_engine.say.assert_called_once_with(test_text)
        self.mock_engine.runAndWait.assert_called_once()
    
    def test_speak_async_mode(self):
        """测试异步模式播放"""
        test_text = "测试文本"
        
        self.tts.speak(test_text, async_mode=True)
        
        self.mock_engine.say.assert_called_once_with(test_text)
        self.mock_engine.startLoop.assert_called_once_with(False)
        self.mock_engine.iterate.assert_called_once()
    
    def test_save_audio(self):
        """测试保存音频文件"""
        test_text = "测试文本"
        filename = "test_output.wav"
        
        self.tts.save_audio(test_text, filename)
        
        self.mock_engine.save_to_file.assert_called_once_with(test_text, filename)
        self.mock_engine.runAndWait.assert_called_once()
    
    def test_speak_error_handling(self):
        """测试错误处理"""
        self.mock_engine.say.side_effect = Exception("播放错误")
        
        with self.assertRaises(Exception):
            self.tts.speak("测试")


class TestEdgeTTS(unittest.TestCase):
    """测试EdgeTTS"""
    
    @patch('src.tts.edge_tts.AudioPlayer')
    def setUp(self, mock_player_class):
        """设置测试环境"""
        self.mock_player = MagicMock()
        mock_player_class.return_value = self.mock_player
        
        self.tts = EdgeTTS(voice="zh-CN-XiaoxiaoNeural")
    
    def test_init(self):
        """测试初始化"""
        self.assertEqual(self.tts.voice, "zh-CN-XiaoxiaoNeural")
        self.assertIsNotNone(self.tts.player)
    
    @patch('src.tts.edge_tts.edge_tts.Communicate')
    @patch('src.tts.edge_tts.tempfile.NamedTemporaryFile')
    @patch('src.tts.edge_tts.os.path.exists')
    @patch('src.tts.edge_tts.os.path.getsize')
    @patch('src.tts.edge_tts.os.unlink')
    @patch('src.tts.edge_tts.asyncio.run')
    def test_speak(self, mock_asyncio_run, mock_unlink, mock_getsize,
                   mock_exists, mock_tempfile, mock_communicate_class):
        """测试语音合成并播放"""
        # Mock临时文件
        mock_file = MagicMock()
        mock_file.name = "/tmp/test_audio.mp3"
        mock_tempfile.return_value.__enter__.return_value = mock_file
        
        # Mock文件存在和大小
        mock_exists.return_value = True
        mock_getsize.return_value = 1024
        
        # Mock Communicate
        mock_comm = MagicMock()
        mock_communicate_class.return_value = mock_comm
        
        # Mock异步函数
        async def mock_speak():
            await mock_comm.save("/tmp/test_audio.mp3")
            self.tts.player.play_file("/tmp/test_audio.mp3")
        
        mock_asyncio_run.side_effect = lambda coro: coro
        
        test_text = "测试文本"
        self.tts.speak(test_text)
        
        mock_communicate_class.assert_called_once_with(test_text, "zh-CN-XiaoxiaoNeural")
        self.mock_player.play_file.assert_called_once()
    
    @patch('src.tts.edge_tts.edge_tts.Communicate')
    @patch('src.tts.edge_tts.asyncio.run')
    def test_save_audio(self, mock_asyncio_run, mock_communicate_class):
        """测试保存音频文件"""
        mock_comm = MagicMock()
        mock_communicate_class.return_value = mock_comm
        
        async def mock_save():
            await mock_comm.save("output.mp3")
        
        mock_asyncio_run.side_effect = lambda coro: coro
        
        self.tts.save_audio("测试文本", "output.mp3")
        
        mock_communicate_class.assert_called_once_with("测试文本", "zh-CN-XiaoxiaoNeural")
        mock_comm.save.assert_called_once_with("output.mp3")
    
    @patch('src.tts.edge_tts.edge_tts.Communicate')
    @patch('src.tts.edge_tts.tempfile.NamedTemporaryFile')
    @patch('src.tts.edge_tts.os.path.exists')
    @patch('src.tts.edge_tts.os.path.getsize')
    @patch('src.tts.edge_tts.asyncio.run')
    def test_speak_empty_file_error(self, mock_asyncio_run, mock_getsize,
                                    mock_exists, mock_tempfile, mock_communicate_class):
        """测试空文件错误处理"""
        mock_file = MagicMock()
        mock_file.name = "/tmp/test_audio.mp3"
        mock_tempfile.return_value.__enter__.return_value = mock_file
        
        mock_exists.return_value = True
        mock_getsize.return_value = 0  # 空文件
        
        mock_comm = MagicMock()
        mock_communicate_class.return_value = mock_comm
        
        async def mock_speak():
            await mock_comm.save("/tmp/test_audio.mp3")
            if not os.path.exists("/tmp/test_audio.mp3") or os.path.getsize("/tmp/test_audio.mp3") == 0:
                raise RuntimeError("生成的音频文件为空")
        
        mock_asyncio_run.side_effect = lambda coro: coro
        
        with self.assertRaises(RuntimeError):
            self.tts.speak("测试文本")


class TestTTSIntegration(unittest.TestCase):
    """TTS集成测试（需要实际环境）"""
    
    @unittest.skipUnless(
        os.getenv("RUN_INTEGRATION_TESTS", "false").lower() == "true",
        "跳过集成测试（需要实际音频环境）"
    )
    def test_pyttsx3_integration(self):
        """测试pyttsx3集成（需要实际环境）"""
        tts = Pyttsx3TTS(rate=150, volume=0.5)
        tts.speak("集成测试")
        # 如果执行到这里没有异常，测试通过
    
    @unittest.skipUnless(
        os.getenv("RUN_INTEGRATION_TESTS", "false").lower() == "true",
        "跳过集成测试（需要实际音频环境）"
    )
    def test_edge_tts_integration(self):
        """测试Edge TTS集成（需要实际环境）"""
        tts = EdgeTTS(voice="zh-CN-XiaoxiaoNeural")
        tts.speak("集成测试")
        # 如果执行到这里没有异常，测试通过
    
    @unittest.skipUnless(
        os.getenv("RUN_INTEGRATION_TESTS", "false").lower() == "true",
        "跳过集成测试（需要实际音频环境）"
    )
    def test_save_audio_integration(self):
        """测试保存音频文件集成（需要实际环境）"""
        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            tts = EdgeTTS(voice="zh-CN-XiaoxiaoNeural")
            tts.save_audio("测试保存", tmp_path)
            
            # 检查文件是否存在且不为空
            self.assertTrue(os.path.exists(tmp_path))
            self.assertGreater(os.path.getsize(tmp_path), 0)
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)


if __name__ == "__main__":
    unittest.main()

