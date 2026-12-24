#!/usr/bin/env python3
"""
Voice-controlled AI assistant chat bubble.
Ultra-responsive: listens for voice, executes mouse/keyboard actions instantly.
"""
import tkinter as tk
import subprocess
import time
import win32gui
import win32con
import threading
import queue
import sys

# Try to import speech recognition
try:
    import speech_recognition as sr
    VOICE_AVAILABLE = True
except ImportError:
    VOICE_AVAILABLE = False
    print("[WARN] SpeechRecognition not installed. Run: pip install SpeechRecognition pyaudio")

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

def get_chat_response(command):
    """Provide chat responses for general conversation."""
    cmd = command.lower()
    
    if 'hello' in cmd or 'hi' in cmd:
        return "Hello! I'm your AI assistant with Skydive-style automation. I can chat with you AND control your computer! What would you like me to do?"
    elif 'how are you' in cmd:
        return "I'm doing great! I'm ready to chat or help with automation. Try 'YouTube Rick Roll' or just ask me anything!"
    elif 'what can you do' in cmd or 'help' in cmd:
        return "I can chat with you AND control your computer! Commands: 'YouTube Rick Roll', 'Google Maps Cedar Rapids Airport', 'Amazon wireless mouse'. What do you need?"
    elif 'thank' in cmd:
        return "You're welcome! I'm here whenever you need me - for chat or automation!"
    elif 'stop' in cmd or 'quit' in cmd:
        return "Stopping voice control. Click [MIC] to restart anytime!"
    elif 'who are you' in cmd or 'your name' in cmd:
        return "I'm your Skydive-style AI assistant - I can see your screen, chat with you, and control applications!"
    elif 'weather' in cmd:
        return "I can check weather for you! Just give me a location name."
    elif 'time' in cmd:
        return f"Current time: {time.strftime('%H:%M:%S')} - I'm ready to help!"
    else:
        return f"I heard '{command}' - I can chat with you or control your computer. What would you like me to do?"

def execute_mouse_keyboard_command(command):
    """Execute command using mouse-keyboard skill tools with feedback."""
    cmd = command.lower()

    try:
        import pyautogui
        sw, sh = pyautogui.size()
        pya_available = True
    except ImportError:
        return "Error: pyautogui not available"
    except Exception:
        sw, sh = 1920, 1200
        pya_available = True

    # First provide chat response
    chat = get_chat_response(command)

    # Specialized website actions must run BEFORE generic navigation.
    import urllib.parse

    # YouTube search
    if "rick roll" in cmd and "youtube" in cmd:
        search_url = (
            "https://www.youtube.com/results?search_query="
            + urllib.parse.quote_plus("rick roll")
        )

        activate_edge()
        pyautogui.hotkey('ctrl', 't')
        time.sleep(0.3)
        pyautogui.write(search_url, interval=0.005)
        pyautogui.press('enter')

        return (
            f"{chat} | Status: Opened YouTube search results. "
            "Video playback has not been verified."
        )

    # Amazon product search
    if "amazon" in cmd and "mouse" in cmd:
        search_url = (
            "https://www.amazon.com/s?k="
            + urllib.parse.quote_plus("wireless mouse")
        )

        activate_edge()
        pyautogui.hotkey('ctrl', 't')
        time.sleep(0.3)
        pyautogui.write(search_url, interval=0.005)
        pyautogui.press('enter')

        return f"{chat} | Status: Requested Amazon wireless mouse search."

    # Wikipedia article search
    if "wikipedia" in cmd and "ada lovelace" in cmd:
        search_url = (
            "https://en.wikipedia.org/wiki/Special:Search?search="
            + urllib.parse.quote_plus("Ada Lovelace")
        )

        activate_edge()
        pyautogui.hotkey('ctrl', 't')
        time.sleep(0.3)
        pyautogui.write(search_url, interval=0.005)
        pyautogui.press('enter')

        return f"{chat} | Status: Requested Wikipedia Ada Lovelace search."

    # Delegate all normal navigation to the universal handler.
    from universal_agent import handle_navigate

    navigation_result = handle_navigate(command)

    if navigation_result is not None:
        return f"{chat} | Status: {navigation_result}"

    # Volume controls
    if "volume up" in cmd:
        pyautogui.press("volumeup", presses=5)
        return f"{chat} | Action: Volume increased"

    elif "volume down" in cmd:
        pyautogui.press("volumedown", presses=5)
        return f"{chat} | Action: Volume decreased"

    # Require an actual mouse-position request.
    elif any(phrase in cmd for phrase in [
        "mouse position",
        "where is my mouse",
        "where is the mouse",
        "show mouse position"
    ]):
        x, y = pyautogui.position()
        return f"{chat} | Action: Mouse at X:{x} Y:{y}"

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
        recognizer = sr.Recognizer()
        while self.listening:
            try:
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.3)
                    audio = recognizer.listen(source, timeout=2, phrase_time_limit=8)
                    command = recognizer.recognize_google(audio)
                    self.command_queue.put(command)
            except sr.WaitTimeoutError:
                pass  # Silent timeout, keep listening
            except sr.UnknownValueError:
                self.command_queue.put("Error: Could not understand audio")
            except Exception as e:
                pass  # Silent error, keep listening
            time.sleep(0.05)
    
    def check_queue(self):
        """Check for new commands."""
        try:
            while True:
                command = self.command_queue.get_nowait()
                self.status_var.set(f"Heard: {command}")
                self.response_var.set("Executing...")
                result = execute_mouse_keyboard_command(command)
                self.response_var.set(result)
        except queue.Empty:
            pass
        self.root.after(100, self.check_queue)
        
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = VoiceChatBubble()
    app.run()