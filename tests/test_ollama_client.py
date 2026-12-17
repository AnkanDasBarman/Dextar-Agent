import requests

from app.core.ollama_client import OllamaClient


def test_generate_response_sends_correct_request(monkeypatch):
    client = OllamaClient()
    captured = {}

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"message": {"content": "Hello from Dexter"}}

    def fake_post(url, json, timeout):
        captured["url"] = url
        captured["payload"] = json
        captured["timeout"] = timeout
        return FakeResponse()

    monkeypatch.setattr(
        "app.core.ollama_client.requests.post",
        fake_post,
    )

    result = client.generate_response("Hello Dexter")

    assert result == "Hello from Dexter"
    assert captured["url"] == f"{client.base_url}/api/chat"
    assert captured["payload"]["model"] == client.model
    assert captured["payload"]["messages"][-1] == {
        "role": "user",
        "content": "Hello Dexter",
    }
    assert captured["payload"]["stream"] is False
    assert captured["timeout"] == 180


def test_generate_response_includes_conversation_history(monkeypatch):
    client = OllamaClient()
    captured = {}

    history = [
        {"role": "user", "content": "My name is Dexter"},
        {"role": "assistant", "content": "Nice to meet you!"},
    ]

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"message": {"content": "Welcome back!"}}

    def fake_post(url, json, timeout):
        captured["messages"] = json["messages"]
        return FakeResponse()

    monkeypatch.setattr(
        "app.core.ollama_client.requests.post",
        fake_post,
    )

    result = client.generate_response("Remember me?", history=history)

    assert result == "Welcome back!"
    assert captured["messages"][1:3] == history
    assert captured["messages"][-1]["content"] == "Remember me?"


def test_generate_response_handles_connection_error(monkeypatch):
    client = OllamaClient()

    def fake_post(*args, **kwargs):
        raise requests.exceptions.ConnectionError()

    monkeypatch.setattr(
        "app.core.ollama_client.requests.post",
        fake_post,
    )

    result = client.generate_response("Hello")

    assert result == "Error: Cannot connect to Ollama."


def test_generate_response_handles_timeout(monkeypatch):
    client = OllamaClient()

    def fake_post(*args, **kwargs):
        raise requests.exceptions.Timeout()

    monkeypatch.setattr(
        "app.core.ollama_client.requests.post",
        fake_post,
    )

    result = client.generate_response("Hello")

    assert result == "Error: The AI response timed out."


def test_generate_response_handles_api_error(monkeypatch):
    client = OllamaClient()

    def fake_post(*args, **kwargs):
        raise requests.exceptions.RequestException("Server error")

    monkeypatch.setattr(
        "app.core.ollama_client.requests.post",
        fake_post,
    )

    result = client.generate_response("Hello")

    assert result == "API Error: Server error"
