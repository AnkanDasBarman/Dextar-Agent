import base64
import os
from pathlib import Path

import requests
from dotenv import load_dotenv


load_dotenv()


class VisionClient:
    def __init__(self):
        base_url = os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434",
        ).rstrip("/")
        self.api_url = f"{base_url}/api/chat"
        self.model = os.getenv("OLLAMA_VISION_MODEL", "qwen2.5vl:3b")

    def analyze_image(self, image_path, prompt):
        try:
            image_file = Path(image_path)
            if not image_file.is_file():
                return f"Vision error: Image file not found: {image_file}"

            image_data = base64.b64encode(image_file.read_bytes()).decode("utf-8")
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt,
                        "images": [image_data],
                    }
                ],
                "stream": False,
            }
            response = requests.post(
                self.api_url,
                json=payload,
                timeout=240,
            )
            response.raise_for_status()
            result = response.json()
            return result["message"]["content"]
        except requests.exceptions.Timeout:
            return "Vision model took too long to respond."
        except requests.exceptions.ConnectionError:
            return "Cannot connect to Ollama. Is Ollama running?"
        except requests.exceptions.HTTPError as error:
            detail = error.response.text if error.response is not None else str(error)
            return f"Vision API error: {detail}"
        except Exception as error:
            return f"Vision error: {error}"


if __name__ == "__main__":
    from app.tools.screen_control import ScreenControl

    screen = ScreenControl()
    vision = VisionClient()
    print("Dexter Vision Test")
    print("Capturing desktop...")
    screenshot = screen.capture_screen()
    if not screenshot["success"]:
        print(screenshot["message"])
    else:
        print("Screenshot captured!")
        print("Analyzing your screen...")
        answer = vision.analyze_image(
            screenshot["path"],
            "Describe what is visible on this computer screen. "
            "Identify the open applications and any visible text. "
            "Be clear and concise.",
        )
        print("\nDexter says:")
        print(answer)
