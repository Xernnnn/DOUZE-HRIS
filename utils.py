import pandas as pd
import sqlite3
import os
import time
import shutil 
from fpdf import FPDF
import qrcode 
from datetime import datetime

DATABASE_NAME = 'sim_karyawan.db'

# ==========================================
# 1. PERSIAPAN FOLDER OUTPUT
# ==========================================
FOLDERS = {
    'excel': 'output/excel',
    'slip': 'output/slip_gaji',
    'card': 'output/id_cards',
    'backup': 'backup',
    'temp': 'temp_qr'
}

# Buat folder jika belum ada
for key, folder_path in FOLDERS.items():
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)

# --- FUNGSI BACKUP DATABASE ---
def backup_database():
    try:
        if not os.path.exists(DATABASE_NAME): return False, "DB not found."
        f = f"{FOLDERS['backup']}/backup_{time.strftime('%Y%m%d_%H%M%S')}.db"
        shutil.copy(DATABASE_NAME, f)
        return True, f
    except Exception as e: return False, str(e)

# --- EKSPOR KE EXCEL ---
def export_to_excel(t):
    try:
        c = sqlite3.connect(DATABASE_NAME)
        if t=='karyawan': 
            q="SELECT k.nik, k.nama, k.gender, k.no_telepon, k.email, k.tanggal_lahir, j.nama_jabatan, k.alamat, k.foto_profil FROM karyawan k LEFT JOIN jabatan j ON k.id_jabatan=j.id"
        elif t=='penggajian': 
            q="SELECT p.tanggal, k.nama, p.gaji_pokok, p.tunjangan, p.potongan, p.total FROM gaji p JOIN karyawan k ON p.id_karyawan=k.id"
        else: q=f"SELECT * FROM {t}"
        
        try: df = pd.read_sql_query(q, c)
        except: return False, f"Tabel {t} kosong."
        
        filename = f"{t}_export_{time.strftime('%Y%m%d%H%M%S')}.xlsx"
        fp = os.path.join(FOLDERS['excel'], filename)
        
        df.to_excel(fp, index=False); c.close()
        return True, fp
    except Exception as e: return False, str(e)

# --- IMPORT EXCEL ---
def read_import_excel(file_path):
    try:
        df = pd.read_excel(file_path)
        df.columns = [c.strip().lower() for c in df.columns]
        data = []
        for _, row in df.iterrows():
            data.append({
                'nik': str(row.get('nik', '')),
                'nama': row.get('nama', ''),
                'gender': row.get('gender', 'Laki-laki'),
                'no_telepon': str(row.get('no_telepon', '-')),
                'email': row.get('email', '-'),
                'tanggal_lahir': str(row.get('tanggal_lahir', '2000-01-01')).split()[0],
                'jabatan': row.get('jabatan', ''),
                'alamat': row.get('alamat', '')
            })
        return True, data
    except Exception as e: return False, str(e)

# --- CETAK SLIP GAJI (PDF) ---
def create_payslip_pdf(d):
    pdf = FPDF(); pdf.add_page(); pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, "SLIP GAJI - DOUZE CORP", ln=1, align="C"); pdf.line(10, 25, 200, 25); pdf.ln(10)
    pdf.set_font("Arial", size=12)
    for k, v in d.items(): 
        if k not in ['gapok', 'tunjangan', 'potongan', 'total']: pdf.cell(40, 10, k.title(), 0, 0); pdf.cell(0, 10, f": {v}", 0, 1)
    pdf.ln(5); pdf.set_font("Arial", 'B', 12); pdf.cell(0, 10, "RINCIAN", 0, 1); pdf.set_font("Arial", size=12)
    pdf.cell(100, 10, "Gaji Pokok", 1, 0); pdf.cell(0, 10, f"Rp {d.get('gapok',0):,}", 1, 1, 'R')
    pdf.cell(100, 10, "Tunjangan", 1, 0); pdf.cell(0, 10, f"Rp {d.get('tunjangan',0):,}", 1, 1, 'R')
    pdf.cell(100, 10, "Potongan", 1, 0); pdf.cell(0, 10, f"Rp -{d.get('potongan',0):,}", 1, 1, 'R')
    pdf.set_font("Arial", 'B', 14); pdf.cell(100, 15, "TOTAL", 1, 0); pdf.cell(0, 15, f"Rp {d['total']:,}", 1, 1, 'R')
    
    nama_file = f"slip_{d.get('nama','emp')}_{time.strftime('%Y%m%d')}.pdf"
    fp = os.path.join(FOLDERS['slip'], nama_file)
    pdf.output(fp)
    return fp

# --- GENERATOR ID CARD (PDF) ---
def generate_id_card(data):
    try:
        conn = sqlite3.connect(DATABASE_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT foto_profil FROM karyawan WHERE nik=?", (data['nik'],))
        res = cursor.fetchone()
        conn.close()
        foto_path = res[0] if res and res[0] else None

        tgl_lahir_str = str(data.get('tanggal_lahir', '2000-01-01'))
        try:
            dob = datetime.strptime(tgl_lahir_str, "%Y-%m-%d")
            today = datetime.today()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        except:
            age = "-"

        qr_content = f"BEGIN:VCARD\nVERSION:3.0\nFN:{data['nama']}\nORG:DOUZE Corp\nTITLE:{data.get('jabatan','Staff')}\nTEL:{data.get('telp','-')}\nEMAIL:{data.get('email','-')}\nNOTE:NIK {data['nik']}\nEND:VCARD"
        qr = qrcode.make(qr_content)
        qr_img_path = os.path.join(FOLDERS['temp'], f"{data['nik']}.png")
        qr.save(qr_img_path)

        pdf = FPDF('L', 'mm', (54, 85.6)) 
        pdf.set_auto_page_break(False); pdf.set_margins(0, 0, 0); pdf.add_page()
        
        # Background
        pdf.set_fill_color(15, 23, 42); pdf.rect(0, 0, 85.6, 54, 'F')
        # Header
        pdf.set_fill_color(79, 70, 229); pdf.rect(0, 0, 85.6, 13, 'F') 
        pdf.set_xy(5, 4); pdf.set_font("Arial", 'B', 15); pdf.set_text_color(255, 255, 255); pdf.cell(0, 0, "DOUZE")
        pdf.set_xy(0, 4.5); pdf.set_font("Arial", 'B', 7); pdf.set_text_color(255, 255, 255); pdf.cell(80, 0, "EMPLOYEE CARD", 0, 0, 'R')

        # Foto
        pdf.set_fill_color(255, 255, 255); pdf.rect(4.5, 15.5, 21, 21, 'F')
        if foto_path and os.path.exists(foto_path): pdf.image(foto_path, x=5, y=16, w=20, h=20)
        else:
            pdf.set_fill_color(200, 200, 200); pdf.rect(5, 16, 20, 20, 'F')
            pdf.set_xy(5, 26); pdf.set_font("Arial", '', 5); pdf.set_text_color(0,0,0); pdf.cell(20, 0, "NO PHOTO", 0, 0, 'C')
        
        pdf.image(qr_img_path, x=7, y=38, w=16, h=16)

        # Data
        base_x = 30
        pdf.set_xy(base_x, 19); pdf.set_font("Arial", 'B', 13); pdf.set_text_color(255, 255, 255); pdf.cell(0, 0, data['nama'][:20].upper())
        pdf.set_xy(base_x, 24.5); pdf.set_font("Arial", 'B', 9); pdf.set_text_color(129, 140, 248); pdf.cell(0, 0, str(data.get('jabatan','STAFF')).upper())
        pdf.set_draw_color(100, 116, 139); pdf.set_line_width(0.2); pdf.line(base_x, 28, 80, 28)

        pdf.set_font("Arial", '', 8); pdf.set_text_color(203, 213, 225)
        
        y_row1 = 33; pdf.set_xy(base_x, y_row1)
        pdf.set_font("Arial", 'B', 8); pdf.set_text_color(148, 163, 184); pdf.write(0, "ID: "); pdf.set_font("Arial", '', 8); pdf.set_text_color(255, 255, 255); pdf.write(0, f"{data['nik']}   ")
        pdf.set_font("Arial", 'B', 8); pdf.set_text_color(148, 163, 184); pdf.write(0, "Sex: "); pdf.set_font("Arial", '', 8); pdf.set_text_color(255, 255, 255); pdf.write(0, f"{'M' if data.get('gender') == 'Laki-laki' else 'F'}   ")
        pdf.set_font("Arial", 'B', 8); pdf.set_text_color(148, 163, 184); pdf.write(0, "Age: "); pdf.set_font("Arial", '', 8); pdf.set_text_color(255, 255, 255); pdf.write(0, f"{age}")

        pdf.set_xy(base_x, 39); pdf.set_font("Arial", 'B', 8); pdf.set_text_color(148, 163, 184); pdf.write(0, "Telp: "); pdf.set_font("Arial", '', 8); pdf.set_text_color(255, 255, 255); pdf.write(0, f"{data.get('telp','-')}")
        pdf.set_xy(base_x, 45); pdf.set_font("Arial", 'B', 8); pdf.set_text_color(148, 163, 184); pdf.write(0, "Email: ")
        email = str(data.get('email','-')); pdf.set_font("Arial", '', 6 if len(email) > 25 else 8); pdf.set_text_color(255, 255, 255); pdf.write(0, email)

        pdf.set_fill_color(79, 70, 229); pdf.rect(0, 52.5, 85.6, 1.5, 'F')
        
        nama_file = f"IDCard_{data['nik']}.pdf"
        fp = os.path.join(FOLDERS['card'], nama_file)
        pdf.output(fp)
        return True, fp
    except Exception as e: return False, str(e)

# --- LAPORAN ABSENSI EXCEL (MODIFIKASI) ---
def export_absensi_excel(start_date, end_date):
    try:
        conn = sqlite3.connect(DATABASE_NAME)
        # QUERY SUDAH ADA KOLOM CATATAN
        q = f"""
            SELECT k.nik AS NIK, k.nama AS Nama, j.nama_jabatan AS Jabatan,
                a.tanggal AS Tanggal, a.waktu_masuk AS 'Jam Masuk', a.waktu_keluar AS 'Jam Pulang',
                a.catatan AS 'Status Kehadiran'
            FROM absensi a JOIN karyawan k ON a.id_karyawan = k.id
            LEFT JOIN jabatan j ON k.id_jabatan = j.id
            WHERE a.tanggal BETWEEN '{start_date}' AND '{end_date}'
            ORDER BY a.tanggal DESC, k.nama ASC
        """
        df = pd.read_sql_query(q, conn)
        if df.empty: conn.close(); return False, "Tidak ada data absensi."
        
        nama_file = f"Laporan_Absensi_{start_date}_sd_{end_date}.xlsx"
        fp = os.path.join(FOLDERS['excel'], nama_file)
        
        df.to_excel(fp, index=False); conn.close()
        return True, fp
    except Exception as e: return False, str(e)