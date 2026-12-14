from app.core.text_to_speech import TextToSpeech


def main():
    assistant = TextToSpeech()
    print("\nDexter is speaking...")
    assistant.speak(
        "Hello Ankan! I am Dexter, your personal AI assistant. "
        "My voice system is now working."
    )
    print("\nSpeech test completed!")


if __name__ == "__main__":
    main()
