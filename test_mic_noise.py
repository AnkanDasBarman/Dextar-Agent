import numpy as np
import sounddevice as sd


DEVICE = 1
SILENCE_DURATION = 10
SPEECH_DURATION = 5


def record_level(duration, sample_rate, label):
    print(f"\n{label} for {duration} seconds...")
    audio = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="int16",
        device=DEVICE,
    )
    sd.wait()
    audio = audio.flatten().astype(np.float32)
    rms = np.sqrt(np.mean(audio**2))
    peak = np.max(np.abs(audio))
    return rms, peak


def main():
    device = sd.query_devices(DEVICE, "input")
    sample_rate = int(device["default_samplerate"])

    print("Microphone noise test")
    print(f"Device: {device['name']} (index {DEVICE})")
    print(f"Capture sample rate: {sample_rate} Hz")
    print("Stay completely SILENT for 10 seconds.")

    noise_rms, noise_peak = record_level(
        SILENCE_DURATION,
        sample_rate,
        "Stay silent",
    )
    print("\n--- Microphone Results ---")
    print(f"RMS noise level: {noise_rms:.2f}")
    print(f"Peak noise level: {noise_peak:.2f}")

    print("\nNow speak normally for 5 seconds.")
    speech_rms, speech_peak = record_level(
        SPEECH_DURATION,
        sample_rate,
        "Speak normally",
    )
    print("\n--- Speech Results ---")
    print(f"RMS speech level: {speech_rms:.2f}")
    print(f"Peak speech level: {speech_peak:.2f}")


if __name__ == "__main__":
    main()
