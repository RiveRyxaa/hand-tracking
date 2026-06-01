"""
Gesture Manager Frame
Halaman untuk melihat, mengubah, menambah, dan menghapus gesture.
Pengguna dapat menyesuaikan aksi untuk setiap gesture.
"""

import customtkinter as ctk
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

# Ikon untuk setiap gesture
GESTURE_ICONS = {
    'thumbs_up': '👍',
    'peace_sign': '✌️',
    'three_fingers': '🤟',
    'open_palm': '🖐️',
    'closed_fist': '✊',
    'wave_right': '👉',
    'wave_left': '👈',
    'pinch': '🤏',
    'pinch_hold': '🤌',
    'index_finger': '☝️',
}

# Tipe aksi yang tersedia
ACTION_TYPES = {
    'launch_app': 'Buka Aplikasi',
    'system': 'Kontrol Sistem',
    'mouse': 'Kontrol Mouse',
}

# Aksi sistem yang tersedia
SYSTEM_ACTIONS = {
    'close_window': 'Tutup Jendela (Alt+F4)',
    'next_desktop': 'Desktop Berikutnya',
    'prev_desktop': 'Desktop Sebelumnya',
    'minimize': 'Minimize Jendela',
    'maximize': 'Maximize Jendela',
    'show_desktop': 'Tampilkan Desktop',
    'task_view': 'Task View',
}

# Aksi mouse yang tersedia
MOUSE_ACTIONS = {
    'left_click': 'Klik Kiri',
    'right_click': 'Klik Kanan',
    'move_cursor': 'Gerakkan Cursor',
    'drag': 'Drag Mouse',
}


class GestureManagerFrame(ctk.CTkFrame):
    """
    Frame untuk mengelola gesture dan aksinya.
    """

    def __init__(self, parent, app):
        """
        Args:
            parent: Widget parent
            app: Referensi ke GestureControlApp
        """
        super().__init__(parent, fg_color=COLORS['bg_dark'], corner_radius=0)
        self.app = app
        self.gesture_cards = {}

        self._build_ui()
        logger.info("GestureManagerFrame initialized")

    def _build_ui(self):
        """Membangun UI Gesture Manager."""

        # ===== HEADER =====
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 15))

        title = ctk.CTkLabel(
            header,
            text="🤚  Gesture Manager",
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color=COLORS['text_primary']
        )
        title.pack(side="left")

        # Tombol tambah gesture
        add_btn = ctk.CTkButton(
            header,
            text="+ Tambah Gesture",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            width=160,
            height=38,
            corner_radius=10,
            fg_color=COLORS['accent_purple'],
            hover_color='#6620dd',
            command=self._add_gesture_dialog
        )
        add_btn.pack(side="right")

        # ===== DESKRIPSI =====
        desc = ctk.CTkLabel(
            self,
            text="Kelola gesture tangan dan aksi yang akan dijalankan. Klik 'Edit' untuk mengubah aksi.",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS['text_muted']
        )
        desc.pack(fill="x", padx=30, pady=(0, 15))

        # ===== SCROLLABLE GESTURE LIST =====
        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=25, pady=(0, 20))

        # Render gesture cards
        self._render_gesture_cards()

    def _render_gesture_cards(self):
        """Render ulang semua gesture cards."""
        # Hapus cards lama
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        self.gesture_cards.clear()

        gestures = self.app.config.get('gestures', {})

        if not gestures:
            no_gesture = ctk.CTkLabel(
                self.scroll_frame,
                text="Belum ada gesture yang dikonfigurasi",
                font=ctk.CTkFont(family="Segoe UI", size=14),
                text_color=COLORS['text_muted']
            )
            no_gesture.pack(pady=30)
            return

        for gesture_key, gesture_data in gestures.items():
            self._create_gesture_card(gesture_key, gesture_data)

    def _create_gesture_card(self, gesture_key, gesture_data):
        """
        Membuat satu card untuk gesture.

        Args:
            gesture_key: Key gesture (e.g., 'thumbs_up')
            gesture_data: Dict data gesture
        """
        card = ctk.CTkFrame(
            self.scroll_frame,
            fg_color=COLORS['bg_card'],
            corner_radius=12,
            border_width=1,
            border_color=COLORS['border']
        )
        card.pack(fill="x", pady=5, padx=5)

        # Inner container
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=15, pady=12)

        # Kolom kiri: ikon + nama
        left = ctk.CTkFrame(inner, fg_color="transparent")
        left.pack(side="left", fill="x", expand=True)

        icon = GESTURE_ICONS.get(gesture_key, '🤚')
        display_name = gesture_data.get('display_name', gesture_key)
        enabled = gesture_data.get('enabled', True)

        name_label = ctk.CTkLabel(
            left,
            text=f"{icon}  {display_name}",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLORS['text_primary'] if enabled else COLORS['text_muted']
        )
        name_label.pack(anchor="w")

        # Info aksi
        action_type = gesture_data.get('action_type', '')
        action_value = gesture_data.get('action_value', '')
        action_text = self._format_action_text(action_type, action_value)

        action_label = ctk.CTkLabel(
            left,
            text=f"Aksi: {action_text}",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=COLORS['text_secondary']
        )
        action_label.pack(anchor="w", pady=(2, 0))

        # Kolom kanan: tombol aksi
        right = ctk.CTkFrame(inner, fg_color="transparent")
        right.pack(side="right")

        # Toggle enable/disable
        toggle = ctk.CTkSwitch(
            right,
            text="",
            width=44,
            height=22,
            onvalue=True,
            offvalue=False,
            progress_color=COLORS['accent_cyan'],
            command=lambda gk=gesture_key: self._toggle_gesture(gk)
        )
        if enabled:
            toggle.select()
        else:
            toggle.deselect()
        toggle.pack(side="left", padx=(0, 10))

        # Tombol edit
        edit_btn = ctk.CTkButton(
            right,
            text="✏️ Edit",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            width=70,
            height=32,
            corner_radius=8,
            fg_color=COLORS['accent_cyan'],
            hover_color='#00b8d4',
            text_color='#000000',
            command=lambda gk=gesture_key: self._edit_gesture_dialog(gk)
        )
        edit_btn.pack(side="left", padx=(0, 5))

        # Tombol hapus
        delete_btn = ctk.CTkButton(
            right,
            text="🗑️",
            font=ctk.CTkFont(size=12),
            width=32,
            height=32,
            corner_radius=8,
            fg_color=COLORS['accent_red'],
            hover_color='#cc2952',
            text_color='#ffffff',
            command=lambda gk=gesture_key: self._delete_gesture(gk)
        )
        delete_btn.pack(side="left")

        self.gesture_cards[gesture_key] = card

    def _format_action_text(self, action_type, action_value):
        """Format teks deskripsi aksi."""
        if action_type == 'launch_app':
            apps = self.app.config.get('applications', {})
            app_info = apps.get(action_value, {})
            return f"Buka {app_info.get('display_name', action_value)}"
        elif action_type == 'system':
            return SYSTEM_ACTIONS.get(action_value, action_value)
        elif action_type == 'mouse':
            return MOUSE_ACTIONS.get(action_value, action_value)
        return action_value

    def _toggle_gesture(self, gesture_key):
        """Toggle enable/disable gesture."""
        gestures = self.app.config.get('gestures', {})
        if gesture_key in gestures:
            current = gestures[gesture_key].get('enabled', True)
            gestures[gesture_key]['enabled'] = not current
            self.app.save_config()
            logger.info("Gesture '%s' %s", gesture_key, "enabled" if not current else "disabled")

    def _edit_gesture_dialog(self, gesture_key):
        """Membuka dialog edit gesture."""
        gesture_data = self.app.config['gestures'].get(gesture_key, {})

        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Edit: {gesture_data.get('display_name', gesture_key)}")
        dialog.geometry("450x400")
        dialog.configure(fg_color=COLORS['bg_dark'])
        dialog.transient(self.app)
        dialog.grab_set()

        # Judul
        title = ctk.CTkLabel(
            dialog,
            text=f"✏️ Edit {gesture_data.get('display_name', '')}",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color=COLORS['text_primary']
        )
        title.pack(padx=20, pady=(20, 15))

        # Display Name
        name_label = ctk.CTkLabel(
            dialog, text="Nama Tampilan:",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS['text_secondary']
        )
        name_label.pack(padx=20, anchor="w")

        name_entry = ctk.CTkEntry(
            dialog,
            font=ctk.CTkFont(family="Segoe UI", size=13),
            height=38,
            corner_radius=8,
            fg_color=COLORS['bg_card'],
            border_color=COLORS['border']
        )
        name_entry.insert(0, gesture_data.get('display_name', ''))
        name_entry.pack(fill="x", padx=20, pady=(5, 15))

        # Action Type
        type_label = ctk.CTkLabel(
            dialog, text="Tipe Aksi:",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS['text_secondary']
        )
        type_label.pack(padx=20, anchor="w")

        type_var = ctk.StringVar(value=gesture_data.get('action_type', 'launch_app'))
        type_menu = ctk.CTkOptionMenu(
            dialog,
            values=list(ACTION_TYPES.values()),
            variable=type_var,
            font=ctk.CTkFont(family="Segoe UI", size=13),
            height=38,
            corner_radius=8,
            fg_color=COLORS['bg_card'],
            button_color=COLORS['accent_cyan'],
            button_hover_color='#00b8d4',
            dropdown_fg_color=COLORS['bg_card'],
            command=lambda v: self._on_type_change(v, value_menu, type_var)
        )
        # Set display value
        current_type = gesture_data.get('action_type', 'launch_app')
        type_var.set(ACTION_TYPES.get(current_type, 'Buka Aplikasi'))
        type_menu.pack(fill="x", padx=20, pady=(5, 15))

        # Action Value
        value_label = ctk.CTkLabel(
            dialog, text="Nilai Aksi:",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS['text_secondary']
        )
        value_label.pack(padx=20, anchor="w")

        value_options = self._get_value_options(current_type)
        value_var = ctk.StringVar(value=gesture_data.get('action_value', ''))

        value_menu = ctk.CTkOptionMenu(
            dialog,
            values=value_options,
            variable=value_var,
            font=ctk.CTkFont(family="Segoe UI", size=13),
            height=38,
            corner_radius=8,
            fg_color=COLORS['bg_card'],
            button_color=COLORS['accent_purple'],
            button_hover_color='#6620dd',
            dropdown_fg_color=COLORS['bg_card']
        )
        value_var.set(gesture_data.get('action_value', ''))
        value_menu.pack(fill="x", padx=20, pady=(5, 25))

        # Tombol simpan
        save_btn = ctk.CTkButton(
            dialog,
            text="💾 Simpan Perubahan",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            height=42,
            corner_radius=10,
            fg_color=COLORS['accent_green'],
            hover_color='#00cc6a',
            text_color='#000000',
            command=lambda: self._save_gesture_edit(
                dialog, gesture_key, name_entry.get(),
                type_var.get(), value_var.get()
            )
        )
        save_btn.pack(fill="x", padx=20, pady=(0, 15))

    def _on_type_change(self, display_value, value_menu, type_var):
        """Handler saat tipe aksi berubah."""
        # Konversi display value ke key
        type_key = None
        for key, val in ACTION_TYPES.items():
            if val == display_value:
                type_key = key
                break

        if type_key:
            options = self._get_value_options(type_key)
            value_menu.configure(values=options)
            if options:
                value_menu.set(options[0])

    def _get_value_options(self, action_type):
        """Mendapatkan opsi nilai berdasarkan tipe aksi."""
        if action_type == 'launch_app':
            apps = self.app.config.get('applications', {})
            return list(apps.keys())
        elif action_type == 'system':
            return list(SYSTEM_ACTIONS.keys())
        elif action_type == 'mouse':
            return list(MOUSE_ACTIONS.keys())
        return []

    def _save_gesture_edit(self, dialog, gesture_key, display_name, type_display, action_value):
        """Simpan perubahan gesture."""
        # Konversi display type ke key
        type_key = 'launch_app'
        for key, val in ACTION_TYPES.items():
            if val == type_display:
                type_key = key
                break

        self.app.config['gestures'][gesture_key] = {
            'display_name': display_name,
            'action_type': type_key,
            'action_value': action_value,
            'enabled': self.app.config['gestures'].get(gesture_key, {}).get('enabled', True)
        }
        self.app.save_config()
        self._render_gesture_cards()
        dialog.destroy()

        self.app.show_toast(f"✓ {display_name} berhasil diupdate", COLORS['accent_green'])
        logger.info("Gesture '%s' updated", gesture_key)

    def _add_gesture_dialog(self):
        """Membuka dialog tambah gesture baru."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Tambah Gesture Baru")
        dialog.geometry("450x450")
        dialog.configure(fg_color=COLORS['bg_dark'])
        dialog.transient(self.app)
        dialog.grab_set()

        title = ctk.CTkLabel(
            dialog,
            text="➕ Tambah Gesture Baru",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color=COLORS['text_primary']
        )
        title.pack(padx=20, pady=(20, 15))

        # Gesture Key
        key_label = ctk.CTkLabel(
            dialog, text="ID Gesture (tanpa spasi):",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS['text_secondary']
        )
        key_label.pack(padx=20, anchor="w")

        key_entry = ctk.CTkEntry(
            dialog, height=38, corner_radius=8,
            fg_color=COLORS['bg_card'], border_color=COLORS['border'],
            placeholder_text="contoh: thumbs_down"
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
            placeholder_text="contoh: Thumbs Down"
        )
        name_entry.pack(fill="x", padx=20, pady=(5, 15))

        # Action Type
        type_label = ctk.CTkLabel(
            dialog, text="Tipe Aksi:",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS['text_secondary']
        )
        type_label.pack(padx=20, anchor="w")

        type_var = ctk.StringVar(value='Buka Aplikasi')
        type_menu = ctk.CTkOptionMenu(
            dialog,
            values=list(ACTION_TYPES.values()),
            variable=type_var,
            height=38, corner_radius=8,
            fg_color=COLORS['bg_card'],
            button_color=COLORS['accent_cyan']
        )
        type_menu.pack(fill="x", padx=20, pady=(5, 15))

        # Action Value
        value_label = ctk.CTkLabel(
            dialog, text="Nilai Aksi:",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS['text_secondary']
        )
        value_label.pack(padx=20, anchor="w")

        value_entry = ctk.CTkEntry(
            dialog, height=38, corner_radius=8,
            fg_color=COLORS['bg_card'], border_color=COLORS['border'],
            placeholder_text="contoh: chrome"
        )
        value_entry.pack(fill="x", padx=20, pady=(5, 25))

        # Save button
        save_btn = ctk.CTkButton(
            dialog,
            text="💾 Tambahkan",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            height=42, corner_radius=10,
            fg_color=COLORS['accent_green'],
            hover_color='#00cc6a',
            text_color='#000000',
            command=lambda: self._save_new_gesture(
                dialog, key_entry.get(), name_entry.get(),
                type_var.get(), value_entry.get()
            )
        )
        save_btn.pack(fill="x", padx=20, pady=(0, 15))

    def _save_new_gesture(self, dialog, key, display_name, type_display, action_value):
        """Simpan gesture baru."""
        if not key or not display_name:
            self.app.show_toast("❌ ID dan Nama harus diisi!", COLORS['accent_red'])
            return

        # Validasi key
        key = key.strip().lower().replace(' ', '_')

        # Konversi type
        type_key = 'launch_app'
        for k, v in ACTION_TYPES.items():
            if v == type_display:
                type_key = k
                break

        self.app.config['gestures'][key] = {
            'display_name': display_name,
            'action_type': type_key,
            'action_value': action_value,
            'enabled': True
        }
        self.app.save_config()
        self._render_gesture_cards()
        dialog.destroy()

        self.app.show_toast(f"✓ {display_name} ditambahkan!", COLORS['accent_green'])
        logger.info("New gesture added: %s", key)

    def _delete_gesture(self, gesture_key):
        """Hapus gesture dengan konfirmasi."""
        display_name = self.app.config['gestures'].get(gesture_key, {}).get('display_name', gesture_key)

        dialog = ctk.CTkToplevel(self)
        dialog.title("Konfirmasi Hapus")
        dialog.geometry("400x200")
        dialog.configure(fg_color=COLORS['bg_dark'])
        dialog.transient(self.app)
        dialog.grab_set()

        label = ctk.CTkLabel(
            dialog,
            text=f"⚠️ Hapus gesture '{display_name}'?",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLORS['accent_yellow']
        )
        label.pack(pady=(30, 10))

        desc = ctk.CTkLabel(
            dialog,
            text="Tindakan ini tidak dapat dibatalkan.",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS['text_secondary']
        )
        desc.pack(pady=(0, 20))

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20)

        cancel_btn = ctk.CTkButton(
            btn_frame, text="Batal", width=120, height=38,
            corner_radius=8,
            fg_color=COLORS['bg_card'],
            hover_color=COLORS['bg_card_hover'],
            command=dialog.destroy
        )
        cancel_btn.pack(side="left", expand=True, padx=5)

        delete_btn = ctk.CTkButton(
            btn_frame, text="🗑️ Hapus", width=120, height=38,
            corner_radius=8,
            fg_color=COLORS['accent_red'],
            hover_color='#cc2952',
            command=lambda: self._confirm_delete(dialog, gesture_key, display_name)
        )
        delete_btn.pack(side="right", expand=True, padx=5)

    def _confirm_delete(self, dialog, gesture_key, display_name):
        """Konfirmasi penghapusan gesture."""
        if gesture_key in self.app.config['gestures']:
            del self.app.config['gestures'][gesture_key]
            self.app.save_config()
            self._render_gesture_cards()
            dialog.destroy()
            self.app.show_toast(f"🗑️ {display_name} dihapus", COLORS['accent_red'])
            logger.info("Gesture deleted: %s", gesture_key)

    def on_show(self):
        """Refresh saat frame ditampilkan."""
        self._render_gesture_cards()
