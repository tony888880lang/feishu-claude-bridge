import json
import lark_oapi as lark
from lark_oapi.api.im.v1 import *
from config import APP_ID, APP_SECRET

# 创建飞书客户端
client = lark.Client.builder() \
    .app_id(APP_ID) \
    .app_secret(APP_SECRET) \
    .build()

def send_text_message(chat_id: str, content: str) -> bool:
    """发送文本消息给用户"""
    # 飞书消息有长度限制，超长时截断
    if len(content) > 4000:
        content = content[:4000] + "\n...(内容过长已截断)"

    request = CreateMessageRequest.builder() \
        .receive_id_type("chat_id") \
        .request_body(CreateMessageRequestBody.builder()
            .receive_id(chat_id)
            .msg_type("text")
            .content(json.dumps({"text": content}))
            .build()) \
        .build()

    response = client.im.v1.message.create(request)

    if not response.success():
        print(f"[错误] 发送消息失败: {response.msg}")
        return False

    print(f"[信息] 消息发送成功")
    return True
