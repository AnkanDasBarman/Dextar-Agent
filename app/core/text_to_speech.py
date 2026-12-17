from pathlib import Path

import numpy as np
import sounddevice as sd
from piper_tts import PiperVoice


class TextToSpeech:
    def __init__(self):
        print("Loading Dexter's voice...")
        self.voice_folder = Path(__file__).resolve().parents[2] / "voices"
        model_path = self.voice_folder / "en_US-lessac-medium.onnx"
        if not model_path.is_file():
            raise FileNotFoundError(f"Piper voice model not found: {model_path}")

        self.voices = {"en": PiperVoice.load(str(model_path))}
        print("Dexter's voice is ready!")

    def speak(self, text, language="en"):
        if not text or not text.strip():
            return

        language = language if language in {"en", "bn", "hi"} else "en"
        if language not in self.voices:
            if language == "bn":
                print("Dexter: Bengali voice output is unavailable; see the text response above.")
                return
            hindi_models = sorted(self.voice_folder.glob("hi_IN-*.onnx"))
            if not hindi_models:
                print("Dexter: Hindi voice model is not installed; see the text response above.")
                return
            self.voices["hi"] = PiperVoice.load(str(hindi_models[0]))

        voice = self.voices[language]
        audio_chunks = [
            chunk.audio_int16_array for chunk in voice.synthesize(text)
        ]
        if not audio_chunks:
            return

        audio = np.concatenate(audio_chunks)
        sd.play(audio, samplerate=voice.config.sample_rate)
        sd.wait()
