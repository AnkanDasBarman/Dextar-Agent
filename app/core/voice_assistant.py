import tempfile
import re
from pathlib import Path

import sounddevice as sd
from scipy.io import wavfile

from app.agents.command_understanding import CommandUnderstanding
from app.core.ai_router import AIRouter
from app.core.speech_to_text import SpeechToText
from app.core.text_to_speech import TextToSpeech
from app.core.voice_activity import VoiceActivityDetector
from app.core.vision_client import VisionClient
from app.core.wake_word import WakeWordDetector
from app.tools.application_control import ApplicationControl
from app.tools.folder_control import FolderControl
from app.tools.screen_control import ScreenControl


class VoiceAssistant:
    def __init__(self, ai_router=None, microphone_device=1):
        print("\nInitializing Dexter Voice Assistant...")
        self.speech_to_text = SpeechToText()
        self.text_to_speech = TextToSpeech()
        self.ai = ai_router or AIRouter()
        self.wake_word = WakeWordDetector(
            microphone_device=microphone_device,
        )
        self.vad = VoiceActivityDetector(
            microphone_device=microphone_device,
        )
        self.screen = ScreenControl()
        self.vision = VisionClient()
        self.computer = ApplicationControl()
        self.folder_control = FolderControl()
        self.command_understanding = CommandUnderstanding()
        self.sample_rate = 16000
        self.microphone_device = microphone_device
        print("\nDexter Voice Assistant is ready!")

    def listen(self):
        audio = self.vad.listen()
        if audio is None:
            self.speech_to_text.unsupported_language = False
            return ""

        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(
                suffix=".wav",
                delete=False,
            ) as file:
                temp_path = Path(file.name)
            wavfile.write(
                temp_path,
                self.sample_rate,
                audio,
            )
            return self.speech_to_text.transcribe(str(temp_path)).strip()
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

    def handle_screen_command(self, user_message):
        normalized_message = " ".join(user_message.lower().split())
        screen_commands = [
            "what is on my screen",
            "what's on my screen",
            "what is on the screen",
            "what's on the screen",
            "what is the error shown on my screen",
            "what is the error on my screen",
            "what error is shown on my screen",
            "what is displayed on my screen",
            "explain the error on my screen",
            "can you tell me what is on my screen",
            "what can you see on my screen",
            "describe my screen",
            "describe the screen",
            "read my screen",
            "read the error",
            "read the error message",
            "explain the code on my screen",
            "what am i looking at",
            "what is open on my screen",
        ]
        if not any(command in normalized_message for command in screen_commands):
            return None

        screenshot = self.screen.capture_screen()
        if not screenshot["success"]:
            return screenshot["message"]

        prompt = (
            "You are Dexter, a desktop AI assistant. "
            f"The user asks: {user_message}. "
            "Reply only in English, Bengali, or Hindi, using the user's language; "
            "default to English if unclear. "
            "Analyze the screenshot carefully. "
            "Focus on the active application and its main content. "
            "Do not list every browser tab or repeated item. "
            "Do not invent unreadable text. "
            "Keep your answer concise, around 3 to 6 sentences."
        )
        answer = self.vision.analyze_image(
            screenshot["path"],
            prompt,
        )
        return answer

    def handle_file_command(self, user_message):
        message = user_message.lower().strip().rstrip(".,!?")
        incomplete_drive_reference = re.fullmatch(
            r"(?:the )?file in (?:the )?([a-z])(?:[- ]+)(?:drive|drip)",
            message,
        )
        if incomplete_drive_reference:
            drive_letter = incomplete_drive_reference.group(1).upper()
            return f"Which filename should I search for on the {drive_letter} drive?"

        search_prefixes = [
            "search my computer for ",
            "find a file named ",
            "find the file ",
            "can you search for ",
            "please search for ",
            "can you locate ",
            "can you find ",
            "please find ",
            "search for ",
            "look for ",
            "locate ",
            "find ",
            "search ",
        ]
        open_prefixes = [
            "open file ",
            "open the file ",
            "open my file ",
            "open my ",
            "open the document ",
            "open document ",
        ]

        is_search = any(message.startswith(prefix) for prefix in search_prefixes)
        is_open = any(message.startswith(prefix) for prefix in open_prefixes)
        query = message

        if is_search:
            for prefix in search_prefixes:
                if query.startswith(prefix):
                    query = query[len(prefix):]
                    break
        elif is_open:
            for prefix in open_prefixes:
                if query.startswith(prefix):
                    query = query[len(prefix):]
                    break
        elif message.startswith(("can you open ", "please open ")):
            prefix = "can you open " if message.startswith("can you open ") else "please open "
            query = message[len(prefix):]
            if not self._looks_like_file_request(query):
                return None
            is_open = True
        elif message.startswith("open "):
            # Treat an explicit file extension as a file request, leaving
            # application commands such as "open Chrome" for the app handler.
            query = message[len("open "):]
            if not self._looks_like_file_request(query):
                return None
            is_open = True
        else:
            return None

        query = query.strip()
        search_location = None
        drive_match = re.search(
            r"\s+(?:in|on)\s+(?:the\s+)?([a-z])(?:[-\s]+)(?:drive|drip)$",
            query,
        )
        if drive_match:
            search_location = f"{drive_match.group(1)} drive"
            query = query[:drive_match.start()].strip()

        removable_prefixes = (
            "my ", "the ", "a ", "an ", "file ", "document ", "named "
        )
        changed = True
        while query and changed:
            changed = False
            for prefix in removable_prefixes:
                if query.startswith(prefix):
                    query = query[len(prefix):].strip()
                    changed = True
                    break

        removable_suffixes = (
            " files",
            " file",
            " documents",
            " document",
            " please",
        )
        changed = True
        while query and changed:
            changed = False
            for suffix in removable_suffixes:
                if query.endswith(suffix):
                    query = query[:-len(suffix)].strip()
                    changed = True
                    break

        query = " ".join(
            "sem" if word == "semester" else word
            for word in query.split()
        )

        if not query:
            return "Please tell me the filename you want me to find."

        results = self.folder_control.search_files(
            query,
            search_location=search_location,
        )
        if not results:
            return f"I couldn't find any files matching {query}."

        if is_search:
            print("\nDexter found these files:")
            for index, path in enumerate(results[:10], 1):
                print(f"{index}. {path}")
            return (
                f"I found {len(results)} matching files. "
                "I have displayed the results on your screen."
            )

        if is_open and len(results) == 1:
            return self.folder_control.open_file(results[0])

        print("\nMultiple matching files found:")
        for index, path in enumerate(results[:10], 1):
            print(f"{index}. {path}")
        return (
            f"I found {len(results)} matching files. "
            "Please provide more details so I can identify the correct file."
        )

    @staticmethod
    def _looks_like_file_request(query):
        query = query.casefold().strip()
        file_markers = ("my ", " file", " document", "resume", " cv", " pdf")
        if any(marker in query for marker in file_markers):
            return True
        return bool(re.search(r"\.[a-z0-9]{1,8}(?:\b|$)", query))

    def handle_folder_command(self, user_message):
        message = user_message.casefold().strip().rstrip(".,!?")
        prefixes = (
            "can you open the folder ",
            "please open the folder ",
            "open the folder ",
            "open folder ",
            "can you open ",
            "please open ",
            "go to ",
            "open ",
        )
        prefix = next((item for item in prefixes if message.startswith(item)), None)
        if prefix is None:
            return None

        query = message[len(prefix):].strip()
        explicit_folder = "folder " in prefix
        query = query.removesuffix(" please").strip()
        query = query.removesuffix(" folder").removesuffix(" directory").strip()

        drive_alias = re.fullmatch(r"([a-z])[- ]+(?:drive|drip)", query)
        if drive_alias:
            query = f"{drive_alias.group(1)} drive"

        folder_key = query.casefold()
        is_known_folder = (
            folder_key in self.folder_control.folders
            or folder_key in self.folder_control.drives
        )
        is_absolute_path = Path(query).expanduser().is_absolute()
        if not (explicit_folder or is_known_folder or is_absolute_path):
            return None

        return self.folder_control.open_folder(query)

    def handle_application_command(self, user_message):
        message = user_message.lower().strip().rstrip(".,!?")
        changed = True
        while changed:
            changed = False
            for prefix in ("any ", "and ", "can you ", "please "):
                if message.startswith(prefix):
                    message = message[len(prefix):].strip()
                    changed = True
                    break

        if message.startswith(("open folder ", "open the folder ")) or message.endswith(
            (" folder", " directory")
        ):
            return None

        for command in ("open ", "launch ", "start ", "run "):
            if message.startswith(command):
                target = message[len(command):].strip().removesuffix(" please")
                if (
                    target in self.folder_control.folders
                    or target in self.folder_control.drives
                ):
                    return None
                break

        if message.startswith(("i mean ", "i meant ")):
            prefix = "i mean " if message.startswith("i mean ") else "i meant "
            app_name = message[len(prefix):].strip()
            app_name = app_name.removesuffix(" application").removesuffix(" app")
            return self.computer.open_application(app_name.strip())

        for conversational_prefix in ("can you ", "please "):
            if message.startswith(conversational_prefix):
                message = message[len(conversational_prefix):].strip()
                break

        # Check whether the user wants to list applications.
        list_commands = [
            "list applications",
            "show applications",
            "show my applications",
            "what applications are installed",
            "what apps are installed",
            "what applications can you open",
            "which applications can you open",
        ]
        if any(command in message for command in list_commands):
            applications = self.computer.discover_applications()
            if not applications:
                return "I couldn't find any applications."
            total = len(applications)
            app_names = applications[:15]
            response = (
                f"I found {total} applications on your computer. "
                "Here are some of them: "
                + ", ".join(app_names)
            )
            if total > 15:
                response += f", and {total - 15} more."
            return response

        # Check whether the user wants to open an application.
        command_words = ["open ", "launch ", "start ", "run "]
        for command in command_words:
            if message.startswith(command):
                app_name = message[len(command):].strip()
                suffixes = (" application", " app", " program", " please")
                changed = True
                while changed:
                    changed = False
                    for suffix in suffixes:
                        if app_name.endswith(suffix):
                            app_name = app_name[:-len(suffix)].strip()
                            changed = True
                            break
                if app_name == "vs code":
                    app_name = "vscode"
                return self.computer.open_application(app_name)
        return None

    def dispatch_command(self, user_message, mode="auto"):
        """Classify a command and route it to the appropriate handler."""
        result = self.command_understanding.classify(user_message)
        intent = result.intent.value
        target = result.target

        response = None
        if intent == "SCREEN_ANALYSIS":
            response = self.handle_screen_command(user_message)
        elif intent == "SEARCH_FILE":
            command = f"search for {target}"
            location = result.parameters.get("search_location")
            if location:
                command += f" in {location}"
            response = self.handle_file_command(command)
        elif intent == "OPEN_FILE":
            response = self.handle_file_command(f"open file {target}")
        elif intent == "OPEN_FOLDER":
            response = self.handle_folder_command(f"open folder {target}")
        elif intent == "OPEN_APPLICATION":
            response = self.handle_application_command(f"open {target}")
        elif intent == "APPLICATION_CORRECTION":
            response = self.handle_application_command(f"i meant {target}")
        elif intent in {"KEYBOARD_ACTION", "MOUSE_ACTION"}:
            return (
                f"I recognized your {intent.lower().replace('_', ' ')} "
                "command, but that control is not connected yet."
            )

        if response is not None:
            return response
        return self.ai.generate_response(user_message, mode)

    def run(self, mode="auto"):
        print("Voice assistant active. Say 'Hey Dexter' to start speaking.")
        print("Try: 'What is on my screen?' or 'Explain the code on my screen.'")
        print("Say 'stop listening' to return to text mode.")
        try:
            while True:
                self.wake_word.listen()
                user_message = self.listen()
                if not user_message:
                    if self.speech_to_text.unsupported_language:
                        print(
                            "Dexter: I can understand English, Bengali, or Hindi. "
                            "Please say that again in one of those languages."
                        )
                    else:
                        print("Dexter: I didn't catch that. Say 'Hey Dexter' to try again.")
                    continue

                print(f"\nYou (voice): {user_message}")
                if user_message.lower() in {
                    "stop listening",
                    "exit voice mode",
                    "quit voice mode",
                }:
                    print("Dexter: Returning to text mode.\n")
                    return

                response = self.dispatch_command(user_message, mode)
                print(f"\nDexter: {response}\n")
                self.text_to_speech.speak(
                    response,
                    language=self.speech_to_text.detected_language,
                )
        except KeyboardInterrupt:
            print("\nDexter: Returning to text mode.\n")
        except sd.PortAudioError as error:
            print(f"Dexter: Microphone recording failed: {error}")
            print("Check microphone permissions and the selected input device.\n")


if __name__ == "__main__":
    assistant = VoiceAssistant()
    assistant.run()
