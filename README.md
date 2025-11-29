# 语音助手 (Voice Assistant)

基于 LLM 的智能语音助手，支持语音输入、文本理解、智能对话和语音输出。

## 功能特性

- 🎤 **语音识别（ASR）**: 支持 Whisper 模型进行实时语音转文本
- 🧠 **智能对话**: 基于 Ollama LLM 的自然语言理解和生成
- 🔊 **语音合成（TTS）**: 支持 pyttsx3 和 Edge TTS 多种语音引擎
- 💬 **对话管理**: 自动维护对话上下文和历史记录
- 🔄 **实时处理**: 支持流式响应和实时语音识别

## 系统要求

- Python >= 3.10
- Ollama 服务运行在 `http://localhost:11434`（默认）
- 已安装的 Ollama 模型（如 `qwen3:0.6b`）

## 安装

### 1. 克隆项目

```bash
git clone <repository-url>
cd VoiceAssistant
```

### 2. 安装依赖

#### 方法一：使用 uv（推荐）

**快速安装（使用脚本）：**

```bash
# 运行安装脚本（自动安装 uv、创建虚拟环境并安装依赖）
./install.sh
```

**手动安装：**

首先安装 uv（如果未安装）：

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# 或使用 pip
pip install uv
```

使用 uv 安装依赖：

```bash
# 创建虚拟环境
uv venv

# 激活虚拟环境
# macOS/Linux:
source .venv/bin/activate
# Windows:
# .venv\Scripts\activate

# 安装项目依赖
uv pip install -r requirements.txt

# 或使用 uv sync（推荐，会自动管理依赖）
uv sync
```

#### 方法二：使用 pip

```bash
pip install -r requirements.txt
```

#### 方法三：可编辑安装

```bash
pip install -e .
```

### 3. 安装 Ollama（如果未安装）

访问 [Ollama 官网](https://ollama.ai/) 下载并安装。

启动 Ollama 服务后，拉取模型：

```bash
ollama pull qwen3:0.6b
```

## 配置

可以通过环境变量或修改 `config/settings.py` 进行配置：

### 环境变量

```bash
# ASR 配置
export ASR_ENGINE=whisper
export ASR_MODEL=base
export ASR_LANGUAGE=zh

# TTS 配置
export TTS_ENGINE=pyttsx3  # 或 edge-tts
export TTS_VOICE=zh-CN-XiaoxiaoNeural  # Edge TTS 使用

# LLM 配置
export LLM_MODEL=qwen3:0.6b
export LLM_BASE_URL=http://localhost:11434
export LLM_TEMPERATURE=0.7
export LLM_MAX_TOKENS=1000

# 对话配置
export MAX_HISTORY=10
export ENABLE_STREAMING=true
```

## 使用方法

### 基础使用

```bash
python main.py
```

程序启动后会：
1. 监听麦克风输入（默认5秒）
2. 将语音转换为文本
3. 发送给 LLM 生成回复
4. 将回复转换为语音播放

按 `Ctrl+C` 退出程序。

### 自定义配置

```python
from src.assistant import VoiceAssistant

config = {
    "asr": {"engine": "whisper", "model": "base"},
    "tts": {"engine": "edge-tts", "voice": "zh-CN-XiaoxiaoNeural"},
    "llm": {"model": "qwen3:0.6b", "base_url": "http://localhost:11434"},
    "conversation": {"max_history": 20}
}

assistant = VoiceAssistant(config)
assistant.start()

try:
    while True:
        assistant.listen_and_respond(timeout=10.0)
except KeyboardInterrupt:
    assistant.stop()
```

## 项目结构

```
VoiceAssistant/
├── README.md                 # 项目说明
├── 框架设计.md               # 框架设计文档
├── requirements.txt          # 依赖列表
├── pyproject.toml           # 项目配置
├── main.py                  # 入口文件
├── config/                  # 配置模块
│   ├── __init__.py
│   └── settings.py
├── src/                     # 核心模块
│   ├── asr/                 # 语音识别
│   │   ├── base.py
│   │   ├── whisper_asr.py
│   │   └── google_asr.py
│   ├── tts/                 # 语音合成
│   │   ├── base.py
│   │   ├── pyttsx3_tts.py
│   │   └── edge_tts.py
│   ├── llm/                 # LLM 引擎
│   │   ├── engine.py
│   │   └── ollama_client.py
│   ├── conversation/        # 对话管理
│   │   └── manager.py
│   └── assistant/           # 主控制器
│       └── controller.py
├── utils/                   # 工具模块
│   ├── logger.py
│   └── audio.py
└── tests/                   # 测试文件
```

## 模块说明

### ASR 模块（语音识别）

支持多种语音识别引擎：
- **Whisper**: 本地离线识别，支持多语言
- **Google ASR**: 需要 API 密钥（未完全实现）

### TTS 模块（语音合成）

支持多种语音合成引擎：
- **pyttsx3**: 跨平台离线 TTS
- **Edge TTS**: 微软 Edge TTS，支持多种语言和语音

### LLM 引擎

基于 Ollama 的 LLM 对话引擎：
- 支持流式和非流式响应
- 自动管理对话上下文
- 可配置温度和最大 token 数

### 对话管理

- 自动维护对话历史
- 可配置最大历史记录数
- 支持上下文提取

## 性能指标

- 语音识别延迟: < 2秒
- LLM 响应时间: < 5秒（首次）
- 语音合成延迟: < 1秒
- 整体响应时间: < 8秒

## 故障排查

### 1. 无法识别语音

- 检查麦克风权限
- 确认 Whisper 模型已正确安装
- 检查音频设备配置

### 2. LLM 连接失败

- 确认 Ollama 服务正在运行：`ollama serve`
- 检查 `LLM_BASE_URL` 配置
- 确认模型已下载：`ollama list`

### 3. TTS 无法播放

- 检查系统音频设备
- 确认 TTS 引擎依赖已安装
- 尝试切换不同的 TTS 引擎

## 开发计划

- [ ] 实现基础框架 ✅
- [ ] 集成 Whisper ASR ✅
- [ ] 集成 Ollama LLM ✅
- [ ] 实现 TTS 模块 ✅
- [ ] 对话管理功能 ✅
- [ ] 主控制器实现 ✅
- [ ] 测试与优化
- [ ] 文档完善

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

