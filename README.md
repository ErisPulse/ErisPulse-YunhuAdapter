[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-YunhuAdapter" />

# ErisPulse-YunhuAdapter

**ErisPulse adapter for Yunhu — enterprise IM, dual WebSocket / Webhook modes**

<p>
  <a href="https://github.com/ErisPulse/ErisPulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/adapter.svg" alt="ErisPulse">
</p>

</div>

---

## Introduction
YunhuAdapter is a Yunhu protocol adapter built on the [ErisPulse](https://github.com/ErisPulse/ErisPulse/) architecture. It integrates all Yunhu feature modules and provides unified event handling and message operation interfaces.

## Usage Examples

### Platform native events → OneBot12 mapping

All Yunhu native events are automatically converted into the OneBot12 standard format and can be listened to via standard decorators.

| Native event type | OneBot12 detail_type | Description |
|-------------|---------------------|------|
| message.receive.normal | message | Normal message |
| message.receive.instruction | message | Command message |
| bot.followed | notice.friend_increase | User followed the bot |
| bot.unfollowed | notice.friend_decrease | User unfollowed |
| group.join | notice.group_member_increase | User joined the group |
| group.leave | notice.group_member_decrease | User left the group |
| button.report.inline | notice.yunhu_button_click | Button click |
| a2ui.button.report | notice.yunhu_a2ui_button | A2UI button click |
| bot.shortcut.menu | notice.yunhu_shortcut_menu | Shortcut menu |
| bot.setting | notice.yunhu_bot_setting | Bot setting change |

---

## Message Sending Examples

```python
# Send a text message
await yunhu.Send.To("user", "user123").Text("Hello World!")

# Send an image (custom filename supported)
with open("image.png", "rb") as f:
    image_data = f.read()
await yunhu.Send.To("user", "user123").Image(image_data, filename="my_image.png")

# Send a video (streaming upload supported)
async def video_generator():
    with open("video.mp4", "rb") as f:
        while chunk := f.read(8192):
            yield chunk

await yunhu.Send.To("group", "group456").Video(video_generator(), stream=True)

# Send a file (custom filename and streaming upload supported)
async def file_generator():
    with open("document.pdf", "rb") as f:
        while chunk := f.read(8192):
            yield chunk

await yunhu.Send.To("group", "group456").File(file_generator(), filename="document.pdf", stream=True)

# Send rich text (HTML)
await yunhu.Send.To("group", "group456").Html("<b>bold</b> message")

# Send a Markdown message
await yunhu.Send.To("user", "user123").Markdown("# Title\n- List item")

# Send an A2UI interactive card
await yunhu.Send.To("user", "user123").A2UI("A2UI interactive card content")

# Send a raw OneBot12 format message
await yunhu.Send.To("user", "user123").Raw_ob12([{"type": "text", "data": {"text": "Hello"}}])

# Send a text message with buttons
buttons = [[{"text": "Click", "actionType": 3, "value": "clicked"}]]
await yunhu.Send.To("user", "user123").Buttons(buttons).Text("Message with buttons")

# Batch send (with a content type)
await yunhu.Send.To("user", ["user1", "user2"]).Batch(["user1", "user2"], "Batch notice", content_type="text")

# Edit an existing message (with a content type)
await yunhu.Send.To("user", "user123").Edit("msg_abc123", "Modified content", content_type="text")

# Recall a message
await yunhu.Send.To("group", "group456").Recall("msg_abc123")

# Send a streaming message
async def stream_generator():
    for i in range(5):
        yield f"This is segment {i+1}\n".encode("utf-8")
        await asyncio.sleep(1)

await yunhu.Send.To("user", "user123").Stream("text", stream_generator())

# Publish a global board (no To means global)
await yunhu.Send.Board("Important announcement")

# Publish a board for a specific user (with To means local)
await yunhu.Send.To("user", "user123").Board("Board for a specific user")

# Publish a board expiring in 1 hour (relative duration)
await yunhu.Send.Expire(3600).Board("Expires in one hour")

# Publish a board expiring at a specific timestamp (absolute, seconds)
await yunhu.Send.To("group", "big").ExpireAt(1785208268).Board("Expires at the specified time")

# Publish a board visible only to a specific user in a specific group
await yunhu.Send.To("group", "big").ForMember("11451419180").Board("Visible only to a specific user in a specific group")

# Send a board with a specific content type
await yunhu.Send.To("group", "big").Board("Board content", content_type="markdown")

# Dismiss a board
await yunhu.Send.To("group", "group456").DismissBoard()
await yunhu.Send.DismissBoard()

# Group management: remove a member
await yunhu.Send.To("group", "group456").Kick("user789")

# Group management: mute a user (10 minutes)
await yunhu.Send.To("group", "group456").Ban("user789", duration=600)

# Group management: lift the mute
await yunhu.Send.To("group", "group456").Ban("user789", duration=0)

# Group management: create a group tag
await yunhu.Send.To("group", "group456").CreateTag("VIP", color="#FF5733", desc="VIP member")

# Group management: edit a group tag
await yunhu.Send.To("group", "group456").EditTag("VIP", new_tag="SVIP", color="#33C4FF")

# Group management: delete a group tag
await yunhu.Send.To("group", "group456").DeleteTag("VIP")

# Group management: get the group tag list
result = await yunhu.Send.To("group", "group456").GetTagList()

# Group management: add a tag to a user
await yunhu.Send.To("group", "group456").AddUserTag("user789", "VIP")

# Group management: remove a user tag
await yunhu.Send.To("group", "group456").RemoveUserTag("user789", "VIP")

# Group management: restrict message types
await yunhu.Send.To("group", "group456").SetMsgTypeLimit("text,image,video")

# Get conversation history (user or group)
# Get the latest 10 messages of a group
result = await yunhu.Send.To("group", "group456").GetMessages(before=10)

# Get 10 messages before and after a message ID (21 in total)
result = await yunhu.Send.To("group", "group456").GetMessages(message_id="msg_xxx", before=10, after=10)
```

> Text/Html/Markdown sending supports passing a list of multiple ids for batch sending | `await yunhu.Send.To("user", ["user1", "user2"]).Batch("Batch notice")` is no longer recommended

---

### Configuration

Configuration is generated on first run. The Yunhu adapter supports multi-bot configuration.

#### Default configuration generated on first run

```toml
[Yunhu_Adapter.accounts.default]
token = ""            # Bot token (required, change to your actual token)
mode = "ws"           # Receive mode: "ws" or "webhook"
webhook_path = "/webhook"  # Webhook path (webhook mode only)
enabled = true
name = ""
```

#### Multi-bot configuration example

```toml
# WebSocket persistent connection mode (default)
[Yunhu_Adapter.accounts.bot1]
token = "your_bot1_token"
enabled = true

# Webhook mode (requires a public server)
[Yunhu_Adapter.accounts.bot2]
token = "your_bot2_token"
mode = "webhook"
webhook_path = "/webhook/bot2"
enabled = true
```

**Configuration fields:**
- `token`: API token provided by the Yunhu platform (required)
- `mode`: event receive mode (optional, default `"ws"`)
  - `"ws"`: receive events over a persistent WebSocket connection; no public IP needed; automatic reconnection (default)
  - `"webhook"`: receive events via HTTP Webhook; requires a publicly reachable server
- `webhook_path`: HTTP path for receiving Yunhu events (webhook mode only, optional, default "/webhook")
- `enabled`: whether this account is enabled (optional, default true)

**Important notes:**
1. The bot ID on the Yunhu platform is detected automatically at runtime; no need to specify it in the configuration
2. ws mode connects automatically to `wss://ws.jwzhd.com/subscribe?token=<your_token>` with automatic reconnection (exponential backoff, up to 60 seconds)
3. In webhook mode, each bot should have its own `webhook_path`
4. webhook and ws modes can be mixed; different bots can use different receive modes

#### Single-bot configuration (legacy format compatibility)

With only one bot, the legacy configuration format also works (migration to the new format is recommended):

```toml
# config.toml
[Yunhu_Adapter]
token = "your_yunhu_token"

[Yunhu_Adapter.server]
path = "/webhook"
```

**Note:** legacy configuration is migrated automatically to the default bot, but `bot_id` must be set manually to the actual value.

#### Specifying the sending bot

Use the `Using()` method to choose which bot sends the message:

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# Send using bot1
await yunhu.Send.Using("bot1").To("user", "user123").Text("Hello from bot1!")

# Send using bot2
await yunhu.Send.Using("bot2").To("group", "group456").Text("Hello from bot2!")

# Without specification, the first enabled bot is used
await yunhu.Send.To("user", "user123").Text("Hello from default bot!")
```

---

## Yunhu Platform-Specific Features

See the [Yunhu platform features document](platform-features.en.md) for platform-specific features, including platform-specific message segment types, extension field notes, form message events, button click events, bot setting events, shortcut menu events, and more.

## Tutorial Series

Learn Yunhu bot development from scratch: [ErisPulse x Yunhu · Tutorial Series](./YunhuPost/README.md) (installation & configuration → SendDSL → command system → data storage → interaction → Api standard actions, 10 articles in total).

## Event Listening Examples

### Using the Event module (recommended)

```python
from ErisPulse import sdk
from ErisPulse.Core.Event import message, notice, command

@message.on_message()
async def handle_message(event):
    if event.get_platform() == "yunhu":
        bot_id = event.get_self_user_id()
        await event.reply(f"Message received, Bot: {bot_id}")

@notice.on_notice()
async def handle_notice(event):
    if event.get_platform() == "yunhu":
        dt = event.get("detail_type")
        if dt == "yunhu_button_click":
            btn = event.get("yunhu_button", {})
            await event.reply(f"Button click: {btn.get('value')}")

@command("test")
async def handle_command(event):
    await event.reply("Test command received")
```

### Yunhu EventMixin extension methods

The Yunhu adapter registers platform extension methods on event objects, callable directly in event handlers:

```python
@message.on_message()
async def handle(event):
    if event.get_platform() != "yunhu":
        return
    # Sender info
    role = event.get_sender_role()         # owner / admin / member (standard mapping)
    avatar = event.get_sender_avatar()     # Avatar URL
    level = event.get_sender_level()       # Yunhu native level

@notice.on_notice()
async def handle_notice(event):
    if event.is_button_click():
        value = event.get_button_value()   # Button value
    elif event.is_a2ui_button():
        action = event.get_a2ui_action()   # A2UI action name
        ctx = event.get_a2ui_form_context()  # Form context
```

Available methods: `get_sender_role` / `get_sender_title` / `get_sender_level` / `get_sender_avatar` / `get_raw_event` / `get_command` / `get_button_value` / `get_a2ui_action` / `get_a2ui_form_context` / `get_menu_id` / `get_setting` / `is_command_message` / `is_button_click` / `is_a2ui_button`.

## Standard API Actions (Api DSL)

Cross-platform standard actions are called via `Api` (see the [platform features document](platform-features.en.md#standard-api-actions-apidsl) for details):

```python
yunhu = sdk.adapter.get("yunhu")

# Info queries (public Web API, no authentication needed)
await yunhu.Api.get_self_info()
await yunhu.Api.get_user_info("7058262")
await yunhu.Api.get_group_info("635409929")

# File upload / message recall
await yunhu.Api.upload_file(type="path", name="a.png", path="./a.png")
await yunhu.Api.delete_message("msg_id", chat_id="123", chat_type="group")

# Platform extension actions
await yunhu.Api.call("yunhu.kick", group_id="123", user_id="456")
await yunhu.Api.call("yunhu.set_member_title", group_id="123", user_id="456", title="VIP")
```

## Notes

1. Event handlers are registered automatically via decorators at module load time; no manual calls needed
2. In production, a server reverse proxy pointing to the webhook address is recommended for HTTPS
3. Binary content (images/videos, etc.) accepts three input forms: `bytes`, local path, URL
4. On program exit the framework automatically calls the adapter's `shutdown()` to release resources
5. Yunhu platform events do not contain the bot ID; the adapter probes bot_id automatically at startup (sends a probe request to an empty group and parses the error message)
6. With multi-bot configuration, ensure each bot has its own `webhook_path` and configure the corresponding URL on the Yunhu platform

---

### Reference Links

- [ErisPulse main repository](https://github.com/ErisPulse/ErisPulse/)
- [Yunhu official documentation](https://www.yhchat.com/document/1-3)
- [Module development guide](https://github.com/ErisPulse/ErisPulse/tree/main/docs/DEVELOPMENT.md)