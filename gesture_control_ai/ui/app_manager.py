"""
App Manager Frame
Halaman untuk mengelola aplikasi yang dapat diluncurkan melalui gesture.
Pengguna dapat menambah, menghapus, dan mengubah path aplikasi.
"""

import customtkinter as ctk
from tkinter import filedialog
import os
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

# Ikon untuk aplikasi umum
APP_ICONS = {
    'chrome': '🌐',
    'steam': '🎮',
    'roblox': '🎲',
    'discord': '💬',
    'spotify': '🎵',
    'vscode': '💻',
    'notepad': '📝',
    'calculator': '🔢',
    'explorer': '📁',
}


class AppManagerFrame(ctk.CTkFrame):
    """
    Frame untuk mengelola daftar aplikasi yang bisa diluncurkan.
    """

    def __init__(self, parent, app):
        """
        Args:
            parent: Widget parent
            app: Referensi ke GestureControlApp
        """
        super().__init__(parent, fg_color=COLORS['bg_dark'], corner_radius=0)
        self.app = app

        self._build_ui()
        logger.info("AppManagerFrame initialized")

    def _build_ui(self):
        """Membangun UI App Manager."""

        # ===== HEADER =====
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 15))

        title = ctk.CTkLabel(
            header,
            text="🚀  App Manager",
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color=COLORS['text_primary']
        )
        title.pack(side="left")

        # Tombol tambah aplikasi
        add_btn = ctk.CTkButton(
            header,
            text="+ Tambah Aplikasi",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            width=160,
            height=38,
            corner_radius=10,
            fg_color=COLORS['accent_purple'],
            hover_color='#6620dd',
            command=self._add_app_dialog
        )
        add_btn.pack(side="right")

        # ===== DESKRIPSI =====
        desc = ctk.CTkLabel(
            self,
            text="Kelola aplikasi yang dapat diluncurkan melalui gesture. Klik 'Browse' untuk mengubah path.",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS['text_muted']
        )
        desc.pack(fill="x", padx=30, pady=(0, 15))

        # ===== APP GRID =====
        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=25, pady=(0, 20))

        # Konfigurasi grid 2 kolom
        self.scroll_frame.grid_columnconfigure(0, weight=1)
        self.scroll_frame.grid_columnconfigure(1, weight=1)

        self._render_app_cards()

    def _render_app_cards(self):
        """Render ulang semua app cards."""
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        apps = self.app.config.get('applications', {})
        row = 0
        col = 0

        for app_key, app_data in apps.items():
            self._create_app_card(app_key, app_data, row, col)
            col += 1
            if col >= 2:
                col = 0
                row += 1

    def _create_app_card(self, app_key, app_data, row, col):
        """
        Membuat card untuk satu aplikasi.

        Args:
            app_key: Key aplikasi (e.g., 'chrome')
            app_data: Dict data aplikasi
            row: Baris grid
            col: Kolom grid
        """
        card = ctk.CTkFrame(
            self.scroll_frame,
            fg_color=COLORS['bg_card'],
            corner_radius=12,
            border_width=1,
            border_color=COLORS['border']
        )
        card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")

        # Konten card
        icon = APP_ICONS.get(app_key, '📦')
        display_name = app_data.get('display_name', app_key)
        path = app_data.get('path', '')
        path_exists = os.path.isfile(path) if path else False

        # Header card
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=(15, 5))

        icon_label = ctk.CTkLabel(
            header,
            text=icon,
            font=ctk.CTkFont(size=28)
        )
        icon_label.pack(side="left")

        name_label = ctk.CTkLabel(
            header,
            text=display_name,
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLORS['text_primary']
        )
        name_label.pack(side="left", padx=(10, 0))

        # Status
        status_color = COLORS['accent_green'] if (path_exists or path in ['explorer.exe', 'notepad.exe', 'calc.exe']) else COLORS['accent_red']
        status_text = "● Tersedia" if (path_exists or path in ['explorer.exe', 'notepad.exe', 'calc.exe']) else "● Path tidak ditemukan"

        status = ctk.CTkLabel(
            card,
            text=status_text,
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=status_color
        )
        status.pack(padx=15, anchor="w")

        # Path
        path_display = path if path else "(belum diatur)"
        path_label = ctk.CTkLabel(
            card,
            text=path_display,
            font=ctk.CTkFont(family="Segoe UI", size=10),
            text_color=COLORS['text_muted'],
            wraplength=250
        )
        path_label.pack(padx=15, pady=(2, 10), anchor="w")

        # Tombol aksi
        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.pack(fill="x", padx=15, pady=(0, 15))

        browse_btn = ctk.CTkButton(
            btn_frame,
            text="📂 Browse",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            width=90,
            height=32,
            corner_radius=8,
            fg_color=COLORS['accent_cyan'],
            hover_color='#00b8d4',
            text_color='#000000',
            command=lambda ak=app_key: self._browse_app(ak)
        )
        browse_btn.pack(side="left", padx=(0, 5))

        test_btn = ctk.CTkButton(
            btn_frame,
            text="▶ Test",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            width=70,
            height=32,
            corner_radius=8,
            fg_color=COLORS['accent_green'],
            hover_color='#00cc6a',
            text_color='#000000',
            command=lambda ak=app_key: self._test_launch(ak)
        )
        test_btn.pack(side="left", padx=(0, 5))

        remove_btn = ctk.CTkButton(
            btn_frame,
            text="🗑️",
            font=ctk.CTkFont(size=12),
            width=32,
            height=32,
            corner_radius=8,
            fg_color=COLORS['accent_red'],
            hover_color='#cc2952',
            command=lambda ak=app_key: self._remove_app(ak)
        )
        remove_btn.pack(side="right")

    def _browse_app(self, app_key):
        """Membuka file picker untuk memilih executable."""
        path = filedialog.askopenfilename(
            title=f"Pilih executable untuk {app_key}",
            filetypes=[
                ("Executable Files", "*.exe"),
                ("All Files", "*.*")
            ]
        )

        if path:
            self.app.config['applications'][app_key]['path'] = path
            self.app.save_config()
            self.app.app_launcher.update_config(self.app.config['applications'])
            self._render_app_cards()

            display_name = self.app.config['applications'][app_key].get('display_name', app_key)
            self.app.show_toast(f"✓ Path {display_name} diperbarui", COLORS['accent_green'])
            logger.info("App path updated: %s → %s", app_key, path)

    def _test_launch(self, app_key):
        """Test meluncurkan aplikasi."""
        success, message = self.app.app_launcher.launch(app_key)
        color = COLORS['accent_green'] if success else COLORS['accent_red']
        self.app.show_toast(f"{'✓' if success else '❌'} {message}", color)

    def _remove_app(self, app_key):
        """Hapus aplikasi dari daftar."""
        display_name = self.app.config['applications'].get(app_key, {}).get('display_name', app_key)

        if app_key in self.app.config['applications']:
            del self.app.config['applications'][app_key]
            self.app.save_config()
            self.app.app_launcher.update_config(self.app.config['applications'])
            self._render_app_cards()
            self.app.show_toast(f"🗑️ {display_name} dihapus", COLORS['accent_red'])
            logger.info("App removed: %s", app_key)

    def _add_app_dialog(self):
        """Dialog untuk menambah aplikasi baru."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Tambah Aplikasi Baru")
        dialog.geometry("450x350")
        dialog.configure(fg_color=COLORS['bg_dark'])
        dialog.transient(self.app)
        dialog.grab_set()

        title = ctk.CTkLabel(
            dialog,
            text="➕ Tambah Aplikasi Baru",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color=COLORS['text_primary']
        )
        title.pack(padx=20, pady=(20, 15))

        # App Key
        key_label = ctk.CTkLabel(
            dialog, text="ID Aplikasi (tanpa spasi):",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS['text_secondary']
        )
        key_label.pack(padx=20, anchor="w")

        key_entry = ctk.CTkEntry(
            dialog, height=38, corner_radius=8,
            fg_color=COLORS['bg_card'], border_color=COLORS['border'],
            placeholder_text="contoh: firefox"
        )
        key_entry.pack(fill="x", padx=20, pady=(5, 15))

        # Display Name
        name_label = ctk.CTkLabel(
            dialog, text="Nama Tampilan:",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS['text_secondary']
        )
        name_label.pack(padx=20, anchor="w")

        name_entry = ctk.CTkEntry(
            dialog, height=38, corner_radius=8,
            fg_color=COLORS['bg_card'], border_color=COLORS['border'],
            placeholder_text="contoh: Mozilla Firefox"
        )
        name_entry.pack(fill="x", padx=20, pady=(5, 15))

        # Path
        path_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        path_frame.pack(fill="x", padx=20, pady=(0, 5))

        path_label = ctk.CTkLabel(
            path_frame, text="Path Executable:",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS['text_secondary']
        )
        path_label.pack(anchor="w")

        path_inner = ctk.CTkFrame(dialog, fg_color="transparent")
        path_inner.pack(fill="x", padx=20, pady=(0, 20))

        path_entry = ctk.CTkEntry(
            path_inner, height=38, corner_radius=8,
            fg_color=COLORS['bg_card'], border_color=COLORS['border'],
            placeholder_text="C:\\path\\to\\app.exe"
        )
        path_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))

        browse_btn = ctk.CTkButton(
            path_inner,
            text="📂",
            width=40, height=38,
            corner_radius=8,
            fg_color=COLORS['accent_cyan'],
            hover_color='#00b8d4',
            text_color='#000000',
            command=lambda: self._browse_for_dialog(path_entry)
        )
        browse_btn.pack(side="right")

        # Save
        save_btn = ctk.CTkButton(
            dialog,
            text="💾 Tambahkan",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            height=42, corner_radius=10,
            fg_color=COLORS['accent_green'],
            hover_color='#00cc6a',
            text_color='#000000',
            command=lambda: self._save_new_app(
                dialog, key_entry.get(), name_entry.get(), path_entry.get()
            )
        )
        save_btn.pack(fill="x", padx=20, pady=(0, 15))

    def _browse_for_dialog(self, path_entry):
        """Browse file untuk dialog tambah app."""
        path = filedialog.askopenfilename(
            title="Pilih Executable",
            filetypes=[("Executable Files", "*.exe"), ("All Files", "*.*")]
        )
        if path:
            path_entry.delete(0, 'end')
            path_entry.insert(0, path)

    def _save_new_app(self, dialog, key, display_name, path):
        """Simpan aplikasi baru."""
        if not key or not display_name:
            self.app.show_toast("❌ ID dan Nama harus diisi!", COLORS['accent_red'])
            return

        key = key.strip().lower().replace(' ', '_')

        self.app.config['applications'][key] = {
            'display_name': display_name,
            'path': path,
            'alt_paths': []
        }
        self.app.save_config()
        self.app.app_launcher.update_config(self.app.config['applications'])
        self._render_app_cards()
        dialog.destroy()

        self.app.show_toast(f"✓ {display_name} ditambahkan!", COLORS['accent_green'])
        logger.info("New app added: %s → %s", key, path)

    def on_show(self):
        """Refresh saat frame ditampilkan."""
        self._render_app_cards()
