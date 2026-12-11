"""标准文件动作路由与 10002 不支持信号回归测试（离线桩）"""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest

PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"0" * 32


def _make_adapter():
    from YunhuAdapter.Core import YunhuAdapter

    a = YunhuAdapter.__new__(YunhuAdapter)
    a._accounts_data = {"main": SimpleNamespace(enabled=True, token="test-token")}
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
async def test_upload_file_routed_to_native_upload(monkeypatch):
    """call_api("upload_file") 必须走 Api.upload_file 原生上传，不得掉 POST 兜底"""
    a = _make_adapter()
    seen = {}

    async def fake_upload(upload_url, content_type, file_bytes, filename):
        seen["url"] = upload_url
        seen["category"] = content_type
        seen["bytes"] = file_bytes
        return {"code": 1, "data": {"imageKey": "k1"}}

    async def forbidden_net(*args, **kwargs):
        raise AssertionError("upload_file 不得掉进 POST 兜底")

    monkeypatch.setattr(a, "_perform_upload", fake_upload)
    monkeypatch.setattr(a, "_net_request", forbidden_net)

    resp = await a.call_api("upload_file", type="data", name="a.png", data=PNG_BYTES)
    assert resp["status"] == "ok"
    assert resp["data"]["file_id"] == "k1"
    assert seen["category"] == "image"
    assert seen["bytes"] == PNG_BYTES
    assert "/image/upload" in seen["url"]


@pytest.mark.asyncio
@pytest.mark.parametrize("action", ["upload_file_fragmented", "get_file_fragmented"])
async def test_fragmented_actions_return_10002(monkeypatch, action):
    """云湖无分片上传/下载动作：返回 10002，不得透传 POST 兜底的 34100"""
    a = _make_adapter()

    async def fake_net(method, endpoint, data=None, **kwargs):
        return {"code": 0, "msg": "no such action"}

    monkeypatch.setattr(a, "_net_request", fake_net)
    resp = await a.call_api(action, stage="prepare", name="a.png", total_size=1)
    assert resp["status"] == "failed"
    assert resp["retcode"] == 10002


@pytest.mark.asyncio
async def test_platform_failure_passthrough(monkeypatch):
    """平台真实失败（open API code != 1）保持 34100 透传"""
    a = _make_adapter()

    async def fake_net(method, endpoint, data=None, **kwargs):
        return {"code": 4, "msg": "token invalid"}

    monkeypatch.setattr(a, "_net_request", fake_net)
    resp = await a.call_api("/bot/send", recvId="g1", recvType="group", contentType="text", content={"text": "hi"})
    assert resp["status"] == "failed"
    assert resp["retcode"] == 34100
    assert resp["message"] == "token invalid"