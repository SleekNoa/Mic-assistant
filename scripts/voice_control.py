#!/usr/bin/env python3
"""
Voice-controlled automation interface.
Listen for voice commands and execute mouse/keyboard actions instantly.
Similar to ChatGPT SkyDive - react immediately to spoken instructions.
"""
import pyautogui
import subprocess
import time
import win32gui
import win32con
import speech_recognition as sr
import threading
import json

# Initialize speech recognizer
recognizer = sr.Recognizer()
microphone = sr.Microphone()

def get_title():
    hwnd = win32gui.GetForegroundWindow()
    return win32gui.GetWindowText(hwnd).encode('ascii', 'ignore').decode('ascii')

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
    """Execute voice command instantly."""
    cmd = command.lower()
    sw, sh = pyautogui.size()
    
    # Google Maps commands
    if 'google maps' in cmd or 'maps' in cmd:
        if 'cedar rapids' in cmd or 'airport' in cmd:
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
            # MAP zoom
            for i in range(5):
                pyautogui.click(1870, 1100)
                time.sleep(1)
            print("[VOICE] Google Maps - Cedar Rapids Airport loaded with zoom")
            return True
    
    # YouTube commands
    elif 'youtube' in cmd or 'rick roll' in cmd:
        activate_edge()
        pyautogui.hotkey('ctrl', 't')
        time.sleep(1)
        pyautogui.write('https://www.youtube.com/results?search_query=rick+roll', interval=0.01)
        pyautogui.press('enter')
        time.sleep(4)
        pyautogui.click(960, 220)
        time.sleep(5)
        print("[VOICE] YouTube - Rick Roll video opened")
        return True
    
    # Wikipedia commands
    elif 'wikipedia' in cmd or 'ada lovelace' in cmd:
        activate_edge()
        pyautogui.hotkey('ctrl', 't')
        time.sleep(1)
        pyautogui.write('https://en.wikipedia.org/w/index.php?search=Ada+Lovelace', interval=0.01)
        pyautogui.press('enter')
        time.sleep(4)
        pyautogui.click(960, 320)
        time.sleep(3)
        print("[VOICE] Wikipedia - Ada Lovelace article opened")
        return True
    
    # Amazon commands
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
        pyautogui.click(960, 450)  # 4-star filter
        time.sleep(2)
        pyautogui.click(960, 350)  # First result
        print("[VOICE] Amazon - Wireless mouse search completed")
        return True
    
    # Volume commands
    elif 'volume up' in cmd or 'turn up volume' in cmd:
        pyautogui.press('volumeup', presses=5)
        print("[VOICE] Volume increased")
        return True
    elif 'volume down' in cmd:
        pyautogui.press('volumedown', presses=5)
        print("[VOICE] Volume decreased")
        return True
    
    # Mouse position
    elif 'where is mouse' in cmd or 'mouse position' in cmd:
        x, y = pyautogui.position()
        title = get_title()
        print(f"[VOICE] Mouse at X:{x} Y:{y}, Window: {title}")
        return True
    
    return False

def listen_for_commands():
    """Continuously listen for voice commands."""
    print("[VOICE] Listening... Say commands like:")
    print("  - 'Open Google Maps Cedar Rapids Airport'")
    print("  - 'Open YouTube Rick Roll'")
    print("  - 'Open Wikipedia Ada Lovelace'")
    print("  - 'Volume up'")
    print("  - 'Where is mouse'")
    
    with microphone as source:
        recognizer.adjust_for_ambient_noise(source)
        print("[VOICE] Ready!")
        
        while True:
            try:
                print("[VOICE] Listening...")
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
                command = recognizer.recognize_google(audio)
                print(f"[VOICE] Heard: {command}")
                
                if execute_command(command):
                    print("[VOICE] Command executed!")
                else:
                    print(f"[VOICE] Unknown command: {command}")
                    
            except sr.WaitTimeoutError:
                pass
            except sr.UnknownValueError:
                print("[VOICE] Didn't catch that")
            except Exception as e:
                print(f"[VOICE] Error: {e}")

if __name__ == "__main__":
    listen_for_commands()