import base64

import pytest
import requests

from app.core.vision_client import VisionClient


@pytest.fixture
def vision():
    return VisionClient()


def test_analyze_image_sends_correct_payload(vision, tmp_path, monkeypatch):
    image_path = tmp_path / "test.png"
    image_bytes = b"fake image content"
    image_path.write_bytes(image_bytes)

    captured = {}

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"message": {"content": "A desktop with an open editor."}}

    def fake_post(url, json, timeout):
        captured["url"] = url
        captured["payload"] = json
        captured["timeout"] = timeout
        return FakeResponse()

    monkeypatch.setattr(
        "app.core.vision_client.requests.post",
        fake_post,
    )

    result = vision.analyze_image(str(image_path), "Describe the screen.")

    assert result == "A desktop with an open editor."
    assert captured["url"] == vision.api_url
    assert captured["payload"]["model"] == vision.model
    assert captured["payload"]["messages"][0]["content"] == "Describe the screen."
    assert captured["payload"]["messages"][0]["images"] == [
        base64.b64encode(image_bytes).decode("utf-8")
    ]
    assert captured["payload"]["stream"] is False
    assert captured["timeout"] == 240


def test_analyze_image_handles_missing_file(vision, tmp_path):
    missing_path = tmp_path / "missing.png"

    result = vision.analyze_image(str(missing_path), "Describe it.")

    assert result.startswith("Vision error: Image file not found:")


def test_analyze_image_handles_timeout(vision, tmp_path, monkeypatch):
    image_path = tmp_path / "test.png"
    image_path.write_bytes(b"fake image")

    def fake_post(*args, **kwargs):
        raise requests.exceptions.Timeout()

    monkeypatch.setattr(
        "app.core.vision_client.requests.post",
        fake_post,
    )

    result = vision.analyze_image(str(image_path), "Describe it.")

    assert result == "Vision model took too long to respond."


def test_analyze_image_handles_connection_error(vision, tmp_path, monkeypatch):
    image_path = tmp_path / "test.png"
    image_path.write_bytes(b"fake image")

    def fake_post(*args, **kwargs):
        raise requests.exceptions.ConnectionError()

    monkeypatch.setattr(
        "app.core.vision_client.requests.post",
        fake_post,
    )

    result = vision.analyze_image(str(image_path), "Describe it.")

    assert result == "Cannot connect to Ollama. Is Ollama running?"


def test_analyze_image_handles_http_error(vision, tmp_path, monkeypatch):
    image_path = tmp_path / "test.png"
    image_path.write_bytes(b"fake image")

    def fake_post(*args, **kwargs):
        response = requests.Response()
        response.status_code = 500
        response._content = b"Internal Server Error"
        raise requests.exceptions.HTTPError(
            "Server error",
            response=response,
        )

    monkeypatch.setattr(
        "app.core.vision_client.requests.post",
        fake_post,
    )

    result = vision.analyze_image(str(image_path), "Describe it.")

    assert result == "Vision API error: Internal Server Error"


def test_analyze_image_handles_unexpected_error(vision, tmp_path, monkeypatch):
    image_path = tmp_path / "test.png"
    image_path.write_bytes(b"fake image")

    def fake_post(*args, **kwargs):
        raise RuntimeError("Unexpected failure")

    monkeypatch.setattr(
        "app.core.vision_client.requests.post",
        fake_post,
    )

    result = vision.analyze_image(str(image_path), "Describe it.")

    assert result == "Vision error: Unexpected failure"
