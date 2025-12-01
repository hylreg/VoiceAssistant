"""语音助手控制器测试"""
import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.assistant.controller import VoiceAssistant


class TestVoiceAssistant(unittest.TestCase):
    """测试VoiceAssistant"""
    
    @patch('src.assistant.controller.WhisperASR')
    @patch('src.assistant.controller.Pyttsx3TTS')
    @patch('src.assistant.controller.LLMEngine')
    @patch('src.assistant.controller.ConversationManager')
    @patch('src.assistant.controller.load_config')
    @patch('src.assistant.controller.setup_logger')
    def setUp(self, mock_logger, mock_load_config, mock_conv_class,
              mock_llm_class, mock_tts_class, mock_asr_class):
        """设置测试环境"""
        # Mock配置
        mock_load_config.return_value = {
            "asr": {"model": "base", "language": "zh"},
            "tts": {"engine": "pyttsx3", "rate": 150, "volume": 1.0},
            "llm": {
                "model": "test-model",
                "base_url": "http://localhost:11434",
                "temperature": 0.7,
                "max_tokens": 1000,
                "timeout": 60
            },
            "conversation": {"max_history": 10, "enable_streaming": True},
            "logging": {"level": "INFO"}
        }
        
        # Mock各模块
        self.mock_asr = MagicMock()
        mock_asr_class.return_value = self.mock_asr
        
        self.mock_tts = MagicMock()
        mock_tts_class.return_value = self.mock_tts
        
        self.mock_llm = MagicMock()
        mock_llm_class.return_value = self.mock_llm
        
        self.mock_conv = MagicMock()
        mock_conv_class.return_value = self.mock_conv
        
        # 创建VoiceAssistant实例
        self.assistant = VoiceAssistant()
    
    def test_init(self):
        """测试初始化"""
        self.assertIsNotNone(self.assistant.asr)
        self.assertIsNotNone(self.assistant.tts)
        self.assertIsNotNone(self.assistant.llm)
        self.assertIsNotNone(self.assistant.conversation)
        self.assertFalse(self.assistant.is_running)
        self.assertTrue(self.assistant.enable_streaming)
    
    def test_init_with_config(self):
        """测试使用自定义配置初始化"""
        config = {
            "asr": {"model": "tiny", "language": "en"},
            "tts": {"engine": "edge-tts", "voice": "zh-CN-XiaoxiaoNeural"},
            "llm": {"model": "custom-model"},
            "conversation": {"max_history": 5, "enable_streaming": False},
            "logging": {"level": "DEBUG"}
        }
        
        with patch('src.assistant.controller.WhisperASR'), \
             patch('src.assistant.controller.EdgeTTS'), \
             patch('src.assistant.controller.LLMEngine'), \
             patch('src.assistant.controller.ConversationManager'), \
             patch('src.assistant.controller.setup_logger'):
            assistant = VoiceAssistant(config=config)
            self.assertIsNotNone(assistant)
    
    def test_start(self):
        """测试启动"""
        self.assistant.start()
        self.assertTrue(self.assistant.is_running)
    
    def test_stop(self):
        """测试停止"""
        self.assistant.is_running = True
        self.assistant.stop()
        self.assertFalse(self.assistant.is_running)
    
    def test_stop_with_listening(self):
        """测试停止时停止监听"""
        self.assistant.is_running = True
        self.mock_asr.stop_listening = Mock()
        
        self.assistant.stop()
        
        self.assertFalse(self.assistant.is_running)
        self.mock_asr.stop_listening.assert_called_once()
    
    def test_listen_and_respond_success(self):
        """测试监听并响应（成功）"""
        # Mock ASR识别结果
        self.mock_asr.listen.return_value = "你好"
        
        # Mock对话上下文
        self.mock_conv.get_context.return_value = []
        
        # Mock LLM回复
        self.mock_llm.stream_chat.return_value = iter(["这是", "回复"])
        
        self.assistant.listen_and_respond(timeout=5.0)
        
        self.mock_asr.listen.assert_called_once_with(timeout=5.0)
        self.mock_conv.add_message.assert_any_call("user", "你好")
        self.mock_conv.add_message.assert_any_call("assistant", "这是回复")
        self.mock_tts.speak.assert_called_once_with("这是回复")
    
    def test_listen_and_respond_empty_text(self):
        """测试监听并响应（空文本）"""
        self.mock_asr.listen.return_value = ""
        
        self.assistant.listen_and_respond()
        
        self.mock_conv.add_message.assert_not_called()
        self.mock_llm.chat.assert_not_called()
        self.mock_llm.stream_chat.assert_not_called()
    
    def test_listen_and_respond_no_streaming(self):
        """测试监听并响应（非流式）"""
        self.assistant.enable_streaming = False
        self.mock_asr.listen.return_value = "问题"
        self.mock_conv.get_context.return_value = []
        self.mock_llm.chat.return_value = "回复"
        
        self.assistant.listen_and_respond()
        
        self.mock_llm.chat.assert_called_once()
        self.mock_llm.stream_chat.assert_not_called()
        self.mock_tts.speak.assert_called_once_with("回复")
    
    def test_listen_and_respond_no_llm_response(self):
        """测试监听并响应（LLM无回复）"""
        self.mock_asr.listen.return_value = "问题"
        self.mock_conv.get_context.return_value = []
        self.mock_llm.stream_chat.return_value = iter([""])
        
        self.assistant.listen_and_respond()
        
        self.mock_tts.speak.assert_not_called()
    
    def test_process_voice_input_success(self):
        """测试处理语音输入（成功）"""
        audio_data = b"mock audio data"
        self.mock_asr.recognize.return_value = "用户问题"
        self.mock_conv.get_context.return_value = []
        self.mock_llm.chat.return_value = "助手回复"
        
        result = self.assistant.process_voice_input(audio_data)
        
        self.assertEqual(result, "助手回复")
        self.mock_asr.recognize.assert_called_once_with(audio_data)
        self.mock_conv.add_message.assert_any_call("user", "用户问题")
        self.mock_conv.add_message.assert_any_call("assistant", "助手回复")
        self.mock_tts.speak.assert_called_once_with("助手回复")
    
    def test_process_voice_input_empty_recognition(self):
        """测试处理语音输入（识别为空）"""
        audio_data = b"mock audio data"
        self.mock_asr.recognize.return_value = ""
        
        result = self.assistant.process_voice_input(audio_data)
        
        self.assertEqual(result, "")
        self.mock_llm.chat.assert_not_called()
        self.mock_tts.speak.assert_not_called()
    
    def test_process_voice_input_error(self):
        """测试处理语音输入（错误处理）"""
        audio_data = b"mock audio data"
        self.mock_asr.recognize.side_effect = Exception("识别错误")
        
        result = self.assistant.process_voice_input(audio_data)
        
        self.assertEqual(result, "")


if __name__ == "__main__":
    unittest.main()

