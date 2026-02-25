#!/usr/bin/env python3
"""
飞书机器人 - 消息中转站
接收飞书消息，保存到文件，供手动复制到 Claude Code
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import lark_oapi as lark
from lark_oapi.api.im.v1 import P2ImMessageReceiveV1
from config import APP_ID, APP_SECRET
from message_handler import parse_message_event, extract_text_content, is_duplicate_event
from feishu_sender import send_text_message

# 文件路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MESSAGE_FILE = os.path.join(BASE_DIR, "input_queue.txt")
CHAT_ID_FILE = os.path.join(BASE_DIR, "chat_id.txt")


def do_p2_im_message_receive_v1(data: P2ImMessageReceiveV1) -> None:
    """处理消息接收事件"""
    event = data.event
    message = event.message

    print(f"\n[DEBUG] 收到事件")
    print(f"[DEBUG] message_id: {message.message_id}")
    print(f"[DEBUG] chat_id: {message.chat_id}")
    print(f"[DEBUG] message_type: {message.message_type}")
    print(f"[DEBUG] content: {message.content}")

    # 只处理文本消息
    if message.message_type != "text":
        send_text_message(message.chat_id, "目前只支持文本消息")
        return

    # 提取文本
    user_input = extract_text_content(message.content)
    if not user_input:
        return

    print(f"\n{'='*60}")
    print(f"📨 收到飞书消息:")
    print(f"{user_input}")
    print(f"{'='*60}\n")

    # 保存 chat_id
    with open(CHAT_ID_FILE, "w") as f:
        f.write(message.chat_id)

    # 保存消息到文件
    with open(MESSAGE_FILE, "a") as f:
        f.write(user_input + "\n---\n")

    # 回复确认
    send_text_message(message.chat_id, f"✅ 已收到，请复制到 Claude Code:\n\n{user_input}")


def main():
    print("=" * 60)
    print("飞书机器人 - 消息中转站")
    print("=" * 60)
    print(f"APP_ID: {APP_ID}")
    print(f"消息保存位置: {MESSAGE_FILE}")
    print("=" * 60)

    # 清空旧消息
    if os.path.exists(MESSAGE_FILE):
        os.remove(MESSAGE_FILE)

    # 创建事件处理器
    handler = lark.EventDispatcherHandler.builder("", "") \
        .register_p2_im_message_receive_v1(do_p2_im_message_receive_v1) \
        .build()

    # 创建客户端
    client = lark.ws.Client(
        APP_ID,
        APP_SECRET,
        event_handler=handler,
        log_level=lark.LogLevel.DEBUG
    )

    print("\n正在连接飞书服务器...\n")
    client.start()


if __name__ == "__main__":
    main()
