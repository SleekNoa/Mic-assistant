#!/usr/bin/env python3
"""Shared Windows application and browser navigation utilities."""

import os
import re
import subprocess
import time
from urllib.parse import urlsplit


WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "google maps": "https://maps.google.com",
    "maps": "https://maps.google.com",
    "wikipedia": "https://www.wikipedia.org",
    "amazon": "https://www.amazon.com",
    "instagram": "https://www.instagram.com",
    "facebook": "https://www.facebook.com",
    "twitter": "https://x.com",
    "x": "https://x.com",
    "linkedin": "https://www.linkedin.com",
    "github": "https://github.com",
    "reddit": "https://www.reddit.com",
    "netflix": "https://www.netflix.com",
    "spotify": "https://open.spotify.com",
}

APPLICATIONS = {
    "ms paint": "mspaint",
    "paint": "mspaint",
    "notepad": "notepad",
    "calculator": "calc",
    "cmd": "cmd",
    "command prompt": "cmd",
    "terminal": "wt",
    "file explorer": "explorer",
    "control panel": "control",
}


def get_pyautogui():
    """Import PyAutoGUI only when desktop automation is needed."""
    try:
        import pyautogui
        return pyautogui
    except ImportError as exc:
        raise RuntimeError(
            "PyAutoGUI is unavailable. Install it with pip install pyautogui."
        ) from exc


def get_title():
    """Return the foreground Windows window title."""
    try:
        import win32gui
        hwnd = win32gui.GetForegroundWindow()
        return win32gui.GetWindowText(hwnd)
    except ImportError:
        return ""
    except Exception:
        return ""


def activate_window(name):
    """Activate the first visible window whose title contains name."""
    try:
        import win32gui
        import win32con
    except ImportError:
        return False

    matches = []

    def callback(hwnd, output):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if name.casefold() in title.casefold():
                output.append(hwnd)

    try:
        win32gui.EnumWindows(callback, matches)

        if not matches:
            return False

        hwnd = matches[0]
        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        win32gui.SetForegroundWindow(hwnd)
        time.sleep(0.25)

        return win32gui.GetForegroundWindow() == hwnd

    except Exception:
        return False


def activate_edge():
    """Activate an existing Microsoft Edge window."""
    return activate_window("edge")


def open_url(url, new_tab=True):
    """
    Request navigation in Microsoft Edge.

    Returns True when the navigation command was issued.
    This does NOT prove the webpage finished loading.
    """
    parsed = urlsplit(url)

    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"Invalid HTTP/HTTPS URL: {url}")

    if activate_edge():
        pyautogui = get_pyautogui()

        if new_tab:
            pyautogui.hotkey("ctrl", "t")
            time.sleep(0.25)
        else:
            pyautogui.hotkey("ctrl", "l")

        pyautogui.write(url, interval=0.005)
        pyautogui.press("enter")
        return True

    # If Edge is not running, use its registered Windows URL protocol.
    if not hasattr(os, "startfile"):
        raise RuntimeError(
            "Edge is not running and Windows URL launching is unavailable."
        )

    os.startfile("microsoft-edge:" + url)
    return True


def _clean_target(target):
    target = target.strip()
    target = re.sub(r"\s+please$", "", target, flags=re.IGNORECASE)
    return target.strip(" .,!?")


def _resolve_url(target):
    """Resolve a known website or an explicitly supplied HTTP(S) URL."""

    if target in WEBSITES:
        return WEBSITES[target]

    # Accept a complete, explicit URL.
    if target.startswith(("http://", "https://")):
        parsed = urlsplit(target)
        if parsed.netloc:
            return target
        return None

    # Accept a domain explicitly spoken by the user, e.g. example.org.
    if re.fullmatch(
        r"[a-z0-9-]+(?:\.[a-z0-9-]+)+(?::\d{1,5})?(?:/[^\s]*)?",
        target,
        flags=re.IGNORECASE,
    ):
        return "https://" + target

    return None


def handle_navigate(command):
    """
    Handle explicit 'open', 'go to', and 'navigate to' commands.

    Returns None when the input is not a navigation command.
    """

    match = re.match(
        r"^\s*(?:please\s+)?(?:go to|open|navigate to)\s+(.+?)\s*$",
        command,
        flags=re.IGNORECASE,
    )

    if not match:
        return None

    target = _clean_target(match.group(1)).casefold()

    if not target:
        return "Please specify an application or website."

    # Applications first.
    if target in APPLICATIONS:
        try:
            subprocess.Popen([APPLICATIONS[target]], shell=False)
            return f"Launch requested: {target}."
        except Exception as exc:
            return f"Could not launch {target}: {exc}"

    url = _resolve_url(target)

    if url:
        try:
            open_url(url)
            return f"Navigation requested: {target}."
        except Exception as exc:
            return f"Could not navigate to {target}: {exc}"

    return (
        f"I don't recognize '{target}'. "
        "Try YouTube, Google Maps, Wikipedia, Amazon, GitHub, "
        "Paint, Notepad, or a complete website address."
    )


if __name__ == "__main__":
    # Test the navigation utils
    print("Testing navigation_utils.py")
    print("-" * 40)
    
    test_commands = [
        "go to youtube",
        "open google maps",
        "navigate to wikipedia",
        "open ms paint",
        "open calculator",
        "open unknownapp",
        "hello world",
    ]
    
    for cmd in test_commands:
        result = handle_navigate(cmd)
        print(f"{cmd!r} -> {result!r}")