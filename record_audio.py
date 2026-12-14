import sounddevice as sd
from scipy.io.wavfile import write


def main():
    device_id = 1
    device = sd.query_devices(device_id)
    sample_rate = int(device["default_samplerate"])

    print(f"Using microphone: {device['name']} (device {device_id})")
    print("Dexter is listening...")
    print("Speak something for 5 seconds!")
    try:
        audio = sd.rec(
            int(5 * sample_rate),
            samplerate=sample_rate,
            channels=1,
            device=device_id,
            dtype="int16",
        )
        sd.wait()
    except sd.PortAudioError as error:
        print(f"Could not record from the selected microphone: {error}")
        print(
            "Check Windows microphone privacy permissions and confirm the "
            "device is not busy in another application."
        )
        return
    write("test_audio.wav", sample_rate, audio)
    print("Recording completed!")
    print("Saved as test_audio.wav")


if __name__ == "__main__":
    main()
