from pathlib import Path

import pytest

from app.tools.application_control import ApplicationControl


@pytest.fixture
def control():
    computer = ApplicationControl.__new__(ApplicationControl)
    computer.applications = {
        "Google Chrome": Path("chrome.lnk"),
        "Visual Studio Code": Path("vscode.lnk"),
        "VLC Media Player": Path("vlc.lnk"),
        "Microsoft Teams": Path("teams.lnk"),
        "Steam": Path("steam.lnk"),
    }
    computer.application_ids = {}
    return computer


def test_normalize_removes_spaces_and_symbols():
    assert ApplicationControl._normalize("Visual Studio Code") == "visualstudiocode"


def test_find_application_matches_exact_name(control):
    result = control._find_application("Google Chrome")

    assert result == "Google Chrome"


def test_find_application_matches_vscode_alias(control):
    result = control._find_application("vscode")

    assert result == "Visual Studio Code"


def test_find_application_matches_vlc_alias(control):
    result = control._find_application("blcmediaplayer")

    assert result == "VLC Media Player"


def test_find_application_matches_partial_name(control):
    result = control._find_application("Chrome")

    assert result == "Google Chrome"


def test_find_application_rejects_ambiguous_partial_name(control):
    control.applications["Chrome Remote Desktop"] = Path("remote.lnk")

    result = control._find_application("Chrome")

    assert result is None


def test_open_application_calls_windows_launcher(control, monkeypatch):
    opened_paths = []

    monkeypatch.setattr(
        "app.tools.application_control.os.startfile",
        lambda path: opened_paths.append(path),
        raising=False,
    )

    result = control.open_application("Google Chrome")

    assert result == "Opening Google Chrome."
    assert opened_paths == ["chrome.lnk"]


def test_open_application_suggests_similar_name(control):
    result = control.open_application("Gooogle Chrome")

    assert "Did you mean Google Chrome?" in result


def test_open_application_handles_unknown_name(control):
    result = control.open_application("Unknown Application")

    assert "I couldn't find Unknown Application." in result
