import pytest
from pydantic import ValidationError

from client import build_client
from schemas import MessagePayload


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