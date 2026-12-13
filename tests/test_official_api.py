"""官方开放 API 适配行为：按钮/at/新动作/事件降级（离线桩）。"""

from types import SimpleNamespace

import pytest


def _make_adapter():
    from YunhuAdapter.Core import YunhuAdapter

    a = YunhuAdapter.__new__(YunhuAdapter)
    a._accounts_data = {}
    a._bot_ids = {"bot": "bot-1"}
    a._ws_connections = {}
    a._is_running = False
    a.base_url = "https://chat-go.example.invalid/open-apis/v1"
    a.logger = SimpleNamespace(
        debug=lambda *args, **kwargs: None,
        info=lambda *args, **kwargs: None,
        warning=lambda *args, **kwargs: None,
        error=lambda *args, **kwargs: None,
    )
    a.Api = YunhuAdapter.Api(a)
    a._resolve_account = lambda *args, **kwargs: ("bot", SimpleNamespace(token="t"))
    return a


def test_buttons_normalized_to_documented_fields():
    from YunhuAdapter.Core import YunhuAdapter

    rows = [
        [
            {"label": "官网", "type": "link", "data": "https://example.com"},
            {"label": "点我", "type": "callback", "data": "v1"},
            {"label": "复制", "type": "copy", "data": "c1"},
        ]
    ]
    result = YunhuAdapter.Send._normalize_yunhu_buttons(rows)
    assert result[0] == {"text": "官网", "actionType": 1, "url": "https://example.com"}
    assert result[1] == {"text": "点我", "actionType": 3, "value": "v1"}
    assert result[2] == {"text": "复制", "actionType": 2, "value": "c1"}


def test_native_buttons_pass_through():
    from YunhuAdapter.Core import YunhuAdapter

    native = [{"text": "跳转", "actionType": 1, "url": "https://example.com"}]
    assert YunhuAdapter.Send._normalize_yunhu_buttons(native) is native


def test_group_content_includes_at_ids():
    from YunhuAdapter.Core import YunhuAdapter

    a = _make_adapter()
    send = YunhuAdapter.Send(a, "group", "g1")
    send._at_user_ids = ["u1", "u2"]
    content = send._build_content_with_modifiers("hi", "text", at_ids=["u1", "u2"])
    assert content["at"] == ["u1", "u2"]
    assert "hi" in content["text"]


def test_private_content_has_no_at_list():
    from YunhuAdapter.Core import YunhuAdapter

    a = _make_adapter()
    send = YunhuAdapter.Send(a, "user", "u1")
    send._at_user_ids = ["u1"]
    content = send._build_content_with_modifiers("hi", "text", at_ids=["u1"])
    assert "at" not in content


@pytest.mark.asyncio
async def test_get_self_info_official_response():
    a = _make_adapter()

    async def _official_get(path, query=None):
        assert path == "/bot/info"
        return {
            "code": 1,
            "data": {
                "botId": "bot-1",
                "nickname": "机器人",
                "avatarUrl": "https://a",
                "introduction": "简介",
                "isStop": 0,
                "isBanned": True,
                "banEndTime": 0,
                "banReason": "违规",
            },
            "msg": "success",
        }

    a.Api._official_get = _official_get
    resp = await a.Api.get_self_info()
    assert resp["status"] == "ok"
    assert resp["data"]["user_id"] == "bot-1"
    assert resp["data"]["is_banned"] is True
    assert resp["data"]["ban_reason"] == "违规"


@pytest.mark.asyncio
async def test_get_group_list_maps_standard_fields():
    a = _make_adapter()

    async def _official_get(path, query=None):
        assert path == "/bot/groups"
        assert query == {"page": 1, "size": 20}
        return {
            "code": 1,
            "data": {
                "list": [{"groupId": "g1", "name": "群一", "avatarUrl": "https://g"}],
                "total": 1,
                "page": 1,
                "size": 20,
            },
        }

    a.Api._official_get = _official_get
    resp = await a.Api.get_group_list()
    assert resp["status"] == "ok"
    assert resp["data"] == [
        {"group_id": "g1", "group_name": "群一", "group_avatar": "https://g"}
    ]


@pytest.mark.asyncio
async def test_get_group_member_list_maps_role():
    a = _make_adapter()

    async def _official_get(path, query=None):
        assert path == "/group/members"
        return {
            "code": 1,
            "data": {
                "list": [
                    {
                        "userId": "u1",
                        "nickname": "昵称",
                        "groupNickname": "群昵称",
                        "avatarUrl": "https://u",
                        "userLevel": "admin",
                    }
                ],
                "total": 1,
                "page": 1,
                "size": 100,
            },
        }

    a.Api._official_get = _official_get
    resp = await a.Api.get_group_member_list("g1")
    assert resp["status"] == "ok"
    member = resp["data"][0]
    assert member["user_id"] == "u1"
    assert member["user_displayname"] == "群昵称"
    assert member["role"] == "admin"


@pytest.mark.asyncio
async def test_get_group_member_info_scans_pages():
    a = _make_adapter()
    calls = []

    async def _official_get(path, query=None):
        calls.append(dict(query))
        if query["page"] == 1:
            return {
                "code": 1,
                "data": {
                    "list": [{"userId": "u1", "nickname": "一", "userLevel": "member"}],
                    "total": 101,
                    "page": 1,
                    "size": 100,
                },
            }
        return {
            "code": 1,
            "data": {
                "list": [{"userId": "u2", "nickname": "二", "userLevel": "owner"}],
                "total": 101,
                "page": 2,
                "size": 100,
            },
        }

    a.Api._official_get = _official_get
    resp = await a.Api.get_group_member_info("g1", "u2")
    assert resp["status"] == "ok"
    assert resp["data"]["user_id"] == "u2"
    assert resp["data"]["role"] == "owner"
    assert len(calls) == 2


@pytest.mark.asyncio
async def test_gag_rejects_undocumented_duration_locally():
    a = _make_adapter()
    resp = await a.Api.gag_group_member("g1", "u1", 123)
    assert resp["status"] == "failed"
    assert resp["retcode"] == 10003


@pytest.mark.asyncio
async def test_upload_size_limit_checked_before_network():
    a = _make_adapter()

    async def _read_upload_bytes(**kwargs):
        return b"x" * (10 * 1024 * 1024 + 1), "a.png"

    a._read_upload_bytes = _read_upload_bytes
    resp = await a.Api.upload_file(type="data", name="a.png", data=b"")
    assert resp["status"] == "failed"
    assert resp["retcode"] == 10003
    assert "过大" in resp["message"]


@pytest.mark.asyncio
async def test_get_status_and_version_local():
    a = _make_adapter()
    status = await a.Api.get_status()
    assert status["status"] == "ok"
    assert status["data"]["good"] is False
    version = await a.Api.get_version()
    assert version["data"]["onebot_version"] == "12"
    assert version["data"]["impl"] == "ErisPulse-YunhuAdapter"


def test_unknown_event_emits_notice_extension():
    from YunhuAdapter.Converter import YunhuConverter

    conv = YunhuConverter()
    event = conv.convert(
        {
            "header": {"eventId": "e1", "eventTime": 1700000000000, "eventType": "future.event"},
            "event": {},
        },
        bot_id="bot-1",
    )
    assert event["type"] == "notice"
    assert event["detail_type"] == "yunhu.unrecognized_event"
    assert event["yunhu_raw_type"] == "future.event"


def test_post_and_live_content_segments():
    from YunhuAdapter.Converter import YunhuConverter

    conv = YunhuConverter()
    base = {
        "header": {"eventId": "e1", "eventTime": 1700000000000, "eventType": "message.receive.normal"},
        "event": {
            "sender": {"senderId": "u1", "senderNickname": "n"},
            "chat": {"chatId": "g1", "chatType": "group"},
            "message": {
                "msgId": "m1",
                "contentType": "post",
                "content": {"postId": "p1", "postTitle": "标题", "postContent": "正文"},
            },
        },
    }
    event = conv.convert(base, bot_id="bot-1")
    assert any(seg["type"] == "yunhu_post" for seg in event["message"])

    base["event"]["message"]["contentType"] = "live_video"
    base["event"]["message"]["content"] = {"liveType": "x"}
    event = conv.convert(base, bot_id="bot-1")
    assert any(seg["type"] == "yunhu_live" for seg in event["message"])

    base["event"]["message"]["contentType"] = "future_type"
    base["event"]["message"]["content"] = {"k": "v"}
    event = conv.convert(base, bot_id="bot-1")
    assert any(seg["type"] == "yunhu_content" for seg in event["message"])
