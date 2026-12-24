#!/usr/bin/env python3
"""
Simple visible voice agent - guaranteed to show window.
"""
import tkinter as tk
import time
import threading

def simple_window():
    root = tk.Tk()
    root.title("AI Agent")
    root.geometry("400x200+200+200")
    root.configure(bg='lightblue')
    
    tk.Label(root, text="AI AGENT RUNNING", font=('Arial', 16, 'bold'), bg='lightblue').pack(pady=20)
    tk.Label(root, text="Click MIC and speak!", bg='lightblue').pack()
    tk.Label(root, text="Try: 'go to Instagram'", bg='lightblue').pack(pady=10)
    
    print("Window visible at 200,200")
    root.mainloop()

if __name__ == "__main__":
    simple_window()