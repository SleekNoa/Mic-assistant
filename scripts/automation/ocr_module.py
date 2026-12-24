#!/usr/bin/env python3
"""
OCR Module - Text detection and recognition for Mic-assistant.
Provides screen text extraction for perception and interaction.
"""
import time

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False


class OCR:
    """Optical Character Recognition utilities."""

    def __init__(self):
        self._last_result = None
        self._last_result_time = None

    def _ensure_deps(self):
        """Ensure required dependencies are available."""
        if not PYAUTOGUI_AVAILABLE:
            raise RuntimeError(
                "PyAutoGUI is unavailable. Install it with pip install pyautogui."
            )
        if not PIL_AVAILABLE:
            raise RuntimeError(
                "PIL/Pillow is unavailable. Install it with pip install Pillow."
            )
        if not TESSERACT_AVAILABLE:
            raise RuntimeError(
                "pytesseract is unavailable. Install it with pip install pytesseract. "
                "Also requires Tesseract OCR engine installed on the system."
            )

    def extract_text(self, region: tuple = None) -> dict:
        """
        Extract text from screen or region.

        Args:
            region: Optional (x, y, width, height) tuple for region capture

        Returns:
            dict with extracted text and bounding boxes
        """
        self._ensure_deps()

        try:
            screenshot = pyautogui.screenshot(region=region)

            # Extract text with bounding boxes
            data = pytesseract.image_to_data(
                screenshot,
                output_type=pytesseract.Output.DICT
            )

            # Filter out empty text entries
            words = []
            n_boxes = len(data["text"])
            for i in range(n_boxes):
                if int(data["conf"][i]) > 0:  # Confidence > 0
                    word = data["text"][i].strip()
                    if word:
                        words.append({
                            "text": word,
                            "x": data["left"][i],
                            "y": data["top"][i],
                            "width": data["width"][i],
                            "height": data["height"][i],
                            "confidence": int(data["conf"][i]),
                        })

            # Extract full text
            full_text = " ".join(w["text"] for w in words)

            self._last_result = {
                "status": "success",
                "text": full_text,
                "words": words,
                "count": len(words),
            }
            self._last_result_time = time.time()

            return self._last_result

        except Exception as exc:
            return {"status": "error", "error": str(exc)}

    def find_text(self, search_text: str, region: tuple = None) -> dict:
        """
        Find text on screen and return its location.

        Args:
            search_text: Text to search for
            region: Optional region to search in

        Returns:
            dict with match info or error if not found
        """
        result = self.extract_text(region)

        if result["status"] != "success":
            return result

        # Search for text (case-insensitive)
        search_lower = search_text.lower()

        for word in result["words"]:
            if search_lower in word["text"].lower():
                return {
                    "status": "found",
                    "text": word["text"],
                    "x": word["x"],
                    "y": word["y"],
                    "width": word["width"],
                    "height": word["height"],
                    "center_x": word["x"] + word["width"] // 2,
                    "center_y": word["y"] + word["height"] // 2,
                }

        # Try finding multi-word text
        full_text = result["text"].lower()
        if search_lower in full_text:
            # Return first word's position as approximation
            return {
                "status": "found",
                "text": search_text,
                "approximate": True,
                "words_count": result["count"],
            }

        return {
            "status": "not_found",
            "search": search_text,
        }

    def get_last_result(self) -> dict:
        """Get the last OCR result."""
        if self._last_result is None:
            return {"status": "error", "error": "No OCR result available"}
        return self._last_result

    def wait_for_text(
        self,
        search_text: str,
        timeout: float = 10.0,
        interval: float = 0.5
    ) -> dict:
        """
        Wait for text to appear on screen.

        Args:
            search_text: Text to wait for
            timeout: Maximum time to wait in seconds
            interval: Time between checks in seconds

        Returns:
            dict with match info or timeout error
        """
        start = time.time()

        while time.time() - start < timeout:
            result = self.find_text(search_text)
            if result["status"] == "found":
                return result
            time.sleep(interval)

        return {
            "status": "timeout",
            "search": search_text,
            "error": f"Text not found within {timeout}s",
        }


# Convenience functions
_ocr = None

def get_ocr() -> OCR:
    """Get or create the singleton OCR instance."""
    global _ocr
    if _ocr is None:
        _ocr = OCR()
    return _ocr


def extract_text(region: tuple = None) -> dict:
    """Extract text from screen."""
    return get_ocr().extract_text(region)


def find_text(search_text: str, region: tuple = None) -> dict:
    """Find text on screen."""
    return get_ocr().find_text(search_text, region)


if __name__ == "__main__":
    print("Testing ocr_module.py")
    print("-" * 40)

    try:
        ocr = OCR()
        print("OCR initialized")

        # Check if Tesseract is available
        if not TESSERACT_AVAILABLE:
            print("WARNING: pytesseract not installed")
            print("Install with: pip install pytesseract")
            print("Also install Tesseract OCR from: https://github.com/UB-Mannheim/tesseract/wiki")
        else:
            print("pytesseract available")
            result = extract_text()
            print(f"Text extraction result: {result['status']}")
            if result['status'] == 'success':
                text = result.get('text', '')
                print(f"Found text: {text[:100]}...")

    except Exception as e:
        print(f"Error: {e}")