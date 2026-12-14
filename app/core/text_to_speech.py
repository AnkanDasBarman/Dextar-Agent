from pathlib import Path

import numpy as np
import sounddevice as sd
from piper import PiperVoice


class TextToSpeech:
    def __init__(self):
        print("Loading Dexter's voice...")
        model_path = (
            Path(__file__).resolve().parents[2]
            / "voices"
            / "en_US-lessac-medium.onnx"
        )
        if not model_path.is_file():
            raise FileNotFoundError(f"Piper voice model not found: {model_path}")

        self.voice = PiperVoice.load(str(model_path))
        print("Dexter's voice is ready!")

    def speak(self, text):
        if not text or not text.strip():
            return

        audio_chunks = [
            chunk.audio_int16_array for chunk in self.voice.synthesize(text)
        ]
        if not audio_chunks:
            return

        audio = np.concatenate(audio_chunks)
        sd.play(audio, samplerate=self.voice.config.sample_rate)
        sd.wait()
