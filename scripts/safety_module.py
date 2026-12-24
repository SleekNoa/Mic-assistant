#!/usr/bin/env python3
"""
Safety Module - Permission checking and audit logging for Mic-assistant.
Provides safety layer for consequential actions.
"""
import time
import json
from datetime import datetime
from pathlib import Path

# Emergency stop flag (can be set externally to halt execution)
_emergency_stop = False

# Audit log file
AUDIT_LOG_FILE = Path(__file__).parent / "audit_log.json"


def reset_emergency_stop():
    """Reset the emergency stop flag."""
    global _emergency_stop
    _emergency_stop = False


def check_emergency_stop():
    """Check if emergency stop has been triggered."""
    return _emergency_stop


def trigger_emergency_stop():
    """Trigger emergency stop - halts all automation."""
    global _emergency_stop
    _emergency_stop = True
    log_action("EMERGENCY_STOP", {"timestamp": datetime.now().isoformat()})
    return {"status": "stopped", "message": "Emergency stop triggered"}


# Action permission levels
PERMISSION_LEVELS = {
    # Safe actions (no confirmation needed)
    "navigate": "safe",
    "navigate_command": "safe",
    "scroll": "safe",
    "volume_up": "safe",
    "volume_down": "safe",
    "volume_mute": "safe",
    "mouse_position": "safe",
    "get_position": "safe",
    "get_title": "safe",
    "observe": "safe",

    # Actions requiring confirmation
    "click": "confirm",
    "double_click": "confirm",
    "right_click": "confirm",
    "type": "confirm",
    "paste": "confirm",
    "press": "confirm",
    "hotkey": "confirm",
    "drag": "confirm",

    # High-risk actions (always require confirmation)
    "map_zoom": "high_risk",
    "delete": "high_risk",
    "submit": "high_risk",
    "purchase": "high_risk",
    "close_window": "high_risk",
}


def get_permission_level(action):
    """Get the permission level for an action."""
    return PERMISSION_LEVELS.get(action, "unknown")


def is_action_safe(action):
    """Check if an action is safe without confirmation."""
    return get_permission_level(action) == "safe"


def is_action_confirm(action):
    """Check if an action requires confirmation."""
    return get_permission_level(action) == "confirm"


def is_action_high_risk(action):
    """Check if an action is high risk."""
    return get_permission_level(action) == "high_risk"


def log_action(action, details=None):
    """
    Log an action to the audit log.

    Args:
        action: The action name
        details: Optional dict with action details
    """
    entry = {
        "timestamp": datetime.now().isoformat(),
        "action": action,
        "details": details or {},
    }

    try:
        # Read existing log
        if AUDIT_LOG_FILE.exists():
            with open(AUDIT_LOG_FILE, "r") as f:
                try:
                    log = json.load(f)
                except json.JSONDecodeError:
                    log = []
        else:
            log = []

        # Append entry
        log.append(entry)

        # Write log (keep last 100 entries)
        with open(AUDIT_LOG_FILE, "w") as f:
            json.dump(log[-100:], f, indent=2)

    except Exception:
        pass  # Fail silently for logging

    return entry


def get_audit_log(limit=50):
    """Get recent audit log entries."""
    try:
        if AUDIT_LOG_FILE.exists():
            with open(AUDIT_LOG_FILE, "r") as f:
                return json.load(f)[-limit:]
    except Exception:
        pass
    return []


def clear_audit_log():
    """Clear the audit log."""
    try:
        if AUDIT_LOG_FILE.exists():
            AUDIT_LOG_FILE.unlink()
    except Exception:
        pass
    return {"status": "cleared"}


def authorize_action(action, params=None):
    """
    Check if an action is authorized.

    Returns dict with authorization status.
    """
    if check_emergency_stop():
        return {
            "status": "denied",
            "reason": "Emergency stop is active",
        }

    level = get_permission_level(action)

    if level == "safe":
        return {
            "status": "authorized",
            "action": action,
            "level": level,
        }

    if level == "confirm":
        return {
            "status": "confirm_required",
            "action": action,
            "level": level,
            "message": f"Action '{action}' requires confirmation.",
        }

    if level == "high_risk":
        return {
            "status": "confirm_required",
            "action": action,
            "level": level,
            "message": f"High-risk action '{action}' requires explicit confirmation.",
        }

    return {
        "status": "unknown",
        "action": action,
        "reason": "Unknown action type",
    }


def require_confirmation(action, params=None):
    """
    Require user confirmation before proceeding.

    In a full implementation, this would show a dialog or wait for voice confirmation.
    For now, returns a confirmation request dict.
    """
    return {
        "status": "confirmation_pending",
        "action": action,
        "params": params,
        "message": f"Please confirm: {action}",
    }


if __name__ == "__main__":
    print("Testing safety_module.py")
    print("-" * 40)

    # Test permission levels
    print("Permission levels:")
    print(f"  click -> {get_permission_level('click')}")
    print(f"  navigate -> {get_permission_level('navigate')}")
    print(f"  volume_up -> {get_permission_level('volume_up')}")
    print(f"  map_zoom -> {get_permission_level('map_zoom')}")

    # Test authorization
    print("\nAuthorization checks:")
    print(f"  click: {authorize_action('click')}")
    print(f"  navigate: {authorize_action('navigate')}")

    # Test logging
    print("\nAudit log:")
    log_action("test_action", {"test": True})
    log = get_audit_log(5)
    print(f"  Last 5 entries: {len(log)}")

    print("\nSafety module ready!")