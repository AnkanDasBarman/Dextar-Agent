from faster_whisper import WhisperModel


class SpeechToText:
    def __init__(self):
        print("Loading Dexter speech recognition...")
        self.model = WhisperModel(
            "base",
            device="cpu",
            compute_type="int8",
        )
        print("Speech recognition ready!")

    def transcribe(self, audio_path):
        segments, _info = self.model.transcribe(
            audio_path,
            beam_size=5,
        )
        return " ".join(segment.text.strip() for segment in segments)
