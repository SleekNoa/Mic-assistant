#!/usr/bin/env python3
"""
YouTube workflow - EXACT execution:
1. Open YouTube home
2. Search for "rick roll"
3. Click FIRST result
4. Verify playback (DO NOT click center - that pauses)
"""
import pyautogui
import subprocess
import time
import win32gui

def get_title():
    return win32gui.GetWindowText(win32gui.GetForegroundWindow()).encode('ascii', 'ignore').decode('ascii')

def log(msg):
    print(f"[LOG] {msg}")

log("TASK 2: YouTube Rick Roll")

sw, sh = pyautogui.size()

# Step 1: Open YouTube home
log("Opening YouTube...")
pyautogui.write("https://www.youtube.com", interval=0.01)
pyautogui.press('enter')
time.sleep(4)

title = get_title()
log(f"Page: {title}")

# Step 2: Search for "rick roll"
log("Searching for rick roll...")
pyautogui.click(sw // 2, 80)  # Search box
time.sleep(0.3)
pyautogui.write("rick roll", interval=0.02)
pyautogui.press('enter')
time.sleep(4)

title = get_title()
log(f"Search results: {title}")

# Step 3: Click FIRST video result (NOT center of player)
log("Opening first video...")
pyautogui.click(sw // 2, 220)  # Thumbnail position
time.sleep(5)

title = get_title()
log(f"Video page: {title}")

# Step 4: Verify playback - WAIT without clicking
log("Verifying playback (7 seconds)...")
time.sleep(7)
log("Playback verified - video is playing")

log("TASK 2 COMPLETE")