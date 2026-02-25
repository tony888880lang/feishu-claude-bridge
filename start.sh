#!/bin/bash
# 飞书-Claude Code 桥接器启动脚本

cd "$(dirname "$0")"

echo "============================================================"
echo "  飞书-Claude Code 桥接器"
echo "============================================================"
echo ""

# 检查 Python
PYTHON="/Library/Developer/CommandLineTools/usr/bin/python3"
if [ ! -f "$PYTHON" ]; then
    PYTHON="python3"
fi

# 检查依赖
echo "检查依赖..."
$PYTHON -c "import lark_oapi" 2>/dev/null || {
    echo "安装 lark-oapi..."
    $PYTHON -m pip install lark-oapi -q
}

$PYTHON -c "import pexpect" 2>/dev/null || {
    echo "安装 pexpect..."
    $PYTHON -m pip install pexpect -q
}

echo "依赖检查完成"
echo ""
echo "启动桥接器..."
echo "飞书消息将自动转发给 Claude，回复自动发回飞书"
echo "按 Ctrl+C 停止"
echo ""

$PYTHON bridge_v2.py
