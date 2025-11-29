#!/usr/bin/env python3
"""测试TTS音频播放功能"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from src.tts import Pyttsx3TTS, EdgeTTS
from utils.logger import setup_logger

def test_pyttsx3():
    """测试pyttsx3 TTS"""
    print("=" * 50)
    print("测试 pyttsx3 TTS")
    print("=" * 50)
    try:
        tts = Pyttsx3TTS(rate=150, volume=1.0)
        print("✅ pyttsx3 初始化成功")
        
        test_text = "你好，这是一个语音测试。"
        print(f"正在播放: {test_text}")
        tts.speak(test_text)
        print("✅ pyttsx3 播放成功")
        return True
    except Exception as e:
        print(f"❌ pyttsx3 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_edge_tts():
    """测试Edge TTS"""
    print("\n" + "=" * 50)
    print("测试 Edge TTS")
    print("=" * 50)
    try:
        tts = EdgeTTS(voice="zh-CN-XiaoxiaoNeural")
        print("✅ Edge TTS 初始化成功")
        
        test_text = "你好，这是一个语音测试。"
        print(f"正在播放: {test_text}")
        tts.speak(test_text)
        print("✅ Edge TTS 播放成功")
        return True
    except Exception as e:
        print(f"❌ Edge TTS 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    setup_logger(level="INFO")
    
    print("开始测试TTS音频播放功能...\n")
    
    # 测试pyttsx3
    pyttsx3_ok = test_pyttsx3()
    
    # 测试Edge TTS
    edge_tts_ok = test_edge_tts()
    
    print("\n" + "=" * 50)
    print("测试结果汇总")
    print("=" * 50)
    print(f"pyttsx3: {'✅ 通过' if pyttsx3_ok else '❌ 失败'}")
    print(f"Edge TTS: {'✅ 通过' if edge_tts_ok else '❌ 失败'}")
    
    if not pyttsx3_ok and not edge_tts_ok:
        print("\n⚠️  所有TTS引擎测试都失败了。")
        print("请检查:")
        print("1. 系统音频权限是否已授予")
        print("2. 音频设备是否正常工作")
        print("3. 依赖包是否已正确安装")
    elif not pyttsx3_ok:
        print("\n💡 建议使用 Edge TTS（已通过测试）")
    elif not edge_tts_ok:
        print("\n💡 建议使用 pyttsx3（已通过测试）")

if __name__ == "__main__":
    main()

