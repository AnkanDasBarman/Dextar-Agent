from unittest.mock import Mock

from app.core.voice_assistant import VoiceAssistant


def create_assistant():
    assistant = VoiceAssistant.__new__(VoiceAssistant)
    assistant.folder_control = Mock()
    assistant.folder_control.folders = {}
    assistant.folder_control.drives = {}
    assistant.computer = Mock()
    assistant.screen = Mock()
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
