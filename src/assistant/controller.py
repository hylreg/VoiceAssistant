"""语音助手控制器"""
from typing import Dict, Any, Optional
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))

from src.asr import WhisperASR
from src.tts import Pyttsx3TTS, EdgeTTS
from src.llm import LLMEngine
from src.conversation import ConversationManager
from config import load_config
from utils.logger import setup_logger, get_logger


class VoiceAssistant:
    """语音助手主控制器"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """初始化语音助手
        
        Args:
            config: 配置字典，如果为None则从配置文件加载
        """
        # 加载配置
        if config is None:
            config = load_config()
        
        # 设置日志
        log_config = config.get("logging", {})
        self.logger = setup_logger(
            level=log_config.get("level", "INFO"),
            log_file=log_config.get("file"),
        )
        
        self.logger.info("初始化语音助手...")
        
        # 初始化各模块
        asr_config = config.get("asr", {})
        self.asr = WhisperASR(
            model=asr_config.get("model", "base"),
            language=asr_config.get("language", "zh"),
        )
        
        tts_config = config.get("tts", {})
        tts_engine = tts_config.get("engine", "pyttsx3")
        if tts_engine == "edge-tts":
            self.tts = EdgeTTS(voice=tts_config.get("voice", "zh-CN-XiaoxiaoNeural"))
        else:
            self.tts = Pyttsx3TTS(
                voice=tts_config.get("voice"),
                rate=tts_config.get("rate", 150),
                volume=tts_config.get("volume", 1.0),
            )
        
        llm_config = config.get("llm", {})
        self.llm = LLMEngine(
            model=llm_config.get("model", "qwen3:0.6b"),
            base_url=llm_config.get("base_url", "http://localhost:11434"),
            temperature=llm_config.get("temperature", 0.7),
            max_tokens=llm_config.get("max_tokens", 1000),
            timeout=llm_config.get("timeout", 60),
        )
        
        conv_config = config.get("conversation", {})
        self.conversation = ConversationManager(
            max_history=conv_config.get("max_history", 10),
        )
        
        self.enable_streaming = conv_config.get("enable_streaming", True)
        self.is_running = False
        
        self.logger.info("语音助手初始化完成")
    
    def start(self):
        """启动语音助手"""
        self.is_running = True
        self.logger.info("语音助手已启动")
    
    def stop(self):
        """停止语音助手"""
        self.is_running = False
        if hasattr(self.asr, 'stop_listening'):
            self.asr.stop_listening()
        self.logger.info("语音助手已停止")
    
    def listen_and_respond(self, timeout: Optional[float] = None):
        """监听语音并响应
        
        Args:
            timeout: 录音超时时间（秒）
        """
        try:
            # 1. 语音识别
            self.logger.info("正在监听语音...")
            user_text = self.asr.listen(timeout=timeout or 5.0)
            
            if not user_text or not user_text.strip():
                self.logger.warning("未识别到有效语音")
                return
            
            self.logger.info(f"识别结果: {user_text}")
            
            # 2. 添加到对话历史
            self.conversation.add_message("user", user_text)
            
            # 3. 获取上下文
            context = self.conversation.get_context()
            
            # 4. LLM生成回复
            self.logger.info("正在生成回复...")
            if self.enable_streaming:
                # 流式响应
                assistant_text = ""
                for chunk in self.llm.stream_chat(user_text, context=context):
                    assistant_text += chunk
                    # 可以在这里实现实时TTS（逐句合成）
            else:
                # 非流式响应
                assistant_text = self.llm.chat(user_text, context=context)
            
            if not assistant_text or not assistant_text.strip():
                self.logger.warning("LLM未生成有效回复")
                return
            
            self.logger.info(f"LLM回复: {assistant_text[:100]}...")
            
            # 5. 添加到对话历史
            self.conversation.add_message("assistant", assistant_text)
            
            # 6. 语音合成并播放
            self.logger.info("正在合成语音...")
            self.tts.speak(assistant_text)
            
            self.logger.info("完成一轮对话")
            
        except KeyboardInterrupt:
            self.logger.info("用户中断")
            raise
        except Exception as e:
            self.logger.error(f"处理语音输入时出错: {e}", exc_info=True)
    
    def process_voice_input(self, audio: bytes) -> str:
        """处理语音输入（直接传入音频数据）
        
        Args:
            audio: 音频数据（WAV格式字节）
            
        Returns:
            助手回复的文本
        """
        try:
            # 1. 语音识别
            user_text = self.asr.recognize(audio)
            
            if not user_text or not user_text.strip():
                return ""
            
            # 2. 添加到对话历史
            self.conversation.add_message("user", user_text)
            
            # 3. 获取上下文
            context = self.conversation.get_context()
            
            # 4. LLM生成回复
            assistant_text = self.llm.chat(user_text, context=context)
            
            if not assistant_text or not assistant_text.strip():
                return ""
            
            # 5. 添加到对话历史
            self.conversation.add_message("assistant", assistant_text)
            
            # 6. 语音合成并播放
            self.tts.speak(assistant_text)
            
            return assistant_text
            
        except Exception as e:
            self.logger.error(f"处理语音输入时出错: {e}", exc_info=True)
            return ""

