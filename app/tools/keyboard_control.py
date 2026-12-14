import time

import pyautogui


class KeyboardControl:
    def __init__(self):
        pyautogui.PAUSE = 0.2
        pyautogui.FAILSAFE = True
        self.allowed_keys = {
            "enter",
            "esc",
            "tab",
            "space",
            "backspace",
            "delete",
            "up",
            "down",
            "left",
            "right",
            "home",
            "end",
        }
        self.allowed_shortcuts = {
            "ctrl+c": ["ctrl", "c"],
            "ctrl+v": ["ctrl", "v"],
            "ctrl+x": ["ctrl", "x"],
            "ctrl+a": ["ctrl", "a"],
            "ctrl+z": ["ctrl", "z"],
            "ctrl+s": ["ctrl", "s"],
            "alt+tab": ["alt", "tab"],
        }

    def wait_for_target(self):
        print("\nSwitch to Notepad now!")
        print("Dexter will execute in 3 seconds...")
        time.sleep(3)

    def type_text(self, text):
        try:
            self.wait_for_target()
            pyautogui.write(str(text), interval=0.03)
            return "Text typed successfully."
        except Exception as error:
            return f"Keyboard error: {error}"

    def press_key(self, key):
        key = key.lower().strip()
        if key not in self.allowed_keys:
            return f"Key '{key}' is not allowed."
        try:
            self.wait_for_target()
            pyautogui.press(key)
            return f"Pressed {key}."
        except Exception as error:
            return f"Keyboard error: {error}"

    def press_shortcut(self, shortcut):
        shortcut = shortcut.lower().replace(" ", "")
        if shortcut not in self.allowed_shortcuts:
            return f"Shortcut '{shortcut}' is not allowed."
        try:
            self.wait_for_target()
            keys = self.allowed_shortcuts[shortcut]
            pyautogui.hotkey(*keys)
            return f"Executed {shortcut}."
        except Exception as error:
            return f"Keyboard error: {error}"


if __name__ == "__main__":
    keyboard = KeyboardControl()
    print("Dexter Keyboard Control Test")
    print("Open Notepad before testing.")
    print("Commands: type, key, shortcut, exit")
    while True:
        command = input("\nEnter command: ").lower().strip()
        if command == "exit":
            break
        if command == "type":
            text = input("Enter text to type: ")
            print(keyboard.type_text(text))
        elif command == "key":
            key = input("Enter key name: ")
            print(keyboard.press_key(key))
        elif command == "shortcut":
            shortcut = input("Enter shortcut: ")
            print(keyboard.press_shortcut(shortcut))
        else:
            print("Unknown command.")
