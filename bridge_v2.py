#!/usr/bin/env python3
"""
飞书-Claude Code 桥接器 v2
使用 claude --print 模式实现自动化交互
"""
import sys
import os
import subprocess
import threading
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import lark_oapi as lark
from lark_oapi.api.im.v1 import P2ImMessageReceiveV1
from config import APP_ID, APP_SECRET
from message_handler import extract_text_content
from feishu_sender import send_text_message

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHAT_ID_FILE = os.path.join(BASE_DIR, "chat_id.txt")
PYTHON = "/Library/Developer/CommandLineTools/usr/bin/python3"

processed_events = set()
current_chat_id = None


def save_chat_id(chat_id: str):
    global current_chat_id
    current_chat_id = chat_id
    with open(CHAT_ID_FILE, "w") as f:
        f.write(chat_id)


def call_claude(prompt: str) -> str:
    """调用 Claude Code 并返回结果"""
    try:
        result = subprocess.run(
            ["claude", "--print", prompt],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=os.path.expanduser("~")
        )
        return result.stdout.strip() if result.stdout else "（无输出）"
    except subprocess.TimeoutExpired:
        return "⏱️ Claude 响应超时"
    except Exception as e:
        return f"❌ 调用失败: {e}"


def process_message(chat_id: str, user_input: str):
    """处理消息并回复"""
    print(f"📨 收到: {user_input}")
    print("⏳ 正在调用 Claude...")

    # 调用 Claude
    response = call_claude(user_input)

    print(f"📤 Claude 回复: {response[:100]}..." if len(response) > 100 else f"📤 Claude 回复: {response}")

    # 发送到飞书
    send_text_message(chat_id, response)
    print("✅ 已发送到飞书")


def handle_message(data: P2ImMessageReceiveV1) -> None:
    """处理飞书消息"""
    print(f"\n[DEBUG] 收到事件")

    event = data.event
    message = event.message

    event_id = data.header.event_id if data.header else None
    print(f"[DEBUG] event_id: {event_id}")
    print(f"[DEBUG] 已处理事件数: {len(processed_events)}")

    if event_id and event_id in processed_events:
        print(f"[DEBUG] 重复事件，跳过")
        return
    if event_id:
        processed_events.add(event_id)

    print(f"[DEBUG] message_type: {message.message_type}")
    print(f"[DEBUG] content: {message.content}")

    if message.message_type != "text":
        print("[DEBUG] 非文本消息，跳过")
        return

    user_input = extract_text_content(message.content)
    print(f"[DEBUG] 提取的文本: {user_input}")

    if not user_input:
        print("[DEBUG] 文本为空，跳过")
        return

    save_chat_id(message.chat_id)

    # 在新线程中处理，避免阻塞
    print(f"[DEBUG] 启动处理线程")
    thread = threading.Thread(
        target=process_message,
        args=(message.chat_id, user_input)
    )
    thread.start()


def main():
    print("=" * 60)
    print("飞书-Claude Code 桥接器 v2")
    print("=" * 60)
    print("使用 claude --print 模式")
    print("飞书消息 → Claude → 自动回复飞书")
    print("=" * 60)

    handler = lark.EventDispatcherHandler.builder("", "") \
        .register_p2_im_message_receive_v1(handle_message) \
        .build()

    client = lark.ws.Client(
        APP_ID, APP_SECRET,
        event_handler=handler,
        log_level=lark.LogLevel.INFO
    )

    print("🤖 等待飞书消息...")
    client.start()


if __name__ == "__main__":
    main()
