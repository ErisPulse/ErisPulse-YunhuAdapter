"""群标签动作的官方 API 方法契约：/group/tag/list 仅支持 POST。"""
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest

from YunhuAdapter import Core as core
from YunhuAdapter.Core import YunhuAdapter


def _make_adapter():
    a = YunhuAdapter.__new__(YunhuAdapter)
    a._platform = "yunhu"
    a.base_url = "https://chat-go.jwzhd.com/open-apis/v1/bot"
    a._accounts_data = None
    a.logger = SimpleNamespace(
        debug=lambda *args, **kwargs: None,
        warning=lambda *args, **kwargs: None,
    )
    a._resolve_account = lambda account_id: ("main", SimpleNamespace(token="stub-token"))
    a.Api = YunhuAdapter.Api(a)
    return a


@pytest.mark.asyncio
async def test_list_group_tags_uses_post_with_group_payload(monkeypatch):
    a = _make_adapter()
    response = SimpleNamespace(json=AsyncMock(return_value={
        "code": 1, "msg": "success", "data": {"tags": [{"tagId": "t1", "tag": "示例标签"}]},
    }))
    post = AsyncMock(return_value=response)
    get = AsyncMock(side_effect=AssertionError("/group/tag/list 不接受 GET（平台返回 404 空 body）"))
    monkeypatch.setattr(core, "client", SimpleNamespace(post=post, get=get))

    resp = await a.Api.list_group_tags("635409929")

    assert resp["status"] == "ok"
    assert resp["data"]["tags"][0]["tagId"] == "t1"
    post.assert_awaited_once()
    url, kwargs = post.await_args.args, post.await_args.kwargs
    assert url[0] == f"{a.base_url}/group/tag/list?token=stub-token"
    assert kwargs["json"] == {"groupId": "635409929"}
    get.assert_not_called()


@pytest.mark.asyncio
async def test_get_messages_still_uses_get(monkeypatch):
    a = _make_adapter()
    response = SimpleNamespace(json=AsyncMock(return_value={"code": 1, "msg": "success", "data": {"messages": []}}))
    get = AsyncMock(return_value=response)
    post = AsyncMock(side_effect=AssertionError("/bot/messages 是 GET 接口"))
    monkeypatch.setattr(core, "client", SimpleNamespace(post=post, get=get))

    resp = await a.Api.get_message_list("g1", "group")

    assert resp["status"] == "ok"
    get.assert_awaited_once()
    assert get.await_args.kwargs["params"]["chat-id"] == "g1"
    post.assert_not_called()
