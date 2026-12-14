
import pyautogui


class MouseControl:

    def __init__(self):
        pyautogui.PAUSE = 0.2
        pyautogui.FAILSAFE = True

        self.screen_width, self.screen_height = pyautogui.size()

    def get_position(self):
        x, y = pyautogui.position()
        return f"Mouse position: X={x}, Y={y}"

    def move_mouse(self, x, y):

        if not (0 <= x < self.screen_width):
            return "Invalid X coordinate."

        if not (0 <= y < self.screen_height):
            return "Invalid Y coordinate."

        try:
            pyautogui.moveTo(x, y, duration=0.5)
            return f"Mouse moved to ({x}, {y})."

        except Exception as error:
            return f"Mouse error: {error}"

    def left_click(self):
        try:
            pyautogui.click()
            return "Left click executed."

        except Exception as error:
            return f"Mouse error: {error}"

    def double_click(self):
        try:
            pyautogui.doubleClick()
            return "Double click executed."

        except Exception as error:
            return f"Mouse error: {error}"

    def right_click(self):
        try:
            pyautogui.rightClick()
            return "Right click executed."

        except Exception as error:
            return f"Mouse error: {error}"

    def scroll(self, direction, amount=3):

        if not isinstance(amount, int) or not 1 <= amount <= 10:
            return "Scroll amount must be between 1 and 10."

        if direction not in ["up", "down"]:
            return "Direction must be up or down."

        try:
            clicks = amount if direction == "up" else -amount
            pyautogui.scroll(clicks)
            return f"Scrolled {direction}."

        except Exception as error:
            return f"Mouse error: {error}"


if __name__ == "__main__":

    mouse = MouseControl()

    print("Dexter Mouse Control Test")
    print(f"Screen size: {mouse.screen_width} x {mouse.screen_height}")

    while True:

        print("\nCommands: position, move, click, double, right, scroll, exit")

        command = input("Enter command: ").lower().strip()

        if command == "exit":
            break

        elif command == "position":
            print(mouse.get_position())

        elif command == "move":
            x = int(input("Enter X coordinate: "))
            y = int(input("Enter Y coordinate: "))
            print(mouse.move_mouse(x, y))

        elif command == "click":
            print(mouse.left_click())

        elif command == "double":
            print(mouse.double_click())

        elif command == "right":
            print(mouse.right_click())

        elif command == "scroll":
            direction = input("Direction (up/down): ").lower().strip()
            amount = int(input("Scroll amount (1-10): "))
            print(mouse.scroll(direction, amount))

        else:
            print("Unknown command.")
