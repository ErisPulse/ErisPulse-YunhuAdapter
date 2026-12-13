[English](platform-features.en.md) | [简体中文](platform-features.md) | [繁體中文](platform-features.zh-TW.md) | [日本語](platform-features.ja.md) | [Русский](platform-features.ru.md)

# Yunhu Platform Features

YunhuAdapter is an adapter built on the Yunhu protocol. It integrates all Yunhu feature modules and provides unified event handling and message operation interfaces.

---

## Document Info

- Module version: 4.7.0
- Maintainer: ErisPulse
- Last updated: 2026-12-13

## Basic Info

- Platform overview: Yunhu is an enterprise-grade instant messaging platform
- Adapter name: YunhuAdapter
- Multi-account support: multiple Yunhu bot accounts can be identified by bot_id and configured
- Chainable modifier support: supports chainable modifier methods such as `.Reply()`
- OneBot12 compatibility: supports sending messages in OneBot12 format

## v5 Paradigm Update (4.4.0)

This adapter has completed the v5 paradigm alignment (incremental upgrade, API compatible):

- **Full official server-side API set** (Api DSL extension methods): edit message, batch send, message list, user/global boards, group member gag, remove group member, group message type control, group tag CRUD, user tagging
- **Standard keyboard segment** (cross-platform interaction component standard): {"type": "keyboard", "data": {"rows": [[{"label", "type": "callback|link", "data"}]]}} segments are automatically converted into Yunhu buttons; the .Buttons(rows) / .Keyboard(rows) modifiers accept the generic structure (native structure remains backward compatible)
- **Standard interaction callback fields**: button click / A2UI events include the standard interaction_id / button_data fields
- **spawn_background task ownership**: the WS connection task now uses `runtime.spawn_background`
- **Framework soft dependency**: runtime detection of ErisPulse>=2.7.1 with a notice; version log printed at startup

### Platform extension actions (call / Api methods)

```python
from ErisPulse import sdk
yunhu = sdk.adapter.get("yunhu")

# Api methods (official server-side API)
await yunhu.Api.edit_message(msg_id, recv_id, "group", "text", {"text": "New content"})
await yunhu.Api.batch_send(["userId1", "userId2"], "text", {"text": "Announcement"})
await yunhu.Api.get_message_list(group_id, "group", before=10)
await yunhu.Api.set_user_board(chat_id, "group", "Board content", expire_time=3600)
await yunhu.Api.dismiss_global_board()
await yunhu.Api.gag_group_member(group_id, user_id, 600)      # Gag for 600 seconds, 0=lift
await yunhu.Api.remove_group_member(group_id, user_id)
await yunhu.Api.set_group_msg_type_limit(group_id, "text,image")
await yunhu.Api.create_group_tag(group_id, "VIP", color="#FF5733")
await yunhu.Api.add_user_tag(group_id, user_id, "VIP")

# Button click callback (standard fields)
from ErisPulse.Core.Event import notice

@notice.on_notice()
async def handle_button(event):
    if event.get("platform") == "yunhu" and event.get("button_data"):
        data = event["button_data"]     # Unified cross-platform value access
        interaction_id = event["interaction_id"]
```

> For the complete standard, see the cross-platform interaction component standard.

## v4.7.0 Official Open API Upgrade

This version aligns with the official Yunhu documentation v2 server APIs and event fields:

- **Official group queries**: `get_group_list` (GET /bot/groups), `get_group_member_list` / `get_group_member_info` (GET /group/members; requires the member-list permission)
- **Official bot info**: `get_self_info` uses GET /bot/info (includes disabled/banned status); bot_id detection uses the official endpoint, with the empty-group probe kept only as a fallback
- **Official group info**: `get_group_info` uses GET /group/info and returns permissions, message type limits and ban status
- **@ notifications**: group sends include `content.at` user ID list
- **Buttons**: normalized rows output `text` / `actionType` (1 link, 2 copy, 3 click-report); native `{text, actionType}` structures pass through
- **Content types**: new `yunhu_post`, `yunhu_live` and `yunhu_content` fallback segments
- **Error codes**: platform 1002 → 10003; 1003/1004/1005/1007 → 34100 (message passed through)
- **Media limits**: image upload 10MB, video/file 20MB; gag duration accepts only 0/600/3600/21600/43200/-1
- **Unrecognized events**: emitted as `notice` with `detail_type="yunhu.unrecognized_event"` (no more `type="unknown"`)

## Standardization Alignment (4.6.2)

This version completes the adapter standardization alignment; response structures and error codes follow the API response specification.

### Account and multi-account closed loop

- **`self.account_id` injected into events** (internal account name): the `self` object of received events carries the name of the account that produced the event; `event.reply()` automatically routes to **the account that accepted the event**, so multi-account scenarios no longer need manual `Using(bot_id)`
- **`call_api` dual-compatible fields**: both `account_id` (standard name) / `_account_id` (legacy name) can specify the account; the framework ApiDSL (`Api.Using(...)`) adapts automatically
- **`Send` reads `send_context`** (event account fallback): when `Send` is called in an event handling context, it defaults to the originating account

### Error code specification

| retcode | Meaning | Description |
|---------|------|------|
| 0 | Success | — |
| 33001 | Network error | Network-class exceptions such as failure to connect to the Yunhu server |
| 34100 | Platform failure | Yunhu returned failure; the original response is kept in `yunhu_raw` |
| 10002 | Unsupported | Resource does not exist (bot/user/group not found) or standard actions with no corresponding platform capability |
| 10003 | Parameter error | Missing or invalid parameters |

> **4.6.2 change**: after the adapter filled in `_platform`, `make_response` automatically carries `yunhu_raw` via the framework, and platform failures uniformly return `34100`; "bot/user/group not found" was adjusted from `34001` to `10002` (resource does not exist).

### Response structure adjustment

The non-standard top-level `self` field of former responses moved into `data.self_info` (including bot_id); the top level keeps only standard fields and `yunhu_raw`:

```json
{
  "status": "ok",
  "retcode": 0,
  "data": {
    "self_info": {"user_id": "bot_id"},
    "messageInfo": {"msgId": "..."}
  },
  "message_id": "123456",
  "message": "",
  "yunhu_raw": {}
}
```

### Unknown events are no longer silently dropped

Unrecognizable Yunhu events now produce `type="unknown"` events (`detail_type` is the original event type; raw data is kept in `yunhu_raw`) with a warning log, so modules can investigate unintegrated event types.

### Platform extension method convention

Historical platform extension methods (`edit_message` / `batch_send` / `set_user_board` / `gag_group_member` / `create_group_tag`, etc.) remain available; **new platform extensions uniformly go through `Api.call("yunhu.xxx", **params)`** (see "Platform extension actions" below).

---
## Supported Send Message Types

All send methods use chainable syntax, for example:
```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

await yunhu.Send.To("user", user_id).Text("Hello World!")
```

Supported send types:
- `.Text(text: str)`: send a plain text message.
- `.Html(html: str)`: send an HTML message. `.HTML(html)` is an alias (consistent with standard Send method naming).
- `.Markdown(markdown: str)`: send a Markdown message.
- `.MergeForward(nodes, title="合并聊天记录")`: send a merged forward message (default title is the literal "合并聊天记录", i.e. "merged chat history"; rendered as a collapsible `<details>` HTML card, sent via the html channel).
- `.A2UI(text: str)`: send an A2UI format message.
- `.Image(file: bytes, stream: bool = False, filename: str = None)`: send an image message; supports streaming upload and custom filenames.
- `.Video(file: bytes, stream: bool = False, filename: str = None)`: send a video message; supports streaming upload and custom filenames.
- `.File(file: bytes, stream: bool = False, filename: str = None)`: send a file message; supports streaming upload and custom filenames.
- `.Batch(target_ids: List[str], message: str, content_type: str = "text", **kwargs)`: batch send messages.
- `.Edit(msg_id: str, text: str, content_type: str = "text", buttons: List = None)`: edit an existing message.
- `.Recall(msg_id: str)`: recall a message.
- `.Board(content: str, content_type: str = "text")`: publish an announcement board. The scope is inferred from `To()` (target specified = local board, unspecified = global board). Chainable modifiers: `.Expire(duration)` relative expiry (seconds), `.ExpireAt(timestamp)` absolute expiry (second-level timestamp), `.ForMember(member_id)` group member board; **empty content automatically turns into dismissing the board**. The legacy explicit-scope form `Board("local", "announcement")` remains compatible.
- `.DismissBoard()`: dismiss an announcement board. The scope is likewise inferred from `To()`; supports `.ForMember(member_id)`; the legacy form `DismissBoard("local")` remains compatible.
- `.Stream(content_type: str, content_generator: AsyncGenerator, **kwargs)`: send a streaming message.

### Group management methods

All group management methods require specifying the group via chainable syntax, for example:
```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

await yunhu.Send.To("group", group_id).Kick(user_id)
```

- `.Kick(user_id: str)`: remove a group member. The bot needs the `allow removing group members` permission.
- `.Ban(user_id: str, duration: int = 600)`: gag a user. `duration` is the gag duration (seconds); 0 lifts it, -1 is permanent. The bot needs the `allow gagging users` permission.
- `.CreateTag(tag: str, color: str = None, desc: str = None, sort: int = None)`: create a group tag. `color` format is #RRGGBB; smaller `sort` comes first. The bot needs the `allow controlling tag groups` permission.
- `.EditTag(tag: str, new_tag: str = None, color: str = None, desc: str = None, sort: int = None)`: edit a group tag. All parameters are optional; omitted ones are unchanged. The bot needs the `allow controlling tag groups` permission.
- `.DeleteTag(tag: str)`: delete a group tag. The bot needs the `allow controlling tag groups` permission.
- `.GetTagList()`: get the group tag list. Returns response data containing a `list` array.
- `.AddUserTag(user_id: str, tag: str)`: add a tag to a user. The bot needs the `allow controlling tag groups` permission.
- `.RemoveUserTag(user_id: str, tag: str)`: remove a tag from a user. The bot needs the `allow controlling tag groups` permission.
- `.SetMsgTypeLimit(types: str)`: control message types in the group. `types` are message type names, comma-separated for multiple (e.g. `"text,image,video"`); an empty string means no restriction. The bot needs the `allow editing group info` permission.

### Message query methods

Get the history message list of a specified conversation (user/group); the target must be specified via chainable syntax, for example:
```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

result = await yunhu.Send.To("group", group_id).GetMessages(before=10)
```

- `.GetMessages(message_id: str = None, before: int = None, after: int = None)`: get conversation history messages. Returns response data containing a `list` array and a `total` count.
  - `message_id`: message ID (optional). When omitted, combined with `before` it returns the latest N messages.
  - `before`: return N messages before the specified message ID.
  - `after`: return N messages after the specified message ID.
  - > **Note:** at least one of `before` and `after` must be specified and greater than 0, otherwise the server returns no messages.

Board scope is inferred automatically from `To()`:
- `To(target_type, target_id)` specified → local board (specified user/group)
- `To()` unspecified → global board

```python
# Local board (relative expiry after 60 seconds)
await yunhu.Send.To("group", group_id).Expire(60).Board("Announcement", content_type="markdown")

# Group member board (visible only to the specified member)
await yunhu.Send.To("group", group_id).ForMember(user_id).Board("Visible only to you")

# Absolute timestamp expiry
await yunhu.Send.To("group", group_id).ExpireAt(1785208268).Board("Expires at the specified time")

# Global board
await yunhu.Send.Board("Global announcement")

# Clear the local board (empty content → auto dismiss)
await yunhu.Send.To("group", group_id).Board("")
```

### Button parameter notes

The `buttons` parameter is a nested list describing button layout and behavior. Each button object contains:

| Field | Type | Required | Description |
|--------------|--------|----------|----------------------------------------------------------------------|
| `text` | string | Yes | Text on the button |
| `actionType` | int | Yes | Action type:<br>`1`: jump to URL<br>`2`: copy<br>`3`: click report |
| `url` | string | No | Used when `actionType=1`; the target URL to jump to |
| `value` | string | No | When `actionType=2`, this value is copied to the clipboard<br>When `actionType=3`, this value is sent to the subscriber |

Example:
```python
buttons = [
    [
        {"text": "Copy", "actionType": 2, "value": "xxxx"},
        {"text": "Click to jump", "actionType": 1, "url": "http://www.baidu.com"},
        {"text": "Report event", "actionType": 3, "value": "xxxxx"}
    ]
]
await yunhu.Send.To("user", user_id).Buttons(buttons).Text("Message with buttons")
```
> **Note:**
> - Only clicks on **button report event** buttons produce a push; **copy** and **jump URL** produce no push.

### Chainable modifier methods (composable)

Chainable modifier methods return `self`, support chaining, and must be called before the final send method:

- `.Reply(message_id: str)`: reply to a specific message.
- `.At(user_id: str)`: @ a specific user.
- `.AtAll()`: @ everyone.
- `.Buttons(buttons: List)`: add buttons.

### Chaining examples

```python
# Basic send
await yunhu.Send.To("user", user_id).Text("Hello")

# Reply to a message
await yunhu.Send.To("group", group_id).Reply(msg_id).Text("Reply message")

# Reply + buttons
await yunhu.Send.To("group", group_id).Reply(msg_id).Buttons(buttons).Text("Message with reply and buttons")
```

### Group management examples

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# Remove a group member
await yunhu.Send.To("group", group_id).Kick(user_id)

# Gag a user (10 minutes)
await yunhu.Send.To("group", group_id).Ban(user_id, duration=600)

# Lift the gag
await yunhu.Send.To("group", group_id).Ban(user_id, duration=0)

# Permanent gag
await yunhu.Send.To("group", group_id).Ban(user_id, duration=-1)

# Create a group tag
await yunhu.Send.To("group", group_id).CreateTag("VIP user", color="#FF5733", desc="VIP member")

# Edit a group tag
await yunhu.Send.To("group", group_id).EditTag("VIP user", new_tag="SVIP user", color="#33C4FF")

# Delete a group tag
await yunhu.Send.To("group", group_id).DeleteTag("VIP user")

# Get the group tag list
result = await yunhu.Send.To("group", group_id).GetTagList()

# Add a tag to a user
await yunhu.Send.To("group", group_id).AddUserTag(user_id, "VIP user")

# Remove a user tag
await yunhu.Send.To("group", group_id).RemoveUserTag(user_id, "VIP user")

# Set message type restrictions
await yunhu.Send.To("group", group_id).SetMsgTypeLimit("text,image,video")

# Remove message type restrictions
await yunhu.Send.To("group", group_id).SetMsgTypeLimit("")
```

### Message query examples

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# Get the latest 10 messages of a group (10 returned)
result = await yunhu.Send.To("group", group_id).GetMessages(before=10)

# Get 10 messages before a message ID in a group (11 returned)
result = await yunhu.Send.To("group", group_id).GetMessages(message_id="msg_xxx", before=10)

# Get 10 messages before and after a message ID in a group (21 returned)
result = await yunhu.Send.To("group", group_id).GetMessages(message_id="msg_xxx", before=10, after=10)

# Get user conversation history messages
result = await yunhu.Send.To("user", user_id).GetMessages(message_id="msg_xxx", before=10)
```

### OneBot12 message support

The adapter supports sending messages in OneBot12 format for cross-platform message compatibility:

- `.Raw_ob12(message: List[Dict], **kwargs)`: send a message in OneBot12 format.

```python
# Send a OneBot12 format message
ob12_msg = [{"type": "text", "data": {"text": "Hello"}}]
await yunhu.Send.To("user", user_id).Raw_ob12(ob12_msg)

# Combined with chainable modifiers
ob12_msg = [{"type": "text", "data": {"text": "Reply message"}}]
await yunhu.Send.To("group", group_id).Reply(msg_id).Raw_ob12(ob12_msg)
```

## Standard API Actions (ApiDSL)

> [!NOTE]
> This feature requires ErisPulse **2.7.0+** and YunhuAdapter **4.3.0+**.

Besides chainable `Send`, the adapter provides an inner `Api` class exposing OneBot12 standard API actions and Yunhu platform extension actions. All methods return the standard response format.

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# Info queries (via public Web API, no authentication needed)
result = await yunhu.Api.get_self_info()              # Bot's own info
result = await yunhu.Api.get_user_info("7058262")     # Any user's info
result = await yunhu.Api.get_group_info("635409929")  # Group info

# File operations
result = await yunhu.Api.upload_file(type="path", name="a.png", path="./a.png")
result = await yunhu.Api.get_file("https://chat-file.jwznb.com/xxx")

# Recall a message (chat_id + chat_type additionally required)
await yunhu.Api.delete_message("msg_id", chat_id="123", chat_type="group")

# Multi-account: specify a Bot account
info = await yunhu.Api.Using("bot1").get_self_info()
```

### Supported standard actions

| Method | Description | Data source |
|------|------|---------|
| `get_self_info()` | Bot's own info | Official open API (GET /bot/info; falls back to public Web API) |
| `get_user_info(user_id)` | User info (any user queryable) | Public Web API (user/homepage) |
| `get_group_info(group_id)` | Group info (profile/permissions/ban/type limits) | Official open API (GET /group/info) |
| `get_group_list(page=1, size=20)` | Groups the bot has joined | Official open API (GET /bot/groups) |
| `get_group_member_list(group_id, page=1, size=100)` | Group members (requires permission) | Official open API (GET /group/members) |
| `get_group_member_info(group_id, user_id)` | Single group member (paged scan) | Official open API (GET /group/members) |
| `upload_file(*, type, name, ...)` | Upload a file (image/video/file; 10MB/20MB limits); `call_api("upload_file", ...)` same route | Bot open API |
| `get_file(file_id)` | Get a file (file_id is the URL; downloaded with Referer automatically attached and returned as base64); `call_api("get_file", ...)` same route | Proxied download |
| `delete_message(message_id, *, chat_id, chat_type)` | Recall a message | Bot open API (/bot/recall) |
| `get_status()` | Runtime status (local) | Adapter local |
| `get_version()` | Version info (local) | Adapter local |
| `get_supported_actions()` | List of supported action names (answered locally, independent of accounts and network); `call_api("get_supported_actions")` same | Adapter local |

#### Action declaration (get_supported_actions)

data is a sorted array of action names, listing only standard actions with local implementations on the adapter side:

`delete_message` / `get_file` / `get_group_info` / `get_group_list` / `get_group_member_info` / `get_group_member_list` / `get_self_info` / `get_status` / `get_supported_actions` / `get_user_info` / `get_version` / `upload_file`

- `delete_message` additionally requires `chat_id` + `chat_type` (returns 10003 when missing); `upload_file` auto-detects the image/video/file category
- Unimplemented standard actions (see next section) return 10002 locally before account resolution and network, and are not listed in the declaration
- Platform endpoints (e.g. `/bot/send`) and `yunhu.*` extension actions pass through to the open API and are not listed in the declaration
- `send_message` is sent via the Send DSL and is not in the call_api action declaration; `call_api("send_message")` answers 10002

#### Media messages and hotlink protection (4.6.3)

The Yunhu media CDN (`chat-img.jwznb.com`, etc.) enables **Referer hotlink protection**: bare `GET` always returns `403`; `Referer: https://im.jwzhd.com/` must be attached.

- When a media message (image/video/file/audio) is received, the media segment's `data.headers.Referer` in the event already carries this value; modules downloading on their own should attach this header
- Or use `call_api("get_file", file_id=<url>)` directly; the adapter proxies the download and returns base64 (hotlink protection handled automatically)

```python
seg = event["message"][0]          # {"type": "image", "data": {...}}
img = await bot.call_api("get_file", file_id=seg["data"]["url"])
raw_bytes = base64.b64decode(img["data"]["base64"])
```

> **Note**: `get_user_info` is implemented via an **unofficial public Web API** (chat-web-go.jwzhd.com); `get_self_info` / `get_group_info` use the official open API; `get_self_info` falls back to the public Web API on failure. Failures return standard error responses.

### Unsupported standard actions

The following standard actions have no corresponding Yunhu API; calling them returns `retcode=10002` (unsupported operation):
- `get_friend_list` (the Bot open API's "bot user list" is still pending launch)
- `set_group_name` / `leave_group`
- Guild/channel actions: `get_guild_info` / `get_guild_list` / `set_guild_name` / `get_guild_member_info` / `get_guild_member_list` / `leave_guild` / `get_channel_info` / `get_channel_list` / `set_channel_name` / `get_channel_member_info` / `get_channel_member_list` / `leave_channel`
- Meta action `get_latest_events`
- `send_message` (direct `call_api` only; send via the Send DSL)
- `upload_file_fragmented` / `get_file_fragmented` (including prepare/transfer/finish stage methods; Yunhu has no fragmented transfer interface)

### Platform extension actions

Call Yunhu-specific actions via `Api.call("yunhu.xxx", **params)` (parameters use OB12-style naming; the adapter translates them into Yunhu fields automatically):

| Extension action | Description | Equivalent Send method |
|---------|------|---------------|
| `yunhu.recall` | Recall a message (msg_id, chat_id, chat_type) | `Send.To(...).Recall(msg_id)` |
| `yunhu.kick` | Remove a group member (group_id, user_id) | `Send.To("group", g).Kick(uid)` |
| `yunhu.ban` | Gag (group_id, user_id, duration) | `Send.To("group", g).Ban(uid, duration)` |
| `yunhu.unban` | Lift a gag (group_id, user_id) | `Send.To("group", g).Ban(uid, duration=0)` |
| `yunhu.tag.create/edit/delete/list` | Group tag CRUD (group_id, ...) | `Send.To("group", g).CreateTag(...)`, etc. |
| `yunhu.tag.relate` / `yunhu.tag.relate_cancel` | Add/remove a user tag | `Send.To("group", g).AddUserTag(...)`, etc. |
| `yunhu.set_member_title` / `yunhu.unset_member_title` | **Semantic aliases for member titles** (tag ≈ title; internally mapped to tag.relate) | — |
| `yunhu.msg_type_limit` | Group message type restriction (group_id, type) | `Send.To("group", g).SetMsgTypeLimit(...)` |
| `yunhu.get_messages` | Get history messages (chat_id, chat_type, message_id?, before?, after?) | `Send.To(...).GetMessages(...)` |
| `yunhu.bot_info` | Public bot-info query (bot_id) | — |
| `yunhu.user_homepage` | Public user homepage query (user_id) | — |

```python
# Platform extension examples
await yunhu.Api.call("yunhu.kick", group_id="123", user_id="456")
await yunhu.Api.call("yunhu.set_member_title", group_id="123", user_id="456", title="VIP")
result = await yunhu.Api.call("yunhu.get_messages", chat_id="123", chat_type="group", before=10)
```

> **Tags and titles**: Yunhu's "tag" is semantically equivalent to the OneBot12 group member `title`. `yunhu.set_member_title` is a native semantic alias of `yunhu.tag.relate`; both map internally to the same endpoint. In group message events the sender role is mapped from `senderUserLevel` to the standard `role` field (owner/admin/member).

## Send Method Return Values

All send methods return a Task object that can be awaited directly for the send result. Results follow the ErisPulse adapter standardized return specification:

```python
{
    "status": "ok",           // Execution status
    "retcode": 0,             // Return code
    "data": {...},            // Response data (self_info includes bot_id; see "Response structure adjustment")
    "message_id": "123456",   // Message ID
    "message": "",            // Error message
    "yunhu_raw": {...}        // Original response data
}
```

> **4.6.2 change**: the non-standard top-level `self` field of former responses has moved into `data.self_info`. To get bot_id, use `result["data"]["self_info"]["user_id"]` instead.

## Platform-Specific Event Types

Check platform=="yunhu" before using these platform features.

### Key differences

1. Platform-specific event types:
    - Forms (e.g. form commands): yunhu_form
    - Sticker/expression message segment: yunhu_expression
    - Button click: yunhu_button_click
    - A2UI button click: yunhu_a2ui_button
    - Bot settings: yunhu_bot_setting
    - Shortcut menu: yunhu_shortcut_menu
2. Standard field extensions (4.3.0+):
    - Message events gain the standard `role` field (mapped from Yunhu `senderUserLevel` to `owner`/`admin`/`member`)
    - New `user_avatar` field (sender avatar URL)
3. Extension fields:
    - All platform-specific fields are marked with the yunhu_ prefix
    - Raw data is kept in the yunhu_raw field
    - In private chats, self.user_id is the bot ID

### Special field examples

```python
# Form command
{
  "type": "message",
  "detail_type": "private",
  "yunhu_command": {
    "name": "form command name",
    "id": "command ID",
    "form": {
      "fieldID1": {
        "id": "fieldID1",
        "type": "input/textarea/select/radio/checkbox/switch",
        "label": "field label",
        "value": "field value"
      }
    }
  }
}

# Button event
{
  "type": "notice",
  "detail_type": "yunhu_button_click",
  "user_id": "ID of the user who clicked",
  "user_nickname": "user nickname",
  "message_id": "message ID",
  "yunhu_button": {
    "id": "button ID (may be empty)",
    "value": "button value"
  }
}

# A2UI button event
{
  "type": "notice",
  "detail_type": "yunhu_a2ui_button",
  "user_id": "operating user ID",
  "user_nickname": "user nickname",
  "message_id": "message ID",
  "yunhu_a2ui": {
    "recv_id": "receiver ID",
    "recv_type": "receiver type",
    "action_name": "action name",
    "source_component_id": "source component ID",
    "form_context": {},
    "interaction_json": "interaction data JSON string"
  }
}

### Button click event handling example

```python
from ErisPulse.Core.Event import notice

@notice.on_notice()
async def handle_yunhu_notice(event):
    """Handle Yunhu notice events

    Use the generic on_notice() decorator to handle all notice events,
    then distinguish notice types by detail_type.
    event.reply() automatically replies via the Yunhu platform.
    """
    # Check whether this is a button click event
    if event.get("detail_type") == "yunhu_button_click":
        user_id = event.get_user_id()
        user_nickname = event.get_user_nickname()
        button_value = event.get("yunhu_button", {}).get("value", "")

        print(f"User {user_nickname}({user_id}) clicked the button: {button_value}")

        # Auto-reply with event.reply() (the correct send method is chosen per platform)
        if button_value == "confirm":
            await event.reply("You clicked the confirm button!")
        elif button_value == "cancel":
            await event.reply("Operation cancelled")
        else:
            await event.reply(f"Received your choice: {button_value}")

    # Handle shortcut menu events
    elif event.get("detail_type") == "yunhu_shortcut_menu":
        menu_id = event.get("yunhu_menu", {}).get("id", "")
        await event.reply(f"Shortcut menu triggered: {menu_id}")

    # Handle bot setting changes
    elif event.get("detail_type") == "yunhu_bot_setting":
        settings = event.get("yunhu_setting", {})
        await event.reply(f"Settings updated: {settings}")

    # Handle A2UI button events
    elif event.get("detail_type") == "yunhu_a2ui_button":
        a2ui = event.get("yunhu_a2ui", {})
        action_name = a2ui.get("action_name", "")
        form_context = a2ui.get("form_context", {})
        await event.reply(f"A2UI action: {action_name}, form data: {form_context}")
```

### Sending messages with buttons via chaining

```python
from ErisPulse import sdk

yunhu = sdk.adapter.get("yunhu")

buttons = [
    [
        {"text": "Confirm", "actionType": 3, "value": "confirm"},
        {"text": "Cancel", "actionType": 3, "value": "cancel"},
        {"text": "View details", "actionType": 1, "url": "http://example.com/detail"}
    ]
]

# Send a message with buttons to a group
await yunhu.Send.To("group", "123456").Buttons(buttons).Text("Please confirm the following operation")

# Send a message with buttons to a user's private chat
await yunhu.Send.To("user", "789").Buttons(buttons).Text("Please choose your preferences")
```

### Sending A2UI messages

```python
from ErisPulse import sdk

yunhu = sdk.adapter.get("yunhu")

# Send an A2UI message
await yunhu.Send.To("user", user_id).A2UI("A2UI interactive card content")
```

# Bot settings
{
  "type": "notice",
  "detail_type": "yunhu_bot_setting",
  "group_id": "group ID (may be empty)",
  "user_nickname": "user nickname",
  "yunhu_setting": {
    "settingItemID": {
      "id": "settingItemID",
      "type": "input/radio/checkbox/select/switch",
      "value": "setting value"
    }
  }
}

# Shortcut menu
{
  "type": "notice",
  "detail_type": "yunhu_shortcut_menu",
  "user_id": "ID of the user who triggered the menu",
  "user_nickname": "user nickname",
  "group_id": "group ID (if a group chat)",
  "yunhu_menu": {
    "id": "menu ID",
    "type": "menu type (integer)",
    "action": "menu action (integer)"
  }
}
```

## Event Mixin Extension Methods

The adapter registers the following platform-specific methods, available only when `platform == "yunhu"`:

| Method | Return type | Description |
|------|----------|------|
| `get_raw_event()` | `dict` | Get the Yunhu raw event data (`yunhu_raw`) |
| `get_sender_level()` | `str` | Sender's Yunhu native level (owner/administrator/member/unknown) |
| `get_sender_role()` | `str` | Sender's OneBot12 standard role (owner/admin/member) |
| `get_sender_title()` | `str` | Sender title (accessor for the standard `title` field, reserved) |
| `get_sender_avatar()` | `str` | Sender avatar URL |
| `get_command()` | `dict` | Command data (command message events only, `yunhu_command`) |
| `get_button_value()` | `str` | value of a button click event (`yunhu_button.value`) |
| `get_a2ui_action()` | `str` | actionName of an A2UI button event |
| `get_a2ui_form_context()` | `dict` | Form context of an A2UI button event |
| `get_menu_id()` | `str` | Shortcut menu event ID (`yunhu_menu.id`) |
| `get_setting()` | `dict` | Setting data of a bot setting event (`yunhu_setting`) |
| `is_command_message()` | `bool` | Whether this is a command message |
| `is_button_click()` | `bool` | Whether this is a button click event |
| `is_a2ui_button()` | `bool` | Whether this is an A2UI button event |

```python
from ErisPulse.Core.Event import notice

@notice.on_notice()
async def handle_yunhu_notice(event):
    if event.get("platform") != "yunhu":
        return

    if event.is_button_click():
        value = event.get_button_value()
        await event.reply(f"You clicked the button: {value}")

    if event.get("detail_type") == "yunhu_shortcut_menu":
        menu_id = event.get_menu_id()
```

## Extension Field Notes

- All platform-specific fields are marked with the `yunhu_` prefix to avoid conflicts with standard fields
- Raw data is kept in the `yunhu_raw` field for access to the platform's complete original data
- `self.user_id` is the bot ID (taken from bot_id in the configuration)
- Form commands provide structured data via the `yunhu_command` field
- Button click events provide button-related info via the `yunhu_button` field
- A2UI button events provide A2UI interaction info via the `yunhu_a2ui` field
- Bot setting changes provide setting item data via the `yunhu_setting` field
- Shortcut menu operations provide menu-related info via the `yunhu_menu` field
- Sticker/expression messages provide sticker data via the `yunhu_expression` segment (sticker_id, sticker pack ID, image dimensions, etc.)

### Sticker/expression message segment (yunhu_expression)

When a user sends a sticker or expression, the segment type is `yunhu_expression`:

```json
{
  "type": "yunhu_expression",
  "data": {
    "sticker_id": "35154",
    "sticker_pack_id": "1670",
    "expression_id": "0",
    "image_name": "sticker/fabb9077f2ba302402ea871cab3686ad7a3fc52c.gif",
    "width": 500,
    "height": 500
  }
}
```

| Field | Type | Description |
|------|------|------|
| `sticker_id` | string | Unique sticker identifier |
| `sticker_pack_id` | string | Sticker pack ID |
| `expression_id` | string | Expression ID |
| `image_name` | string | Expression image file path |
| `width` | int | Image width (optional) |
| `height` | int | Image height (optional) |

Usage example:
```python
from ErisPulse.Core.Event import message

@message.on_message()
async def handle_message(event):
    if event.get_platform() == "yunhu":
        for segment in event.get("message", []):
            if segment.get("type") == "yunhu_expression":
                data = segment["data"]
                print(f"Sticker received: sticker_id={data['sticker_id']}, pack ID={data['sticker_pack_id']}")
```

---

## Multi-Bot Configuration

### Configuration notes

The Yunhu adapter supports configuring and running multiple Yunhu bot accounts simultaneously.

```toml
# config.toml
[Yunhu_Adapter.accounts.bot1]
token = "your_bot1_token"  # Bot token (required)
mode = "ws"  # Receive mode (optional, default "ws"; allowed values: "ws", "webhook")
webhook_path = "/webhook/bot1"  # Webhook path (optional, default "/webhook")
enabled = true  # Whether enabled (optional, default true)

[Yunhu_Adapter.accounts.bot2]
token = "your_bot2_token"  # Token of the second bot
webhook_path = "/webhook/bot2"  # Independent webhook path
enabled = true
```

**Configuration fields:**
- `token`: API token provided by the Yunhu platform (required)
- `mode`: receive mode (optional, default `"ws"`; allowed values `"ws"`, `"webhook"`)
- `webhook_path`: HTTP path for receiving Yunhu events (optional, default "/webhook"; webhook mode only)
- `enabled`: whether this account is enabled (optional, default true)

**Important notes:**
1. The bot ID on the Yunhu platform is **detected automatically at runtime**; no need to specify it in the configuration
2. In webhook mode each bot should have its own `webhook_path` to receive its own webhook events
3. When configuring webhooks on the Yunhu platform, set the corresponding URL for each bot, e.g.:
   - Bot1: `https://your-domain.com/webhook/bot1`
   - Bot2: `https://your-domain.com/webhook/bot2`

### Specifying the Bot with the Send DSL

Use the `Using()` method to choose which bot sends the message. It accepts two kinds of arguments:
- **Account name**: the bot name in the configuration (e.g. `bot1`, `bot2`)
- **bot_id**: the `bot_id` value in the configuration

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# Send using an account name
await yunhu.Send.Using("bot1").To("user", "user123").Text("Hello from bot1!")

# Send using a bot_id (automatically matched to the corresponding account)
await yunhu.Send.Using("30535459").To("group", "group456").Text("Hello from bot!")

# Without specification, the first enabled bot is used
await yunhu.Send.To("user", "user123").Text("Hello from default bot!")
```

> **Tip:** when using a `bot_id`, the system automatically finds the matching account in the configuration. This is especially useful for event replies: use `event["self"]["user_id"]` directly to reply via the same account.

### Bot identity in events

Received events automatically include the corresponding `bot_id` info (since 4.6.2 the internal account name `self.account_id` is also injected):

```python
from ErisPulse.Core.Event import message

@message.on_message()
async def handle_message(event):
    if event["platform"] == "yunhu":
        # Get the bot ID that triggered the event
        bot_id = event["self"]["user_id"]
        account_id = event["self"].get("account_id", "")  # Internal account name (e.g. bot1)
        print(f"Message from Bot: {bot_id} (account: {account_id})")

        # Since 4.6.2 event.reply() routes automatically to the accepting account; just reply
        await event.reply("Reply message")

        # Explicit account specification still works
        yunhu = adapter.get("yunhu")
        await yunhu.Send.Using(bot_id).To(
            event["detail_type"],
            event["user_id"] if event["detail_type"] == "private" else event["group_id"]
        ).Text("Reply message")
```

> **Tip**: `call_api` supports dual-compatible account fields: `account_id` (standard name) and `_account_id` (legacy name); the framework ApiDSL's `Using()` and the event account fallback (`send_context`) both adapt automatically.

### Log information

The adapter automatically includes `bot_id` info in logs for debugging and tracing:

```
[INFO] [yunhu] [bot:30535459] Private message received from user user123
[INFO] [yunhu] [bot:12345678] Message sent successfully, message_id: abc123
```

### Management interfaces

```python
# Get all account info
bots = yunhu.bots

# Check whether accounts are enabled
bot_status = {
    bot_name: bot_config.enabled
    for bot_name, bot_config in yunhu.bots.items()
}

# Dynamically enable/disable accounts (adapter restart required)
yunhu.bots["bot1"].enabled = False
```

### Legacy configuration compatibility

Legacy `[Yunhu_Adapter.bots.*]` configuration (with the `bot_id` field) is migrated automatically to the `accounts` format (`bot_id` is now detected automatically at runtime; configured values are ignored); migration to the new format is recommended as soon as possible.