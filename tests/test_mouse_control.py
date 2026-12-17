import pytest

from app.tools.mouse_control import MouseControl


@pytest.fixture
def mouse(monkeypatch):
    monkeypatch.setattr(
        "app.tools.mouse_control.pyautogui.size",
        lambda: (1920, 1080),
    )
    return MouseControl()


def test_get_position(mouse, monkeypatch):
    monkeypatch.setattr(
        "app.tools.mouse_control.pyautogui.position",
        lambda: (500, 300),
    )

    assert mouse.get_position() == "Mouse position: X=500, Y=300"


def test_move_mouse_with_valid_coordinates(mouse, monkeypatch):
    movements = []

    monkeypatch.setattr(
        "app.tools.mouse_control.pyautogui.moveTo",
        lambda x, y, duration: movements.append((x, y, duration)),
    )

    result = mouse.move_mouse(500, 300)

    assert result == "Mouse moved to (500, 300)."
    assert movements == [(500, 300, 0.5)]


@pytest.mark.parametrize(
    ("x", "y", "expected"),
    [
        (-1, 300, "Invalid X coordinate."),
        (1920, 300, "Invalid X coordinate."),
        (500, -1, "Invalid Y coordinate."),
        (500, 1080, "Invalid Y coordinate."),
    ],
)
def test_move_mouse_rejects_invalid_coordinates(mouse, x, y, expected):
    assert mouse.move_mouse(x, y) == expected


@pytest.mark.parametrize(
    ("method_name", "pyautogui_method", "expected"),
    [
        ("left_click", "click", "Left click executed."),
        ("double_click", "doubleClick", "Double click executed."),
        ("right_click", "rightClick", "Right click executed."),
    ],
)
def test_mouse_click_actions(
    mouse,
    monkeypatch,
    method_name,
    pyautogui_method,
    expected,
):
    calls = []

    monkeypatch.setattr(
        f"app.tools.mouse_control.pyautogui.{pyautogui_method}",
        lambda: calls.append(True),
    )

    result = getattr(mouse, method_name)()

    assert result == expected
    assert calls == [True]


def test_scroll_up(mouse, monkeypatch):
    scroll_values = []

    monkeypatch.setattr(
        "app.tools.mouse_control.pyautogui.scroll",
        lambda clicks: scroll_values.append(clicks),
    )

    result = mouse.scroll("up", 3)

    assert result == "Scrolled up."
    assert scroll_values == [3]


def test_scroll_down(mouse, monkeypatch):
    scroll_values = []

    monkeypatch.setattr(
        "app.tools.mouse_control.pyautogui.scroll",
        lambda clicks: scroll_values.append(clicks),
    )

    result = mouse.scroll("down", 4)

    assert result == "Scrolled down."
    assert scroll_values == [-4]


@pytest.mark.parametrize("amount", [0, 11, -1, 2.5, "3"])
def test_scroll_rejects_invalid_amount(mouse, amount):
    assert mouse.scroll("up", amount) == (
        "Scroll amount must be between 1 and 10."
    )


def test_scroll_rejects_invalid_direction(mouse):
    assert mouse.scroll("left", 3) == "Direction must be up or down."
