#!/usr/bin/env python3
import pyautogui
import argparse

parser = argparse.ArgumentParser(description='Press hotkey combination')
parser.add_argument('--keys', type=str, required=True, help='Keys separated by +, e.g., ctrl+c')
parser.add_argument('--pause', type=int, default=0, help='Pause before action (ms)')

args = parser.parse_args()

if args.pause > 0:
    pyautogui.sleep(args.pause / 1000.0)

# Parse keys like "ctrl+c" or "ctrl+shift+esc"
keys = args.keys.split('+')
pyautogui.hotkey(*keys)
print(f"Pressed hotkey: {args.keys}")