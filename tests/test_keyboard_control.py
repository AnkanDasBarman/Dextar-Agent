from app.tools.keyboard_control import KeyboardControl


def test_type_text_calls_pyautogui(monkeypatch):
    keyboard = KeyboardControl()
    typed_text = []

    monkeypatch.setattr(keyboard, "wait_for_target", lambda: None)
    monkeypatch.setattr(
        "app.tools.keyboard_control.pyautogui.write",
        lambda text, interval: typed_text.append((text, interval)),
    )

    result = keyboard.type_text("Hello Dexter")

    assert result == "Text typed successfully."
    assert typed_text == [("Hello Dexter", 0.03)]


def test_press_allowed_key(monkeypatch):
    keyboard = KeyboardControl()
    pressed_keys = []

    monkeypatch.setattr(keyboard, "wait_for_target", lambda: None)
    monkeypatch.setattr(
        "app.tools.keyboard_control.pyautogui.press",
        lambda key: pressed_keys.append(key),
    )

    result = keyboard.press_key("ENTER")

    assert result == "Pressed enter."
    assert pressed_keys == ["enter"]


def test_press_rejects_disallowed_key(monkeypatch):
    keyboard = KeyboardControl()

    monkeypatch.setattr(
        keyboard,
        "wait_for_target",
        lambda: (_ for _ in ()).throw(AssertionError("Should not wait")),
    )

    result = keyboard.press_key("f12")

    assert result == "Key 'f12' is not allowed."


def test_press_allowed_shortcut(monkeypatch):
    keyboard = KeyboardControl()
    pressed_shortcuts = []

    monkeypatch.setattr(keyboard, "wait_for_target", lambda: None)
    monkeypatch.setattr(
        "app.tools.keyboard_control.pyautogui.hotkey",
        lambda *keys: pressed_shortcuts.append(keys),
    )

    result = keyboard.press_shortcut("CTRL + S")

    assert result == "Executed ctrl+s."
    assert pressed_shortcuts == [("ctrl", "s")]


def test_press_rejects_disallowed_shortcut(monkeypatch):
    keyboard = KeyboardControl()

    monkeypatch.setattr(
        keyboard,
        "wait_for_target",
        lambda: (_ for _ in ()).throw(AssertionError("Should not wait")),
    )

    result = keyboard.press_shortcut("ctrl+alt+delete")

    assert result == "Shortcut 'ctrl+alt+delete' is not allowed."
