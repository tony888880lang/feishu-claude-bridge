#!/usr/bin/env python3
"""将内容发送到飞书"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from feishu_sender import send_text_message

CHAT_ID_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chat_id.txt")

def get_chat_id():
    """获取保存的 chat_id"""
    if not os.path.exists(CHAT_ID_FILE):
        return None
    with open(CHAT_ID_FILE, "r") as f:
        return f.read().strip()

def main():
    chat_id = get_chat_id()
    if not chat_id:
        print("错误: 没有找到 chat_id，请先从飞书发送一条消息")
        sys.exit(1)

    if len(sys.argv) > 1:
        # 从命令行参数获取消息
        message = " ".join(sys.argv[1:])
    else:
        # 从标准输入读取
        print("请输入要发送的内容 (Ctrl+D 结束):")
        message = sys.stdin.read().strip()

    if not message:
        print("错误: 消息内容为空")
        sys.exit(1)

    print(f"正在发送到飞书...")
    if send_text_message(chat_id, message):
        print("✅ 发送成功")
    else:
        print("❌ 发送失败")

if __name__ == "__main__":
    main()
