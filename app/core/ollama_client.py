import os

import requests
from dotenv import load_dotenv


load_dotenv()


class OllamaClient:
    def __init__(self):
        self.base_url = os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434",
        ).rstrip("/")
        self.model = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

    def generate_response(self, user_message, history=None):
        url = f"{self.base_url}/api/chat"
        messages = [
            {
                "role": "system",
                "content": (
                    "You are Dexter, a helpful personal AI desktop assistant. "
                    "Be friendly, clear and concise. Only use English, Bengali, "
                    "or Hindi. Reply in the language the user used; if unclear, "
                    "default to English. Never use any other language."
                ),
            }
        ]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": user_message})

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
        }

        try:
            response = requests.post(url, json=payload, timeout=180)
            response.raise_for_status()
            result = response.json()
            return result["message"]["content"]
        except requests.exceptions.ConnectionError:
            return "Error: Cannot connect to Ollama."
        except requests.exceptions.Timeout:
            return "Error: The AI response timed out."
        except requests.exceptions.RequestException as error:
            return f"API Error: {error}"
