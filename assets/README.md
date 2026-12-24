# Template Images

This directory stores template images for image recognition-based automation.

## Creating Templates

Run `capture_template.py` to create new templates:
```bash
python scripts\capture_template.py
```

Position your mouse over the UI element and press Enter to capture.

## Template Naming Convention

- `chrome_icon.png` - Chrome browser icon
- `firefox_icon.png` - Firefox browser icon  
- `edge_icon.png` - Edge browser icon
- `address_bar.png` - Browser address bar
- `search_box.png` - Search input field
- `taskbar_*.png` - Taskbar button icons

## Tips for Good Templates

1. Keep images small (20x20 to 50x50 pixels)
2. Use distinctive features (unique colors, shapes)
3. Avoid text content that changes
4. Higher confidence (0.9+) for unique elements
5. Lower confidence (0.7-0.8) for common patterns