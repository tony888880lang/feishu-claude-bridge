#!/usr/bin/env python3
"""
发送消息到飞书 - 简化版
用法: python3 reply.py "你的消息"
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from feishu_sender import send_text_message

CHAT_ID_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chat_id.txt")


def get_chat_id():
    if not os.path.exists(CHAT_ID_FILE):
        return None
    with open(CHAT_ID_FILE, "r") as f:
        return f.read().strip()


def reply(message: str) -> bool:
    """发送消息到飞书"""
    chat_id = get_chat_id()
    if not chat_id:
        print("❌ 错误: 没有 chat_id，请先从飞书发送消息")
        return False
    return send_text_message(chat_id, message)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 reply.py \"消息内容\"")
        sys.exit(1)

    msg = " ".join(sys.argv[1:])
    if reply(msg):
        print("✅ 已发送")
    else:
        print("❌ 发送失败")
