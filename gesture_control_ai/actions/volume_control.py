"""
Volume Control Module
Mengontrol volume Windows — mendukung multiple metode:
1. pycaw (Core Audio API)
2. Windows keyboard media keys (fallback)
"""

import logging
import ctypes

logger = logging.getLogger(__name__)


class VolumeControl:
    """Kontrol volume Windows dengan auto-fallback."""

    def __init__(self):
        self._volume_interface = None
        self._method = None  # 'pycaw' atau 'keyboard'
        self._current_volume = 50

        # Coba pycaw dulu
        if self._init_pycaw():
            self._method = 'pycaw'
            self._current_volume = self.get_volume()
            logger.info("VolumeControl: pycaw OK (volume=%d%%)", self._current_volume)
        else:
            # Fallback ke keyboard media keys
            self._method = 'keyboard'
            logger.info("VolumeControl: menggunakan keyboard fallback")

    def _init_pycaw(self):
        """Coba inisialisasi pycaw dengan beberapa metode."""
        try:
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL

            devices = AudioUtilities.GetSpeakers()

            # Metode 1: Langsung Activate
            try:
                interface = devices.Activate(
                    IAudioEndpointVolume._iid_, CLSCTX_ALL, None
                )
                self._volume_interface = cast(interface, POINTER(IAudioEndpointVolume))
                return True
            except AttributeError:
                pass

            # Metode 2: Akses underlying COM device (_dev)
            try:
                raw_dev = getattr(devices, '_dev', None) or getattr(devices, 'dev', None)
                if raw_dev:
                    interface = raw_dev.Activate(
                        IAudioEndpointVolume._iid_, CLSCTX_ALL, None
                    )
                    self._volume_interface = cast(interface, POINTER(IAudioEndpointVolume))
                    return True
            except Exception:
                pass

            # Metode 3: Enumerate dan gunakan device pertama
            try:
                from pycaw.pycaw import AudioUtilities as AU
                import comtypes
                from pycaw.constants import CLSID_MMDeviceEnumerator
                from pycaw.pycaw import IMMDeviceEnumerator

                comtypes.CoInitialize()
                enumerator = comtypes.CoCreateInstance(
                    CLSID_MMDeviceEnumerator,
                    IMMDeviceEnumerator,
                    comtypes.CLSCTX_INPROC_SERVER
                )
                # eRender=0, eConsole=0
                endpoint = enumerator.GetDefaultAudioEndpoint(0, 0)
                interface = endpoint.Activate(
                    IAudioEndpointVolume._iid_, CLSCTX_ALL, None
                )
                self._volume_interface = cast(interface, POINTER(IAudioEndpointVolume))
                return True
            except Exception:
                pass

            return False

        except ImportError:
            logger.warning("pycaw not installed")
            return False
        except Exception as e:
            logger.warning("pycaw init failed: %s", e)
            return False

    def get_volume(self):
        """Return volume 0-100."""
        if self._method == 'pycaw' and self._volume_interface:
            try:
                return int(self._volume_interface.GetMasterVolumeLevelScalar() * 100)
            except Exception:
                return self._current_volume
        return self._current_volume

    def set_volume(self, percent):
        """Set volume 0-100."""
        percent = max(0, min(100, int(percent)))

        if self._method == 'pycaw' and self._volume_interface:
            try:
                self._volume_interface.SetMasterVolumeLevelScalar(percent / 100.0, None)
                self._current_volume = percent
                return
            except Exception as e:
                logger.error("pycaw set_volume error: %s", e)

        # Keyboard fallback: gunakan media keys untuk naik/turun
        if self._method == 'keyboard':
            diff = percent - self._current_volume
            steps = abs(diff) // 2  # Setiap key press = ~2%

            VK_VOLUME_UP = 0xAF
            VK_VOLUME_DOWN = 0xAE
            KEYEVENTF_KEYUP = 0x0002

            key = VK_VOLUME_UP if diff > 0 else VK_VOLUME_DOWN
            for _ in range(min(steps, 10)):  # Max 10 steps per frame
                ctypes.windll.user32.keybd_event(key, 0, 0, 0)
                ctypes.windll.user32.keybd_event(key, 0, KEYEVENTF_KEYUP, 0)

            self._current_volume = percent

    def is_available(self):
        return self._method is not None
