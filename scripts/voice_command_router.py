#!/usr/bin/env python3
"""
Voice Command Router - Distinguishes commands from dictation.
Provides command mode and dictation mode for voice interaction.
"""
import re

try:
    from navigation_utils import (
        handle_navigate,
        handle_youtube_intent,
        open_url,
    )
except ImportError:
    from .navigation_utils import (
        handle_navigate,
        handle_youtube_intent,
        open_url,
    )

try:
    from command_actions import execute_desktop_action
except ImportError:
    from .command_actions import execute_desktop_action


# Command patterns that should trigger automation
COMMAND_PATTERNS = [
    # Navigation commands
    r"^(?:go to|open|navigate to)\s+",
    r"^(?:please\s+)?(?:go to|open|navigate to)\s+",
    # Action commands
    r"^(?:type|write)\s+",
    r"^(?:click|press|tap)\b",
    r"^(?:scroll\s+)?(?:up|down)\b",
    r"^(?:volume\s+)?(?:up|down|mute)\b",
    r"^(?:mouse\s+position|where\s+is\s+(?:my\s+)?mouse)\b",
    # YouTube commands
    r"^youtube\s+",
    r"^(?:search\s+youtube\s+for|rick\s+roll\s+on\s+youtube)\b",
    r"^(?:go to|open)\s+.+\s+youtube\b",
    # Maps commands
    r"^(?:go to|open|google)\s+maps\b",
    r"(?<=maps).*cedar\s+rapids|airport",
    # Wikipedia commands
    r"^(?:go to|open|search)\s+wikipedia\b",
    # Amazon commands
    r"^(?:go to|open|search)\s+amazon\b",
    r"amazon.*mouse",
]


def is_command(text):
    """
    Determine if text is a command or dictation.

    Commands: "go to youtube", "type hello", "click"
    Dictation: "The meeting is at 3pm", "Hello world"

    Returns True if text appears to be a command.
    """
    text_lower = text.casefold().strip()

    # Check against command patterns
    for pattern in COMMAND_PATTERNS:
        if re.search(pattern, text_lower):
            return True

    # Check for specific action words at start
    action_words = [
        "click", "scroll", "type", "press", "tap",
        "volume", "mouse", "youtube", "maps", "wikipedia", "amazon"
    ]

    first_word = text_lower.split()[0] if text_lower.split() else ""
    if first_word in action_words:
        return True

    return False


def execute_voice_input(text, command_mode=True):
    """
    Execute voice input in appropriate mode.

    Args:
        text: The transcribed voice text
        command_mode: If True, treat as command; if False, treat as dictation

    Returns:
        dict with result and mode info
    """
    text = text.strip()

    if command_mode and is_command(text):
        # Execute as command
        try:
            result = execute_desktop_action(text)
            if result is None:
                # Try navigation handler
                result = handle_navigate(text)
                if result is None:
                    result = handle_youtube_intent(text)
                    if result is None:
                        return {
                            "mode": "command",
                            "status": "unsupported",
                            "text": text,
                            "result": "I don't recognize that command.",
                        }
            return {
                "mode": "command",
                "status": "requested",
                "text": text,
                "result": result,
            }
        except Exception as exc:
            return {
                "mode": "command",
                "status": "error",
                "text": text,
                "result": f"Command error: {exc}",
            }
    else:
        # Treat as dictation - return text for typing
        return {
            "mode": "dictation",
            "status": "dictation",
            "text": text,
            "result": f"Dictation mode: '{text}'",
        }


def start_dictation_mode():
    """
    Enter dictation mode - all voice input becomes text to type.
    """
    return {
        "mode": "dictation",
        "status": "active",
        "message": "Dictation mode active. Say text to type, or 'stop dictation' to exit.",
    }


def stop_dictation_mode():
    """
    Exit dictation mode - return to command mode.
    """
    return {
        "mode": "command",
        "status": "active",
        "message": "Command mode active. Say commands like 'go to youtube' or 'type hello'.",
    }


if __name__ == "__main__":
    print("Testing voice_command_router.py")
    print("-" * 40)

    test_inputs = [
        "go to youtube",
        "The meeting is scheduled for Thursday",
        "type hello world",
        "Hello my name is Noah",
        "click",
        "click the button",
        "volume up",
        "This is a test of dictation",
    ]

    for text in test_inputs:
        is_cmd = is_command(text)
        print(f"{text!r}")
        print(f"  -> is_command: {is_cmd}")
        result = execute_voice_input(text, command_mode=True)
        print(f"  -> mode: {result['mode']}, status: {result['status']}")
        print()