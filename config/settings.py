"""配置文件"""
import os
from typing import Dict, Any, Optional
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).parent.parent

# ASR 配置
ASR_ENGINE = os.getenv("ASR_ENGINE", "whisper")  # whisper, google, azure
ASR_MODEL = os.getenv("ASR_MODEL", "base")  # tiny, base, small, medium, large
ASR_LANGUAGE = os.getenv("ASR_LANGUAGE", "zh")  # 语言代码

# TTS 配置
TTS_ENGINE = os.getenv("TTS_ENGINE", "pyttsx3")  # pyttsx3, gtts, edge-tts
TTS_VOICE = os.getenv("TTS_VOICE", None)  # 默认语音
TTS_RATE = int(os.getenv("TTS_RATE", "150"))  # 语速
TTS_VOLUME = float(os.getenv("TTS_VOLUME", "1.0"))  # 音量

# LLM 配置
LLM_MODEL = os.getenv("LLM_MODEL", "qwen3:0.6b")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:11434")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "1000"))
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "60"))

# 对话配置
MAX_HISTORY = int(os.getenv("MAX_HISTORY", "10"))
ENABLE_STREAMING = os.getenv("ENABLE_STREAMING", "true").lower() == "true"

# 音频配置
AUDIO_SAMPLE_RATE = int(os.getenv("AUDIO_SAMPLE_RATE", "16000"))
AUDIO_CHANNELS = int(os.getenv("AUDIO_CHANNELS", "1"))
AUDIO_CHUNK_SIZE = int(os.getenv("AUDIO_CHUNK_SIZE", "1024"))

# 日志配置
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", str(BASE_DIR / "logs" / "voice_assistant.log"))


def get_config() -> Dict[str, Any]:
    """获取完整配置"""
    return {
        "asr": {
            "engine": ASR_ENGINE,
            "model": ASR_MODEL,
            "language": ASR_LANGUAGE,
        },
        "tts": {
            "engine": TTS_ENGINE,
            "voice": TTS_VOICE,
            "rate": TTS_RATE,
            "volume": TTS_VOLUME,
        },
        "llm": {
            "model": LLM_MODEL,
            "base_url": LLM_BASE_URL,
            "temperature": LLM_TEMPERATURE,
            "max_tokens": LLM_MAX_TOKENS,
            "timeout": LLM_TIMEOUT,
        },
        "conversation": {
            "max_history": MAX_HISTORY,
            "enable_streaming": ENABLE_STREAMING,
        },
        "audio": {
            "sample_rate": AUDIO_SAMPLE_RATE,
            "channels": AUDIO_CHANNELS,
            "chunk_size": AUDIO_CHUNK_SIZE,
        },
        "logging": {
            "level": LOG_LEVEL,
            "file": LOG_FILE,
        },
    }


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """加载配置文件（支持从文件加载，当前使用环境变量）"""
    # 如果提供了配置文件路径，可以从文件加载
    # 当前实现使用环境变量和默认值
    return get_config()

