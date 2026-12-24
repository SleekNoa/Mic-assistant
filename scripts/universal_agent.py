#!/usr/bin/env python3
"""
Universal Voice Agent - Modular Architecture for Any Website/App
Designed for MCP integration and form filling
"""
import tkinter as tk
import subprocess
import time
import win32gui
import win32con
import threading
import queue
import re
import json
import os

try:
    import pyautogui
    import speech_recognition as sr
    VOICE_AVAILABLE = True
except ImportError:
    VOICE_AVAILABLE = False

# Universal command registry - plugins can add to this
COMMAND_REGISTRY = {}

def register_command(pattern, handler, description=""):
    """Register a command handler - plugins use this"""
    COMMAND_REGISTRY[pattern] = {"handler": handler, "description": description}

def get_title():
    return win32gui.GetWindowText(win32gui.GetForegroundWindow()).encode('ascii', 'ignore').decode('ascii')

def activate_edge():
    def enum_callback(hwnd, hwnds):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if 'edge' in title.lower():
                hwnds.append(hwnd)
    hwnds = []
    win32gui.EnumWindows(enum_callback, hwnds)
    if hwnds:
        win32gui.ShowWindow(hwnds[0], win32con.SW_RESTORE)
        win32gui.SetForegroundWindow(hwnds[0])
        return True
    return False

def activate_window(app_name):
    """Activate any window by name"""
    def enum_callback(hwnd, hwnds):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if app_name.lower() in title.lower():
                hwnds.append(hwnd)
    hwnds = []
    win32gui.EnumWindows(enum_callback, hwnds)
    if hwnds:
        win32gui.ShowWindow(hwnds[0], win32con.SW_RESTORE)
        win32gui.SetForegroundWindow(hwnds[0])
        return True
    return False

# === Universal Handlers ===

def handle_navigate(command):
    """Handle explicit navigation commands for Windows apps and websites."""

    match = re.match(
        r"^\s*(?:go to|open|navigate to)\s+(.+?)\s*$",
        command.strip().lower()
    )

    if not match:
        return None

    target = match.group(1).strip().rstrip(" .!?")

    apps = {
        "ms paint": "mspaint",
        "paint": "mspaint",
        "notepad": "notepad",
        "calculator": "calc",
        "cmd": "cmd",
        "command prompt": "cmd",
        "terminal": "wt",
        "file explorer": "explorer",
        "control panel": "control",
    }

    websites = {
        "youtube": "https://www.youtube.com",
        "google maps": "https://maps.google.com",
        "maps": "https://maps.google.com",
        "google": "https://www.google.com",
        "wikipedia": "https://www.wikipedia.org",
        "amazon": "https://www.amazon.com",
        "instagram": "https://www.instagram.com",
        "facebook": "https://www.facebook.com",
        "twitter": "https://x.com",
        "x": "https://x.com",
        "linkedin": "https://www.linkedin.com",
        "github": "https://github.com",
        "reddit": "https://www.reddit.com",
        "netflix": "https://www.netflix.com",
        "spotify": "https://open.spotify.com",
    }

    # Exact application matching prevents accidental partial matches.
    if target in apps:
        try:
            subprocess.Popen([apps[target]], shell=False)
            return f"Opened {target}."
        except Exception as e:
            return f"Could not open {target}: {e}"

    # Exact website matching prevents incorrect URL construction.
    if target in websites:
        try:
            activate_edge()
            time.sleep(0.5)
            pyautogui.hotkey("ctrl", "t")
            time.sleep(0.3)
            pyautogui.write(websites[target], interval=0.01)
            pyautogui.press("enter")

            return f"Navigation requested: {target}."

        except Exception as e:
            return f"Could not navigate to {target}: {e}"

    return (
        f"I don't recognize '{target}'. "
        "Try YouTube, Google, Google Maps, Wikipedia, "
        "Amazon, GitHub, MS Paint, or Notepad."
    )

def handle_type(command):
    """Universal typing handler"""
    match = re.search(r'(?:type|write)\s+(.+)', command.lower())
    if match:
        text = match.group(1).strip()
        pyautogui.write(text, interval=0.02)
        return f"Typed: '{text}'"
    return "What would you like me to type?"

def handle_click(command):
    """Universal click handler"""
    if 'right' in command:
        pyautogui.click(button='right')
        return "Right clicked"
    elif 'double' in command:
        pyautogui.doubleClick()
        return "Double clicked"
    else:
        pyautogui.click()
        return "Clicked"

def handle_scroll(command):
    """Universal scroll handler"""
    if 'down' in command:
        pyautogui.scroll(-300)
        return "Scrolled down"
    elif 'up' in command:
        pyautogui.scroll(300)
        return "Scrolled up"
    else:
        pyautogui.scroll(-300)
        return "Scrolled"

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
    """Execute command using registry - universal dispatcher"""
    cmd_lower = command.lower()
    
    # Chat responses first
    if 'hello' in cmd_lower or 'hi' in cmd_lower:
        return "Hello! I'm your universal AI agent. I can open any app, navigate to any website, type, click, scroll, and fill forms. What would you like?"
    
    if 'help' in cmd_lower or 'what can you do' in cmd_lower:
        return f"I can help with: navigation, typing, clicking, scrolling. Registered commands: {list(COMMAND_REGISTRY.keys())}"
    
    # Check registry
    for pattern, entry in COMMAND_REGISTRY.items():
        if pattern in cmd_lower:
            return entry["handler"](command)
    
    # Try to extract action from natural language
    if 'scroll' in cmd_lower:
        return handle_scroll(command)
    if 'click' in cmd_lower:
        return handle_click(command)
    if 'type' in cmd_lower:
        return handle_type(command)
    if 'go to' in cmd_lower or 'open' in cmd_lower:
        return handle_navigate(command)
    
    return f"I heard '{command}'. Try 'go to youtube', 'type hello', 'scroll down', or 'click'."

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
        recognizer = sr.Recognizer()
        while self.listening:
            try:
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.3)
                    audio = recognizer.listen(source, timeout=2, phrase_time_limit=8)
                    command = recognizer.recognize_google(audio)
                    self.command_queue.put(command)
            except Exception as e:
                # Keep listening on errors
                pass
            time.sleep(0.05)
    
    def test_cmd(self):
        """Test with sample command"""
        self.command_queue.put("go to youtube")
    
    def check_queue(self):
        try:
            while True:
                command = self.command_queue.get_nowait()
                self.status_var.set(f"Heard: {command}")
                self.response_var.set("Executing...")
                try:
                    result = execute_command(command)
                    self.response_var.set(result)
                except Exception as e:
                    self.response_var.set(f"Error: {e}")
        except queue.Empty:
            pass
        self.root.after(100, self.check_queue)
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    agent = UniversalAgent()
    agent.run()