#!/usr/bin/env python3
"""
飞书机器人服务 - 后台运行版本
在 Claude Code 中启动，接收飞书消息并输出到当前终端
"""
import sys
import os
import threading
import time
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import lark_oapi as lark
from lark_oapi.api.im.v1 import P2ImMessageReceiveV1
from config import APP_ID, APP_SECRET
from message_handler import extract_text_content
from feishu_sender import send_text_message

# 文件路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHAT_ID_FILE = os.path.join(BASE_DIR, "chat_id.txt")
INPUT_FILE = os.path.join(BASE_DIR, "feishu_input.txt")
OUTPUT_FILE = os.path.join(BASE_DIR, "claude_output.txt")
PID_FILE = os.path.join(BASE_DIR, "bot.pid")

# 已处理的事件ID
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

    # 保存 chat_id
    save_chat_id(message.chat_id)

    # 写入输入文件
    with open(INPUT_FILE, "a") as f:
        f.write(json.dumps({
            "text": user_input,
            "chat_id": message.chat_id,
            "time": time.time()
        }) + "\n")

    # 打印到终端
    print(f"\n{'='*60}")
    print(f"📨 [飞书消息] {user_input}")
    print(f"{'='*60}\n")

    # 确认收到
    send_text_message(message.chat_id, f"✅ 已转发到 Claude Code")


def start_bot():
    """启动机器人"""
    # 保存 PID
    with open(PID_FILE, "w") as f:
        f.write(str(os.getpid()))

    # 清空旧文件
    for f in [INPUT_FILE, OUTPUT_FILE]:
        if os.path.exists(f):
            os.remove(f)

    handler = lark.EventDispatcherHandler.builder("", "") \
        .register_p2_im_message_receive_v1(handle_message) \
        .build()

    client = lark.ws.Client(
        APP_ID, APP_SECRET,
        event_handler=handler,
        log_level=lark.LogLevel.INFO
    )

    print("🤖 飞书机器人已启动，等待消息...")
    client.start()


if __name__ == "__main__":
    start_bot()
