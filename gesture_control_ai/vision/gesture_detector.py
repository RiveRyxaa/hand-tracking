"""
Gesture Detector Module
Menggabungkan GestureClassifier dengan filter stabilitas
dan Smart Mode (volume/brightness/screenshot).
"""

import time
import logging
from dataclasses import dataclass, field
from typing import Optional

from vision.gesture_classifier import GestureClassifier

logger = logging.getLogger(__name__)


@dataclass
class GestureResult:
    """Hasil deteksi gesture."""
    name: str
    display_name: str
    confidence: float
    hand_index: int = 0
    handedness: str = 'Right'
    finger_states: list = field(default_factory=list)
    timestamp: float = 0.0
    # Untuk volume/brightness
    slider_value: float = -1.0  # 0.0-1.0, -1 = bukan slider


class GestureDetector:
    """
    Mendeteksi gesture tangan dengan filter stabilitas dan Smart Mode.
    
    Smart Mode:
    - Tangan kanan + pattern [1,1,0,0,0] → Volume control
    - Tangan kiri + pattern [1,1,0,0,0] → Brightness control  
    - Peace sign tahan 2 detik → Screenshot
    """

    GESTURE_PATTERNS = {
        (1, 0, 0, 0, 0): ('thumbs_up', 'Thumbs Up'),
        (0, 1, 1, 0, 0): ('peace_sign', 'Peace Sign'),
        (0, 1, 1, 1, 0): ('three_fingers', 'Three Fingers'),
        (1, 1, 1, 1, 1): ('open_palm', 'Open Palm'),
        (0, 0, 0, 0, 0): ('closed_fist', 'Closed Fist'),
        (0, 1, 0, 0, 0): ('index_finger', 'Index Finger Only'),
    }

    # Gesture yang butuh stabilitas lebih tinggi (3x)
    DANGEROUS_GESTURES = {'closed_fist'}

    # Pattern untuk volume/brightness mode: jempol + telunjuk naik, sisanya turun
    SLIDER_PATTERN = (1, 1, 0, 0, 0)

    def __init__(self, stability_frames=5, pinch_threshold=0.06):
        self.stability_frames = stability_frames
        self.classifier = GestureClassifier(pinch_threshold=pinch_threshold)

        # Stabilitas
        self._current_gesture = None
        self._gesture_count = 0

        # Pinch
        self._pinch_start_time = None
        self._pinch_hold_threshold = 0.5
        self._is_dragging = False

        # State terakhir
        self._last_confirmed_gesture = None

        # Screenshot: peace sign timer
        self._peace_start_time = None
        self._screenshot_hold_seconds = 2.0  # Tahan 2 detik untuk screenshot
        self._screenshot_triggered = False

        logger.info("GestureDetector initialized: stability_frames=%d", stability_frames)

    def detect(self, hand_data):
        """
        Mendeteksi gesture dari satu tangan.
        Returns GestureResult atau None.
        """
        landmark_list = hand_data.get('landmark_list', [])
        handedness = hand_data.get('handedness', 'Right')

        if not landmark_list:
            self._reset_stability()
            return None

        finger_states = self.classifier.get_finger_states(landmark_list, handedness)
        pattern = tuple(finger_states)

        # === SLIDER MODE (Volume/Brightness) ===
        if pattern == self.SLIDER_PATTERN:
            distance = self.classifier.get_thumb_index_distance(landmark_list)
            # Map distance 0.03-0.25 ke 0.0-1.0
            slider_val = max(0.0, min(1.0, (distance - 0.03) / 0.22))

            if handedness == 'Right':
                return GestureResult(
                    name='volume_control',
                    display_name='Volume Control',
                    confidence=0.9,
                    handedness=handedness,
                    finger_states=finger_states,
                    timestamp=time.time(),
                    slider_value=slider_val
                )
            else:
                return GestureResult(
                    name='brightness_control',
                    display_name='Brightness Control',
                    confidence=0.9,
                    handedness=handedness,
                    finger_states=finger_states,
                    timestamp=time.time(),
                    slider_value=slider_val
                )

        # === PINCH ===
        is_pinch, pinch_distance = self.classifier.detect_pinch(landmark_list)

        if is_pinch:
            gesture_name, display_name = self._handle_pinch()
        else:
            if self._pinch_start_time is not None:
                self._pinch_start_time = None
                if self._is_dragging:
                    self._is_dragging = False
                    return GestureResult(
                        name='pinch_release', display_name='Pinch Release',
                        confidence=1.0, handedness=handedness,
                        finger_states=finger_states, timestamp=time.time()
                    )

            # === WAVE (hanya saat 3+ jari naik) ===
            fingers_up = sum(finger_states)
            if fingers_up >= 3:
                wave = self.classifier.detect_wave(landmark_list)
                if wave:
                    display = 'Wave Right' if wave == 'wave_right' else 'Wave Left'
                    return GestureResult(
                        name=wave, display_name=display,
                        confidence=0.8, handedness=handedness,
                        finger_states=finger_states, timestamp=time.time()
                    )
            else:
                self.classifier.reset_wave_history()

            # === SCREENSHOT: Peace sign tahan 2 detik ===
            if pattern == (0, 1, 1, 0, 0):
                return self._check_screenshot_hold(handedness, finger_states)

            # Reset screenshot timer jika bukan peace sign
            self._peace_start_time = None
            self._screenshot_triggered = False

            # === PATTERN MATCHING ===
            match = self.GESTURE_PATTERNS.get(pattern)
            if match:
                gesture_name, display_name = match
            else:
                self._reset_stability()
                return None

        # === STABILITY FILTER ===
        return self._apply_stability_filter(
            gesture_name, display_name, handedness, finger_states
        )

    def _check_screenshot_hold(self, handedness, finger_states):
        """Cek apakah peace sign sudah ditahan cukup lama untuk screenshot."""
        now = time.time()

        if self._peace_start_time is None:
            self._peace_start_time = now
            self._screenshot_triggered = False

        elapsed = now - self._peace_start_time
        progress = min(1.0, elapsed / self._screenshot_hold_seconds)

        if elapsed >= self._screenshot_hold_seconds and not self._screenshot_triggered:
            self._screenshot_triggered = True
            self._peace_start_time = None
            return GestureResult(
                name='screenshot', display_name='Screenshot!',
                confidence=1.0, handedness=handedness,
                finger_states=finger_states, timestamp=now
            )

        # Return progress sebagai peace sign biasa
        return GestureResult(
            name='peace_sign_hold', display_name=f'Screenshot {progress:.0%}',
            confidence=progress, handedness=handedness,
            finger_states=finger_states, timestamp=now,
            slider_value=progress
        )

    def _handle_pinch(self):
        current_time = time.time()
        if self._pinch_start_time is None:
            self._pinch_start_time = current_time
            return 'pinch', 'Pinch'

        elapsed = current_time - self._pinch_start_time
        if elapsed >= self._pinch_hold_threshold:
            self._is_dragging = True
            return 'pinch_hold', 'Pinch Hold'
        return 'pinch', 'Pinch'

    def _apply_stability_filter(self, gesture_name, display_name, handedness, finger_states):
        if gesture_name == self._current_gesture:
            self._gesture_count += 1
        else:
            self._current_gesture = gesture_name
            self._gesture_count = 1

        required = self.stability_frames
        if gesture_name in self.DANGEROUS_GESTURES:
            required = self.stability_frames * 3

        if self._gesture_count >= required:
            result = GestureResult(
                name=gesture_name, display_name=display_name,
                confidence=min(1.0, self._gesture_count / (required * 2)),
                handedness=handedness, finger_states=finger_states,
                timestamp=time.time()
            )
            self._last_confirmed_gesture = gesture_name
            return result

        return None

    def _reset_stability(self):
        self._current_gesture = None
        self._gesture_count = 0

    def get_last_gesture(self):
        return self._last_confirmed_gesture

    def is_dragging(self):
        return self._is_dragging

    def update_config(self, stability_frames=None, pinch_threshold=None):
        changed = False
        if stability_frames is not None and stability_frames != self.stability_frames:
            self.stability_frames = stability_frames
            changed = True
        if pinch_threshold is not None and pinch_threshold != self.classifier.pinch_threshold:
            self.classifier.pinch_threshold = pinch_threshold
            changed = True
        if changed:
            logger.info("GestureDetector config updated: stability=%s", self.stability_frames)

    def reset(self):
        self._reset_stability()
        self._pinch_start_time = None
        self._is_dragging = False
        self._last_confirmed_gesture = None
        self._peace_start_time = None
        self._screenshot_triggered = False
        self.classifier.reset_wave_history()
