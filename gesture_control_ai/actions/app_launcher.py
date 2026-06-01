"""
App Launcher Module
Meluncurkan aplikasi berdasarkan path atau nama yang dikonfigurasi.
Mendukung executable Windows (.exe) dan aplikasi shell.
"""

import subprocess
import os
import shutil
import logging

logger = logging.getLogger(__name__)


class AppLauncher:
    """
    Meluncurkan aplikasi di Windows berdasarkan konfigurasi.
    Mencari path executable dan menjalankannya sebagai proses terpisah.
    """

    # Aplikasi bawaan Windows yang bisa diluncurkan langsung
    SHELL_APPS = {
        'explorer': 'explorer.exe',
        'notepad': 'notepad.exe',
        'calculator': 'calc.exe',
        'cmd': 'cmd.exe',
        'powershell': 'powershell.exe',
    }

    def __init__(self, app_config=None):
        """
        Inisialisasi AppLauncher.

        Args:
            app_config: Dict konfigurasi aplikasi dari gestures.json
        """
        self.app_config = app_config or {}
        logger.info("AppLauncher initialized with %d apps configured", len(self.app_config))

    def launch(self, app_name):
        """
        Meluncurkan aplikasi berdasarkan nama.

        Args:
            app_name: Nama aplikasi (key dari konfigurasi, e.g., 'chrome')

        Returns:
            tuple (success: bool, message: str)
        """
        logger.info("Attempting to launch: %s", app_name)

        # Cek apakah ini aplikasi shell bawaan
        if app_name.lower() in self.SHELL_APPS:
            return self._launch_shell_app(app_name.lower())

        # Cek konfigurasi aplikasi
        app_info = self.app_config.get(app_name, {})

        if app_info:
            path = app_info.get('path', '')
            alt_paths = app_info.get('alt_paths', [])
            display_name = app_info.get('display_name', app_name)

            # Coba path utama
            if path and self._path_exists(path):
                return self._launch_executable(path, display_name)

            # Coba path alternatif
            for alt_path in alt_paths:
                if alt_path and self._path_exists(alt_path):
                    return self._launch_executable(alt_path, display_name)

            # Coba cari di PATH sistem
            exe_name = os.path.basename(path) if path else f"{app_name}.exe"
            found = shutil.which(exe_name)
            if found:
                return self._launch_executable(found, display_name)

            # Coba os.startfile sebagai fallback
            if path:
                return self._launch_with_startfile(path, display_name)

            msg = f"Path untuk {display_name} tidak ditemukan. Silakan atur path di App Manager."
            logger.warning(msg)
            return False, msg
        else:
            # Coba langsung sebagai perintah
            found = shutil.which(app_name)
            if found:
                return self._launch_executable(found, app_name)

            msg = f"Aplikasi '{app_name}' tidak dikonfigurasi."
            logger.warning(msg)
            return False, msg

    def _launch_executable(self, path, display_name):
        """
        Meluncurkan file executable.

        Args:
            path: Path lengkap ke executable
            display_name: Nama tampilan aplikasi

        Returns:
            tuple (success: bool, message: str)
        """
        try:
            subprocess.Popen(
                [path],
                shell=False,
                creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
            )
            msg = f"{display_name} berhasil diluncurkan"
            logger.info(msg)
            return True, msg
        except FileNotFoundError:
            msg = f"File tidak ditemukan: {path}"
            logger.error(msg)
            return False, msg
        except PermissionError:
            msg = f"Tidak ada izin untuk menjalankan: {path}"
            logger.error(msg)
            return False, msg
        except Exception as e:
            msg = f"Gagal meluncurkan {display_name}: {str(e)}"
            logger.error(msg)
            return False, msg

    def _launch_shell_app(self, app_name):
        """
        Meluncurkan aplikasi shell bawaan Windows.

        Args:
            app_name: Nama aplikasi shell

        Returns:
            tuple (success: bool, message: str)
        """
        shell_cmd = self.SHELL_APPS.get(app_name)
        if shell_cmd:
            try:
                os.startfile(shell_cmd)
                display = app_name.replace('_', ' ').title()
                msg = f"{display} berhasil diluncurkan"
                logger.info(msg)
                return True, msg
            except Exception as e:
                msg = f"Gagal meluncurkan {app_name}: {str(e)}"
                logger.error(msg)
                return False, msg
        return False, f"Aplikasi shell '{app_name}' tidak dikenal"

    def _launch_with_startfile(self, path, display_name):
        """
        Fallback: gunakan os.startfile untuk membuka file/aplikasi.

        Args:
            path: Path ke file atau aplikasi
            display_name: Nama tampilan

        Returns:
            tuple (success: bool, message: str)
        """
        try:
            os.startfile(path)
            msg = f"{display_name} berhasil diluncurkan"
            logger.info(msg)
            return True, msg
        except Exception as e:
            msg = f"Gagal meluncurkan {display_name}: {str(e)}"
            logger.error(msg)
            return False, msg

    def _path_exists(self, path):
        """Cek apakah path executable ada."""
        if not path:
            return False
        # Cek langsung
        if os.path.isfile(path):
            return True
        # Cek di PATH sistem
        if shutil.which(path):
            return True
        return False

    def update_config(self, app_config):
        """
        Update konfigurasi aplikasi.

        Args:
            app_config: Dict konfigurasi baru
        """
        self.app_config = app_config
        logger.info("AppLauncher config updated: %d apps", len(app_config))

    def get_available_apps(self):
        """
        Mengembalikan daftar aplikasi yang tersedia (path valid).

        Returns:
            List of dict dengan info aplikasi
        """
        available = []
        for key, info in self.app_config.items():
            app_data = {
                'key': key,
                'display_name': info.get('display_name', key),
                'path': info.get('path', ''),
                'available': self._path_exists(info.get('path', ''))
            }
            available.append(app_data)
        return available
