#!/bin/bash
# 飞书-Claude Code 桥接器
# 双击此文件启动

cd "$(dirname "$0")"

PYTHON="/Library/Developer/CommandLineTools/usr/bin/python3"
if [ ! -f "$PYTHON" ]; then
    PYTHON="python3"
fi

echo "============================================================"
echo "  飞书-Claude Code 桥接器"
echo "============================================================"
echo ""
echo "检查依赖..."

$PYTHON -c "import lark_oapi" 2>/dev/null || $PYTHON -m pip install lark-oapi -q
$PYTHON -c "import pexpect" 2>/dev/null || $PYTHON -m pip install pexpect -q

echo "启动中..."
echo "飞书消息 → Claude → 自动回复飞书"
echo "按 Ctrl+C 停止"
echo ""

$PYTHON bridge_v2.py

echo ""
echo "程序已停止，按回车关闭窗口"
read
