#!/bin/bash
# 使用 uv 安装环境的快速脚本

set -e

echo "🚀 使用 uv 安装语音助手环境..."

# 检查 uv 是否已安装
if ! command -v uv &> /dev/null; then
    echo "❌ uv 未安装，正在安装 uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    echo "✅ uv 安装完成"
    echo "⚠️  请重新运行此脚本或手动执行: source ~/.cargo/env"
    exit 1
fi

echo "✅ uv 已安装"

# 检查并安装系统依赖
echo "🔍 检查系统依赖..."
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    echo "🍎 检测到 macOS 系统"
    if ! command -v brew &> /dev/null; then
        echo "❌ Homebrew 未安装，请先安装 Homebrew: https://brew.sh"
        exit 1
    fi
    
    # 检查 portaudio 是否已安装
    if ! brew list portaudio &> /dev/null; then
        echo "📦 安装 PortAudio 库（pyaudio 需要）..."
        brew install portaudio
    else
        echo "✅ PortAudio 已安装"
    fi
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    echo "🐧 检测到 Linux 系统"
    if command -v apt-get &> /dev/null; then
        # 检查是否已安装开发库
        if ! dpkg -l | grep -q "portaudio19-dev"; then
            echo "📦 需要安装 PortAudio 开发库（pyaudio 需要）..."
            # 检查是否有 sudo 权限（非交互式）
            if sudo -n true 2>/dev/null; then
                echo "🔧 正在安装 PortAudio 开发库..."
                sudo apt-get update
                sudo apt-get install -y portaudio19-dev python3-dev
            else
                echo "⚠️  需要 sudo 权限来安装系统依赖"
                echo "   请手动运行以下命令："
                echo "   sudo apt-get update"
                echo "   sudo apt-get install -y portaudio19-dev python3-dev"
                echo ""
                echo "   安装完成后，请重新运行此脚本或直接运行: uv sync"
                exit 1
            fi
        else
            echo "✅ PortAudio 开发库已安装"
        fi
    elif command -v yum &> /dev/null; then
        if ! rpm -q portaudio-devel &> /dev/null; then
            echo "📦 需要安装 PortAudio 开发库（pyaudio 需要）..."
            if sudo -n true 2>/dev/null; then
                echo "🔧 正在安装 PortAudio 开发库..."
                sudo yum install -y portaudio-devel python3-devel
            else
                echo "⚠️  需要 sudo 权限来安装系统依赖"
                echo "   请手动运行: sudo yum install -y portaudio-devel python3-devel"
                exit 1
            fi
        else
            echo "✅ PortAudio 开发库已安装"
        fi
    else
        echo "⚠️  无法自动安装系统依赖，请手动安装 portaudio 开发库"
    fi
else
    echo "⚠️  未知的操作系统，请手动安装 PortAudio 库"
fi

# 创建虚拟环境
echo "📦 创建虚拟环境..."
uv venv

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source .venv/bin/activate

# 安装依赖
echo "📥 安装项目依赖..."
uv sync

echo "✅ 安装完成！"
echo ""
echo "📝 使用说明："
echo "   1. 激活虚拟环境: source .venv/bin/activate"
echo "   2. 确保 Ollama 服务运行: ollama serve"
echo "   3. 拉取模型: ollama pull qwen3:0.6b"
echo "   4. 运行程序: python main.py"
echo ""

