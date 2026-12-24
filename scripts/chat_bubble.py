#!/usr/bin/env python3
"""
Animated chat bubble with stop/play button.
Displays chat responses as floating bubbles on screen.
"""
import tkinter as tk
import time
import random

class ChatBubble:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("AI Assistant")
        self.root.geometry("400x600+100+100")
        self.root.configure(bg='#2d2d2d')
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)
        
        self.animating = True
        self.bubbles = []
        
        # Control frame
        control_frame = tk.Frame(self.root, bg='#404040', height=40)
        control_frame.pack(fill='x', padx=5, pady=5)
        
        self.play_btn = tk.Button(
            control_frame, 
            text="[||]", 
            command=self.toggle_animation,
            bg='#505050', 
            fg='white',
            font=('Arial', 10),
            width=4
        )
        self.play_btn.pack(side='left', padx=5)
        
        tk.Label(
            control_frame, 
            text="AI Assistant", 
            bg='#404040', 
            fg='white',
            font=('Arial', 10, 'bold')
        ).pack(side='left', padx=10)
        
        # Chat display
        self.chat_frame = tk.Frame(self.root, bg='#2d2d2d')
        self.chat_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Input area
        input_frame = tk.Frame(self.root, bg='#2d2d2d')
        input_frame.pack(fill='x', padx=10, pady=10)
        
        self.input_var = tk.StringVar()
        entry = tk.Entry(
            input_frame, 
            textvariable=self.input_var,
            bg='#404040', 
            fg='white',
            font=('Arial', 10)
        )
        entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        entry.bind('<Return>', self.send_message)
        
        send_btn = tk.Button(
            input_frame, 
            text="Send", 
            command=self.send_message,
            bg='#505050', 
            fg='white'
        )
        send_btn.pack(side='right')
        
        self.animate()
        
    def toggle_animation(self):
        self.animating = not self.animating
        self.play_btn.config(text="[>]" if not self.animating else "[||]")
        if self.animating:
            self.animate()
            
    def animate(self):
        if self.animating:
            colors = ['#3a3a3a', '#2d2d2d', '#353535']
            self.root.configure(bg=random.choice(colors))
            self.root.after(1000, self.animate)
            
    def send_message(self, event=None):
        msg = self.input_var.get().strip()
        if not msg:
            return
            
        self.add_bubble(f"You: {msg}", user=True)
        self.input_var.set("")
        
        response = self.get_ai_response(msg)
        self.add_bubble(f"AI: {response}", user=False)
        
    def get_ai_response(self, msg):
        msg_lower = msg.lower()
        if 'hello' in msg_lower or 'hi' in msg_lower:
            return "Hello! I'm your AI assistant."
        elif 'time' in msg_lower:
            return f"Current time: {time.strftime('%H:%M:%S')}"
        elif 'weather' in msg_lower:
            return "I can check weather for any location!"
        elif 'help' in msg_lower:
            return "Ask me anything - I respond quickly!"
        else:
            return f"Got it: '{msg[:30]}...' - How else can I help?"
            
    def add_bubble(self, text, user=False):
        bubble = tk.Frame(
            self.chat_frame, 
            bg='#0078d7' if user else '#404040',
            padx=10, 
            pady=5
        )
        
        label = tk.Label(
            bubble, 
            text=text,
            bg='#0078d7' if user else '#404040',
            fg='white',
            font=('Arial', 9),
            wraplength=300,
            justify='left'
        )
        label.pack()
        
        if user:
            bubble.pack(anchor='e', pady=2)
        else:
            bubble.pack(anchor='w', pady=2)
            
        self.bubbles.append(bubble)
        
        if len(self.bubbles) > 10:
            old = self.bubbles.pop(0)
            old.destroy()
            
        self.chat_frame.update_idletasks()
        
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = ChatBubble()
    app.run()