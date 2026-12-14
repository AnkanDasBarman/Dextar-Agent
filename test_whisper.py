from app.core.speech_to_text import SpeechToText


def main():
    assistant = SpeechToText()
    print("\nTranscribing your recording...")
    text = assistant.transcribe("test_audio.wav")
    print("\nDexter understood:")
    print(text)


if __name__ == "__main__":
    main()
