import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


class GroqClient:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError(
                "GROQ_API_KEY is missing from .env or the environment. "
                "Set it to your replacement Groq key."
            )

        self.client = OpenAI(
            api_key=api_key,
            base_url=os.getenv(
                "GROQ_BASE_URL",
                "https://api.groq.com/openai/v1",
            ),
        )
        self.model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

    def generate_response(self, user_message, history=None):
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

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=1000,
            )
            answer = response.choices[0].message.content
            return answer or "Groq API Error: Groq returned an empty response."
        except Exception as error:
            return f"Groq API Error: {error}"
