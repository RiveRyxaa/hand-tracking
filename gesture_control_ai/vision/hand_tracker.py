"""
Hand Tracker Module
Wrapper untuk MediaPipe HandLandmarker (Tasks API) yang menangkap
dan memproses frame dari webcam untuk mendeteksi tangan secara real-time.

Menggunakan MediaPipe Tasks API (bukan mp.solutions yang sudah deprecated).
Model hand_landmarker.task akan didownload otomatis saat pertama kali dijalankan.
"""

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision
import time
import logging
import numpy as np
import os
import sys
import urllib.request

logger = logging.getLogger(__name__)

# URL download model hand landmarker
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"

# Koneksi antar landmark tangan untuk menggambar
# (sama dengan mp.solutions.hands.HAND_CONNECTIONS)
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),        # Thumb
    (0, 5), (5, 6), (6, 7), (7, 8),        # Index finger
    (5, 9), (9, 10), (10, 11), (11, 12),    # Middle finger
    (9, 13), (13, 14), (14, 15), (15, 16),  # Ring finger
    (13, 17), (17, 18), (18, 19), (19, 20), # Pinky
    (0, 17),                                 # Palm
]


def get_model_path():
    """
    Mendapatkan path ke model hand_landmarker.task.
    Download otomatis jika belum ada.

    Returns:
        str: Path absolut ke file model
    """
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        base_dir = os.path.dirname(base_dir)  # Naik ke root project

    assets_dir = os.path.join(base_dir, 'assets')
    os.makedirs(assets_dir, exist_ok=True)

    model_path = os.path.join(assets_dir, 'hand_landmarker.task')

    if not os.path.exists(model_path):
        logger.info("Downloading hand_landmarker.task model...")
        print("📥 Mengunduh model hand_landmarker.task (~14MB)...")
        print("   Ini hanya dilakukan sekali saat pertama kali.")
        try:
            urllib.request.urlretrieve(MODEL_URL, model_path)
            logger.info("Model downloaded successfully to %s", model_path)
            print("✅ Model berhasil diunduh!")
        except Exception as e:
            logger.error("Failed to download model: %s", str(e))
            print(f"❌ Gagal mengunduh model: {e}")
            print(f"   Silakan download manual dari:\n   {MODEL_URL}")
            print(f"   Simpan ke: {model_path}")
            raise

    return model_path


class HandTracker:
    """
    Mendeteksi tangan dalam frame video menggunakan MediaPipe HandLandmarker (Tasks API).
    Mendukung deteksi hingga 2 tangan dengan landmark dan handedness.
    """

    def __init__(self, max_hands=2, detection_confidence=0.7, tracking_confidence=0.6):
        """
        Inisialisasi HandTracker.

        Args:
            max_hands: Jumlah maksimal tangan yang dideteksi (default: 2)
            detection_confidence: Ambang batas kepercayaan deteksi (0.0-1.0)
            tracking_confidence: Ambang batas kepercayaan tracking (0.0-1.0)
        """
        self.max_hands = max_hands
        self.detection_confidence = detection_confidence
        self.tracking_confidence = tracking_confidence

        # Download model jika belum ada
        model_path = get_model_path()

        # Inisialisasi HandLandmarker dengan Tasks API
        base_options = mp_python.BaseOptions(
            model_asset_path=model_path
        )

        options = mp_vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=mp_vision.RunningMode.VIDEO,
            num_hands=self.max_hands,
            min_hand_detection_confidence=self.detection_confidence,
            min_hand_presence_confidence=self.detection_confidence,
            min_tracking_confidence=self.tracking_confidence
        )

        self.landmarker = mp_vision.HandLandmarker.create_from_options(options)

        # Timestamp counter untuk VIDEO mode (harus monotonically increasing)
        self._timestamp_ms = 0

        # FPS tracking
        self._prev_time = time.time()
        self._fps = 0
        self._fps_buffer = []
        self._fps_buffer_size = 10  # Rata-rata 10 frame terakhir

        # Warna untuk menggambar landmark (BGR)
        self._landmark_color = (255, 212, 0)   # Cyan neon
        self._connection_color = (255, 47, 123) # Ungu neon

        logger.info("HandTracker initialized: max_hands=%d, det_conf=%.2f, track_conf=%.2f",
                     max_hands, detection_confidence, tracking_confidence)

    def process_frame(self, frame):
        """
        Memproses satu frame video untuk mendeteksi tangan.

        Args:
            frame: Frame BGR dari OpenCV (numpy array)

        Returns:
            dict berisi:
                - 'frame': Frame dengan landmark tergambar
                - 'hands': List of hand data, masing-masing berisi:
                    - 'handedness': 'Left' atau 'Right'
                    - 'landmark_list': List of dict {'x','y','z','px','py'}
                - 'num_hands': Jumlah tangan terdeteksi
                - 'fps': FPS saat ini
                - 'detected': Boolean apakah ada tangan terdeteksi
        """
        result = {
            'frame': frame,
            'hands': [],
            'num_hands': 0,
            'fps': self._fps,
            'detected': False
        }

        if frame is None:
            return result

        # Konversi BGR ke RGB (MediaPipe membutuhkan RGB)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Buat MediaPipe Image
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        # Increment timestamp (harus selalu naik)
        self._timestamp_ms += 33  # ~30 FPS

        # Proses dengan HandLandmarker
        try:
            mp_results = self.landmarker.detect_for_video(mp_image, self._timestamp_ms)
        except Exception as e:
            logger.error("HandLandmarker detection error: %s", str(e))
            self._update_fps()
            result['fps'] = self._fps
            return result

        # Update FPS
        self._update_fps()
        result['fps'] = self._fps

        # Proses hasil deteksi
        if mp_results.hand_landmarks and mp_results.handedness:
            result['detected'] = True
            result['num_hands'] = len(mp_results.hand_landmarks)

            h, w, _ = frame.shape

            for hand_landmarks, handedness_info in zip(
                mp_results.hand_landmarks,
                mp_results.handedness
            ):
                # Ambil label handedness (Left/Right)
                hand_label = handedness_info[0].category_name

                # Konversi landmarks ke list koordinat
                landmark_list = []
                for lm in hand_landmarks:
                    landmark_list.append({
                        'x': lm.x,
                        'y': lm.y,
                        'z': lm.z,
                        'px': int(lm.x * w),  # Pixel x
                        'py': int(lm.y * h)   # Pixel y
                    })

                hand_data = {
                    'handedness': hand_label,
                    'landmark_list': landmark_list
                }
                result['hands'].append(hand_data)

                # Gambar landmark pada frame
                self._draw_landmarks(frame, landmark_list)

        result['frame'] = frame
        return result

    def _draw_landmarks(self, frame, landmark_list):
        """
        Menggambar landmark tangan pada frame dengan style neon.
        Implementasi manual karena mp.solutions.drawing_utils tidak tersedia.

        Args:
            frame: Frame BGR
            landmark_list: List of dict {'x', 'y', 'z', 'px', 'py'}
        """
        if not landmark_list or len(landmark_list) < 21:
            return

        # Gambar koneksi (garis)
        for start_idx, end_idx in HAND_CONNECTIONS:
            start = landmark_list[start_idx]
            end = landmark_list[end_idx]
            cv2.line(
                frame,
                (start['px'], start['py']),
                (end['px'], end['py']),
                self._connection_color,
                2,
                cv2.LINE_AA
            )

        # Gambar landmark (titik)
        for lm in landmark_list:
            cv2.circle(
                frame,
                (lm['px'], lm['py']),
                4,
                self._landmark_color,
                -1,
                cv2.LINE_AA
            )
            # Outer ring
            cv2.circle(
                frame,
                (lm['px'], lm['py']),
                6,
                self._connection_color,
                1,
                cv2.LINE_AA
            )

    def _update_fps(self):
        """Menghitung FPS dengan rata-rata bergerak."""
        current_time = time.time()
        elapsed = current_time - self._prev_time
        self._prev_time = current_time

        if elapsed > 0:
            instant_fps = 1.0 / elapsed
            self._fps_buffer.append(instant_fps)

            # Batasi ukuran buffer
            if len(self._fps_buffer) > self._fps_buffer_size:
                self._fps_buffer.pop(0)

            # Hitung rata-rata
            self._fps = int(np.mean(self._fps_buffer))

    def update_config(self, detection_confidence=None, tracking_confidence=None):
        """
        Update konfigurasi tracker saat runtime.
        Memerlukan reinisialisasi landmarker.

        Args:
            detection_confidence: Ambang batas deteksi baru
            tracking_confidence: Ambang batas tracking baru
        """
        need_reinit = False

        if detection_confidence is not None and detection_confidence != self.detection_confidence:
            self.detection_confidence = detection_confidence
            need_reinit = True

        if tracking_confidence is not None and tracking_confidence != self.tracking_confidence:
            self.tracking_confidence = tracking_confidence
            need_reinit = True

        if need_reinit:
            self.landmarker.close()

            model_path = get_model_path()
            base_options = mp_python.BaseOptions(model_asset_path=model_path)
            options = mp_vision.HandLandmarkerOptions(
                base_options=base_options,
                running_mode=mp_vision.RunningMode.VIDEO,
                num_hands=self.max_hands,
                min_hand_detection_confidence=self.detection_confidence,
                min_hand_presence_confidence=self.detection_confidence,
                min_tracking_confidence=self.tracking_confidence
            )
            self.landmarker = mp_vision.HandLandmarker.create_from_options(options)
            self._timestamp_ms = 0  # Reset timestamp

            logger.info("HandTracker reconfigured: det_conf=%.2f, track_conf=%.2f",
                        self.detection_confidence, self.tracking_confidence)

    def release(self):
        """Melepaskan resource MediaPipe."""
        try:
            self.landmarker.close()
        except Exception:
            pass
        logger.info("HandTracker released")

    def get_fps(self):
        """Mengembalikan FPS saat ini."""
        return self._fps
