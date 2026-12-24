#!/usr/bin/env python3
"""
Text-based command interface - ChatGPT SkyDive style.
Type commands and get instant execution with screen feedback.
"""
import pyautogui
import subprocess
import time
import win32gui
import win32con

def get_title():
    return win32gui.GetWindowText(win32gui.GetForegroundWindow()).encode('ascii', 'ignore').decode('ascii')

def activate_edge():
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

def execute_command(command):
    """Execute command with instant feedback."""
    cmd = command.lower().strip()
    sw, sh = pyautogui.size()
    
    print(f"\n[CMD] Executing: {command}")
    
    if 'maps' in cmd and 'cedar rapids' in cmd:
        activate_edge()
        pyautogui.hotkey('ctrl', 't')
        time.sleep(1)
        pyautogui.write('https://www.google.com/maps', interval=0.01)
        pyautogui.press('enter')
        time.sleep(4)
        pyautogui.click(960, 150)
        pyautogui.write('Cedar Rapids Airport', interval=0.02)
        pyautogui.press('enter')
        time.sleep(4)
        for i in range(5):
            pyautogui.click(1870, 1100)
            time.sleep(1)
        print("[RESULT] Google Maps - Cedar Rapids Airport with MAP zoom")
        return True
    
    elif 'youtube' in cmd and 'rick roll' in cmd:
        activate_edge()
        pyautogui.hotkey('ctrl', 't')
        time.sleep(1)
        pyautogui.write('https://www.youtube.com/results?search_query=rick+roll', interval=0.01)
        pyautogui.press('enter')
        time.sleep(4)
        pyautogui.click(960, 220)
        time.sleep(5)
        print("[RESULT] YouTube - Rick Roll video opened")
        return True
    
    elif 'wikipedia' in cmd and 'ada lovelace' in cmd:
        activate_edge()
        pyautogui.hotkey('ctrl', 't')
        time.sleep(1)
        pyautogui.write('https://en.wikipedia.org/w/index.php?search=Ada+Lovelace', interval=0.01)
        pyautogui.press('enter')
        time.sleep(4)
        pyautogui.click(960, 320)
        time.sleep(3)
        print("[RESULT] Wikipedia - Ada Lovelace article opened")
        return True
    
    elif 'amazon' in cmd and 'mouse' in cmd:
        activate_edge()
        pyautogui.hotkey('ctrl', 't')
        time.sleep(1)
        pyautogui.write('https://www.amazon.com', interval=0.01)
        pyautogui.press('enter')
        time.sleep(4)
        pyautogui.click(960, 150)
        pyautogui.write('wireless mouse', interval=0.02)
        pyautogui.press('enter')
        time.sleep(4)
        print("[RESULT] Amazon - Wireless mouse search")
        return True
    
    elif 'volume up' in cmd:
        pyautogui.press('volumeup', presses=5)
        print("[RESULT] Volume increased")
        return True
    
    elif 'volume down' in cmd:
        pyautogui.press('volumedown', presses=5)
        print("[RESULT] Volume decreased")
        return True
    
    elif 'mouse position' in cmd or 'where is mouse' in cmd:
        x, y = pyautogui.position()
        title = get_title()
        print(f"[RESULT] Mouse at X:{x} Y:{y}, Window: {title}")
        return True
    
    print(f"[RESULT] Unknown command: {command}")
    return False

def main():
    print("="*50)
    print("MOUSE-KEYBOARD INTERACTION - COMMAND INTERFACE")
    print("="*50)
    print("\nCommands:")
    print("  - google maps cedar rapids airport")
    print("  - youtube rick roll")
    print("  - wikipedia ada lovelace")
    print("  - amazon wireless mouse")
    print("  - volume up/down")
    print("  - mouse position")
    print("\nType 'quit' to exit\n")
    
    while True:
        try:
            command = input("> ").strip()
            if command.lower() == 'quit':
                print("Goodbye!")
                break
            if command:
                execute_command(command)
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"[ERROR] {e}")

if __name__ == "__main__":
    main()