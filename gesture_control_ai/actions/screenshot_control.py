"""
Screenshot Control Module
Mengambil screenshot layar dan menyimpan ke folder Screenshots/.
"""

import os
import sys
import time
import logging

logger = logging.getLogger(__name__)

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False


class ScreenshotControl:
    """Mengambil dan menyimpan screenshot."""

    def __init__(self):
        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            base_dir = os.path.dirname(base_dir)

        self.save_dir = os.path.join(base_dir, 'Screenshots')
        os.makedirs(self.save_dir, exist_ok=True)

        self.last_screenshot_time = None
        self.screenshot_count = 0
        logger.info("ScreenshotControl initialized: %s", self.save_dir)

    def take_screenshot(self):
        """
        Mengambil screenshot dan menyimpan.

        Returns:
            tuple (success, filepath_or_message)
        """
        if not PYAUTOGUI_AVAILABLE:
            return False, "pyautogui not available"

        try:
            timestamp = time.strftime("%Y-%m-%d_%H-%M-%S")
            filename = f"Screenshot_{timestamp}.png"
            filepath = os.path.join(self.save_dir, filename)

            screenshot = pyautogui.screenshot()
            screenshot.save(filepath)

            self.last_screenshot_time = time.strftime("%H:%M:%S")
            self.screenshot_count += 1

            logger.info("Screenshot saved: %s", filepath)
            return True, filepath

        except Exception as e:
            msg = f"Screenshot error: {str(e)}"
            logger.error(msg)
            return False, msg
