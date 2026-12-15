"""云湖 WS 重连契约：指数退避+抖动+上限、上限后冷却再试探、旧连接关闭、错误帧重连、稳定后重置。"""

import asyncio
import logging
import types

import pytest

import YunhuAdapter.Core as core
from ErisPulse.Core.Bases.websocket import WSMessage
from YunhuAdapter.Core import YunhuAdapter


class FakeWS:
    """离线 WS 桩：receive 默认挂起，close 记录调用。"""

    def __init__(self, first_msg=None):
        self.closed = False
        self.close_calls = 0
        self._first_msg = first_msg

    async def close(self):
        self.close_calls += 1
        self.closed = True

    async def receive(self):
        if self._first_msg is not None:
            msg = self._first_msg
            self._first_msg = None
            return msg
        await asyncio.sleep(3600)
        raise AssertionError("unreachable")


class FakeClock:
    def __init__(self):
        self.now = 1000.0

    def monotonic(self):
        return self.now


def make_adapter(monkeypatch=None):
    adapter = YunhuAdapter.__new__(YunhuAdapter)
    adapter.logger = logging.getLogger("yunhu-reconnect-test")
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


def patch_sleep(monkeypatch, adapter, delays, stop_after):
    async def fake_sleep(delay):
        delays.append(delay)
        if len(delays) >= stop_after:
            adapter._is_running = False

    monkeypatch.setattr(core.asyncio, "sleep", fake_sleep)


def test_backoff_sequence_exponential_capped_and_jittered():
    adapter = make_adapter()
    base = adapter.WS_RECONNECT_BASE_DELAY
    cap = adapter.WS_RECONNECT_MAX_DELAY
    jitter = adapter.WS_RECONNECT_JITTER
    for n in range(1, adapter.WS_RECONNECT_MAX_FAILURES):
        expected = min(base * (2 ** (n - 1)), cap)
        for _ in range(20):
            delay = adapter._ws_reconnect_delay(n)
            assert expected * (1 - jitter) <= delay <= expected * (1 + jitter)


def test_cooldown_after_cap_and_never_stops():
    adapter = make_adapter()
    assert adapter._ws_reconnect_delay(adapter.WS_RECONNECT_MAX_FAILURES) == adapter.WS_RECONNECT_COOLDOWN
    assert adapter._ws_reconnect_delay(adapter.WS_RECONNECT_MAX_FAILURES + 5) == adapter.WS_RECONNECT_COOLDOWN


@pytest.mark.asyncio
async def test_connect_failure_backoff_escalates_then_cooldown_and_probes_again(monkeypatch):
    adapter = make_adapter(monkeypatch)
    attempts = []

    async def fake_ws_connect(url, **kwargs):
        attempts.append(kwargs)
        raise ConnectionError("stub refuse")

    monkeypatch.setattr(core, "client", types.SimpleNamespace(ws_connect=fake_ws_connect))
    delays = []
    stop_after = adapter.WS_RECONNECT_MAX_FAILURES + 2
    patch_sleep(monkeypatch, adapter, delays, stop_after=stop_after)

    await asyncio.wait_for(adapter._ws_connect("bot"), timeout=5)

    assert len(attempts) == stop_after
    assert delays[0] < delays[1] < delays[2]
    assert delays[-1] == adapter.WS_RECONNECT_COOLDOWN
    assert delays[-2] == adapter.WS_RECONNECT_COOLDOWN
    assert all(kw.get("heartbeat") == adapter.WS_HEARTBEAT_SECS for kw in attempts)


@pytest.mark.asyncio
async def test_connect_success_records_connected_at(monkeypatch):
    adapter = make_adapter(monkeypatch)
    clock = FakeClock()
    monkeypatch.setattr(core, "time", clock)
    ws = FakeWS()

    async def fake_ws_connect(url, **kwargs):
        return ws

    monkeypatch.setattr(core, "client", types.SimpleNamespace(ws_connect=fake_ws_connect))

    async def fake_listen(name):
        return None

    adapter._ws_listen = fake_listen

    await asyncio.wait_for(adapter._ws_connect("bot"), timeout=5)

    assert adapter._ws_connections["bot"] is ws
    assert adapter._ws_connected_at["bot"] == clock.now
    assert "bot" in adapter._ws_tasks
    adapter._ws_tasks["bot"].cancel()


@pytest.mark.asyncio
async def test_listen_error_frame_triggers_reconnect(monkeypatch):
    """底层心跳超时以 ERROR 帧结束 receive：监听退出并清理重连（不再按业务帧空闲判定）"""
    adapter = make_adapter(monkeypatch)
    ws = FakeWS(first_msg=WSMessage(WSMessage.ERROR))
    adapter._ws_connections["bot"] = ws
    reconnected = []

    async def fake_connect(name):
        reconnected.append(name)

    adapter._ws_connect = fake_connect

    await asyncio.wait_for(adapter._ws_listen("bot"), timeout=2)
    await asyncio.sleep(0)

    assert ws.close_calls == 1
    assert "bot" not in adapter._ws_connections
    assert reconnected == ["bot"]


@pytest.mark.asyncio
async def test_stable_disconnect_resets_failures(monkeypatch):
    adapter = make_adapter(monkeypatch)
    clock = FakeClock()
    monkeypatch.setattr(core, "time", clock)
    adapter._ws_reconnect_failures["bot"] = 5
    adapter._ws_connected_at["bot"] = clock.now - adapter.WS_STABLE_SECS - 1
    ws = FakeWS(first_msg=WSMessage(WSMessage.CLOSE))
    adapter._ws_connections["bot"] = ws

    async def fake_connect(name):
        return None

    adapter._ws_connect = fake_connect

    await asyncio.wait_for(adapter._ws_listen("bot"), timeout=2)

    assert adapter._ws_reconnect_failures["bot"] == 0
    assert ws.close_calls == 1


@pytest.mark.asyncio
async def test_unstable_disconnect_increments_failures(monkeypatch):
    adapter = make_adapter(monkeypatch)
    clock = FakeClock()
    monkeypatch.setattr(core, "time", clock)
    adapter._ws_reconnect_failures["bot"] = 5
    adapter._ws_connected_at["bot"] = clock.now
    ws = FakeWS(first_msg=WSMessage(WSMessage.CLOSE))
    adapter._ws_connections["bot"] = ws

    async def fake_connect(name):
        return None

    adapter._ws_connect = fake_connect

    await asyncio.wait_for(adapter._ws_listen("bot"), timeout=2)

    assert adapter._ws_reconnect_failures["bot"] == 6