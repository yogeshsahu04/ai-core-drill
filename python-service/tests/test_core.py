from types import SimpleNamespace

import pytest
from openai import APIConnectionError
from pydantic import ValidationError

from client import build_client, send_message
from schemas import MessagePayload


class FakeClient:
    def __init__(self, outcomes):
        self.outcomes = iter(outcomes)
        self.chat = self
        self.completions = self
        self.request = None

    def with_options(self, **kwargs):
        assert kwargs == {"max_retries": 0}
        return self

    def create(self, **kwargs):
        self.request = kwargs
        outcome = next(self.outcomes)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


class FakeResponse:
    def __init__(self, content):
        self.choices = [SimpleNamespace(message=SimpleNamespace(content=content))]


def test_message_payload_strips_whitespace():
    item = MessagePayload(message_id="m-1", msg_text="  hello  ")
    assert item.msg_text == "hello"
    assert item.attachment_text is None


def test_message_payload_rejects_unknown_fields():
    with pytest.raises(ValidationError):
        MessagePayload(message_id="m-1", msg_text="hi", unexpected="x")


def test_build_client_uses_env_vars(monkeypatch):
    monkeypatch.setenv("LLM_BASE_URL", "http://localhost:8000/v1")
    monkeypatch.setenv("LLM_API_KEY", "test-only-key")
    client = build_client()
    assert str(client.base_url).rstrip("/") == "http://localhost:8000/v1"


def test_send_message_returns_json_and_sends_payload(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "test-model")
    client = FakeClient([FakeResponse('{"ok": true}')])
    payload = MessagePayload(message_id="m-1", msg_text="hello")

    result = send_message(payload, client=client)

    assert result == {"ok": True}
    assert client.request["model"] == "test-model"
    assert client.request["messages"] == [
        {"role": "user", "content": payload.model_dump_json()}
    ]
    assert client.request["response_format"] == {"type": "json_object"}
    assert client.request["timeout"] == 60.0


def test_send_message_retries_transient_errors(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "test-model")
    sleeps = []
    monkeypatch.setattr("client.time.sleep", sleeps.append)
    request = type("Request", (), {"headers": {}})()
    error = APIConnectionError(request=request)
    client = FakeClient([error, FakeResponse('{"ok": true}')])

    assert send_message(
        MessagePayload(message_id="m-1", msg_text="hello"),
        client=client,
        max_attempts=2,
    ) == {"ok": True}
    assert sleeps == [1]


def test_send_message_raises_after_retry_limit(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "test-model")
    monkeypatch.setattr("client.time.sleep", lambda _: None)
    request = type("Request", (), {"headers": {}})()
    error = APIConnectionError(request=request)
    client = FakeClient([error, error])

    with pytest.raises(APIConnectionError):
        send_message(
            MessagePayload(message_id="m-1", msg_text="hello"),
            client=client,
            max_attempts=2,
        )


def test_send_message_rejects_non_object_json(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "test-model")
    client = FakeClient([FakeResponse('["not", "an", "object"]')])

    with pytest.raises(ValueError, match="JSON object"):
        send_message(
            MessagePayload(message_id="m-1", msg_text="hello"),
            client=client,
        )


def test_send_message_rejects_invalid_attempt_count():
    with pytest.raises(ValueError, match="at least 1"):
        send_message(
            MessagePayload(message_id="m-1", msg_text="hello"),
            client=FakeClient([]),
            max_attempts=0,
        )