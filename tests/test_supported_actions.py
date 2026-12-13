"""get_supported_actions 契约：本地可保证动作列表离线可答，透传/不支持动作不入列。"""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest

EXPECTED_ACTIONS = [
    "delete_message",
    "get_file",
    "get_group_info",
    "get_group_list",
    "get_group_member_info",
    "get_group_member_list",
    "get_self_info",
    "get_status",
    "get_supported_actions",
    "get_user_info",
    "get_version",
    "upload_file",
]


def _make_adapter():
    from YunhuAdapter.Core import YunhuAdapter

    a = YunhuAdapter.__new__(YunhuAdapter)
    a._accounts_data = {}
    a._bot_ids = {}
    a.base_url = "https://chat-go.example.invalid/open-apis/v1"
    a.logger = SimpleNamespace(
        debug=lambda *args, **kwargs: None,
        info=lambda *args, **kwargs: None,
        warning=lambda *args, **kwargs: None,
        error=lambda *args, **kwargs: None,
    )
    a.Api = YunhuAdapter.Api(a)
    return a


@pytest.mark.asyncio
async def test_call_api_answers_locally_without_accounts():
    """无账户：call_api 本地应答，不走账户解析与网络。"""
    a = _make_adapter()
    resp = await a.call_api("get_supported_actions")
    assert resp["status"] == "ok"
    assert resp["retcode"] == 0
    assert resp["data"] == EXPECTED_ACTIONS


@pytest.mark.asyncio
async def test_api_dsl_returns_same_list():
    a = _make_adapter()
    resp = await a.Api.get_supported_actions()
    assert resp["status"] == "ok"
    assert resp["data"] == EXPECTED_ACTIONS


@pytest.mark.asyncio
async def test_unsupported_and_passthrough_not_declared():
    """10002 动作与透传元动作不列入本地声明。"""
    a = _make_adapter()
    data = (await a.call_api("get_supported_actions"))["data"]
    for action in (
        "get_friend_list", "set_group_name", "leave_group",
        "upload_file_fragmented", "get_file_fragmented",
        "get_latest_events", "send_message",
    ):
        assert action not in data
    assert data == sorted(set(data))
    assert all(isinstance(x, str) for x in data)