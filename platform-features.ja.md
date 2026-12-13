[English](platform-features.en.md) | [简体中文](platform-features.md) | [繁體中文](platform-features.zh-TW.md) | [日本語](platform-features.ja.md) | [Русский](platform-features.ru.md)

# 云湖プラットフォーム機能ドキュメント

YunhuAdapter は云湖プロトコルに基づくアダプターで、すべての云湖機能モジュールを統合し、統一されたイベント処理とメッセージ操作インターフェースを提供する。

---

## ドキュメント情報

- 対応モジュールバージョン: 4.7.0
- メンテナー: ErisPulse
- 最終更新: 2026-12-13

## 基本情報

- プラットフォーム概要：云湖（Yunhu）はエンタープライズ級インスタントメッセージングプラットフォーム
- アダプター名：YunhuAdapter
- マルチアカウント対応：bot_id で識別して複数の云湖ボットアカウントを設定可能
- チェーン修飾対応：`.Reply()` などのチェーン修飾メソッドに対応
- OneBot12 互換：OneBot12 形式メッセージの送信に対応

## v5 パラダイム更新（4.4.0）

本アダプターは v5 パラダイムアラインメントを完了済み（増分アップグレード、API 互換）：

- **公式サーバーサイド API 全集**（Api DSL 拡張メソッド）：メッセージ編集、一括送信、メッセージリスト、ユーザー/グローバル掲示板、グループメンバーミュート、メンバー退出、グループメッセージタイプ制御、グループタグ CRUD、ユーザーへのタグ付与
- **標準 keyboard セグメント**（クロスプラットフォームインタラクションコンポーネント標準）：{"type": "keyboard", "data": {"rows": [[{"label", "type": "callback|link", "data"}]]}} セグメントは自動的に云湖 buttons に変換。.Buttons(rows) / .Keyboard(rows) 修飾子は汎用構造を受け付ける（ネイティブ構造は後方互換）
- **インタラクションコールバック標準フィールド**：ボタンクリック/A2UI イベントは interaction_id / button_data 標準フィールドを含む
- **spawn_background タスク帰属**：WS 接続タスクは `runtime.spawn_background` を使用
- **フレームワークソフト依存**：実行時に ErisPulse>=2.7.1 を検出して通知。起動時にバージョンログを出力

### プラットフォーム拡張アクション（call / Api メソッド）

```python
from ErisPulse import sdk
yunhu = sdk.adapter.get("yunhu")

# Api メソッド（公式サーバーサイド API）
await yunhu.Api.edit_message(msg_id, recv_id, "group", "text", {"text": "新しい内容"})
await yunhu.Api.batch_send(["userId1", "userId2"], "text", {"text": "公告"})
await yunhu.Api.get_message_list(group_id, "group", before=10)
await yunhu.Api.set_user_board(chat_id, "group", "掲示板内容", expire_time=3600)
await yunhu.Api.dismiss_global_board()
await yunhu.Api.gag_group_member(group_id, user_id, 600)      # 600秒ミュート、0=解除
await yunhu.Api.remove_group_member(group_id, user_id)
await yunhu.Api.set_group_msg_type_limit(group_id, "text,image")
await yunhu.Api.create_group_tag(group_id, "VIP", color="#FF5733")
await yunhu.Api.add_user_tag(group_id, user_id, "VIP")

# ボタンクリックコールバック（標準フィールド）
from ErisPulse.Core.Event import notice

@notice.on_notice()
async def handle_button(event):
    if event.get("platform") == "yunhu" and event.get("button_data"):
        data = event["button_data"]     # クロスプラットフォーム統一値取得
        interaction_id = event["interaction_id"]
```

> 完全な標準説明はクロスプラットフォームインタラクションコンポーネント標準を参照。

## v4.7.0 公式オープン API アップグレード

本バージョンは云湖公式ドキュメント v2 のサーバー API とイベントフィールドに準拠：

- **公式グループ照会**：`get_group_list`（GET /bot/groups）、`get_group_member_list` / `get_group_member_info`（GET /group/members、メンバーリスト権限が必要）
- **ボット情報の公式化**：`get_self_info` は GET /bot/info を使用（停止/封禁状態を含む）。bot_id 取得は公式 API を使用し、空グループ探索はフォールバックのみ
- **グループ情報の公式化**：`get_group_info` は GET /group/info を使用し、権限・メッセージ種別制限・封禁状態を返す
- **@ 通知**：グループ送信時に `content.at` ユーザー ID リストを書き込む
- **ボタン仕様**：標準化されたボタン行は `text` / `actionType`（1 リンク、2 コピー、3 クリック報告）を出力。ネイティブ `{text, actionType}` はそのまま透過
- **コンテンツ種別**：`yunhu_post`、`yunhu_live`、未知種別の `yunhu_content` フォールバックを追加
- **エラーコード**：1002 → 10003、1003/1004/1005/1007 → 34100（message 透過）
- **メディア制限**：画像 10MB、動画/ファイル 20MB。ミュート時間は 0/600/3600/21600/43200/-1 のみ
- **未知イベント**：`notice` + `detail_type="yunhu.unrecognized_event"` に変更（`type="unknown"` は廃止）

## 標準化アラインメント（4.6.2）

本バージョンでアダプターの標準化アラインメントを完了し、レスポンス構造とエラーコードは API レスポンス仕様に準拠する。

### アカウントとマルチアカウントのクローズドループ

- **イベントへの `self.account_id` 注入**（内部アカウント名）：受信イベントの `self` オブジェクトが生成元アカウント名を保持。`event.reply()` は**当該イベントを受理したアカウント**に自動ルーティングされ、マルチアカウント環境で手動 `Using(bot_id)` は不要に
- **`call_api` 二重互換フィールド**：`account_id`（標準名）/ `_account_id`（旧名）のどちらもアカウント指定可能。フレームワーク ApiDSL（`Api.Using(...)`）が自動適応
- **`Send` は `send_context` を読み取る**（イベントアカウントのフォールバック）：イベント処理コンテキストで `Send` を呼び出すとデフォルトで送信元アカウントにフォールバック

### エラーコード仕様

| retcode | 意味 | 説明 |
|---------|------|------|
| 0 | 成功 | — |
| 33001 | ネットワークエラー | 云湖サーバーへの接続失敗などのネットワーク系異常 |
| 34100 | プラットフォーム失敗 | 云湖が失敗を返した。元のレスポンスは `yunhu_raw` に保持 |
| 10002 | 非対応 | リソース不在（ボット/ユーザー/グループが存在しない）またはプラットフォームに対応能力がない標準アクション |
| 10003 | パラメーターエラー | パラメーターの欠落または無効 |

> **4.6.2 の変更**：アダプターが `_platform` を補完した後、`make_response` はフレームワークにより自動的に `yunhu_raw` を付与し、プラットフォーム失敗は一律 `34100` を返す。「ボット/ユーザー/グループ不存在」は `34001` から `10002`（リソース不在）に調整。

### レスポンス構造調整

旧レスポンスのトップレベル非標準 `self` フィールドは `data.self_info` に移動（bot_id を含む）。トップレベルは標準フィールドと `yunhu_raw` のみ保持：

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

### 未知イベントは静かに破棄されなくなった

認識できない云湖イベントは現在 `type="unknown"` イベントを生成し（`detail_type` は元イベントタイプ、生データは `yunhu_raw` に保持）、warning ログを出力する。モジュールはこれに基づき未接続のイベントタイプを調査できる。

### プラットフォーム拡張メソッドの規約

過去のプラットフォーム拡張メソッド（`edit_message` / `batch_send` / `set_user_board` / `gag_group_member` / `create_group_tag` など）は引き続き利用可能。**新規プラットフォーム拡張は一律 `Api.call("yunhu.xxx", **params)` を使用**（下記「プラットフォーム拡張アクション」参照）。

---
## 対応する送信メッセージタイプ

すべての送信メソッドはチェーン構文で実装。例：
```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

await yunhu.Send.To("user", user_id).Text("Hello World!")
```

対応する送信タイプ：
- `.Text(text: str)`：プレーンテキストメッセージを送信。
- `.Html(html: str)`：HTML 形式メッセージを送信。`.HTML(html)` はエイリアス（標準 Send メソッド命名との一貫性）。
- `.Markdown(markdown: str)`：Markdown 形式メッセージを送信。
- `.MergeForward(nodes, title="合并聊天记录")`：まとめ転送メッセージを送信（デフォルトタイトルはリテラル「合并聊天记录」（まとめチャット履歴）。`<details>` 折りたたみ HTML カードとしてレンダリングし、html チャネルで送信）。
- `.A2UI(text: str)`：A2UI 形式メッセージを送信。
- `.Image(file: bytes, stream: bool = False, filename: str = None)`：画像メッセージを送信。ストリーミングアップロードとカスタムファイル名に対応。
- `.Video(file: bytes, stream: bool = False, filename: str = None)`：動画メッセージを送信。ストリーミングアップロードとカスタムファイル名に対応。
- `.File(file: bytes, stream: bool = False, filename: str = None)`：ファイルメッセージを送信。ストリーミングアップロードとカスタムファイル名に対応。
- `.Batch(target_ids: List[str], message: str, content_type: str = "text", **kwargs)`：メッセージを一括送信。
- `.Edit(msg_id: str, text: str, content_type: str = "text", buttons: List = None)`：既存メッセージを編集。
- `.Recall(msg_id: str)`：メッセージを撤回。
- `.Board(content: str, content_type: str = "text")`：公告掲示板を公開。スコープは `To()` から推論（ターゲット指定=ローカル掲示板、未指定=グローバル掲示板）。チェーン修飾：`.Expire(duration)` 相対期限（秒）、`.ExpireAt(timestamp)` 絶対期限（秒単位タイムスタンプ）、`.ForMember(member_id)` グループメンバー掲示板。**内容が空の場合は自動的に掲示板取り消しに変換**。旧式の `Board("local", "公告")` 明示 scope 記法も引き続き互換。
- `.DismissBoard()`：公告掲示板を取り消し。スコープは同様に `To()` から推論し、`.ForMember(member_id)` に対応。旧式 `DismissBoard("local")` 記法も引き続き互換。
- `.Stream(content_type: str, content_generator: AsyncGenerator, **kwargs)`：ストリーミングメッセージを送信。

### グループ管理メソッド

すべてのグループ管理メソッドはチェーン構文でグループを指定する必要がある。例：
```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

await yunhu.Send.To("group", group_id).Kick(user_id)
```

- `.Kick(user_id: str)`：グループメンバーを退出させる。ボットに「メンバー退出許可」権限が必要。
- `.Ban(user_id: str, duration: int = 600)`：ユーザーをミュート。`duration` はミュート時間（秒）。0 で解除、-1 で永久ミュート。ボットに「ユーザーミュート許可」権限が必要。
- `.CreateTag(tag: str, color: str = None, desc: str = None, sort: int = None)`：グループタグを作成。`color` 形式は #RRGGBB、`sort` は小さいほど先頭。ボットに「タググループ制御許可」権限が必要。
- `.EditTag(tag: str, new_tag: str = None, color: str = None, desc: str = None, sort: int = None)`：グループタグを変更。各パラメーターは任意で、未指定なら変更しない。ボットに「タググループ制御許可」権限が必要。
- `.DeleteTag(tag: str)`：グループタグを削除。ボットに「タググループ制御許可」権限が必要。
- `.GetTagList()`：グループタグ一覧を取得。`list` 配列を含むレスポンスデータを返す。
- `.AddUserTag(user_id: str, tag: str)`：ユーザーにタグを付与。ボットに「タググループ制御許可」権限が必要。
- `.RemoveUserTag(user_id: str, tag: str)`：ユーザーからタグを削除。ボットに「タググループ制御許可」権限が必要。
- `.SetMsgTypeLimit(types: str)`：グループ内メッセージタイプを制御。`types` はメッセージタイプ名で、複数はカンマ区切り（例：`"text,image,video"`）。空文字は制限なし。ボットに「グループ情報変更許可」権限が必要。

### メッセージクエリメソッド

指定セッション（ユーザー/グループ）の履歴メッセージリストを取得。チェーン構文でターゲットを指定する必要がある。例：
```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

result = await yunhu.Send.To("group", group_id).GetMessages(before=10)
```

- `.GetMessages(message_id: str = None, before: int = None, after: int = None)`：セッション履歴メッセージを取得。`list` 配列と `total` 総数を含むレスポンスデータを返す。
  - `message_id`：メッセージID（任意）。未指定時は `before` と組み合わせて直近 N 件を返す。
  - `before`：指定メッセージIDの前の N 件を返す。
  - `after`：指定メッセージIDの後の N 件を返す。
  - > **注意：** `before` と `after` は少なくとも一方を指定しかつ 0 より大きくする必要がある。さもないとサーバーはメッセージを返さない。

Board スコープは `To()` から自動推論：
- `To(target_type, target_id)` 指定 → ローカル掲示板（指定ユーザー/グループ）
- `To()` 未指定 → グローバル掲示板

```python
# ローカル掲示板（60 秒後に相対期限）
await yunhu.Send.To("group", group_id).Expire(60).Board("公告", content_type="markdown")

# グループメンバー掲示板（指定メンバーのみ閲覧可能）
await yunhu.Send.To("group", group_id).ForMember(user_id).Board("あなたのみ閲覧可能")

# 絶対タイムスタンプ期限
await yunhu.Send.To("group", group_id).ExpireAt(1785208268).Board("指定時刻に期限")

# グローバル掲示板
await yunhu.Send.Board("グローバル公告")

# ローカル掲示板をクリア（内容空 → 自動取り消し）
await yunhu.Send.To("group", group_id).Board("")
```

### ボタンパラメーターの説明

`buttons` パラメーターはネストされたリストで、ボタンのレイアウトと機能を表す。各ボタンオブジェクトは以下のフィールドを含む：

| フィールド | 型 | 必須 | 説明 |
|--------------|--------|----------|----------------------------------------------------------------------|
| `text` | string | はい | ボタン上の文字 |
| `actionType` | int | はい | アクションタイプ：<br>`1`: URL ジャンプ<br>`2`: コピー<br>`3`: クリック報告 |
| `url` | string | いいえ | `actionType=1` 時に使用。ジャンプ先 URL |
| `value` | string | いいえ | `actionType=2` 時、この値がクリップボードにコピーされる<br>`actionType=3` 時、この値がサブスクライバーに送信される |

例：
```python
buttons = [
    [
        {"text": "コピー", "actionType": 2, "value": "xxxx"},
        {"text": "クリックでジャンプ", "actionType": 1, "url": "http://www.baidu.com"},
        {"text": "イベント報告", "actionType": 3, "value": "xxxxx"}
    ]
]
await yunhu.Send.To("user", user_id).Buttons(buttons).Text("ボタン付きメッセージ")
```
> **注意：**
> - **ボタン報告イベント**のボタンをクリックした場合のみプッシュが届く。**コピー**と**URL ジャンプ**ではプッシュは届かない。

### チェーン修飾メソッド（組み合わせ可能）

チェーン修飾メソッドは `self` を返し、チェーン呼び出しに対応。最終送信メソッドの前に呼び出すこと：

- `.Reply(message_id: str)`：指定メッセージに返信。
- `.At(user_id: str)`：指定ユーザーを@。
- `.AtAll()`：全員を@。
- `.Buttons(buttons: List)`：ボタンを追加。

### チェーン呼び出し例

```python
# 基本送信
await yunhu.Send.To("user", user_id).Text("Hello")

# メッセージに返信
await yunhu.Send.To("group", group_id).Reply(msg_id).Text("返信メッセージ")

# 返信 + ボタン
await yunhu.Send.To("group", group_id).Reply(msg_id).Buttons(buttons).Text("返信とボタン付きメッセージ")
```

### グループ管理例

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# グループメンバーを退出させる
await yunhu.Send.To("group", group_id).Kick(user_id)

# ユーザーをミュート（10分）
await yunhu.Send.To("group", group_id).Ban(user_id, duration=600)

# ミュート解除
await yunhu.Send.To("group", group_id).Ban(user_id, duration=0)

# 永久ミュート
await yunhu.Send.To("group", group_id).Ban(user_id, duration=-1)

# グループタグを作成
await yunhu.Send.To("group", group_id).CreateTag("VIPユーザー", color="#FF5733", desc="VIP会員")

# グループタグを変更
await yunhu.Send.To("group", group_id).EditTag("VIPユーザー", new_tag="SVIPユーザー", color="#33C4FF")

# グループタグを削除
await yunhu.Send.To("group", group_id).DeleteTag("VIPユーザー")

# グループタグ一覧を取得
result = await yunhu.Send.To("group", group_id).GetTagList()

# ユーザーにタグを付与
await yunhu.Send.To("group", group_id).AddUserTag(user_id, "VIPユーザー")

# ユーザータグを削除
await yunhu.Send.To("group", group_id).RemoveUserTag(user_id, "VIPユーザー")

# メッセージタイプリミットを設定
await yunhu.Send.To("group", group_id).SetMsgTypeLimit("text,image,video")

# メッセージタイプリミットを解除
await yunhu.Send.To("group", group_id).SetMsgTypeLimit("")
```

### メッセージクエリ例

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# グループの直近10件を取得（計10件返却）
result = await yunhu.Send.To("group", group_id).GetMessages(before=10)

# グループの指定メッセージIDの前の10件を取得（計11件返却）
result = await yunhu.Send.To("group", group_id).GetMessages(message_id="msg_xxx", before=10)

# グループの指定メッセージIDの前後各10件を取得（計21件返却）
result = await yunhu.Send.To("group", group_id).GetMessages(message_id="msg_xxx", before=10, after=10)

# ユーザーセッションの履歴メッセージを取得
result = await yunhu.Send.To("user", user_id).GetMessages(message_id="msg_xxx", before=10)
```

### OneBot12 メッセージ対応

アダプターは OneBot12 形式メッセージの送信に対応し、クロスプラットフォームのメッセージ互換を容易にする：

- `.Raw_ob12(message: List[Dict], **kwargs)`：OneBot12 形式メッセージを送信。

```python
# OneBot12 形式メッセージを送信
ob12_msg = [{"type": "text", "data": {"text": "Hello"}}]
await yunhu.Send.To("user", user_id).Raw_ob12(ob12_msg)

# チェーン修飾と併用
ob12_msg = [{"type": "text", "data": {"text": "返信メッセージ"}}]
await yunhu.Send.To("group", group_id).Reply(msg_id).Raw_ob12(ob12_msg)
```

## 標準 API アクション（ApiDSL）

> [!NOTE]
> 本機能には ErisPulse **2.7.0+** と YunhuAdapter **4.3.0+** が必要。

`Send` チェーン送信のほか、アダプターは `Api` 内部クラスを提供し、OneBot12 標準 API アクションと云湖プラットフォーム拡張アクションを公開する。すべてのメソッドは標準レスポンス形式を返す。

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# 情報クエリ（公開 Web API 経由、認証不要）
result = await yunhu.Api.get_self_info()              # ボット自身情報
result = await yunhu.Api.get_user_info("7058262")     # 任意ユーザー情報
result = await yunhu.Api.get_group_info("635409929")  # グループ情報

# ファイル操作
result = await yunhu.Api.upload_file(type="path", name="a.png", path="./a.png")
result = await yunhu.Api.get_file("https://chat-file.jwznb.com/xxx")

# メッセージ撤回（chat_id + chat_type の追加指定が必要）
await yunhu.Api.delete_message("msg_id", chat_id="123", chat_type="group")

# マルチアカウント：Bot アカウントを指定
info = await yunhu.Api.Using("bot1").get_self_info()
```

### 対応する標準アクション

| メソッド | 説明 | データソース |
|------|------|---------|
| `get_self_info()` | ボット自身情報 | 公式オープン API（GET /bot/info。失敗時は公開 Web API へフォールバック） |
| `get_user_info(user_id)` | ユーザー情報（任意ユーザー照会可能） | 公開 Web API（user/homepage） |
| `get_group_info(group_id)` | グループ情報（プロフィール/権限/封禁/種別制限） | 公式オープン API（GET /group/info） |
| `get_group_list(page=1, size=20)` | ボット参加グループ一覧 | 公式オープン API（GET /bot/groups） |
| `get_group_member_list(group_id, page=1, size=100)` | グループメンバー一覧（権限必要） | 公式オープン API（GET /group/members） |
| `get_group_member_info(group_id, user_id)` | 単一メンバー情報（ページ走査） | 公式オープン API（GET /group/members） |
| `upload_file(*, type, name, ...)` | ファイルアップロード（image/video/file、画像 10MB・動画/ファイル 20MB 上限）。`call_api("upload_file", ...)` も同ルート | Bot オープン API |
| `get_file(file_id)` | ファイル取得（file_id は URL。Referer を自動付与してダウンロードし base64 で返す）。`call_api("get_file", ...)` も同ルート | プロキシダウンロード |
| `delete_message(message_id, *, chat_id, chat_type)` | メッセージ撤回 | Bot オープン API（/bot/recall） |
| `get_status()` | 実行状態（ローカル応答） | アダプターローカル |
| `get_version()` | バージョン情報（ローカル応答） | アダプターローカル |
| `get_supported_actions()` | 対応アクション名リスト（ローカル応答、アカウントとネットワークに依存しない）。`call_api("get_supported_actions")` も同様 | アダプターローカル |

#### アクション宣言（get_supported_actions）

data はソート済みアクション名配列で、アダプター側にローカル実装のある標準アクションのみ列挙：

`delete_message` / `get_file` / `get_group_info` / `get_group_list` / `get_group_member_info` / `get_group_member_list` / `get_self_info` / `get_status` / `get_supported_actions` / `get_user_info` / `get_version` / `upload_file`

- `delete_message` は追加で `chat_id` + `chat_type` が必要（欠落時は 10003 を返す）。`upload_file` は image/video/file カテゴリを自動判定
- 未実装の標準アクション（次節参照）はアカウント解決とネットワークの前にローカルで 10002 を返し、宣言に含めない
- プラットフォームエンドポイント（例：`/bot/send`）と `yunhu.*` 拡張アクションはオープン API に透過し、宣言に含めない
- `send_message` は Send DSL で送信し、call_api アクション宣言には含めない。`call_api("send_message")` 直呼びは 10002 を返す

#### メディアメッセージとホットリンク防止（4.6.3）

云湖メディア CDN（`chat-img.jwznb.com` など）は **Referer ホットリンク防止**を有効化：裸の `GET` は一律 `403`。`Referer: https://im.jwzhd.com/` の付与が必須。

- メディアメッセージ（image/video/file/audio）受信時、イベント内メディアセグメントの `data.headers.Referer` に当該値が付与済み。独自にダウンロードするモジュールはこのヘッダーを付与すること
- または直接 `call_api("get_file", file_id=<url>)` を使用。アダプターがプロキシダウンロードして base64 を返す（ホットリンク防止は自動処理）

```python
seg = event["message"][0]          # {"type": "image", "data": {...}}
img = await bot.call_api("get_file", file_id=seg["data"]["url"])
raw_bytes = base64.b64decode(img["data"]["base64"])
```

> **注意**：`get_user_info` は**非公式公開 Web API**（chat-web-go.jwzhd.com）経由で実装。`get_self_info` / `get_group_info` は公式オープン API を使用し、`get_self_info` の失敗時のみ公開 Web API にフォールバックする。失敗時は標準エラーレスポンスを返す。

### 非対応の標準アクション

以下の標準アクションは云湖に対応 API がなく、呼び出し時は `retcode=10002`（非対応操作）を返す：
- `get_friend_list`（Bot オープン API の「ボットユーザーリスト」はまだリリース待ち）
- `set_group_name` / `leave_group`
- ギルド（Guild）体系アクション：`get_guild_info` / `get_guild_list` / `set_guild_name` / `get_guild_member_info` / `get_guild_member_list` / `leave_guild` / `get_channel_info` / `get_channel_list` / `set_channel_name` / `get_channel_member_info` / `get_channel_member_list` / `leave_channel`
- メタアクション `get_latest_events`
- `send_message`（`call_api` 直呼びのみ。送信は Send DSL を使用）
- `upload_file_fragmented` / `get_file_fragmented`（prepare/transfer/finish 段階メソッドを含む。云湖に分割転送インターフェースなし）

### プラットフォーム拡張アクション

`Api.call("yunhu.xxx", **params)` で云湖固有アクションを呼び出す（パラメーターは OB12 風格命名で、アダプターが自動的に云湖フィールドに変換）：

| 拡張アクション | 説明 | 等価 Send メソッド |
|---------|------|---------------|
| `yunhu.recall` | メッセージ撤回（msg_id, chat_id, chat_type） | `Send.To(...).Recall(msg_id)` |
| `yunhu.kick` | グループメンバー退出（group_id, user_id） | `Send.To("group", g).Kick(uid)` |
| `yunhu.ban` | ミュート（group_id, user_id, duration） | `Send.To("group", g).Ban(uid, duration)` |
| `yunhu.unban` | ミュート解除（group_id, user_id） | `Send.To("group", g).Ban(uid, duration=0)` |
| `yunhu.tag.create/edit/delete/list` | グループタグ CRUD（group_id, ...） | `Send.To("group", g).CreateTag(...)` など |
| `yunhu.tag.relate` / `yunhu.tag.relate_cancel` | ユーザーへのタグ付与/削除 | `Send.To("group", g).AddUserTag(...)` など |
| `yunhu.set_member_title` / `yunhu.unset_member_title` | **メンバー称号のセマンティックエイリアス**（タグ≈称号、内部的に tag.relate にマッピング） | — |
| `yunhu.msg_type_limit` | グループメッセージタイプリミット（group_id, type） | `Send.To("group", g).SetMsgTypeLimit(...)` |
| `yunhu.get_messages` | 履歴メッセージ取得（chat_id, chat_type, message_id?, before?, after?） | `Send.To(...).GetMessages(...)` |
| `yunhu.bot_info` | 公開 bot-info クエリ（bot_id） | — |
| `yunhu.user_homepage` | 公開ユーザーホームページクエリ（user_id） | — |

```python
# プラットフォーム拡張例
await yunhu.Api.call("yunhu.kick", group_id="123", user_id="456")
await yunhu.Api.call("yunhu.set_member_title", group_id="123", user_id="456", title="VIP")
result = await yunhu.Api.call("yunhu.get_messages", chat_id="123", chat_type="group", before=10)
```

> **タグと称号**：云湖の「タグ」は OneBot12 グループメンバー `title` とセマンティクスが同等。`yunhu.set_member_title` は `yunhu.tag.relate` のネイティブセマンティックエイリアスで、双方は内部的に同一エンドポイントにマッピングされる。グループメッセージイベントの送信者ロールは `senderUserLevel` から標準 `role` フィールド（owner/admin/member）にマッピング。

## 送信メソッドの戻り値

すべての送信メソッドは Task オブジェクトを返し、直接 await で送信結果を取得できる。戻り値は ErisPulse アダプター標準化戻り値仕様に準拠：

```python
{
    "status": "ok",           // 実行状態
    "retcode": 0,             // リターンコード
    "data": {...},            // レスポンスデータ（self_info は bot_id を含む。「レスポンス構造調整」参照）
    "message_id": "123456",   // メッセージID
    "message": "",            // エラー情報
    "yunhu_raw": {...}        // 元のレスポンスデータ
}
```

> **4.6.2 の変更**：旧レスポンスのトップレベル非標準 `self` フィールドは `data.self_info` に移動済み。bot_id の取得は `result["data"]["self_info"]["user_id"]` を使用すること。

## 固有イベントタイプ

本平台の機能を使う前に platform=="yunhu" の検出が必要。

### 核心的差異点

1. 固有イベントタイプ：
    - フォーム（フォームコマンドなど）：yunhu_form
    - スタンプ/ステッカーメッセージセグメント：yunhu_expression
    - ボタンクリック：yunhu_button_click
    - A2UI ボタンクリック：yunhu_a2ui_button
    - ボット設定：yunhu_bot_setting
    - ショートカットメニュー：yunhu_shortcut_menu
2. 標準フィールド拡張（4.3.0+）：
    - メッセージイベントに標準 `role` フィールドを追加（云湖 `senderUserLevel` から `owner`/`admin`/`member` にマッピング）
    - `user_avatar` フィールドを新設（送信者アバター URL）
3. 拡張フィールド：
    - すべての固有フィールドは yunhu_ プレフィックスで識別
    - 生データは yunhu_raw フィールドに保持
    - プライベートチャットでは self.user_id がボットID

### 特殊フィールド例

```python
# フォームコマンド
{
  "type": "message",
  "detail_type": "private",
  "yunhu_command": {
    "name": "フォームコマンド名",
    "id": "コマンドID",
    "form": {
      "フィールドID1": {
        "id": "フィールドID1",
        "type": "input/textarea/select/radio/checkbox/switch",
        "label": "フィールドラベル",
        "value": "フィールド値"
      }
    }
  }
}

# ボタンイベント
{
  "type": "notice",
  "detail_type": "yunhu_button_click",
  "user_id": "クリックしたユーザーID",
  "user_nickname": "ユーザーニックネーム",
  "message_id": "メッセージID",
  "yunhu_button": {
    "id": "ボタンID（空の場合あり）",
    "value": "ボタン値"
  }
}

# A2UI ボタンイベント
{
  "type": "notice",
  "detail_type": "yunhu_a2ui_button",
  "user_id": "操作ユーザーID",
  "user_nickname": "ユーザーニックネーム",
  "message_id": "メッセージID",
  "yunhu_a2ui": {
    "recv_id": "受信者ID",
    "recv_type": "受信者タイプ",
    "action_name": "アクション名",
    "source_component_id": "ソースコンポーネントID",
    "form_context": {},
    "interaction_json": "インタラクションデータJSON文字列"
  }
}

### ボタンクリックイベント処理例

```python
from ErisPulse.Core.Event import notice

@notice.on_notice()
async def handle_yunhu_notice(event):
    """云湖通知イベントを処理

    汎用 on_notice() デコレーターですべての通知イベントを処理し、
    detail_type で通知タイプを区別する。
    event.reply() は云湖プラットフォーム経由で自動返信する。
    """
    # ボタンクリックイベントか確認
    if event.get("detail_type") == "yunhu_button_click":
        user_id = event.get_user_id()
        user_nickname = event.get_user_nickname()
        button_value = event.get("yunhu_button", {}).get("value", "")

        print(f"ユーザー {user_nickname}({user_id}) がボタンをクリック: {button_value}")

        # event.reply() で自動返信（プラットフォームに応じて正しい送信方式を自動選択）
        if button_value == "confirm":
            await event.reply("確認ボタンをクリックしました！")
        elif button_value == "cancel":
            await event.reply("操作はキャンセルされました")
        else:
            await event.reply(f"選択を受信: {button_value}")

    # ショートカットメニューイベントを処理
    elif event.get("detail_type") == "yunhu_shortcut_menu":
        menu_id = event.get("yunhu_menu", {}).get("id", "")
        await event.reply(f"ショートカットメニューがトリガーされました: {menu_id}")

    # ボット設定変更を処理
    elif event.get("detail_type") == "yunhu_bot_setting":
        settings = event.get("yunhu_setting", {})
        await event.reply(f"設定が更新されました: {settings}")

    # A2UI ボタンイベントを処理
    elif event.get("detail_type") == "yunhu_a2ui_button":
        a2ui = event.get("yunhu_a2ui", {})
        action_name = a2ui.get("action_name", "")
        form_context = a2ui.get("form_context", {})
        await event.reply(f"A2UI アクション: {action_name}, フォームデータ: {form_context}")
```

### チェーン呼び出しでボタン付きメッセージを送信

```python
from ErisPulse import sdk

yunhu = sdk.adapter.get("yunhu")

buttons = [
    [
        {"text": "確認", "actionType": 3, "value": "confirm"},
        {"text": "キャンセル", "actionType": 3, "value": "cancel"},
        {"text": "詳細を見る", "actionType": 1, "url": "http://example.com/detail"}
    ]
]

# グループへボタン付きメッセージを送信
await yunhu.Send.To("group", "123456").Buttons(buttons).Text("以下の操作を確認してください")

# ユーザーのプライベートチャットへボタン付きメッセージを送信
await yunhu.Send.To("user", "789").Buttons(buttons).Text("設定を選択してください")
```

### A2UI メッセージを送信

```python
from ErisPulse import sdk

yunhu = sdk.adapter.get("yunhu")

# A2UI メッセージを送信
await yunhu.Send.To("user", user_id).A2UI("A2UIインタラクティブカード内容")
```

# ボット設定
{
  "type": "notice",
  "detail_type": "yunhu_bot_setting",
  "group_id": "グループID（空の場合あり）",
  "user_nickname": "ユーザーニックネーム",
  "yunhu_setting": {
    "設定項目ID": {
      "id": "設定項目ID",
      "type": "input/radio/checkbox/select/switch",
      "value": "設定値"
    }
  }
}

# ショートカットメニュー
{
  "type": "notice",
  "detail_type": "yunhu_shortcut_menu",
  "user_id": "メニューをトリガーしたユーザーID",
  "user_nickname": "ユーザーニックネーム",
  "group_id": "グループID（グループチャットの場合）",
  "yunhu_menu": {
    "id": "メニューID",
    "type": "メニュータイプ(整数)",
    "action": "メニューアクション(整数)"
  }
}
```

## Event Mixin 拡張メソッド

アダプターは以下のプラットフォーム固有メソッドを登録しており、`platform == "yunhu"` の場合のみ利用可能：

| メソッド | 戻り値型 | 説明 |
|------|----------|------|
| `get_raw_event()` | `dict` | 云湖の元イベントデータを取得（`yunhu_raw`） |
| `get_sender_level()` | `str` | 送信者の云湖ネイティブレベル（owner/administrator/member/unknown） |
| `get_sender_role()` | `str` | 送信者の OneBot12 標準 role（owner/admin/member） |
| `get_sender_title()` | `str` | 送信者称号（標準 `title` フィールドアクセサー、予約） |
| `get_sender_avatar()` | `str` | 送信者アバター URL |
| `get_command()` | `dict` | コマンドデータ（コマンドメッセージイベントのみ、`yunhu_command`） |
| `get_button_value()` | `str` | ボタンクリックイベントの value（`yunhu_button.value`） |
| `get_a2ui_action()` | `str` | A2UI ボタンイベントの actionName |
| `get_a2ui_form_context()` | `dict` | A2UI ボタンイベントのフォームコンテキスト |
| `get_menu_id()` | `str` | ショートカットメニューイベント ID（`yunhu_menu.id`） |
| `get_setting()` | `dict` | ボット設定イベントの設定データ（`yunhu_setting`） |
| `is_command_message()` | `bool` | コマンドメッセージかどうか |
| `is_button_click()` | `bool` | ボタンクリックイベントかどうか |
| `is_a2ui_button()` | `bool` | A2UI ボタンイベントかどうか |

```python
from ErisPulse.Core.Event import notice

@notice.on_notice()
async def handle_yunhu_notice(event):
    if event.get("platform") != "yunhu":
        return

    if event.is_button_click():
        value = event.get_button_value()
        await event.reply(f"ボタンをクリックしました: {value}")

    if event.get("detail_type") == "yunhu_shortcut_menu":
        menu_id = event.get_menu_id()
```

## 拡張フィールドの説明

- すべての固有フィールドは `yunhu_` プレフィックスで識別し、標準フィールドとの衝突を回避
- 生データは `yunhu_raw` フィールドに保持し、云湖プラットフォームの完全な元データにアクセス可能
- `self.user_id` はボットID（設定の bot_id から取得）
- フォームコマンドは `yunhu_command` フィールドで構造化データを提供
- ボタンクリックイベントは `yunhu_button` フィールドでボタン関連情報を提供
- A2UI ボタンイベントは `yunhu_a2ui` フィールドで A2UI インタラクション関連情報を提供
- ボット設定変更は `yunhu_setting` フィールドで設定項目データを提供
- ショートカットメニュー操作は `yunhu_menu` フィールドでメニュー関連情報を提供
- スタンプ/ステッカーメッセージは `yunhu_expression` セグメントでステッカーデータを提供（sticker_id、ステッカーパックID、画像サイズなど）

### スタンプ/ステッカーメッセージセグメント (yunhu_expression)

ユーザーがスタンプまたはステッカーを送信すると、セグメントタイプは `yunhu_expression`：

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

| フィールド | 型 | 説明 |
|------|------|------|
| `sticker_id` | string | ステッカー一意識別子 |
| `sticker_pack_id` | string | ステッカーパックID |
| `expression_id` | string | 表情ID |
| `image_name` | string | 表情画像ファイルパス |
| `width` | int | 画像幅（任意） |
| `height` | int | 画像高さ（任意） |

使用例：
```python
from ErisPulse.Core.Event import message

@message.on_message()
async def handle_message(event):
    if event.get_platform() == "yunhu":
        for segment in event.get("message", []):
            if segment.get("type") == "yunhu_expression":
                data = segment["data"]
                print(f"スタンプ受信: sticker_id={data['sticker_id']}, パックID={data['sticker_pack_id']}")
```

---

## マルチBot設定

### 設定説明

云湖アダプターは複数の云湖ボットアカウントの同時設定・実行に対応。

```toml
# config.toml
[Yunhu_Adapter.accounts.bot1]
token = "your_bot1_token"  # ボットtoken（必須）
mode = "ws"  # 受信モード（任意、デフォルト"ws"、選択肢："ws"、"webhook"）
webhook_path = "/webhook/bot1"  # Webhookパス（任意、デフォルト"/webhook"）
enabled = true  # 有効にするか（任意、デフォルトtrue）

[Yunhu_Adapter.accounts.bot2]
token = "your_bot2_token"  # 2つ目のボットのtoken
webhook_path = "/webhook/bot2"  # 独立したwebhookパス
enabled = true
```

**設定項目の説明：**
- `token`：云湖プラットフォーム提供の API token（必須）
- `mode`：受信モード（任意、デフォルト `"ws"`、選択肢 `"ws"`、`"webhook"`）
- `webhook_path`：云湖イベントを受信する HTTP パス（任意、デフォルト "/webhook"、webhook モードのみ使用）
- `enabled`：このアカウントを有効にするか（任意、デフォルト true）

**重要な注意：**
1. 云湖プラットフォームのボットIDは**実行時に自動検出**されるため、設定での指定は不要
2. webhook モードでは各 bot が独立した `webhook_path` を持ち、それぞれの webhook イベントを受信する
3. 云湖プラットフォームで webhook を設定する際は、bot ごとに対応 URL を設定すること。例：
   - Bot1: `https://your-domain.com/webhook/bot1`
   - Bot2: `https://your-domain.com/webhook/bot2`

### Send DSL で Bot を指定

`Using()` メソッドでどの bot で送信するか指定できる。2 種類のパラメーターに対応：
- **アカウント名**：設定内の bot 名（例：`bot1`, `bot2`）
- **bot_id**：設定内の `bot_id` 値

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# アカウント名を指定して送信
await yunhu.Send.Using("bot1").To("user", "user123").Text("Hello from bot1!")

# bot_id を指定して送信（対応アカウントに自動マッチ）
await yunhu.Send.Using("30535459").To("group", "group456").Text("Hello from bot!")

# 未指定時は最初に有効な bot を使用
await yunhu.Send.To("user", "user123").Text("Hello from default bot!")
```

> **ヒント：** `bot_id` 使用時、システムは設定内の一致アカウントを自動検索する。イベント返信時に特に便利で、`event["self"]["user_id"]` をそのまま使って同一アカウントで返信できる。

### イベント内の Bot 識別

受信イベントには対応する `bot_id` 情報が自動付与される（4.6.2 以降は内部アカウント名 `self.account_id` も同時に注入）：

```python
from ErisPulse.Core.Event import message

@message.on_message()
async def handle_message(event):
    if event["platform"] == "yunhu":
        # イベントをトリガーしたボットIDを取得
        bot_id = event["self"]["user_id"]
        account_id = event["self"].get("account_id", "")  # 内部アカウント名（例：bot1）
        print(f"メッセージ送信元Bot: {bot_id}（アカウント: {account_id}）")

        # 4.6.2 以降 event.reply() は受理アカウントに自動ルーティング。直接返信すればよい
        await event.reply("返信メッセージ")

        # 明示的なアカウント指定送信も引き続き可能
        yunhu = adapter.get("yunhu")
        await yunhu.Send.Using(bot_id).To(
            event["detail_type"],
            event["user_id"] if event["detail_type"] == "private" else event["group_id"]
        ).Text("返信メッセージ")
```

> **ヒント**：`call_api` はアカウントフィールドの二重互換に対応：`account_id`（標準名）と `_account_id`（旧名）。フレームワーク ApiDSL の `Using()` とイベントアカウントフォールバック（`send_context`）はどちらも自動適応。

### ログ情報

アダプターはログに `bot_id` 情報を自動付与し、デバッグと追跡を容易にする：

```
[INFO] [yunhu] [bot:30535459] ユーザー user123 からのプライベートメッセージを受信
[INFO] [yunhu] [bot:12345678] メッセージ送信成功、message_id: abc123
```

### 管理インターフェース

```python
# 全アカウント情報を取得
bots = yunhu.bots

# アカウントが有効か確認
bot_status = {
    bot_name: bot_config.enabled
    for bot_name, bot_config in yunhu.bots.items()
}

# アカウントの動的有効化/無効化（アダプター再起動が必要）
yunhu.bots["bot1"].enabled = False
```

### 旧設定互換

旧版 `[Yunhu_Adapter.bots.*]` 設定（`bot_id` フィールドを含む）は自動的に `accounts` 形式に移行される（`bot_id` は実行時自動検出に変更済みで、設定内の値は無視される）。新形式への早期移行を推奨。