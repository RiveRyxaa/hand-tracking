"""
Gesture Control AI - CMD Mode
==============================
Aplikasi kontrol laptop menggunakan gesture tangan.
Berjalan di terminal dengan tampilan OpenCV window.

Kontrol:
  Q      = Quit
  SPACE  = Pause/Resume deteksi
  R      = Reset detector

Gesture:
  Thumbs Up (👍)        → Buka Chrome
  Peace Sign (✌️)       → Buka Steam (tahan 2 detik = Screenshot)
  Three Fingers (🤟)    → Buka Notepad
  Open Palm (🖐️)        → Buka File Explorer
  Closed Fist (✊)       → Tutup jendela aktif
  Wave Right (👉)       → Desktop berikutnya
  Wave Left (👈)        → Desktop sebelumnya
  Index Finger (☝️)     → Gerakkan cursor
  Pinch (🤏)            → Klik kiri
  
  Tangan Kanan [1,1,0,0,0] → Volume Control
  Tangan Kiri  [1,1,0,0,0] → Brightness Control

Jalankan: python main.py
"""

import cv2
import numpy as np
import json
import os
import sys
import time
import logging
from logging.handlers import RotatingFileHandler


# ================================================================
#  SETUP
# ================================================================

def setup_logging():
    """Konfigurasi logging ke file + terminal."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    log_dir = os.path.join(base_dir, 'logs')
    os.makedirs(log_dir, exist_ok=True)

    log_format = logging.Formatter(
        '[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s',
        datefmt='%H:%M:%S'
    )

    file_handler = RotatingFileHandler(
        os.path.join(log_dir, 'app.log'),
        maxBytes=5 * 1024 * 1024, backupCount=3, encoding='utf-8'
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(log_format)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(log_format)

    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(file_handler)
    root.addHandler(console_handler)

    # Kurangi noise dari library
    logging.getLogger('PIL').setLevel(logging.WARNING)
    logging.getLogger('comtypes').setLevel(logging.WARNING)
    logging.getLogger('screen_brightness_control').setLevel(logging.ERROR)

    return logging.getLogger(__name__)


def load_config():
    """Load konfigurasi dari gestures.json."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(base_dir, 'config', 'gestures.json')

    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    # Default config
    return {
        "gestures": {
            "thumbs_up": {"display_name": "Thumbs Up", "action_type": "launch_app", "action_value": "chrome", "enabled": True},
            "peace_sign": {"display_name": "Peace Sign", "action_type": "launch_app", "action_value": "steam", "enabled": True},
            "three_fingers": {"display_name": "Three Fingers", "action_type": "launch_app", "action_value": "notepad", "enabled": True},
            "open_palm": {"display_name": "Open Palm", "action_type": "launch_app", "action_value": "explorer", "enabled": True},
            "closed_fist": {"display_name": "Closed Fist", "action_type": "system", "action_value": "close_window", "enabled": True},
            "wave_right": {"display_name": "Wave Right", "action_type": "system", "action_value": "next_desktop", "enabled": True},
            "wave_left": {"display_name": "Wave Left", "action_type": "system", "action_value": "prev_desktop", "enabled": True},
            "pinch": {"display_name": "Pinch", "action_type": "mouse", "action_value": "left_click", "enabled": True},
            "index_finger": {"display_name": "Index Finger", "action_type": "mouse", "action_value": "move_cursor", "enabled": True},
        },
        "applications": {
            "chrome": {"display_name": "Google Chrome", "path": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"},
            "notepad": {"display_name": "Notepad", "path": "notepad.exe"},
            "explorer": {"display_name": "File Explorer", "path": "explorer.exe"},
        },
        "settings": {
            "cooldown_seconds": 3,
            "camera_index": 0,
            "stability_frames": 5,
            "detection_confidence": 0.7,
            "tracking_confidence": 0.6,
        }
    }


# ================================================================
#  OVERLAY DRAWING
# ================================================================

def draw_overlay(frame, finger_states, gesture_label, fps, num_hands,
                 volume_pct=-1, brightness_pct=-1, screenshot_progress=-1):
    """Menggambar overlay debug + system controls pada frame."""
    h, w, _ = frame.shape

    y = 15

    # --- Volume Bar (hanya saat aktif) ---
    if volume_pct >= 0:
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, y - 5), (260, y + 22), (10, 10, 30), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        _draw_bar(frame, 15, y, 200, 16, volume_pct / 100.0,
                  f"VOL {volume_pct}%", (0, 200, 255), (0, 100, 180))
        y += 25

    # --- Brightness Bar (hanya saat aktif) ---
    if brightness_pct >= 0:
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, y - 5), (260, y + 22), (10, 10, 30), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        _draw_bar(frame, 15, y, 200, 16, brightness_pct / 100.0,
                  f"BRT {brightness_pct}%", (0, 255, 255), (0, 180, 180))
        y += 25

    # --- Screenshot Progress ---
    if 0 <= screenshot_progress < 1.0:
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, y - 5), (260, y + 22), (10, 10, 30), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        _draw_bar(frame, 15, y, 200, 16, screenshot_progress,
                  f"SCREENSHOT {screenshot_progress:.0%}", (255, 100, 255), (180, 50, 180))

    # --- Screenshot flash ---
    if screenshot_progress >= 1.0:
        cv2.rectangle(frame, (0, 0), (w, h), (255, 255, 255), 15)
        cv2.putText(frame, "SCREENSHOT!", (w // 2 - 100, h // 2),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3, cv2.LINE_AA)


def _draw_bar(frame, x, y, bar_w, bar_h, fill, label, fill_color, bg_color):
    """Helper: menggambar progress bar."""
    cv2.rectangle(frame, (x, y), (x + bar_w, y + bar_h), bg_color, -1)
    fill_w = int(bar_w * max(0, min(1, fill)))
    if fill_w > 0:
        cv2.rectangle(frame, (x, y), (x + fill_w, y + bar_h), fill_color, -1)
    cv2.rectangle(frame, (x, y), (x + bar_w, y + bar_h), fill_color, 1)
    cv2.putText(frame, label, (x + 5, y + bar_h - 3),
                cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1, cv2.LINE_AA)


# ================================================================
#  MAIN LOOP
# ================================================================

def main():
    logger = setup_logging()
    config = load_config()
    settings = config.get('settings', {})

    print("\n" + "=" * 55)
    print("  ✋ rivegoodboy v2.0 — CMD Mode")
    print("=" * 55)
    print(f"  Python  : {sys.version.split()[0]}")
    print(f"  Platform: {sys.platform}")
    print("=" * 55)

    # --- Import modules ---
    from vision.hand_tracker import HandTracker
    from vision.gesture_detector import GestureDetector
    from actions.app_launcher import AppLauncher
    from actions.system_control import SystemControl
    from actions.mouse_control import MouseControl
    from actions.volume_control import VolumeControl
    from actions.brightness_control import BrightnessControl
    from actions.screenshot_control import ScreenshotControl

    # --- Init components ---
    hand_tracker = HandTracker(
        max_hands=2,
        detection_confidence=settings.get('detection_confidence', 0.7),
        tracking_confidence=settings.get('tracking_confidence', 0.6)
    )
    gesture_detector = GestureDetector(
        stability_frames=settings.get('stability_frames', 5)
    )
    app_launcher = AppLauncher(config.get('applications', {}))
    system_control = SystemControl()
    mouse_control = MouseControl(
        sensitivity=settings.get('mouse_sensitivity', 1.0),
        smoothing_factor=settings.get('smoothing_factor', 0.3)
    )
    volume_control = VolumeControl()
    brightness_control = BrightnessControl()
    screenshot_control = ScreenshotControl()

    print(f"\n  Volume   : {'✅ Ready' if volume_control.is_available() else '❌ Not available'}")
    print(f"  Brightness: {'✅ Ready' if brightness_control.is_available() else '❌ Not available'}")

    # --- Open camera ---
    cam_idx = settings.get('camera_index', 0)
    cap = cv2.VideoCapture(cam_idx, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap = cv2.VideoCapture(cam_idx)
    if not cap.isOpened():
        print(f"\n❌ Gagal membuka kamera (index={cam_idx})")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)

    print(f"\n  Camera #{cam_idx}: ✅ Active")
    print("\n" + "-" * 55)
    print("  Kontrol keyboard:")
    print("    Q     = Quit")
    print("    SPACE = Pause/Resume")
    print("    R     = Reset detector")
    print("-" * 55)
    print("  Gesture aktif:")
    for gname, gdata in config.get('gestures', {}).items():
        if gdata.get('enabled', True):
            print(f"    {gdata['display_name']:20s} → {gdata.get('action_value', '')}")
    print(f"    {'Volume Control':20s} → Tangan kanan [1,1,0,0,0]")
    print(f"    {'Brightness Control':20s} → Tangan kiri  [1,1,0,0,0]")
    print(f"    {'Screenshot':20s} → Peace sign tahan 2 detik")
    print("-" * 55 + "\n")

    # --- State ---
    cooldown_tracker = {}
    cooldown_seconds = settings.get('cooldown_seconds', 3)
    paused = False
    current_volume = volume_control.get_volume() if volume_control.is_available() else -1
    current_brightness = brightness_control.get_brightness() if brightness_control.is_available() else -1
    screenshot_flash_until = 0
    is_fullscreen = True

    # --- Setup fullscreen window ---
    window_name = "rivegoodboy"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                continue

            frame = cv2.flip(frame, 1)

            finger_states = [0, 0, 0, 0, 0]
            gesture_label = ""
            show_volume = -1
            show_brightness = -1
            show_screenshot = -1

            if not paused:
                # --- Process frame ---
                result = hand_tracker.process_frame(frame)
                frame = result['frame']

                if result['detected'] and result['hands']:
                    hand = result['hands'][0]
                    gesture = gesture_detector.detect(hand)
                    finger_states = gesture_detector.classifier.last_finger_states

                    if gesture:
                        gname = gesture.name
                        gesture_label = gesture.display_name

                        # === VOLUME CONTROL ===
                        if gname == 'volume_control' and volume_control.is_available():
                            vol = int(gesture.slider_value * 100)
                            volume_control.set_volume(vol)
                            current_volume = vol
                            show_volume = vol

                        # === BRIGHTNESS CONTROL ===
                        elif gname == 'brightness_control' and brightness_control.is_available():
                            brt = int(gesture.slider_value * 100)
                            brightness_control.set_brightness(brt)
                            current_brightness = brt
                            show_brightness = brt

                        # === SCREENSHOT PROGRESS ===
                        elif gname == 'peace_sign_hold':
                            show_screenshot = gesture.slider_value

                        # === SCREENSHOT TRIGGER ===
                        elif gname == 'screenshot':
                            success, path = screenshot_control.take_screenshot()
                            if success:
                                print(f"  📸 Screenshot: {path}")
                                show_screenshot = 1.0
                                screenshot_flash_until = time.time() + 1.0

                        # === MOUSE: Index finger ===
                        elif gname == 'index_finger':
                            pos = gesture_detector.classifier.get_index_tip_position(
                                hand['landmark_list']
                            )
                            if pos:
                                mouse_control.move_cursor(pos[0], pos[1])

                        # === MOUSE: Pinch hold ===
                        elif gname == 'pinch_hold':
                            if not mouse_control.is_dragging():
                                mouse_control.start_drag()
                                print("  🖱️ Drag dimulai")

                        elif gname == 'pinch_release':
                            mouse_control.stop_drag()
                            print("  🖱️ Drag selesai")

                        # === AKSI DENGAN COOLDOWN ===
                        elif gname not in ('peace_sign_hold',):
                            last_time = cooldown_tracker.get(gname, 0)
                            if (time.time() - last_time) >= cooldown_seconds:
                                cooldown_tracker[gname] = time.time()

                                gesture_config = config.get('gestures', {}).get(gname, {})
                                if gesture_config and gesture_config.get('enabled', True):
                                    action_type = gesture_config.get('action_type', '')
                                    action_value = gesture_config.get('action_value', '')

                                    success = False
                                    msg = ""

                                    if action_type == 'launch_app':
                                        success, msg = app_launcher.launch(action_value)
                                    elif action_type == 'system':
                                        success, msg = system_control.execute_action(action_value)
                                    elif action_type == 'mouse':
                                        if action_value == 'left_click':
                                            success, msg = mouse_control.left_click()

                                    if success:
                                        print(f"  ✅ [{gesture.display_name}] → {msg}")

                # Volume/brightness bar hanya tampil saat AKTIF mengontrol
                # (tidak tampil terus-menerus)

                # Screenshot flash effect
                if time.time() < screenshot_flash_until:
                    show_screenshot = 1.0

                # Draw overlay
                draw_overlay(frame, finger_states, gesture_label,
                            result['fps'], result['num_hands'],
                            show_volume, show_brightness, show_screenshot)
            else:
                # Paused
                cv2.putText(frame, "PAUSED", (frame.shape[1]//2 - 80, frame.shape[0]//2),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3, cv2.LINE_AA)

            # --- Show frame (fullscreen) ---
            cv2.imshow(window_name, frame)

            # --- Keyboard ---
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q') or key == 27:  # Q atau ESC
                print("\n  👋 Shutting down...")
                break
            elif key == ord(' '):
                paused = not paused
                print(f"  {'⏸️ PAUSED' if paused else '▶️ RESUMED'}")
            elif key == ord('r'):
                gesture_detector.reset()
                mouse_control.reset()
                print("  🔄 Detector reset")
            elif key == ord('f'):
                is_fullscreen = not is_fullscreen
                if is_fullscreen:
                    cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
                else:
                    cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_NORMAL)
                print(f"  {'🖥️ FULLSCREEN' if is_fullscreen else '🪟 WINDOWED'}")

    except KeyboardInterrupt:
        print("\n  👋 Interrupted")

    finally:
        cap.release()
        hand_tracker.release()
        cv2.destroyAllWindows()
        print("\n  ✅ Cleanup complete")
        print("=" * 55 + "\n")


if __name__ == "__main__":
    main()
