#!/usr/bin/env python3
"""
Intelligent conversational agent with context awareness.
Maintains state and understands follow-up commands naturally.
"""
import tkinter as tk
import time
import win32gui
import win32con
import threading
import queue
import re

try:
    import pyautogui
    import speech_recognition as sr
    VOICE_AVAILABLE = True
except ImportError:
    VOICE_AVAILABLE = False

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

class IntelligentAgent:
    def __init__(self):
        self.context = {
            'last_action': None,
            'current_app': None,
            'task_state': 'idle',
            'scroll_count': 0
        }
    
    def interpret(self, command):
        """Intelligently interpret commands with context awareness."""
        cmd = command.lower().strip()
        
        # Context-aware follow-ups
        if cmd in ['more', 'more please', 'keep going', 'continue']:
            return self._handle_continue()
        
        if cmd in ['again', 'do it again', 'repeat']:
            return self._handle_repeat()
        
        if cmd in ['stop', 'wait', 'hold on', 'pause']:
            return self._handle_stop()
        
        # Scroll commands
        if 'scroll' in cmd:
            return self._handle_scroll(cmd)
        
        # Click commands
        if any(x in cmd for x in ['click', 'press', 'tap']):
            return self._handle_click(cmd)
        
        # Type commands
        if 'type' in cmd:
            return self._handle_type(cmd)
        
        # Navigation commands
        if any(x in cmd for x in ['open', 'go to', 'navigate']):
            result = self._handle_navigation(cmd)
            if result is not None:
                return result
        
        # Volume commands
        if 'volume' in cmd:
            return self._handle_volume(cmd)
        
        # Mouse position - require specific phrases to avoid false triggers
        if any(phrase in cmd for phrase in [
            "mouse position", "where is my mouse", "where is the mouse", "show mouse position"
        ]):
            return self._handle_position()
        
        # Default chat response
        return self._chat_response(command)
    
    def _handle_continue(self):
        """Handle 'more' type commands based on context."""
        last = self.context['last_action']
        
        if last == 'scroll_down':
            pyautogui.scroll(-300)
            self.context['scroll_count'] += 1
            return f"Scrolled down again ({self.context['scroll_count']} times total)"
        
        elif last == 'scroll_up':
            pyautogui.scroll(300)
            return "Scrolled up again"
        
        elif last == 'typing':
            pyautogui.typewrite(" ", interval=0.02)
            return "Added space"
        
        else:
            # Default: scroll down
            pyautogui.scroll(-300)
            self.context['last_action'] = 'scroll_down'
            self.context['scroll_count'] += 1
            return "Scrolled down - say 'more' to continue scrolling"
    
    def _handle_repeat(self):
        """Repeat last action."""
        last = self.context['last_action']
        return self.interpret(f"repeat {last}")
    
    def _handle_stop(self):
        """Stop current task."""
        self.context['task_state'] = 'idle'
        return "Stopped. What would you like me to do next?"
    
    def _handle_scroll(self, cmd):
        """Handle scroll commands."""
        if 'down' in cmd:
            pyautogui.scroll(-300)
            self.context['last_action'] = 'scroll_down'
            self.context['scroll_count'] += 1
            return "Scrolled down - say 'more' to scroll again"
        elif 'up' in cmd:
            pyautogui.scroll(300)
            self.context['last_action'] = 'scroll_up'
            return "Scrolled up"
        else:
            pyautogui.scroll(-300)
            self.context['last_action'] = 'scroll_down'
            self.context['scroll_count'] += 1
            return "Scrolled - say 'more' for more scrolling"
    
    def _handle_click(self, cmd):
        """Handle click commands."""
        if 'right' in cmd:
            pyautogui.click(button='right')
            self.context['last_action'] = 'right_click'
            return "Right clicked"
        elif 'double' in cmd:
            pyautogui.doubleClick()
            self.context['last_action'] = 'double_click'
            return "Double clicked"
        else:
            pyautogui.click()
            self.context['last_action'] = 'click'
            return "Clicked - say 'again' to click again"
    
    def _handle_type(self, cmd):
        """Handle type commands."""
        # Extract text after 'type'
        match = re.search(r'type\s+(.+)', cmd)
        if match:
            text = match.group(1)
            pyautogui.typewrite(text, interval=0.02)
            self.context['last_action'] = 'typing'
            return f"Typed: '{text}'"
        else:
            self.context['last_action'] = 'typing'
            return "What would you like me to type?"
    
    def _handle_navigation(self, cmd):
        """Use the universal navigation handler and synchronize agent context."""

        from universal_agent import handle_navigate

        result = handle_navigate(cmd)

        if result is None:
            return None

        if result.startswith("Navigation requested:"):
            site = result.replace("Navigation requested:", "").strip().rstrip(".")

            self.context["last_action"] = f"navigate_{site}"
            self.context["current_app"] = site

        elif result.startswith("Opened "):
            app = result.replace("Opened ", "").rstrip(".")
            self.context["last_action"] = f"open_{app}"
            self.context["current_app"] = app

        return result
    
    def _handle_volume(self, cmd):
        """Handle volume commands."""
        if 'up' in cmd:
            pyautogui.press('volumeup', presses=5)
            self.context['last_action'] = 'volume_up'
            return "Volume up"
        elif 'down' in cmd:
            pyautogui.press('volumedown', presses=5)
            self.context['last_action'] = 'volume_down'
            return "Volume down"
        else:
            return "Say 'volume up' or 'volume down'"
    
    def _handle_position(self):
        """Report mouse position."""
        x, y = pyautogui.position()
        self.context['last_action'] = 'position'
        return f"Mouse is at X:{x} Y:{y}"

    def _chat_response(self, command):
        """Default chat response."""
        cmd = command.lower()

        if 'hello' in cmd or 'hi' in cmd:
            return "Hello! I'm your AI agent. I can control your computer. Try 'open YouTube' or 'scroll down'."
        elif 'how are you' in cmd:
            return "I'm ready to help! What would you like me to do?"
        elif 'what can you do' in cmd:
            return "I can open apps, scroll, click, type, control volume, and more! Just ask naturally."
        elif 'thank' in cmd:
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
        recognizer = sr.Recognizer()
        while self.listening:
            try:
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.3)
                    audio = recognizer.listen(source, timeout=2, phrase_time_limit=8)
                    command = recognizer.recognize_google(audio)
                    self.command_queue.put(command)
            except sr.WaitTimeoutError:
                pass
            except Exception:
                pass
            time.sleep(0.05)
    
    def check_queue(self):
        try:
            while True:
                command = self.command_queue.get_nowait()
                self.status_var.set(f"Heard: {command}")
                self.response_var.set("Thinking...")
                result = self.agent.interpret(command)
                self.response_var.set(result)
        except queue.Empty:
            pass
        self.root.after(100, self.check_queue)
        
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = VoiceAgent()
    app.run()