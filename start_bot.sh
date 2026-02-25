#!/bin/bash
# 启动飞书机器人（后台运行）
# 用法: ./start_bot.sh

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# 检查是否已运行
if [ -f "bot.pid" ]; then
    OLD_PID=$(cat bot.pid)
    if ps -p "$OLD_PID" > /dev/null 2>&1; then
        echo "⚠️  机器人已在运行 (PID: $OLD_PID)"
        echo "如需重启，请先运行: ./stop_bot.sh"
        exit 1
    fi
fi

echo "🚀 启动飞书机器人..."
nohup /Library/Developer/CommandLineTools/usr/bin/python3 bot_service.py > bot.log 2>&1 &
echo $! > bot.pid

sleep 2

if ps -p $(cat bot.pid) > /dev/null 2>&1; then
    echo "✅ 机器人已启动 (PID: $(cat bot.pid))"
    echo "📝 日志文件: $SCRIPT_DIR/bot.log"
    echo ""
    echo "使用方法:"
    echo "  查看日志: tail -f $SCRIPT_DIR/bot.log"
    echo "  发送回复: python3 $SCRIPT_DIR/reply.py \"消息内容\""
    echo "  停止机器人: ./stop_bot.sh"
else
    echo "❌ 启动失败，查看日志:"
    cat bot.log
fi
