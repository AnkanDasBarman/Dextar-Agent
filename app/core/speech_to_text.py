from faster_whisper import WhisperModel


class SpeechToText:
    SUPPORTED_LANGUAGES = {"en", "bn", "hi"}

    def __init__(self):
        print("Loading Dexter speech recognition...")
        self.model = WhisperModel(
            "base",
            device="cpu",
            compute_type="int8",
        )
        self.detected_language = "en"
        self.language_probability = 0.0
        self.unsupported_language = False
        print("Speech recognition ready!")

    def transcribe(self, audio_path):
        self.unsupported_language = False
        segments, info = self.model.transcribe(
            audio_path,
            beam_size=5,
        )
        text = " ".join(segment.text.strip() for segment in segments).strip()
        self.detected_language = info.language
        self.language_probability = info.language_probability
        print(
            f"Dexter speech language: {info.language} "
            f"(confidence {info.language_probability:.0%})"
        )

        has_bengali_script = any("\u0980" <= char <= "\u09ff" for char in text)
        has_devanagari_script = any("\u0900" <= char <= "\u097f" for char in text)
        language_script_mismatch = (
            (info.language == "bn" and not has_bengali_script)
            or (info.language == "hi" and not has_devanagari_script)
        )
        if (
            info.language not in self.SUPPORTED_LANGUAGES
            or language_script_mismatch
        ):
            self.unsupported_language = True
            return ""
        return text
