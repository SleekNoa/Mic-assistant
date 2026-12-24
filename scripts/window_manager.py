#!/usr/bin/env python3
"""
Shared window management utilities for Mic-assistant.
Provides consistent window detection and activation across all agents.
"""
try:
    import win32gui
    import win32con
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False


def get_title():
    """
    Get the title of the currently active window.
    
    Returns:
        str: Window title or empty string if unavailable.
    """
    if not WIN32_AVAILABLE:
        return ""
    return win32gui.GetWindowText(win32gui.GetForegroundWindow()).encode('ascii', 'ignore').decode('ascii')


def get_all_windows():
    """
    Get list of all visible windows.
    
    Returns:
        list: List of dicts with hwnd, title for each visible window.
    """
    if not WIN32_AVAILABLE:
        return []
    
    def enum_callback(hwnd, windows):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if title:  # Only include windows with titles
                windows.append({"hwnd": hwnd, "title": title})
    
    windows = []
    win32gui.EnumWindows(enum_callback, windows)
    return windows


def find_window_by_title(title_pattern, case_sensitive=False):
    """
    Find a window by title pattern.
    
    Args:
        title_pattern: String to match in window title
        case_sensitive: Whether to match case (default: False)
    
    Returns:
        dict or None: Window info with hwnd and title, or None if not found.
    """
    if not WIN32_AVAILABLE:
        return None
    
    pattern = title_pattern if case_sensitive else title_pattern.lower()
    
    for window in get_all_windows():
        title = window["title"] if case_sensitive else window["title"].lower()
        if pattern in title:
            return window
    
    return None


def activate_window(app_name=None, title_pattern=None, exact=False):
    """
    Activate a window by application name or title pattern.
    
    Args:
        app_name: Application name to match in window title
        title_pattern: Direct title pattern to match
        exact: If True, match exact title; if False, match substring
    
    Returns:
        bool: True if window was activated, False otherwise.
    """
    if not WIN32_AVAILABLE:
        return False
    
    def enum_callback(hwnd, hwnds):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if exact:
                if app_name and title.lower() == app_name.lower():
                    hwnds.append(hwnd)
                elif title_pattern and title.lower() == title_pattern.lower():
                    hwnds.append(hwnd)
            else:
                search = app_name or title_pattern
                if search and search.lower() in title.lower():
                    hwnds.append(hwnd)
    
    hwnds = []
    win32gui.EnumWindows(enum_callback, hwnds)
    
    if hwnds:
        win32gui.ShowWindow(hwnds[0], win32con.SW_RESTORE)
        win32gui.SetForegroundWindow(hwnds[0])
        return True
    
    return False


def activate_edge():
    """
    Activate Microsoft Edge browser window.
    Convenience function for backward compatibility.
    
    Returns:
        bool: True if Edge was activated, False otherwise.
    """
    return activate_window(title_pattern="edge")


def is_window_active(title_pattern):
    """
    Check if a window matching the pattern is currently active.
    
    Args:
        title_pattern: String to match in active window title
    
    Returns:
        bool: True if matching window is active.
    """
    title = get_title()
    return title_pattern.lower() in title.lower()


def get_window_state():
    """
    Get comprehensive window state information.
    
    Returns:
        dict: Window state with title, is_edge, is_youtube, is_maps, etc.
    """
    title = get_title()
    return {
        'window_title': title,
        'is_edge': 'edge' in title.lower(),
        'is_youtube': 'youtube' in title.lower(),
        'is_maps': 'maps' in title.lower(),
        'is_wikipedia': 'wikipedia' in title.lower(),
        'is_amazon': 'amazon' in title.lower(),
        'is_google': 'google' in title.lower(),
    }


if __name__ == "__main__":
    # Test the window manager
    print("Testing window_manager.py")
    print("-" * 40)
    
    print(f"Active window: {get_title()}")
    print(f"Window state: {get_window_state()}")
    
    print("\nVisible windows:")
    for w in get_all_windows()[:5]:
        print(f"  - {w['title'][:50]}")