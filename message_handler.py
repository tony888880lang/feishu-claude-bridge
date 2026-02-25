import json
from typing import Optional

# 存储已处理的事件ID，用于去重
processed_event_ids = set()

def parse_message_event(data: dict) -> Optional[dict]:
    """解析消息事件，返回关键信息"""
    event = data.get("event", {})
    message = event.get("message", {})

    return {
        "event_id": data.get("header", {}).get("event_id"),
        "message_id": message.get("message_id"),
        "chat_id": message.get("chat_id"),
        "message_type": message.get("message_type"),
        "content": message.get("content"),
        "sender_id": event.get("sender", {}).get("sender_id", {}).get("open_id")
    }

def extract_text_content(content: str) -> str:
    """从消息内容中提取文本"""
    try:
        content_json = json.loads(content)
        return content_json.get("text", "").strip()
    except json.JSONDecodeError:
        return ""

def is_duplicate_event(event_id: str) -> bool:
    """检查是否为重复事件"""
    global processed_event_ids

    if event_id in processed_event_ids:
        return True

    processed_event_ids.add(event_id)

    # 限制集合大小，防止内存溢出
    if len(processed_event_ids) > 10000:
        processed_event_ids = set(list(processed_event_ids)[-5000:])

    return False
