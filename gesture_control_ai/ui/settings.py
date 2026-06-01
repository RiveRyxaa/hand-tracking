"""
Settings Frame
Halaman pengaturan aplikasi termasuk cooldown, kamera, suara,
mouse, deteksi, dan log viewer.
"""

import customtkinter as ctk
import os
import sys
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


class SettingsFrame(ctk.CTkFrame):
    """
    Frame pengaturan aplikasi dan log viewer.
    """

    def __init__(self, parent, app):
        """
        Args:
            parent: Widget parent
            app: Referensi ke GestureControlApp
        """
        super().__init__(parent, fg_color=COLORS['bg_dark'], corner_radius=0)
        self.app = app
        self._log_refresh_id = None

        self._build_ui()
        logger.info("SettingsFrame initialized")

    def _build_ui(self):
        """Membangun UI Settings."""

        # ===== HEADER =====
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 15))

        title = ctk.CTkLabel(
            header,
            text="⚙️  Settings",
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color=COLORS['text_primary']
        )
        title.pack(side="left")

        # ===== TABVIEW =====
        self.tabview = ctk.CTkTabview(
            self,
            fg_color=COLORS['bg_secondary'],
            segmented_button_fg_color=COLORS['bg_card'],
            segmented_button_selected_color=COLORS['accent_cyan'],
            segmented_button_selected_hover_color='#00b8d4',
            segmented_button_unselected_color=COLORS['bg_card'],
            segmented_button_unselected_hover_color=COLORS['bg_card_hover'],
            text_color=COLORS['text_primary'],
            corner_radius=12
        )
        self.tabview.pack(fill="both", expand=True, padx=25, pady=(0, 20))

        # Buat tabs
        self.tab_general = self.tabview.add("⚡ Umum")
        self.tab_camera = self.tabview.add("📷 Kamera")
        self.tab_voice = self.tabview.add("🔊 Suara")
        self.tab_mouse = self.tabview.add("🖱️ Mouse")
        self.tab_logs = self.tabview.add("📋 Logs")

        self._build_general_tab()
        self._build_camera_tab()
        self._build_voice_tab()
        self._build_mouse_tab()
        self._build_logs_tab()

    # ================================================================
    #  TAB: UMUM
    # ================================================================

    def _build_general_tab(self):
        """Tab pengaturan umum."""
        tab = self.tab_general
        settings = self.app.config.get('settings', {})

        # Cooldown
        self._create_section(tab, "⏱️ Gesture Cooldown",
                            "Jeda waktu sebelum gesture yang sama bisa dijalankan lagi.")

        cooldown_frame = ctk.CTkFrame(tab, fg_color="transparent")
        cooldown_frame.pack(fill="x", padx=20, pady=(0, 20))

        self.cooldown_value_label = ctk.CTkLabel(
            cooldown_frame,
            text=f"{settings.get('cooldown_seconds', 3)} detik",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLORS['accent_cyan']
        )
        self.cooldown_value_label.pack(anchor="w")

        self.cooldown_slider = ctk.CTkSlider(
            cooldown_frame,
            from_=1, to=10,
            number_of_steps=9,
            height=16,
            progress_color=COLORS['accent_cyan'],
            button_color=COLORS['accent_cyan'],
            button_hover_color='#00b8d4',
            fg_color=COLORS['bg_card'],
            command=self._on_cooldown_change
        )
        self.cooldown_slider.set(settings.get('cooldown_seconds', 3))
        self.cooldown_slider.pack(fill="x", pady=(5, 0))

        # Stability Frames
        self._create_section(tab, "🎯 Frame Stabilitas",
                            "Jumlah frame berturut-turut sebelum gesture dikonfirmasi.")

        stability_frame = ctk.CTkFrame(tab, fg_color="transparent")
        stability_frame.pack(fill="x", padx=20, pady=(0, 20))

        self.stability_value_label = ctk.CTkLabel(
            stability_frame,
            text=f"{settings.get('stability_frames', 3)} frame",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLORS['accent_purple']
        )
        self.stability_value_label.pack(anchor="w")

        self.stability_slider = ctk.CTkSlider(
            stability_frame,
            from_=1, to=10,
            number_of_steps=9,
            height=16,
            progress_color=COLORS['accent_purple'],
            button_color=COLORS['accent_purple'],
            button_hover_color='#6620dd',
            fg_color=COLORS['bg_card'],
            command=self._on_stability_change
        )
        self.stability_slider.set(settings.get('stability_frames', 3))
        self.stability_slider.pack(fill="x", pady=(5, 0))

        # Save button
        save_btn = ctk.CTkButton(
            tab,
            text="💾 Simpan Pengaturan",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            height=42, corner_radius=10,
            fg_color=COLORS['accent_green'],
            hover_color='#00cc6a',
            text_color='#000000',
            command=self._save_settings
        )
        save_btn.pack(padx=20, pady=20, anchor="w")

    # ================================================================
    #  TAB: KAMERA
    # ================================================================

    def _build_camera_tab(self):
        """Tab pengaturan kamera."""
        tab = self.tab_camera
        settings = self.app.config.get('settings', {})

        # Camera Index
        self._create_section(tab, "📷 Indeks Kamera",
                            "Pilih webcam yang digunakan (0 = default).")

        camera_frame = ctk.CTkFrame(tab, fg_color="transparent")
        camera_frame.pack(fill="x", padx=20, pady=(0, 20))

        self.camera_index_var = ctk.StringVar(
            value=str(settings.get('camera_index', 0))
        )
        camera_menu = ctk.CTkOptionMenu(
            camera_frame,
            values=["0", "1", "2", "3"],
            variable=self.camera_index_var,
            font=ctk.CTkFont(family="Segoe UI", size=13),
            height=38, corner_radius=8,
            fg_color=COLORS['bg_card'],
            button_color=COLORS['accent_cyan'],
            dropdown_fg_color=COLORS['bg_card']
        )
        camera_menu.pack(anchor="w")

        # Detection Confidence
        self._create_section(tab, "🎯 Kepercayaan Deteksi",
                            "Ambang batas minimum untuk mendeteksi tangan (0.0 - 1.0).")

        det_frame = ctk.CTkFrame(tab, fg_color="transparent")
        det_frame.pack(fill="x", padx=20, pady=(0, 20))

        self.det_conf_label = ctk.CTkLabel(
            det_frame,
            text=f"{settings.get('detection_confidence', 0.7):.1f}",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLORS['accent_cyan']
        )
        self.det_conf_label.pack(anchor="w")

        self.det_conf_slider = ctk.CTkSlider(
            det_frame,
            from_=0.3, to=1.0,
            number_of_steps=7,
            height=16,
            progress_color=COLORS['accent_cyan'],
            button_color=COLORS['accent_cyan'],
            fg_color=COLORS['bg_card'],
            command=self._on_det_conf_change
        )
        self.det_conf_slider.set(settings.get('detection_confidence', 0.7))
        self.det_conf_slider.pack(fill="x", pady=(5, 0))

        # Tracking Confidence
        self._create_section(tab, "🔍 Kepercayaan Tracking",
                            "Ambang batas minimum untuk melacak tangan antar frame.")

        track_frame = ctk.CTkFrame(tab, fg_color="transparent")
        track_frame.pack(fill="x", padx=20, pady=(0, 20))

        self.track_conf_label = ctk.CTkLabel(
            track_frame,
            text=f"{settings.get('tracking_confidence', 0.6):.1f}",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLORS['accent_purple']
        )
        self.track_conf_label.pack(anchor="w")

        self.track_conf_slider = ctk.CTkSlider(
            track_frame,
            from_=0.3, to=1.0,
            number_of_steps=7,
            height=16,
            progress_color=COLORS['accent_purple'],
            button_color=COLORS['accent_purple'],
            fg_color=COLORS['bg_card'],
            command=self._on_track_conf_change
        )
        self.track_conf_slider.set(settings.get('tracking_confidence', 0.6))
        self.track_conf_slider.pack(fill="x", pady=(5, 0))

    # ================================================================
    #  TAB: SUARA
    # ================================================================

    def _build_voice_tab(self):
        """Tab pengaturan voice feedback."""
        tab = self.tab_voice
        settings = self.app.config.get('settings', {})

        # Toggle suara
        self._create_section(tab, "🔊 Voice Feedback",
                            "Aktifkan suara ketika gesture terdeteksi.")

        voice_frame = ctk.CTkFrame(tab, fg_color="transparent")
        voice_frame.pack(fill="x", padx=20, pady=(0, 20))

        self.voice_switch = ctk.CTkSwitch(
            voice_frame,
            text="Aktifkan Voice Feedback",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            text_color=COLORS['text_primary'],
            progress_color=COLORS['accent_cyan'],
            command=self._on_voice_toggle
        )
        if settings.get('voice_enabled', True):
            self.voice_switch.select()
        else:
            self.voice_switch.deselect()
        self.voice_switch.pack(anchor="w")

        # Kecepatan bicara
        self._create_section(tab, "⚡ Kecepatan Bicara",
                            "Atur kecepatan text-to-speech (50-300).")

        rate_frame = ctk.CTkFrame(tab, fg_color="transparent")
        rate_frame.pack(fill="x", padx=20, pady=(0, 20))

        self.rate_value_label = ctk.CTkLabel(
            rate_frame,
            text=str(settings.get('voice_rate', 150)),
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLORS['accent_cyan']
        )
        self.rate_value_label.pack(anchor="w")

        self.rate_slider = ctk.CTkSlider(
            rate_frame,
            from_=50, to=300,
            number_of_steps=25,
            height=16,
            progress_color=COLORS['accent_cyan'],
            button_color=COLORS['accent_cyan'],
            fg_color=COLORS['bg_card'],
            command=self._on_rate_change
        )
        self.rate_slider.set(settings.get('voice_rate', 150))
        self.rate_slider.pack(fill="x", pady=(5, 0))

        # Tombol test
        test_btn = ctk.CTkButton(
            tab,
            text="🔊 Test Suara",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            width=140, height=38,
            corner_radius=8,
            fg_color=COLORS['accent_purple'],
            hover_color='#6620dd',
            command=self._test_voice
        )
        test_btn.pack(padx=20, pady=10, anchor="w")

    # ================================================================
    #  TAB: MOUSE
    # ================================================================

    def _build_mouse_tab(self):
        """Tab pengaturan mouse control."""
        tab = self.tab_mouse
        settings = self.app.config.get('settings', {})

        # Sensitivitas
        self._create_section(tab, "🎯 Sensitivitas Mouse",
                            "Pengali gerakan cursor (0.5 = lambat, 2.0 = cepat).")

        sens_frame = ctk.CTkFrame(tab, fg_color="transparent")
        sens_frame.pack(fill="x", padx=20, pady=(0, 20))

        self.sens_value_label = ctk.CTkLabel(
            sens_frame,
            text=f"{settings.get('mouse_sensitivity', 1.0):.1f}x",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLORS['accent_cyan']
        )
        self.sens_value_label.pack(anchor="w")

        self.sens_slider = ctk.CTkSlider(
            sens_frame,
            from_=0.5, to=3.0,
            number_of_steps=25,
            height=16,
            progress_color=COLORS['accent_cyan'],
            button_color=COLORS['accent_cyan'],
            fg_color=COLORS['bg_card'],
            command=self._on_sens_change
        )
        self.sens_slider.set(settings.get('mouse_sensitivity', 1.0))
        self.sens_slider.pack(fill="x", pady=(5, 0))

        # Smoothing
        self._create_section(tab, "✨ Smoothing (Kehalusan)",
                            "Seberapa halus gerakan cursor (0.1 = sangat halus, 1.0 = langsung).")

        smooth_frame = ctk.CTkFrame(tab, fg_color="transparent")
        smooth_frame.pack(fill="x", padx=20, pady=(0, 20))

        self.smooth_value_label = ctk.CTkLabel(
            smooth_frame,
            text=f"{settings.get('smoothing_factor', 0.3):.1f}",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLORS['accent_purple']
        )
        self.smooth_value_label.pack(anchor="w")

        self.smooth_slider = ctk.CTkSlider(
            smooth_frame,
            from_=0.1, to=1.0,
            number_of_steps=9,
            height=16,
            progress_color=COLORS['accent_purple'],
            button_color=COLORS['accent_purple'],
            fg_color=COLORS['bg_card'],
            command=self._on_smooth_change
        )
        self.smooth_slider.set(settings.get('smoothing_factor', 0.3))
        self.smooth_slider.pack(fill="x", pady=(5, 0))

    # ================================================================
    #  TAB: LOGS
    # ================================================================

    def _build_logs_tab(self):
        """Tab log viewer."""
        tab = self.tab_logs

        # Header
        log_header = ctk.CTkFrame(tab, fg_color="transparent")
        log_header.pack(fill="x", padx=15, pady=(10, 5))

        log_title = ctk.CTkLabel(
            log_header,
            text="📋 Application Log",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLORS['text_primary']
        )
        log_title.pack(side="left")

        refresh_btn = ctk.CTkButton(
            log_header,
            text="🔄 Refresh",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            width=90, height=30,
            corner_radius=8,
            fg_color=COLORS['accent_cyan'],
            hover_color='#00b8d4',
            text_color='#000000',
            command=self._load_log_content
        )
        refresh_btn.pack(side="right", padx=(0, 5))

        clear_btn = ctk.CTkButton(
            log_header,
            text="🗑️ Clear",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            width=80, height=30,
            corner_radius=8,
            fg_color=COLORS['accent_red'],
            hover_color='#cc2952',
            command=self._clear_log
        )
        clear_btn.pack(side="right", padx=(0, 5))

        # Log text area
        self.log_textbox = ctk.CTkTextbox(
            tab,
            font=ctk.CTkFont(family="Consolas", size=12),
            fg_color=COLORS['bg_card'],
            text_color=COLORS['text_secondary'],
            corner_radius=10,
            border_width=1,
            border_color=COLORS['border'],
            wrap="word"
        )
        self.log_textbox.pack(fill="both", expand=True, padx=15, pady=(5, 15))

    def _load_log_content(self):
        """Load konten log file."""
        try:
            if getattr(sys, 'frozen', False):
                base_dir = os.path.dirname(sys.executable)
            else:
                base_dir = os.path.dirname(os.path.abspath(__file__))
                base_dir = os.path.dirname(base_dir)

            log_path = os.path.join(base_dir, 'logs', 'app.log')

            if os.path.exists(log_path):
                with open(log_path, 'r', encoding='utf-8', errors='replace') as f:
                    # Baca 500 baris terakhir
                    lines = f.readlines()
                    last_lines = lines[-500:]
                    content = ''.join(last_lines)
            else:
                content = "Log file belum dibuat. Mulai kamera untuk menghasilkan log."

            self.log_textbox.delete("1.0", "end")
            self.log_textbox.insert("1.0", content)
            self.log_textbox.see("end")

        except Exception as e:
            self.log_textbox.delete("1.0", "end")
            self.log_textbox.insert("1.0", f"Gagal membaca log: {str(e)}")

    def _clear_log(self):
        """Bersihkan file log."""
        try:
            if getattr(sys, 'frozen', False):
                base_dir = os.path.dirname(sys.executable)
            else:
                base_dir = os.path.dirname(os.path.abspath(__file__))
                base_dir = os.path.dirname(base_dir)

            log_path = os.path.join(base_dir, 'logs', 'app.log')

            if os.path.exists(log_path):
                with open(log_path, 'w') as f:
                    f.write("")

            self.log_textbox.delete("1.0", "end")
            self.log_textbox.insert("1.0", "Log dibersihkan.")
            self.app.show_toast("✓ Log dibersihkan", COLORS['accent_green'])

        except Exception as e:
            logger.error("Failed to clear log: %s", str(e))

    # ================================================================
    #  HELPERS
    # ================================================================

    def _create_section(self, parent, title, description):
        """Membuat section header dengan judul dan deskripsi."""
        section = ctk.CTkFrame(parent, fg_color="transparent")
        section.pack(fill="x", padx=20, pady=(15, 5))

        title_label = ctk.CTkLabel(
            section,
            text=title,
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            text_color=COLORS['text_primary']
        )
        title_label.pack(anchor="w")

        desc_label = ctk.CTkLabel(
            section,
            text=description,
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=COLORS['text_muted']
        )
        desc_label.pack(anchor="w", pady=(2, 0))

    # ===== SLIDER CALLBACKS =====

    def _on_cooldown_change(self, value):
        val = int(value)
        self.cooldown_value_label.configure(text=f"{val} detik")
        self.app.config['settings']['cooldown_seconds'] = val
        self.app.cooldown_seconds = val

    def _on_stability_change(self, value):
        val = int(value)
        self.stability_value_label.configure(text=f"{val} frame")
        self.app.config['settings']['stability_frames'] = val
        if self.app.gesture_detector:
            self.app.gesture_detector.update_config(stability_frames=val)

    def _on_det_conf_change(self, value):
        val = round(value, 1)
        self.det_conf_label.configure(text=f"{val:.1f}")
        self.app.config['settings']['detection_confidence'] = val

    def _on_track_conf_change(self, value):
        val = round(value, 1)
        self.track_conf_label.configure(text=f"{val:.1f}")
        self.app.config['settings']['tracking_confidence'] = val

    def _on_voice_toggle(self):
        enabled = self.voice_switch.get()
        self.app.voice_enabled = enabled
        self.app.config['settings']['voice_enabled'] = enabled

    def _on_rate_change(self, value):
        val = int(value)
        self.rate_value_label.configure(text=str(val))
        self.app.config['settings']['voice_rate'] = val

    def _on_sens_change(self, value):
        val = round(value, 1)
        self.sens_value_label.configure(text=f"{val:.1f}x")
        self.app.config['settings']['mouse_sensitivity'] = val
        self.app.mouse_control.update_config(sensitivity=val)

    def _on_smooth_change(self, value):
        val = round(value, 1)
        self.smooth_value_label.configure(text=f"{val:.1f}")
        self.app.config['settings']['smoothing_factor'] = val
        self.app.mouse_control.update_config(smoothing_factor=val)

    def _test_voice(self):
        """Test voice feedback."""
        self.app._speak("Voice feedback berfungsi dengan baik")
        self.app.show_toast("🔊 Testing voice...", COLORS['accent_purple'])

    def _save_settings(self):
        """Simpan semua pengaturan."""
        self.app.save_config()
        self.app.show_toast("✓ Pengaturan disimpan!", COLORS['accent_green'])
        logger.info("Settings saved")

    def show_logs_tab(self):
        """Menampilkan tab logs."""
        self.tabview.set("📋 Logs")
        self._load_log_content()

    def on_show(self):
        """Dipanggil saat frame ditampilkan."""
        pass
