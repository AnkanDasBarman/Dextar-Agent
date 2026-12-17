from pathlib import Path

from pathlib import Path

from app.tools.screen_control import ScreenControl


class FakeScreenshot:
    def __init__(self, saved_paths):
        self.saved_paths = saved_paths

    def save(self, path):
        self.saved_paths.append(str(path))
        with open(path, "wb") as file:
            file.write(b"fake screenshot")


def test_capture_screen_saves_screenshot(tmp_path, monkeypatch):
    screen = ScreenControl.__new__(ScreenControl)
    screen.screenshot_folder = tmp_path

    saved_paths = []

    monkeypatch.setattr(
        "app.tools.screen_control.pyautogui.screenshot",
        lambda: FakeScreenshot(saved_paths),
    )

    result = screen.capture_screen()

    assert result["success"] is True
    assert result["message"] == "Screenshot captured successfully."
    assert Path(result["path"]).exists()
    assert saved_paths == [result["path"]]


def test_capture_screen_handles_error(tmp_path, monkeypatch):
    screen = ScreenControl.__new__(ScreenControl)
    screen.screenshot_folder = tmp_path

    def raise_error():
        raise RuntimeError("Screenshot unavailable")

    monkeypatch.setattr(
        "app.tools.screen_control.pyautogui.screenshot",
        raise_error,
    )

    result = screen.capture_screen()

    assert result["success"] is False
    assert "Screenshot unavailable" in result["message"]
    assert result["path"] is None
