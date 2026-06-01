"""
Brightness Control Module
Mengontrol brightness layar Windows menggunakan screen-brightness-control.
"""

import logging

logger = logging.getLogger(__name__)

try:
    import screen_brightness_control as sbc
    SBC_AVAILABLE = True
except ImportError:
    SBC_AVAILABLE = False
    logger.warning("screen-brightness-control not installed. Brightness control disabled.")


class BrightnessControl:
    """Kontrol brightness layar Windows."""

    def __init__(self):
        self._available = SBC_AVAILABLE
        self._last_brightness = 50
        if self._available:
            try:
                self._last_brightness = self.get_brightness()
                logger.info("BrightnessControl initialized: %d%%", self._last_brightness)
            except Exception as e:
                logger.error("Failed to init BrightnessControl: %s", e)
                self._available = False

    def get_brightness(self):
        """Return brightness 0-100."""
        if not self._available:
            return self._last_brightness
        try:
            val = sbc.get_brightness(display=0)
            if isinstance(val, list):
                val = val[0]
            self._last_brightness = int(val)
            return self._last_brightness
        except Exception:
            return self._last_brightness

    def set_brightness(self, percent):
        """Set brightness 0-100."""
        if not self._available:
            return
        percent = max(0, min(100, int(percent)))
        try:
            sbc.set_brightness(percent, display=0)
            self._last_brightness = percent
        except Exception as e:
            logger.error("Set brightness error: %s", e)

    def is_available(self):
        return self._available
