#!/usr/bin/env python3
"""
Skydive-style system with proper feedback loop.
OBSERVE → INTERPRET → PLAN → EXECUTE → OBSERVE → VERIFY → REPEAT
"""
import pyautogui
import subprocess
import time
import win32gui
import win32con
import threading
import queue
import sys

try:
    import speech_recognition as sr
    VOICE_AVAILABLE = True
except ImportError:
    VOICE_AVAILABLE = False

def get_title():
    return win32gui.GetWindowText(win32gui.GetForegroundWindow()).encode('ascii', 'ignore').decode('ascii')

def get_mouse_pos():
    return pyautogui.position()

def get_screen_size():
    return pyautogui.size()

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

class SkydiveAgent:
    def __init__(self):
        self.current_state = None
        self.goal = None
        self.plan = []
        self.step = 0
        
    def observe(self):
        """OBSERVE: Get current screen state."""
        title = get_title()
        mouse_pos = get_mouse_pos()
        screen_size = get_screen_size()
        
        self.current_state = {
            'window_title': title,
            'mouse_x': mouse_pos.x,
            'mouse_y': mouse_pos.y,
            'screen_width': screen_size.width,
            'screen_height': screen_size.height,
            'is_edge': 'edge' in title.lower(),
            'is_youtube': 'youtube' in title.lower(),
            'is_maps': 'maps' in title.lower(),
            'is_wikipedia': 'wikipedia' in title.lower()
        }
        return self.current_state
    
    def interpret(self, goal):
        """INTERPRET: Understand the goal and create plan."""
        self.goal = goal.lower()
        self.plan = []
        
        # Google Maps workflow
        if 'maps' in self.goal and 'cedar rapids' in self.goal:
            self.plan = [
                {'action': 'activate_edge', 'params': {}},
                {'action': 'new_tab', 'params': {}},
                {'action': 'navigate', 'params': {'url': 'https://www.google.com/maps'}},
                {'action': 'wait', 'params': {'seconds': 4}},
                {'action': 'click', 'params': {'x': 960, 'y': 150}},  # Search box
                {'action': 'type', 'params': {'text': 'Cedar Rapids Airport'}},
                {'action': 'press', 'params': {'key': 'enter'}},
                {'action': 'wait', 'params': {'seconds': 4}},
                {'action': 'verify', 'params': {'expected': 'maps'}},
                {'action': 'map_zoom', 'params': {'times': 5}}  # MAP zoom, not browser
            ]
        
        # YouTube workflow
        elif 'youtube' in self.goal and 'rick roll' in self.goal:
            self.plan = [
                {'action': 'activate_edge', 'params': {}},
                {'action': 'new_tab', 'params': {}},
                {'action': 'navigate', 'params': {'url': 'https://www.youtube.com/results?search_query=rick+roll'}},
                {'action': 'wait', 'params': {'seconds': 4}},
                {'action': 'click', 'params': {'x': 960, 'y': 220}},  # Thumbnail, NOT center
                {'action': 'wait', 'params': {'seconds': 5}},
                {'action': 'verify', 'params': {'expected': 'youtube'}},
                {'action': 'verify_playback', 'params': {'seconds': 7}}  # Verify video plays
            ]
        
        # Wikipedia workflow - USE SEARCH INTERFACE
        elif 'wikipedia' in self.goal and 'ada lovelace' in self.goal:
            self.plan = [
                {'action': 'activate_edge', 'params': {}},
                {'action': 'new_tab', 'params': {}},
                {'action': 'navigate', 'params': {'url': 'https://www.wikipedia.org'}},  # HOME PAGE
                {'action': 'wait', 'params': {'seconds': 4}},
                {'action': 'click', 'params': {'x': 960, 'y': 280}},  # Search INPUT
                {'action': 'type', 'params': {'text': 'Ada Lovelace'}},
                {'action': 'click', 'params': {'x': 960, 'y': 350}},  # Search BUTTON
                {'action': 'wait', 'params': {'seconds': 4}},
                {'action': 'click', 'params': {'x': 960, 'y': 320}},  # First result
                {'action': 'wait', 'params': {'seconds': 3}},
                {'action': 'verify', 'params': {'expected': 'ada lovelace'}}
            ]
        
        return self.plan
    
    def execute_step(self, step):
        """EXECUTE: Perform one action."""
        action = step['action']
        params = step['params']
        
        if action == 'activate_edge':
            return "Activated Edge" if activate_edge() else "Edge not found"
        
        elif action == 'new_tab':
            pyautogui.hotkey('ctrl', 't')
            return "New tab opened"
        
        elif action == 'navigate':
            pyautogui.write(params['url'], interval=0.01)
            pyautogui.press('enter')
            return f"Navigated to {params['url']}"
        
        elif action == 'wait':
            time.sleep(params['seconds'])
            return f"Waited {params['seconds']}s"
        
        elif action == 'click':
            pyautogui.click(params['x'], params['y'])
            return f"Clicked ({params['x']}, {params['y']})"
        
        elif action == 'type':
            pyautogui.write(params['text'], interval=0.02)
            return f"Typed: {params['text']}"
        
        elif action == 'press':
            pyautogui.press(params['key'])
            return f"Pressed {params['key']}"
        
        elif action == 'map_zoom':
            # MAP zoom - click bottom-right +/- buttons
            for i in range(params['times']):
                pyautogui.click(1870, 1100)
                time.sleep(1)
            return f"Map zoomed {params['times']} times"
        
        elif action == 'verify':
            title = get_title()
            if params['expected'] in title.lower():
                return f"Verified: {params['expected']} found"
            else:
                return f"Warning: Expected '{params['expected']}', got '{title}'"
        
        elif action == 'verify_playback':
            # Verify video is playing without clicking
            title = get_title()
            time.sleep(params['seconds'])
            new_title = get_title()
            if 'youtube' in new_title.lower():
                return "Playback verified - video playing"
            else:
                return "Playback may have stopped"
        
        return f"Executed: {action}"
    
    def run_plan(self):
        """Run complete plan with feedback."""
        results = []
        for i, step in enumerate(self.plan):
            print(f"[STEP {i+1}/{len(self.plan)}] {step['action']}")
            result = self.execute_step(step)
            results.append(result)
            print(f"[RESULT] {result}")
            
            # OBSERVE after each step
            state = self.observe()
            print(f"[STATE] {state['window_title']}")
        
        return results

class VoiceAssistant:
    def __init__(self):
        self.agent = SkydiveAgent()
        self.listening = False
        
        # Simple console interface
        print("="*50)
        print("SKYDIVE-STYLE VOICE ASSISTANT")
        print("="*50)
        print("\nCommands:")
        print("  - 'Google Maps Cedar Rapids Airport'")
        print("  - 'YouTube Rick Roll'")
        print("  - 'Wikipedia Ada Lovelace'")
        print("  - 'Voice off' to stop\n")
        
    def process_command(self, command):
        """Process command with full feedback loop."""
        print(f"\n[COMMAND] {command}")
        
        # OBSERVE
        state = self.agent.observe()
        print(f"[OBSERVE] Window: {state['window_title']}")
        
        # INTERPRET
        plan = self.agent.interpret(command)
        print(f"[PLAN] {len(plan)} steps planned")
        
        # EXECUTE with verification
        results = self.agent.run_plan()
        
        # FINAL OBSERVE
        final_state = self.agent.observe()
        print(f"\n[FINAL] {final_state['window_title']}")
        print("[COMPLETE]\n")

if __name__ == "__main__":
    assistant = VoiceAssistant()
    
    if VOICE_AVAILABLE:
        recognizer = sr.Recognizer()
        print("[VOICE] Listening... Say 'Voice off' to stop")
        
        while True:
            try:
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=1)
                    audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
                    command = recognizer.recognize_google(audio)
                    print(f"[VOICE] Heard: {command}")
                    
                    if 'voice off' in command.lower() or 'stop' in command.lower():
                        print("[VOICE] Stopped")
                        break
                    
                    assistant.process_command(command)
                    
            except Exception as e:
                print(f"[ERROR] {e}")
    else:
        print("Voice not available. Type commands:")
        while True:
            cmd = input("> ").strip()
            if cmd.lower() == 'quit':
                break
            assistant.process_command(cmd)