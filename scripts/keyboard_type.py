#!/usr/bin/env python3
import pyautogui
import argparse

parser = argparse.ArgumentParser(description='Type text')
parser.add_argument('--text', type=str, required=True, help='Text to type')
parser.add_argument('--interval', type=float, default=0.0, help='Interval between keystrokes')
parser.add_argument('--pause', type=int, default=0, help='Pause before action (ms)')

args = parser.parse_args()

if args.pause > 0:
    pyautogui.sleep(args.pause / 1000.0)

pyautogui.typewrite(args.text, interval=args.interval)
print(f"Typed: {args.text}")