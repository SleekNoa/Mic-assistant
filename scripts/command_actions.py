#!/usr/bin/env python3
"""Shared desktop command actions used by voice and text interfaces."""

from urllib.parse import quote_plus

try:
    from navigation_utils import (
        handle_navigate,
        open_url,
        get_pyautogui,
    )
except ImportError:
    from .navigation_utils import (
        handle_navigate,
        open_url,
        get_pyautogui,
    )


def execute_desktop_action(command):
    """
    Execute a recognized desktop action.

    Returns a descriptive string for recognized commands.
    Returns None when the command is not supported here.
    """

    cmd = command.casefold().strip()

    # YouTube search.
    if "youtube" in cmd and "rick roll" in cmd:
        url = (
            "https://www.youtube.com/results?search_query="
            + quote_plus("rick roll")
        )
        open_url(url)
        return "YouTube Rick Roll search requested."

    # Google Maps search.
    if "maps" in cmd and (
        "cedar rapids" in cmd or "airport" in cmd
    ):
        url = (
            "https://www.google.com/maps/search/?api=1&query="
            + quote_plus("Cedar Rapids Airport")
        )
        open_url(url)
        return "Google Maps Cedar Rapids Airport search requested."

    # Wikipedia search.
    if "wikipedia" in cmd and "ada lovelace" in cmd:
        url = (
            "https://en.wikipedia.org/wiki/Special:Search?search="
            + quote_plus("Ada Lovelace")
        )
        open_url(url)
        return "Wikipedia Ada Lovelace search requested."

    # Amazon search.
    if "amazon" in cmd and "mouse" in cmd:
        url = (
            "https://www.amazon.com/s?k="
            + quote_plus("wireless mouse")
        )
        open_url(url)
        return "Amazon wireless mouse search requested."

    # Volume controls.
    if cmd in ("volume up", "turn up volume"):
        pyautogui = get_pyautogui()
        pyautogui.press("volumeup", presses=5)
        return "Volume increase requested."

    if cmd in ("volume down", "turn down volume"):
        pyautogui = get_pyautogui()
        pyautogui.press("volumedown", presses=5)
        return "Volume decrease requested."

    # Mouse position.
    if cmd in (
        "mouse position",
        "where is mouse",
        "where is my mouse",
        "where is the mouse",
    ):
        pyautogui = get_pyautogui()
        x, y = pyautogui.position()
        return f"Mouse position: X={x}, Y={y}"

    # Generic navigation.
    if cmd.startswith(("open ", "go to ", "navigate to ")):
        return handle_navigate(command)

    return None


if __name__ == "__main__":
    # Test the command actions
    print("Testing command_actions.py")
    print("-" * 40)
    
    test_commands = [
        "youtube rick roll",
        "google maps cedar rapids airport",
        "wikipedia ada lovelace",
        "amazon wireless mouse",
        "volume up",
        "volume down",
        "mouse position",
        "go to youtube",
    ]
    
    for cmd in test_commands:
        try:
            result = execute_desktop_action(cmd)
            print(f"{cmd!r} -> {result!r}")
        except Exception as e:
            print(f"{cmd!r} -> ERROR: {e}")