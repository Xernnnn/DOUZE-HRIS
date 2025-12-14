import os
import shutil
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QHBoxLayout, 
                             QComboBox, QFileDialog, QScrollArea, QPushButton, 
                             QLineEdit, QCheckBox, QTextEdit, QMessageBox)
from PyQt6.QtGui import QPixmap, QColor, QPalette, QPainter, QPainterPath
from PyQt6.QtCore import Qt

class SettingsPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setObjectName("SettingsPage")
        self.setAutoFillBackground(True) 

        # Buat folder foto jika belum ada
        if not os.path.exists('profile_images'):
            os.makedirs('profile_images')

        # Scroll Area
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        main_layout = QVBoxLayout(self); main_layout.setContentsMargins(0, 0, 0, 0); main_layout.addWidget(scroll)

        content = QWidget(); content.setObjectName("SettingsContent"); l = QVBoxLayout(content); l.setContentsMargins(40, 40, 40, 40); l.setSpacing(20)

        self.title = QLabel("Pengaturan Akun & Bahasa")
        self.title.setObjectName("SettingsTitle")
        l.addWidget(self.title)

        # --- 1. FOTO PROFIL ---
        profile_row = QHBoxLayout()
        self.photo = QLabel()
        self.photo.setObjectName("ProfilePhoto")
        self.photo.setFixedSize(100, 100)
        self.photo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        profile_row.addWidget(self.photo)
        
        # Load foto saat ini
        self.load_current_photo()

        user_info_col = QVBoxLayout()
        self.lbl_user = QLabel(f"👤 {main_window.user.get('nama_asli', 'User')}")
        self.lbl_user.setObjectName("SettingsUser")
        user_info_col.addWidget(self.lbl_user)
        
        btn_photo = QPushButton("Ganti Foto Profil")
        btn_photo.setMinimumWidth(180); btn_photo.setFixedHeight(40); btn_photo.setObjectName("SettingsBtn")
        btn_photo.clicked.connect(self.change_photo)
        user_info_col.addWidget(btn_photo); user_info_col.addStretch(); profile_row.addLayout(user_info_col); profile_row.addStretch()
        l.addLayout(profile_row); l.addSpacing(10)

        # 2. Password
        pw_group = QVBoxLayout()
        pw_label = QLabel("Ganti Password:"); pw_label.setObjectName("SettingsLabel"); pw_group.addWidget(pw_label)
        pw_row = QHBoxLayout()
        self.old_pw = QLineEdit(); self.old_pw.setPlaceholderText("Password lama"); self.old_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_pw = QLineEdit(); self.new_pw.setPlaceholderText("Password baru"); self.new_pw.setEchoMode(QLineEdit.EchoMode.Password)
        btn_pw = QPushButton("Simpan Password"); btn_pw.setMinimumWidth(180); btn_pw.setFixedHeight(40); btn_pw.setObjectName("SettingsBtn")
        btn_pw.clicked.connect(self.change_password)
        pw_row.addWidget(self.old_pw); pw_row.addWidget(self.new_pw); pw_row.addWidget(btn_pw); pw_group.addLayout(pw_row); l.addLayout(pw_group); l.addSpacing(10)

        # 3. Tema
        theme_group = QVBoxLayout(); theme_label = QLabel("Mode Tampilan:"); theme_label.setObjectName("SettingsLabel"); theme_group.addWidget(theme_label)
        theme_row = QHBoxLayout()
        self.theme_dark_btn = QPushButton("🌙  Mode Gelap"); self.theme_light_btn = QPushButton("☀️  Mode Terang")
        for btn in (self.theme_dark_btn, self.theme_light_btn): btn.setCheckable(True); btn.setFixedHeight(40); btn.setObjectName("SettingsBtn")
        self.theme_dark_btn.setChecked(main_window.theme_mode == 'dark'); self.theme_light_btn.setChecked(main_window.theme_mode == 'light')
        self.theme_dark_btn.clicked.connect(lambda: self.set_theme('dark')); self.theme_light_btn.clicked.connect(lambda: self.set_theme('light'))
        theme_row.addStretch(); theme_row.addWidget(self.theme_dark_btn); theme_row.addSpacing(20); theme_row.addWidget(self.theme_light_btn); theme_row.addStretch(); theme_group.addLayout(theme_row); l.addLayout(theme_group); l.addSpacing(10)

        # 4. Bahasa
        lang_row = QHBoxLayout(); lang_lbl = QLabel("🌐 Bahasa/Language:"); lang_lbl.setObjectName("SettingsLabel")
        self.lang_combo = QComboBox()
        self.lang_combo.addItem("Bahasa Indonesia", 'id'); self.lang_combo.addItem("English", 'en')
        self.lang_combo.setCurrentIndex(0 if main_window.language == 'id' else 1); self.lang_combo.setMinimumWidth(150); self.lang_combo.currentIndexChanged.connect(self.change_language)
        lang_row.addWidget(lang_lbl); lang_row.addWidget(self.lang_combo); lang_row.addStretch(); l.addLayout(lang_row); l.addSpacing(10)

        # 5. Data Diri
        data_group = QVBoxLayout(); data_label = QLabel("Data Pribadi:"); data_label.setObjectName("SettingsLabel"); data_group.addWidget(data_label)
        self.email_edit = QLineEdit(); self.email_edit.setPlaceholderText("Email"); self.email_edit.setText(main_window.user.get('email', ''))
        self.phone_edit = QLineEdit(); self.phone_edit.setPlaceholderText("No. HP"); self.phone_edit.setText(main_window.user.get('telp', ''))
        data_group.addWidget(self.email_edit); data_group.addWidget(self.phone_edit)
        btn_save_data = QPushButton("Simpan Data Pribadi"); btn_save_data.setMinimumWidth(200); btn_save_data.setFixedHeight(40); btn_save_data.setObjectName("SettingsBtn")
        btn_save_data.clicked.connect(self.save_personal_data); data_group.addWidget(btn_save_data); l.addLayout(data_group); l.addSpacing(10)

        # 6. Logout
        action_row = QHBoxLayout()
        btn_logout_all = QPushButton("Logout Semua Perangkat"); btn_logout_all.setMinimumWidth(220); btn_logout_all.setFixedHeight(40); btn_logout_all.setObjectName("SettingsBtn"); btn_logout_all.clicked.connect(self.logout_all)
        btn_reset = QPushButton("Reset Pengaturan"); btn_reset.setMinimumWidth(180); btn_reset.setFixedHeight(40); btn_reset.setObjectName("SettingsBtn"); btn_reset.clicked.connect(self.reset_settings)
        action_row.addWidget(btn_logout_all); action_row.addSpacing(10); action_row.addWidget(btn_reset); action_row.addStretch(); l.addLayout(action_row); l.addStretch()

        self.apply_theme_style(); scroll.setWidget(content)

    # --- LOGIKA FOTO PROFIL ---
    def load_current_photo(self):
        import model as db
        # Cek path di database
        if 'id_karyawan' in self.main_window.user:
            path = db.get_foto_profil(self.main_window.user['id_karyawan'])
            if path and os.path.exists(path):
                self.set_rounded_pixmap(path)
            else:
                self.photo.setText("No Photo")
                self.photo.setStyleSheet("color: grey; border: 2px dashed grey; border-radius: 15px;")

    def change_photo(self):
        fname, _ = QFileDialog.getOpenFileName(self, "Pilih Foto", "", "Images (*.png *.jpg *.jpeg)")
        if fname:
            if 'id_karyawan' not in self.main_window.user:
                return QMessageBox.warning(self, "Error", "Hanya Karyawan yang bisa ganti foto.")
            
            # Simpan file secara lokal
            ext = os.path.splitext(fname)[1]
            new_filename = f"profile_{self.main_window.user['id_karyawan']}{ext}"
            save_path = os.path.join('profile_images', new_filename)
            
            try:
                shutil.copy(fname, save_path)
                import model as db
                db.update_foto_profil(self.main_window.user['id_karyawan'], save_path)
                db.add_log(self.main_window.user['username'], "Mengganti Foto Profil")
                self.set_rounded_pixmap(save_path)
                QMessageBox.information(self, "Sukses", "Foto profil berhasil disimpan!")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Gagal menyimpan foto: {e}")

    def set_rounded_pixmap(self, image_path):
        src_pix = QPixmap(image_path)
        if src_pix.isNull(): return
        size = 100; radius = 15
        target = QPixmap(size, size); target.fill(Qt.GlobalColor.transparent)
        painter = QPainter(target)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        path = QPainterPath(); path.addRoundedRect(0, 0, size, size, radius, radius)
        painter.setClipPath(path)
        scaled_pix = src_pix.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
        x = (size - scaled_pix.width()) // 2; y = (size - scaled_pix.height()) // 2
        painter.drawPixmap(x, y, scaled_pix); painter.end()
        self.photo.setPixmap(target)
        self.photo.setStyleSheet("background: transparent;") 

    # --- HELPERS ---
    def change_password(self):
        old_pw = self.old_pw.text(); new_pw = self.new_pw.text()
        if not old_pw or not new_pw: return QMessageBox.warning(self, "Gagal", "Isi semua field!")
        import model as db
        if db.verify_user(self.main_window.user['username'], old_pw):
            db.run_query("UPDATE users SET password=? WHERE username=?", (db.hash_password(new_pw), self.main_window.user['username']), commit=True)
            QMessageBox.information(self, "Sukses", "Password diganti!"); self.old_pw.clear(); self.new_pw.clear()
        else: QMessageBox.warning(self, "Gagal", "Password lama salah!")

    def set_theme(self, mode):
        self.theme_dark_btn.setChecked(mode == 'dark'); self.theme_light_btn.setChecked(mode == 'light')
        self.main_window.theme_mode = mode; self.main_window.toggle_theme(); self.apply_theme_style()

    def change_language(self):
        self.main_window.language = self.lang_combo.currentData()
        self.main_window.change_language()

    def update_language(self, lang):
        self.title.setText("Pengaturan" if lang == 'id' else "Settings")
        self.lang_combo.setItemText(0, "Bahasa Indonesia"); self.lang_combo.setItemText(1, "English")

    def save_personal_data(self): QMessageBox.information(self, "Info", "Data tersimpan (Simulasi)")
    def logout_all(self): QMessageBox.information(self, "Info", "Logout semua device (Simulasi)")
    def reset_settings(self): QMessageBox.information(self, "Info", "Reset berhasil (Simulasi)")

    def apply_theme_style(self):
        mode = self.main_window.theme_mode
        pal = self.palette(); bg_color = QColor("#f8fafc") if mode == 'light' else QColor("#0f172a"); pal.setColor(QPalette.ColorRole.Window, bg_color); self.setPalette(pal)
        common_style = """
            QLabel#SettingsTitle { font-size: 24px; font-weight: bold; margin-bottom: 10px; }
            QLabel#SettingsUser { font-size: 16px; font-weight: bold; }
            QLabel#SettingsLabel { font-weight: bold; margin-bottom: 2px; }
            QPushButton#SettingsBtn { border-radius:8px; padding:5px 15px; font-weight:bold; font-size:14px; }
            QWidget#SettingsContent { background: transparent; }
        """
        if mode == 'light':
            self.setStyleSheet(common_style + """
                QWidget { background-color: #f8fafc; color: #1e293b; }
                QLabel { color: #1e293b; }
                QLabel#ProfilePhoto { background-color: transparent; border: 2px solid #cbd5e1; border-radius: 15px; }
                QPushButton#SettingsBtn { background: #6366f1; color: white; }
                QPushButton#SettingsBtn:checked { background: #4f46e5; }
                QLineEdit, QComboBox { background: #ffffff; color: #1e293b; border: 1px solid #cbd5e1; }
            """)
        else:
            self.setStyleSheet(common_style + """
                QWidget { background-color: #0f172a; color: #f1f5f9; }
                QLabel { color: #f1f5f9; }
                QLabel#ProfilePhoto { background-color: transparent; border: 2px solid #334155; border-radius: 15px; }
                QPushButton#SettingsBtn { background: #4f46e5; color: white; }
                QPushButton#SettingsBtn:checked { background: #6366f1; }
                QLineEdit, QComboBox { background: #1e293b; color: white; border: 1px solid #334155; }
            """)