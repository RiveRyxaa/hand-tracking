"""
System Control Module
Mengontrol fungsi sistem Windows menggunakan shortcut keyboard
melalui PyAutoGUI.
"""

import pyautogui
import pygetwindow as gw
import logging
import time

logger = logging.getLogger(__name__)

# Safety: nonaktifkan fail-safe PyAutoGUI (kita punya cooldown sendiri)
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1

# Nama window aplikasi kita yang harus dilindungi dari Alt+F4
PROTECTED_WINDOW_KEYWORDS = ['gesture control', 'gesture control ai', 'rivegoodboy']


class SystemControl:
    """
    Mengontrol fungsi sistem Windows menggunakan keyboard shortcuts.
    Termasuk: tutup jendela, pindah desktop, minimize, maximize.
    """

    def __init__(self):
        """Inisialisasi SystemControl."""
        logger.info("SystemControl initialized")

    def close_active_window(self):
        """
        Menutup jendela aplikasi yang sedang aktif.
        TIDAK akan menutup aplikasi Gesture Control sendiri.
        Shortcut: Alt + F4

        Returns:
            tuple (success: bool, message: str)
        """
        try:
            # Cek apakah jendela aktif adalah aplikasi kita sendiri
            active_window = gw.getActiveWindow()
            if active_window and active_window.title:
                title_lower = active_window.title.lower()
                for keyword in PROTECTED_WINDOW_KEYWORDS:
                    if keyword in title_lower:
                        msg = "Tidak bisa menutup Gesture Control sendiri — diabaikan"
                        logger.warning(msg)
                        return False, msg

            pyautogui.hotkey('alt', 'F4')
            window_name = active_window.title if active_window else "Unknown"
            msg = f"Jendela '{window_name}' ditutup (Alt+F4)"
            logger.info(msg)
            return True, msg
        except Exception as e:
            msg = f"Gagal menutup jendela: {str(e)}"
            logger.error(msg)
            return False, msg

    def next_desktop(self):
        """
        Berpindah ke virtual desktop berikutnya.
        Shortcut: Ctrl + Win + Right

        Returns:
            tuple (success: bool, message: str)
        """
        try:
            pyautogui.hotkey('ctrl', 'win', 'right')
            msg = "Berpindah ke desktop berikutnya"
            logger.info(msg)
            return True, msg
        except Exception as e:
            msg = f"Gagal pindah desktop: {str(e)}"
            logger.error(msg)
            return False, msg

    def prev_desktop(self):
        """
        Berpindah ke virtual desktop sebelumnya.
        Shortcut: Ctrl + Win + Left

        Returns:
            tuple (success: bool, message: str)
        """
        try:
            pyautogui.hotkey('ctrl', 'win', 'left')
            msg = "Berpindah ke desktop sebelumnya"
            logger.info(msg)
            return True, msg
        except Exception as e:
            msg = f"Gagal pindah desktop: {str(e)}"
            logger.error(msg)
            return False, msg

    def minimize_window(self):
        """
        Minimize jendela aktif.
        Shortcut: Win + Down

        Returns:
            tuple (success: bool, message: str)
        """
        try:
            pyautogui.hotkey('win', 'down')
            msg = "Jendela diminimize"
            logger.info(msg)
            return True, msg
        except Exception as e:
            msg = f"Gagal minimize: {str(e)}"
            logger.error(msg)
            return False, msg

    def maximize_window(self):
        """
        Maximize jendela aktif.
        Shortcut: Win + Up

        Returns:
            tuple (success: bool, message: str)
        """
        try:
            pyautogui.hotkey('win', 'up')
            msg = "Jendela dimaximize"
            logger.info(msg)
            return True, msg
        except Exception as e:
            msg = f"Gagal maximize: {str(e)}"
            logger.error(msg)
            return False, msg

    def show_desktop(self):
        """
        Menampilkan desktop (minimize semua).
        Shortcut: Win + D

        Returns:
            tuple (success: bool, message: str)
        """
        try:
            pyautogui.hotkey('win', 'd')
            msg = "Desktop ditampilkan"
            logger.info(msg)
            return True, msg
        except Exception as e:
            msg = f"Gagal show desktop: {str(e)}"
            logger.error(msg)
            return False, msg

    def task_view(self):
        """
        Membuka Task View.
        Shortcut: Win + Tab

        Returns:
            tuple (success: bool, message: str)
        """
        try:
            pyautogui.hotkey('win', 'tab')
            msg = "Task View dibuka"
            logger.info(msg)
            return True, msg
        except Exception as e:
            msg = f"Gagal membuka Task View: {str(e)}"
            logger.error(msg)
            return False, msg

    def execute_action(self, action_name):
        """
        Menjalankan aksi sistem berdasarkan nama.

        Args:
            action_name: Nama aksi ('close_window', 'next_desktop', dll)

        Returns:
            tuple (success: bool, message: str)
        """
        actions = {
            'close_window': self.close_active_window,
            'next_desktop': self.next_desktop,
            'prev_desktop': self.prev_desktop,
            'minimize': self.minimize_window,
            'maximize': self.maximize_window,
            'show_desktop': self.show_desktop,
            'task_view': self.task_view,
        }

        action_func = actions.get(action_name)
        if action_func:
            return action_func()
        else:
            msg = f"Aksi sistem '{action_name}' tidak dikenal"
            logger.warning(msg)
            return False, msg
