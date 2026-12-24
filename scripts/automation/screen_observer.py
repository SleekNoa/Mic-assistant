#!/usr/bin/env python3
"""
Screen Observer - Screen capture and analysis for Mic-assistant.
Provides screenshot capture, window information, and basic observation.
"""
import time
from datetime import datetime

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False

try:
    import win32gui
    import win32process
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False


class ScreenObserver:
    """Screen capture and observation utilities."""

    def __init__(self):
        self._last_screenshot = None
        self._last_screenshot_time = None

    def _ensure_pyautogui(self):
        """Ensure PyAutoGUI is available."""
        if not PYAUTOGUI_AVAILABLE:
            raise RuntimeError(
                "PyAutoGUI is unavailable. Install it with pip install pyautogui."
            )

    def capture_screenshot(self, region: tuple = None) -> dict:
        """
        Capture a screenshot of the screen or region.

        Args:
            region: Optional (x, y, width, height) tuple for region capture

        Returns:
            dict with screenshot info and image data
        """
        self._ensure_pyautogui()

        try:
            if region:
                screenshot = pyautogui.screenshot(region=region)
            else:
                screenshot = pyautogui.screenshot()

            self._last_screenshot = screenshot
            self._last_screenshot_time = datetime.now()

            return {
                "status": "success",
                "timestamp": self._last_screenshot_time.isoformat(),
                "size": screenshot.size,
                "mode": screenshot.mode,
                "image": screenshot,
            }
        except Exception as exc:
            return {"status": "error", "error": str(exc)}

    def get_screen_size(self) -> tuple:
        """Get screen dimensions."""
        self._ensure_pyautogui()
        size = pyautogui.size()
        return (size.width, size.height) if hasattr(size, 'width') else (size[0], size[1])

    def get_mouse_position(self) -> tuple:
        """Get current mouse position."""
        self._ensure_pyautogui()
        pos = pyautogui.position()
        return (pos.x, pos.y) if hasattr(pos, 'x') else (pos[0], pos[1])

    def get_active_window(self) -> dict:
        """
        Get information about the currently active window.

        Returns:
            dict with window title, process, and bounds
        """
        if not WIN32_AVAILABLE:
            return {"status": "error", "error": "win32gui not available"}

        try:
            hwnd = win32gui.GetForegroundWindow()
            title = win32gui.GetWindowText(hwnd)

            rect = win32gui.GetWindowRect(hwnd)

            _, pid = win32process.GetWindowThreadProcessId(hwnd)

            # Safely encode title for display
            safe_title = title.encode('ascii', 'replace').decode('ascii')

            return {
                "status": "success",
                "title": title,  # Return original for internal use
                "title_safe": safe_title,  # Safe version for display
                "hwnd": hwnd,
                "pid": pid,
                "bounds": {
                    "left": rect[0],
                    "top": rect[1],
                    "right": rect[2],
                    "bottom": rect[3],
                    "width": rect[2] - rect[0],
                    "height": rect[3] - rect[1],
                },
            }
        except Exception as exc:
            return {"status": "error", "error": str(exc)}

    def find_window(self, title_pattern: str) -> dict:
        """
        Find a window by title pattern.

        Args:
            title_pattern: Substring to search for in window titles

        Returns:
            dict with window info or error if not found
        """
        if not WIN32_AVAILABLE:
            return {"status": "error", "error": "win32gui not available"}

        matches = []

        def callback(hwnd, output):
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                if title_pattern.lower() in title.lower():
                    output.append(hwnd)

        try:
            win32gui.EnumWindows(callback, matches)

            if not matches:
                return {
                    "status": "not_found",
                    "pattern": title_pattern,
                }

            hwnd = matches[0]
            title = win32gui.GetWindowText(hwnd)
            rect = win32gui.GetWindowRect(hwnd)

            return {
                "status": "found",
                "hwnd": hwnd,
                "title": title,
                "bounds": {
                    "left": rect[0],
                    "top": rect[1],
                    "right": rect[2],
                    "bottom": rect[3],
                },
            }
        except Exception as exc:
            return {"status": "error", "error": str(exc)}

    def get_pixel_color(self, x: int, y: int) -> dict:
        """
        Get the color of a pixel at specified coordinates.

        Args:
            x: X coordinate
            y: Y coordinate

        Returns:
            dict with RGB color values
        """
        self._ensure_pyautogui()

        try:
            screenshot = pyautogui.screenshot()
            width, height = screenshot.size

            if not (0 <= x < width and 0 <= y < height):
                return {"status": "error", "error": "Coordinates outside screen"}

            pixel = screenshot.getpixel((x, y))

            return {
                "status": "success",
                "x": x,
                "y": y,
                "rgb": pixel[:3] if len(pixel) >= 3 else pixel,
            }
        except Exception as exc:
            return {"status": "error", "error": str(exc)}


# Convenience functions
_observer = None

def get_observer() -> ScreenObserver:
    """Get or create the singleton screen observer."""
    global _observer
    if _observer is None:
        _observer = ScreenObserver()
    return _observer


def capture_screenshot(region: tuple = None) -> dict:
    """Capture a screenshot."""
    return get_observer().capture_screenshot(region)


def get_active_window() -> dict:
    """Get active window info."""
    return get_observer().get_active_window()


def find_window(title_pattern: str) -> dict:
    """Find a window by title."""
    return get_observer().find_window(title_pattern)


if __name__ == "__main__":
    print("Testing screen_observer.py")
    print("-" * 40)
    
    try:
        observer = ScreenObserver()
        
        # Test screen size
        w, h = observer.get_screen_size()
        print(f"Screen size: {w}x{h}")
        
        # Test mouse position
        x, y = observer.get_mouse_position()
        print(f"Mouse position: ({x}, {y})")
        
        # Test active window
        window = observer.get_active_window()
        title = window.get('title_safe', window.get('title', 'N/A'))
        print(f"Active window: {title[:40]}")
        
    except Exception as e:
        print(f"Error: {e}")