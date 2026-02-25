#!/usr/bin/env python3
"""读取飞书消息队列，输出到终端供 Claude Code 使用"""
import os
import sys
import time

MESSAGE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "input_queue.txt")

def read_messages():
    """读取并清空消息队列"""
    if not os.path.exists(MESSAGE_FILE):
        return []

    with open(MESSAGE_FILE, "r") as f:
        messages = f.readlines()

    # 清空文件
    with open(MESSAGE_FILE, "w") as f:
        f.write("")

    return [m.strip() for m in messages if m.strip()]

def main():
    print("等待飞书消息...")
    while True:
        messages = read_messages()
        for msg in messages:
            print(f"\n{'='*50}")
            print(f"📨 飞书消息: {msg}")
            print(f"{'='*50}\n")
        time.sleep(1)

if __name__ == "__main__":
    main()
