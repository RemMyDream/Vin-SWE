import os
import time
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import Mock

import pytest
from redis import Redis
from redis.exceptions import ConnectionError

from app.chatbot import quota


def test_quota_uses_opaque_keys_and_expires(monkeypatch):
    store = Mock()
    store.eval.return_value = 0
    monkeypatch.setattr(quota, "quota_store", lambda: store)
    assert quota.retry_after("peer:synthetic-peer") == 0
    _, count, key, seconds, limit = store.eval.call_args.args
    assert (count, seconds, limit) == (1, "60", "10")
    assert "synthetic-peer" not in key
    store.eval.side_effect = ConnectionError("offline")
    assert quota.retry_after("user:7") is None


@pytest.fixture
def redis_store(monkeypatch):
    url = os.getenv("F3_TEST_REDIS_URL")
    if not url:
        pytest.skip("Set F3_TEST_REDIS_URL to a disposable Redis instance")
    store = Redis.from_url(url, socket_timeout=2)
    monkeypatch.setattr(quota, "quota_store", lambda: store)
    yield store
    store.close()


def test_redis_concurrent_calls_and_separate_identities(redis_store):
    with ThreadPoolExecutor(max_workers=12) as pool:
        delays = list(pool.map(quota.retry_after, ["user:42"] * 24))
    assert delays.count(0) == 10
    assert sum(1 <= d <= 60 for d in delays) == 14
    assert quota.retry_after("user:43") == 0
    assert quota.retry_after("peer:42") == 0


def test_redis_window_expires(redis_store, monkeypatch):
    monkeypatch.setattr(quota.settings, "CHAT_WINDOW_SECONDS", 1)
    monkeypatch.setattr(quota.settings, "CHAT_REQUEST_LIMIT", 1)
    assert quota.retry_after("user:46") == 0
    assert quota.retry_after("user:46") == 1
    time.sleep(1.1)
    assert quota.retry_after("user:46") == 0


def test_http_limit_then_emergency(client, redis_store, model):
    for _ in range(10):
        assert (
            client.post("/chat/public", json={"message": "Hours?"}).status_code == 200
        )
    response = client.post("/chat/public", json={"message": "Hours?"})
    assert response.status_code == 429
    assert 0 < int(response.headers["Retry-After"]) <= 60
    assert (
        client.post("/chat/public", json={"message": "I cannot breathe"}).json()[
            "action"
        ]
        == "emergency"
    )
    assert model.await_count == 10
