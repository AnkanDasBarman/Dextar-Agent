from app.core.ai_router import AIRouter


def main():
    print("=" * 45)
    print("          DEXTER AI ASSISTANT")
    print("=" * 45)

    assistant = AIRouter()
    mode = "auto"
    print("\nDexter is ready!")
    print("Current mode: AUTO")
    print("\nCommands:")
    print("/local  - Use local Qwen")
    print("/cloud  - Use Groq")
    print("/auto   - Automatic model selection")
    print("/clear  - Clear conversation memory")
    print("/voice  - Start voice conversation (say 'stop listening' to return)")
    print("exit    - Close Dexter\n")

    while True:
        user_input = input("You: ").strip()
        command = user_input.lower()
        if command == "exit":
            print("\nDexter: Goodbye!")
            break
        if command == "/local":
            mode = "local"
            print("Dexter: Local AI selected.\n")
            continue
        if command == "/cloud":
            mode = "cloud"
            print("Dexter: Cloud AI selected.\n")
            continue
        if command == "/auto":
            mode = "auto"
            print("Dexter: Automatic routing enabled.\n")
            continue
        if command == "/clear":
            assistant.clear_memory()
            continue
        if command == "/voice":
            from app.core.voice_assistant import VoiceAssistant

            voice_assistant = VoiceAssistant(ai_router=assistant)
            voice_assistant.run(mode=mode)
            continue
        if not user_input:
            continue

        print("\nDexter: Thinking...")
        response = assistant.generate_response(user_input, mode)
        print(f"\nDexter: {response}\n")


if __name__ == "__main__":
    main()
