"""
Dashboard Frame
Halaman utama yang menampilkan live camera preview,
status deteksi, FPS counter, dan log aksi terbaru.
"""

import customtkinter as ctk
from PIL import Image, ImageTk
import cv2
import time
import logging

logger = logging.getLogger(__name__)

# Warna tema
COLORS = {
    'bg_dark': '#0a0a1a',
    'bg_secondary': '#111128',
    'bg_card': '#1a1a3e',
    'bg_card_hover': '#222255',
    'accent_cyan': '#00d4ff',
    'accent_purple': '#7b2fff',
    'accent_green': '#00ff88',
    'accent_red': '#ff3366',
    'accent_yellow': '#ffcc00',
    'text_primary': '#ffffff',
    'text_secondary': '#8888aa',
    'text_muted': '#555577',
    'border': '#2a2a5e',
}


class DashboardFrame(ctk.CTkFrame):
    """
    Frame Dashboard - menampilkan preview kamera real-time
    dengan informasi deteksi gesture.
    """

    def __init__(self, parent, app):
        """
        Args:
            parent: Widget parent (content area)
            app: Referensi ke GestureControlApp
        """
        super().__init__(parent, fg_color=COLORS['bg_dark'], corner_radius=0)
        self.app = app

        self._build_ui()
        logger.info("DashboardFrame initialized")

    def _build_ui(self):
        """Membangun komponen UI dashboard."""

        # ===== HEADER =====
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 15))

        title = ctk.CTkLabel(
            header,
            text="📊  Dashboard",
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color=COLORS['text_primary']
        )
        title.pack(side="left")

        subtitle = ctk.CTkLabel(
            header,
            text="Real-time Hand Gesture Detection",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS['text_muted']
        )
        subtitle.pack(side="left", padx=(15, 0), pady=(5, 0))

        # ===== MAIN CONTENT =====
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        main_container.grid_columnconfigure(0, weight=3)
        main_container.grid_columnconfigure(1, weight=1)
        main_container.grid_rowconfigure(0, weight=1)

        # ===== KOLOM KIRI: CAMERA PREVIEW =====
        left_col = ctk.CTkFrame(main_container, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_col.grid_rowconfigure(0, weight=1)
        left_col.grid_columnconfigure(0, weight=1)

        # Camera container
        camera_card = ctk.CTkFrame(
            left_col,
            fg_color=COLORS['bg_card'],
            corner_radius=15,
            border_width=1,
            border_color=COLORS['border']
        )
        camera_card.grid(row=0, column=0, sticky="nsew")
        camera_card.grid_rowconfigure(0, weight=1)
        camera_card.grid_columnconfigure(0, weight=1)

        # Camera label (menampilkan frame video)
        self.camera_label = ctk.CTkLabel(
            camera_card,
            text="📷 Kamera tidak aktif\n\nKlik 'Start Camera' di sidebar untuk memulai",
            font=ctk.CTkFont(family="Segoe UI", size=16),
            text_color=COLORS['text_muted'],
            fg_color=COLORS['bg_secondary'],
            corner_radius=12
        )
        self.camera_label.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        # ===== KOLOM KANAN: STATUS PANEL =====
        right_col = ctk.CTkFrame(main_container, fg_color="transparent", width=280)
        right_col.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right_col.grid_propagate(False)

        # ----- FPS Card -----
        fps_card = ctk.CTkFrame(
            right_col,
            fg_color=COLORS['bg_card'],
            corner_radius=15,
            border_width=1,
            border_color=COLORS['border']
        )
        fps_card.pack(fill="x", pady=(0, 10))

        fps_title = ctk.CTkLabel(
            fps_card,
            text="⚡ FPS",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=COLORS['text_muted']
        )
        fps_title.pack(padx=15, pady=(12, 0), anchor="w")

        self.fps_value = ctk.CTkLabel(
            fps_card,
            text="0",
            font=ctk.CTkFont(family="Segoe UI", size=42, weight="bold"),
            text_color=COLORS['accent_cyan']
        )
        self.fps_value.pack(padx=15, pady=(0, 12))

        # ----- Detection Status Card -----
        status_card = ctk.CTkFrame(
            right_col,
            fg_color=COLORS['bg_card'],
            corner_radius=15,
            border_width=1,
            border_color=COLORS['border']
        )
        status_card.pack(fill="x", pady=(0, 10))

        status_title = ctk.CTkLabel(
            status_card,
            text="🔍 Status Deteksi",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=COLORS['text_muted']
        )
        status_title.pack(padx=15, pady=(12, 5), anchor="w")

        self.detection_status = ctk.CTkLabel(
            status_card,
            text="● Tidak Aktif",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLORS['text_muted']
        )
        self.detection_status.pack(padx=15, pady=(0, 5), anchor="w")

        self.hand_count = ctk.CTkLabel(
            status_card,
            text="Tangan: 0",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS['text_secondary']
        )
        self.hand_count.pack(padx=15, pady=(0, 12), anchor="w")

        # ----- Last Gesture Card -----
        gesture_card = ctk.CTkFrame(
            right_col,
            fg_color=COLORS['bg_card'],
            corner_radius=15,
            border_width=1,
            border_color=COLORS['border']
        )
        gesture_card.pack(fill="x", pady=(0, 10))

        gesture_title = ctk.CTkLabel(
            gesture_card,
            text="🤚 Gesture Terakhir",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=COLORS['text_muted']
        )
        gesture_title.pack(padx=15, pady=(12, 5), anchor="w")

        self.last_gesture = ctk.CTkLabel(
            gesture_card,
            text="Belum ada",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=COLORS['accent_purple']
        )
        self.last_gesture.pack(padx=15, pady=(0, 5), anchor="w")

        self.last_action = ctk.CTkLabel(
            gesture_card,
            text="",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=COLORS['text_secondary'],
            wraplength=230
        )
        self.last_action.pack(padx=15, pady=(0, 12), anchor="w")

        # ----- Action Log Card -----
        log_card = ctk.CTkFrame(
            right_col,
            fg_color=COLORS['bg_card'],
            corner_radius=15,
            border_width=1,
            border_color=COLORS['border']
        )
        log_card.pack(fill="both", expand=True, pady=(0, 0))

        log_title = ctk.CTkLabel(
            log_card,
            text="📋 Log Aksi Terbaru",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=COLORS['text_muted']
        )
        log_title.pack(padx=15, pady=(12, 5), anchor="w")

        self.log_frame = ctk.CTkScrollableFrame(
            log_card,
            fg_color="transparent",
            corner_radius=0
        )
        self.log_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Placeholder log
        self.log_labels = []
        self._no_log_label = ctk.CTkLabel(
            self.log_frame,
            text="Belum ada aktivitas",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=COLORS['text_muted']
        )
        self._no_log_label.pack(pady=10)

    def update_display(self, frame_data):
        """
        Update tampilan dashboard dengan data frame terbaru.

        Args:
            frame_data: Dict berisi frame, fps, num_hands, detected, gesture
        """
        try:
            # ===== UPDATE CAMERA PREVIEW =====
            frame = frame_data.get('frame')
            if frame is not None:
                # Konversi BGR ke RGB untuk PIL
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_image = Image.fromarray(frame_rgb)

                # Resize agar fit di label
                label_width = self.camera_label.winfo_width()
                label_height = self.camera_label.winfo_height()

                if label_width > 100 and label_height > 100:
                    # Hitung aspect ratio
                    img_ratio = pil_image.width / pil_image.height
                    label_ratio = label_width / label_height

                    if img_ratio > label_ratio:
                        new_width = label_width - 20
                        new_height = int(new_width / img_ratio)
                    else:
                        new_height = label_height - 20
                        new_width = int(new_height * img_ratio)

                    new_width = max(100, new_width)
                    new_height = max(100, new_height)

                    pil_image = pil_image.resize((new_width, new_height), Image.LANCZOS)

                ctk_image = ctk.CTkImage(
                    light_image=pil_image,
                    dark_image=pil_image,
                    size=(pil_image.width, pil_image.height)
                )
                self.camera_label.configure(image=ctk_image, text="")
                self.camera_label._current_image = ctk_image  # Prevent garbage collection

            # ===== UPDATE FPS =====
            fps = frame_data.get('fps', 0)
            self.fps_value.configure(text=str(fps))

            # Warna FPS berdasarkan performa
            if fps >= 25:
                self.fps_value.configure(text_color=COLORS['accent_green'])
            elif fps >= 15:
                self.fps_value.configure(text_color=COLORS['accent_yellow'])
            else:
                self.fps_value.configure(text_color=COLORS['accent_red'])

            # ===== UPDATE DETECTION STATUS =====
            detected = frame_data.get('detected', False)
            num_hands = frame_data.get('num_hands', 0)

            if detected:
                self.detection_status.configure(
                    text="● Tangan Terdeteksi",
                    text_color=COLORS['accent_green']
                )
            else:
                self.detection_status.configure(
                    text="● Tidak Terdeteksi",
                    text_color=COLORS['accent_red']
                )

            self.hand_count.configure(text=f"Tangan: {num_hands}")

            # ===== UPDATE LAST GESTURE =====
            gesture = frame_data.get('gesture')
            if gesture:
                self.last_gesture.configure(text=gesture.display_name)

            # Update dari app state
            if self.app.last_gesture_name:
                self.last_gesture.configure(text=self.app.last_gesture_name)
            if self.app.last_action_message:
                self.last_action.configure(text=self.app.last_action_message)

            # ===== UPDATE LOG =====
            self._update_log()

        except Exception as e:
            logger.error("Dashboard update error: %s", str(e))

    def _update_log(self):
        """Update daftar log aksi terbaru."""
        logs = self.app.gesture_log

        if not logs:
            return

        # Hapus placeholder
        if self._no_log_label:
            self._no_log_label.destroy()
            self._no_log_label = None

        # Hanya tampilkan 10 log terakhir
        recent_logs = logs[-10:]

        # Hapus label lama jika jumlah berbeda
        if len(self.log_labels) != len(recent_logs):
            for label in self.log_labels:
                label.destroy()
            self.log_labels.clear()

            for timestamp, gesture_name, message in recent_logs:
                log_text = f"{timestamp}  {gesture_name}"
                label = ctk.CTkLabel(
                    self.log_frame,
                    text=log_text,
                    font=ctk.CTkFont(family="Segoe UI", size=11),
                    text_color=COLORS['text_secondary'],
                    anchor="w"
                )
                label.pack(fill="x", pady=1)
                self.log_labels.append(label)

    def on_show(self):
        """Dipanggil saat frame ditampilkan."""
        pass
