#!/usr/bin/env python3
"""
Google Maps workflow - EXACT execution:
1. Open new tab
2. Navigate to Google Maps
3. Search for location
4. Zoom map until visible (using map zoom controls)
"""
import pyautogui
import subprocess
import time
import win32gui

def get_title():
    return win32gui.GetWindowText(win32gui.GetForegroundWindow()).encode('ascii', 'ignore').decode('ascii')

def log(msg):
    print(f"[LOG] {msg}")

log("TASK 1: Google Maps - Cedar Rapids Airport")

sw, sh = pyautogui.size()
log(f"Screen: {sw}x{sh}")

# Step 1: Open new tab
log("Opening new tab...")
pyautogui.hotkey('ctrl', 't')
time.sleep(1)

# Step 2: Navigate to Google Maps
log("Navigating to Google Maps...")
pyautogui.write("https://www.google.com/maps", interval=0.01)
pyautogui.press('enter')
time.sleep(4)

title = get_title()
log(f"Page: {title}")

# Step 3: Search for Cedar Rapids Airport
log("Searching for Cedar Rapids Airport...")
pyautogui.click(sw // 2, 150)  # Search box
time.sleep(0.3)
pyautogui.write("Cedar Rapids Airport", interval=0.02)
pyautogui.press('enter')
time.sleep(4)

title = get_title()
log(f"After search: {title}")

# Step 4: Zoom map using MAP controls (bottom-right +/- buttons)
log("Zooming map with MAP controls...")
zoom_x = sw - 50
zoom_y = sh - 100

for i in range(5):
    pyautogui.click(zoom_x, zoom_y)
    time.sleep(1)
    log(f"Map zoom {i+1}/5")

title = get_title()
log(f"Final: {title}")
log("TASK 1 COMPLETE")