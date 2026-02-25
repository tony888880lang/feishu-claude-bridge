import subprocess
import os
from config import CLI_TIMEOUT

# Claude Code 输出缓冲区
claude_output_buffer = []

def run_cli_command(command: str) -> str:
    """执行本地 CLI 命令并返回结果"""
    try:
        result = subprocess.run(
            command,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=CLI_TIMEOUT,
            cwd=os.path.expanduser("~")
        )

        output = result.stdout if result.stdout else ""
        error = result.stderr if result.stderr else ""

        if result.returncode == 0:
            return f"✅ 执行成功:\n{output}" if output else "✅ 执行成功（无输出）"
        else:
            return f"❌ 执行失败:\n{error}" if error else f"❌ 执行失败，返回码: {result.returncode}"

    except subprocess.TimeoutExpired:
        return f"⏱️ 命令执行超时（{CLI_TIMEOUT}秒）"
    except Exception as e:
        return f"❌ 执行错误: {str(e)}"

def add_to_buffer(content: str):
    """添加内容到输出缓冲区"""
    global claude_output_buffer
    claude_output_buffer.append(content)

def get_buffer_content() -> str:
    """获取并清空缓冲区内容"""
    global claude_output_buffer
    content = "\n".join(claude_output_buffer)
    claude_output_buffer = []
    return content

def has_buffer_content() -> bool:
    """检查缓冲区是否有内容"""
    return len(claude_output_buffer) > 0
