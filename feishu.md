# 飞书机器人创建与配置指南

本文档详细说明如何在飞书开发者后台创建机器人并配置事件订阅，实现机器人接收用户消息的功能。

## 一、准备工作

### 1. 确保应用已创建

- 已完成企业自建应用创建
- 已启用机器人能力

### 2. 服务器准备

| 环境 | 说明 |
|------|------|
| 开发环境 | 可使用内网穿透工具（如 localtunnel）获取临时公网地址 |
| 生产环境 | 需要具备公网可访问的服务器地址（HTTPS 推荐） |

---

## 二、配置事件订阅方式（二选一）

### 方式 A：使用长连接接收事件（推荐开发测试）

适合本地开发调试，无需公网服务器。

**配置步骤：**

1. 在应用详情页进入 **开发配置 > 事件与回调**
2. 在 **事件配置** 页签，点击 **订阅方式** 右侧的编辑图标
3. 选择 **使用长连接接收事件**，点击 **保存**

**代码示例（JavaScript）：**

```javascript
// 伪代码示例（具体实现需参考各语言SDK）
const client = new Lark.Client({ appId: "cli_xxx", appSecret: "xxx" });
const wsClient = new Lark.WSClient({...baseConfig});

wsClient.start({
  eventDispatcher: new Lark.EventDispatcher({})
    .register('im.message.receive_v1', async (data) => {
      // 处理接收到的消息
      console.log('收到消息:', data);
    })
});
```

> 详细实现参考：[使用长连接接收事件](https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/event-subscription-guide/long-connection)

---

### 方式 B：将事件发送至开发者服务器（适合生产环境）

需要公网可访问的服务器地址。

**配置步骤：**

1. 在 **事件配置** 页签，点击 **订阅方式** 右侧的编辑图标
2. 选择 **将事件发送至开发者服务器**
3. 填写 **请求地址**（例如：`https://your-server.com/webhook/event`）
4. 点击 **保存**，飞书会发送验证请求到该地址

**服务器验证代码示例（Python）：**

```python
# 服务器需在 1 秒内返回 challenge 字段
@app.route('/webhook/event', methods=['POST'])
def handle_event():
    data = request.get_json()
    if data.get('type') == 'url_verification':
        return jsonify({'challenge': data['challenge']})
```

> 详细配置参考：[将事件发送至开发者服务器](https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/event-subscription-guide/event-subscription-configure-and-receive)

---

## 三、添加接收消息事件

1. 在 **事件与回调** 页面，找到 **已添加事件** 区域，点击 **添加事件**
2. 在搜索框输入 `接收消息`
3. 选择 **接收消息 v2.0**（事件类型：`im.message.receive_v1`）
4. 点击 **确定添加**，此时事件状态会显示为 "未启用"
5. 点击事件右侧的 **申请权限**，确保已开通相关权限

> **关键步骤：** 进入 **版本管理与发布**，创建新版本并提交发布，事件配置才会生效！

---

## 四、验证事件订阅

### 验证步骤

1. 发布应用后，在 **日志检索 > 事件日志检索** 页面可查看事件推送情况
2. 向机器人发送消息，检查是否能收到事件推送

### 未收到事件的排查清单

| 检查项 | 说明 |
|--------|------|
| 服务器响应 | 是否正常返回 200 状态码 |
| 事件配置 | 事件是否已添加并发布 |
| 权限申请 | 权限是否已申请通过 |

---

## 五、事件处理注意事项

### 1. 响应时间

必须在 **3 秒内** 返回 200 状态码，否则飞书会重试推送。

### 2. 消息去重

使用事件体中的字段进行幂等处理：

| 版本 | 去重字段 |
|------|----------|
| v2.0 | `event_id` |
| v1.0 | `uuid` |

### 3. 加密配置

如启用 Encrypt Key，需先解密事件内容。

> 参考：[事件解密](https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/event-subscription-guide/event-subscription-configure-and-receive)

---

## 完成

完成以上步骤后，机器人就能接收用户发送的消息，进而实现与本地 CLI 的交互逻辑。

如果使用长连接方式，推荐参考飞书 SDK 的事件处理示例代码。

---

## 六、解决 "应用未建立长连接" 问题

当选择 "使用长连接接收事件" 并点击保存时提示 "应用未建立长连接"，是因为飞书开放平台需要先检测到应用已通过 SDK 成功建立长连接。请按以下步骤操作：

### 1. 确保长连接客户端已正确启动

#### 检查 SDK 集成代码

确保已按照飞书 SDK 文档正确集成长连接客户端，以下是各语言的最小化示例：

**Python 示例：**

```python
import lark_oapi as lark

def main():
    # 替换为你的APP_ID和APP_SECRET
    app_id = "cli_xxxxxx"
    app_secret = "xxxxxx"

    # 创建事件处理器
    event_handler = lark.EventDispatcherHandler.builder("", "").build()

    # 创建长连接客户端
    ws_client = lark.ws.Client(app_id, app_secret,
                              event_handler=event_handler,
                              log_level=lark.LogLevel.DEBUG)

    # 启动长连接
    ws_client.start()

if __name__ == "__main__":
    main()
```

**Node.js 示例：**

```javascript
import * as Lark from '@larksuiteoapi/node-sdk';

const baseConfig = {
  appId: "cli_xxxxxx",
  appSecret: "xxxxxx"
}

const wsClient = new Lark.WSClient(baseConfig);
wsClient.start({
  eventDispatcher: new Lark.EventDispatcher({})
});
```

#### 验证长连接是否成功建立

启动客户端后，控制台应输出类似以下信息：

```plaintext
connected to wss://open.feishu.cn/ws/event/...
```

如果没有看到此信息，请检查：

- 网络是否能访问公网
- APP_ID 和 APP_SECRET 是否正确（在开发者后台 "凭证与基础信息" 中获取）
- SDK 版本是否最新（Python 需≥1.4.0，Node.js 需≥1.24.0）

### 2. 正确的操作顺序

1. **先启动长连接客户端** - 确保本地服务已成功建立长连接，控制台显示 "connected" 信息
2. **再在开发者后台保存配置** - 只有当飞书服务器检测到应用有活跃的长连接时，才能成功保存 "使用长连接接收事件" 的配置

### 3. 常见问题排查

#### 网络问题

- 检查防火墙是否阻止了 WebSocket 连接
- 确认服务器能访问 `wss://open.feishu.cn` 域名
- 如使用代理，需在 SDK 中配置代理参数

#### SDK 配置问题

确保事件处理器初始化时两个参数为空字符串：

```python
# 正确
event_handler = lark.EventDispatcherHandler.builder("", "").build()

# 错误（不要填写Verification Token）
event_handler = lark.EventDispatcherHandler.builder("token", "").build()
```

#### 多客户端冲突

- 每个应用最多支持 50 个长连接，但保存配置时只需确保至少有一个连接在线
- 关闭其他可能占用连接的进程，只保留一个测试客户端

#### 日志排查

- 开启 SDK 的 DEBUG 日志级别，查看连接过程详细输出
- 检查是否有认证失败信息（通常是 APP_ID 或 APP_SECRET 错误）

### 4. 验证连接状态

成功建立连接后，可以在开发者后台执行以下操作验证：

1. 进入应用的 "事件与回调" 页面
2. 点击 "事件日志检索"
3. 如能看到 "长连接已建立" 的日志，则表示连接成功

> 如果按照以上步骤操作后仍无法解决问题，请参考 [长连接常见问题](https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/event-subscription-guide/long-connection) 或检查 SDK 的错误处理文档。