#!/usr/bin/env python3
"""
Automation package for Mic-assistant.
Provides unified keyboard, mouse, and UI automation controllers.
"""

from .keyboard_controller import KeyboardController, get_controller as get_keyboard
from .mouse_controller import MouseController, get_controller as get_mouse

__all__ = [
    "KeyboardController",
    "MouseController",
    "get_keyboard",
    "get_mouse",
]