#!/bin/bash
# 停止飞书机器人
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

if [ -f "bot.pid" ]; then
    PID=$(cat bot.pid)
    if ps -p "$PID" > /dev/null 2>&1; then
        kill "$PID"
        echo "✅ 机器人已停止 (PID: $PID)"
    else
        echo "⚠️  机器人未在运行"
    fi
    rm -f bot.pid
else
    echo "⚠️  没有找到 PID 文件"
fi
