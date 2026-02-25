#!/usr/bin/env python3
"""
飞书机器人 - Claude Code 桥接器
将飞书消息转发到 Claude Code，并将输出发回飞书
"""
import sys
import os
import subprocess
import threading
import time
import select

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import lark_oapi as lark
from config import APP_ID, APP_SECRET
from message_handler import parse_message_event, extract_text_content, is_duplicate_event
from feishu_sender import send_text_message

# 全局变量
claude_process = None
current_chat_id = None
output_buffer = []
buffer_lock = threading.Lock()
