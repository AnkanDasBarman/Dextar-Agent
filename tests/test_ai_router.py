import pytest

from app.core import ai_router


class FakeAI:
    def __init__(self, response):
        self.response = response
        self.last_message = None
        self.last_history = None

    def generate_response(self, message, history=None):
        self.last_message = message
        self.last_history = history
        return self.response


@pytest.fixture
def router(monkeypatch):
    local_ai = FakeAI("Local response")
    cloud_ai = FakeAI("Cloud response")

    monkeypatch.setattr(
        ai_router,
        "OllamaClient",
        lambda: local_ai,
    )
    monkeypatch.setattr(
        ai_router,
        "GroqClient",
        lambda: cloud_ai,
    )

    instance = ai_router.AIRouter()

    return instance, local_ai, cloud_ai


def test_simple_message_uses_local_ai(router):
    instance, local_ai, cloud_ai = router

    response = instance.generate_response("Hello Dexter")

    assert response == "Local response"
    assert local_ai.last_message == "Hello Dexter"
    assert cloud_ai.last_message is None


def test_complex_message_uses_cloud_ai(router):
    instance, local_ai, cloud_ai = router

    response = instance.generate_response("Help me debug this code")

    assert response == "Cloud response"
    assert cloud_ai.last_message == "Help me debug this code"
    assert local_ai.last_message is None


def test_manual_cloud_mode_overrides_automatic_selection(router):
    instance, local_ai, cloud_ai = router

    response = instance.generate_response("Hello Dexter", mode="cloud")

    assert response == "Cloud response"
    assert cloud_ai.last_message == "Hello Dexter"
    assert local_ai.last_message is None


def test_successful_response_is_saved_in_history(router):
    instance, local_ai, cloud_ai = router

    instance.generate_response("Hello Dexter")

    assert instance.history == [
        {"role": "user", "content": "Hello Dexter"},
        {"role": "assistant", "content": "Local response"},
    ]


def test_error_response_is_not_saved_in_history(router):
    instance, local_ai, cloud_ai = router
    local_ai.response = "Error: Ollama is unavailable"

    response = instance.generate_response("Hello Dexter")

    assert response == "Error: Ollama is unavailable"
    assert instance.history == []


def test_invalid_mode_raises_value_error(router):
    instance, local_ai, cloud_ai = router

    with pytest.raises(ValueError):
        instance.generate_response("Hello Dexter", mode="invalid")


def test_clear_memory_removes_conversation_history(router):
    instance, local_ai, cloud_ai = router

    instance.generate_response("Hello Dexter")
    instance.clear_memory()

    assert instance.history == []
