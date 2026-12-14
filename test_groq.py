from app.core.groq_client import GroqClient


def main():
    print("Connecting to Groq...")
    assistant = GroqClient()
    print("Model:", assistant.model)
    response = assistant.generate_response(
        "Hello Dexter! Introduce yourself in simple English."
    )
    print("\nDexter (Groq):")
    print(response)


if __name__ == "__main__":
    main()
