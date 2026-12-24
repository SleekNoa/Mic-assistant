#!/usr/bin/env python3
"""
Voice-controlled AI assistant chat bubble.
Ultra-responsive: listens for voice, executes mouse/keyboard actions instantly.
"""
import tkinter as tk
import time
import threading
import queue
import sys
import re

# Try to import speech recognition
try:
    import speech_recognition as sr
    VOICE_AVAILABLE = True
except ImportError:
    sr = None
    VOICE_AVAILABLE = False

try:
    from navigation_utils import (
        handle_navigate,
        handle_youtube_intent,
        activate_edge,
        get_title,
        get_pyautogui,
    )
except ImportError:
    from .navigation_utils import (
        handle_navigate,
        handle_youtube_intent,
        activate_edge,
        get_title,
        get_pyautogui,
    )

try:
    from command_actions import execute_desktop_action
except ImportError:
    from .command_actions import execute_desktop_action

try:
    from voice_command_router import is_command, execute_voice_input
except ImportError:
    from .voice_command_router import is_command, execute_voice_input


def get_chat_response(command):
    """Provide chat responses for general conversation."""
    cmd = command.casefold()
    
    if re.search(r"\b(hello|hi)\b", cmd):
        return "Hello! I'm your AI assistant with Skydive-style automation. I can chat with you AND control your computer! What would you like me to do?"
    elif "how are you" in cmd:
        return "I'm doing great! I'm ready to chat or help with automation. Try 'YouTube Rick Roll' or just ask me anything!"
    elif "what can you do" in cmd or re.search(r"\bhelp\b", cmd):
        return "I can chat with you AND control your computer! Commands: 'YouTube Rick Roll', 'Google Maps Cedar Rapids Airport', 'Amazon wireless mouse'. What do you need?"
    elif re.search(r"\bthank(s| you)?\b", cmd):
        return "You're welcome! I'm here whenever you need me - for chat or automation!"
    elif "stop" in cmd or "quit" in cmd:
        return "Stopping voice control. Click [MIC] to restart anytime!"
    elif "who are you" in cmd or "your name" in cmd:
        return "I'm your Skydive-style AI assistant - I can see your screen, chat with you, and control applications!"
    elif "weather" in cmd:
        return "I can check weather for you! Just give me a location name."
    elif re.search(r"\btime\b", cmd):
        return f"Current time: {time.strftime('%H:%M:%S')} - I'm ready to help!"
    else:
        return f"I heard '{command}' - I can chat with you or control your computer. What would you like me to do?"

def execute_mouse_keyboard_command(command):
    """Execute command using shared action handlers with feedback."""

    cmd = command.casefold().strip()
    chat = get_chat_response(command)

    # Use shared command_actions for all specialized actions
    result = execute_desktop_action(command)

    if result is not None:
        return f"{chat} | Status: {result}"

    # Use shared YouTube intent handler
    youtube_result = handle_youtube_intent(command)
    if youtube_result is not None:
        return f"{chat} | Status: {youtube_result}"

    # Generic navigation delegates to shared navigation handler
    if cmd.startswith(("open ", "go to ", "navigate to ")):
        nav_result = handle_navigate(command)
        if nav_result is not None:
            return f"{chat} | Status: {nav_result}"

    # Volume controls (use shared handler)
    if cmd in ("volume up", "turn up volume", "volume down", "turn down volume"):
        try:
            pyautogui = get_pyautogui()
            if "up" in cmd:
                pyautogui.press("volumeup", presses=5)
                return f"{chat} | Action: Volume increased."
            else:
                pyautogui.press("volumedown", presses=5)
                return f"{chat} | Action: Volume decreased."
        except Exception as exc:
            return f"{chat} | Error: {exc}"

    # Mouse position (use shared handler)
    if any(phrase in cmd for phrase in (
        "mouse position",
        "where is my mouse",
        "where is the mouse",
        "show mouse position"
    )):
        try:
            pyautogui = get_pyautogui()
            x, y = pyautogui.position()
            return f"{chat} | Action: Mouse at X:{x} Y:{y}"
        except Exception as exc:
            return f"{chat} | Error: {exc}"

    return chat

class VoiceChatBubble:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Voice AI")
        self.root.geometry("400x150+100+100")
        self.root.configure(bg='#2d2d2d')
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)
        
        self.listening = False
        self.command_queue = queue.Queue()
        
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
            text="Voice AI Assistant", 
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
        self.status_label.pack(expand=True, padx=20, pady=20)
        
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
        """Start/stop voice recognition."""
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
            self.status_var.set("Listening... speak now!")
            threading.Thread(target=self.listen_voice, daemon=True).start()
    
    def listen_voice(self):
        """Listen for voice command - continuously while listening is True."""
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
        """Check for new commands."""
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
                self.response_var.set("Executing...")
                try:
                    result = execute_mouse_keyboard_command(command)
                    self.response_var.set(result)
                except Exception as e:
                    self.response_var.set(f"Execution error: {type(e).__name__}: {e}")
        except queue.Empty:
            pass
        self.root.after(100, self.check_queue)
        
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = VoiceChatBubble()
    app.run()