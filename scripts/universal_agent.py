#!/usr/bin/env python3
"""
Universal Voice Agent - Modular Architecture for Any Website/App
Designed for MCP integration and form filling
"""
import tkinter as tk
import subprocess
import time
import threading
import queue
import re
import json
import os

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
        handle_navigate as _shared_handle_navigate,
        activate_edge,
        activate_window,
        get_title,
    )
except ImportError:
    from .navigation_utils import (
        handle_navigate as _shared_handle_navigate,
        activate_edge,
        activate_window,
        get_title,
    )

# Universal command registry - plugins can add to this
COMMAND_REGISTRY = {}

def register_command(pattern, handler, description=""):
    """Register a command handler - plugins use this"""
    COMMAND_REGISTRY[pattern] = {"handler": handler, "description": description}

# === Universal Handlers ===

def handle_navigate(command):
    """Handle explicit navigation commands for Windows apps and websites."""
    result = _shared_handle_navigate(command)
    if result is None:
        return "Please specify an application or website."
    return result

def handle_type(command):
    """Type the original text while preserving capitalization."""

    if pyautogui is None:
        return "Error: PyAutoGUI is unavailable."

    match = re.search(
        r"^\s*(?:please\s+)?(?:type|write)\s+(.+)$",
        command,
        flags=re.IGNORECASE,
    )

    if not match:
        return "What would you like me to type?"

    text_to_type = match.group(1).strip()

    pyautogui.write(text_to_type, interval=0.02)

    return f"Typed: '{text_to_type}'"

def handle_click(command):
    """Click handler with button type detection."""
    if pyautogui is None:
        return "Error: PyAutoGUI is unavailable."

    cmd = command.casefold()

    if "right" in cmd:
        pyautogui.click(button="right")
        return "Right-click requested."

    if "double" in cmd:
        pyautogui.doubleClick()
        return "Double-click requested."

    pyautogui.click()
    return "Click requested."

def handle_scroll(command):
    """Scroll handler with direction detection."""
    if pyautogui is None:
        return "Error: PyAutoGUI is unavailable."

    cmd = command.casefold()

    if "down" in cmd:
        pyautogui.scroll(-300)
        return "Scroll down requested."

    if "up" in cmd:
        pyautogui.scroll(300)
        return "Scroll up requested."

    return "Please specify scroll up or scroll down."

# Register universal handlers
register_command('go to', handle_navigate, "Navigate to website or open app")
register_command('open', handle_navigate, "Open website or app")
register_command('type', handle_type, "Type text")
register_command('click', handle_click, "Mouse click")
register_command('scroll', handle_scroll, "Scroll page")

# === Form Filling Plugin System ===

FORM_PLUGINS = {}

def register_form_plugin(site, fill_function):
    """Register a form filling plugin for a specific site"""
    FORM_PLUGINS[site] = fill_function

def load_mcp_plugins():
    """Load plugins from MCP (future)"""
    plugin_dir = "plugins"
    if os.path.exists(plugin_dir):
        for file in os.listdir(plugin_dir):
            if file.endswith('.py'):
                try:
                    exec(open(os.path.join(plugin_dir, file)).read())
                except Exception as e:
                    print(f"Plugin load error: {e}")

# === Main Agent ===

def execute_command(command):
    """Central dispatcher for registered and built-in commands."""

    original = command.strip()
    cmd = original.casefold()

    if not original:
        return "Please say or enter a command."

    if re.search(r"\b(hello|hi)\b", cmd):
        return (
            "Hello! I'm your universal AI agent. "
            "I can navigate, type, click, scroll, and use registered plugins."
        )

    if "help" in cmd or "what can you do" in cmd:
        return (
            "Available capabilities: navigation, typing, clicking, "
            "scrolling, and registered plugins. "
            f"Registered commands: {list(COMMAND_REGISTRY.keys())}"
        )

    # Preserve plugin registry behavior.
    for pattern, entry in COMMAND_REGISTRY.items():
        if re.search(
            r"^\s*" + re.escape(pattern) + r"\b",
            original,
            flags=re.IGNORECASE,
        ):
            result = entry["handler"](original)

            # A handler can decline a command by returning None.
            if result is not None:
                return result

    # Fallback handlers.
    if re.search(r"^\s*(?:go to|open|navigate to)\b", original, re.I):
        return handle_navigate(original)

    if re.search(r"^\s*(?:type|write)\b", original, re.I):
        return handle_type(original)

    if "scroll" in cmd:
        return handle_scroll(original)

    if "click" in cmd or "tap" in cmd:
        return handle_click(original)

    return (
        f"I heard '{original}'. Try 'go to youtube', "
        "'type Hello World', 'scroll down', or 'click'."
    )

class UniversalAgent:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Universal AI Agent")
        self.root.geometry("420x200+300+300")
        self.root.configure(bg='#1a1a2e')
        self.root.overrideredirect(False)
        self.root.wm_attributes("-topmost", True)
        
        self.listening = False
        self.command_queue = queue.Queue()
        
        # UI - Title bar with X button
        title_frame = tk.Frame(self.root, bg='#16213e', height=30)
        title_frame.pack(fill='x', side='top')
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame, text="Universal AI Agent", font=('Arial', 10, 'bold'), 
                 bg='#16213e', fg='white').pack(side='left', padx=10)
        
        tk.Button(title_frame, text="X", command=self.root.destroy,
                  bg='#ff4444', fg='white', width=3, font=('Arial', 8)).pack(side='right', padx=5)
        
        # Status display
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Say 'go to youtube' or 'type hello world'")
        tk.Label(self.root, textvariable=self.status_var, bg='#1a1a2e', fg='white',
                 font=('Arial', 9), wraplength=380).pack(pady=10)
        
        self.response_var = tk.StringVar()
        tk.Label(self.root, textvariable=self.response_var, bg='#0f3460', fg='white',
                 font=('Arial', 9), wraplength=380, padx=10, pady=10).pack(pady=10)
        
        # Button frame
        btn_frame = tk.Frame(self.root, bg='#1a1a2e')
        btn_frame.pack(fill='x', pady=10)
        
        self.voice_btn = tk.Button(btn_frame, text="[MIC]", command=self.toggle_voice,
                                   bg='#505050', fg='white', width=6)
        self.voice_btn.pack(side='left', padx=10)
        
        tk.Button(btn_frame, text="Test", command=self.test_cmd,
                  bg='#303030', fg='white').pack(side='right', padx=10)
        
        self.check_queue()
    
    def toggle_voice(self):
        if not VOICE_AVAILABLE:
            self.response_var.set("Install: pip install SpeechRecognition pyaudio")
            return
        
        if self.listening:
            self.listening = False
            self.voice_btn.config(bg='#505050')
        else:
            self.listening = True
            self.voice_btn.config(bg='#00ff00')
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
    
    def test_cmd(self):
        """Test with sample command"""
        self.command_queue.put("go to youtube")
    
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

                self.status_var.set(f"Heard: {command}")
                self.response_var.set("Executing...")
                try:
                    result = execute_command(command)
                    self.response_var.set(result)
                except Exception as e:
                    self.response_var.set(f"Execution error: {type(e).__name__}: {e}")
        except queue.Empty:
            pass
        self.root.after(100, self.check_queue)
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    agent = UniversalAgent()
    agent.run()