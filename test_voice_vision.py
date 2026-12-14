from app.core.voice_assistant import VoiceAssistant


def main():
    assistant = VoiceAssistant()
    response = assistant.handle_screen_command("What is on my screen?")
    print("\nDexter's response:")
    print(response)


if __name__ == "__main__":
    main()
