"""LLM模块测试"""
import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.llm import LLMEngine
from src.llm.ollama_client import OllamaClient


class TestOllamaClient(unittest.TestCase):
    """测试OllamaClient"""
    
    def setUp(self):
        """设置测试环境"""
        self.client = OllamaClient(
            base_url="http://localhost:11434",
            model="test-model",
            timeout=30
        )
    
    def test_init(self):
        """测试初始化"""
        self.assertEqual(self.client.base_url, "http://localhost:11434")
        self.assertEqual(self.client.model, "test-model")
        self.assertEqual(self.client.timeout, 30)
        self.assertEqual(self.client.chat_url, "http://localhost:11434/api/chat")
        self.assertEqual(self.client.generate_url, "http://localhost:11434/api/generate")
    
    def test_init_strips_trailing_slash(self):
        """测试初始化时去除URL末尾斜杠"""
        client = OllamaClient(base_url="http://localhost:11434/")
        self.assertEqual(client.base_url, "http://localhost:11434")
    
    @patch('src.llm.ollama_client.requests.post')
    def test_chat_success(self, mock_post):
        """测试成功对话"""
        # Mock响应
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "message": {"content": "这是测试回复"}
        }
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response
        
        result = self.client.chat("你好", stream=False)
        
        self.assertEqual(result, "这是测试回复")
        mock_post.assert_called_once()
        call_args = mock_post.call_args
        self.assertEqual(call_args[1]['json']['model'], "test-model")
        self.assertIn({"role": "user", "content": "你好"}, call_args[1]['json']['messages'])
    
    @patch('src.llm.ollama_client.requests.post')
    def test_chat_with_context(self, mock_post):
        """测试带上下文的对话"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "message": {"content": "回复"}
        }
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response
        
        context = [
            {"role": "user", "content": "之前的问题"},
            {"role": "assistant", "content": "之前的回答"}
        ]
        
        result = self.client.chat("新问题", context=context)
        
        self.assertEqual(result, "回复")
        call_args = mock_post.call_args
        messages = call_args[1]['json']['messages']
        self.assertEqual(len(messages), 3)  # 上下文 + 新消息
        self.assertEqual(messages[-1]["content"], "新问题")
    
    @patch('src.llm.ollama_client.requests.post')
    def test_chat_stream(self, mock_post):
        """测试流式对话"""
        # Mock流式响应
        mock_response = MagicMock()
        mock_response.raise_for_status = Mock()
        
        # 模拟流式数据
        import json
        stream_data = [
            json.dumps({"message": {"content": "这是"}}).encode(),
            json.dumps({"message": {"content": "测试"}}).encode(),
            json.dumps({"message": {"content": "回复"}}).encode(),
        ]
        mock_response.iter_lines.return_value = stream_data
        mock_post.return_value = mock_response
        
        result = self.client.chat("你好", stream=True)
        
        self.assertEqual(result, "这是测试回复")
    
    @patch('src.llm.ollama_client.requests.post')
    def test_chat_request_error(self, mock_post):
        """测试请求错误处理"""
        import requests
        mock_post.side_effect = requests.exceptions.RequestException("连接失败")
        
        result = self.client.chat("你好")
        
        self.assertIn("错误", result)
        self.assertIn("连接失败", result)
    
    @patch('src.llm.ollama_client.requests.post')
    def test_stream_chat(self, mock_post):
        """测试流式对话生成器"""
        mock_response = MagicMock()
        mock_response.raise_for_status = Mock()
        
        import json
        stream_data = [
            json.dumps({"message": {"content": "片段1"}}).encode(),
            json.dumps({"message": {"content": "片段2"}}).encode(),
        ]
        mock_response.iter_lines.return_value = stream_data
        mock_post.return_value = mock_response
        
        chunks = list(self.client.stream_chat("你好"))
        
        self.assertEqual(len(chunks), 2)
        self.assertEqual(chunks[0], "片段1")
        self.assertEqual(chunks[1], "片段2")
    
    @patch('src.llm.ollama_client.requests.post')
    def test_stream_chat_with_invalid_json(self, mock_post):
        """测试流式对话中的无效JSON处理"""
        mock_response = MagicMock()
        mock_response.raise_for_status = Mock()
        
        import json
        stream_data = [
            json.dumps({"message": {"content": "有效"}}).encode(),
            b"invalid json",
            json.dumps({"message": {"content": "继续"}}).encode(),
        ]
        mock_response.iter_lines.return_value = stream_data
        mock_post.return_value = mock_response
        
        chunks = list(self.client.stream_chat("你好"))
        
        # 应该跳过无效JSON，只返回有效内容
        self.assertEqual(len(chunks), 2)
        self.assertEqual(chunks[0], "有效")
        self.assertEqual(chunks[1], "继续")


class TestLLMEngine(unittest.TestCase):
    """测试LLMEngine"""
    
    @patch('src.llm.engine.OllamaClient')
    def setUp(self, mock_client_class):
        """设置测试环境"""
        self.mock_client = MagicMock()
        mock_client_class.return_value = self.mock_client
        
        self.engine = LLMEngine(
            model="test-model",
            base_url="http://localhost:11434",
            temperature=0.7,
            max_tokens=1000,
            timeout=60
        )
    
    def test_init(self):
        """测试初始化"""
        self.assertEqual(self.engine.temperature, 0.7)
        self.assertEqual(self.engine.max_tokens, 1000)
        self.assertIsNotNone(self.engine.client)
    
    def test_chat(self):
        """测试单次对话"""
        self.mock_client.chat.return_value = "这是回复"
        
        result = self.engine.chat("你好")
        
        self.assertEqual(result, "这是回复")
        self.mock_client.chat.assert_called_once_with(
            message="你好",
            context=None,
            stream=False,
            temperature=0.7,
            max_tokens=1000
        )
    
    def test_chat_with_context(self):
        """测试带上下文的对话"""
        context = [{"role": "user", "content": "之前"}]
        self.mock_client.chat.return_value = "回复"
        
        result = self.engine.chat("新问题", context=context)
        
        self.assertEqual(result, "回复")
        self.mock_client.chat.assert_called_once_with(
            message="新问题",
            context=context,
            stream=False,
            temperature=0.7,
            max_tokens=1000
        )
    
    def test_stream_chat(self):
        """测试流式对话"""
        self.mock_client.stream_chat.return_value = iter(["片段1", "片段2", "片段3"])
        
        chunks = list(self.engine.stream_chat("你好"))
        
        self.assertEqual(len(chunks), 3)
        self.assertEqual(chunks, ["片段1", "片段2", "片段3"])
        self.mock_client.stream_chat.assert_called_once_with(
            message="你好",
            context=None,
            temperature=0.7,
            max_tokens=1000
        )
    
    def test_update_context(self):
        """测试更新上下文（主要是日志记录）"""
        messages = [{"role": "user", "content": "测试"}]
        
        # 应该不抛出异常
        self.engine.update_context(messages)


if __name__ == "__main__":
    unittest.main()
