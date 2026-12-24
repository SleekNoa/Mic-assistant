#!/usr/bin/env python3
"""
Automation package for Mic-assistant.
Provides unified keyboard, mouse, and UI automation controllers.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from .keyboard_controller import KeyboardController, get_controller as get_keyboard
from .mouse_controller import MouseController, get_controller as get_mouse
from .screen_observer import ScreenObserver, get_observer
from .ocr_module import OCR, get_ocr

# Also export navigation utilities for convenience
from navigation_utils import (
    parse_youtube_intent,
    handle_youtube_intent,
    handle_navigate,
    open_url,
)

__all__ = [
    "KeyboardController",
    "MouseController",
    "ScreenObserver",
    "OCR",
    "get_keyboard",
    "get_mouse",
    "get_observer",
    "get_ocr",
    "parse_youtube_intent",
    "handle_youtube_intent",
    "handle_navigate",
    "open_url",
]