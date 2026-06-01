# ✋ rivegoodboy — Gesture Control AI

Aplikasi kontrol laptop menggunakan **gesture tangan** secara real-time melalui webcam.
Sepenuhnya offline, berjalan di terminal (CMD/PowerShell) dengan tampilan kamera OpenCV fullscreen.

![Python](https://img.shields.io/badge/Python-3.12+-blue)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## ✨ Fitur Utama

- 🖐️ **Hand Tracking Real-Time** — Deteksi hingga 2 tangan dengan 21 landmark per tangan
- 🤚 **13 Gesture** — Termasuk kontrol volume, brightness, dan screenshot
- 🚀 **App Launcher** — Buka Chrome, Steam, Notepad, Explorer, dll dengan gesture
- 🖱️ **Kontrol Mouse** — Gerakkan cursor, klik kiri, dan drag menggunakan jari
- 🔊 **Volume Control** — Atur volume Windows dengan jarak jari (tangan kanan)
- ☀️ **Brightness Control** — Atur kecerahan layar dengan jarak jari (tangan kiri)
- 📸 **Screenshot** — Ambil screenshot dengan menahan Peace Sign selama 2 detik
- 🛡️ **Smart Mode** — Sistem pintar membedakan gesture berdasarkan tangan kiri/kanan
- 🛡️ **Self-Protection** — Tidak akan menutup aplikasi sendiri saat gesture Close Window
- 📋 **Logging** — Semua aktivitas tercatat di `logs/app.log`
- 💻 **CMD Mode** — Berjalan dari terminal, tampilan kamera fullscreen via OpenCV

---

## 📋 Daftar Lengkap Gesture

### 🚀 Gesture Buka Aplikasi

| # | Gesture | Bentuk Tangan | Jari yang Naik | Aksi |
|---|---------|---------------|----------------|------|
| 1 | 👍 **Thumbs Up** | Jempol ke atas, 4 jari lain mengepal | Jempol saja | **Buka Google Chrome** |
| 2 | ✌️ **Peace Sign** | Tanda damai / huruf V | Telunjuk + Tengah | **Buka Steam** |
| 3 | 🤟 **Three Fingers** | 3 jari tengah terangkat | Telunjuk + Tengah + Manis | **Buka Notepad** |
| 4 | 🖐️ **Open Palm** | Telapak tangan terbuka penuh | Semua 5 jari | **Buka File Explorer** |

### ⚙️ Gesture Kontrol Sistem

| # | Gesture | Bentuk Tangan | Cara Melakukan | Aksi |
|---|---------|---------------|----------------|------|
| 5 | ✊ **Closed Fist** | Kepal tangan rapat | Semua jari menutup (tahan ~1 detik) | **Tampilkan Desktop** (Win+D) |
| 6 | 👉 **Wave Right** | Tangan terbuka | Gerakkan tangan ke **KANAN** dengan cepat (min 3 jari naik) | **Pindah ke desktop berikutnya** |
| 7 | 👈 **Wave Left** | Tangan terbuka | Gerakkan tangan ke **KIRI** dengan cepat (min 3 jari naik) | **Pindah ke desktop sebelumnya** |

### 🖱️ Gesture Kontrol Mouse

| # | Gesture | Bentuk Tangan | Cara Melakukan | Aksi |
|---|---------|---------------|----------------|------|
| 8 | ☝️ **Index Finger** | Telunjuk saja terangkat | Acungkan telunjuk, gerakkan tangan | **Gerakkan cursor mouse** mengikuti ujung telunjuk |
| 9 | 🤏 **Pinch** | Jempol + telunjuk berdekatan | Cubit jempol dan telunjuk hingga hampir menempel | **Klik kiri mouse** |
| 10 | 🤌 **Pinch Hold** | Jempol + telunjuk ditahan | Tahan cubitan selama >0.5 detik | **Drag & Drop** (tahan mouse) |

### 🔊☀️📸 Gesture Kontrol Sistem Lanjutan (Smart Mode)

| # | Gesture | Tangan | Bentuk Tangan | Cara Melakukan | Aksi |
|---|---------|--------|---------------|----------------|------|
| 11 | 🔊 **Volume** | **Kanan** | Jempol + Telunjuk naik, 3 jari lain turun | Lebarkan/sempitkan jarak jempol-telunjuk | **Atur volume Windows** (jarak = level volume) |
| 12 | ☀️ **Brightness** | **Kiri** | Jempol + Telunjuk naik, 3 jari lain turun | Lebarkan/sempitkan jarak jempol-telunjuk | **Atur brightness layar** (jarak = level brightness) |
| 13 | 📸 **Screenshot** | Bebas | Tanda Peace Sign (✌️) | Tahan gesture ✌️ selama **2 detik** | **Ambil screenshot** → disimpan ke folder `Screenshots/` |

---

## 🎯 Panduan Gesture Detail

### 👍 Thumbs Up — Buka Chrome

```
    👍
   ╱
  ╱     ← Jempol menunjuk ke ATAS
 ╱
████    ← 4 jari lain mengepal/tertutup
████
```
- **Posisi tangan**: Kepal tangan, angkat jempol ke atas
- **Jari yang aktif**: Hanya jempol `[1, 0, 0, 0, 0]`
- **Tahan**: ~0.5 detik hingga aksi terpicu
- **Hasil**: Membuka Google Chrome

---

### ✌️ Peace Sign — Buka Steam / Screenshot

```
  ╱╱
 ╱╱     ← Telunjuk + Jari tengah naik (huruf V)
╱╱
███     ← Jempol, manis, kelingking tertutup
███
```
- **Posisi tangan**: Angkat telunjuk dan jari tengah, tutup sisanya
- **Jari yang aktif**: Telunjuk + Tengah `[0, 1, 1, 0, 0]`
- **Tahan sebentar** (~0.5 detik): Buka **Steam**
- **Tahan lama** (2 detik penuh): Ambil **Screenshot** → disimpan otomatis

---

### 🤟 Three Fingers — Buka Notepad

```
 ╱╱╱
╱╱╱     ← Telunjuk + Tengah + Manis naik
╱╱╱
██      ← Jempol + Kelingking tertutup
██
```
- **Posisi tangan**: Angkat telunjuk, tengah, dan manis
- **Jari yang aktif**: `[0, 1, 1, 1, 0]`
- **Hasil**: Membuka Notepad

---

### 🖐️ Open Palm — Buka File Explorer

```
╱╱╱╱╱
╱╱╱╱╱   ← SEMUA jari terbuka lebar
╱╱╱╱╱
█
█
```
- **Posisi tangan**: Buka telapak tangan lebar-lebar
- **Jari yang aktif**: Semua `[1, 1, 1, 1, 1]`
- **Hasil**: Membuka File Explorer

---

### ✊ Closed Fist — Tampilkan Desktop

```
████
████    ← Semua jari mengepal rapat
████
████
```
- **Posisi tangan**: Kepal tangan kuat-kuat, semua jari menutup
- **Jari yang aktif**: Tidak ada `[0, 0, 0, 0, 0]`
- **Butuh stabilitas tinggi**: Harus ditahan ~1 detik (3x lebih lama dari gesture biasa)
- **Proteksi**: Tidak akan menutup aplikasi ini sendiri
- **Hasil**: Menampilkan desktop (Win+D)

---

### 🔊 Volume Control (Tangan Kanan)

```
 👆
 │    ← Telunjuk naik
 │
👍────── Jarak ini = level volume
         Makin jauh = makin keras
         Makin dekat = makin pelan
```
- **Wajib tangan KANAN**
- **Posisi jari**: Jempol + Telunjuk naik, 3 jari lain turun `[1, 1, 0, 0, 0]`
- **Cara**: Lebarkan jarak jempol-telunjuk untuk menaikkan volume
- **Bar visual** muncul di layar saat aktif

---

### ☀️ Brightness Control (Tangan Kiri)

```
         👆
         │    ← Telunjuk naik
         │
──────👍 Jarak ini = level brightness
         Makin jauh = makin terang
         Makin dekat = makin redup
```
- **Wajib tangan KIRI**
- **Posisi jari**: Sama seperti volume `[1, 1, 0, 0, 0]`
- **Cara**: Lebarkan jarak jempol-telunjuk untuk menaikkan brightness
- **Bar visual** muncul di layar saat aktif

---

### 📸 Screenshot

- **Gesture**: Peace Sign ✌️ (telunjuk + tengah naik)
- **Tahan selama 2 detik** — progress bar akan muncul di layar
- **Setelah 2 detik**: Screenshot diambil otomatis
- **Disimpan ke**: `Screenshots/Screenshot_YYYY-MM-DD_HH-MM-SS.png`
- **Efek visual**: Flash putih di layar saat screenshot berhasil

---

## 🔧 Instalasi

### Prasyarat

- **Windows 10 atau 11**
- **Python 3.12+** ([Download](https://www.python.org/downloads/))
- **Webcam laptop** (built-in atau USB)

### Langkah Instalasi

```bash
# 1. Buka terminal di folder project
cd "e:\hand tracking\gesture_control_ai"

# 2. Install semua dependencies
python -m pip install -r requirements.txt

# 3. Jalankan aplikasi
python main.py
```

---

## 🚀 Cara Menjalankan

### Memulai

```bash
python main.py
```

Aplikasi akan:
1. Membuka kamera webcam
2. Menampilkan window kamera **fullscreen**
3. Mulai mendeteksi tangan secara otomatis
4. Menampilkan log aksi di terminal

### Kontrol Keyboard (saat window kamera aktif)

| Tombol | Fungsi |
|--------|--------|
| **Q** atau **ESC** | Keluar dari aplikasi |
| **F** | Toggle fullscreen / windowed |
| **SPACE** | Pause / Resume deteksi gesture |
| **R** | Reset detector |

### Tips Penggunaan

- 📏 **Jarak ideal**: 30-60 cm dari kamera
- 💡 **Pencahayaan**: Pastikan ruangan cukup terang
- 🖐️ **Posisi tangan**: Tunjukkan telapak tangan ke arah kamera
- ⏱️ **Cooldown**: Setiap gesture punya jeda (default 3 detik) agar tidak terpicu berulang
- 🤚 **Wave**: Hanya terdeteksi saat 3+ jari terbuka (mencegah false trigger)
- ✊ **Closed Fist**: Butuh stabilitas extra tinggi (tahan ~1 detik)

---

## 📁 Struktur Folder

```
gesture_control_ai/
├── main.py                      # Entry point (CMD mode + OpenCV)
├── requirements.txt             # Dependencies
├── README.md                    # Dokumentasi (file ini)
│
├── vision/                      # Deteksi tangan & gesture
│   ├── hand_tracker.py          # MediaPipe Tasks API wrapper
│   ├── gesture_classifier.py    # Logika deteksi status jari
│   └── gesture_detector.py      # Pencocokan gesture + Smart Mode
│
├── actions/                     # Aksi yang dijalankan
│   ├── app_launcher.py          # Buka aplikasi
│   ├── system_control.py        # Kontrol sistem (Alt+F4, Win+D, dll)
│   ├── mouse_control.py         # Kontrol cursor mouse
│   ├── volume_control.py        # Kontrol volume Windows
│   ├── brightness_control.py    # Kontrol brightness layar
│   └── screenshot_control.py    # Ambil & simpan screenshot
│
├── config/
│   └── gestures.json            # Konfigurasi gesture & aplikasi
│
├── logs/
│   └── app.log                  # Log aktivitas (auto-rotate 5MB)
│
├── Screenshots/                 # Hasil screenshot tersimpan di sini
│
└── models/                      # Model MediaPipe (auto-download)
    └── hand_landmarker.task
```

---

## ⚙️ Konfigurasi

Konfigurasi disimpan di `config/gestures.json`. Edit file ini untuk mengubah gesture.

### Mengubah Aksi Gesture

Contoh: mengubah Thumbs Up agar membuka Notepad:

```json
"thumbs_up": {
    "display_name": "Thumbs Up",
    "action_type": "launch_app",
    "action_value": "notepad",
    "enabled": true
}
```

### Menambah Aplikasi Baru

Tambahkan di bagian `"applications"`:

```json
"firefox": {
    "display_name": "Mozilla Firefox",
    "path": "C:\\Program Files\\Mozilla Firefox\\firefox.exe",
    "alt_paths": []
}
```

Lalu assign ke gesture:

```json
"thumbs_up": {
    "action_type": "launch_app",
    "action_value": "firefox",
    "enabled": true
}
```

### Aplikasi yang Tersedia (Default)

| Key | Aplikasi | Path |
|-----|----------|------|
| `chrome` | Google Chrome | `C:\Program Files\Google\Chrome\Application\chrome.exe` |
| `steam` | Steam | `C:\Program Files (x86)\Steam\steam.exe` |
| `explorer` | File Explorer | `explorer.exe` |
| `notepad` | Notepad | `notepad.exe` |
| `calculator` | Calculator | `calc.exe` |
| `vscode` | VS Code | `C:\Users\...\Microsoft VS Code\Code.exe` |

### Tipe Aksi

| Tipe | Deskripsi | Contoh Nilai |
|------|-----------|-------------|
| `launch_app` | Membuka aplikasi | `chrome`, `notepad`, `steam`, `explorer` |
| `system` | Kontrol sistem | `close_window`, `show_desktop`, `next_desktop`, `prev_desktop`, `task_view` |
| `mouse` | Kontrol mouse | `left_click`, `right_click`, `move_cursor`, `drag` |

### Pengaturan (Settings)

| Pengaturan | Default | Deskripsi |
|------------|---------|-----------|
| `cooldown_seconds` | 3 | Jeda antar eksekusi gesture yang sama (detik) |
| `camera_index` | 0 | Indeks kamera (0 = webcam utama) |
| `stability_frames` | 5 | Jumlah frame berturut-turut untuk konfirmasi gesture |
| `detection_confidence` | 0.7 | Confidence deteksi tangan (0.0-1.0) |
| `tracking_confidence` | 0.6 | Confidence tracking tangan (0.0-1.0) |
| `mouse_sensitivity` | 1.0 | Sensitivitas gerakan cursor (0.5-3.0) |
| `smoothing_factor` | 0.3 | Kehalusan gerakan cursor (0.0=halus, 1.0=responsif) |

---

## 📦 Dependencies

| Library | Fungsi |
|---------|--------|
| `opencv-python` | Capture video + tampilan kamera |
| `mediapipe` | Deteksi tangan dan 21 landmark |
| `pyautogui` | Kontrol mouse, keyboard, dan screenshot |
| `numpy` | Komputasi numerik |
| `Pillow` | Proses gambar |
| `pycaw` | Kontrol volume Windows (Core Audio API) |
| `screen-brightness-control` | Kontrol brightness layar |
| `pyttsx3` | Text-to-speech offline |
| `pypiwin32` | Windows API bindings |

---

## 🛠️ Troubleshooting

| Masalah | Solusi |
|---------|--------|
| Kamera tidak terdeteksi | Cek webcam di Device Manager. Ubah `camera_index` di `gestures.json`. |
| Volume tidak bisa dikontrol | Pastikan `pycaw` terinstall: `pip install pycaw`. Akan fallback ke keyboard. |
| Brightness tidak bisa dikontrol | Beberapa laptop tidak mendukung. Tergantung driver display. |
| Gesture tidak terdeteksi | Pastikan pencahayaan cukup, tangan terlihat jelas, jarak 30-60cm. |
| Thumbs Up terdeteksi sebagai Closed Fist | Pastikan jempol benar-benar terangkat ke atas, bukan hanya sedikit. |
| Wave terlalu sensitif | Wave hanya aktif saat 3+ jari terbuka. Gerakan harus cukup lebar. |
| Aplikasi tidak terbuka | Cek path di `gestures.json` bagian `applications`. |
| Screenshot tidak tersimpan | Periksa folder `Screenshots/` ada dan punya izin tulis. |
| Error `pip not recognized` | Gunakan `python -m pip install -r requirements.txt`. |

---

## 🔒 Privasi & Keamanan

- ✅ **100% Offline** — Semua pemrosesan dilakukan di komputer Anda
- ✅ **Tidak ada data yang dikirim** ke server manapun
- ✅ **Tidak ada cloud API** — Semua menggunakan model lokal
- ✅ **Video tidak direkam** — Hanya diproses real-time

---

## 📜 Lisensi

MIT License — Bebas digunakan, dimodifikasi, dan didistribusikan.

---

Dibuat oleh **rivegoodboy** dengan ❤️ menggunakan Python, OpenCV, dan MediaPipe.
