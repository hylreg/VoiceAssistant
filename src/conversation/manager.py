"""对话管理器"""
from typing import List, Dict, Optional
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))
from utils.logger import get_logger


class ConversationManager:
    """对话管理模块"""
    
    def __init__(self, max_history: int = 10):
        """初始化对话管理器
        
        Args:
            max_history: 最大历史记录数
        """
        self.logger = get_logger("ConversationManager")
        self.max_history = max_history
        self.history: List[Dict[str, str]] = []
        self.logger.info(f"对话管理器初始化完成，最大历史: {max_history}")
    
    def add_message(self, role: str, content: str):
        """添加消息到历史
        
        Args:
            role: 角色 ('user' 或 'assistant')
            content: 消息内容
        """
        message = {"role": role, "content": content}
        self.history.append(message)
        
        # 限制历史记录数量
        if len(self.history) > self.max_history * 2:  # 用户和助手各一条
            # 保留系统提示和最近的对话
            self.history = self.history[-self.max_history * 2:]
        
        self.logger.debug(f"添加消息: {role} - {content[:50]}...")
    
    def get_context(self) -> List[Dict[str, str]]:
        """获取当前上下文
        
        Returns:
            对话上下文列表
        """
        return self.history.copy()
    
    def clear_history(self):
        """清空对话历史"""
        self.history.clear()
        self.logger.info("对话历史已清空")
    
    def get_recent_messages(self, n: int = 5) -> List[Dict[str, str]]:
        """获取最近的N条消息
        
        Args:
            n: 消息数量
            
        Returns:
            最近的消息列表
        """
        return self.history[-n:] if len(self.history) > n else self.history

