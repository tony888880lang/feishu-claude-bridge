#!/usr/bin/env python3
"""
飞书机器人快捷命令
在 Claude Code 中使用: /feishu start | stop | reply "消息"
"""
import sys
import os
import subprocess

BASE_DIR = "/Users/kekelele/Documents/claude/skill/feishu_bot_skill"
PYTHON = "/Library/Developer/CommandLineTools/usr/bin/python3"


def start():
    """启动机器人"""
    os.chdir(BASE_DIR)
    result = subprocess.run(["bash", "start_bot.sh"], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(result.stderr)


def stop():
    """停止机器人"""
    os.chdir(BASE_DIR)
    result = subprocess.run(["bash", "stop_bot.sh"], capture_output=True, text=True)
    print(result.stdout)


def reply(msg: str):
    """发送回复"""
    result = subprocess.run([PYTHON, f"{BASE_DIR}/reply.py", msg], capture_output=True, text=True)
    print(result.stdout)


def status():
    """查看状态"""
    pid_file = f"{BASE_DIR}/bot.pid"
    if os.path.exists(pid_file):
        with open(pid_file) as f:
            pid = f.read().strip()
        result = subprocess.run(["ps", "-p", pid], capture_output=True)
        if result.returncode == 0:
            print(f"✅ 机器人运行中 (PID: {pid})")
            return
    print("⚠️  机器人未运行")


def logs():
    """查看最近日志"""
    log_file = f"{BASE_DIR}/bot.log"
    if os.path.exists(log_file):
        result = subprocess.run(["tail", "-20", log_file], capture_output=True, text=True)
        print(result.stdout)
    else:
        print("没有日志文件")


def main():
    if len(sys.argv) < 2:
        print("飞书机器人命令:")
        print("  feishu start   - 启动机器人")
        print("  feishu stop    - 停止机器人")
        print("  feishu status  - 查看状态")
        print("  feishu logs    - 查看日志")
        print("  feishu reply \"消息\" - 发送回复")
        return

    cmd = sys.argv[1]
    if cmd == "start":
        start()
    elif cmd == "stop":
        stop()
    elif cmd == "status":
        status()
    elif cmd == "logs":
        logs()
    elif cmd == "reply" and len(sys.argv) > 2:
        reply(" ".join(sys.argv[2:]))
    else:
        print(f"未知命令: {cmd}")


if __name__ == "__main__":
    main()
