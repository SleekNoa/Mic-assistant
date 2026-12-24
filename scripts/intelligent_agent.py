#!/usr/bin/env python3
"""
Intelligent conversational agent with context awareness.
Maintains state and understands follow-up commands naturally.
"""
import tkinter as tk
import time
import threading
import queue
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
        handle_navigate,
        get_title,
        activate_edge,
    )
except ImportError:
    from .navigation_utils import (
        handle_navigate,
        get_title,
        activate_edge,
    )


class IntelligentAgent:
    def __init__(self):
        self.context = {
            "last_action": None,
            "current_app": None,
            "task_state": "idle",
            "scroll_count": 0,
            "last_text": None,
        }
    
    def interpret(self, command):
        """Intelligently interpret commands with context awareness."""
        cmd = command.strip()
        cmd_lower = cmd.casefold()
        
        # Context-aware follow-ups
        if cmd_lower in ("more", "more please", "keep going", "continue"):
            return self._handle_continue()
        
        if cmd_lower in ("again", "do it again", "repeat"):
            return self._handle_repeat()
        
        if cmd_lower in ("stop", "wait", "hold on", "pause"):
            return self._handle_stop()
        
        # Scroll commands
        if "scroll" in cmd_lower:
            return self._handle_scroll(cmd_lower)
        
        # Click commands
        if any(x in cmd_lower for x in ["click", "press", "tap"]):
            return self._handle_click(cmd_lower)
        
        # Type commands - pass original command to preserve capitalization
        if "type" in cmd_lower:
            return self._handle_type(cmd)
        
        # Navigation commands
        if any(x in cmd_lower for x in ["open", "go to", "navigate"]):
            result = self._handle_navigation(cmd)
            if result is not None:
                return result
        
        # Volume commands
        if "volume" in cmd_lower:
            return self._handle_volume(cmd_lower)
        
        # Mouse position - require specific phrases to avoid false triggers
        if any(phrase in cmd_lower for phrase in [
            "mouse position", "where is my mouse", "where is the mouse", "show mouse position"
        ]):
            return self._handle_position()
        
        # Default chat response
        return self._chat_response(command)
    
    def _handle_continue(self):
        """Handle 'more' type commands based on context."""
        if pyautogui is None:
            return "Error: PyAutoGUI is unavailable."

        last = self.context["last_action"]
        
        if last == "scroll_down":
            pyautogui.scroll(-300)
            self.context["scroll_count"] += 1
            return f"Scrolled down again ({self.context['scroll_count']} times total)"
        
        elif last == "scroll_up":
            pyautogui.scroll(300)
            return "Scrolled up again"
        
        elif last == "typing":
            pyautogui.typewrite(" ", interval=0.02)
            return "Added space"
        
        else:
            # Default: scroll down
            pyautogui.scroll(-300)
            self.context["last_action"] = "scroll_down"
            self.context["scroll_count"] += 1
            return "Scrolled down - say 'more' to continue scrolling"
    
    def _handle_repeat(self):
        """Repeat the last supported action without recursive interpretation."""

        last = self.context.get("last_action")

        if pyautogui is None:
            return "Error: PyAutoGUI is unavailable."

        if last == "scroll_down":
            return self._handle_scroll("scroll down")

        if last == "scroll_up":
            return self._handle_scroll("scroll up")

        if last == "click":
            return self._handle_click("click")

        if last == "right_click":
            return self._handle_click("right click")

        if last == "double_click":
            return self._handle_click("double click")

        if last == "typing":
            text = self.context.get("last_text")

            if text is None:
                return "There is no previous text to repeat."

            pyautogui.write(text, interval=0.02)
            return f"Repeated typing: {text}"

        if last == "volume_up":
            return self._handle_volume("volume up")

        if last == "volume_down":
            return self._handle_volume("volume down")

        return "There is no repeatable previous action."
    
    def _handle_stop(self):
        """Stop current task."""
        self.context["task_state"] = "idle"
        return "Stopped. What would you like me to do next?"
    
    def _handle_scroll(self, cmd):
        """Handle scroll commands."""
        if pyautogui is None:
            return "Error: PyAutoGUI is unavailable."

        if "down" in cmd:
            pyautogui.scroll(-300)
            self.context["last_action"] = "scroll_down"
            self.context["scroll_count"] += 1
            return "Scrolled down - say 'more' to scroll again"
        elif "up" in cmd:
            pyautogui.scroll(300)
            self.context["last_action"] = "scroll_up"
            return "Scrolled up"
        else:
            pyautogui.scroll(-300)
            self.context["last_action"] = "scroll_down"
            self.context["scroll_count"] += 1
            return "Scrolled - say 'more' for more scrolling"
    
    def _handle_click(self, cmd):
        """Handle click commands."""
        if pyautogui is None:
            return "Error: PyAutoGUI is unavailable."

        if "right" in cmd:
            pyautogui.click(button="right")
            self.context["last_action"] = "right_click"
            return "Right clicked"
        elif "double" in cmd:
            pyautogui.doubleClick()
            self.context["last_action"] = "double_click"
            return "Double clicked"
        else:
            pyautogui.click()
            self.context["last_action"] = "click"
            return "Clicked - say 'again' to click again"
    
    def _handle_type(self, cmd):
        """Type text while preserving original capitalization."""

        if pyautogui is None:
            return "Error: PyAutoGUI is unavailable."

        match = re.search(r"type\s+(.+)", cmd, flags=re.IGNORECASE)

        if not match:
            return "What would you like me to type?"

        text = match.group(1).strip()

        pyautogui.write(text, interval=0.02)

        self.context["last_action"] = "typing"
        self.context["last_text"] = text

        return f"Typed: '{text}'"
    
    def _handle_navigation(self, cmd):
        """Delegate navigation and update context only on a recognized result."""

        result = handle_navigate(cmd)

        if result is None:
            return None

        if result.startswith("Navigation requested:"):
            target = result.split(":", 1)[1].strip().rstrip(".")
            self.context["last_action"] = "navigate"
            self.context["current_app"] = target
            return result

        if result.startswith("Launch requested:"):
            target = result.split(":", 1)[1].strip().rstrip(".")
            self.context["last_action"] = "launch"
            self.context["current_app"] = target
            return result

        return result
    
    def _handle_volume(self, cmd):
        """Handle volume commands."""
        if pyautogui is None:
            return "Error: PyAutoGUI is unavailable."

        if "up" in cmd:
            pyautogui.press("volumeup", presses=5)
            self.context["last_action"] = "volume_up"
            return "Volume up"
        elif "down" in cmd:
            pyautogui.press("volumedown", presses=5)
            self.context["last_action"] = "volume_down"
            return "Volume down"
        else:
            return "Say 'volume up' or 'volume down'"
    
    def _handle_position(self):
        """Report mouse position."""
        if pyautogui is None:
            return "Error: PyAutoGUI is unavailable."

        x, y = pyautogui.position()
        self.context["last_action"] = "position"
        return f"Mouse is at X:{x} Y:{y}"

    def _chat_response(self, command):
        """Default chat response."""
        cmd = command.casefold()

        if re.search(r"\b(hello|hi)\b", cmd):
            return "Hello! I'm your AI agent. I can control your computer. Try 'open YouTube' or 'scroll down'."
        elif "how are you" in cmd:
            return "I'm ready to help! What would you like me to do?"
        elif re.search(r"\bhelp\b", cmd) or "what can you do" in cmd:
            return "I can open apps, scroll, click, type, control volume, and more! Just ask naturally."
        elif re.search(r"\bthank(s| you)?\b", cmd):
            return "You're welcome! What else can I help with?"
        else:
            return f"I heard '{command}'. I can open YouTube/Maps/Wikipedia, scroll, click, type. What would you like?"


class VoiceAgent:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("AI Agent")
        self.root.geometry("420x160+100+100")
        self.root.configure(bg='#2d2d2d')
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)
        
        self.listening = False
        self.command_queue = queue.Queue()
        self.agent = IntelligentAgent()
        
        # Control frame
        control_frame = tk.Frame(self.root, bg='#404040', height=30)
        control_frame.pack(fill='x', padx=5, pady=5)
        
        self.voice_btn = tk.Button(
            control_frame, 
            text="[MIC]", 
            command=self.toggle_voice,
            bg='#505050', 
            fg='white',
            font=('Arial', 8),
            width=4
        )
        self.voice_btn.pack(side='left', padx=5)
        
        tk.Label(
            control_frame, 
            text="AI Agent", 
            bg='#404040', 
            fg='white',
            font=('Arial', 9, 'bold')
        ).pack(side='left', padx=5)
        
        # Status display
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Click [MIC] to speak")
        self.status_label = tk.Label(
            self.root, 
            textvariable=self.status_var,
            bg='#2d2d2d', 
            fg='white',
            font=('Arial', 10),
            wraplength=350
        )
        self.status_label.pack(expand=True, padx=20, pady=10)
        
        # Response display
        self.response_var = tk.StringVar()
        self.response_label = tk.Label(
            self.root,
            textvariable=self.response_var,
            bg='#0078d7',
            fg='white',
            font=('Arial', 9),
            wraplength=350,
            padx=10,
            pady=5
        )
        self.response_label.pack(pady=10)
        
        self.check_queue()
        
    def toggle_voice(self):
        if not VOICE_AVAILABLE:
            self.response_var.set("Install: pip install SpeechRecognition pyaudio")
            return
            
        if self.listening:
            self.listening = False
            self.voice_btn.config(bg='#505050')
            self.status_var.set("Stopped listening")
        else:
            self.listening = True
            self.voice_btn.config(bg='#00ff00')
            self.status_var.set("Listening...")
            threading.Thread(target=self.listen_voice, daemon=True).start()
    
    def listen_voice(self):
        if sr is None:
            self.command_queue.put("SYSTEM ERROR: SpeechRecognition unavailable")
            return

        recognizer = sr.Recognizer()

        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)

                while self.listening:
                    try:
                        audio = recognizer.listen(
                            source,
                            timeout=2,
                            phrase_time_limit=8,
                        )

                        command = recognizer.recognize_google(audio)
                        self.command_queue.put(command)

                    except sr.WaitTimeoutError:
                        continue

                    except sr.UnknownValueError:
                        self.command_queue.put("Error: Could not understand audio")

                    except sr.RequestError as exc:
                        self.command_queue.put(f"SYSTEM ERROR: Speech recognition: {exc}")
                        time.sleep(2)

        except Exception as exc:
            self.command_queue.put(f"SYSTEM ERROR: Microphone: {exc}")

        if self.listening:
            self.listening = False
            self.voice_btn.config(bg='#505050')
    
    def check_queue(self):
        try:
            while True:
                command = self.command_queue.get_nowait()

                # Handle system errors before automation
                if command.startswith("SYSTEM ERROR:"):
                    self.status_var.set("Voice recognition error")
                    self.response_var.set(command)
                    continue

                if command == "Error: Could not understand audio":
                    self.status_var.set("Audio not understood")
                    continue

                # Handle stop listening command
                if command.casefold().strip() in (
                    "stop listening",
                    "voice off",
                ):
                    self.listening = False
                    self.voice_btn.config(bg='#505050')
                    self.status_var.set("Stopped listening")
                    self.response_var.set("Voice control stopped.")
                    continue

                self.status_var.set(f"Heard: {command}")
                self.response_var.set("Thinking...")
                try:
                    result = self.agent.interpret(command)
                    self.response_var.set(result)
                except Exception as e:
                    self.response_var.set(f"Execution error: {type(e).__name__}: {e}")
        except queue.Empty:
            pass
        self.root.after(100, self.check_queue)
        
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = VoiceAgent()
    app.run()