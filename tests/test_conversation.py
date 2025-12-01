"""对话管理模块测试"""
import unittest
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.conversation import ConversationManager


class TestConversationManager(unittest.TestCase):
    """测试ConversationManager"""
    
    def setUp(self):
        """设置测试环境"""
        self.manager = ConversationManager(max_history=5)
    
    def test_init(self):
        """测试初始化"""
        self.assertEqual(self.manager.max_history, 5)
        self.assertEqual(len(self.manager.history), 0)
    
    def test_add_message(self):
        """测试添加消息"""
        self.manager.add_message("user", "你好")
        
        self.assertEqual(len(self.manager.history), 1)
        self.assertEqual(self.manager.history[0]["role"], "user")
        self.assertEqual(self.manager.history[0]["content"], "你好")
    
    def test_add_multiple_messages(self):
        """测试添加多条消息"""
        self.manager.add_message("user", "问题1")
        self.manager.add_message("assistant", "回答1")
        self.manager.add_message("user", "问题2")
        
        self.assertEqual(len(self.manager.history), 3)
        self.assertEqual(self.manager.history[0]["content"], "问题1")
        self.assertEqual(self.manager.history[1]["content"], "回答1")
        self.assertEqual(self.manager.history[2]["content"], "问题2")
    
    def test_get_context(self):
        """测试获取上下文"""
        self.manager.add_message("user", "消息1")
        self.manager.add_message("assistant", "回复1")
        
        context = self.manager.get_context()
        
        self.assertEqual(len(context), 2)
        self.assertEqual(context[0]["content"], "消息1")
        self.assertEqual(context[1]["content"], "回复1")
        # 确保返回的是副本，不是引用
        self.assertIsNot(context, self.manager.history)
    
    def test_history_limit(self):
        """测试历史记录限制"""
        # 添加超过限制的消息（max_history=5，即最多10条消息）
        for i in range(15):
            role = "user" if i % 2 == 0 else "assistant"
            self.manager.add_message(role, f"消息{i}")
        
        # 应该只保留最后10条（max_history * 2）
        self.assertEqual(len(self.manager.history), 10)
        self.assertEqual(self.manager.history[0]["content"], "消息5")
        self.assertEqual(self.manager.history[-1]["content"], "消息14")
    
    def test_clear_history(self):
        """测试清空历史"""
        self.manager.add_message("user", "消息1")
        self.manager.add_message("assistant", "回复1")
        
        self.manager.clear_history()
        
        self.assertEqual(len(self.manager.history), 0)
    
    def test_get_recent_messages(self):
        """测试获取最近的消息"""
        # 添加10条消息
        for i in range(10):
            role = "user" if i % 2 == 0 else "assistant"
            self.manager.add_message(role, f"消息{i}")
        
        # 获取最近5条
        recent = self.manager.get_recent_messages(5)
        
        self.assertEqual(len(recent), 5)
        self.assertEqual(recent[0]["content"], "消息5")
        self.assertEqual(recent[-1]["content"], "消息9")
    
    def test_get_recent_messages_less_than_n(self):
        """测试获取最近消息（消息数少于请求数）"""
        self.manager.add_message("user", "消息1")
        self.manager.add_message("assistant", "回复1")
        
        recent = self.manager.get_recent_messages(5)
        
        self.assertEqual(len(recent), 2)
        self.assertEqual(recent[0]["content"], "消息1")
        self.assertEqual(recent[1]["content"], "回复1")
    
    def test_get_recent_messages_empty(self):
        """测试获取最近消息（历史为空）"""
        recent = self.manager.get_recent_messages(5)
        
        self.assertEqual(len(recent), 0)
    
    def test_message_format(self):
        """测试消息格式"""
        self.manager.add_message("user", "测试消息")
        
        message = self.manager.history[0]
        self.assertIn("role", message)
        self.assertIn("content", message)
        self.assertEqual(message["role"], "user")
        self.assertEqual(message["content"], "测试消息")


if __name__ == "__main__":
    unittest.main()

