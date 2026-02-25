#!/usr/bin/env python3
"""
飞书消息监听器 - 后台版本
在当前 Claude Code 会话中启动，将飞书消息打印到终端
Claude Code 会自动看到这些消息并响应
"""
import sys
import os
import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import lark_oapi as lark
from lark_oapi.api.im.v1 import P2ImMessageReceiveV1
from config import APP_ID, APP_SECRET
from message_handler import extract_text_content
from feishu_sender import send_text_message

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHAT_ID_FILE = os.path.join(BASE_DIR, "chat_id.txt")

processed_events = set()


def save_chat_id(chat_id: str):
    with open(CHAT_ID_FILE, "w") as f:
        f.write(chat_id)


def handle_message(data: P2ImMessageReceiveV1) -> None:
    """处理飞书消息"""
    event = data.event
    message = event.message

    # 去重
    event_id = data.header.event_id if data.header else None
    if event_id and event_id in processed_events:
        return
    if event_id:
        processed_events.add(event_id)

    if message.message_type != "text":
        return

    user_input = extract_text_content(message.content)
    if not user_input:
        return

    save_chat_id(message.chat_id)

    # 直接打印消息，Claude Code 会看到
    print(f"\n{'='*60}")
    print(f"[飞书用户消息] {user_input}")
    print(f"{'='*60}")
    print("请回复上面的飞书消息，完成后用 /reply 命令发送回复")
    print()


def main():
    print("=" * 60)
    print("飞书消息监听器已启动")
    print("=" * 60)
    print("飞书消息会显示在这里，你可以直接回复")
    print("使用 Ctrl+C 停止监听")
    print("=" * 60)

    handler = lark.EventDispatcherHandler.builder("", "") \
        .register_p2_im_message_receive_v1(handle_message) \
        .build()

    client = lark.ws.Client(
        APP_ID, APP_SECRET,
        event_handler=handler,
        log_level=lark.LogLevel.INFO
    )

    client.start()


if __name__ == "__main__":
    main()
