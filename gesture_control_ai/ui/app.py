"""
Main Application Window
Window utama CustomTkinter dengan sidebar navigasi dan manajemen frame.
Mengatur semua thread (kamera, suara) dan menghubungkan komponen.
"""

import customtkinter as ctk
import cv2
import json
import os
import sys
import time
import logging
import threading
import queue
from PIL import Image, ImageTk

from vision.hand_tracker import HandTracker
from vision.gesture_detector import GestureDetector, GestureResult
from actions.app_launcher import AppLauncher
from actions.system_control import SystemControl
from actions.mouse_control import MouseControl

logger = logging.getLogger(__name__)

# ============ WARNA TEMA NEON ============
COLORS = {
    'bg_dark': '#0a0a1a',
    'bg_secondary': '#111128',
    'bg_card': '#1a1a3e',
    'bg_card_hover': '#222255',
    'sidebar_bg': '#0d0d24',
    'accent_cyan': '#00d4ff',
    'accent_purple': '#7b2fff',
    'accent_green': '#00ff88',
    'accent_red': '#ff3366',
    'accent_yellow': '#ffcc00',
    'accent_orange': '#ff8800',
    'text_primary': '#ffffff',
    'text_secondary': '#8888aa',
    'text_muted': '#555577',
    'border': '#2a2a5e',
    'success': '#00ff88',
    'error': '#ff3366',
    'warning': '#ffcc00',
}


class GestureControlApp(ctk.CTk):
    """
    Aplikasi utama Gesture Control AI.
    Mengelola window utama, sidebar, dan semua frame konten.
    """

    def __init__(self, config_path='config/gestures.json'):
        super().__init__()

        # ===== KONFIGURASI WINDOW =====
        self.title("✋ Gesture Control AI")
        self.geometry("1280x800")
        self.minsize(1024, 700)

        # Set tema
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.configure(fg_color=COLORS['bg_dark'])

        # ===== LOAD KONFIGURASI =====
        self.config_path = config_path
        self.config = self._load_config()

        # ===== INISIALISASI KOMPONEN =====
        self.hand_tracker = None
        self.gesture_detector = None
        self.app_launcher = AppLauncher(self.config.get('applications', {}))
        self.system_control = SystemControl()
        self.mouse_control = MouseControl(
            sensitivity=self.config['settings'].get('mouse_sensitivity', 1.0),
            smoothing_factor=self.config['settings'].get('smoothing_factor', 0.3)
        )

        # ===== STATE =====
        self.camera_running = False
        self.camera_thread = None
        self.frame_queue = queue.Queue(maxsize=2)
        self.cap = None

        # Cooldown system
        self.cooldown_tracker = {}  # {gesture_name: last_trigger_time}
        self.cooldown_seconds = self.config['settings'].get('cooldown_seconds', 3)

        # Gesture log
        self.gesture_log = []  # List of (timestamp, gesture_name, action_message)
        self.last_gesture_name = ""
        self.last_action_message = ""

        # Voice feedback
        self.voice_enabled = self.config['settings'].get('voice_enabled', True)
        self.voice_queue = queue.Queue()
        self.voice_thread = None
        self._start_voice_thread()

        # Toast notification
        self.toast_label = None
        self.toast_after_id = None

        # ===== BUILD UI =====
        self._build_sidebar()
        self._build_content_area()

        # Default: tampilkan Dashboard
        self.current_frame_name = None
        self.show_frame('dashboard')

        # ===== HANDLE CLOSE =====
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        logger.info("GestureControlApp initialized")

    # ================================================================
    #  KONFIGURASI
    # ================================================================

    def _load_config(self):
        """Load konfigurasi dari file JSON."""
        try:
            # Tentukan base directory
            if getattr(sys, 'frozen', False):
                base_dir = os.path.dirname(sys.executable)
            else:
                base_dir = os.path.dirname(os.path.abspath(__file__))
                base_dir = os.path.dirname(base_dir)  # Naik satu level dari ui/

            full_path = os.path.join(base_dir, self.config_path)

            if os.path.exists(full_path):
                with open(full_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                logger.info("Config loaded from %s", full_path)
                return config
            else:
                logger.warning("Config file not found: %s, using defaults", full_path)
                return self._default_config()
        except Exception as e:
            logger.error("Failed to load config: %s", str(e))
            return self._default_config()

    def _default_config(self):
        """Mengembalikan konfigurasi default."""
        return {
            "gestures": {
                "thumbs_up": {"display_name": "Thumbs Up", "action_type": "launch_app", "action_value": "chrome", "enabled": True},
                "peace_sign": {"display_name": "Peace Sign", "action_type": "launch_app", "action_value": "steam", "enabled": True},
                "three_fingers": {"display_name": "Three Fingers", "action_type": "launch_app", "action_value": "roblox", "enabled": True},
                "open_palm": {"display_name": "Open Palm", "action_type": "launch_app", "action_value": "explorer", "enabled": True},
                "closed_fist": {"display_name": "Closed Fist", "action_type": "system", "action_value": "close_window", "enabled": True},
                "wave_right": {"display_name": "Wave Right", "action_type": "system", "action_value": "next_desktop", "enabled": True},
                "wave_left": {"display_name": "Wave Left", "action_type": "system", "action_value": "prev_desktop", "enabled": True},
                "pinch": {"display_name": "Pinch", "action_type": "mouse", "action_value": "left_click", "enabled": True},
                "pinch_hold": {"display_name": "Pinch Hold", "action_type": "mouse", "action_value": "drag", "enabled": True},
                "index_finger": {"display_name": "Index Finger Only", "action_type": "mouse", "action_value": "move_cursor", "enabled": True},
            },
            "applications": {
                "chrome": {"display_name": "Google Chrome", "path": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", "alt_paths": []},
                "notepad": {"display_name": "Notepad", "path": "notepad.exe", "alt_paths": []},
                "calculator": {"display_name": "Calculator", "path": "calc.exe", "alt_paths": []},
                "explorer": {"display_name": "File Explorer", "path": "explorer.exe", "alt_paths": []},
            },
            "settings": {
                "cooldown_seconds": 3,
                "camera_index": 0,
                "voice_enabled": True,
                "voice_rate": 150,
                "mouse_sensitivity": 1.0,
                "smoothing_factor": 0.3,
                "stability_frames": 3,
                "detection_confidence": 0.7,
                "tracking_confidence": 0.6,
            }
        }

    def save_config(self):
        """Simpan konfigurasi ke file JSON."""
        try:
            if getattr(sys, 'frozen', False):
                base_dir = os.path.dirname(sys.executable)
            else:
                base_dir = os.path.dirname(os.path.abspath(__file__))
                base_dir = os.path.dirname(base_dir)

            full_path = os.path.join(base_dir, self.config_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)

            with open(full_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            logger.info("Config saved to %s", full_path)
        except Exception as e:
            logger.error("Failed to save config: %s", str(e))

    # ================================================================
    #  SIDEBAR
    # ================================================================

    def _build_sidebar(self):
        """Membuat sidebar navigasi di sisi kiri."""
        self.sidebar = ctk.CTkFrame(
            self, width=220, corner_radius=0,
            fg_color=COLORS['sidebar_bg'],
            border_width=1,
            border_color=COLORS['border']
        )
        self.sidebar.grid(row=0, column=0, sticky="nsw")
        self.sidebar.grid_propagate(False)

        # ===== LOGO / JUDUL =====
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=15, pady=(25, 5))

        title_label = ctk.CTkLabel(
            logo_frame,
            text="✋ Gesture",
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color=COLORS['accent_cyan']
        )
        title_label.pack(anchor="w")

        subtitle_label = ctk.CTkLabel(
            logo_frame,
            text="Control AI",
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color=COLORS['accent_purple']
        )
        subtitle_label.pack(anchor="w")

        version_label = ctk.CTkLabel(
            logo_frame,
            text="v1.0.0  •  Desktop",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=COLORS['text_muted']
        )
        version_label.pack(anchor="w", pady=(2, 0))

        # Garis pemisah
        separator = ctk.CTkFrame(self.sidebar, height=1, fg_color=COLORS['border'])
        separator.pack(fill="x", padx=15, pady=(20, 15))

        # ===== TOMBOL NAVIGASI =====
        self.nav_buttons = {}
        nav_items = [
            ('dashboard', '📊', 'Dashboard'),
            ('gestures', '🤚', 'Gesture Manager'),
            ('apps', '🚀', 'App Manager'),
            ('settings', '⚙️', 'Settings'),
            ('logs', '📋', 'Logs'),
        ]

        for frame_name, icon, label_text in nav_items:
            btn = ctk.CTkButton(
                self.sidebar,
                text=f"  {icon}  {label_text}",
                font=ctk.CTkFont(family="Segoe UI", size=14),
                anchor="w",
                height=42,
                corner_radius=10,
                fg_color="transparent",
                text_color=COLORS['text_secondary'],
                hover_color=COLORS['bg_card'],
                command=lambda fn=frame_name: self.show_frame(fn)
            )
            btn.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[frame_name] = btn

        # ===== SPACER =====
        spacer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        spacer.pack(fill="both", expand=True)

        # ===== TOMBOL KAMERA =====
        self.camera_btn = ctk.CTkButton(
            self.sidebar,
            text="▶  Start Camera",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            height=45,
            corner_radius=10,
            fg_color=COLORS['accent_cyan'],
            hover_color='#00b8d4',
            text_color='#000000',
            command=self._toggle_camera
        )
        self.camera_btn.pack(fill="x", padx=15, pady=(5, 15))

        # ===== STATUS =====
        self.status_label = ctk.CTkLabel(
            self.sidebar,
            text="● Camera Off",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=COLORS['text_muted']
        )
        self.status_label.pack(pady=(0, 20))

    # ================================================================
    #  AREA KONTEN
    # ================================================================

    def _build_content_area(self):
        """Membuat area konten utama di sisi kanan."""
        self.content_area = ctk.CTkFrame(
            self, corner_radius=0,
            fg_color=COLORS['bg_dark']
        )
        self.content_area.grid(row=0, column=1, sticky="nsew")

        # Buat grid responsive
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ===== INISIALISASI FRAMES =====
        self.frames = {}

        # Import dan buat frames (lazy import untuk menghindari circular)
        from ui.dashboard import DashboardFrame
        from ui.gesture_manager import GestureManagerFrame
        from ui.app_manager import AppManagerFrame
        from ui.settings import SettingsFrame

        self.frames['dashboard'] = DashboardFrame(self.content_area, self)
        self.frames['gestures'] = GestureManagerFrame(self.content_area, self)
        self.frames['apps'] = AppManagerFrame(self.content_area, self)
        self.frames['settings'] = SettingsFrame(self.content_area, self)

        # Semua frame di-grid tapi di-hide
        for frame in self.frames.values():
            frame.grid(row=0, column=0, sticky="nsew")

        self.content_area.grid_columnconfigure(0, weight=1)
        self.content_area.grid_rowconfigure(0, weight=1)

    def show_frame(self, frame_name):
        """
        Menampilkan frame yang dipilih dan menyembunyikan yang lain.

        Args:
            frame_name: Nama frame ('dashboard', 'gestures', 'apps', 'settings', 'logs')
        """
        # Log viewer dihandle di settings frame
        if frame_name == 'logs':
            frame_name = 'settings'
            if hasattr(self.frames.get('settings', None), 'show_logs_tab'):
                self.frames['settings'].show_logs_tab()

        # Update tombol navigasi
        for name, btn in self.nav_buttons.items():
            effective_name = 'settings' if name == 'logs' else name
            if effective_name == frame_name:
                btn.configure(
                    fg_color=COLORS['bg_card'],
                    text_color=COLORS['accent_cyan']
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=COLORS['text_secondary']
                )

        # Tampilkan frame
        if frame_name in self.frames:
            self.frames[frame_name].tkraise()
            self.current_frame_name = frame_name

            # Refresh frame jika perlu
            if hasattr(self.frames[frame_name], 'on_show'):
                self.frames[frame_name].on_show()

    # ================================================================
    #  KAMERA & DETEKSI
    # ================================================================

    def _toggle_camera(self):
        """Toggle kamera on/off."""
        if self.camera_running:
            self._stop_camera()
        else:
            self._start_camera()

    def _start_camera(self):
        """Memulai kamera dan thread deteksi."""
        if self.camera_running:
            return

        camera_index = self.config['settings'].get('camera_index', 0)

        # Buka kamera
        self.cap = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            # Coba tanpa DSHOW
            self.cap = cv2.VideoCapture(camera_index)

        if not self.cap.isOpened():
            logger.error("Failed to open camera %d", camera_index)
            self.status_label.configure(text="● Camera Error", text_color=COLORS['error'])
            self.show_toast("❌ Kamera tidak bisa dibuka!", COLORS['error'])
            return

        # Atur resolusi
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)

        # Inisialisasi tracker dan detector
        settings = self.config['settings']
        self.hand_tracker = HandTracker(
            max_hands=2,
            detection_confidence=settings.get('detection_confidence', 0.7),
            tracking_confidence=settings.get('tracking_confidence', 0.6)
        )
        self.gesture_detector = GestureDetector(
            stability_frames=settings.get('stability_frames', 3)
        )

        self.camera_running = True

        # Mulai thread kamera
        self.camera_thread = threading.Thread(target=self._camera_loop, daemon=True)
        self.camera_thread.start()

        # Mulai update UI
        self._update_ui()

        # Update tampilan tombol
        self.camera_btn.configure(
            text="⏹  Stop Camera",
            fg_color=COLORS['accent_red'],
            hover_color='#cc2952'
        )
        self.status_label.configure(text="● Camera Active", text_color=COLORS['success'])

        logger.info("Camera started (index=%d)", camera_index)
        self.show_toast("✓ Kamera aktif!", COLORS['success'])

    def _stop_camera(self):
        """Menghentikan kamera dan thread."""
        self.camera_running = False

        # Tunggu thread selesai
        if self.camera_thread and self.camera_thread.is_alive():
            self.camera_thread.join(timeout=2)

        # Lepaskan resource
        if self.cap:
            self.cap.release()
            self.cap = None

        if self.hand_tracker:
            self.hand_tracker.release()
            self.hand_tracker = None

        # Bersihkan queue
        while not self.frame_queue.empty():
            try:
                self.frame_queue.get_nowait()
            except queue.Empty:
                break

        # Reset mouse control
        self.mouse_control.reset()

        # Update tampilan tombol
        self.camera_btn.configure(
            text="▶  Start Camera",
            fg_color=COLORS['accent_cyan'],
            hover_color='#00b8d4'
        )
        self.status_label.configure(text="● Camera Off", text_color=COLORS['text_muted'])

        logger.info("Camera stopped")

    def _camera_loop(self):
        """
        Loop utama kamera yang berjalan di thread terpisah.
        Menangkap frame, memproses dengan MediaPipe, dan mendeteksi gesture.
        """
        logger.info("Camera loop started")

        while self.camera_running:
            try:
                ret, frame = self.cap.read()
                if not ret or frame is None:
                    continue

                # Flip horizontal untuk efek mirror
                frame = cv2.flip(frame, 1)

                # Proses dengan hand tracker
                tracker_result = self.hand_tracker.process_frame(frame)

                # Deteksi gesture untuk setiap tangan
                gesture_result = None
                gesture_label = ""
                finger_states = [0, 0, 0, 0, 0]

                if tracker_result['detected'] and tracker_result['hands']:
                    # Gunakan tangan pertama untuk deteksi gesture
                    hand = tracker_result['hands'][0]
                    gesture_result = self.gesture_detector.detect(hand)

                    # Ambil finger states dari classifier untuk debug
                    finger_states = self.gesture_detector.classifier.last_finger_states

                    # Jalankan aksi berdasarkan gesture
                    if gesture_result:
                        gesture_label = gesture_result.display_name
                        self._handle_gesture(gesture_result, hand)

                # Gambar debug overlay pada frame
                processed_frame = tracker_result['frame']
                self._draw_debug_overlay(
                    processed_frame, finger_states, gesture_label,
                    tracker_result['fps'], tracker_result['num_hands']
                )

                # Masukkan ke queue untuk UI
                frame_data = {
                    'frame': processed_frame,
                    'fps': tracker_result['fps'],
                    'num_hands': tracker_result['num_hands'],
                    'detected': tracker_result['detected'],
                    'gesture': gesture_result,
                }

                # Non-blocking put: buang frame lama jika queue penuh
                if self.frame_queue.full():
                    try:
                        self.frame_queue.get_nowait()
                    except queue.Empty:
                        pass

                self.frame_queue.put_nowait(frame_data)

            except Exception as e:
                logger.error("Camera loop error: %s", str(e))
                continue

        logger.info("Camera loop ended")

    def _draw_debug_overlay(self, frame, finger_states, gesture_label, fps, num_hands):
        """
        Menggambar debug overlay pada frame kamera.
        Menampilkan status jari, gesture terdeteksi, FPS, dan jumlah tangan.

        Args:
            frame: Frame BGR dari OpenCV
            finger_states: List [thumb, index, middle, ring, pinky]
            gesture_label: Nama gesture yang terdeteksi
            fps: FPS saat ini
            num_hands: Jumlah tangan terdeteksi
        """
        h, w, _ = frame.shape

        # Background semi-transparan di atas
        overlay = frame.copy()
        cv2.rectangle(overlay, (5, 5), (290, 110), (10, 10, 30), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)

        # FPS dan hand count
        cv2.putText(frame, f"FPS: {fps}", (15, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 212, 255), 1, cv2.LINE_AA)
        cv2.putText(frame, f"Hands: {num_hands}", (120, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 212, 255), 1, cv2.LINE_AA)

        # Status jari dengan ikon
        finger_names = ["Thumb", "Index", "Mid", "Ring", "Pinky"]
        finger_display = ""
        for i, (name, state) in enumerate(zip(finger_names, finger_states)):
            icon = "▲" if state == 1 else "▼"
            color = (0, 255, 136) if state == 1 else (51, 51, 255)
            x_pos = 15 + i * 55
            cv2.putText(frame, f"{icon}{name[0]}", (x_pos, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1, cv2.LINE_AA)

        # Pattern teks
        pattern_str = str(finger_states)
        cv2.putText(frame, f"Pattern: {pattern_str}", (15, 75),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (170, 170, 220), 1, cv2.LINE_AA)

        # Gesture terdeteksi
        if gesture_label:
            cv2.putText(frame, f"Gesture: {gesture_label}", (15, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 136), 2, cv2.LINE_AA)
        else:
            cv2.putText(frame, "Gesture: -", (15, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (100, 100, 150), 1, cv2.LINE_AA)

    def _handle_gesture(self, gesture_result, hand_data):
        """
        Menangani gesture yang terdeteksi — menjalankan aksi yang sesuai.

        Args:
            gesture_result: GestureResult object
            hand_data: Data tangan dari tracker
        """
        gesture_name = gesture_result.name

        # Gesture mouse (tanpa cooldown)
        if gesture_name == 'index_finger':
            pos = self.gesture_detector.classifier.get_index_tip_position(
                hand_data['landmark_list']
            )
            if pos:
                self.mouse_control.move_cursor(pos[0], pos[1])
            return

        if gesture_name == 'pinch_hold':
            # Mulai/lanjutkan drag
            if not self.mouse_control.is_dragging():
                self.mouse_control.start_drag()
                self._log_action("Pinch Hold", "Drag dimulai")
            return

        if gesture_name == 'pinch_release':
            # Lepaskan drag
            self.mouse_control.stop_drag()
            self._log_action("Pinch Release", "Drag selesai")
            return

        # Cek cooldown untuk gesture non-mouse
        if not self._check_cooldown(gesture_name):
            return

        # Ambil konfigurasi gesture
        gesture_config = self.config['gestures'].get(gesture_name, {})
        if not gesture_config or not gesture_config.get('enabled', True):
            return

        action_type = gesture_config.get('action_type', '')
        action_value = gesture_config.get('action_value', '')
        display_name = gesture_config.get('display_name', gesture_name)

        success = False
        message = ""

        # Jalankan aksi berdasarkan tipe
        if action_type == 'launch_app':
            success, message = self.app_launcher.launch(action_value)
        elif action_type == 'system':
            success, message = self.system_control.execute_action(action_value)
        elif action_type == 'mouse':
            if action_value == 'left_click':
                success, message = self.mouse_control.left_click()
            elif action_value == 'right_click':
                success, message = self.mouse_control.right_click()

        # SELALU update cooldown setelah aksi dicoba (termasuk jika gagal/diblokir)
        # Ini mencegah spam berulang saat aksi diblokir (misal: close window pada app sendiri)
        self.cooldown_tracker[gesture_name] = time.time()

        # Update state jika berhasil
        if success:
            self.last_gesture_name = display_name
            self.last_action_message = message
            self._log_action(display_name, message)

            # Toast notification
            self.show_toast(f"✓ {display_name}\n{message}", COLORS['success'])

            # Voice feedback
            if self.voice_enabled:
                self._speak(message)

            logger.info("[GESTURE] %s → %s", display_name, message)

    def _check_cooldown(self, gesture_name):
        """
        Cek apakah gesture sudah melewati masa cooldown.

        Args:
            gesture_name: Nama gesture

        Returns:
            True jika boleh dijalankan, False jika masih cooldown
        """
        last_time = self.cooldown_tracker.get(gesture_name, 0)
        return (time.time() - last_time) >= self.cooldown_seconds

    def _log_action(self, gesture_name, message):
        """
        Mencatat aksi ke log internal.

        Args:
            gesture_name: Nama gesture
            message: Pesan aksi
        """
        timestamp = time.strftime("%H:%M:%S")
        self.gesture_log.append((timestamp, gesture_name, message))

        # Batasi log di memori
        if len(self.gesture_log) > 100:
            self.gesture_log = self.gesture_log[-100:]

    # ================================================================
    #  UI UPDATE
    # ================================================================

    def _update_ui(self):
        """Update UI dari frame queue (dipanggil via after())."""
        if not self.camera_running:
            return

        try:
            # Ambil frame terbaru dari queue
            frame_data = None
            while not self.frame_queue.empty():
                frame_data = self.frame_queue.get_nowait()

            # Update dashboard jika ada frame baru
            if frame_data and self.current_frame_name == 'dashboard':
                dashboard = self.frames.get('dashboard')
                if dashboard:
                    dashboard.update_display(frame_data)

        except Exception as e:
            logger.error("UI update error: %s", str(e))

        # Schedule update berikutnya (~33ms = ~30 FPS)
        if self.camera_running:
            self.after(33, self._update_ui)

    # ================================================================
    #  TOAST NOTIFICATION
    # ================================================================

    def show_toast(self, message, color=None):
        """
        Menampilkan toast notification di atas window.

        Args:
            message: Pesan toast
            color: Warna teks (default: accent_cyan)
        """
        if color is None:
            color = COLORS['accent_cyan']

        try:
            # Hapus toast sebelumnya
            if self.toast_after_id:
                self.after_cancel(self.toast_after_id)

            if self.toast_label:
                self.toast_label.destroy()

            # Buat toast baru
            self.toast_label = ctk.CTkLabel(
                self,
                text=message,
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                text_color=color,
                fg_color=COLORS['bg_card'],
                corner_radius=12,
                padx=20,
                pady=10
            )
            self.toast_label.place(relx=0.5, rely=0.02, anchor="n")

            # Auto-hide setelah 3 detik
            self.toast_after_id = self.after(3000, self._hide_toast)

        except Exception:
            pass

    def _hide_toast(self):
        """Sembunyikan toast notification."""
        if self.toast_label:
            try:
                self.toast_label.destroy()
            except Exception:
                pass
            self.toast_label = None

    # ================================================================
    #  VOICE FEEDBACK
    # ================================================================

    def _start_voice_thread(self):
        """Memulai thread voice feedback (pyttsx3)."""
        self.voice_thread = threading.Thread(target=self._voice_loop, daemon=True)
        self.voice_thread.start()
        logger.info("Voice thread started")

    def _voice_loop(self):
        """Loop voice feedback yang berjalan di thread terpisah."""
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.setProperty('rate', self.config['settings'].get('voice_rate', 150))

            # Set voice (coba gunakan voice yang tersedia)
            voices = engine.getProperty('voices')
            if voices and len(voices) > 0:
                engine.setProperty('voice', voices[0].id)

            while True:
                try:
                    text = self.voice_queue.get(timeout=1)
                    if text is None:
                        break  # Signal untuk stop
                    if self.voice_enabled:
                        engine.say(text)
                        engine.runAndWait()
                except queue.Empty:
                    continue
                except Exception as e:
                    logger.error("Voice error: %s", str(e))
                    continue

        except ImportError:
            logger.warning("pyttsx3 not available, voice feedback disabled")
        except Exception as e:
            logger.error("Voice thread error: %s", str(e))

    def _speak(self, text):
        """
        Menambahkan teks ke antrian voice.

        Args:
            text: Teks yang akan diucapkan
        """
        try:
            self.voice_queue.put_nowait(text)
        except queue.Full:
            pass

    # ================================================================
    #  CLEANUP
    # ================================================================

    def _on_close(self):
        """Handler saat window ditutup."""
        logger.info("Application closing...")

        # Stop kamera
        self._stop_camera()

        # Stop voice
        try:
            self.voice_queue.put_nowait(None)
        except queue.Full:
            pass

        # Simpan config
        self.save_config()

        # Tutup window
        self.destroy()
