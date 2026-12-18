"""Rule-based classification of desktop commands without executing them."""

from dataclasses import dataclass, field
from enum import Enum
import re


class Intent(str, Enum):
    OPEN_APPLICATION = "OPEN_APPLICATION"
    SEARCH_FILE = "SEARCH_FILE"
    OPEN_FILE = "OPEN_FILE"
    OPEN_FOLDER = "OPEN_FOLDER"
    SCREEN_ANALYSIS = "SCREEN_ANALYSIS"
    KEYBOARD_ACTION = "KEYBOARD_ACTION"
    MOUSE_ACTION = "MOUSE_ACTION"
    APPLICATION_CORRECTION = "APPLICATION_CORRECTION"
    GENERAL_QUESTION = "GENERAL_QUESTION"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class CommandResult:
    """Structured interpretation of a command; it does not perform actions."""

    intent: Intent
    target: str | None = None
    parameters: dict = field(default_factory=dict)


class CommandUnderstanding:
    """Classify clear commands with rules; leave execution to other modules."""

    FOLDERS = {
        "desktop",
        "documents",
        "downloads",
        "pictures",
        "music",
        "videos",
    }
    SCREEN_PHRASES = (
        "what is on my screen",
        "what's on my screen",
        "what is on the screen",
        "what's on the screen",
        "what can you see on my screen",
        "what is the error shown on my screen",
        "what is the error on my screen",
        "what error is shown on my screen",
        "what is displayed on my screen",
        "explain the error on my screen",
        "describe my screen",
        "describe the screen",
        "read my screen",
        "read the error",
        "explain the code on my screen",
        "what am i looking at",
    )
    SEARCH_PREFIXES = (
        "search my computer for ",
        "find a file named ",
        "find the file ",
        "can you search for ",
        "please search for ",
        "search for ",
        "look for ",
        "locate ",
        "find ",
        "search ",
    )
    OPEN_FILE_PREFIXES = (
        "open the file ",
        "open my file ",
        "open file ",
        "open the document ",
        "open document ",
    )
    OPEN_PREFIXES = ("open ", "launch ", "start ", "run ")
    FILE_WORDS = ("file", "document", "resume", "cv", "pdf")
    FILLER_PREFIXES = (
        "hey dexter ",
        "can you ",
        "could you ",
        "would you ",
        "please ",
        "i want you to ",
        "i want to ",
    )

    def classify(self, user_message):
        """Return a CommandResult for the message without calling any tools."""
        source_message = self._prepare_source(user_message)
        message = source_message.casefold()
        if not message:
            return CommandResult(Intent.UNKNOWN)

        correction = re.match(
            r"^(?:i mean|i meant)\s+(.+?),?\s+not\s+(.+)$",
            message,
        )
        if correction:
            return CommandResult(
                Intent.APPLICATION_CORRECTION,
                target=correction.group(1).strip().rstrip(","),
                parameters={
                    "rejected_target": correction.group(2).strip(),
                },
            )

        source_message = self._remove_fillers(source_message)
        message = source_message.casefold()

        if any(phrase in message for phrase in self.SCREEN_PHRASES):
            return CommandResult(Intent.SCREEN_ANALYSIS, target=message)

        keyboard_result = self._classify_keyboard(message, source_message)
        if keyboard_result is not None:
            return keyboard_result

        mouse_result = self._classify_mouse(message)
        if mouse_result is not None:
            return mouse_result

        file_result = self._classify_file(message)
        if file_result is not None:
            return file_result

        folder_result = self._classify_folder(message)
        if folder_result is not None:
            return folder_result

        application_result = self._classify_application(message)
        if application_result is not None:
            return application_result

        if self._looks_like_question(message):
            return CommandResult(Intent.GENERAL_QUESTION, target=message)

        return CommandResult(Intent.UNKNOWN, target=message)

    def understand(self, user_message):
        """Return the classifier result as a plain dictionary."""
        result = self.classify(user_message)
        return {
            "intent": result.intent.value,
            "target": result.target,
        }

    @staticmethod
    def _prepare_source(message):
        if not isinstance(message, str):
            return ""
        message = re.sub(r"\s+", " ", message.strip())
        message = re.sub(
            r"^hey dexter[\s,;:.-]*",
            "",
            message,
            flags=re.IGNORECASE,
        )
        return message.rstrip(".,!?;:")

    @classmethod
    def _remove_fillers(cls, message):
        changed = True
        while changed:
            changed = False
            for prefix in cls.FILLER_PREFIXES:
                if message.casefold().startswith(prefix):
                    message = message[len(prefix):].strip()
                    changed = True
                    break
        return message

    @staticmethod
    def _clean_target(target):
        target = target.strip().rstrip(".,!?;:")
        for suffix in (" please", " for me"):
            if target.endswith(suffix):
                target = target[:-len(suffix)].strip()
        return target

    @classmethod
    def _classify_keyboard(cls, message, source_message):
        if message.startswith("type "):
            target = cls._clean_target(source_message[len("type "):])
            if target:
                return CommandResult(
                    Intent.KEYBOARD_ACTION,
                    target=target,
                    parameters={"action": "type"},
                )
        if message.startswith("press "):
            target = cls._clean_target(source_message[len("press "):]).casefold()
            if target.startswith("the "):
                target = target[4:].strip()
            if target:
                return CommandResult(
                    Intent.KEYBOARD_ACTION,
                    target=target,
                    parameters={"action": "press"},
                )
        return None

    @classmethod
    def _classify_mouse(cls, message):
        actions = (
            ("double click ", "double_click"),
            ("double-click ", "double_click"),
            ("right click ", "right_click"),
            ("right-click ", "right_click"),
            ("click ", "click"),
            ("scroll up", "scroll_up"),
            ("scroll down", "scroll_down"),
            ("move mouse", "move"),
        )
        for prefix, action in actions:
            if message == prefix.strip() or message.startswith(prefix):
                target = cls._clean_target(message[len(prefix):])
                for filler in ("on the ", "on ", "the "):
                    if target.startswith(filler):
                        target = target[len(filler):].strip()
                        break
                return CommandResult(
                    Intent.MOUSE_ACTION,
                    target=target or None,
                    parameters={"action": action},
                )
        return None

    @classmethod
    def _classify_file(cls, message):
        conversational_search = re.match(
            r"^(?:i want you to find|i need you to find|"
            r"can you find|please find)\s+(.+?)\s+"
            r"(?:from|in|on)\s+(?:the )?([a-z])[- ]+drive$",
            message,
        )
        if conversational_search:
            query = cls._clean_file_query(conversational_search.group(1))
            drive = f"{conversational_search.group(2)} drive"
            if query and cls._looks_like_file(query):
                return CommandResult(
                    Intent.SEARCH_FILE,
                    target=query,
                    parameters={"search_location": drive},
                )

        implied_search = re.match(
            r"^(?:i need|i want|show me|get me)\s+"
            r"(?:my |the |a |an )?"
            r"(.+?)\s+from\s+(?:the )?([a-z])[- ]+drive$",
            message,
        )
        if implied_search:
            query = cls._clean_file_query(implied_search.group(1))
            drive = f"{implied_search.group(2)} drive"
            if query and cls._looks_like_file(query):
                return CommandResult(
                    Intent.SEARCH_FILE,
                    target=query,
                    parameters={"search_location": drive},
                )

        for prefix in cls.SEARCH_PREFIXES:
            if message.startswith(prefix):
                query = cls._clean_target(message[len(prefix):])
                query, location = cls._extract_drive_location(query)
                query = cls._clean_file_query(query)
                if query:
                    return CommandResult(
                        Intent.SEARCH_FILE,
                        target=query,
                        parameters={"search_location": location},
                    )
                return CommandResult(Intent.UNKNOWN, target=message)

        for prefix in cls.OPEN_FILE_PREFIXES:
            if message.startswith(prefix):
                target = cls._clean_file_query(message[len(prefix):])
                if target:
                    return CommandResult(Intent.OPEN_FILE, target=target)
                return CommandResult(Intent.UNKNOWN, target=message)

        for prefix in cls.OPEN_PREFIXES:
            if not message.startswith(prefix):
                continue
            target = cls._clean_target(message[len(prefix):])
            if cls._looks_like_file(target):
                target = cls._clean_file_query(target)
                return CommandResult(Intent.OPEN_FILE, target=target or None)
        return None

    @classmethod
    def _classify_folder(cls, message):
        prefixes = (
            "open the folder ",
            "open folder ",
            "bring up ",
            "navigate to ",
            "take me to ",
            "go to ",
            "open ",
        )
        for prefix in prefixes:
            if not message.startswith(prefix):
                continue
            target = cls._clean_target(message[len(prefix):])
            explicit_folder = prefix in {"open the folder ", "open folder "}
            if target.startswith(("the ", "my ")):
                target = target.split(" ", 1)[1].strip()
            if target.endswith(" folder"):
                target = target[:-len(" folder")].strip()
                explicit_folder = True
            elif target.endswith(" directory"):
                target = target[:-len(" directory")].strip()
                explicit_folder = True

            drive = re.fullmatch(r"([a-z])[- ]+drive", target)
            if drive:
                target = f"{drive.group(1)} drive"
            is_absolute_path = bool(re.match(r"^[a-z]:[\\/]", target)) or target.startswith("\\\\")
            if (
                explicit_folder
                or target in cls.FOLDERS
                or re.fullmatch(r"[a-z] drive", target)
                or is_absolute_path
            ):
                return CommandResult(Intent.OPEN_FOLDER, target=target)
        return None

    @classmethod
    def _classify_application(cls, message):
        for prefix in cls.OPEN_PREFIXES:
            if message.startswith(prefix):
                target = cls._clean_target(message[len(prefix):])
                if target:
                    return CommandResult(Intent.OPEN_APPLICATION, target=target)
        return None

    @staticmethod
    def _extract_drive_location(query):
        match = re.search(r"\s+(?:in|on)\s+(?:the\s+)?([a-z])[- ]+drive$", query)
        if not match:
            return query, None
        drive = f"{match.group(1)} drive"
        return query[:match.start()].strip(), drive

    @classmethod
    def _clean_file_query(cls, query):
        query = cls._clean_target(query)
        for prefix in ("my ", "the ", "a ", "an ", "file ", "document ", "named "):
            if query.startswith(prefix):
                query = query[len(prefix):].strip()
        for suffix in (" files", " file", " documents", " document"):
            if query.endswith(suffix):
                query = query[:-len(suffix)].strip()
        return query

    @classmethod
    def _looks_like_file(cls, target):
        if re.search(r"\.[a-z0-9]{1,8}$", target):
            return True
        words = set(re.findall(r"[a-z0-9]+", target))
        return bool(words.intersection(cls.FILE_WORDS))

    @staticmethod
    def _looks_like_question(message):
        question_starts = (
            "what ", "what's ", "why ", "how ", "when ", "where ", "who ",
            "which ", "explain ", "tell me ", "describe ", "define ",
        )
        return message.startswith(question_starts)
