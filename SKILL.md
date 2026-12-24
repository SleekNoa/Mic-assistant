---
name: mouse-keyboard-interaction
description: Precise Windows mouse and keyboard automation tools. Execute exact coordinates, verify each action, follow specified workflows. Use to control GUI applications with pixel-perfect accuracy.
---

# Mouse and Keyboard Interaction

## Core Tools (Use These Directly)

### PowerShell (Native - No Dependencies)

```powershell
# Move mouse
powershell -ExecutionPolicy Bypass -File scripts\mouse_move.ps1 -X 960 -Y 540

# Click at position
powershell -ExecutionPolicy Bypass -File scripts\mouse_click.ps1 -X 960 -Y 540 -Button Left

# Type text
powershell -ExecutionPolicy Bypass -File scripts\keyboard_type.ps1 -Text "hello world"

# Press hotkey
powershell -ExecutionPolicy Bypass -File scripts\keyboard_hotkey.ps1 -Keys "ctrl","t"

# Press special key
powershell -ExecutionPolicy Bypass -File scripts\keyboard_special.ps1 -Key "enter"
```

### Python (Requires pyautogui, pywin32)

```python
# Get current mouse position
python scripts\mouse_position.py

# Click at coordinates
python scripts\mouse_click.py --x 960 --y 540

# Type text
python scripts\keyboard_type.py --text "hello world"
```

## Workflow Pattern (Reasoning Required)

```
1. CHECK: What window is active? (Use mouse_position.py or PowerShell to check)
2. REASON: What is the next required step?
3. EXECUTE: Use exact coordinates, not approximations
4. VERIFY: Confirm the action succeeded before proceeding
```

## Application Coordinates (1920x1200 screen)

| App | Element | X | Y |
|-----|---------|---|---|
| All | Address bar | 960 | 50 |
| YouTube | Search box | 960 | 80 |
| YouTube | First video | 960 | 220 |
| Google Maps | Search box | 960 | 150 |
| Google Maps | Zoom in button | 1870 | 1100 |
| Wikipedia | Search input | 960 | 280 |
| Wikipedia | Search button | 960 | 350 |
| Wikipedia | First result | 960 | 320 |

## Safety
- Mouse to screen corner = STOP
- Ctrl+C = interrupt

## Multi-Agent System

```python
# Run multi-agent system
python scripts\multi_agent_system.py
```

### Agents
| Agent | Capabilities |
|-------|-------------|
| Perception | Screen capture, OCR, UI detection |
| Reasoning | Planning, task decomposition, state management |
| Execution | Mouse control, keyboard, window management |
| Safety | Authorization, validation, human intervention |
| Memory | State tracking, history, context |

### Agent Communication
Commands are routed dynamically:
- "Scroll down" → Execution Agent
- "Plan YouTube task" → Reasoning Agent  
- "Authorize action" → Safety Agent
- "What's my context?" → Memory Agent

## Voice Control (ChatGPT SkyDive Style)

```python
# Install dependencies
pip install SpeechRecognition pyaudio

# Run voice chat bubble (chat + automation)
python scripts\voice_chat_bubble.py

# Run Skydive-style agent (full feedback loop)
python scripts\skydive_agent.py
```

### Architecture
```
OBSERVE → INTERPRET → PLAN → EXECUTE → OBSERVE → VERIFY → REPEAT
```

### Voice Commands
| Command | Response |
|---------|----------|
| "Hello" / "Hi" | Chat response + ready for automation |
| "YouTube Rick Roll" | "I heard: YouTube Rick Roll" + opens video |
| "Google Maps Cedar Rapids Airport" | Chat + MAP zoom (not browser zoom) |
| "Wikipedia Ada Lovelace" | Chat + uses search interface |
| "Amazon wireless mouse" | Chat + search + results |
| "Volume up/down" | System volume control |
| "Mouse position" | Report cursor location |