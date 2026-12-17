import pytest

from app.core import groq_client


class FakeCompletions:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.last_request = None

    def create(self, **kwargs):
        self.last_request = kwargs
        if self.error:
            raise self.error
        return self.response


class FakeOpenAI:
    def __init__(self, api_key, base_url):
        self.api_key = api_key
        self.base_url = base_url
        self.completions = FakeCompletions()

        class Chat:
            pass

        self.chat = Chat()
        self.chat.completions = self.completions


def test_missing_api_key_raises_error(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    with pytest.raises(ValueError, match="GROQ_API_KEY is missing"):
        groq_client.GroqClient()


def test_client_initializes_with_environment_settings(monkeypatch):
    captured = {}

    def fake_openai(api_key, base_url):
        captured["api_key"] = api_key
        captured["base_url"] = base_url
        return FakeOpenAI(api_key, base_url)

    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_BASE_URL", "https://example.com/v1")
    monkeypatch.delenv("GROQ_MODEL", raising=False)
    monkeypatch.setattr(groq_client, "OpenAI", fake_openai)

    client = groq_client.GroqClient()

    assert captured["api_key"] == "test-key"
    assert captured["base_url"] == "https://example.com/v1"
    assert client.model == "openai/gpt-oss-20b"


def test_generate_response_returns_successful_answer(monkeypatch):
    fake_client = FakeOpenAI("test-key", "https://example.com/v1")

    class Message:
        content = "Hello from Groq"

    class Choice:
        message = Message()

    class Response:
        choices = [Choice()]

    fake_client.completions.response = Response()

    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setattr(groq_client, "OpenAI", lambda **kwargs: fake_client)

    client = groq_client.GroqClient()
    result = client.generate_response("Hello Dexter")

    assert result == "Hello from Groq"
    assert fake_client.completions.last_request["model"] == client.model
    assert fake_client.completions.last_request["temperature"] == 0.7
    assert fake_client.completions.last_request["max_tokens"] == 1000


def test_generate_response_includes_history(monkeypatch):
    fake_client = FakeOpenAI("test-key", "https://example.com/v1")

    class Message:
        content = "Welcome back"

    class Choice:
        message = Message()

    class Response:
        choices = [Choice()]

    fake_client.completions.response = Response()

    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setattr(groq_client, "OpenAI", lambda **kwargs: fake_client)

    client = groq_client.GroqClient()

    history = [
        {"role": "user", "content": "My name is Dexter"},
        {"role": "assistant", "content": "Nice to meet you"},
    ]

    result = client.generate_response("Remember me?", history=history)

    messages = fake_client.completions.last_request["messages"]

    assert result == "Welcome back"
    assert messages[1:3] == history
    assert messages[-1]["content"] == "Remember me?"


def test_generate_response_handles_empty_response(monkeypatch):
    fake_client = FakeOpenAI("test-key", "https://example.com/v1")

    class Message:
        content = None

    class Choice:
        message = Message()

    class Response:
        choices = [Choice()]

    fake_client.completions.response = Response()

    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setattr(groq_client, "OpenAI", lambda **kwargs: fake_client)

    client = groq_client.GroqClient()
    result = client.generate_response("Hello")

    assert result == "Groq API Error: Groq returned an empty response."


def test_generate_response_handles_api_error(monkeypatch):
    fake_client = FakeOpenAI("test-key", "https://example.com/v1")
    fake_client.completions.error = RuntimeError("Connection failed")

    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setattr(groq_client, "OpenAI", lambda **kwargs: fake_client)

    client = groq_client.GroqClient()
    result = client.generate_response("Hello")

    assert result == "Groq API Error: Connection failed"
