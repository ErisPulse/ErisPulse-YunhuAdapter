"""call_api 标准动作契约：未实现的标准动作本地回 10002，先于账户解析与网络（离线桩）。"""

from types import SimpleNamespace

import pytest

# OneBot12 标准动作全集（ApiDSL 覆盖的动作 + send_message）
STANDARD_ACTIONS = (
    "get_self_info",
    "get_user_info",
    "get_friend_list",
    "get_group_info",
    "get_group_list",
    "get_group_member_info",
    "get_group_member_list",
    "set_group_name",
    "leave_group",
    "get_guild_info",
    "get_guild_list",
    "set_guild_name",
    "get_guild_member_info",
    "get_guild_member_list",
    "leave_guild",
    "get_channel_info",
    "get_channel_list",
    "set_channel_name",
    "get_channel_member_info",
    "get_channel_member_list",
    "leave_channel",
    "delete_message",
    "upload_file",
    "get_file",
    "upload_file_fragmented",
    "get_file_fragmented",
    "get_latest_events",
    "get_supported_actions",
    "get_status",
    "get_version",
    "send_message",
)


def _make_adapter():
    from YunhuAdapter.Core import YunhuAdapter

    a = YunhuAdapter.__new__(YunhuAdapter)
    a._accounts_data = {}
    a._bot_ids = {}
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
    return a


def _forbid_account_resolution(a):
    def _boom(*args, **kwargs):
        raise AssertionError("未实现的标准动作不得触账户解析")

    a._resolve_account = _boom


def _forbid_network(a):
    async def _boom(*args, **kwargs):
        raise AssertionError("未实现的标准动作不得发起网络请求")

    a._net_request = _boom


@pytest.mark.asyncio
async def test_undeclared_standard_actions_return_10002_locally():
    """标准动作中未实现的部分（含 send_message 与 23 个未声明动作）一律 10002，先于账户解析/网络"""
    from YunhuAdapter.Core import SUPPORTED_ACTIONS

    a = _make_adapter()
    _forbid_account_resolution(a)
    _forbid_network(a)
    undeclared = [n for n in STANDARD_ACTIONS if n not in SUPPORTED_ACTIONS]
    assert len(undeclared) == 19
    for action in undeclared:
        resp = await a.call_api(
            action,
            user_id="u1",
            group_id="g1",
            guild_id="gd1",
            channel_id="c1",
            message_id="m1",
            message=[],
            target_type="user",
            target_id="t1",
        )
        assert resp["status"] == "failed", action
        assert resp["retcode"] == 10002, action
        assert action in resp["message"]


@pytest.mark.asyncio
async def test_send_message_without_accounts_returns_10002_not_valueerror():
    """send_message 走 Send DSL；call_api 直调在无账户时应回 10002 而非 ValueError"""
    a = _make_adapter()
    _forbid_network(a)
    resp = await a.call_api("send_message", message=[], target_type="user", target_id="t1")
    assert resp["status"] == "failed"
    assert resp["retcode"] == 10002


@pytest.mark.asyncio
async def test_declared_actions_route_without_post_passthrough():
    """get_supported_actions 与路由一致：声明动作均本地路由，不掉入 POST 透传"""
    from YunhuAdapter.Core import SUPPORTED_ACTIONS

    a = _make_adapter()
    assert list(SUPPORTED_ACTIONS) == sorted(set(SUPPORTED_ACTIONS))
    assert set(SUPPORTED_ACTIONS) <= set(STANDARD_ACTIONS)
    assert "send_message" not in SUPPORTED_ACTIONS

    a._bot_ids = {"bot": "bot-1"}
    a._resolve_account = lambda *args, **kwargs: ("bot", SimpleNamespace(token="t"))
    _forbid_network(a)

    async def _web_stub(*args, **kwargs):
        return {"code": -1, "msg": "stub"}

    async def _official_stub(*args, **kwargs):
        return {"code": -1, "msg": "stub"}

    a.Api._web_request = _web_stub
    a.Api._official_get = _official_stub

    calls = {
        "get_supported_actions": {},
        "get_self_info": {},
        "get_user_info": {"user_id": "u1"},
        "get_group_info": {"group_id": "g1"},
        "get_group_list": {},
        "get_group_member_info": {"group_id": "g1", "user_id": "u1"},
        "get_group_member_list": {"group_id": "g1"},
        "get_status": {},
        "get_version": {},
        "upload_file": {"type": "url", "name": "a.jpg"},
        "get_file": {},
        "delete_message": {},
    }
    assert set(calls) == set(SUPPORTED_ACTIONS)
    for action, params in calls.items():
        resp = await a.call_api(action, **params)
        assert isinstance(resp, dict) and "status" in resp, action
