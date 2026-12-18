from unittest.mock import Mock
import pytest

from app.agents.command_understanding import CommandUnderstanding, Intent
from app.core.voice_assistant import VoiceAssistant


def create_assistant():
    assistant = VoiceAssistant.__new__(VoiceAssistant)
    assistant.folder_control = Mock()
    assistant.folder_control.folders = {}
    assistant.folder_control.drives = {}
    assistant.computer = Mock()
    assistant.screen = Mock()
    assistant.vision = Mock()
    assistant.command_understanding = CommandUnderstanding()
    assistant.ai = Mock()
    return assistant


def test_file_search_understands_natural_language():
    assistant = create_assistant()
    assistant.folder_control.search_files.return_value = [
        r"C:\Documents\data engineering cv.pdf"
    ]

    result = assistant.handle_file_command(
        "Can you search for my data engineering cv.pdf file?"
    )

    assistant.folder_control.search_files.assert_called_once_with(
        "data engineering cv.pdf",
        search_location=None,
    )
    assert "1 matching files" in result


def test_open_file_with_exact_filename():
    assistant = create_assistant()
    assistant.folder_control.search_files.return_value = [
        r"C:\Documents\resume.pdf"
    ]
    assistant.folder_control.open_file.return_value = "Opening resume.pdf."

    result = assistant.handle_file_command("Open resume.pdf")

    assistant.folder_control.open_file.assert_called_once_with(
        r"C:\Documents\resume.pdf"
    )
    assert result == "Opening resume.pdf."


def test_folder_command_opens_downloads():
    assistant = create_assistant()
    assistant.folder_control.folders = {"downloads": "Downloads"}
    assistant.folder_control.drives = {}
    assistant.folder_control.open_folder.return_value = "Opening Downloads."

    result = assistant.handle_folder_command("Open Downloads folder")

    assistant.folder_control.open_folder.assert_called_once_with("downloads")
    assert result == "Opening Downloads."


def test_application_command_recognizes_chrome():
    assistant = create_assistant()
    assistant.computer.open_application.return_value = "Opening Chrome."

    result = assistant.handle_application_command("Open Chrome")

    assistant.computer.open_application.assert_called_once_with("chrome")
    assert result == "Opening Chrome."


def test_application_handler_ignores_folder_command():
    assistant = create_assistant()

    result = assistant.handle_application_command("Open Downloads folder")

    assert result is None
    assistant.computer.open_application.assert_not_called()


def test_open_chrome_routes_to_application_handler():
    assistant = create_assistant()
    assistant.folder_control.folders = {}
    assistant.folder_control.drives = {}
    assistant.computer.open_application.return_value = "Opening Chrome."

    file_result = assistant.handle_file_command("Open Chrome")
    folder_result = assistant.handle_folder_command("Open Chrome")
    app_result = assistant.handle_application_command("Open Chrome")

    assert file_result is None
    assert folder_result is None
    assert app_result == "Opening Chrome."
    assistant.computer.open_application.assert_called_once_with("chrome")
    assistant.folder_control.search_files.assert_not_called()


def test_open_c_drive_routes_to_folder_handler():
    assistant = create_assistant()
    assistant.folder_control.folders = {}
    assistant.folder_control.drives = {"c drive": "C:\\"}
    assistant.folder_control.open_folder.return_value = "Opening C drive."

    result = assistant.handle_folder_command("Open C drive")

    assert result == "Opening C drive."
    assistant.folder_control.open_folder.assert_called_once_with("c drive")


def test_normal_question_does_not_trigger_desktop_actions():
    assistant = create_assistant()
    message = "Explain machine learning"

    assert assistant.handle_screen_command(message) is None
    assert assistant.handle_file_command(message) is None
    assert assistant.handle_folder_command(message) is None
    assert assistant.handle_application_command(message) is None
    assistant.computer.open_application.assert_not_called()
    assistant.folder_control.search_files.assert_not_called()
    assistant.folder_control.open_folder.assert_not_called()
    assistant.screen.capture_screen.assert_not_called()


def test_dispatch_search_file_uses_extracted_query_and_drive():
    assistant = create_assistant()
    assistant.folder_control.search_files.return_value = [
        r"D:\Documents\data engineering cv.pdf"
    ]

    result = assistant.dispatch_command(
        "I want you to find my data engineering CV on D drive"
    )

    assistant.folder_control.search_files.assert_called_once_with(
        "data engineering cv",
        search_location="d drive",
    )
    assert "1 matching files" in result


def test_dispatch_open_file_uses_existing_file_handler():
    assistant = create_assistant()
    assistant.folder_control.search_files.return_value = [
        r"C:\Documents\resume.pdf"
    ]
    assistant.folder_control.open_file.return_value = "Opening resume.pdf."

    result = assistant.dispatch_command("Open resume.pdf")

    assert result == "Opening resume.pdf."
    assistant.folder_control.open_file.assert_called_once_with(
        r"C:\Documents\resume.pdf"
    )


def test_dispatch_open_folder_uses_existing_folder_handler():
    assistant = create_assistant()
    assistant.folder_control.folders = {"documents": "Documents"}
    assistant.folder_control.open_folder.return_value = "Opening Documents."

    result = assistant.dispatch_command("Take me to Documents")

    assert result == "Opening Documents."
    assistant.folder_control.open_folder.assert_called_once_with("documents")


def test_dispatch_open_application_uses_existing_application_handler():
    assistant = create_assistant()
    assistant.computer.open_application.return_value = "Opening Google Chrome."

    result = assistant.dispatch_command(
        "Hey Dexter, could you please open Google Chrome for me?"
    )

    assert result == "Opening Google Chrome."
    assistant.computer.open_application.assert_called_once_with("google chrome")


def test_dispatch_application_correction_opens_corrected_application():
    assistant = create_assistant()
    assistant.computer.open_application.return_value = "Opening Notepad."

    result = assistant.dispatch_command("I meant Notepad, not Chrome")

    assert result == "Opening Notepad."
    assistant.computer.open_application.assert_called_once_with("notepad")


def test_dispatch_screen_analysis_uses_existing_vision_handler():
    assistant = create_assistant()
    assistant.screen.capture_screen.return_value = {
        "success": True,
        "path": "fake.png",
        "message": "Screenshot captured.",
    }
    assistant.vision.analyze_image.return_value = "A code editor is open."

    result = assistant.dispatch_command("What's on my screen?")

    assert result == "A code editor is open."
    assistant.screen.capture_screen.assert_called_once_with()
    assistant.vision.analyze_image.assert_called_once()


@pytest.mark.parametrize(
    "command",
    ["Press the Windows key", "Double-click the first file"],
)
def test_dispatch_does_not_execute_unconnected_keyboard_or_mouse_actions(command):
    assistant = create_assistant()

    result = assistant.dispatch_command(command)

    assert "not connected yet" in result
    assistant.computer.open_application.assert_not_called()
    assistant.folder_control.search_files.assert_not_called()
    assistant.folder_control.open_folder.assert_not_called()
    assistant.screen.capture_screen.assert_not_called()


def test_dispatch_general_question_uses_ai_router():
    assistant = create_assistant()
    assistant.ai.generate_response.return_value = "Python decorators wrap functions."

    result = assistant.dispatch_command("Explain Python decorators", mode="local")

    assert result == "Python decorators wrap functions."
    assistant.ai.generate_response.assert_called_once_with(
        "Explain Python decorators",
        "local",
    )


def test_dispatch_routes_application_command():
    assistant = create_assistant()
    assistant.command_understanding = CommandUnderstanding()
    assistant.computer.open_application.return_value = "Opening Chrome."

    result = assistant.dispatch_command("Open Chrome")

    assert result == "Opening Chrome."
    assistant.computer.open_application.assert_called_once_with("chrome")


def test_dispatch_routes_file_search():
    assistant = create_assistant()
    assistant.command_understanding = CommandUnderstanding()
    assistant.folder_control.search_files.return_value = [
        r"D:\Documents\resume.pdf"
    ]

    result = assistant.dispatch_command("Find my resume")

    assert "1 matching files" in result
    assistant.folder_control.search_files.assert_called_once_with(
        "resume",
        search_location=None,
    )


def test_dispatch_routes_folder_command():
    assistant = create_assistant()
    assistant.command_understanding = CommandUnderstanding()
    assistant.folder_control.folders = {"downloads": "Downloads"}
    assistant.folder_control.open_folder.return_value = "Opening Downloads."

    result = assistant.dispatch_command("Open Downloads folder")

    assert result == "Opening Downloads."
    assistant.folder_control.open_folder.assert_called_once_with("downloads")
