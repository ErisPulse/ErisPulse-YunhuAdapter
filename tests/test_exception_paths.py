"""异常路径：WS 断线/错误帧/坏 JSON 消息/MIME 探测失败的留痕与软降级（离线桩）。"""

import asyncio
import logging
import types

import pytest

import YunhuAdapter.Core as core
from ErisPulse.Core.Bases.websocket import WSMessage
from YunhuAdapter.Core import YunhuAdapter


def make_adapter(monkeypatch=None):
    adapter = YunhuAdapter.__new__(YunhuAdapter)
    adapter.logger = logging.getLogger("yunhu-exception-test")
    adapter._is_running = True
    adapter._ws_connections = {}
    adapter._ws_tasks = {}
    adapter._bot_ids = {}
    adapter._ws_reconnect_failures = {}
    adapter._ws_connected_at = {}
    adapter.ws_base_url = "ws://stub/ws"
    adapter._accounts_data = {
        "bot": types.SimpleNamespace(enabled=True, mode="ws", token="stub-token")
    }
    if monkeypatch is not None:
        monkeypatch.setattr(YunhuAdapter, "accounts", property(lambda self: self._accounts_data))

    async def emit_meta(*args, **kwargs):
        return None

    adapter.emit_meta = emit_meta
    return adapter


@pytest.mark.asyncio
async def test_ws_disconnect_logs_error_and_backs_off(monkeypatch, caplog):
    """断线：连接失败记 error 留痕并按退避重试，不崩溃。"""
    adapter = make_adapter(monkeypatch)
    attempts = []

    async def fake_ws_connect(url, **kwargs):
        attempts.append(url)
        raise ConnectionError("stub refuse")

    monkeypatch.setattr(core, "client", types.SimpleNamespace(ws_connect=fake_ws_connect))
    delays = []

    async def fake_sleep(delay):
        delays.append(delay)
        if len(delays) >= 2:
            adapter._is_running = False

    monkeypatch.setattr(core.asyncio, "sleep", fake_sleep)
    with caplog.at_level(logging.DEBUG):
        await asyncio.wait_for(adapter._ws_connect("bot"), timeout=5)

    assert len(attempts) == 2
    assert len(delays) == 2
    assert sum(r.levelno == logging.ERROR and "连接失败" in r.message for r in caplog.records) == 2
    assert not any("stub-token" in r.message for r in caplog.records)


@pytest.mark.asyncio
async def test_ws_listen_error_frame_exits(monkeypatch, caplog):
    """错误帧（如底层心跳 pong 超时）：记 error 并退出监听清理连接。"""
    adapter = make_adapter(monkeypatch)
    adapter._is_running = False

    class _ErrWS:
        closed = False

        async def receive(self):
            return WSMessage(WSMessage.ERROR)

        async def close(self):
            self.closed = True

    adapter._ws_connections["bot"] = _ErrWS()
    with caplog.at_level(logging.DEBUG):
        await asyncio.wait_for(adapter._ws_listen("bot"), timeout=2)

    assert any(r.levelno == logging.ERROR and "WebSocket错误" in r.message for r in caplog.records)
    assert "bot" not in adapter._ws_connections


@pytest.mark.asyncio
async def test_bad_json_ws_message_warns_without_crash(monkeypatch, caplog):
    """坏响应：非 JSON 消息记 warning；缺字段 JSON 不向外抛异常。"""
    adapter = make_adapter(monkeypatch)
    with caplog.at_level(logging.DEBUG):
        await adapter._ws_handle_message("not-json{{{", "bot")
        await adapter._ws_handle_message("{}", "bot")

    assert any(r.levelno == logging.WARNING and "非JSON" in r.message for r in caplog.records)


def test_filetype_probe_failure_degrades_with_debug(monkeypatch, caplog):
    """坏响应：MIME/扩展名探测抛异常时走后缀兜底并 debug 留痕。"""

    def broken_guess(sample):
        raise RuntimeError("stub filetype broken")

    monkeypatch.setattr(core.filetype, "guess", broken_guess)
    with caplog.at_level(logging.DEBUG):
        assert YunhuAdapter._detect_category("a.png", b"xxx") == "image"
        assert YunhuAdapter._detect_extension(b"xxx", "a.docx") == "docx"

    assert any("MIME 探测失败" in r.message for r in caplog.records)
    assert any("扩展名探测失败" in r.message for r in caplog.records)