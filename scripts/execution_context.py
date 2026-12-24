#!/usr/bin/env python3
"""
Shared execution context for Mic-assistant.
Provides consistent state tracking across all agents.
"""
import time
from typing import Optional, Any


class ExecutionContext:
    """
    Shared execution context for tracking agent state.
    
    This replaces the duplicated context dictionaries in each agent
    with a single source of truth.
    """
    
    def __init__(self):
        self._state = {
            'last_action': None,
            'current_app': None,
            'current_website': None,
            'task_state': 'idle',
            'scroll_count': 0,
            'execution_history': [],
            'created_at': time.time(),
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a state value."""
        return self._state.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set a state value."""
        self._state[key] = value
    
    def update(self, updates: dict) -> None:
        """Update multiple state values."""
        self._state.update(updates)
    
    def record_action(self, action: str, result: Any = None) -> None:
        """
        Record an action in the execution history.
        
        Args:
            action: Action name
            result: Optional result dict
        """
        entry = {
            'action': action,
            'result': result,
            'timestamp': time.time(),
        }
        self._state['execution_history'].append(entry)
    
    def last_action(self) -> Optional[str]:
        """Get the last action name."""
        return self._state['last_action']
    
    def set_last_action(self, action: str) -> None:
        """Set the last action and record it."""
        self._state['last_action'] = action
        self.record_action(action)
    
    def current_app(self) -> Optional[str]:
        """Get the current application."""
        return self._state['current_app']
    
    def set_current_app(self, app: str) -> None:
        """Set the current application."""
        self._state['current_app'] = app
    
    def current_website(self) -> Optional[str]:
        """Get the current website."""
        return self._state['current_website']
    
    def set_current_website(self, site: str) -> None:
        """Set the current website."""
        self._state['current_website'] = site
    
    def task_state(self) -> str:
        """Get the current task state."""
        return self._state['task_state']
    
    def set_task_state(self, state: str) -> None:
        """Set the task state."""
        self._state['task_state'] = state
    
    def scroll_count(self) -> int:
        """Get the scroll count."""
        return self._state['scroll_count']
    
    def increment_scroll_count(self) -> int:
        """Increment and return the scroll count."""
        self._state['scroll_count'] += 1
        return self._state['scroll_count']
    
    def reset(self) -> None:
        """Reset context to initial state."""
        self._state = {
            'last_action': None,
            'current_app': None,
            'current_website': None,
            'task_state': 'idle',
            'scroll_count': 0,
            'execution_history': [],
            'created_at': time.time(),
        }
    
    def to_dict(self) -> dict:
        """Get a copy of the current state."""
        return dict(self._state)


# Global context instance for backward compatibility
_global_context = ExecutionContext()


def get_context() -> ExecutionContext:
    """Get the global execution context."""
    return _global_context


def reset_context() -> None:
    """Reset the global context."""
    _global_context.reset()


if __name__ == "__main__":
    # Test the execution context
    print("Testing execution_context.py")
    print("-" * 40)
    
    ctx = get_context()
    print(f"Initial state: {ctx.to_dict()}")
    
    ctx.set_last_action("navigate_youtube")
    ctx.set_current_website("youtube")
    ctx.increment_scroll_count()
    
    print(f"After actions: {ctx.to_dict()}")
    print(f"Last action: {ctx.last_action()}")
    print(f"Current website: {ctx.current_website()}")
    print(f"Scroll count: {ctx.scroll_count()}")