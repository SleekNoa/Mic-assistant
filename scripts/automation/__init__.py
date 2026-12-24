#!/usr/bin/env python3
"""
Automation package for Mic-assistant.
Provides unified keyboard, mouse, and UI automation controllers.
"""

from .keyboard_controller import KeyboardController, get_controller as get_keyboard
from .mouse_controller import MouseController, get_controller as get_mouse
from .screen_observer import ScreenObserver, get_observer
from .ocr_module import OCR, get_ocr

__all__ = [
    "KeyboardController",
    "MouseController",
    "ScreenObserver",
    "OCR",
    "get_keyboard",
    "get_mouse",
    "get_observer",
    "get_ocr",
]