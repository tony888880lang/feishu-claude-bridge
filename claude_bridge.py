#!/usr/bin/env python3
"""
飞书-Claude Code 桥接器
启动一个 Claude Code 子进程，飞书消息作为输入，输出发回飞书
"""
import sys
import os
import threading
import time
import re
import pexpect

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import lark_oapi as lark
from lark_oapi.api.im.v1 import P2ImMessageReceiveV1
from config import APP_ID, APP_SECRET
from message_handler import extract_text_content
from feishu_sender import send_text_message

# 全局变量
claude_process = None
current_chat_id = None
processed_events = set()
output_buffer = []
buffer_lock = threading.Lock()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHAT_ID_FILE = os.path.join(BASE_DIR, "chat_id.txt")


def save_chat_id(chat_id: str):
    global current_chat_id
    current_chat_id = chat_id
    with open(CHAT_ID_FILE, "w") as f:
        f.write(chat_id)


def send_to_feishu(message: str):
    """发送消息到飞书"""
    if current_chat_id and message.strip():
        send_text_message(current_chat_id, message)


def read_claude_output():
    """持续读取 Claude Code 输出并发送到飞书"""
    global claude_process, output_buffer

    last_send_time = time.time()

    while claude_process and claude_process.isalive():
        try:
            # 读取输出，超时0.5秒
            chunk = claude_process.read_nonblocking(size=4096, timeout=0.5)
            if chunk:
                # 清理 ANSI 转义码
                clean = re.sub(r'\x1b\[[0-9;]*[a-zA-Z]', '', chunk)
                clean = re.sub(r'\x1b\][^\x07]*\x07', '', clean)
                clean = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', clean)

                with buffer_lock:
                    output_buffer.append(clean)

                # 打印到终端方便调试
                print(f"[Claude输出] {clean[:100]}..." if len(clean) > 100 else f"[Claude输出] {clean}")

        except pexpect.TIMEOUT:
            pass
        except pexpect.EOF:
            print("[Claude] 进程已结束")
            break
        except Exception as e:
            print(f"读取输出错误: {e}")

        # 每3秒发送一次累积的输出
        if time.time() - last_send_time > 3:
            with buffer_lock:
                if output_buffer:
                    full_output = "".join(output_buffer)
                    output_buffer.clear()
                    if full_output.strip():
                        print(f"[发送到飞书] 长度: {len(full_output)}")
                        send_to_feishu(full_output)
            last_send_time = time.time()


def send_to_claude(message: str):
    """发送消息到 Claude Code"""
    global claude_process
    if claude_process and claude_process.isalive():
        claude_process.sendline(message)
        print(f"📤 已发送到 Claude: {message}")
    else:
        print("❌ Claude Code 未运行")


def handle_feishu_message(data: P2ImMessageReceiveV1) -> None:
    """处理飞书消息，转发到 Claude Code"""
    print("\n[DEBUG] 进入消息处理函数")

    event = data.event
    message = event.message

    print(f"[DEBUG] message_type: {message.message_type}")
    print(f"[DEBUG] content: {message.content}")

    # 去重
    event_id = data.header.event_id if data.header else None
    if event_id and event_id in processed_events:
        print(f"[DEBUG] 重复事件，跳过: {event_id}")
        return
    if event_id:
        processed_events.add(event_id)

    if message.message_type != "text":
        print("[DEBUG] 非文本消息，跳过")
        return

    user_input = extract_text_content(message.content)
    if not user_input:
        print("[DEBUG] 提取文本为空")
        return

    save_chat_id(message.chat_id)

    print(f"\n📨 收到飞书消息: {user_input}")

    # 转发到 Claude Code
    send_to_claude(user_input)


def start_feishu_bot():
    """启动飞书机器人监听"""
    handler = lark.EventDispatcherHandler.builder("", "") \
        .register_p2_im_message_receive_v1(handle_feishu_message) \
        .build()

    client = lark.ws.Client(
        APP_ID, APP_SECRET,
        event_handler=handler,
        log_level=lark.LogLevel.INFO
    )

    print("🤖 飞书机器人已连接，等待消息...")
    client.start()


def main():
    """主函数：启动 Claude Code 并连接飞书"""
    global claude_process

    print("=" * 60)
    print("飞书-Claude Code 桥接器")
    print("=" * 60)

    # 启动 Claude Code（在用户主目录启动，避免信任确认）
    print("🚀 启动 Claude Code...")
    try:
        claude_process = pexpect.spawn(
            "claude",
            encoding="utf-8",
            timeout=300,
            dimensions=(50, 200),
            cwd=os.path.expanduser("~")  # 在主目录启动
        )

        # 等待启动，自动发送回车确认
        time.sleep(2)
        claude_process.sendline("")  # 发送回车确认

    except Exception as e:
        print(f"❌ 启动 Claude Code 失败: {e}")
        print("请确保 claude 命令可用")
        return

    # 启动输出读取线程
    output_thread = threading.Thread(target=read_claude_output, daemon=True)
    output_thread.start()

    # 启动飞书机器人（阻塞）
    start_feishu_bot()


if __name__ == "__main__":
    main()
