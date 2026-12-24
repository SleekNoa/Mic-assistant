#!/usr/bin/env python3
import pyautogui
import argparse
import sys

parser = argparse.ArgumentParser(description='Move mouse cursor to position')
parser.add_argument('--x', type=int, required=True, help='X coordinate')
parser.add_argument('--y', type=int, required=True, help='Y coordinate')
parser.add_argument('--pause', type=int, default=0, help='Pause before action (ms)')

args = parser.parse_args()

if args.pause > 0:
    pyautogui.sleep(args.pause / 1000.0)

pyautogui.moveTo(args.x, args.y)
print(f"Mouse moved to X:{args.x}, Y:{args.y}")