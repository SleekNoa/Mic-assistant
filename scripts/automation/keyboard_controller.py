#!/usr/bin/env python3
"""
Keyboard Controller - Unified keyboard interaction for Mic-assistant.
Provides consistent interface for typing, key presses, and shortcuts.
"""
import time
import re

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False


class KeyboardController:
    """Unified keyboard interaction controller."""

    def __init__(self, typing_speed: float = 0.02):
        self.typing_speed = typing_speed

    def _ensure_pyautogui(self):
        """Ensure PyAutoGUI is available."""
        if not PYAUTOGUI_AVAILABLE:
            raise RuntimeError(
                "PyAutoGUI is unavailable. Install it with pip install pyautogui."
            )

    def type_text(self, text: str, preserve_case: bool = True) -> dict:
        """
        Type text at current cursor position.

        Args:
            text: Text to type
            preserve_case: Whether to preserve original capitalization

        Returns:
            dict with status and action info
        """
        self._ensure_pyautogui()

        if not text:
            return {"status": "error", "error": "No text provided"}

        pyautogui.write(text, interval=self.typing_speed)

        return {
            "status": "requested",
            "action": "typing",
            "text": text,
            "length": len(text),
        }

    def paste_text(self, text: str) -> dict:
        """
        Paste text using clipboard (better for long text and Unicode).

        Args:
            text: Text to paste

        Returns:
            dict with status and action info
        """
        self._ensure_pyautogui()

        if not text:
            return {"status": "error", "error": "No text provided"}

        try:
            import pyperclip
            pyperclip.copy(text)
        except ImportError:
            # Fallback: use tkinter clipboard
            import tkinter as tk
            root = tk.Tk()
            root.withdraw()
            root.clipboard_clear()
            root.clipboard_append(text)
            root.update()
            root.destroy()

        pyautogui.hotkey("ctrl", "v")

        return {
            "status": "requested",
            "action": "paste",
            "text": text,
            "length": len(text),
        }

    def press_key(self, key: str) -> dict:
        """
        Press a single key.

        Args:
            key: Key name (e.g., 'enter', 'esc', 'space')

        Returns:
            dict with status and action info
        """
        self._ensure_pyautogui()

        pyautogui.press(key)

        return {"status": "requested", "action": "press", "key": key}

    def press_shortcut(self, *keys: str) -> dict:
        """
        Press a key combination.

        Args:
            *keys: Key names (e.g., 'ctrl', 'c' for Ctrl+C)

        Returns:
            dict with status and action info
        """
        self._ensure_pyautogui()

        pyautogui.hotkey(*keys)

        return {"status": "requested", "action": "hotkey", "keys": list(keys)}

    def select_all(self) -> dict:
        """Select all text (Ctrl+A)."""
        return self.press_shortcut("ctrl", "a")

    def copy(self) -> dict:
        """Copy selected text (Ctrl+C)."""
        return self.press_shortcut("ctrl", "c")

    def paste(self) -> dict:
        """Paste clipboard content (Ctrl+V)."""
        return self.press_shortcut("ctrl", "v")

    def cut(self) -> dict:
        """Cut selected text (Ctrl+X)."""
        return self.press_shortcut("ctrl", "x")

    def undo(self) -> dict:
        """Undo last action (Ctrl+Z)."""
        return self.press_shortcut("ctrl", "z")

    def redo(self) -> dict:
        """Redo last undone action (Ctrl+Y)."""
        return self.press_shortcut("ctrl", "y")

    def save(self) -> dict:
        """Save current document (Ctrl+S)."""
        return self.press_shortcut("ctrl", "s")

    def find(self) -> dict:
        """Open find dialog (Ctrl+F)."""
        return self.press_shortcut("ctrl", "f")

    def move_cursor(self, direction: str, count: int = 1) -> dict:
        """
        Move cursor in specified direction.

        Args:
            direction: 'left', 'right', 'up', 'down', 'home', 'end'
            count: Number of times to move

        Returns:
            dict with status and action info
        """
        self._ensure_pyautogui()

        key_map = {
            "left": "left",
            "right": "right",
            "up": "up",
            "down": "down",
            "home": "home",
            "end": "end",
        }

        if direction not in key_map:
            return {"status": "error", "error": f"Unknown direction: {direction}"}

        for _ in range(count):
            pyautogui.press(key_map[direction])

        return {
            "status": "requested",
            "action": "cursor_move",
            "direction": direction,
            "count": count,
        }

    def volume_up(self, presses: int = 1) -> dict:
        """Increase system volume."""
        self._ensure_pyautogui()
        pyautogui.press("volumeup", presses=presses)
        return {"status": "requested", "action": "volume_up", "presses": presses}

    def volume_down(self, presses: int = 1) -> dict:
        """Decrease system volume."""
        self._ensure_pyautogui()
        pyautogui.press("volumedown", presses=presses)
        return {"status": "requested", "action": "volume_down", "presses": presses}

    def volume_mute(self) -> dict:
        """Mute/unmute system volume."""
        self._ensure_pyautogui()
        pyautogui.press("volumemute")
        return {"status": "requested", "action": "volume_mute"}


# Convenience functions for direct use
_controller = None

def get_controller() -> KeyboardController:
    """Get or create the singleton keyboard controller."""
    global _controller
    if _controller is None:
        _controller = KeyboardController()
    return _controller


def type_text(text: str) -> dict:
    """Type text at current cursor position."""
    return get_controller().type_text(text)


def paste_text(text: str) -> dict:
    """Paste text using clipboard."""
    return get_controller().paste_text(text)


def press_key(key: str) -> dict:
    """Press a single key."""
    return get_controller().press_key(key)


def press_shortcut(*keys: str) -> dict:
    """Press a key combination."""
    return get_controller().press_shortcut(*keys)


if __name__ == "__main__":
    # Test the keyboard controller
    print("Testing keyboard_controller.py")
    print("-" * 40)
    
    try:
        kb = KeyboardController()
        print("KeyboardController initialized")
        
        # Test key parsing
        print("Testing key parsing:")
        print(f"  type_text('hello') -> {kb.type_text('hello')}")
        print(f"  press_key('enter') -> {kb.press_key('enter')}")
        print(f"  press_shortcut('ctrl', 'a') -> {kb.press_shortcut('ctrl', 'a')}")
        print(f"  volume_up(5) -> {kb.volume_up(5)}")
        
    except Exception as e:
        print(f"Error: {e}")