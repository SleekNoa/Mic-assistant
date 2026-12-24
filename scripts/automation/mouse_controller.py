#!/usr/bin/env python3
"""
Mouse Controller - Unified mouse interaction for Mic-assistant.
Provides semantic targeting instead of hardcoded coordinates.
"""
import time

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False


class MouseController:
    """Unified mouse interaction controller with semantic targeting."""

    def __init__(self, click_speed: float = 0.1):
        self.click_speed = click_speed
        self._screen_width = None
        self._screen_height = None

    def _ensure_pyautogui(self):
        """Ensure PyAutoGUI is available."""
        if not PYAUTOGUI_AVAILABLE:
            raise RuntimeError(
                "PyAutoGUI is unavailable. Install it with pip install pyautogui."
            )

    def _get_screen_size(self):
        """Get screen dimensions, caching for efficiency."""
        if self._screen_width is None:
            size = pyautogui.size()
            self._screen_width = size.width if hasattr(size, 'width') else size[0]
            self._screen_height = size.height if hasattr(size, 'height') else size[1]
        return self._screen_width, self._screen_height

    def get_position(self) -> tuple:
        """Get current mouse position."""
        self._ensure_pyautogui()
        pos = pyautogui.position()
        return (pos.x, pos.y) if hasattr(pos, 'x') else (pos[0], pos[1])

    def move_to(self, x: int, y: int, duration: float = 0.2) -> dict:
        """
        Move mouse to absolute coordinates.

        Args:
            x: Target X coordinate
            y: Target Y coordinate
            duration: Animation duration in seconds

        Returns:
            dict with status and action info
        """
        self._ensure_pyautogui()

        width, height = self._get_screen_size()

        if not (0 <= x < width and 0 <= y < height):
            return {
                "status": "error",
                "error": f"Coordinates ({x}, {y}) outside screen bounds",
            }

        pyautogui.moveTo(x, y, duration=duration)

        return {
            "status": "requested",
            "action": "move",
            "x": x,
            "y": y,
        }

    def move_relative(self, dx: int, dy: int, duration: float = 0.2) -> dict:
        """
        Move mouse relative to current position.

        Args:
            dx: X offset
            dy: Y offset
            duration: Animation duration in seconds

        Returns:
            dict with status and action info
        """
        self._ensure_pyautogui()
        pyautogui.moveRel(dx, dy, duration=duration)

        return {
            "status": "requested",
            "action": "move_relative",
            "dx": dx,
            "dy": dy,
        }

    def click(self, x: int = None, y: int = None, button: str = "left") -> dict:
        """
        Click at specified position or current position.

        Args:
            x: Optional X coordinate
            y: Optional Y coordinate
            button: 'left', 'right', or 'middle'

        Returns:
            dict with status and action info
        """
        self._ensure_pyautogui()

        if x is not None and y is not None:
            width, height = self._get_screen_size()
            if not (0 <= x < width and 0 <= y < height):
                return {
                    "status": "error",
                    "error": f"Click coordinates ({x}, {y}) outside screen bounds",
                }
            pyautogui.click(x, y, button=button)
        else:
            pyautogui.click(button=button)

        return {
            "status": "requested",
            "action": "click",
            "button": button,
            "x": x,
            "y": y,
        }

    def double_click(self, x: int = None, y: int = None) -> dict:
        """
        Double-click at specified position or current position.

        Args:
            x: Optional X coordinate
            y: Optional Y coordinate

        Returns:
            dict with status and action info
        """
        self._ensure_pyautogui()

        if x is not None and y is not None:
            width, height = self._get_screen_size()
            if not (0 <= x < width and 0 <= y < height):
                return {
                    "status": "error",
                    "error": f"Coordinates ({x}, {y}) outside screen bounds",
                }
            pyautogui.doubleClick(x, y)
        else:
            pyautogui.doubleClick()

        return {
            "status": "requested",
            "action": "double_click",
            "x": x,
            "y": y,
        }

    def right_click(self, x: int = None, y: int = None) -> dict:
        """
        Right-click at specified position or current position.

        Args:
            x: Optional X coordinate
            y: Optional Y coordinate

        Returns:
            dict with status and action info
        """
        return self.click(x, y, button="right")

    def drag_to(self, x: int, y: int, duration: float = 0.5) -> dict:
        """
        Drag from current position to target.

        Args:
            x: Target X coordinate
            y: Target Y coordinate
            duration: Drag duration in seconds

        Returns:
            dict with status and action info
        """
        self._ensure_pyautogui()

        width, height = self._get_screen_size()

        if not (0 <= x < width and 0 <= y < height):
            return {
                "status": "error",
                "error": f"Drag coordinates ({x}, {y}) outside screen bounds",
            }

        pyautogui.dragTo(x, y, duration=duration)

        return {
            "status": "requested",
            "action": "drag",
            "x": x,
            "y": y,
        }

    def scroll(self, amount: int) -> dict:
        """
        Scroll the mouse wheel.

        Args:
            amount: Positive for up, negative for down

        Returns:
            dict with status and action info
        """
        self._ensure_pyautogui()
        pyautogui.scroll(amount)

        return {
            "status": "requested",
            "action": "scroll",
            "amount": amount,
            "direction": "up" if amount > 0 else "down",
        }

    def scroll_up(self, clicks: int = 3) -> dict:
        """Scroll up by specified clicks."""
        return self.scroll(clicks * 100)

    def scroll_down(self, clicks: int = 3) -> dict:
        """Scroll down by specified clicks."""
        return self.scroll(-clicks * 100)

    def click_target(self, target: str) -> dict:
        """
        Click a named UI element (semantic targeting).

        This is a placeholder for future UI Automation integration.
        Currently returns error as semantic targeting requires OCR/Accessibility APIs.

        Args:
            target: Description of target element (e.g., "search box", "submit button")

        Returns:
            dict with status and action info
        """
        return {
            "status": "unsupported",
            "error": (
                f"Semantic targeting for '{target}' requires UI Automation. "
                "Use specific coordinates or implement OCR detection."
            ),
        }

    def get_target_bounds(self, target: str) -> dict:
        """
        Get bounding rectangle for a named UI element.

        Placeholder for future UI Automation integration.

        Args:
            target: Description of target element

        Returns:
            dict with status and bounds info
        """
        return {
            "status": "unsupported",
            "error": (
                f"Semantic targeting for '{target}' requires UI Automation. "
                "Use pyautogui.position() or implement OCR detection."
            ),
        }


# Convenience functions for direct use
_controller = None

def get_controller() -> MouseController:
    """Get or create the singleton mouse controller."""
    global _controller
    if _controller is None:
        _controller = MouseController()
    return _controller


def get_position() -> tuple:
    """Get current mouse position."""
    return get_controller().get_position()


def click(x: int = None, y: int = None, button: str = "left") -> dict:
    """Click at specified position or current position."""
    return get_controller().click(x, y, button)


def double_click(x: int = None, y: int = None) -> dict:
    """Double-click at specified position or current position."""
    return get_controller().double_click(x, y)


def right_click(x: int = None, y: int = None) -> dict:
    """Right-click at specified position or current position."""
    return get_controller().right_click(x, y)


def scroll(amount: int) -> dict:
    """Scroll the mouse wheel."""
    return get_controller().scroll(amount)


if __name__ == "__main__":
    print("Testing mouse_controller.py")
    print("-" * 40)
    
    try:
        mouse = MouseController()
        print("MouseController initialized")
        
        # Test position
        x, y = mouse.get_position()
        print(f"Current mouse position: ({x}, {y})")
        
        # Test screen size
        w, h = mouse._get_screen_size()
        print(f"Screen size: {w}x{h}")
        
    except Exception as e:
        print(f"Error: {e}")