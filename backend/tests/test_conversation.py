"""Multi-turn conversation memory: storage, full-context replay, /history endpoint."""
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import db  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test_chat_history.db")
    with TestClient(app) as c:
        yield c


@pytest.fixture
def fake_claude(monkeypatch):
    """Replaces the real Claude call with a stub that echoes how many messages it saw,
    so tests can prove the full conversation history was sent on each turn."""
    calls = []

    def _fake_send_message(history):
        calls.append(history)
        return f"reply #{len(calls)} (saw {len(history)} messages)"

    monkeypatch.setattr("app.routers.chat.send_message", _fake_send_message)
    return calls


def test_chat_creates_conversation_and_stores_messages(client, fake_claude):
    resp = client.post("/chat", json={"message": "hello"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["conversation_id"]
    assert "reply #1" in body["reply"]

    # first turn: only the user's message should have been sent to Claude
    assert len(fake_claude[0]) == 1
    assert fake_claude[0][0]["role"] == "user"


def test_multi_turn_conversation_sends_full_history(client, fake_claude):
    first = client.post("/chat", json={"message": "my name is Ada"})
    conversation_id = first.json()["conversation_id"]

    second = client.post(
        "/chat", json={"message": "what is my name?", "conversation_id": conversation_id}
    )
    assert second.status_code == 200
    assert second.json()["conversation_id"] == conversation_id

    # second turn: Claude must receive user1, assistant1, user2 (full prior context)
    second_call_history = fake_claude[1]
    assert len(second_call_history) == 3
    assert [m["role"] for m in second_call_history] == ["user", "assistant", "user"]
    assert second_call_history[0]["content"] == "my name is Ada"
    assert second_call_history[2]["content"] == "what is my name?"


def test_history_endpoint_returns_ordered_messages(client, fake_claude):
    first = client.post("/chat", json={"message": "turn one"})
    conversation_id = first.json()["conversation_id"]
    client.post("/chat", json={"message": "turn two", "conversation_id": conversation_id})

    resp = client.get(f"/history/{conversation_id}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["conversation_id"] == conversation_id
    roles = [m["role"] for m in body["messages"]]
    assert roles == ["user", "assistant", "user", "assistant"]
    assert body["messages"][0]["content"] == "turn one"
    assert body["messages"][2]["content"] == "turn two"


def test_history_unknown_conversation_returns_404(client, fake_claude):
    resp = client.get("/history/does-not-exist")
    assert resp.status_code == 404


def test_chat_unknown_conversation_id_returns_404(client, fake_claude):
    resp = client.post(
        "/chat", json={"message": "hi", "conversation_id": "does-not-exist"}
    )
    assert resp.status_code == 404
