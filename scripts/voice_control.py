#!/usr/bin/env python3
"""
Voice-controlled automation interface.
Listen for voice commands and execute mouse/keyboard actions instantly.
Similar to ChatGPT SkyDive - react immediately to spoken instructions.
"""
import time
import threading

try:
    import pyautogui
except ImportError:
    pyautogui = None

try:
    import speech_recognition as sr
    VOICE_AVAILABLE = True
except ImportError:
    sr = None
    VOICE_AVAILABLE = False

try:
    from command_actions import execute_desktop_action
except ImportError:
    from .command_actions import execute_desktop_action


def execute_command(command):
    """Execute a standalone voice command."""

    try:
        result = execute_desktop_action(command)

        if result is None:
            print(f"[VOICE] Unknown command: {command}")
            return False

        print(f"[VOICE] {result}")
        return True

    except Exception as exc:
        print(f"[VOICE] Execution error: {exc}")
        return False


def listen_for_commands():
    """Continuously listen for voice commands."""
    if sr is None:
        print("SpeechRecognition is not installed.")
        return

    recognizer = sr.Recognizer()

    print("[VOICE] Starting microphone...")

    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)

            print("[VOICE] Ready. Say 'stop' or press Ctrl+C to exit.")

            while True:
                try:
                    audio = recognizer.listen(
                        source,
                        timeout=5,
                        phrase_time_limit=10,
                    )

                    command = recognizer.recognize_google(audio)
                    print(f"[VOICE] Heard: {command}")

                    if command.casefold().strip() in (
                        "stop",
                        "quit",
                        "exit",
                    ):
                        print("[VOICE] Stopped.")
                        break

                    execute_command(command)

                except sr.WaitTimeoutError:
                    continue

                except sr.UnknownValueError:
                    print("[VOICE] Could not understand audio.")

                except sr.RequestError as exc:
                    print(f"[VOICE] Speech recognition service error: {exc}")
                    time.sleep(2)

    except Exception as exc:
        print(f"[VOICE] Microphone error: {exc}")


if __name__ == "__main__":
    listen_for_commands()