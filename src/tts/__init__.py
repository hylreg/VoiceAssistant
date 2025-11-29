"""语音合成模块"""
from .base import BaseTTS
from .pyttsx3_tts import Pyttsx3TTS
from .edge_tts import EdgeTTS

__all__ = ['BaseTTS', 'Pyttsx3TTS', 'EdgeTTS']

