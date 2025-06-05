[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-YunhuAdapter" />

# ErisPulse-YunhuAdapter

**ErisPulse 雲湖適配器 — 企業 IM，WebSocket / Webhook 雙模式**

<p>
  <a href="https://github.com/ErisPulse/ErisPulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/adapter.svg" alt="ErisPulse">
</p>

</div>

---

## 簡介
YunhuAdapter 是基於 [ErisPulse](https://github.com/ErisPulse/ErisPulse/) 架構的雲湖協定適配器，整合了所有雲湖功能模組，提供統一的事件處理和訊息操作介面。

## 使用範例

### 平台原生事件 → OneBot12 映射關係

所有雲湖原生事件會自動轉換為 OneBot12 標準格式，可透過標準裝飾器監聽。

| 原生事件類型 | OneBot12 detail_type | 說明 |
|-------------|---------------------|------|
| message.receive.normal | message | 普通訊息 |
| message.receive.instruction | message | 指令訊息 |
| bot.followed | notice.friend_increase | 用戶關注機器人 |
| bot.unfollowed | notice.friend_decrease | 用戶取消關注 |
| group.join | notice.group_member_increase | 用戶加入群組 |
| group.leave | notice.group_member_decrease | 用戶離開群組 |
| button.report.inline | notice.yunhu_button_click | 按鈕點擊 |
| a2ui.button.report | notice.yunhu_a2ui_button | A2UI按鈕點擊 |
| bot.shortcut.menu | notice.yunhu_shortcut_menu | 快捷菜單 |
| bot.setting | notice.yunhu_bot_setting | 機器人設定變更 |

---

## 訊息發送範例

```python
# 發送文本訊息
await yunhu.Send.To("user", "user123").Text("Hello World!")

# 發送圖片（支援自定義文件名）
with open("image.png", "rb") as f:
    image_data = f.read()
await yunhu.Send.To("user", "user123").Image(image_data, filename="my_image.png")

# 發送視訊（支援流式上傳）
async def video_generator():
    with open("video.mp4", "rb") as f:
        while chunk := f.read(8192):
            yield chunk

await yunhu.Send.To("group", "group456").Video(video_generator(), stream=True)

# 發送文件（支援自定義文件名和流式上傳）
async def file_generator():
    with open("document.pdf", "rb") as f:
        while chunk := f.read(8192):
            yield chunk

await yunhu.Send.To("group", "group456").File(file_generator(), filename="文件.pdf", stream=True)

# 發送富文本 (HTML)
await yunhu.Send.To("group", "group456").Html("<b>加粗</b>訊息")

# 發送 Markdown 格式訊息
await yunhu.Send.To("user", "user123").Markdown("# 標題\n- 列表項")

# 發送 A2UI 交互卡片
await yunhu.Send.To("user", "user123").A2UI("A2UI交互卡片內容")

# 發送 Raw OneBot12 格式訊息
await yunhu.Send.To("user", "user123").Raw_ob12([{"type": "text", "data": {"text": "Hello"}}])

# 發送帶按鈕的文本訊息
buttons = [[{"text": "點擊", "actionType": 3, "value": "clicked"}]]
await yunhu.Send.To("user", "user123").Buttons(buttons).Text("帶按鈕的訊息")

# 批量發送訊息（指定內容類型）
await yunhu.Send.To("user", ["user1", "user2"]).Batch(["user1", "user2"], "批量通知", content_type="text")

# 編輯已有訊息（指定內容類型）
await yunhu.Send.To("user", "user123").Edit("msg_abc123", "修改後的內容", content_type="text")

# 撤回訊息
await yunhu.Send.To("group", "group456").Recall("msg_abc123")

# 發送流式訊息
async def stream_generator():
    for i in range(5):
        yield f"這是第 {i+1} 段內容\n".encode("utf-8")
        await asyncio.sleep(1)

await yunhu.Send.To("user", "user123").Stream("text", stream_generator())

# 發佈全局公告（無 To 即為全局）
await yunhu.Send.Board("重要公告")

# 發佈指定用戶看板（有 To 即為本地）
await yunhu.Send.To("user", "user123").Board("指定用戶看板")

# 發佈 1 小時後過期的看板（相對時長）
await yunhu.Send.Expire(3600).Board("一小時後過期")

# 發佈指定時間戳過期的看板（絕對時間戳，秒級）
await yunhu.Send.To("group", "big").ExpireAt(1785208268).Board("指定時間後過期")

# 發佈指定群聊指定用戶可見的看板
await yunhu.Send.To("group", "big").ForMember("11451419180").Board("只有特定群聊特定用戶可見")

# 發送特定訊息類型的看板
await yunhu.Send.To("group", "big").Board("看板內容", content_type="markdown")

# 撤銷看板
await yunhu.Send.To("group", "group456").DismissBoard()
await yunhu.Send.DismissBoard()

# 群組管理：移除群成員
await yunhu.Send.To("group", "group456").Kick("user789")

# 群組管理：用戶禁言（10分鐘）
await yunhu.Send.To("group", "group456").Ban("user789", duration=600)

# 群組管理：解除禁言
await yunhu.Send.To("group", "group456").Ban("user789", duration=0)

# 群組管理：建立群標籤
await yunhu.Send.To("group", "group456").CreateTag("VIP", color="#FF5733", desc="VIP會員")

# 群組管理：修改群標籤
await yunhu.Send.To("group", "group456").EditTag("VIP", new_tag="SVIP", color="#33C4FF")

# 群組管理：刪除群標籤
await yunhu.Send.To("group", "group456").DeleteTag("VIP")

# 群組管理：獲取群標籤列表
result = await yunhu.Send.To("group", "group456").GetTagList()

# 群組管理：給用戶添加標籤
await yunhu.Send.To("group", "group456").AddUserTag("user789", "VIP")

# 群組管理：移除用戶標籤
await yunhu.Send.To("group", "group456").RemoveUserTag("user789", "VIP")

# 群組管理：限制訊息類型
await yunhu.Send.To("group", "group456").SetMsgTypeLimit("text,image,video")

# 獲取會話歷史訊息（用戶/群均可）
# 獲取群最近10條訊息
result = await yunhu.Send.To("group", "group456").GetMessages(before=10)

# 獲取指定訊息ID前後各10條訊息（共21條）
result = await yunhu.Send.To("group", "group456").GetMessages(message_id="msg_xxx", before=10, after=10)
```

> Text/Html/Markdown 的發送支援使用list傳入多個id進行批量發送 | 而不再推薦使用 await yunhu.Send.To("user", ["user1", "user2"]).Batch("批量通知")

---

### 配置說明

首次執行會生成配置。雲湖適配器支援多機器人配置。

#### 首次執行生成的預設配置

```toml
[Yunhu_Adapter.accounts.default]
token = ""            # 機器人token（必填，請修改為實際token）
mode = "ws"           # 接收模式: "ws" 或 "webhook"
webhook_path = "/webhook"  # Webhook路徑（僅webhook模式生效）
enabled = true
name = ""
```

#### 多Bot配置範例

```toml
# WebSocket 長連線模式（預設）
[Yunhu_Adapter.accounts.bot1]
token = "your_bot1_token"
enabled = true

# Webhook 模式（需公網伺服器）
[Yunhu_Adapter.accounts.bot2]
token = "your_bot2_token"
mode = "webhook"
webhook_path = "/webhook/bot2"
enabled = true
```

**配置項說明：**
- `token`：雲湖平台提供的API token（必填）
- `mode`：事件接收模式（可選，預設為`"ws"`）
  - `"ws"`：透過WebSocket長連線接收事件，無需公網IP，支援自動重連（預設）
  - `"webhook"`：透過HTTP Webhook接收事件，需配合公網可存取的伺服器
- `webhook_path`：接收雲湖事件的HTTP路徑（僅webhook模式，可選，預設為"/webhook"）
- `enabled`：是否啟用該帳戶（可選，預設為true）

**重要提示：**
1. 雲湖平台的機器人ID在執行時自動檢測，無需在配置中指定
2. ws模式會自動連線 `wss://ws.jwzhd.com/subscribe?token=<your_token>`，支援自動重連（指數退避，最長60秒）
3. webhook模式下，每個bot應有獨立的`webhook_path`
4. 可以混合使用webhook和ws模式，不同bot可使用不同的接收模式

#### 單Bot配置（相容舊格式）

如果只有一個bot，也可以使用舊格式的配置（但建議遷移到新格式）：

```toml
# config.toml
[Yunhu_Adapter]
token = "your_yunhu_token"

[Yunhu_Adapter.server]
path = "/webhook"
```

**注意：** 舊格式配置會自動遷移為預設bot，但`bot_id`需要手動設定為實際值。

#### 指定發送Bot

可以透過`Using()`方法指定使用哪個bot發送訊息：

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# 使用bot1發送訊息
await yunhu.Send.Using("bot1").To("user", "user123").Text("Hello from bot1!")

# 使用bot2發送訊息
await yunhu.Send.Using("bot2").To("group", "group456").Text("Hello from bot2!")

# 不指定時使用第一個啟用的bot
await yunhu.Send.To("user", "user123").Text("Hello from default bot!")
```

---

## 雲湖平台特有功能

請參考 [雲湖平台特性文件](platform-features.md) 瞭解雲湖平台的特有功能，包括特有訊息段類型、擴展欄位說明、表單訊息事件、按鈕點擊事件、機器人設定事件和快捷菜單事件等內容。

## 系列教程

從零到一學習雲湖機器人開發：[ErisPulse x 雲湖 · 系列教程](./YunhuPost/README.md)（安裝配置 → SendDSL → 命令系統 → 資料存儲 → 交互 → Api 標準動作，共 10 篇）。

## 事件監聽範例

### 使用 Event 模組（推薦）

```python
from ErisPulse import sdk
from ErisPulse.Core.Event import message, notice, command

@message.on_message()
async def handle_message(event):
    if event.get_platform() == "yunhu":
        bot_id = event.get_self_user_id()
        await event.reply(f"收到訊息，Bot: {bot_id}")

@notice.on_notice()
async def handle_notice(event):
    if event.get_platform() == "yunhu":
        dt = event.get("detail_type")
        if dt == "yunhu_button_click":
            btn = event.get("yunhu_button", {})
            await event.reply(f"按鈕點擊: {btn.get('value')}")

@command("test")
async def handle_command(event):
    await event.reply("測試命令已收到")
```

### 雲湖 EventMixin 擴展方法

雲湖適配器為事件對象註冊了平台擴展方法，可在事件處理器中直接呼叫：

```python
@message.on_message()
async def handle(event):
    if event.get_platform() != "yunhu":
        return
    # 發送者資訊
    role = event.get_sender_role()         # owner / admin / member（標準映射）
    avatar = event.get_sender_avatar()     # 頭像 URL
    level = event.get_sender_level()       # 雲湖原生級別

@notice.on_notice()
async def handle_notice(event):
    if event.is_button_click():
        value = event.get_button_value()   # 按鈕值
    elif event.is_a2ui_button():
        action = event.get_a2ui_action()   # A2UI 操作名
        ctx = event.get_a2ui_form_context()  # 表單上下文
```

可用方法：`get_sender_role` / `get_sender_title` / `get_sender_level` / `get_sender_avatar` / `get_raw_event` / `get_command` / `get_button_value` / `get_a2ui_action` / `get_a2ui_form_context` / `get_menu_id` / `get_setting` / `is_command_message` / `is_button_click` / `is_a2ui_button`。

## 標準 API 動作（Api DSL）

跨平台標準動作透過 `Api` 呼叫（詳見 [平台特性文件](platform-features.md#標準-api-動作apidsl)）：

```python
yunhu = sdk.adapter.get("yunhu")

# 資訊查詢（公開 Web API，無需鑑權）
await yunhu.Api.get_self_info()
await yunhu.Api.get_user_info("7058262")
await yunhu.Api.get_group_info("635409929")

# 文件上傳 / 撤回訊息
await yunhu.Api.upload_file(type="path", name="a.png", path="./a.png")
await yunhu.Api.delete_message("msg_id", chat_id="123", chat_type="group")

# 平台擴展動作
await yunhu.Api.call("yunhu.kick", group_id="123", user_id="456")
await yunhu.Api.call("yunhu.set_member_title", group_id="123", user_id="456", title="VIP")
```

## 注意事項

1. 事件處理器透過裝飾器在模組載入時自動註冊，無需手動呼叫
2. 生產環境建議配置伺服器反向代理指向 webhook 位址以實現 HTTPS
3. 二進制內容（圖片/視訊等）支援 `bytes`、本地路徑、URL 三種傳入方式
4. 程序退出時框架會自動呼叫適配器的 `shutdown()` 釋放資源
5. 雲湖平台的事件不包含機器人ID，適配器會在啟動時自動探測 bot_id（向空群發探測請求解析錯誤資訊）
6. 多 Bot 配置時，確保每個 Bot 有獨立的 `webhook_path`，並在雲湖平台配置對應URL

---

### 參考連結

- [ErisPulse 主庫](https://github.com/ErisPulse/ErisPulse/)
- [雲湖官方文件](https://www.yhchat.com/document/1-3)
- [模組開發指南](https://github.com/ErisPulse/ErisPulse/tree/main/docs/DEVELOPMENT.md)
