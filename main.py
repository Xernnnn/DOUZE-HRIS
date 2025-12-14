LANGUAGES = {
    'id': {
        'app_name': 'DOUZE',
        'greeting': 'Halo',
        'dashboard': 'Dashboard',
        'employee_data': 'Data Karyawan',
        'job_data': 'Data Jabatan',
        'payroll': 'Penggajian',
        'approval': 'Persetujuan Cuti',
        'report': 'Laporan',
        'log': 'Riwayat Log',
        'attendance': 'Absensi',
        'leave': 'Izin & Cuti',
        'logout': 'Logout',
        'theme': 'Tema',
        'language': 'Bahasa',
        'indonesian': 'Indonesia',
        'english': 'Inggris',
        'settings': 'Pengaturan'  # <--- INI YANG TADINYA KURANG
    },
    'en': {
        'app_name': 'DOUZE',
        'greeting': 'Hello',
        'dashboard': 'Dashboard',
        'employee_data': 'Employee Data',
        'job_data': 'Job Data',
        'payroll': 'Payroll',
        'approval': 'Leave Approval',
        'report': 'Report',
        'log': 'Activity Log',
        'attendance': 'Attendance',
        'leave': 'Leave & Permit',
        'logout': 'Logout',
        'theme': 'Theme',
        'language': 'Language',
        'indonesian': 'Indonesian',
        'english': 'English',
        'settings': 'Settings'    # <--- INI JUGA DITAMBAHKAN
    }
}
import sys
import math
import matplotlib
matplotlib.use('QtAgg') 

# 1. HAPUS QIntValidator dari baris ini (QtWidgets):
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, 
    QHBoxLayout, QLabel, QLineEdit, QPushButton, 
    QStackedWidget, QMessageBox,QInputDialog, QTableWidget, 
    QTableWidgetItem, QHeaderView, QFrame, QDialog, 
    QComboBox, QAbstractItemView, QGridLayout, 
    QGraphicsOpacityEffect, QDateEdit, QFileDialog, 
    QLCDNumber, QListWidget, QSizePolicy, QTextEdit, 
    QCheckBox, QProgressBar, QScrollArea,   # <--- PASTIKAN INI ADA
)

# Di bagian: from PyQt6.QtCore import ...
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QSize, QTime, QDate, QRegularExpression

# Di bagian: from PyQt6.QtGui import ...
from PyQt6.QtGui import QColor, QIcon, QLinearGradient, QPalette, QBrush, QIntValidator, QFont, QRegularExpressionValidator

# Matplotlib
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator 

import model as db
import utils as ut

# Import SettingsPage after all Qt imports
from settings_page import SettingsPage

# ==========================================
# 1. STYLESHEET (TEMA GANDA)
# ==========================================

STYLESHEET_DARK = """
* { font-family: 'Segoe UI', sans-serif; }
QMainWindow { background-color: #0f172a; }
QWidget { font-size: 14px; color: #f1f5f9; } /* Default Teks Putih */

/* Sidebar */
QFrame#Sidebar { background-color: #1e293b; border-right: 1px solid #334155; }
QLabel#Logo { color: #818cf8; font-size: 32px; font-weight: 900; padding: 30px 20px 10px 20px; letter-spacing: 2px;}
QLabel#Role { color: #94a3b8; font-style: italic; font-size: 12px; padding-left: 25px; }

/* Menu Buttons */
QPushButton.MenuBtn { background-color: transparent; color: #cbd5e1; text-align: left; padding: 12px 25px; border-radius: 8px; border: none; font-weight: 500; margin: 4px 15px; }
QPushButton.MenuBtn:hover { background-color: #334155; color: #ffffff; }
QPushButton.MenuBtn:checked { background-color: #4f46e5; color: white; font-weight: 600; border-left: 4px solid #a5b4fc; }

/* Kartu & Input */
QFrame.Card { background-color: #1e293b; border-radius: 16px; border: 1px solid #334155; }
QFrame.Card:hover { background-color: #253045; border: 1px solid #475569; }

QLineEdit, QComboBox, QDateEdit, QTextEdit { background-color: #0f172a; border: 1px solid #475569; color: white; padding: 12px 15px; border-radius: 10px; }
QLineEdit:focus, QDateEdit:focus, QTextEdit:focus { border: 1px solid #818cf8; background-color: #1e293b; }

/* Judul Halaman (Label Besar) */
QLabel.PageTitle { font-size: 28px; font-weight: 800; color: white; }
QLabel.PageSubtitle { color: #a1a1aa; font-size: 14px; margin-bottom: 10px; }

/* Tabel */
QTableWidget { background-color: #1e293b; border: none; gridline-color: transparent; selection-background-color: #4f46e5; selection-color: white; outline: 0; }
QTableWidget::item { padding: 12px; border-bottom: 1px solid #334155; color: #f1f5f9; }
QTableWidget::item:selected { background-color: #4338ca; border-radius: 5px; }
QHeaderView::section { background-color: #334155; color: #e2e8f0; padding: 14px; border: none; font-weight: bold; text-transform: uppercase; font-size: 12px; border-bottom: 2px solid #475569; }

/* Tombol Aksi */
QPushButton.Primary { background-color: #4f46e5; color: white; border: none; border-radius: 8px; padding: 12px 20px; font-weight: bold;}
QPushButton.Primary:hover { background-color: #4338ca; }
QPushButton.Success { background-color: #10b981; color: white; border: none; border-radius: 8px; padding: 10px 20px; font-weight: bold;}
QPushButton.Success:hover { background-color: #059669; }
QPushButton.Danger { background-color: #ef4444; color: white; border: none; border-radius: 8px; padding: 10px 20px; font-weight: bold;}
QPushButton.Danger:hover { background-color: #dc2626; }
QPushButton.Warning { background-color: #f59e0b; color: white; border: none; border-radius: 8px; padding: 10px 20px; font-weight: bold;}
"""

STYLESHEET_LIGHT = """
* { font-family: 'Segoe UI', sans-serif; }
QMainWindow { background-color: #f8fafc; } /* Slate 50 */
QWidget { font-size: 14px; color: #1e293b; } /* Default Teks Gelap */

/* Sidebar */
QFrame#Sidebar { background-color: #ffffff; border-right: 1px solid #e2e8f0; }
QLabel#Logo { color: #4f46e5; font-size: 32px; font-weight: 900; padding: 30px 20px 10px 20px; letter-spacing: 2px;}
QLabel#Role { color: #64748b; font-style: italic; font-size: 12px; padding-left: 25px; }

/* Menu Buttons */
QPushButton.MenuBtn { background-color: transparent; color: #475569; text-align: left; padding: 12px 25px; border-radius: 8px; border: none; font-weight: 500; margin: 4px 15px; }
QPushButton.MenuBtn:hover { background-color: #f1f5f9; color: #1e293b; }
QPushButton.MenuBtn:checked { background-color: #e0e7ff; color: #4338ca; font-weight: 600; border-left: 4px solid #6366f1; }

/* Kartu & Input */
QFrame.Card { background-color: #ffffff; border-radius: 16px; border: 1px solid #e2e8f0; }
QFrame.Card:hover { background-color: #f8fafc; border: 1px solid #cbd5e1; }

QLineEdit, QComboBox, QDateEdit, QTextEdit { background-color: #f1f5f9; border: 1px solid #cbd5e1; color: #0f172a; padding: 12px 15px; border-radius: 10px; }
QLineEdit:focus, QDateEdit:focus, QTextEdit:focus { border: 1px solid #6366f1; background-color: #ffffff; }

/* Judul Halaman (Label Besar) */
QLabel.PageTitle { font-size: 28px; font-weight: 800; color: #1e293b; }
QLabel.PageSubtitle { color: #64748b; font-size: 14px; margin-bottom: 10px; }

/* Tabel */
QTableWidget { background-color: #ffffff; border: none; gridline-color: transparent; selection-background-color: #6366f1; selection-color: white; outline: 0; }
QTableWidget::item { padding: 12px; border-bottom: 1px solid #e2e8f0; color: #334155; }
QTableWidget::item:selected { background-color: #e0e7ff; color: #3730a3; border-radius: 5px; }
QHeaderView::section { background-color: #f1f5f9; color: #475569; padding: 14px; border: none; font-weight: bold; text-transform: uppercase; font-size: 12px; border-bottom: 2px solid #cbd5e1; }

/* Tombol Aksi */
QPushButton.Primary { background-color: #6366f1; color: white; border: none; border-radius: 8px; padding: 12px 20px; font-weight: bold;}
QPushButton.Primary:hover { background-color: #4f46e5; }
QPushButton.Success { background-color: #10b981; color: white; border: none; border-radius: 8px; padding: 10px 20px; font-weight: bold;}
QPushButton.Success:hover { background-color: #059669; }
QPushButton.Danger { background-color: #ef4444; color: white; border: none; border-radius: 8px; padding: 10px 20px; font-weight: bold;}
QPushButton.Danger:hover { background-color: #dc2626; }
QPushButton.Warning { background-color: #f59e0b; color: white; border: none; border-radius: 8px; padding: 10px 20px; font-weight: bold;}
"""

# ==========================================
# 2. SPLASH SCREEN
# ==========================================
class SplashScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(600, 350)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)

        self.bg_frame = QFrame()
        self.bg_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0f172a, stop:1 #1e1b4b);
                border-radius: 20px;
                border: 2px solid #4f46e5;
            }
        """)
        l_bg = QVBoxLayout(self.bg_frame)
        l_bg.setContentsMargins(40, 50, 40, 40)
        l_bg.setSpacing(10)

        lbl_title = QLabel("DOUZE")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_title.setStyleSheet("font-size: 56px; font-weight: 900; color: #818cf8; letter-spacing: 5px; border: none; background: transparent;")
        
        lbl_subtitle = QLabel("Advanced Human Resource System")
        lbl_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_subtitle.setStyleSheet("font-size: 16px; color: #94a3b8; letter-spacing: 2px; margin-bottom: 30px; border: none; background: transparent;")

        self.lbl_loading = QLabel("Initializing System...")
        self.lbl_loading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_loading.setStyleSheet("color: #cbd5e1; font-size: 13px; border: none; background: transparent;")

        self.prog_bar = QProgressBar()
        self.prog_bar.setFixedHeight(10)
        self.prog_bar.setTextVisible(False)
        self.prog_bar.setStyleSheet("""
            QProgressBar { background-color: #1e293b; border-radius: 5px; border: none; }
            QProgressBar::chunk { background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4f46e5, stop:1 #a5b4fc); border-radius: 5px; }
        """)

        l_bg.addWidget(lbl_title)
        l_bg.addWidget(lbl_subtitle)
        l_bg.addStretch()
        l_bg.addWidget(self.lbl_loading)
        l_bg.addWidget(self.prog_bar)
        layout.addWidget(self.bg_frame)

        self.counter = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self.progress)
        self.timer.start(30)

    def progress(self):
        self.counter += 1
        self.prog_bar.setValue(self.counter)
        if self.counter == 20: self.lbl_loading.setText("Connecting to Database...")
        if self.counter == 50: self.lbl_loading.setText("Loading User Interface...")
        if self.counter >= 100:
            self.timer.stop()
            self.open_login()

    def open_login(self):
        self.login = Login()
        self.login.show()
        self.close()

# --- CLASS ABOUT DIALOG (IDENTITAS KELOMPOK 12) ---
class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Tentang Pengembang")
        self.setFixedSize(420, 380)
        # Style Dark Mode yang konsisten
        self.setStyleSheet("""
            QDialog { background-color: #0f172a; border: 2px solid #4f46e5; }
            QLabel { color: #f1f5f9; font-family: 'Segoe UI'; }
            QPushButton { background-color: #4f46e5; color: white; border-radius: 6px; padding: 8px; font-weight: bold; }
            QPushButton:hover { background-color: #4338ca; }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # 1. Judul / Logo
        lbl_title = QLabel("DOUZE SYSTEM")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_title.setStyleSheet("font-size: 24px; font-weight: 900; color: #818cf8; letter-spacing: 2px; margin-bottom: 5px;")
        layout.addWidget(lbl_title)

        lbl_sub = QLabel("Human Resource Information System v1.0")
        lbl_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_sub.setStyleSheet("font-size: 12px; color: #94a3b8; font-style: italic; margin-bottom: 20px;")
        layout.addWidget(lbl_sub)
        
        # 2. Garis Pemisah
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("color: #334155;")
        layout.addWidget(line)

        # 3. Identitas Kelompok
        content = (
            "<p style='font-size:14px; text-align:center;'>Proyek Tugas Besar<br>"
            "<b style='font-size:16px; color:#38bdf8;'>KELOMPOK 12</b></p>"
            "<p style='font-size:13px; line-height:1.6;'>"
            "<b>Anggota Tim:</b><br>"
            "1. Samuel John Rudolf (240211060056)<br>"
            "2. Raja Timothi Kiroyan (240211060054)</p>"
            "<p style='font-size:11px; color:#64748b; text-align:center; margin-top:10px;'>"
            "Dibuat dengan Python & PyQt6<br>Copyright © 2025</p>"
        )
        
        lbl_info = QLabel(content)
        lbl_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_info.setWordWrap(True)
        layout.addWidget(lbl_info)
        layout.addStretch()
        
        # 4. Tombol Tutup
        btn = QPushButton("Tutup")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(self.close)
        layout.addWidget(btn)

# ==========================================
# 3. WIDGET & CHART KOMPONEN
# ==========================================
class StatCard(QFrame):
    def __init__(self, title, value, icon, color):
        super().__init__(); self.setProperty("class", "Card"); self.setMinimumSize(150, 100); self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed); l = QVBoxLayout(self); l.setContentsMargins(15,15,15,15); top = QHBoxLayout(); ico = QLabel(icon); ico.setStyleSheet(f"font-size: 24px; color: {color}; background: transparent;"); txt = QLabel(title); txt.setStyleSheet("color: #a1a1aa; font-size: 13px; font-weight: 500; background: transparent;"); top.addWidget(ico); top.addWidget(txt); top.addStretch(); self.val = QLabel("0"); self.val.setStyleSheet("font-size: 32px; font-weight: 800; background: transparent;"); l.addLayout(top); l.addWidget(self.val); self.target = value; self.curr = 0.0; self.timer = QTimer(); self.timer.timeout.connect(self.upd)
    
    def start(self): self.curr=0; self.timer.start(16)
    def upd(self): diff = self.target - self.curr; self.curr = self.target if abs(diff) < 0.5 else self.curr + diff * 0.1; self.val.setText(str(int(self.curr))); self.timer.stop() if self.curr == self.target else None
    
    def set_number_color(self, color):
        self.val.setStyleSheet(f"font-size: 32px; font-weight: 800; color: {color}; background: transparent;")

class AnimatedChart(QWidget):
    def __init__(self, title="Chart"):
        super().__init__()
        l = QVBoxLayout(self)
        l.setContentsMargins(10,10,10,10)
        
        self.lbl_title=QLabel(title)
        self.lbl_title.setStyleSheet("font-weight:bold; color:#a1a1aa; font-size:12px; margin-bottom:5px")
        l.addWidget(self.lbl_title)
        
        self.fig = Figure(figsize=(5, 3), dpi=90)
        
        # --- FIX 1: Margin Bawah Diperbesar Lagi (0.4) ---
        # Agar tulisan "Chief Executive Officer" muat sepenuhnya
        self.fig.subplots_adjust(bottom=0.4, left=0.15, right=0.95, top=0.9)
        # --------------------------------------------------
        
        self.cv = FigureCanvas(self.fig)
        l.addWidget(self.cv)
        
        self.ax = self.fig.add_subplot(111)
        self.timer = QTimer()
        self.timer.timeout.connect(self.step)
        
        self.bg_color='#1e293b'
        self.txt_color='white'
    
    def update_theme(self, bg, txt):
        self.bg_color = bg
        self.txt_color = txt
        self.fig.patch.set_facecolor(bg)
        self.ax.set_facecolor(bg)
        self.cv.draw()

    def render(self, data): 
        self.keys = list(data.keys())
        self.vals = list(data.values())
        if not self.vals:
            self.ax.clear(); self.cv.draw()
        else:
            setattr(self, 'curr', [0.0]*len(self.vals))
            self.timer.start(20)
    
    def step(self):
        self.ax.clear()
        is_finished = True
        for i, target in enumerate(self.vals):
            if self.curr[i] < target:
                is_finished = False
                step_val = (target - self.curr[i]) * 0.10
                if step_val < 0.05: step_val = 0.05
                self.curr[i] += step_val
                if self.curr[i] >= target: self.curr[i] = target
        
        colors = ['#3b82f6', '#8b5cf6', '#ec4899', '#10b981', '#f59e0b']
        bar_colors = (colors * (len(self.keys) // len(colors) + 1))[:len(self.keys)]
        
        self.ax.bar(self.keys, self.curr, color=bar_colors, width=0.5)
        self.ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.spines['left'].set_visible(False)
        self.ax.spines['bottom'].set_color(self.txt_color)
        
        # --- FIX 2: RAPIKAN LABEL ---
        # ha='right' -> Agar teks miring ke kiri bawah dan tidak nabrak tetangga
        # rotation=45 -> Sudut kemiringan ideal
        self.ax.set_xticks(range(len(self.keys)))
        self.ax.set_xticklabels(self.keys, rotation=45, ha='right', fontsize=8, color=self.txt_color)
        
        self.ax.tick_params(axis='y', colors=self.txt_color, labelsize=8)
        # ----------------------------
        
        self.cv.draw()
        if is_finished: self.timer.stop()

class AttendancePie(QWidget):
    def __init__(self):
        super().__init__(); l = QVBoxLayout(self); l.setContentsMargins(0,0,0,0); l.addWidget(QLabel("Persentase Kehadiran", styleSheet="font-weight:bold; color:#a1a1aa; font-size:12px; margin:10px")); self.fig = Figure(figsize=(4, 3), dpi=90); self.cv = FigureCanvas(self.fig); l.addWidget(self.cv); self.ax = self.fig.add_subplot(111); self.timer = QTimer(); self.timer.timeout.connect(self.step); self.data = [0, 0, 0]; self.bg_color='#1e293b'; self.txt_color='white'
    
    def update_theme(self, bg, txt): self.bg_color = bg; self.txt_color = txt; self.fig.patch.set_facecolor(bg); self.ax.set_facecolor(bg); self.cv.draw()

    def render(self, k, j, h, b): self.data = [j, h, b]; self.total = k; self.angle = 0; self.timer.start(20)
    
    def step(self): self.ax.clear(); self.angle += 12; (setattr(self, 'angle', 360) or self.timer.stop()) if self.angle > 360 else None; (self.ax.pie(self.data, labels=['Kerja', 'Pulang', 'Belum'], autopct='', colors=['#10b981', '#3b82f6', '#71717a'], startangle=90+self.angle, textprops={'color':self.txt_color, 'fontsize': 8}, wedgeprops={'width':0.5, 'edgecolor':self.bg_color}), self.ax.text(0,0, f"{int(((self.data[0]+self.data[1])/self.total)*100)}%", ha='center', va='center', color=self.txt_color, fontsize=18, fontweight='bold')) if self.total > 0 else self.ax.text(0,0, "0%", ha='center', va='center', color='gray'); self.cv.draw()

class SimplePie(QWidget):
    def __init__(self, title="Pie Chart"):
        super().__init__(); l = QVBoxLayout(self); l.setContentsMargins(0,0,0,0); l.addWidget(QLabel(title, styleSheet="font-weight:bold; color:#a1a1aa; font-size:12px; margin:10px")); self.fig = Figure(figsize=(4, 3), dpi=90); self.cv = FigureCanvas(self.fig); l.addWidget(self.cv); self.ax = self.fig.add_subplot(111); self.timer = QTimer(); self.timer.timeout.connect(self.step); self.data = []; self.labels = []; self.bg_color='#1e293b'; self.txt_color='white'
    
    def update_theme(self, bg, txt): self.bg_color = bg; self.txt_color = txt; self.fig.patch.set_facecolor(bg); self.ax.set_facecolor(bg); self.cv.draw()

    def render(self, data_dict): self.data = list(data_dict.values()); self.labels = list(data_dict.keys()); self.angle = 0; self.timer.start(20)
    
    def step(self): self.ax.clear(); self.angle += 12; (setattr(self, 'angle', 360) or self.timer.stop()) if self.angle > 360 else None; (self.ax.pie(self.data, labels=self.labels, autopct='%1.1f%%', colors=['#3b82f6', '#ec4899', '#f59e0b', '#10b981'], startangle=90+self.angle, textprops={'color':self.txt_color, 'fontsize': 8}, wedgeprops={'edgecolor':self.bg_color}) if sum(self.data) > 0 else self.ax.text(0,0, "No Data", ha='center', va='center', color='gray')); self.cv.draw()

# ==========================================
# 4. HALAMAN - HALAMAN UTAMA
# ==========================================

class DashboardPage(QWidget):
    def __init__(self, main): 
        super().__init__()
        self.main = main
        
        self.main_lay = QVBoxLayout(self)
        self.main_lay.setContentsMargins(20, 20, 20, 20); self.main_lay.setSpacing(15)
        
        # 1. Header & Sapaan (YANG BARU)
        title_row = QHBoxLayout()
        
        # Container Sapaan
        v_title = QVBoxLayout()
        self.lbl_sapaan = QLabel("Halo, Admin!"); self.lbl_sapaan.setStyleSheet("font-size: 24px; font-weight: 800; color: #4f46e5;")
        self.lbl_sub = QLabel("Selamat datang kembali di Dashboard HRIS."); self.lbl_sub.setStyleSheet("font-size: 13px; color: gray; margin-top: -5px;")
        v_title.addWidget(self.lbl_sapaan); v_title.addWidget(self.lbl_sub)
        
        title_row.addLayout(v_title)
        
        # Jam Digital
        self.lcd = QLCDNumber(); self.lcd.setDigitCount(8); self.lcd.setSegmentStyle(QLCDNumber.SegmentStyle.Flat)
        self.lcd.setFixedHeight(45); self.lcd.setStyleSheet("border: none; color: #818cf8;")
        title_row.addStretch(); title_row.addWidget(self.lcd); self.main_lay.addLayout(title_row)
        
        # 2. Stats Cards
        stats_row = QHBoxLayout(); stats_row.setSpacing(15)
        self.c1 = StatCard("Total Karyawan", 0, "👥", "#3b82f6")
        self.c2 = StatCard("Sedang Bekerja", 0, "💼", "#10b981")
        self.c3 = StatCard("Sudah Pulang", 0, "🏠", "#f59e0b")
        stats_row.addWidget(self.c1); stats_row.addWidget(self.c2); stats_row.addWidget(self.c3); self.main_lay.addLayout(stats_row)
        
        # 3. KONTEN UTAMA (SPLIT)
        content_split = QHBoxLayout()
        
        # --- KIRI: CHART ---
        left_widget = QWidget(); left_grid = QGridLayout(left_widget); left_grid.setContentsMargins(0,0,0,0); left_grid.setSpacing(10)
        f1 = QFrame(); f1.setProperty("class", "Card"); l1 = QVBoxLayout(f1); self.chart_jabatan = AnimatedChart("Distribusi Jabatan"); l1.addWidget(self.chart_jabatan)
        f2 = QFrame(); f2.setProperty("class", "Card"); l2 = QVBoxLayout(f2); self.chart_absen = AttendancePie(); l2.addWidget(self.chart_absen)
        f3 = QFrame(); f3.setProperty("class", "Card"); l3 = QVBoxLayout(f3); self.chart_gender = SimplePie("Komposisi Gender"); l3.addWidget(self.chart_gender)
        f4 = QFrame(); f4.setProperty("class", "Card"); l4 = QVBoxLayout(f4); self.chart_umur = AnimatedChart("Distribusi Umur"); l4.addWidget(self.chart_umur)
        left_grid.addWidget(f1, 0, 0); left_grid.addWidget(f2, 0, 1); left_grid.addWidget(f4, 1, 0); left_grid.addWidget(f3, 1, 1)
        content_split.addWidget(left_widget, 3)

        # --- KANAN: SIDEBAR INFO (ULTAH & PENGUMUMAN) ---
        right_col = QVBoxLayout()
        
        # A. WIDGET ULANG TAHUN (BARU)
        self.birthday_card = QFrame()
        self.birthday_card.setVisible(False) # Default sembunyi, muncul kalau ada yg ultah
        self.birthday_card.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #ec4899, stop:1 #be185d); border-radius: 12px; color: white;")
        self.birthday_card.setFixedHeight(80)
        bd_layout = QHBoxLayout(self.birthday_card); bd_layout.setContentsMargins(15, 10, 15, 10)
        
        lbl_cake = QLabel("🎂"); lbl_cake.setStyleSheet("font-size: 30px; background: transparent;")
        v_bd = QVBoxLayout()
        lbl_bd_title = QLabel("Happy Birthday!"); lbl_bd_title.setStyleSheet("font-weight: bold; font-size: 14px; background: transparent; color: white;")
        self.lbl_bd_names = QLabel("Loading..."); self.lbl_bd_names.setStyleSheet("font-size: 12px; background: transparent; color: #fbcfe8;")
        v_bd.addWidget(lbl_bd_title); v_bd.addWidget(self.lbl_bd_names)
        
        bd_layout.addWidget(lbl_cake); bd_layout.addSpacing(10); bd_layout.addLayout(v_bd); bd_layout.addStretch()
        right_col.addWidget(self.birthday_card)

        # B. PENGUMUMAN (NOTICE BOARD)
        self.notice_board = QFrame()
        self.notice_board.setStyleSheet("QFrame { background-color: #1e293b; border-radius: 12px; border: 1px solid #334155; }")
        nb_layout = QVBoxLayout(self.notice_board); nb_layout.setContentsMargins(0, 0, 0, 0); nb_layout.setSpacing(0)

        header_notice = QFrame()
        header_notice.setStyleSheet("QFrame { background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #4f46e5, stop:1 #6366f1); border-top-left-radius: 12px; border-top-right-radius: 12px; }")
        header_notice.setFixedHeight(50)
        hl = QHBoxLayout(header_notice); hl.setContentsMargins(15, 0, 15, 0)
        lbl_icon = QLabel("📢"); lbl_icon.setStyleSheet("font-size: 20px; border: none; background: transparent;")
        lbl_notice = QLabel("INFO KANTOR"); lbl_notice.setStyleSheet("color: white; font-weight: 800; font-size: 14px; border: none; background: transparent; letter-spacing: 1px;")
        hl.addWidget(lbl_icon); hl.addSpacing(10); hl.addWidget(lbl_notice); hl.addStretch()
        
        if self.main.user['level'] == 'Admin':
            btn_add = QPushButton("+"); btn_add.setCursor(Qt.CursorShape.PointingHandCursor); btn_add.setFixedSize(25,25)
            btn_add.setStyleSheet("QPushButton { background: rgba(255,255,255,0.2); color: white; border: none; border-radius: 12px; font-weight: bold; } QPushButton:hover { background: rgba(255,255,255,0.3); }")
            btn_add.clicked.connect(self.add_notice); hl.addWidget(btn_add)
        nb_layout.addWidget(header_notice)

        self.scroll_area = QScrollArea(); self.scroll_area.setWidgetResizable(True); self.scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        self.notice_container = QWidget(); self.notice_container.setStyleSheet("background: transparent;")
        self.nc_layout = QVBoxLayout(self.notice_container); self.nc_layout.setAlignment(Qt.AlignmentFlag.AlignTop); self.nc_layout.setSpacing(12); self.nc_layout.setContentsMargins(15, 15, 15, 15)
        self.scroll_area.setWidget(self.notice_container); nb_layout.addWidget(self.scroll_area)
        
        right_col.addWidget(self.notice_board)
        content_split.addLayout(right_col, 2)
        self.main_lay.addLayout(content_split)

        self.timer = QTimer(self); self.timer.timeout.connect(self.update_time); self.timer.start(1000); self.update_time()
        QTimer.singleShot(100, self.refresh)

    def update_time(self): 
        # Update Jam
        curr = QTime.currentTime()
        self.lcd.display(curr.toString("HH:mm:ss"))
        
        # LOGIKA SAPAAN WAKTU (PAGI/SIANG/SORE)
        hour = curr.hour()
        greet = "Halo"
        icon = "👋"
        if 3 <= hour < 11: greet, icon = "Selamat Pagi", "🌅"
        elif 11 <= hour < 15: greet, icon = "Selamat Siang", "☀️"
        elif 15 <= hour < 18: greet, icon = "Selamat Sore", "🌇"
        else: greet, icon = "Selamat Malam", "🌙"
        
        user_name = self.main.user.get('nama_asli', 'User')
        self.lbl_sapaan.setText(f"{icon} {greet}, {user_name}")

    def update_theme(self, mode):
        is_light = (mode == 'light')
        bg_chart = '#ffffff' if is_light else '#1e293b'
        txt_chart = '#1e293b' if is_light else 'white'
        self.chart_jabatan.update_theme(bg_chart, txt_chart); self.chart_absen.update_theme(bg_chart, txt_chart)
        self.chart_gender.update_theme(bg_chart, txt_chart); self.chart_umur.update_theme(bg_chart, txt_chart)
        bg_notice = '#ffffff' if is_light else '#1e293b'
        border_notice = '#cbd5e1' if is_light else '#334155'
        self.notice_board.setStyleSheet(f"QFrame {{ background-color: {bg_notice}; border-radius: 12px; border: 1px solid {border_notice}; }}")
        self.c1.set_number_color(txt_chart); self.c2.set_number_color(txt_chart); self.c3.set_number_color(txt_chart)

    def refresh(self):
        try: 
            tot, kerja, pulang, belum = db.get_detailed_absensi_stats()
            jab_data = db.get_karyawan_count_by_jabatan()
            gender_data = db.get_gender_stats(); umur_data = db.get_age_stats()
        except: 
            tot, kerja, pulang, belum = 0, 0, 0, 0; jab_data = {}; gender_data = {}; umur_data = {}
            
        self.c1.target = tot; self.c1.start(); self.c2.target = kerja; self.c2.start(); self.c3.target = pulang; self.c3.start()
        self.chart_jabatan.render(jab_data); self.chart_absen.render(tot, kerja, pulang, belum)
        self.chart_gender.render(gender_data); self.chart_umur.render(umur_data)
        
        # LOGIKA ULANG TAHUN
        self.check_birthday()
        
        # Refresh Pengumuman
        while self.nc_layout.count():
            child = self.nc_layout.takeAt(0)
            if child.widget(): child.widget().deleteLater()
        data_notice = db.get_all_pengumuman()
        if not data_notice:
            lbl = QLabel("Tidak ada info terbaru."); lbl.setStyleSheet("color: #64748b; font-style: italic; margin-top: 20px; font-size: 13px;")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter); self.nc_layout.addWidget(lbl)
        else:
            for r in data_notice: self.create_notice_item(r)
        if self.main: self.update_theme(self.main.theme_mode)

    def check_birthday(self):
        # Cek Database Siapa yg Ultah Hari Ini
        try:
            karyawans = db.get_all_karyawan_with_jabatan()
            today = QDate.currentDate()
            ultah_names = []
            for k in karyawans:
                # k[6] adalah tanggal lahir 'yyyy-MM-dd'
                if k[6] and k[6] != '-':
                    dob = QDate.fromString(k[6], "yyyy-MM-dd")
                    if dob.month() == today.month() and dob.day() == today.day():
                        ultah_names.append(k[2]) # Nama
            
            if ultah_names:
                names_str = ", ".join(ultah_names)
                self.lbl_bd_names.setText(f"Hari ini ulang tahun: {names_str}")
                self.birthday_card.setVisible(True) # Munculkan kartu
            else:
                self.birthday_card.setVisible(False) # Sembunyikan
        except:
            self.birthday_card.setVisible(False)

    def create_notice_item(self, row):
        frame = QFrame(); frame.setStyleSheet("QFrame { background-color: rgba(99, 102, 241, 0.08); border-radius: 8px; border-left: 4px solid #6366f1; border-bottom: 1px solid rgba(99, 102, 241, 0.1); }")
        l = QVBoxLayout(frame); l.setSpacing(6); l.setContentsMargins(12, 12, 12, 12)
        h1 = QHBoxLayout(); lbl_judul = QLabel(f"{row[1]}"); lbl_judul.setStyleSheet("font-weight: 800; color: #818cf8; font-size: 14px; border: none; background: transparent;")
        lbl_tgl = QLabel(f"{row[4]}"); lbl_tgl.setStyleSheet("color: #94a3b8; font-size: 11px; border: none; background: transparent;")
        h1.addWidget(lbl_judul); h1.addStretch(); h1.addWidget(lbl_tgl); l.addLayout(h1)
        h2 = QHBoxLayout(); lbl_badge = QLabel(f" ✍️ {row[3]} "); lbl_badge.setStyleSheet("background-color: #059669; color: white; border-radius: 4px; padding: 3px 8px; font-size: 10px; font-weight: bold; border: none;")
        h2.addStretch(); h2.addWidget(lbl_badge)
        if self.main.user['level'] == 'Admin':
            btn_del = QPushButton("×"); btn_del.setCursor(Qt.CursorShape.PointingHandCursor); btn_del.setFixedSize(20, 20); btn_del.setStyleSheet("background: transparent; color: #94a3b8; font-weight:bold; border: none; font-size: 16px;"); btn_del.setToolTip("Hapus"); btn_del.clicked.connect(lambda: self.delete_notice(row[0])); h2.addWidget(btn_del)
        l.addLayout(h2)
        lbl_isi = QLabel(row[2]); lbl_isi.setWordWrap(True); txt_color = "#334155" if self.main.theme_mode == 'light' else "#cbd5e1"; lbl_isi.setStyleSheet(f"color: {txt_color}; font-size: 13px; margin-top: 2px; border: none; background: transparent; line-height: 1.4;"); l.addWidget(lbl_isi)
        self.nc_layout.addWidget(frame)

    def add_notice(self):
        dlg = QDialog(self); dlg.setWindowTitle("Buat Info Baru"); dlg.setFixedSize(400, 320)
        dlg.setStyleSheet(STYLESHEET_DARK if self.main.theme_mode=='dark' else STYLESHEET_LIGHT)
        l = QVBoxLayout(dlg); l.setSpacing(15); l.setContentsMargins(20,20,20,20)
        l.addWidget(QLabel("Topik / Judul:", styleSheet="font-weight:bold;")); e_judul = QLineEdit(); e_judul.setPlaceholderText("Contoh: DEADLINE PROYEK"); l.addWidget(e_judul)
        l.addWidget(QLabel("Isi Pesan:", styleSheet="font-weight:bold;")); e_isi = QTextEdit(); e_isi.setPlaceholderText("Tulis detail informasi di sini..."); l.addWidget(e_isi)
        btn = QPushButton("Posting Sekarang"); btn.setProperty("class", "Primary"); btn.setFixedHeight(40)
        def post():
            if not e_judul.text() or not e_isi.toPlainText(): return
            db.insert_pengumuman(e_judul.text(), e_isi.toPlainText(), self.main.user.get('nama_asli', 'Admin')); dlg.accept(); self.refresh()
        btn.clicked.connect(post); l.addWidget(btn); dlg.exec()

    def delete_notice(self, id_n):
        if QMessageBox.question(self, "Hapus", "Hapus info ini?", QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes: db.delete_pengumuman(id_n); self.refresh()

class AbsensiPage(QWidget):
    def __init__(self, main):
        super().__init__(); self.main = main; l = QVBoxLayout(self); l.setContentsMargins(40,40,40,40); l.setSpacing(30)
        label_halo = QLabel(f"Halo, {main.user.get('nama_asli', 'Karyawan')}!"); label_halo.setProperty("class", "PageTitle"); label_halo.setObjectName("PageTitle");
        label_sub = QLabel("Silakan lakukan presensi kehadiran Anda hari ini."); label_sub.setProperty("class", "PageSubtitle"); label_sub.setObjectName("PageSubtitle");
        l.addWidget(label_halo); l.addWidget(label_sub)
        
        clock_frame = QFrame(); clock_frame.setProperty("class", "Card"); clock_frame.setFixedHeight(200); cl = QVBoxLayout(clock_frame); cl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lcd = QLCDNumber(); self.lcd.setDigitCount(8); self.lcd.setSegmentStyle(QLCDNumber.SegmentStyle.Flat); self.lcd.setStyleSheet("border: none; color: #3b82f6;"); self.lcd.setFixedHeight(100)
        self.date_lbl = QLabel(QDate.currentDate().toString("dddd, dd MMMM yyyy")); self.date_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #818cf8;"); cl.addWidget(self.lcd); cl.addWidget(self.date_lbl, alignment=Qt.AlignmentFlag.AlignCenter); l.addWidget(clock_frame)
        
        btn_frame = QHBoxLayout(); btn_frame.setSpacing(20)
        btn_in = QPushButton("ABSEN MASUK"); btn_in.setMinimumHeight(60); btn_in.setProperty("class", "Success"); btn_in.setStyleSheet("font-size: 16px;"); btn_in.clicked.connect(lambda: self.kirim_absen('masuk'))
        btn_out = QPushButton("ABSEN PULANG"); btn_out.setMinimumHeight(60); btn_out.setProperty("class", "Danger"); btn_out.setStyleSheet("font-size: 16px;"); btn_out.clicked.connect(lambda: self.kirim_absen('keluar'))
        btn_frame.addWidget(btn_in); btn_frame.addWidget(btn_out); l.addLayout(btn_frame); l.addStretch()
        self.timer = QTimer(self); self.timer.timeout.connect(self.update_time); self.timer.start(1000); self.update_time()

    def update_time(self): self.lcd.display(QTime.currentTime().toString("HH:mm:ss"))
    def kirim_absen(self, tipe):
        res = db.insert_absensi(self.main.user['id_karyawan'], tipe)
        
        # UPDATE LOGIKA POPUP
        if "sukses" in res:
            # Pecah respon "sukses_masuk|Terlambat"
            status_parts = res.split("|") 
            catatan = status_parts[1] if len(status_parts) > 1 else ""
            
            pesan = f"Absen {tipe.upper()} Berhasil!"
            if "Terlambat" in catatan and tipe == 'masuk':
                pesan += "\n⚠️ Status: TERLAMBAT (Lewat 08:00)"
            elif "Lembur" in catatan and tipe == 'keluar':
                pesan += "\n✅ Status: LEMBUR (Lewat 18:00)"
            else:
                pesan += "\nStatus: Tepat Waktu"

            db.add_log(self.main.user['username'], f"Absen {tipe.upper()} ({catatan})")
            QMessageBox.information(self, "Berhasil", pesan)
            
        elif "sudah_absen" in res: QMessageBox.warning(self, "Gagal", "Anda sudah melakukan absen masuk hari ini.")
        elif "belum_masuk" in res: QMessageBox.warning(self, "Gagal", "Anda belum absen masuk.")
        elif "sudah_pulang" in res: QMessageBox.warning(self, "Gagal", "Anda sudah absen pulang hari ini.")

class PengajuanUserPage(QWidget):
    def __init__(self, main):
        super().__init__(); self.main = main; l = QVBoxLayout(self); l.setContentsMargins(40,40,40,40)
        label_pengajuan = QLabel("Pengajuan Izin & Cuti"); label_pengajuan.setProperty("class", "PageTitle"); label_pengajuan.setObjectName("PageTitle");
        l.addWidget(label_pengajuan)
        
        form_card = QFrame(); form_card.setProperty("class", "Card"); fl = QGridLayout(form_card); fl.setSpacing(15)
        self.cb_jenis = QComboBox(); self.cb_jenis.addItems(["Sakit", "Cuti Tahunan", "Izin"])
        self.tgl_mulai = QDateEdit(); self.tgl_mulai.setCalendarPopup(True); self.tgl_mulai.setDate(QDate.currentDate())
        self.tgl_selesai = QDateEdit(); self.tgl_selesai.setCalendarPopup(True); self.tgl_selesai.setDate(QDate.currentDate())
        self.txt_alasan = QTextEdit(); self.txt_alasan.setPlaceholderText("Jelaskan alasan..."); self.txt_alasan.setFixedHeight(60)
        btn_submit = QPushButton("Kirim"); btn_submit.setProperty("class", "Primary"); btn_submit.clicked.connect(self.submit)
        
        fl.addWidget(QLabel("Jenis"), 0, 0); fl.addWidget(self.cb_jenis, 0, 1)
        fl.addWidget(QLabel("Mulai"), 1, 0); fl.addWidget(self.tgl_mulai, 1, 1)
        fl.addWidget(QLabel("Selesai"), 2, 0); fl.addWidget(self.tgl_selesai, 2, 1)
        fl.addWidget(QLabel("Alasan"), 3, 0); fl.addWidget(self.txt_alasan, 3, 1)
        fl.addWidget(btn_submit, 4, 1); l.addWidget(form_card)
        
        l.addWidget(QLabel("Riwayat", styleSheet="font-size: 18px; font-weight: bold; margin-top: 20px"))
        hist_card = QFrame(); hist_card.setProperty("class", "Card"); hl = QVBoxLayout(hist_card)
        self.tb = QTableWidget(); self.tb.setColumnCount(6); self.tb.setHorizontalHeaderLabels(["ID", "JENIS", "MULAI", "SELESAI", "ALASAN", "STATUS"])
        self.tb.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); self.tb.verticalHeader().setVisible(False); self.tb.setShowGrid(False); self.tb.setAlternatingRowColors(True); self.tb.hideColumn(0); hl.addWidget(self.tb); l.addWidget(hist_card)
    
    def load(self):
        self.tb.setRowCount(0); data = db.get_pengajuan_by_user(self.main.user['id_karyawan'])
        for i, r in enumerate(data): self.tb.insertRow(i); [self.tb.setItem(i, j, QTableWidgetItem(str(v))) for j, v in enumerate([r[0], r[2], r[4], r[5], r[6], r[7]])]
    def submit(self):
        if not self.txt_alasan.toPlainText(): return QMessageBox.warning(self, "Peringatan", "Isi alasan!")
        db.insert_pengajuan(self.main.user['id_karyawan'], self.cb_jenis.currentText(), self.tgl_mulai.date().toString("yyyy-MM-dd"), self.tgl_selesai.date().toString("yyyy-MM-dd"), self.txt_alasan.toPlainText()); db.add_log(self.main.user['username'], f"Mengajukan {self.cb_jenis.currentText()}"); self.txt_alasan.clear(); self.load(); QMessageBox.information(self, "Sukses", "Terkirim!")

class PersetujuanPage(QWidget):
    def __init__(self, main): 
        super().__init__()
        self.main = main
        
        l = QVBoxLayout(self)
        l.setContentsMargins(40, 40, 40, 40)
        
        label = QLabel("Persetujuan Izin & Cuti")
        label.setProperty("class", "PageTitle")
        l.addWidget(label)
        l.addSpacing(10)
        
        cont = QFrame()
        cont.setProperty("class", "Card")
        cl = QVBoxLayout(cont)
        cl.setContentsMargins(0, 0, 0, 0)
        
        # --- TABEL ---
        self.tb = QTableWidget()
        self.tb.setColumnCount(7)
        self.tb.setHorizontalHeaderLabels([
            "ID", "NAMA", "JENIS", "MULAI", "SELESAI", "ALASAN", "AKSI"
        ])
        
        header = self.tb.horizontalHeader()
        
        # 1. FIX GLITCH: Sembunyikan ID dan set FIXED (Wajib)
        self.tb.hideColumn(0)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        
        # 2. Pengaturan Lebar Kolom
        # Nama & Alasan = Melar (Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        
        # Jenis & Tanggal = Pas dengan teks
        for i in [2, 3, 4]:
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
            
        # 3. KUNCI KOLOM AKSI MENJADI LEBAR & FIXED
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
        self.tb.setColumnWidth(6, 260) # Lebar 260px agar tombol sangat lega
        
        # Style Visual
        self.tb.verticalHeader().setVisible(False)
        # Set tinggi baris lebih besar (50px) agar tombol tidak terpotong atas-bawah
        self.tb.verticalHeader().setDefaultSectionSize(50) 
        self.tb.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tb.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.tb.setShowGrid(False)
        self.tb.setAlternatingRowColors(True)
        # Padding sel
        self.tb.setStyleSheet(self.tb.styleSheet() + "QTableWidget::item { padding: 5px; }")
        
        cl.addWidget(self.tb)
        l.addWidget(cont)
        
        self.load()
    
    def load(self):
        self.tb.setSortingEnabled(False)
        self.tb.setRowCount(0)
        data = db.get_all_pengajuan_pending()
        
        for i, r in enumerate(data):
            self.tb.insertRow(i)
            # Isi data teks (Kolom 0-5)
            for j, val in enumerate([r[0], r[1], r[2], r[3], r[4], r[5]]):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                self.tb.setItem(i, j, item)
            
            # --- WIDGET TOMBOL (DIPERBAIKI) ---
            w_btn = QWidget()
            l_btn = QHBoxLayout(w_btn)
            l_btn.setContentsMargins(10, 5, 10, 5) # Margin kiri-kanan
            l_btn.setSpacing(10)
            l_btn.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Tombol Terima
            btn_acc = QPushButton("Terima")
            btn_acc.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_acc.setMinimumHeight(32) # Tinggi minimal tombol
            btn_acc.setMinimumWidth(80)  # Lebar minimal tombol
            btn_acc.setStyleSheet("QPushButton { background-color: #10b981; color: white; border-radius: 6px; font-weight: bold; } QPushButton:hover { background-color: #059669; }")
            btn_acc.clicked.connect(lambda _, x=r[0]: self.aksi(x, 'Disetujui'))
            
            # Tombol Tolak
            btn_rej = QPushButton("Tolak")
            btn_rej.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_rej.setMinimumHeight(32)
            btn_rej.setMinimumWidth(80)
            btn_rej.setStyleSheet("QPushButton { background-color: #ef4444; color: white; border-radius: 6px; font-weight: bold; } QPushButton:hover { background-color: #dc2626; }")
            btn_rej.clicked.connect(lambda _, x=r[0]: self.aksi(x, 'Ditolak'))
            
            l_btn.addWidget(btn_acc)
            l_btn.addWidget(btn_rej)
            
            self.tb.setCellWidget(i, 6, w_btn)
            # ----------------------------------
        
        self.tb.setSortingEnabled(True)

    def aksi(self, id_cuti, status):
        if QMessageBox.question(self, "Konfirmasi", f"Anda yakin ingin {status} pengajuan ini?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            db.update_status_pengajuan(id_cuti, status)
            db.add_log(self.main.user['username'], f"{status} Cuti ID:{id_cuti}")
            self.load()
            QMessageBox.information(self, "Info", f"Berhasil {status}")

class JabatanPage(QWidget):
    def __init__(self, main):
        super().__init__()
        self.main = main  # <--- INI YANG SEBELUMNYA KURANG
        
        l = QVBoxLayout(self)
        l.setContentsMargins(40,40,40,40)
        
        label_jabatan = QLabel("Kelola Data Jabatan")
        label_jabatan.setProperty("class", "PageTitle")
        label_jabatan.setObjectName("PageTitle")
        l.addWidget(label_jabatan)
        
        f = QFrame()
        f.setProperty("class", "Card")
        fl = QHBoxLayout(f)
        self.inp = QLineEdit(placeholderText="Nama Jabatan Baru...")
        fl.addWidget(self.inp)
        
        btn_add = QPushButton("Simpan")
        btn_add.setProperty("class", "Success")
        btn_add.clicked.connect(self.add)
        fl.addWidget(btn_add)
        l.addWidget(f)
        
        bg = QFrame()
        bg.setProperty("class", "Card")
        bl = QVBoxLayout(bg)
        self.lst = QListWidget()
        self.lst.setStyleSheet("background:transparent; border:none; font-size:16px; padding:10px;")
        bl.addWidget(self.lst)
        
        btn_del = QPushButton("Hapus Terpilih")
        btn_del.setProperty("class", "Danger")
        btn_del.clicked.connect(self.dele)
        bl.addWidget(btn_del)
        l.addWidget(bg)
    
    def load(self): 
        self.lst.clear()
        [self.lst.addItem(f"{i}. {n}") for i, n in db.get_all_jabatan()]
        
    def add(self): 
        if self.inp.text():
            db.insert_jabatan(self.inp.text())
            # Sekarang baris ini akan berhasil karena self.main sudah ada
            db.add_log(self.main.user['username'], f"Tambah Jabatan: {self.inp.text()}")
            self.inp.clear()
            self.load()
            
    def dele(self): 
        r = self.lst.currentRow()
        if r >= 0:
            text = self.lst.item(r).text()
            id_jabatan = int(text.split('.')[0])
            nama_jabatan = text.split('. ')[1]
            
            if db.delete_jabatan(id_jabatan):
                db.add_log(self.main.user['username'], f"Hapus Jabatan: {nama_jabatan}")
                self.load()
            else:
                QMessageBox.warning(self, "Gagal", "Jabatan sedang dipakai oleh karyawan!")

class HistoryPage(QWidget):
    def __init__(self, main):
        super().__init__()
        self.main = main
        
        l = QVBoxLayout(self)
        l.setContentsMargins(40,40,40,40)
        
        # --- HEADER ---
        top = QHBoxLayout()
        label_audit = QLabel("Audit Log Sistem")
        label_audit.setProperty("class", "PageTitle")
        top.addWidget(label_audit)
        top.addStretch()
        
        # ... (kode sebelumnya di HistoryPage) ...

        # --- TOMBOL KHUSUS ADMIN (HAPUS & EKSPOR) ---
        if self.main.user['level'] == 'Admin':
            btn_export = QPushButton("📂 Ekspor Log")
            btn_export.setProperty("class", "Success")
            # HAPUS setFixedSize(120, 35), GANTI DENGAN:
            btn_export.setFixedHeight(35) 
            btn_export.setMinimumWidth(120) # Agar tidak terlalu kecil, tapi bisa melebar
            btn_export.clicked.connect(self.export_logs)
            top.addWidget(btn_export)

            btn_del_sel = QPushButton("🗑️ Hapus Terpilih")
            btn_del_sel.setProperty("class", "Warning")
            # HAPUS setFixedSize(130, 35), GANTI DENGAN:
            btn_del_sel.setFixedHeight(35)
            btn_del_sel.setMinimumWidth(140) 
            btn_del_sel.clicked.connect(self.delete_selected)
            top.addWidget(btn_del_sel)

            btn_clear = QPushButton("🔥 Hapus Semua")
            btn_clear.setProperty("class", "Danger")
            # HAPUS setFixedSize(120, 35), GANTI DENGAN:
            btn_clear.setFixedHeight(35)
            btn_clear.setMinimumWidth(130)
            btn_clear.clicked.connect(self.clear_all)
            top.addWidget(btn_clear)

        btn_refresh = QPushButton("🔄 Refresh")
        # HAPUS setFixedSize(100, 35), GANTI DENGAN:
        btn_refresh.setFixedHeight(35)
        btn_refresh.setMinimumWidth(100)
        btn_refresh.setProperty("class", "Primary")
        btn_refresh.clicked.connect(self.load)
        top.addWidget(btn_refresh)
        

        
        l.addLayout(top)
        
        label_sub = QLabel("Merekam semua aktivitas pengguna untuk keamanan.")
        label_sub.setProperty("class", "PageSubtitle")
        l.addWidget(label_sub)
        
        # --- TABEL ---
        cont = QFrame(); cont.setProperty("class", "Card")
        cl = QVBoxLayout(cont); cl.setContentsMargins(0,0,0,0)
        
        self.tb = QTableWidget()
        self.tb.setColumnCount(4) 
        self.tb.setHorizontalHeaderLabels(["ID", "WAKTU", "USER / NIK", "AKTIVITAS"])
        
        self.tb.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tb.verticalHeader().setVisible(False)
        self.tb.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tb.setShowGrid(False)
        self.tb.setAlternatingRowColors(True)
        self.tb.hideColumn(0) # Sembunyikan ID
        
        self.tb.setStyleSheet(self.tb.styleSheet() + "QTableWidget::item { padding: 8px; }")
        
        cl.addWidget(self.tb)
        l.addWidget(cont)

    def load(self):
        self.tb.setRowCount(0)
        data = db.get_all_logs()
        
        for i, r in enumerate(data):
            self.tb.insertRow(i)
            # ID (Hidden)
            self.tb.setItem(i, 0, QTableWidgetItem(str(r[0])))
            # Waktu
            self.tb.setItem(i, 1, QTableWidgetItem(str(r[1])))
            
            # User (Warna Biru & Bold)
            it_user = QTableWidgetItem(str(r[2]))
            it_user.setForeground(QColor("#60a5fa"))
            
            # --- PERBAIKAN: Gunakan QFont langsung ---
            f = QFont("Segoe UI", 9)
            f.setBold(True)
            it_user.setFont(f)
            # -----------------------------------------
            
            self.tb.setItem(i, 2, it_user)
            # Aksi
            self.tb.setItem(i, 3, QTableWidgetItem(str(r[3])))
            
        self.tb.viewport().update()

    def delete_selected(self):
        r = self.tb.currentRow()
        if r < 0:
            return QMessageBox.warning(self, "Peringatan", "Pilih baris log yang ingin dihapus.")
        
        log_id = self.tb.item(r, 0).text()
        aksi = self.tb.item(r, 3).text()
        
        confirm = QMessageBox.question(
            self, "Hapus Log", 
            f"Yakin hapus log aktivitas ini?\n\n'{aksi}'",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if confirm == QMessageBox.StandardButton.Yes:
            db.delete_log(log_id)
            db.add_log(self.main.user['username'], f"Menghapus Log ID: {log_id}")
            self.load()
            QMessageBox.information(self, "Sukses", "Log berhasil dihapus.")

    def clear_all(self):
        confirm = QMessageBox.warning(
            self, "Hapus SEMUA Log?", 
            "PERINGATAN KERAS:\nAnda akan menghapus SELURUH riwayat aktivitas sistem.\nTindakan ini tidak bisa dibatalkan!\n\nLanjutkan?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if confirm == QMessageBox.StandardButton.Yes:
            text, ok = QInputDialog.getText(self, "Keamanan", "Masukkan Password Admin:", QLineEdit.EchoMode.Password)
            if ok and text:
                if db.verify_user(self.main.user['username'], text):
                    db.clear_all_logs()
                    db.add_log(self.main.user['username'], "MENGHAPUS SELURUH LOG SISTEM")
                    self.load()
                    QMessageBox.information(self, "Selesai", "Database log telah dikosongkan.")
                else:
                    QMessageBox.critical(self, "Gagal", "Password salah! Akses ditolak.")

    def export_logs(self):
        path, _ = QFileDialog.getSaveFileName(self, "Simpan Log", "Log_Audit.csv", "CSV Files (*.csv)")
        if path:
            import csv
            try:
                with open(path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(["ID", "Waktu", "User", "Aktivitas"])
                    data = db.get_all_logs()
                    writer.writerows(data)
                QMessageBox.information(self, "Sukses", f"Log diekspor ke:\n{path}")
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

class KaryawanPage(QWidget): 
    def __init__(self, main):
        super().__init__()
        self.main = main
        
        # --- LAYOUT UTAMA ---
        l = QVBoxLayout(self)
        l.setContentsMargins(40,40,40,40)
        l.setSpacing(20)
        
        # --- HEADER HALAMAN ---
        top = QHBoxLayout()
        label_karyawan = QLabel("Data Karyawan")
        label_karyawan.setProperty("class", "PageTitle")
        top.addWidget(label_karyawan)
        top.addStretch()
        
        # Input Pencarian
        self.search = QLineEdit(placeholderText="🔍 Cari Nama/NIK...")
        self.search.setFixedWidth(250)
        self.search.textChanged.connect(self.load)
        top.addWidget(self.search)
        
        # --- TOMBOL ADMIN ---
        if main.user['level']=='Admin': 
            b1 = QPushButton("+ Tambah")
            b1.setProperty("class","Primary")
            b1.clicked.connect(lambda: self.form(None))
            top.addWidget(b1)
            
            b_imp = QPushButton("Impor Excel")
            b_imp.setProperty("class","Success")
            b_imp.clicked.connect(self.import_excel)
            top.addWidget(b_imp)
            
            b_edit = QPushButton("Edit")
            b_edit.setProperty("class","Warning")
            b_edit.clicked.connect(self.edit_data)
            top.addWidget(b_edit)
            
            b_card = QPushButton("ID Card 🪪")
            b_card.setStyleSheet("background-color: #8b5cf6; color: white; border: none; border-radius: 6px; padding: 10px 20px; font-weight: bold;")
            b_card.clicked.connect(self.cetak_kartu)
            top.addWidget(b_card)
            
            b2 = QPushButton("Hapus")
            b2.setProperty("class","Danger")
            b2.clicked.connect(self.dele)
            top.addWidget(b2)
        
        l.addLayout(top)
        
        # --- KONTAINER TABEL ---
        cont = QFrame()
        cont.setProperty("class", "Card")
        cl = QVBoxLayout(cont)
        cl.setContentsMargins(0,0,0,0)
        
        # ========================================================
        # SETTING TABEL - COPY PERSIS DARI RIWAYAT LOG + FIX
        # ========================================================
        self.tb = QTableWidget()
        self.tb.setColumnCount(10)
        self.tb.setHorizontalHeaderLabels([
            "ID","NIK","NAMA","GENDER","TELP",
            "EMAIL","TGL LHR","JABATAN","ALAMAT","ID_JAB"
        ])
        
        # 1. Set Global Stretch Dulu (Seperti Log)
        header = self.tb.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        # 2. Style Visual (Seperti Log)
        self.tb.verticalHeader().setVisible(False)
        self.tb.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tb.setShowGrid(False)
        self.tb.setAlternatingRowColors(True)
        
        # Tambahan style padding biar rapi (sama seperti Log)
        self.tb.setStyleSheet(self.tb.styleSheet() + "QTableWidget::item { padding: 8px; }")

        # 3. SEMBUNYIKAN KOLOM & MATIKAN STRETCH PADA KOLOM TERSEBUT
        # Ini langkah KUNCI yang memperbaiki glitch.
        # Kita set kolom yang hidden menjadi 'Fixed' agar tidak ikut dihitung dalam Stretch.
        hidden_cols = [0, 5, 6, 8, 9]
        for c in hidden_cols:
            self.tb.hideColumn(c)
            header.setSectionResizeMode(c, QHeaderView.ResizeMode.Fixed) # <--- ANTI GLITCH FIX
            
        # Optional: Biar NIK/Telp ga terlalu lebar, kita set ResizeToContents
        # Tapi Jabatan dan Nama tetap Stretch
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents) # NIK
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents) # Gender
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents) # Telp

        cl.addWidget(self.tb)
        l.addWidget(cont)
        
        self.load()

    def load(self):
        txt = self.search.text().lower()
        data = db.get_all_karyawan_with_jabatan()
        
        self.tb.setSortingEnabled(False)
        self.tb.setRowCount(0)
        
        if txt: 
            data = [d for d in data if txt in d[2].lower() or txt in d[1].lower()]
        
        for i, r in enumerate(data): 
            self.tb.insertRow(i)
            for j, v in enumerate(r):
                item = QTableWidgetItem(str(v) if v is not None else "-")
                # Set alignment center vertical
                item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                self.tb.setItem(i, j, item)
            
        self.tb.setSortingEnabled(True)

    def form(self, edit_data=None):
        dlg = QDialog(self)
        dlg.setFixedWidth(450)
        try: dlg.setStyleSheet(STYLESHEET_DARK + "QDialog{background:#1e1e1e}")
        except: pass
        dlg.setWindowTitle("Form Karyawan")
        
        l = QGridLayout(dlg)
        l.setSpacing(10)
        l.addWidget(QLabel("Form Data Karyawan", styleSheet="font-size:18px; font-weight:bold; color:white; margin-bottom:10px"), 0, 0, 1, 2)
        
        # --- VALIDASI & TOOLTIP ---
        f_nik = QLineEdit(placeholderText="NIK")
        f_nik.setValidator(QRegularExpressionValidator(QRegularExpression("[0-9]*"))) 
        f_nik.setToolTip("⚠️ Kolom ini hanya menerima ANGKA (0-9)")
        
        f_nama = QLineEdit(placeholderText="Nama")
        f_nama.setValidator(QRegularExpressionValidator(QRegularExpression("[a-zA-Z\\s\\.\\,]*"))) 
        f_nama.setToolTip("⚠️ Kolom ini hanya menerima HURUF")
        
        f_gender = QComboBox(); f_gender.addItems(["Laki-laki", "Perempuan"])
        
        f_telp = QLineEdit(placeholderText="Telepon")
        f_telp.setValidator(QRegularExpressionValidator(QRegularExpression("[0-9]*"))) 
        f_telp.setToolTip("⚠️ Kolom ini hanya menerima ANGKA")
        
        f_email = QLineEdit(placeholderText="Email")
        f_tgl = QDateEdit(); f_tgl.setDisplayFormat("yyyy-MM-dd"); f_tgl.setCalendarPopup(True)
        f_alamat = QLineEdit(placeholderText="Alamat")
        
        jabs = db.get_all_jabatan()
        f_jabatan = QComboBox()
        f_jabatan.addItems([j[1] for j in jabs])
        
        if edit_data: 
            f_nik.setText(edit_data['nik']); f_nama.setText(edit_data['nama'])
            f_gender.setCurrentText(edit_data['gender']); f_telp.setText(edit_data['telp'])
            f_email.setText(edit_data['email']); f_alamat.setText(edit_data['alamat'])
            f_jabatan.setCurrentText(edit_data['nama_jabatan'])
            if edit_data['tgl_lahir'] != '-': f_tgl.setDate(QDate.fromString(edit_data['tgl_lahir'], "yyyy-MM-dd"))
        
        l.addWidget(QLabel("NIK"), 1, 0); l.addWidget(f_nik, 1, 1)
        l.addWidget(QLabel("Nama"), 2, 0); l.addWidget(f_nama, 2, 1)
        l.addWidget(QLabel("Gender"), 3, 0); l.addWidget(f_gender, 3, 1)
        l.addWidget(QLabel("Telepon"), 4, 0); l.addWidget(f_telp, 4, 1)
        l.addWidget(QLabel("Email"), 5, 0); l.addWidget(f_email, 5, 1)
        l.addWidget(QLabel("Tgl Lahir"), 6, 0); l.addWidget(f_tgl, 6, 1)
        l.addWidget(QLabel("Jabatan"), 7, 0); l.addWidget(f_jabatan, 7, 1)
        l.addWidget(QLabel("Alamat"), 8, 0); l.addWidget(f_alamat, 8, 1)
        
        b = QPushButton("Simpan"); b.setProperty("class", "Success"); b.setFixedHeight(40)
        l.addWidget(b, 9, 0, 1, 2)
        
        def sv():
            jid = next((j[0] for j in jabs if j[1]==f_jabatan.currentText()), None)
            if not jid: return QMessageBox.warning(dlg, "Error", "Pilih Jabatan!")
            args = (f_nik.text(), f_nama.text(), f_gender.currentText(), f_telp.text(), f_email.text(), f_tgl.date().toString("yyyy-MM-dd"), jid, f_alamat.text())
            if edit_data: db.update_karyawan(edit_data['id'], *args); db.add_log(self.main.user['username'], f"Edit Karyawan: {f_nama.text()}")
            else: db.insert_karyawan(*args); db.add_log(self.main.user['username'], f"Tambah Karyawan: {f_nama.text()}")
            dlg.accept(); self.load(); QMessageBox.information(self, "Sukses", "Tersimpan!")
        b.clicked.connect(sv); dlg.exec()

    def edit_data(self):
        r = self.tb.currentRow()
        if r < 0: return QMessageBox.warning(self, "Peringatan", "Pilih data dulu.")
        data = {
            'id': self.tb.item(r, 0).text(), 'nik': self.tb.item(r, 1).text(), 'nama': self.tb.item(r, 2).text(),
            'gender': self.tb.item(r, 3).text(), 'telp': self.tb.item(r, 4).text(), 'email': self.tb.item(r, 5).text(),
            'tgl_lahir': self.tb.item(r, 6).text(), 'nama_jabatan': self.tb.item(r, 7).text(), 'alamat': self.tb.item(r, 8).text()
        }
        self.form(data)

    def dele(self):
        r = self.tb.currentRow()
        if r < 0: return
        if QMessageBox.question(self, "Hapus", "Yakin hapus karyawan ini?", QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            db.delete_karyawan(self.tb.item(r,0).text()); db.add_log(self.main.user['username'], f"Hapus Karyawan NIK: {self.tb.item(r,1).text()}"); self.load()

    def import_excel(self):
        fname, _ = QFileDialog.getOpenFileName(self, "Pilih Excel", "", "Excel (*.xlsx)")
        if fname:
            ok, res = ut.read_import_excel(fname)
            if ok:
                c = 0; jabs = db.get_all_jabatan()
                for row in res:
                    jid = next((j[0] for j in jabs if j[1].lower() == row.get('jabatan','').lower()), jabs[0][0] if jabs else None)
                    if jid: db.insert_karyawan(str(row.get('nik','')), row.get('nama',''), row.get('gender','Laki-laki'), str(row.get('no_telepon','-')), row.get('email','-'), str(row.get('tanggal_lahir','2000-01-01')), jid, row.get('alamat','-')); c+=1
                db.add_log(self.main.user['username'], f"Impor Excel: {c} Data"); self.load(); QMessageBox.information(self, "Info", f"Berhasil impor {c} data.")
            else: QMessageBox.warning(self, "Error", str(res))

    def cetak_kartu(self):
        r = self.tb.currentRow()
        if r < 0: return QMessageBox.warning(self, "Peringatan", "Pilih karyawan.")
        data = {'nik': self.tb.item(r, 1).text(), 'nama': self.tb.item(r, 2).text(), 'gender': self.tb.item(r, 3).text(), 'telp': self.tb.item(r, 4).text(), 'email': self.tb.item(r, 5).text(), 'tanggal_lahir': self.tb.item(r, 6).text(), 'jabatan': self.tb.item(r, 7).text()}
        ok, filename = ut.generate_id_card(data)
        if ok: db.add_log(self.main.user['username'], f"Cetak ID Card: {data['nama']}"); QMessageBox.information(self, "Berhasil", f"ID Card vCard dibuat!\nLokasi: {filename}")
        else: QMessageBox.warning(self, "Gagal", f"Gagal: {filename}")

class GajiPage(QWidget):
    def __init__(self, main):
        super().__init__()
        self.main = main
        
        # --- LAYOUT UTAMA ---
        l = QVBoxLayout(self)
        l.setContentsMargins(40,40,40,40)
        
        # --- HEADER ---
        h = QHBoxLayout()
        label_gaji = QLabel("Penggajian")
        label_gaji.setProperty("class", "PageTitle")
        h.addWidget(label_gaji)
        h.addStretch()
        
        # Tombol Aksi
        b1 = QPushButton("+ Input Gaji")
        b1.setProperty("class", "Success")
        b1.setFixedSize(120, 35)
        b1.clicked.connect(self.inp)
        h.addWidget(b1)
        
        b2 = QPushButton("Cetak PDF")
        b2.setProperty("class", "Primary")
        b2.setFixedSize(120, 35)
        b2.clicked.connect(self.prt)
        h.addWidget(b2)
        
        l.addLayout(h)
        l.addSpacing(10)
        
        # --- KONTAINER TABEL ---
        c = QFrame()
        c.setProperty("class", "Card")
        cl = QVBoxLayout(c)
        cl.setContentsMargins(0,0,0,0)
        
        # ========================================================
        # SETTING TABEL ANTI-GLITCH (SAMA SEPERTI KARYAWAN & LOG)
        # ========================================================
        self.tb = QTableWidget()
        self.tb.setColumnCount(6)
        self.tb.setHorizontalHeaderLabels([
            "ID", "TANGGAL", "NAMA KARYAWAN", "JABATAN", "TOTAL GAJI", "H"
        ])
        
        # 1. Set Global Stretch Dulu
        header = self.tb.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        # 2. Style Visual
        self.tb.verticalHeader().setVisible(False)
        self.tb.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tb.setShowGrid(False)
        self.tb.setAlternatingRowColors(True)
        # Padding agar tulisan tidak mepet
        self.tb.setStyleSheet(self.tb.styleSheet() + "QTableWidget::item { padding: 8px; }")
        
        # 3. Handle Kolom Tersembunyi (KUNCI FIX GLITCH)
        # Kolom ID (0) dan Helper (5) disembunyikan dan diset Fixed
        # agar tidak mengganggu kalkulasi Stretch
        self.tb.hideColumn(0)
        self.tb.hideColumn(5)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        
        # 4. Tweak Kolom Visible
        # Tanggal (1) dibuat pas konten, sisanya (Nama, Jabatan, Total) melar rata
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        
        cl.addWidget(self.tb)
        l.addWidget(c)
        
        self.load()
    
    def load(self): 
        self.tb.setSortingEnabled(False)
        self.tb.setRowCount(0)
        
        # Ambil data dari DB
        data = db.get_all_gaji_history()
        
        for i, r in enumerate(data):
            self.tb.insertRow(i)
            # r strukturnya: [id, nama, tanggal, gapok, tunjangan, potongan, total, nik, jabatan]
            
            # Kolom 0: ID (Hidden)
            self.tb.setItem(i, 0, QTableWidgetItem(str(r[0])))
            
            # Kolom 1: Tanggal
            self.tb.setItem(i, 1, QTableWidgetItem(str(r[2])))
            
            # Kolom 2: Nama
            item_nama = QTableWidgetItem(str(r[1]))
            item_nama.setToolTip(f"NIK: {r[7]}") # Tooltip NIK
            self.tb.setItem(i, 2, item_nama)
            
            # Kolom 3: Jabatan
            self.tb.setItem(i, 3, QTableWidgetItem(str(r[8])))
            
            # Kolom 4: Total (Format Rupiah)
            item_total = QTableWidgetItem(f"Rp {r[6]:,}")
            item_total.setForeground(QColor("#10b981")) # Warna hijau
            # Font bold untuk uang
            f = QFont()
            f.setBold(True)
            item_total.setFont(f)
            self.tb.setItem(i, 4, item_total)
            
            # Kolom 5: Helper (Hidden)
            self.tb.setItem(i, 5, QTableWidgetItem(str(r[7])))
            
            # Alignment center vertical untuk semua sel
            for j in range(6):
                if self.tb.item(i, j):
                    self.tb.item(i, j).setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        self.tb.setSortingEnabled(True)

    def inp(self):
        dlg = QDialog(self)
        dlg.setStyleSheet(STYLESHEET_DARK) # Sesuaikan tema
        dlg.setWindowTitle("Input Gaji")
        dlg.setFixedSize(400, 400)
        
        l = QGridLayout(dlg)
        l.setSpacing(15)
        
        l.addWidget(QLabel("Form Input Penggajian", styleSheet="font-size:18px; font-weight:bold; color:white; margin-bottom:10px"), 0, 0, 1, 2)
        
        # Ambil data karyawan untuk Combo Box
        emps = db.get_all_karyawan_with_jabatan()
        cb = QComboBox()
        cb.addItems([f"{e[1]} - {e[2]}" for e in emps]) # Format: NIK - Nama
        
        # Input Field dengan Validator Angka
        validator = QIntValidator(0, 2000000000)
        
        e1 = QLineEdit("0"); e1.setValidator(validator)
        e2 = QLineEdit("0"); e2.setValidator(validator)
        e3 = QLineEdit("0"); e3.setValidator(validator)
        
        # Label & Layout
        l.addWidget(QLabel("Pilih Karyawan:"), 1, 0); l.addWidget(cb, 1, 1)
        l.addWidget(QLabel("Gaji Pokok (Rp):"), 2, 0); l.addWidget(e1, 2, 1)
        l.addWidget(QLabel("Tunjangan (Rp):"), 3, 0); l.addWidget(e2, 3, 1)
        l.addWidget(QLabel("Potongan (Rp):"), 4, 0); l.addWidget(e3, 4, 1)
        
        btn_save = QPushButton("Simpan Data")
        btn_save.setProperty("class", "Success")
        btn_save.setFixedHeight(45)
        
        def sv(): 
            # Ambil ID Karyawan dari string combo box (NIK - Nama)
            selected_text = cb.currentText()
            if not selected_text: return
            
            nik_selected = selected_text.split(" - ")[0]
            kid = next((e[0] for e in emps if e[1] == nik_selected), None)
            
            # Hitung
            v1 = int(e1.text()) if e1.text() else 0
            v2 = int(e2.text()) if e2.text() else 0
            v3 = int(e3.text()) if e3.text() else 0
            total = v1 + v2 - v3
            
            # Simpan ke DB
            db.insert_gaji(kid, v1, v2, v3, total)
            db.add_log(self.main.user['username'], f"Input Gaji ID Karyawan: {kid}")
            
            dlg.accept()
            self.load()
            QMessageBox.information(self, "Sukses", "Data gaji berhasil disimpan!")
            
        btn_save.clicked.connect(sv)
        l.addWidget(btn_save, 5, 0, 1, 2)
        
        dlg.exec()

    def prt(self): 
        r = self.tb.currentRow()
        if r >= 0:
            # Ambil ID Gaji dari kolom 0 (Hidden)
            id_gaji = self.tb.item(r, 0).text()
            
            # Ambil detail dari DB
            detail = db.get_gaji_detail(id_gaji)
            
            if detail:
                # Bersihkan string Rp dan koma untuk kalkulasi ulang jika perlu
                total_text = self.tb.item(r, 4).text().replace('Rp ', '').replace(',', '')
                
                data = {
                    'nama': self.tb.item(r, 2).text(),
                    'gapok': detail[0],
                    'tunjangan': detail[1],
                    'potongan': detail[2],
                    'total': int(total_text)
                }
                
                # Buat PDF
                path = ut.create_payslip_pdf(data)
                
                db.add_log(self.main.user['username'], f"Cetak Slip Gaji: {data['nama']}")
                QMessageBox.information(self, "Berhasil", f"Slip Gaji PDF dibuat!\nDisimpan di: {path}")
            else:
                QMessageBox.warning(self, "Error", "Data detail gaji tidak ditemukan.")
        else:
            QMessageBox.warning(self, "Peringatan", "Pilih baris data gaji terlebih dahulu.")

class LaporanPage(QWidget):
    def __init__(self):
        super().__init__(); l = QVBoxLayout(self); l.setContentsMargins(40,40,40,40)
        label_laporan = QLabel("Laporan & Utilitas"); label_laporan.setProperty("class", "PageTitle"); label_laporan.setObjectName("PageTitle");
        l.addWidget(label_laporan); l.addSpacing(20)
        def card(t, s, i, c, col): 
            f = QFrame(); f.setProperty("class", "Card"); f.setFixedHeight(100); hl = QHBoxLayout(f); hl.setContentsMargins(20,20,20,20)
            ic = QLabel(i); ic.setStyleSheet(f"font-size: 30px; color: {col}; background:transparent;"); vl = QVBoxLayout()
            tx = QLabel(t); tx.setStyleSheet("font-weight: bold; font-size: 16px; background:transparent;")
            sb = QLabel(s); sb.setStyleSheet("color: #71717a; font-size: 12px; background:transparent;"); vl.addWidget(tx); vl.addWidget(sb)
            b = QPushButton("Proses"); b.setFixedSize(100, 35); b.setProperty("class", "Primary"); b.clicked.connect(c); hl.addWidget(ic); hl.addSpacing(15); hl.addLayout(vl); hl.addStretch(); hl.addWidget(b); return f
        l.addWidget(card("Excel Karyawan", "Simpan data ke .xlsx", "👥", lambda: ut.export_to_excel('karyawan'), "#3b82f6"))
        l.addWidget(card("Excel Gaji", "Rekap penggajian", "💰", lambda: ut.export_to_excel('penggajian'), "#10b981"))
        l.addWidget(card("Backup DB", "Amankan database", "🛡️", lambda: ut.backup_database(), "#8b5cf6"))
        l.addStretch()

# ==========================================
# 5. MAIN WINDOW (CONTROLLER)
# ==========================================
class MainWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setWindowTitle(f"DOUZE - {user.get('nama_asli', 'Admin')}")
        self.resize(1280, 720)
        self.theme_mode = 'dark' # Default
        self.language = 'id' # Default language
        
        cen = QWidget(); self.setCentralWidget(cen)
        lay = QHBoxLayout(cen); lay.setContentsMargins(0,0,0,0); lay.setSpacing(0)
        
        # Sidebar
        sb = QFrame(); sb.setObjectName("Sidebar"); sb.setFixedWidth(260)
        sl = QVBoxLayout(sb); sl.setContentsMargins(15,30,15,30); sl.setSpacing(8)
        self.lbl_logo = QLabel(LANGUAGES[self.language]['app_name'])
        self.lbl_logo.setObjectName("Logo")
        sl.addWidget(self.lbl_logo)
        self.lbl_greet = QLabel(f"👋 {LANGUAGES[self.language]['greeting']}, {user.get('nama_asli','Admin')}")
        self.lbl_greet.setObjectName("Role")
        sl.addWidget(self.lbl_greet)
        sl.addSpacing(10)

        # Menu Buttons
        self.btns = []
        def add(key, i, ic):
            b = QPushButton(f"{ic}   {LANGUAGES[self.language][key]}"); b.setProperty("class", "MenuBtn"); b.setCheckable(True); b.clicked.connect(lambda: self.sw(i, b)); sl.addWidget(b); self.btns.append((b, key, ic, i))
        
        # Urutan Index Halaman (Sesuai self.pages di bawah):
        # 0: Dashboard
        # 1: Karyawan
        # 2: Jabatan
        # 3: Gaji
        # 4: Laporan
        # 5: Absensi
        # 6: Pengajuan User
        # 7: Persetujuan Admin
        # 8: History (Log)
        # 9: Settings

        add('dashboard', 0, "📊")
        add('employee_data', 1, "👥")
        
        if user['level']=='Admin':
            add('job_data', 2, "💼")
            add('payroll', 3, "💰")
            add('approval', 7, "✅")
            add('report', 4, "📂")
            add('log', 8, "🕵️")
        else:
            add('attendance', 5, "📅")
            add('leave', 6, "📩")
            
        # Add Settings menu
        add('settings', 9, "⚙️")
        sl.addStretch()
        
        # --- TOMBOL TENTANG ---
        self.btn_about = QPushButton("ℹ️   Tentang App")
        self.btn_about.setProperty("class", "MenuBtn")
        self.btn_about.clicked.connect(self.show_about)
        sl.addWidget(self.btn_about)

        self.bout = QPushButton(LANGUAGES[self.language]['logout']); self.bout.setProperty("class", "MenuBtn"); self.bout.clicked.connect(self.logout); sl.addWidget(self.bout)
        lay.addWidget(sb)

        # Pages
        self.stk = QStackedWidget(); self.fade = QGraphicsOpacityEffect(self.stk); self.stk.setGraphicsEffect(self.fade); self.anim = QPropertyAnimation(self.fade, b"opacity"); self.anim.setDuration(200)
        
        # --- PERBAIKAN UTAMA ADA DI SINI ---
        self.pages = [
            DashboardPage(self), 
            KaryawanPage(self),      
            JabatanPage(self),       
            GajiPage(self),          
            LaporanPage(), 
            AbsensiPage(self),       
            PengajuanUserPage(self), 
            PersetujuanPage(self),   
            HistoryPage(self),       # <--- SUDAH DIPERBAIKI: Menggunakan (self)
            SettingsPage(self)       
        ]
        
        [self.stk.addWidget(p) for p in self.pages]
        lay.addWidget(self.stk)
        
        # Set halaman awal ke dashboard
        if self.btns:
            self.sw(self.btns[0][3], self.btns[0][0])

    def change_language(self):
        self.lbl_logo.setText(LANGUAGES[self.language]['app_name'])
        self.lbl_greet.setText(f"👋 {LANGUAGES[self.language]['greeting']}, {self.user.get('nama_asli','Admin')}")
        for b, key, ic, idx in self.btns:
            if key == 'settings':
                b.setText(f"{ic}   {'Pengaturan' if self.language == 'id' else 'Settings'}")
            else:
                b.setText(f"{ic}   {LANGUAGES[self.language][key]}")
        self.bout.setText(LANGUAGES[self.language]['logout'])
        if hasattr(self.pages[-1], 'update_language'):
            self.pages[-1].update_language(self.language)
        curr_widget = self.stk.currentWidget()
        if hasattr(curr_widget, 'update_language'):
            curr_widget.update_language(self.language)

    def toggle_theme(self):
        if self.theme_mode == 'light':
            app.setStyleSheet(STYLESHEET_LIGHT)
        else:
            app.setStyleSheet(STYLESHEET_DARK)
        curr_widget = self.stk.currentWidget()
        if hasattr(curr_widget, 'update_theme'):
            curr_widget.update_theme(self.theme_mode)

    def sw(self, i, b):
        [btn[0].setChecked(False) for btn in self.btns]
        b.setChecked(True)
        self.anim.stop()
        self.anim.setStartValue(1.0)
        self.anim.setEndValue(0.0)
        self.anim.finished.connect(lambda: self.fin(i))
        self.anim.start()

    def fin(self, i):
        self.stk.setCurrentIndex(i)
        p = self.pages[i]
        # Pastikan tombol menu tetap tersorot
        for btn, key, ic, page_idx in self.btns:
            if page_idx == i:
                btn.setChecked(True)
        
        if hasattr(p, 'refresh'):
            p.refresh()
        if hasattr(p, 'load'):
            p.load()
        if hasattr(p, 'update_theme'):
            p.update_theme(self.theme_mode)
        if hasattr(p, 'update_language'):
            p.update_language(self.language)
            
        self.anim.finished.disconnect()
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.start()

    def logout(self):
        reply = QMessageBox.question(
            self, 'Konfirmasi Logout', 
            "Apakah Anda yakin ingin keluar dari sistem?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, 
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            db.add_log(self.user['username'], "Logout dari sistem")
            self.login_window = Login()
            self.login_window.show()
            self.close()

    def show_about(self):
        dlg = AboutDialog(self)
        dlg.exec()

class Login(QWidget):
    def __init__(self):
        super().__init__(); self.setFixedSize(400, 520); self.setWindowTitle("Login System"); l = QVBoxLayout(self); l.setAlignment(Qt.AlignmentFlag.AlignCenter); l.setSpacing(15); l.setContentsMargins(40, 40, 40, 40)
        title = QLabel("LOGIN DOUZE"); title.setStyleSheet("font-size: 28px; font-weight: 800; color: #818cf8; margin-bottom: 10px;"); title.setAlignment(Qt.AlignmentFlag.AlignCenter); l.addWidget(title)
        self.u = QLineEdit(placeholderText="Username / NIK"); self.u.setFixedHeight(45); l.addWidget(self.u)
        self.p = QLineEdit(placeholderText="Password"); self.p.setEchoMode(QLineEdit.EchoMode.Password); self.p.setFixedHeight(45); l.addWidget(self.p)
        self.cb_show = QCheckBox("Lihat Password"); self.cb_show.setStyleSheet("color: #94a3b8; font-size: 12px;"); self.cb_show.toggled.connect(self.toggle_password); l.addWidget(self.cb_show)
        b_login = QPushButton("MASUK"); b_login.setFixedHeight(50); b_login.setProperty("class", "Primary"); b_login.setCursor(Qt.CursorShape.PointingHandCursor); b_login.clicked.connect(self.cek); l.addWidget(b_login)
        b_forgot = QPushButton("Lupa Password?"); b_forgot.setStyleSheet("background: transparent; color: #ef4444; border: none; font-weight: bold;"); b_forgot.setCursor(Qt.CursorShape.PointingHandCursor); b_forgot.clicked.connect(self.form_lupa_password); l.addWidget(b_forgot)
    def toggle_password(self, checked): self.p.setEchoMode(QLineEdit.EchoMode.Normal) if checked else self.p.setEchoMode(QLineEdit.EchoMode.Password)
    def cek(self):
        if not self.u.text() or not self.p.text(): 
            return QMessageBox.warning(self, "Peringatan", "Username dan Password harus diisi!")
        
        res = db.verify_user(self.u.text(), self.p.text())
        if res:
            db.add_log(res[0], "Login berhasil")
            
            # Default data session
            d = {'username': res[0], 'level': res[1], 'nama_asli': 'Admin'}
            
            # --- PERBAIKAN DI SINI ---
            # Coba cari data karyawan berdasarkan username (NIK)
            # Tidak peduli levelnya Admin atau User, kalau ada datanya di tabel karyawan, ambil namanya.
            emp = db.get_karyawan_by_nik(res[0])
            if emp:
                # emp[0] = id, emp[1] = nama
                d.update({'id_karyawan': emp[0], 'nama_asli': emp[1]})
            # -------------------------
            
            self.main = MainWindow(d)
            self.main.show()
            self.close()
        else: 
            QMessageBox.warning(self, "Gagal", "Username atau Password salah!")
    def form_lupa_password(self):
        dlg = QDialog(self); dlg.setWindowTitle("Reset Password"); dlg.setFixedSize(400, 480); dlg.setStyleSheet("QDialog { background-color: #1e293b; } QLabel { color: #f1f5f9; font-family: 'Segoe UI'; border: none; } QLineEdit, QDateEdit { background-color: #0f172a; border: 1px solid #334155; color: white; padding: 5px 10px; border-radius: 8px; font-size: 14px; } QLineEdit:focus, QDateEdit:focus { border: 1px solid #818cf8; background-color: #1e293b; } QPushButton { font-weight: bold; font-size: 14px; border-radius: 8px; }")
        main_layout = QVBoxLayout(dlg); main_layout.setContentsMargins(30, 30, 30, 30); main_layout.setSpacing(20)
        header_layout = QVBoxLayout(); header_layout.setSpacing(5); lbl_title = QLabel("Verifikasi Identitas"); lbl_title.setStyleSheet("font-size: 22px; font-weight: 800; color: white;"); lbl_desc = QLabel("Masukkan data karyawan yang valid untuk mengatur ulang kata sandi Anda."); lbl_desc.setStyleSheet("color: #94a3b8; font-size: 13px;"); lbl_desc.setWordWrap(True); header_layout.addWidget(lbl_title); header_layout.addWidget(lbl_desc); main_layout.addLayout(header_layout)
        form_layout = QVBoxLayout(); form_layout.setSpacing(15); lbl_nik = QLabel("Nomor Induk Karyawan (NIK)"); lbl_nik.setStyleSheet("font-weight: 600; font-size: 13px; color: #cbd5e1;"); e_nik = QLineEdit(); e_nik.setPlaceholderText("Contoh: 1001"); e_nik.setFixedHeight(40); form_layout.addWidget(lbl_nik); form_layout.addWidget(e_nik)
        lbl_tgl = QLabel("Tanggal Lahir"); lbl_tgl.setStyleSheet("font-weight: 600; font-size: 13px; color: #cbd5e1;"); e_tgl = QDateEdit(); e_tgl.setDisplayFormat("yyyy-MM-dd"); e_tgl.setCalendarPopup(True); e_tgl.setDate(QDate.currentDate()); e_tgl.setFixedHeight(40); e_tgl.setStyleSheet(e_tgl.styleSheet() + "QDateEdit::drop-down { border: 0px; width: 20px; }"); form_layout.addWidget(lbl_tgl); form_layout.addWidget(e_tgl)
        lbl_pass = QLabel("Password Baru"); lbl_pass.setStyleSheet("font-weight: 600; font-size: 13px; color: #cbd5e1;"); e_new_pass = QLineEdit(); e_new_pass.setPlaceholderText("Masukkan password baru..."); e_new_pass.setEchoMode(QLineEdit.EchoMode.Password); e_new_pass.setFixedHeight(40); form_layout.addWidget(lbl_pass); form_layout.addWidget(e_new_pass)
        main_layout.addLayout(form_layout); main_layout.addStretch()
        btn_reset = QPushButton("Ganti Password"); btn_reset.setFixedHeight(45); btn_reset.setStyleSheet("background-color: #ef4444; color: white; border: none;"); btn_reset.setCursor(Qt.CursorShape.PointingHandCursor); main_layout.addWidget(btn_reset)
        def proses_reset():
            if not e_new_pass.text(): return QMessageBox.warning(dlg, "Error", "Isi password baru!")
            if db.reset_password_verification(e_nik.text(), e_tgl.date().toString("yyyy-MM-dd"), e_new_pass.text()): QMessageBox.information(dlg, "Berhasil", "Password berhasil diganti!\nSilakan login dengan password baru."); dlg.accept()
            else: QMessageBox.warning(dlg, "Gagal", "Data NIK & Tanggal Lahir tidak cocok!")
        btn_reset.clicked.connect(proses_reset); dlg.exec()

if __name__ == "__main__":
    try: db.setup_database()
    except: pass
    app = QApplication(sys.argv); app.setStyleSheet(STYLESHEET_DARK)
    splash = SplashScreen()
    splash.show()
    sys.exit(app.exec())