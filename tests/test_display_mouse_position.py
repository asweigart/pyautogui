import io
import sys

import pytest

import pyautogui


def test_display_mouse_position_without_pyscreeze(monkeypatch):
    """Raise PyAutoGUIException when pyscreeze fails to import."""
    monkeypatch.delattr(pyautogui, "pyscreeze", raising=False)
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(pyautogui, "position", lambda: (10, 20))
    monkeypatch.setattr(pyautogui, "onScreen", lambda x, y: True)

    def missing_pyscreeze(*args, **kwargs):
        raise pyautogui.PyAutoGUIException("PyAutoGUI was unable to import pyscreeze.")

    screenshot_fn = getattr(pyautogui, "_couldNotImportPyScreeze", missing_pyscreeze)
    monkeypatch.setattr(pyautogui, "screenshot", screenshot_fn)

    with pytest.raises(pyautogui.PyAutoGUIException, match="pyscreeze"):
        pyautogui.displayMousePosition()


def test_display_mouse_position_uses_screenshot_helper(monkeypatch):
    """Format mouse coordinates and RGB color retrieved from screenshot()."""
    calls = [0]

    def fake_position():
        calls[0] += 1
        if calls[0] == 1:
            return (10, 20)
        raise KeyboardInterrupt

    class FakeImage:
        def getpixel(self, coords):
            assert coords == (10, 20)
            return (11, 22, 33)

    monkeypatch.delattr(pyautogui, "pyscreeze", raising=False)
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(pyautogui, "position", fake_position)
    monkeypatch.setattr(pyautogui, "onScreen", lambda x, y: True)
    monkeypatch.setattr(pyautogui, "screenshot", lambda: FakeImage())

    buf = io.StringIO()
    monkeypatch.setattr(sys, "stdout", buf)

    pyautogui.displayMousePosition()

    output = buf.getvalue()
    assert "X:   10 Y:   20 RGB: ( 11,  22,  33)" in output
