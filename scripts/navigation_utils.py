#!/usr/bin/env python3
"""
Shared navigation utilities for Mic-assistant.
Provides consistent URL resolution and browser activation across all agents.
"""
import re
import time

# Try to import pyautogui (may not be available in all contexts)
try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False

# Try to import win32gui for window management
try:
    import win32gui
    import win32con
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False


def get_title():
    """Get the title of the currently active window."""
    if not WIN32_AVAILABLE:
        return ""
    return win32gui.GetWindowText(win32gui.GetForegroundWindow()).encode('ascii', 'ignore').decode('ascii')


def activate_edge():
    """Activate Microsoft Edge browser window."""
    if not WIN32_AVAILABLE:
        return False
    
    def enum_callback(hwnd, hwnds):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if 'edge' in title.lower():
                hwnds.append(hwnd)
    
    hwnds = []
    win32gui.EnumWindows(enum_callback, hwnds)
    if hwnds:
        win32gui.ShowWindow(hwnds[0], win32con.SW_RESTORE)
        win32gui.SetForegroundWindow(hwnds[0])
        return True
    return False


def activate_window(app_name):
    """Activate any window by name."""
    if not WIN32_AVAILABLE:
        return False
    
    def enum_callback(hwnd, hwnds):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if app_name.lower() in title.lower():
                hwnds.append(hwnd)
    
    hwnds = []
    win32gui.EnumWindows(enum_callback, hwnds)
    if hwnds:
        win32gui.ShowWindow(hwnds[0], win32con.SW_RESTORE)
        win32gui.SetForegroundWindow(hwnds[0])
        return True
    return False


# Centralized website and app definitions
APPS = {
    "ms paint": {"command": "mspaint", "shell": False},
    "paint": {"command": "mspaint", "shell": False},
    "notepad": {"command": "notepad", "shell": False},
    "calculator": {"command": "calc", "shell": False},
    "cmd": {"command": "cmd", "shell": False},
    "command prompt": {"command": "cmd", "shell": False},
    "terminal": {"command": "wt", "shell": False},
    "file explorer": {"command": "explorer", "shell": False},
    "control panel": {"command": "control", "shell": False},
}

WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google maps": "https://maps.google.com",
    "maps": "https://maps.google.com",
    "google": "https://www.google.com",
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


def parse_navigation_command(command):
    """
    Parse a navigation command and return the target.
    Returns None if the command is not a navigation command.
    
    Examples:
        "go to youtube" -> "youtube"
        "open google maps" -> "google maps"
        "navigate to wikipedia" -> "wikipedia"
        "hello" -> None
    """
    match = re.match(
        r"^\s*(?:go to|open|navigate to)\s+(.+?)\s*$",
        command.strip().lower()
    )
    
    if not match:
        return None
    
    return match.group(1).strip().rstrip(" .!?")


def navigate_to_website(target, verify=False):
    """
    Navigate to a website using the centralized URL mapping.
    
    Args:
        target: Website name (e.g., "youtube", "google maps")
        verify: If True, returns dict with verification info
    
    Returns:
        str or dict: Navigation result message or dict with details
    """
    import subprocess
    
    if target not in WEBSITES:
        return None
    
    url = WEBSITES[target]
    
    if not PYAUTOGUI_AVAILABLE:
        return {"error": "pyautogui not available"}
    
    try:
        activated = activate_edge()
        if not activated:
            return {"warning": "Edge not found", "url": url}
        
        time.sleep(0.5)
        pyautogui.hotkey("ctrl", "t")
        time.sleep(0.3)
        pyautogui.write(url, interval=0.01)
        pyautogui.press("enter")
        
        if verify:
            return {"status": "navigated", "url": url, "verified": activated}
        return f"Navigation requested: {target}."
        
    except Exception as e:
        return f"Could not navigate to {target}: {e}"


def open_application(target, verify=False):
    """
    Open a Windows application.
    
    Args:
        target: App name (e.g., "ms paint", "notepad")
        verify: If True, returns dict with verification info
    
    Returns:
        str or dict: Result message or dict with details
    """
    import subprocess
    
    if target not in APPS:
        return None
    
    app_info = APPS[target]
    
    try:
        subprocess.Popen([app_info["command"]], shell=app_info["shell"])
        
        if verify:
            return {"status": "opened", "app": target}
        return f"Opened {target}."
        
    except Exception as e:
        return f"Could not open {target}: {e}"


def handle_navigate(command, verify=False):
    """
    Unified navigation handler for all agents.
    
    This is the single source of truth for navigation commands.
    All agents should delegate to this function.
    
    Args:
        command: Natural language command (e.g., "go to youtube")
        verify: If True, returns dict with verification info
    
    Returns:
        str or dict: Result message or dict with details
    """
    target = parse_navigation_command(command)
    
    if target is None:
        return None
    
    # Check applications first
    app_result = open_application(target, verify=verify)
    if app_result is not None:
        return app_result
    
    # Check websites
    web_result = navigate_to_website(target, verify=verify)
    if web_result is not None:
        return web_result
    
    return (
        f"I don't recognize '{target}'. "
        "Try YouTube, Google, Google Maps, Wikipedia, "
        "Amazon, GitHub, MS Paint, or Notepad."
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