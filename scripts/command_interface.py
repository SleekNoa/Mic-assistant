#!/usr/bin/env python3
"""
Text-based command interface - ChatGPT SkyDive style.
Type commands and get instant execution with screen feedback.
"""
import time

try:
    import pyautogui
except ImportError:
    pyautogui = None

try:
    from command_actions import execute_desktop_action
except ImportError:
    from .command_actions import execute_desktop_action


def execute_command(command):
    """Execute a text command through shared action handlers."""

    print(f"\n[CMD] Executing: {command}")

    try:
        result = execute_desktop_action(command)

        if result is None:
            print(f"[RESULT] Unsupported command: {command}")
            return False

        print(f"[RESULT] {result}")
        return True

    except Exception as exc:
        print(f"[ERROR] {type(exc).__name__}: {exc}")
        return False


def main():
    print("=" * 50)
    print("MOUSE-KEYBOARD INTERACTION - COMMAND INTERFACE")
    print("=" * 50)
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
            if command.lower() == "quit":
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