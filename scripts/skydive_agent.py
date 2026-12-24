#!/usr/bin/env python3
"""
Skydive-style system with proper feedback loop.
OBSERVE → INTERPRET → PLAN → EXECUTE → OBSERVE → VERIFY → REPEAT
"""
import time
import threading
import queue
import sys
import re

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
    from navigation_utils import (
        activate_edge,
        get_title,
        open_url,
        handle_navigate,
        parse_youtube_intent,
        handle_youtube_intent,
    )
except ImportError:
    from .navigation_utils import (
        activate_edge,
        get_title,
        open_url,
        handle_navigate,
        parse_youtube_intent,
        handle_youtube_intent,
    )

try:
    from command_actions import execute_desktop_action
except ImportError:
    from .command_actions import execute_desktop_action

try:
    from automation.screen_observer import ScreenObserver
    from automation.mouse_controller import MouseController
    from automation.keyboard_controller import KeyboardController
except ImportError:
    from .automation.screen_observer import ScreenObserver
    from .automation.mouse_controller import MouseController
    from .automation.keyboard_controller import KeyboardController


class SkydiveAgent:
    def __init__(self):
        self.current_state = None
        self.goal = None
        self.plan = []
        self.step = 0
        self.task_id = None
        self.mouse = MouseController()
        self.keyboard = KeyboardController()
        self.observer = ScreenObserver()

    def observe(self):
        """OBSERVE: Get current screen state with detailed information."""
        title = get_title()
        mouse_pos = self.mouse.get_position() if pyautogui else (0, 0)
        screen_size = self.observer.get_screen_size()

        self.current_state = {
            "window_title": title,
            "mouse_x": mouse_pos[0] if isinstance(mouse_pos, tuple) else mouse_pos.x,
            "mouse_y": mouse_pos[1] if isinstance(mouse_pos, tuple) else mouse_pos.y,
            "screen_width": screen_size[0],
            "screen_height": screen_size[1],
            "is_edge": "edge" in title.lower(),
            "is_youtube": "youtube" in title.lower(),
            "is_maps": "maps" in title.lower(),
            "is_wikipedia": "wikipedia" in title.lower(),
            "timestamp": time.time(),
        }
        return self.current_state

    def interpret(self, goal):
        """Interpret a goal and construct a supported execution plan."""
        from urllib.parse import quote_plus

        self.goal = goal.strip()
        self.plan = []
        self.step = 0

        if not self.goal:
            return []

        goal_lower = self.goal.casefold()

        # Check for YouTube intent first
        youtube_intent = parse_youtube_intent(self.goal)
        if youtube_intent is not None:
            url = youtube_intent["url"]
            self.plan = [
                {"action": "activate_edge", "params": {}},
                {"action": "navigate", "params": {"url": url}},
                {"action": "wait", "params": {"seconds": 4}},
                {"action": "verify", "params": {"expected": youtube_intent["target"]}},
            ]
            return self.plan

        # Google Maps: Cedar Rapids Airport.
        if "maps" in goal_lower and (
            "cedar rapids" in goal_lower or "airport" in goal_lower
        ):
            url = (
                "https://www.google.com/maps/search/?api=1&query="
                + quote_plus("Cedar Rapids Airport")
            )

            self.plan = [
                {"action": "activate_edge", "params": {}},
                {"action": "navigate", "params": {"url": url}},
                {"action": "wait", "params": {"seconds": 4}},
                {"action": "verify", "params": {"expected": "maps"}},
            ]

        # Wikipedia: Ada Lovelace.
        elif "wikipedia" in goal_lower and "ada lovelace" in goal_lower:
            url = (
                "https://en.wikipedia.org/wiki/Special:Search?search="
                + quote_plus("Ada Lovelace")
            )

            self.plan = [
                {"action": "activate_edge", "params": {}},
                {"action": "navigate", "params": {"url": url}},
                {"action": "wait", "params": {"seconds": 4}},
                {"action": "verify", "params": {"expected": "ada lovelace"}},
            ]

        # Generic navigation.
        elif goal_lower.startswith(("open ", "go to ", "navigate to ")):
            self.plan = [
                {"action": "navigate_command", "params": {"command": self.goal}},
            ]

        return self.plan

    def execute_step(self, step):
        """Execute one planned action with error reporting."""

        action = step["action"]
        params = step.get("params", {})

        try:
            if action == "activate_edge":
                return (
                    "Activated Edge"
                    if activate_edge()
                    else "ERROR: Edge activation failed"
                )

            elif action == "new_tab":
                if pyautogui is None:
                    return "ERROR: PyAutoGUI unavailable"
                pyautogui.hotkey("ctrl", "t")
                return "New tab requested"

            elif action == "navigate":
                open_url(params["url"])
                return "Navigation requested"

            elif action == "navigate_command":
                result = handle_navigate(params["command"])

                if result is None or result.startswith("I don't recognize"):
                    return f"ERROR: {result or 'Unsupported navigation command'}"

                if result.startswith("Could not"):
                    return f"ERROR: {result}"

                return result

            elif action == "wait":
                seconds = max(0, min(float(params["seconds"]), 30))
                time.sleep(seconds)
                return f"Waited {seconds} seconds"

            elif action == "click":
                x = int(params["x"])
                y = int(params["y"])
                width, height = self.observer.get_screen_size()

                if not (0 <= x < width and 0 <= y < height):
                    return "ERROR: Click coordinates outside screen bounds"

                pyautogui.click(x, y)
                return f"Click requested at ({x}, {y})"

            elif action == "type":
                if pyautogui is None:
                    return "ERROR: PyAutoGUI unavailable"
                pyautogui.write(params["text"], interval=0.02)
                return "Typing requested"

            elif action == "press":
                if pyautogui is None:
                    return "ERROR: PyAutoGUI unavailable"
                pyautogui.press(params["key"])
                return f"Key press requested: {params['key']}"

            elif action == "map_zoom":
                if pyautogui is None:
                    return "ERROR: PyAutoGUI unavailable"
                width, height = self.observer.get_screen_size()
                times = max(0, min(int(params["times"]), 10))

                # Approximate relative location of the Maps zoom control.
                x = int(width * 0.974)
                y = int(height * 0.917)

                for _ in range(times):
                    pyautogui.click(x, y)
                    time.sleep(0.5)

                return (
                    "Map zoom clicks requested. "
                    "Visual zoom confirmation is still required."
                )

            elif action == "verify":
                title = get_title().casefold()
                expected = params["expected"].casefold()

                if expected in title:
                    return f"Verified window title contains '{expected}'"

                return (
                    f"WARNING: Expected '{expected}' in window title; "
                    f"actual title: '{get_title()}'"
                )

            elif action == "verify_playback":
                return (
                    "NOT VERIFIED: Window title cannot prove that "
                    "a video is playing."
                )

            else:
                return f"ERROR: Unsupported action '{action}'"

        except Exception as exc:
            return f"ERROR: {type(exc).__name__}: {exc}"

    def run_plan(self):
        """Execute the plan and stop when a step fails."""

        results = []

        if not self.plan:
            print("[PLAN] No supported plan. Nothing executed.")
            return results

        for i, step in enumerate(self.plan):
            print(
                f"[STEP {i + 1}/{len(self.plan)}] "
                f"{step['action']}"
            )

            result = self.execute_step(step)
            results.append(result)

            print(f"[RESULT] {result}")

            self.observe()

            if result.startswith(("ERROR:", "WARNING:", "NOT VERIFIED:")):
                print("[STOP] Execution halted because the step was not verified.")
                break

        return results

    def process_command(self, command):
        """Process a command through the Skydive feedback loop."""

        print(f"\n[COMMAND] {command}")

        # OBSERVE
        state = self.observe()
        print(f"[OBSERVE] Window: {state['window_title']}")

        # INTERPRET / PLAN
        plan = self.interpret(command)
        print(f"[PLAN] {len(plan)} steps planned")

        if not plan:
            print("[UNSUPPORTED] No execution plan was generated.")
            return {
                "status": "unsupported",
                "command": command,
                "results": [],
            }

        # EXECUTE / VERIFY
        results = self.run_plan()

        # FINAL OBSERVE
        final_state = self.observe()
        print(f"[FINAL] {final_state['window_title']}")

        failed = any(
            item.startswith(("ERROR:", "WARNING:", "NOT VERIFIED:"))
            for item in results
        )

        status = "incomplete" if failed else "requested"

        print(f"[STATUS] {status}\n")

        return {
            "status": status,
            "command": command,
            "results": results,
            "final_state": final_state,
        }


class VoiceAssistant:
    def __init__(self):
        self.agent = SkydiveAgent()
        self.listening = False

        # Simple console interface
        print("=" * 50)
        print("SKYDIVE-STYLE VOICE ASSISTANT")
        print("=" * 50)
        print("\nCommands:")
        print("  - 'Google Maps Cedar Rapids Airport'")
        print("  - 'YouTube Rick Roll'")
        print("  - 'go to ishowspeed youtube'")
        print("  - 'Wikipedia Ada Lovelace'")
        print("  - 'Voice off' to stop\n")

    def process_command(self, command):
        """Process command with full feedback loop."""
        return self.agent.process_command(command)


if __name__ == "__main__":
    assistant = VoiceAssistant()

    if VOICE_AVAILABLE and sr is not None:
        recognizer = sr.Recognizer()
        print("[VOICE] Listening... Say 'Voice off' to stop")

        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=1)

                while True:
                    try:
                        audio = recognizer.listen(
                            source,
                            timeout=5,
                            phrase_time_limit=10,
                        )
                        command = recognizer.recognize_google(audio)
                        print(f"[VOICE] Heard: {command}")

                        if "voice off" in command.casefold() or "stop" in command.casefold():
                            print("[VOICE] Stopped")
                            break

                        assistant.process_command(command)

                    except sr.WaitTimeoutError:
                        continue

                    except sr.UnknownValueError:
                        print("[VOICE] Could not understand audio")

                    except sr.RequestError as exc:
                        print(f"[VOICE] Speech error: {exc}")
                        time.sleep(2)

        except Exception as exc:
            print(f"[VOICE] Microphone error: {exc}")
    else:
        print("Voice not available. Type commands:")
        while True:
            cmd = input("> ").strip()
            if cmd.lower() == "quit":
                break
            assistant.process_command(cmd)