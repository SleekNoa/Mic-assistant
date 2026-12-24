# Mic-assistant

A voice-controlled AI assistant for Windows with mouse/keyboard automation capabilities.

## Overview

Mic-assistant provides three complementary agent interfaces:

1. **UniversalAgent** - General purpose voice/text commands with plugin system
2. **VoiceChatBubble** - Floating chat bubble with instant voice command execution  
3. **IntelligentAgent** - Context-aware conversational agent with state tracking

## Features

- Voice command recognition via SpeechRecognition
- Mouse and keyboard automation via pyautogui
- Window management (MS Paint, Notepad, Calculator, etc.)
- Website navigation (YouTube, Google Maps, Wikipedia, Amazon, etc.)
- Context tracking for follow-up commands
- Multi-agent architecture for complex workflows

## Requirements

```
pip install pyautogui pywin32 SpeechRecognition pyaudio
```

## Usage

### Universal Agent
```bash
python scripts/universal_agent.py
```

### Voice Chat Bubble
```bash
python scripts/voice_chat_bubble.py
```

### Intelligent Agent
```bash
python scripts/intelligent_agent.py
```

### Command Examples

- `go to youtube` - Opens YouTube
- `open google maps` - Opens Google Maps
- `open ms paint` - Opens MS Paint
- `rick roll on youtube` - Searches YouTube for rick roll
- `where is my mouse` - Reports mouse coordinates
- `volume up` - Increases system volume

## Project Structure

```
scripts/
├── universal_agent.py      # Main command router
├── voice_chat_bubble.py    # Voice chat interface
├── intelligent_agent.py    # Context-aware agent
├── skydive_agent.py        # Plan-based agent with verification
├── voice_control.py        # Standalone voice controller
└── command_interface.py      # Text-based interface
```

## Architecture

```
Voice Input → Intent Classification → Command Router → Action Handler
```

All navigation commands delegate to a single `handle_navigate()` function to ensure consistent behavior across agents.