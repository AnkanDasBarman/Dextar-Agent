from types import SimpleNamespace

import pytest

from app.core import speech_to_text


class FakeWhisperModel:
    def __init__(self, segments, language, probability=0.98):
        self.segments = segments
        self.language = language
        self.probability = probability
        self.last_audio_path = None
        self.last_options = None

    def transcribe(self, audio_path, **kwargs):
        self.last_audio_path = audio_path
        self.last_options = kwargs

        info = SimpleNamespace(
            language=self.language,
            language_probability=self.probability,
        )

        return iter(self.segments), info


@pytest.fixture
def create_speech(monkeypatch):
    def factory(text, language):
        segments = [
            SimpleNamespace(text=part)
            for part in text
        ]

        fake_model = FakeWhisperModel(segments, language)

        monkeypatch.setattr(
            speech_to_text,
            "WhisperModel",
            lambda *args, **kwargs: fake_model,
        )

        instance = speech_to_text.SpeechToText()
        return instance, fake_model

    return factory


def test_english_transcription(create_speech):
    speech, model = create_speech(["Hello Dexter"], "en")

    result = speech.transcribe("test.wav")

    assert result == "Hello Dexter"
    assert speech.detected_language == "en"
    assert speech.unsupported_language is False
    assert model.last_audio_path == "test.wav"
    assert model.last_options == {"beam_size": 5}


def test_bengali_transcription(create_speech):
    speech, model = create_speech(["হ্যালো ডেক্সটার"], "bn")

    result = speech.transcribe("test.wav")

    assert result == "হ্যালো ডেক্সটার"
    assert speech.detected_language == "bn"
    assert speech.unsupported_language is False


def test_hindi_transcription(create_speech):
    speech, model = create_speech(["नमस्ते डेक्सटर"], "hi")

    result = speech.transcribe("test.wav")

    assert result == "नमस्ते डेक्सटर"
    assert speech.detected_language == "hi"
    assert speech.unsupported_language is False


def test_unsupported_language_is_rejected(create_speech):
    speech, model = create_speech(["Bonjour Dexter"], "fr")

    result = speech.transcribe("test.wav")

    assert result == ""
    assert speech.unsupported_language is True
    assert speech.detected_language == "fr"


def test_bengali_language_with_wrong_script_is_rejected(create_speech):
    speech, model = create_speech(["Hello Dexter"], "bn")

    result = speech.transcribe("test.wav")

    assert result == ""
    assert speech.unsupported_language is True


def test_hindi_language_with_wrong_script_is_rejected(create_speech):
    speech, model = create_speech(["Hello Dexter"], "hi")

    result = speech.transcribe("test.wav")

    assert result == ""
    assert speech.unsupported_language is True


def test_empty_transcription_returns_empty_text(create_speech):
    speech, model = create_speech(["   "], "en")

    result = speech.transcribe("test.wav")

    assert result == ""
    assert speech.unsupported_language is False
