"""语音助手入口文件"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from src.assistant import VoiceAssistant
from config import load_config
from utils.logger import setup_logger


def main():
    """主函数"""
    # 设置日志
    logger = setup_logger(level="INFO")
    logger.info("=" * 50)
    logger.info("语音助手启动")
    logger.info("=" * 50)
    
    try:
        # 加载配置
        config = load_config()
        logger.info("配置加载完成")
        
        # 创建语音助手
        assistant = VoiceAssistant(config)
        
        # 启动助手
        assistant.start()
        
        # 交互循环
        logger.info("开始监听，按 Ctrl+C 退出")
        while assistant.is_running:
            try:
                assistant.listen_and_respond(timeout=10.0)
            except KeyboardInterrupt:
                logger.info("收到中断信号")
                break
            except Exception as e:
                logger.error(f"处理过程中出错: {e}", exc_info=True)
                # 继续运行，不退出
                continue
        
    except KeyboardInterrupt:
        logger.info("用户中断程序")
    except Exception as e:
        logger.error(f"程序运行出错: {e}", exc_info=True)
    finally:
        if 'assistant' in locals():
            assistant.stop()
        logger.info("语音助手已退出")


if __name__ == "__main__":
    main()
