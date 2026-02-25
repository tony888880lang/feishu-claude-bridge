# 飞书-Claude Code 桥接器

通过飞书机器人与本地 Claude Code 进行对话。在飞书中发送消息，自动转发给 Claude，Claude 的回复自动发回飞书。

## 功能说明

- 飞书发送消息 → 机器人接收 → 调用本地 Claude Code → 回复自动发回飞书
- 支持多轮对话
- 后台运行，不影响其他工作

## 快速开始

### 方式一：双击启动（推荐）

1. 在 Finder 中找到 `启动飞书机器人.command` 文件
2. 双击运行
3. 首次运行可能需要右键 → 打开 → 确认打开

### 方式二：命令行启动

```bash
cd /Users/kekelele/Documents/claude/skill/feishu_bot_skill
./start.sh
```

## 前置条件

### 1. 安装 Claude Code

确保已安装 Claude Code CLI，并且 `claude` 命令可用：

```bash
claude --version
```

### 2. 飞书应用配置（已完成）

需要在飞书开发者后台完成以下配置：

1. 创建企业自建应用
2. 添加机器人能力
3. 申请权限：
   - `im:message.p2p_msg:readonly` - 读取单聊消息
   - `im:message:send_as_bot` - 发送消息
4. 订阅事件：`im.message.receive_v1`
5. 发布应用

### 3. Python 依赖

程序会自动安装，也可手动安装：

```bash
pip3 install lark-oapi pexpect
```

## 使用方法

1. 启动程序（双击 `启动飞书机器人.command`）
2. 看到 "等待飞书消息..." 表示启动成功
3. 在飞书中找到机器人，发送消息
4. 等待 Claude 回复（通常几秒到几十秒）
5. 回复会自动发送到飞书

## 文件说明

```
feishu_bot_skill/
├── 启动飞书机器人.command  # 双击启动文件
├── start.sh               # 命令行启动脚本
├── bridge_v2.py           # 主程序
├── config.py              # 配置文件（APP_ID、APP_SECRET）
├── feishu_sender.py       # 飞书消息发送
├── message_handler.py     # 消息解析
├── reply.py               # 手动发送回复工具
└── README.md              # 本说明文件
```

## 配置修改

1. 复制示例配置文件：
```bash
cp config.example.py config.py
```

2. 编辑 `config.py`，填入你的飞书应用凭证：
```python
APP_ID = "你的APP_ID"
APP_SECRET = "你的APP_SECRET"
```

或者使用环境变量：
```bash
export FEISHU_APP_ID="你的APP_ID"
export FEISHU_APP_SECRET="你的APP_SECRET"
```

## 常见问题

### Q: 启动后飞书发消息没反应？

检查终端是否显示 `[DEBUG] 收到事件`：
- 没显示：检查飞书应用是否正确配置事件订阅
- 显示了：查看后续日志定位问题

### Q: Claude 响应很慢？

正常现象，Claude 处理需要时间。超时时间默认 120 秒。

### Q: 如何停止程序？

在终端按 `Ctrl+C`

## 技术原理

1. 使用飞书 SDK 的长连接模式接收消息
2. 调用 `claude --print` 命令获取 Claude 回复
3. 通过飞书 API 发送回复消息
