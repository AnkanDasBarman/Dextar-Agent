import pytest

from app.agents.command_understanding import CommandUnderstanding, Intent


@pytest.fixture
def understanding():
    return CommandUnderstanding()


@pytest.mark.parametrize(
    ("message", "intent", "target"),
    [
        ("Can you open Chrome?", Intent.OPEN_APPLICATION, "chrome"),
        ("Open Downloads", Intent.OPEN_FOLDER, "downloads"),
        ("Find my resume", Intent.SEARCH_FILE, "resume"),
        ("Open resume.pdf", Intent.OPEN_FILE, "resume.pdf"),
        ("What's on my screen?", Intent.SCREEN_ANALYSIS, "what's on my screen"),
        ("Type Hello Dexter", Intent.KEYBOARD_ACTION, "Hello Dexter"),
        ("Click the search bar", Intent.MOUSE_ACTION, "search bar"),
        ("Explain machine learning", Intent.GENERAL_QUESTION, "explain machine learning"),
    ],
)
def test_classifies_supported_intents(understanding, message, intent, target):
    result = understanding.classify(message)

    assert result.intent is intent
    assert result.target == target


def test_file_search_extracts_drive_location(understanding):
    result = understanding.classify(
        "Can you search for my data engineering cv.pdf file in C drive?"
    )

    assert result.intent is Intent.SEARCH_FILE
    assert result.target == "data engineering cv.pdf"
    assert result.parameters == {"search_location": "c drive"}


def test_explicit_custom_folder_is_classified(understanding):
    result = understanding.classify("Open folder Project Archive")

    assert result.intent is Intent.OPEN_FOLDER
    assert result.target == "project archive"


def test_press_key_is_a_keyboard_action(understanding):
    result = understanding.classify("Please press ENTER")

    assert result.intent is Intent.KEYBOARD_ACTION
    assert result.target == "enter"
    assert result.parameters == {"action": "press"}


def test_empty_or_unclear_command_is_unknown(understanding):
    assert understanding.classify("   ").intent is Intent.UNKNOWN
    assert understanding.classify("Do the thing").intent is Intent.UNKNOWN


def test_command_understanding_tutorial_cases():
    classifier = CommandUnderstanding()
    test_cases = [
        ("Open Chrome", "OPEN_APPLICATION"),
        ("Open Downloads folder", "OPEN_FOLDER"),
        ("Find my resume", "SEARCH_FILE"),
        ("Open resume.pdf", "OPEN_FILE"),
        ("What's on my screen?", "SCREEN_ANALYSIS"),
        ("Explain machine learning", "GENERAL_QUESTION"),
    ]

    for command, expected_intent in test_cases:
        result = classifier.understand(command)
        assert result["intent"] == expected_intent, command


def test_understands_implied_file_search(understanding):
    result = understanding.classify(
        "I need my resume from the D drive"
    )

    assert result.intent is Intent.SEARCH_FILE
    assert result.target == "resume"
    assert result.parameters == {"search_location": "d drive"}


def test_understands_natural_folder_command(understanding):
    result = understanding.classify(
        "Bring up the Downloads directory"
    )

    assert result.intent is Intent.OPEN_FOLDER
    assert result.target == "downloads"


def test_understands_application_correction(understanding):
    result = understanding.classify(
        "I meant VLC, not Steam"
    )

    assert result.intent.value == "APPLICATION_CORRECTION"
    assert result.target == "vlc"
    assert result.parameters == {"rejected_target": "steam"}


def test_removes_unnecessary_article_from_mouse_target(understanding):
    result = understanding.classify("Click on the search bar")

    assert result.intent is Intent.MOUSE_ACTION
    assert result.target == "search bar"
    assert result.parameters == {"action": "click"}


def test_handles_wake_word_and_nested_polite_prefixes(understanding):
    result = understanding.classify(
        "Hey Dexter, could you please open Google Chrome for me?"
    )

    assert result.intent is Intent.OPEN_APPLICATION
    assert result.target == "google chrome"


def test_understands_conversational_file_search(understanding):
    result = understanding.classify(
        "I want you to find my data engineering CV on D drive"
    )

    assert result.intent is Intent.SEARCH_FILE
    assert result.target == "data engineering cv"
    assert result.parameters == {"search_location": "d drive"}


def test_recognizes_screen_error_questions(understanding):
    result = understanding.classify(
        "What is the error shown on my screen?"
    )

    assert result.intent is Intent.SCREEN_ANALYSIS


def test_cleans_keyboard_key_target(understanding):
    result = understanding.classify("Press the Windows key")

    assert result.intent is Intent.KEYBOARD_ACTION
    assert result.target == "windows key"
    assert result.parameters == {"action": "press"}


def test_understands_hyphenated_double_click(understanding):
    result = understanding.classify("Double-click the first file")

    assert result.intent is Intent.MOUSE_ACTION
    assert result.target == "first file"
    assert result.parameters == {"action": "double_click"}
