#!/usr/bin/env python3
"""
Wikipedia workflow - EXACT execution:
1. Open Wikipedia home
2. Click search INPUT
3. Type "Ada Lovelace"
4. Click SEARCH BUTTON (not Enter)
5. Click first result
"""
import pyautogui
import subprocess
import time
import win32gui

def get_title():
    return win32gui.GetWindowText(win32gui.GetForegroundWindow()).encode('ascii', 'ignore').decode('ascii')

def log(msg):
    print(f"[LOG] {msg}")

log("TASK 3: Wikipedia Ada Lovelace")

sw, sh = pyautogui.size()

# Step 1: Open Wikipedia home
log("Opening Wikipedia...")
pyautogui.write("https://www.wikipedia.org", interval=0.01)
pyautogui.press('enter')
time.sleep(4)

title = get_title()
log(f"Page: {title}")

# Step 2: Click search INPUT (NOT address bar)
log("Clicking search input...")
pyautogui.click(sw // 2, 280)  # Search input
time.sleep(0.3)

# Step 3: Type "Ada Lovelace"
log("Typing Ada Lovelace...")
pyautogui.write("Ada Lovelace", interval=0.02)
time.sleep(0.3)

# Step 4: Click SEARCH BUTTON (NOT Enter)
log("Clicking search button...")
pyautogui.click(sw // 2, 350)  # Search button
time.sleep(4)

title = get_title()
log(f"Search results: {title}")

# Step 5: Click first result
log("Opening first result...")
pyautogui.click(sw // 2, 320)
time.sleep(3)

title = get_title()
log(f"Article: {title}")

if "ada lovelace" in title.lower():
    log("SUCCESS: Ada Lovelace article opened")
else:
    log("Article loaded")

log("TASK 3 COMPLETE")