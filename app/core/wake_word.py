from math import gcd
from pathlib import Path

import numpy as np
import sounddevice as sd
from openwakeword.model import Model
from scipy.signal import resample_poly


class WakeWordDetector:
    def __init__(self, microphone_device=1):
        print("Loading Dexter wake-word model...")
        model_path = (
            Path(__file__).resolve().parents[2]
            / "models"
            / "hey_dexter.onnx"
        )
        if not model_path.is_file():
            raise FileNotFoundError(f"Wake-word model not found: {model_path}")

        self.model = Model(
            wakeword_models=[str(model_path)],
            inference_framework="onnx",
        )
        self.microphone_device = microphone_device
        self.sample_rate = 16000
        self.chunk_duration = 0.08
        print("Hey Dexter model ready!")

    def listen(self):
        device = sd.query_devices(self.microphone_device, "input")
        capture_rate = int(device["default_samplerate"])
        block_size = int(round(capture_rate * self.chunk_duration))
        print("\nListening for 'Hey Dexter'... Press Ctrl+C to stop.")

        with sd.InputStream(
            device=self.microphone_device,
            channels=1,
            samplerate=capture_rate,
            dtype="int16",
            blocksize=block_size,
        ) as stream:
            while True:
                audio, overflowed = stream.read(block_size)
                if overflowed:
                    print("Audio buffer overflow; continuing to listen.")

                audio = np.asarray(audio).reshape(-1)
                if capture_rate != self.sample_rate:
                    divisor = gcd(capture_rate, self.sample_rate)
                    audio = resample_poly(
                        audio.astype(np.float32),
                        self.sample_rate // divisor,
                        capture_rate // divisor,
                    )
                    audio = np.clip(audio, -32768, 32767).astype(np.int16)

                prediction = self.model.predict(audio.astype(np.int16))
                score = prediction.get("hey_dexter", 0.0)
                if score > 0.5:
                    print(f"\nHey Dexter detected! Score: {score:.2f}")
                    self.model.reset()
                    return True


if __name__ == "__main__":
    detector = WakeWordDetector()
    try:
        detector.listen()
    except KeyboardInterrupt:
        print("\nWake-word detection stopped.")
    except sd.PortAudioError as error:
        print(f"\nCould not open the microphone: {error}")
