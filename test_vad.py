from app.core.voice_activity import VoiceActivityDetector


def main():
    vad = VoiceActivityDetector(microphone_device=1)
    print("Test: Speak 3 seconds, pause 1 second,")
    print("then speak another 5 seconds.")
    audio = vad.listen()
    if audio is not None:
        duration = len(audio) / 16000
        print(f"\nCaptured duration: {duration:.2f} seconds")
    else:
        print("\nNo speech was captured.")


if __name__ == "__main__":
    main()
