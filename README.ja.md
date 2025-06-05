[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-YunhuAdapter" />

# ErisPulse-YunhuAdapter

**ErisPulse 云湖アダプター — エンタープライズ IM、WebSocket / Webhook デュアルモード**

<p>
  <a href="https://github.com/ErisPulse/ErisPulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/adapter.svg" alt="ErisPulse">
</p>

</div>

---

## 概要
YunhuAdapter は [ErisPulse](https://github.com/ErisPulse/ErisPulse/) アーキテクチャに基づく云湖プロトコルアダプターで、すべての云湖機能モジュールを統合し、統一されたイベント処理とメッセージ操作インターフェースを提供する。

## 使用例

### プラットフォームネイティブイベント → OneBot12 マッピング

すべての云湖ネイティブイベントは自動的に OneBot12 標準形式に変換され、標準デコレーターで監視できる。

| ネイティブイベントタイプ | OneBot12 detail_type | 説明 |
|-------------|---------------------|------|
| message.receive.normal | message | 通常メッセージ |
| message.receive.instruction | message | コマンドメッセージ |
| bot.followed | notice.friend_increase | ユーザーがボットをフォロー |
| bot.unfollowed | notice.friend_decrease | ユーザーがフォロー解除 |
| group.join | notice.group_member_increase | ユーザーがグループに参加 |
| group.leave | notice.group_member_decrease | ユーザーがグループから退出 |
| button.report.inline | notice.yunhu_button_click | ボタンクリック |
| a2ui.button.report | notice.yunhu_a2ui_button | A2UI ボタンクリック |
| bot.shortcut.menu | notice.yunhu_shortcut_menu | ショートカットメニュー |
| bot.setting | notice.yunhu_bot_setting | ボット設定変更 |

---

## メッセージ送信例

```python
# テキストメッセージを送信
await yunhu.Send.To("user", "user123").Text("Hello World!")

# 画像を送信（カスタムファイル名対応）
with open("image.png", "rb") as f:
    image_data = f.read()
await yunhu.Send.To("user", "user123").Image(image_data, filename="my_image.png")

# 動画を送信（ストリーミングアップロード対応）
async def video_generator():
    with open("video.mp4", "rb") as f:
        while chunk := f.read(8192):
            yield chunk

await yunhu.Send.To("group", "group456").Video(video_generator(), stream=True)

# ファイルを送信（カスタムファイル名とストリーミングアップロード対応）
async def file_generator():
    with open("document.pdf", "rb") as f:
        while chunk := f.read(8192):
            yield chunk

await yunhu.Send.To("group", "group456").File(file_generator(), filename="ドキュメント.pdf", stream=True)

# リッチテキスト (HTML) を送信
await yunhu.Send.To("group", "group456").Html("<b>太字</b>メッセージ")

# Markdown 形式メッセージを送信
await yunhu.Send.To("user", "user123").Markdown("# タイトル\n- リスト項目")

# A2UI インタラクティブカードを送信
await yunhu.Send.To("user", "user123").A2UI("A2UIインタラクティブカード内容")

# Raw OneBot12 形式メッセージを送信
await yunhu.Send.To("user", "user123").Raw_ob12([{"type": "text", "data": {"text": "Hello"}}])

# ボタン付きテキストメッセージを送信
buttons = [[{"text": "クリック", "actionType": 3, "value": "clicked"}]]
await yunhu.Send.To("user", "user123").Buttons(buttons).Text("ボタン付きメッセージ")

# 一括送信（コンテンツタイプ指定）
await yunhu.Send.To("user", ["user1", "user2"]).Batch(["user1", "user2"], "一括通知", content_type="text")

# 既存メッセージを編集（コンテンツタイプ指定）
await yunhu.Send.To("user", "user123").Edit("msg_abc123", "変更後の内容", content_type="text")

# メッセージを撤回
await yunhu.Send.To("group", "group456").Recall("msg_abc123")

# ストリーミングメッセージを送信
async def stream_generator():
    for i in range(5):
        yield f"これは第 {i+1} セグメントの内容\n".encode("utf-8")
        await asyncio.sleep(1)

await yunhu.Send.To("user", "user123").Stream("text", stream_generator())

# グローバル公告を公開（To なしはグローバル）
await yunhu.Send.Board("重要公告")

# 指定ユーザーの掲示板を公開（To ありはローカル）
await yunhu.Send.To("user", "user123").Board("指定ユーザー掲示板")

# 1 時間後に期限切れの掲示板を公開（相対時間）
await yunhu.Send.Expire(3600).Board("1時間後に期限切れ")

# 指定タイムスタンプで期限切れの掲示板を公開（絶対タイムスタンプ、秒単位）
await yunhu.Send.To("group", "big").ExpireAt(1785208268).Board("指定時刻後に期限切れ")

# 特定グループの特定ユーザーのみ閲覧可能な掲示板を公開
await yunhu.Send.To("group", "big").ForMember("11451419180").Board("特定グループの特定ユーザーのみ閲覧可能")

# 特定メッセージタイプの掲示板を送信
await yunhu.Send.To("group", "big").Board("掲示板内容", content_type="markdown")

# 掲示板を取り消す
await yunhu.Send.To("group", "group456").DismissBoard()
await yunhu.Send.DismissBoard()

# グループ管理：メンバーを退出させる
await yunhu.Send.To("group", "group456").Kick("user789")

# グループ管理：ユーザーをミュート（10分）
await yunhu.Send.To("group", "group456").Ban("user789", duration=600)

# グループ管理：ミュート解除
await yunhu.Send.To("group", "group456").Ban("user789", duration=0)

# グループ管理：グループタグを作成
await yunhu.Send.To("group", "group456").CreateTag("VIP", color="#FF5733", desc="VIP会員")

# グループ管理：グループタグを変更
await yunhu.Send.To("group", "group456").EditTag("VIP", new_tag="SVIP", color="#33C4FF")

# グループ管理：グループタグを削除
await yunhu.Send.To("group", "group456").DeleteTag("VIP")

# グループ管理：グループタグ一覧を取得
result = await yunhu.Send.To("group", "group456").GetTagList()

# グループ管理：ユーザーにタグを付与
await yunhu.Send.To("group", "group456").AddUserTag("user789", "VIP")

# グループ管理：ユーザータグを削除
await yunhu.Send.To("group", "group456").RemoveUserTag("user789", "VIP")

# グループ管理：メッセージタイプを制限
await yunhu.Send.To("group", "group456").SetMsgTypeLimit("text,image,video")

# セッション履歴メッセージを取得（ユーザー/グループどちらも可）
# グループの直近10件を取得
result = await yunhu.Send.To("group", "group456").GetMessages(before=10)

# 指定メッセージIDの前後各10件を取得（計21件）
result = await yunhu.Send.To("group", "group456").GetMessages(message_id="msg_xxx", before=10, after=10)
```

> Text/Html/Markdown の送信は list で複数 id を渡して一括送信可能 | `await yunhu.Send.To("user", ["user1", "user2"]).Batch("一括通知")` は非推奨

---

### 設定説明

初回実行時に設定が生成される。云湖アダプターはマルチボット設定に対応。

#### 初回実行時に生成されるデフォルト設定

```toml
[Yunhu_Adapter.accounts.default]
token = ""            # ボットtoken（必須。実際のtokenに変更すること）
mode = "ws"           # 受信モード: "ws" または "webhook"
webhook_path = "/webhook"  # Webhookパス（webhookモードのみ有効）
enabled = true
name = ""
```

#### マルチBot設定例

```toml
# WebSocket 常時接続モード（デフォルト）
[Yunhu_Adapter.accounts.bot1]
token = "your_bot1_token"
enabled = true

# Webhook モード（公開サーバーが必要）
[Yunhu_Adapter.accounts.bot2]
token = "your_bot2_token"
mode = "webhook"
webhook_path = "/webhook/bot2"
enabled = true
```

**設定項目の説明：**
- `token`：云湖プラットフォーム提供の API token（必須）
- `mode`：イベント受信モード（任意、デフォルト `"ws"`）
  - `"ws"`：WebSocket 常時接続でイベント受信。グローバル IP 不要、自動再接続対応（デフォルト）
  - `"webhook"`：HTTP Webhook でイベント受信。インターネットから到達可能なサーバーが必要
- `webhook_path`：云湖イベントを受信する HTTP パス（webhook モードのみ、任意、デフォルト "/webhook"）
- `enabled`：このアカウントを有効にするか（任意、デフォルト true）

**重要な注意：**
1. 云湖プラットフォームのボットIDは実行時に自動検出されるため、設定での指定は不要
2. ws モードは `wss://ws.jwzhd.com/subscribe?token=<your_token>` に自動接続し、自動再接続に対応（指数バックオフ、最長 60 秒）
3. webhook モードでは、各 bot は独立した `webhook_path` を持つこと
4. webhook と ws モードは混在使用可能。bot ごとに異なる受信モードを使える

#### シングルBot設定（旧形式互換）

bot が 1 つだけなら旧形式の設定も使用可能（新形式への移行を推奨）：

```toml
# config.toml
[Yunhu_Adapter]
token = "your_yunhu_token"

[Yunhu_Adapter.server]
path = "/webhook"
```

**注意：** 旧形式設定はデフォルト bot に自動移行されるが、`bot_id` は実際の値に手動設定する必要がある。

#### 送信Botの指定

`Using()` メソッドでどの bot で送信するか指定できる：

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# bot1 で送信
await yunhu.Send.Using("bot1").To("user", "user123").Text("Hello from bot1!")

# bot2 で送信
await yunhu.Send.Using("bot2").To("group", "group456").Text("Hello from bot2!")

# 未指定時は最初に有効な bot を使用
await yunhu.Send.To("user", "user123").Text("Hello from default bot!")
```

---

## 云湖プラットフォーム固有機能

云湖プラットフォームの固有機能（固有メッセージセグメントタイプ、拡張フィールドの説明、フォームメッセージイベント、ボタンクリックイベント、ボット設定イベント、ショートカットメニューイベントなど）は[云湖プラットフォーム機能ドキュメント](platform-features.ja.md)を参照。

## シリーズチュートリアル

ゼロから云湖ボット開発を学ぶ：[ErisPulse x 云湖 · シリーズチュートリアル](./YunhuPost/README.md)（インストール設定 → SendDSL → コマンドシステム → データストレージ → インタラクション → Api 標準アクション、全 10 回）。

## イベント監視例

### Event モジュールを使用（推奨）

```python
from ErisPulse import sdk
from ErisPulse.Core.Event import message, notice, command

@message.on_message()
async def handle_message(event):
    if event.get_platform() == "yunhu":
        bot_id = event.get_self_user_id()
        await event.reply(f"メッセージ受信、Bot: {bot_id}")

@notice.on_notice()
async def handle_notice(event):
    if event.get_platform() == "yunhu":
        dt = event.get("detail_type")
        if dt == "yunhu_button_click":
            btn = event.get("yunhu_button", {})
            await event.reply(f"ボタンクリック: {btn.get('value')}")

@command("test")
async def handle_command(event):
    await event.reply("テストコマンドを受信")
```

### 云湖 EventMixin 拡張メソッド

云湖アダプターはイベントオブジェクトにプラットフォーム拡張メソッドを登録しており、イベントハンドラー内で直接呼び出せる：

```python
@message.on_message()
async def handle(event):
    if event.get_platform() != "yunhu":
        return
    # 送信者情報
    role = event.get_sender_role()         # owner / admin / member（標準マッピング）
    avatar = event.get_sender_avatar()     # アバター URL
    level = event.get_sender_level()       # 云湖ネイティブレベル

@notice.on_notice()
async def handle_notice(event):
    if event.is_button_click():
        value = event.get_button_value()   # ボタン値
    elif event.is_a2ui_button():
        action = event.get_a2ui_action()   # A2UI アクション名
        ctx = event.get_a2ui_form_context()  # フォームコンテキスト
```

利用可能メソッド：`get_sender_role` / `get_sender_title` / `get_sender_level` / `get_sender_avatar` / `get_raw_event` / `get_command` / `get_button_value` / `get_a2ui_action` / `get_a2ui_form_context` / `get_menu_id` / `get_setting` / `is_command_message` / `is_button_click` / `is_a2ui_button`。

## 標準 API アクション（Api DSL）

クロスプラットフォーム標準アクションは `Api` 経由で呼び出す（詳細は[プラットフォーム機能ドキュメント](platform-features.ja.md#標準-api-アクションapidsl)）：

```python
yunhu = sdk.adapter.get("yunhu")

# 情報クエリ（公開 Web API、認証不要）
await yunhu.Api.get_self_info()
await yunhu.Api.get_user_info("7058262")
await yunhu.Api.get_group_info("635409929")

# ファイルアップロード / メッセージ撤回
await yunhu.Api.upload_file(type="path", name="a.png", path="./a.png")
await yunhu.Api.delete_message("msg_id", chat_id="123", chat_type="group")

# プラットフォーム拡張アクション
await yunhu.Api.call("yunhu.kick", group_id="123", user_id="456")
await yunhu.Api.call("yunhu.set_member_title", group_id="123", user_id="456", title="VIP")
```

## 注意事項

1. イベントハンドラーはデコレーターによりモジュールロード時に自動登録されるため、手動呼び出しは不要
2. 本番環境では HTTPS のため、webhook アドレスへのサーバーリバースプロキシ設定を推奨
3. バイナリコンテンツ（画像/動画など）は `bytes`、ローカルパス、URL の 3 種類の入力に対応
4. プログラム終了時、フレームワークがアダプターの `shutdown()` を自動呼び出してリソースを解放
5. 云湖プラットフォームのイベントにはボットIDが含まれないため、アダプターは起動時に bot_id を自動探測する（空グループに探測リクエストを送りエラー情報を解析）
6. マルチ Bot 設定時は、各 Bot が独立した `webhook_path` を持ち、云湖プラットフォームで対応 URL を設定すること

---

### 参考リンク

- [ErisPulse メインリポジトリ](https://github.com/ErisPulse/ErisPulse/)
- [云湖公式ドキュメント](https://www.yhchat.com/document/1-3)
- [モジュール開発ガイド](https://github.com/ErisPulse/ErisPulse/tree/main/docs/DEVELOPMENT.md)