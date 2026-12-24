#!/usr/bin/env python3
import pyautogui
import time

print("Press Ctrl+C to stop")
print("Current mouse position (updates every 0.5s):")
try:
    while True:
        x, y = pyautogui.position()
        print(f"\rX: {x:4d}, Y: {y:4d}", end="", flush=True)
        time.sleep(0.5)
except KeyboardInterrupt:
    print("\nDone")