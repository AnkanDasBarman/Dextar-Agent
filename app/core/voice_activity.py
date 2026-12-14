from collections import deque
from math import gcd
import time

import numpy as np
import sounddevice as sd
import webrtcvad
from scipy.signal import resample_poly


class VoiceActivityDetector:
    def __init__(
        self,
        microphone_device=1,
        sample_rate=16000,
        frame_duration=30,
        silence_duration=1.8,
        max_recording_duration=20,
        aggressiveness=3,
    ):
        if frame_duration not in (10, 20, 30):
            raise ValueError("WebRTC VAD frame_duration must be 10, 20, or 30 ms")
        if sample_rate not in (8000, 16000, 32000, 48000):
            raise ValueError("WebRTC VAD requires 8, 16, 32, or 48 kHz audio")

        self.microphone_device = microphone_device
        self.sample_rate = sample_rate
        self.frame_duration = frame_duration
        self.silence_duration = silence_duration
        self.max_recording_duration = max_recording_duration
        self.frame_size = int(sample_rate * frame_duration / 1000)
        self.vad = webrtcvad.Vad(aggressiveness)

    def listen(self):
        print("\nDexter: Speak now...")
        device = sd.query_devices(self.microphone_device, "input")
        capture_rate = int(device["default_samplerate"])
        capture_frame_size = int(
            round(capture_rate * self.frame_duration / 1000)
        )
        required_speech_frames = 3
        required_silence_frames = int(
            self.silence_duration * 1000 / self.frame_duration
        )
        max_frames = int(
            self.max_recording_duration * 1000 / self.frame_duration
        )
        divisor = gcd(capture_rate, self.sample_rate)
        frames = []
        pre_roll = deque(maxlen=10)
        triggered = False
        speech_frames = 0
        silence_frames = 0

        with sd.InputStream(
            device=self.microphone_device,
            channels=1,
            samplerate=capture_rate,
            dtype="int16",
            blocksize=capture_frame_size,
        ) as stream:
            start_time = time.monotonic()
            processed_frames = 0
            while processed_frames < max_frames:
                if time.monotonic() - start_time >= self.max_recording_duration:
                    break

                audio, overflowed = stream.read(capture_frame_size)
                if overflowed:
                    print("Audio buffer overflow; continuing to listen.")

                frame = np.asarray(audio, dtype=np.int16).reshape(-1)
                if capture_rate != self.sample_rate:
                    frame = resample_poly(
                        frame.astype(np.float32),
                        self.sample_rate // divisor,
                        capture_rate // divisor,
                    )
                    frame = np.clip(frame, -32768, 32767).astype(np.int16)

                if frame.size < self.frame_size:
                    frame = np.pad(frame, (0, self.frame_size - frame.size))
                elif frame.size > self.frame_size:
                    frame = frame[: self.frame_size]

                is_speech = self.vad.is_speech(
                    frame.tobytes(),
                    self.sample_rate,
                )
                processed_frames += 1

                if not triggered:
                    pre_roll.append(frame.copy())
                    if is_speech:
                        speech_frames += 1
                    else:
                        speech_frames = 0

                    if speech_frames >= required_speech_frames:
                        triggered = True
                        frames.extend(pre_roll)
                        pre_roll.clear()
                        print("Dexter: Speech detected!")
                else:
                    frames.append(frame.copy())
                    if is_speech:
                        silence_frames = 0
                    else:
                        silence_frames += 1
                    if silence_frames >= required_silence_frames:
                        break

        if not triggered:
            print("Dexter: No speech detected. Try again.")
            return None

        audio_data = np.concatenate(frames)
        print("Dexter: Finished recording.")
        return audio_data
