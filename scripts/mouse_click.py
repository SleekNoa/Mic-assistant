#!/usr/bin/env python3
import pyautogui
import argparse

parser = argparse.ArgumentParser(description='Click mouse at position or current location')
parser.add_argument('--x', type=int, help='X coordinate (optional, uses current if not specified)')
parser.add_argument('--y', type=int, help='Y coordinate (optional, uses current if not specified)')
parser.add_argument('--button', choices=['left', 'right', 'middle'], default='left', help='Mouse button')
parser.add_argument('--clicks', type=int, default=1, help='Number of clicks')
parser.add_argument('--interval', type=float, default=0.25, help='Interval between clicks')
parser.add_argument('--pause', type=int, default=0, help='Pause before action (ms)')

args = parser.parse_args()

if args.pause > 0:
    pyautogui.sleep(args.pause / 1000.0)

if args.x is not None and args.y is not None:
    pyautogui.click(args.x, args.y, clicks=args.clicks, interval=args.interval, button=args.button)
else:
    pyautogui.click(clicks=args.clicks, interval=args.interval, button=args.button)

x, y = pyautogui.position()
print(f"Mouse {args.button} click at X:{x}, Y:{y} ({args.clicks} clicks)")