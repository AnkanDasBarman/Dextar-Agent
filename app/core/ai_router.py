from app.core.groq_client import GroqClient
from app.core.ollama_client import OllamaClient


class AIRouter:
    COMPLEX_KEYWORDS = (
        "debug",
        "debugging",
        "build an application",
        "develop an application",
        "complex code",
        "optimize this code",
        "analyze",
        "architecture",
        "system design",
        "machine learning model",
        "deep learning",
        "multi-step",
        "advanced reasoning",
    )

    def __init__(self):
        self.local_ai = OllamaClient()
        self.cloud_ai = GroqClient()
        self.history = []

    def select_model(self, message):
        normalized_message = message.lower()
        if any(keyword in normalized_message for keyword in self.COMPLEX_KEYWORDS):
            return "cloud"
        return "local"

    def generate_response(self, message, mode="auto"):
        if mode == "local":
            selected_model = "local"
        elif mode == "cloud":
            selected_model = "cloud"
        elif mode == "auto":
            selected_model = self.select_model(message)
        else:
            raise ValueError("mode must be 'auto', 'local', or 'cloud'")

        print(f"\n[Dexter Router] Selected: {selected_model.upper()} AI")
        if selected_model == "cloud":
            response = self.cloud_ai.generate_response(
                message,
                history=self.history,
            )
        else:
            response = self.local_ai.generate_response(
                message,
                history=self.history,
            )

        if response.startswith(("Error:", "Groq API Error:", "API Error:")):
            return response

        self.history.extend(
            [
                {"role": "user", "content": message},
                {"role": "assistant", "content": response},
            ]
        )
        return response

    def clear_memory(self):
        self.history.clear()
        print("Dexter: Conversation memory cleared.")
