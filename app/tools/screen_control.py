from datetime import datetime
from pathlib import Path

import pyautogui


class ScreenControl:
    def __init__(self):
        self.project_root = Path(__file__).resolve().parents[2]
        self.screenshot_folder = self.project_root / "screenshots"
        self.screenshot_folder.mkdir(parents=True, exist_ok=True)

    def capture_screen(self):
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"desktop_{timestamp}.png"
            screenshot_path = self.screenshot_folder / filename
            screenshot = pyautogui.screenshot()
            screenshot.save(screenshot_path)
            return {
                "success": True,
                "message": "Screenshot captured successfully.",
                "path": str(screenshot_path),
            }
        except Exception as error:
            return {
                "success": False,
                "message": f"Screenshot error: {error}",
                "path": None,
            }


if __name__ == "__main__":
    screen = ScreenControl()
    print("Dexter Screenshot Test")
    result = screen.capture_screen()
    print(result["message"])
    if result["success"]:
        print("Saved at:", result["path"])
