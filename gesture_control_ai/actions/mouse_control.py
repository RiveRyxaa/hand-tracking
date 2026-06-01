"""
Mouse Control Module
Mengontrol cursor mouse, klik, dan drag menggunakan PyAutoGUI
berdasarkan posisi landmark tangan dari kamera.
"""

import pyautogui
import logging
import time

logger = logging.getLogger(__name__)

# Konfigurasi PyAutoGUI
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0  # Tanpa delay untuk respons cepat


class MouseControl:
    """
    Mengontrol mouse berdasarkan posisi tangan di kamera.
    Menggunakan exponential smoothing untuk gerakan halus.
    """

    def __init__(self, sensitivity=1.0, smoothing_factor=0.3):
        """
        Inisialisasi MouseControl.

        Args:
            sensitivity: Pengali sensitivitas gerakan (0.5-3.0)
            smoothing_factor: Faktor smoothing (0.0=sangat halus, 1.0=tanpa smoothing)
        """
        self.sensitivity = sensitivity
        self.smoothing_factor = smoothing_factor

        # Ukuran layar
        self.screen_width, self.screen_height = pyautogui.size()

        # Posisi mouse yang di-smooth
        self._smooth_x = self.screen_width / 2
        self._smooth_y = self.screen_height / 2

        # State
        self._is_dragging = False
        self._last_click_time = 0
        self._click_cooldown = 0.3  # Jeda minimal antar klik (detik)

        # Margin kamera (area aktif lebih kecil dari frame penuh)
        # Ini memperluas area gerak tangan ke seluruh layar
        self._margin_x = 0.15  # 15% margin horizontal
        self._margin_y = 0.15  # 15% margin vertikal

        logger.info("MouseControl initialized: sensitivity=%.1f, smoothing=%.2f, screen=%dx%d",
                     sensitivity, smoothing_factor, self.screen_width, self.screen_height)

    def move_cursor(self, norm_x, norm_y):
        """
        Menggerakkan cursor mouse berdasarkan posisi normalized tangan.

        Posisi dari kamera di-flip horizontal (mirrored) dan
        di-mapping ke koordinat layar dengan smoothing.

        Args:
            norm_x: Posisi X normalized (0.0-1.0) dari kamera
            norm_y: Posisi Y normalized (0.0-1.0) dari kamera
        """
        # Flip horizontal (mirror) agar gerakan terasa natural
        norm_x = 1.0 - norm_x

        # Terapkan margin - mapping area tangan ke seluruh layar
        mapped_x = (norm_x - self._margin_x) / (1.0 - 2 * self._margin_x)
        mapped_y = (norm_y - self._margin_y) / (1.0 - 2 * self._margin_y)

        # Clamp ke range 0.0-1.0
        mapped_x = max(0.0, min(1.0, mapped_x))
        mapped_y = max(0.0, min(1.0, mapped_y))

        # Konversi ke koordinat layar
        target_x = mapped_x * self.screen_width * self.sensitivity
        target_y = mapped_y * self.screen_height * self.sensitivity

        # Clamp ke batas layar — hindari pojok untuk mencegah PyAutoGUI fail-safe
        margin = 5
        target_x = max(margin, min(self.screen_width - margin, target_x))
        target_y = max(margin, min(self.screen_height - margin, target_y))

        # Exponential smoothing
        self._smooth_x = (self.smoothing_factor * target_x +
                          (1 - self.smoothing_factor) * self._smooth_x)
        self._smooth_y = (self.smoothing_factor * target_y +
                          (1 - self.smoothing_factor) * self._smooth_y)

        # Gerakkan mouse
        try:
            pyautogui.moveTo(int(self._smooth_x), int(self._smooth_y), _pause=False)
        except Exception:
            pass  # Silent fail — fail-safe trigger bukan error serius

    def left_click(self):
        """
        Melakukan klik kiri mouse.

        Returns:
            tuple (success: bool, message: str)
        """
        current_time = time.time()
        if current_time - self._last_click_time < self._click_cooldown:
            return False, "Cooldown klik aktif"

        try:
            pyautogui.click(_pause=False)
            self._last_click_time = current_time
            msg = "Klik kiri dilakukan"
            logger.info(msg)
            return True, msg
        except Exception as e:
            msg = f"Gagal klik: {str(e)}"
            logger.error(msg)
            return False, msg

    def right_click(self):
        """
        Melakukan klik kanan mouse.

        Returns:
            tuple (success: bool, message: str)
        """
        try:
            pyautogui.rightClick(_pause=False)
            msg = "Klik kanan dilakukan"
            logger.info(msg)
            return True, msg
        except Exception as e:
            msg = f"Gagal klik kanan: {str(e)}"
            logger.error(msg)
            return False, msg

    def start_drag(self):
        """
        Mulai operasi drag (tekan tombol mouse).

        Returns:
            tuple (success: bool, message: str)
        """
        if self._is_dragging:
            return True, "Sudah dalam mode drag"

        try:
            pyautogui.mouseDown(_pause=False)
            self._is_dragging = True
            msg = "Drag dimulai"
            logger.info(msg)
            return True, msg
        except Exception as e:
            msg = f"Gagal memulai drag: {str(e)}"
            logger.error(msg)
            return False, msg

    def stop_drag(self):
        """
        Berhenti drag (lepas tombol mouse).

        Returns:
            tuple (success: bool, message: str)
        """
        if not self._is_dragging:
            return True, "Tidak sedang drag"

        try:
            pyautogui.mouseUp(_pause=False)
            self._is_dragging = False
            msg = "Drag selesai"
            logger.info(msg)
            return True, msg
        except Exception as e:
            msg = f"Gagal menghentikan drag: {str(e)}"
            logger.error(msg)
            return False, msg

    def is_dragging(self):
        """Cek apakah sedang drag."""
        return self._is_dragging

    def update_config(self, sensitivity=None, smoothing_factor=None):
        """
        Update konfigurasi mouse control.

        Args:
            sensitivity: Sensitivitas baru
            smoothing_factor: Faktor smoothing baru
        """
        if sensitivity is not None:
            self.sensitivity = sensitivity
        if smoothing_factor is not None:
            self.smoothing_factor = smoothing_factor
        logger.info("MouseControl config updated: sensitivity=%.1f, smoothing=%.2f",
                     self.sensitivity, self.smoothing_factor)

    def reset(self):
        """Reset state mouse control."""
        if self._is_dragging:
            self.stop_drag()
        self._smooth_x = self.screen_width / 2
        self._smooth_y = self.screen_height / 2
