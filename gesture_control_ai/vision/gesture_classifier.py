"""
Gesture Classifier Module
Berisi logika untuk menentukan status jari (naik/turun),
mendeteksi wave (gerakan tangan), dan pinch (cubitan).
"""

import logging
import math
from collections import deque

logger = logging.getLogger(__name__)


class GestureClassifier:
    """
    Mengklasifikasikan status jari dan mendeteksi pola gerakan tangan
    berdasarkan landmark MediaPipe.
    
    MediaPipe Hand Landmark Index:
        0:  WRIST
        1:  THUMB_CMC
        2:  THUMB_MCP
        3:  THUMB_IP
        4:  THUMB_TIP
        5:  INDEX_FINGER_MCP
        6:  INDEX_FINGER_PIP
        7:  INDEX_FINGER_DIP
        8:  INDEX_FINGER_TIP
        9:  MIDDLE_FINGER_MCP
        10: MIDDLE_FINGER_PIP
        11: MIDDLE_FINGER_DIP
        12: MIDDLE_FINGER_TIP
        13: RING_FINGER_MCP
        14: RING_FINGER_PIP
        15: RING_FINGER_DIP
        16: RING_FINGER_TIP
        17: PINKY_MCP
        18: PINKY_PIP
        19: PINKY_DIP
        20: PINKY_TIP
    """

    # Indeks landmark
    WRIST = 0
    THUMB_CMC = 1
    THUMB_MCP = 2
    THUMB_IP = 3
    THUMB_TIP = 4
    INDEX_MCP = 5
    INDEX_PIP = 6
    INDEX_TIP = 8
    MIDDLE_MCP = 9
    MIDDLE_PIP = 10
    MIDDLE_TIP = 12
    RING_PIP = 14
    RING_TIP = 16
    PINKY_PIP = 18
    PINKY_TIP = 20

    def __init__(self, wave_history_size=20, wave_threshold=0.15, pinch_threshold=0.06):
        self.wave_history_size = wave_history_size
        self.wave_threshold = wave_threshold
        self.pinch_threshold = pinch_threshold
        self._palm_history = deque(maxlen=wave_history_size)
        self.last_finger_states = [0, 0, 0, 0, 0]
        logger.info("GestureClassifier initialized")

    def get_finger_states(self, landmark_list, handedness='Right'):
        """
        Menentukan status setiap jari (terangkat atau terlipat).

        Metode:
        - Jari biasa (telunjuk-kelingking): TIP.y < PIP.y = terangkat
        - Jempol: Gabungan 2 cek:
            1. Vertikal: TIP.y jauh di atas IP.y (thumbs up)
            2. Horizontal: TIP.x jauh ke samping dari IP.x (thumb out)

        Args:
            landmark_list: List of dict {'x','y','z','px','py'}
            handedness: 'Left' atau 'Right'

        Returns:
            List [thumb, index, middle, ring, pinky] (1=naik, 0=turun)
        """
        if not landmark_list or len(landmark_list) < 21:
            return [0, 0, 0, 0, 0]

        fingers = []

        # ===== JEMPOL =====
        # Cek apakah jempol benar-benar terangkat dengan 2 metode:
        #
        # Masalah sebelumnya: hanya menggunakan X-axis sehingga
        # "thumbs up" (vertikal) tidak terdeteksi, dan "closed fist"
        # (jempol terlipat) salah terdeteksi sebagai terangkat.
        
        thumb_tip = landmark_list[self.THUMB_TIP]
        thumb_ip = landmark_list[self.THUMB_IP]
        index_mcp = landmark_list[self.INDEX_MCP]
        wrist = landmark_list[self.WRIST]

        # Hitung ukuran telapak tangan untuk normalisasi threshold
        palm_size = math.sqrt(
            (wrist['x'] - index_mcp['x'])**2 +
            (wrist['y'] - index_mcp['y'])**2
        )
        # Threshold adaptif berdasarkan ukuran tangan
        threshold = max(0.03, palm_size * 0.2)

        # Cek 1: Vertikal — jempol menunjuk ke ATAS
        vertical_dist = thumb_ip['y'] - thumb_tip['y']
        is_pointing_up = vertical_dist > threshold

        # Cek 2: Horizontal — jempol terbuka ke SAMPING
        if handedness == 'Right':
            is_pointing_side = (thumb_ip['x'] - thumb_tip['x']) > threshold
        else:
            is_pointing_side = (thumb_tip['x'] - thumb_ip['x']) > threshold

        thumb_up = 1 if (is_pointing_up or is_pointing_side) else 0
        fingers.append(thumb_up)

        # ===== JARI LAINNYA =====
        # Jari terangkat jika ujung (TIP) lebih tinggi dari sendi PIP
        finger_pairs = [
            (self.INDEX_TIP, self.INDEX_PIP),
            (self.MIDDLE_TIP, self.MIDDLE_PIP),
            (self.RING_TIP, self.RING_PIP),
            (self.PINKY_TIP, self.PINKY_PIP),
        ]
        for tip_idx, pip_idx in finger_pairs:
            tip_y = landmark_list[tip_idx]['y']
            pip_y = landmark_list[pip_idx]['y']
            fingers.append(1 if tip_y < pip_y else 0)

        self.last_finger_states = fingers
        return fingers

    def detect_pinch(self, landmark_list):
        """Mendeteksi cubitan jempol-telunjuk."""
        if not landmark_list or len(landmark_list) < 21:
            return False, 1.0

        thumb_tip = landmark_list[self.THUMB_TIP]
        index_tip = landmark_list[self.INDEX_TIP]

        distance = math.sqrt(
            (thumb_tip['x'] - index_tip['x']) ** 2 +
            (thumb_tip['y'] - index_tip['y']) ** 2
        )
        return distance < self.pinch_threshold, distance

    def get_thumb_index_distance(self, landmark_list):
        """Menghitung jarak jempol-telunjuk (untuk volume/brightness)."""
        if not landmark_list or len(landmark_list) < 21:
            return 0.0

        thumb_tip = landmark_list[self.THUMB_TIP]
        index_tip = landmark_list[self.INDEX_TIP]

        return math.sqrt(
            (thumb_tip['x'] - index_tip['x']) ** 2 +
            (thumb_tip['y'] - index_tip['y']) ** 2
        )

    def detect_wave(self, landmark_list):
        """Mendeteksi gerakan wave kiri/kanan."""
        if not landmark_list or len(landmark_list) < 21:
            return None

        wrist = landmark_list[self.WRIST]
        middle_mcp = landmark_list[self.MIDDLE_MCP]
        palm_center_x = (wrist['x'] + middle_mcp['x']) / 2.0
        self._palm_history.append(palm_center_x)

        if len(self._palm_history) < self.wave_history_size // 2:
            return None

        positions = list(self._palm_history)
        movements = []
        for i in range(1, len(positions)):
            diff = positions[i] - positions[i - 1]
            if abs(diff) > 0.005:
                movements.append(diff)

        if len(movements) < 3:
            return None

        total_movement = sum(movements)
        if total_movement > self.wave_threshold:
            self._palm_history.clear()
            return 'wave_right'
        elif total_movement < -self.wave_threshold:
            self._palm_history.clear()
            return 'wave_left'

        return None

    def get_index_tip_position(self, landmark_list):
        """Posisi ujung telunjuk untuk kontrol cursor."""
        if not landmark_list or len(landmark_list) < 21:
            return None
        tip = landmark_list[self.INDEX_TIP]
        return tip['x'], tip['y']

    def reset_wave_history(self):
        """Reset riwayat wave detection."""
        self._palm_history.clear()
