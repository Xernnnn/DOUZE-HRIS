import sqlite3
import datetime
import hashlib 

DB_NAME = 'sim_karyawan.db'

def run_query(query, args=(), fetch_one=False, fetch_all=False, commit=False):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    result = None
    try:
        c.execute(query, args)
        if commit:
            conn.commit()
            result = True
        if fetch_one:
            result = c.fetchone()
        if fetch_all:
            result = c.fetchall()
    except sqlite3.Error as e:
        print(f"Database Error: {e}")
        result = False
    finally:
        conn.close()
    return result

# --- FITUR KEAMANAN ---
def hash_password(password):
    return hashlib.sha256(str(password).encode()).hexdigest()

def setup_database():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY, password TEXT, level TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS jabatan (
                id INTEGER PRIMARY KEY AUTOINCREMENT, nama_jabatan TEXT)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS karyawan (
                id INTEGER PRIMARY KEY AUTOINCREMENT, 
                nik TEXT UNIQUE, nama TEXT, gender TEXT, no_telepon TEXT, 
                email TEXT, tanggal_lahir TEXT, id_jabatan INTEGER, alamat TEXT,
                foto_profil TEXT,
                FOREIGN KEY(id_jabatan) REFERENCES jabatan(id))''')
                
    # UPDATE: Tabel Absensi dengan kolom 'catatan'
    c.execute('''CREATE TABLE IF NOT EXISTS absensi (
                id INTEGER PRIMARY KEY AUTOINCREMENT, id_karyawan INTEGER, 
                tanggal TEXT, waktu_masuk TEXT, waktu_keluar TEXT,
                catatan TEXT,
                FOREIGN KEY(id_karyawan) REFERENCES karyawan(id))''')
                
    c.execute('''CREATE TABLE IF NOT EXISTS cuti (
                id INTEGER PRIMARY KEY AUTOINCREMENT, id_karyawan INTEGER, 
                jenis TEXT, tanggal_ajuan TEXT, mulai TEXT, selesai TEXT, 
                alasan TEXT, status TEXT DEFAULT 'Pending')''')
    c.execute('''CREATE TABLE IF NOT EXISTS gaji (
                id INTEGER PRIMARY KEY AUTOINCREMENT, id_karyawan INTEGER, 
                tanggal TEXT, gaji_pokok INTEGER, tunjangan INTEGER, 
                potongan INTEGER, total INTEGER)''')
    c.execute('''CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT, 
                waktu TEXT, user TEXT, aksi TEXT)''')
    # --- TAMBAHAN: TABEL PENGUMUMAN ---
    c.execute('''CREATE TABLE IF NOT EXISTS pengumuman (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                judul TEXT,
                isi TEXT,
                penulis TEXT,
                tanggal TEXT)''')

    try:
        c.execute("SELECT foto_profil FROM karyawan LIMIT 1")
    except sqlite3.OperationalError:
        try: c.execute("ALTER TABLE karyawan ADD COLUMN foto_profil TEXT")
        except: pass

    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        pass_hash = hash_password('admin') 
        c.execute("INSERT INTO users VALUES ('admin', ?, 'Admin')", (pass_hash,))
    conn.commit(); conn.close()

# --- USER & AUTH ---
def verify_user(u, p):
    p_hash = hash_password(p)
    return run_query("SELECT username, level FROM users WHERE username=? AND password=?", (u, p_hash), fetch_one=True)

def reset_password_verification(username, tgl_lahir, new_password):
    q_check = "SELECT id FROM karyawan WHERE nik=? AND tanggal_lahir=?"
    res = run_query(q_check, (username, tgl_lahir), fetch_one=True)
    if res:
        new_pass_hash = hash_password(new_password)
        run_query("UPDATE users SET password=? WHERE username=?", (new_pass_hash, username), commit=True)
        return True
    return False

# --- DATA MANAGEMENT ---
def get_all_jabatan(): return run_query("SELECT * FROM jabatan", fetch_all=True)
def get_total_jabatan_count(): 
    r = run_query("SELECT count(*) FROM jabatan", fetch_one=True)
    return r[0] if r else 0
def insert_jabatan(nama): return run_query("INSERT INTO jabatan (nama_jabatan) VALUES (?)", (nama,), commit=True)
def delete_jabatan(id): return run_query("DELETE FROM jabatan WHERE id=?", (id,), commit=True)

def get_total_karyawan_count():
    r = run_query("SELECT count(*) FROM karyawan", fetch_one=True)
    return r[0] if r else 0
def get_all_karyawan_with_jabatan():
    return run_query("SELECT k.id, k.nik, k.nama, k.gender, k.no_telepon, k.email, k.tanggal_lahir, j.nama_jabatan, k.alamat, k.id_jabatan, k.foto_profil FROM karyawan k LEFT JOIN jabatan j ON k.id_jabatan = j.id", fetch_all=True)
def get_karyawan_by_nik(nik): return run_query("SELECT id, nama FROM karyawan WHERE nik=?", (nik,), fetch_one=True)

def insert_karyawan(nik, nama, gender, telp, email, tgl_lahir, id_jab, alamat):
    q = "INSERT INTO karyawan (nik, nama, gender, no_telepon, email, tanggal_lahir, id_jabatan, alamat) VALUES (?, ?, ?, ?, ?, ?, ?, ?)"
    if run_query(q, (nik, nama, gender, telp, email, tgl_lahir, id_jab, alamat), commit=True):
        def_pass = hash_password('123456')
        run_query("INSERT OR IGNORE INTO users (username, password, level) VALUES (?, ?, ?)", (nik, def_pass, 'User'), commit=True)
        return True
    return False

def update_karyawan(kid, nik, nama, gender, telp, email, tgl_lahir, id_jab, alamat):
    q = "UPDATE karyawan SET nik=?, nama=?, gender=?, no_telepon=?, email=?, tanggal_lahir=?, id_jabatan=?, alamat=? WHERE id=?"
    return run_query(q, (nik, nama, gender, telp, email, tgl_lahir, id_jab, alamat, kid), commit=True)

def delete_karyawan(kid):
    nik = run_query("SELECT nik FROM karyawan WHERE id=?", (kid,), fetch_one=True)
    if nik: run_query("DELETE FROM users WHERE username=?", (nik[0],), commit=True)
    return run_query("DELETE FROM karyawan WHERE id=?", (kid,), commit=True)

def update_foto_profil(id_karyawan, path_foto):
    return run_query("UPDATE karyawan SET foto_profil=? WHERE id=?", (path_foto, id_karyawan), commit=True)
def get_foto_profil(id_karyawan):
    res = run_query("SELECT foto_profil FROM karyawan WHERE id=?", (id_karyawan,), fetch_one=True)
    return res[0] if res else None

# --- STATISTIK ---
def get_detailed_absensi_stats():
    tgl = datetime.date.today().strftime("%Y-%m-%d")
    total_karyawan = get_total_karyawan_count()
    res_kerja = run_query("SELECT count(*) FROM absensi WHERE tanggal=? AND waktu_masuk IS NOT NULL AND waktu_keluar IS NULL", (tgl,), fetch_one=True)
    sedang_kerja = res_kerja[0] if res_kerja else 0
    res_pulang = run_query("SELECT count(*) FROM absensi WHERE tanggal=? AND waktu_keluar IS NOT NULL", (tgl,), fetch_one=True)
    sudah_pulang = res_pulang[0] if res_pulang else 0
    belum_hadir = total_karyawan - (sedang_kerja + sudah_pulang)
    if belum_hadir < 0: belum_hadir = 0 
    return total_karyawan, sedang_kerja, sudah_pulang, belum_hadir

def get_karyawan_count_by_jabatan():
    res = run_query("SELECT j.nama_jabatan, COUNT(k.id) FROM jabatan j LEFT JOIN karyawan k ON j.id = k.id_jabatan GROUP BY j.nama_jabatan", fetch_all=True)
    return {r[0]: r[1] for r in res} if res else {}

def get_gender_stats():
    res = run_query("SELECT gender, COUNT(*) FROM karyawan GROUP BY gender", fetch_all=True)
    stats = {'Laki-laki': 0, 'Perempuan': 0}
    if res:
        for r in res:
            stats[r[0]] = r[1]
    return stats

def get_age_stats():
    res = run_query("SELECT tanggal_lahir FROM karyawan", fetch_all=True)
    stats = {'<25 Thn': 0, '25-35 Thn': 0, '36-50 Thn': 0, '>50 Thn': 0}
    if res:
        today = datetime.date.today()
        for r in res:
            try:
                dob = datetime.datetime.strptime(r[0], "%Y-%m-%d").date()
                age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
                if age < 25: stats['<25 Thn'] += 1
                elif 25 <= age <= 35: stats['25-35 Thn'] += 1
                elif 36 <= age <= 50: stats['36-50 Thn'] += 1
                else: stats['>50 Thn'] += 1
            except: pass 
    return stats

# --- ABSENSI (MODIFIKASI LOGIKA WAKTU) ---
def insert_absensi(id_karyawan, tipe):
    tgl = datetime.date.today().strftime("%Y-%m-%d")
    now = datetime.datetime.now().strftime("%H:%M:%S")
    
    JAM_MASUK_LIMIT = "08:00:00"
    JAM_PULANG_LIMIT = "18:00:00" 

    exist = run_query("SELECT id, waktu_masuk, waktu_keluar, catatan FROM absensi WHERE id_karyawan=? AND tanggal=?", (id_karyawan, tgl), fetch_one=True)
    
    if tipe == 'masuk':
        if exist: return "sudah_absen"
        
        status_catatan = "Tepat Waktu"
        if now > JAM_MASUK_LIMIT:
            status_catatan = "Terlambat"
            
        run_query("INSERT INTO absensi (id_karyawan, tanggal, waktu_masuk, catatan) VALUES (?, ?, ?, ?)", 
                  (id_karyawan, tgl, now, status_catatan), commit=True)
        return f"sukses_masuk|{status_catatan}" 
        
    elif tipe == 'keluar':
        if not exist: return "belum_masuk"
        if exist[2]: return "sudah_pulang"
        
        catatan_lama = exist[3] if exist[3] else "Tepat Waktu"
        catatan_baru = catatan_lama
        
        if now > JAM_PULANG_LIMIT:
            if "Lembur" not in catatan_lama:
                catatan_baru += ", Lembur"
        
        run_query("UPDATE absensi SET waktu_keluar=?, catatan=? WHERE id=?", (now, catatan_baru, exist[0]), commit=True)
        return f"sukses_pulang|{catatan_baru}"

def insert_pengajuan(id_karyawan, jenis, mulai, selesai, alasan):
    tgl_ajuan = datetime.date.today().strftime("%Y-%m-%d")
    return run_query("INSERT INTO cuti (id_karyawan, jenis, tanggal_ajuan, mulai, selesai, alasan, status) VALUES (?, ?, ?, ?, ?, ?, 'Pending')", 
                     (id_karyawan, jenis, tgl_ajuan, mulai, selesai, alasan), commit=True)
def get_pengajuan_by_user(id_karyawan): return run_query("SELECT * FROM cuti WHERE id_karyawan=? ORDER BY id DESC", (id_karyawan,), fetch_all=True)
def get_all_pengajuan_pending():
    q = "SELECT c.id, k.nama, c.jenis, c.mulai, c.selesai, c.alasan, c.status FROM cuti c JOIN karyawan k ON c.id_karyawan = k.id WHERE c.status='Pending' ORDER BY c.id DESC"
    return run_query(q, fetch_all=True)
def update_status_pengajuan(id_cuti, status): return run_query("UPDATE cuti SET status=? WHERE id=?", (status, id_cuti), commit=True)

# --- GAJI ---
def insert_gaji(kid, g, t, p, tot):
    tgl = datetime.date.today().strftime("%Y-%m-%d")
    return run_query("INSERT INTO gaji (id_karyawan, tanggal, gaji_pokok, tunjangan, potongan, total) VALUES (?, ?, ?, ?, ?, ?)", (kid, tgl, g, t, p, tot), commit=True)
def get_all_gaji_history():
    return run_query("SELECT g.id, k.nama, g.tanggal, g.gaji_pokok, g.tunjangan, g.potongan, g.total, k.nik, j.nama_jabatan FROM gaji g JOIN karyawan k ON g.id_karyawan=k.id LEFT JOIN jabatan j ON k.id_jabatan=j.id ORDER BY g.tanggal DESC", fetch_all=True)
def get_gaji_detail(id_gaji):
    # Mengambil rincian gaji pokok, tunjangan, dan potongan berdasarkan ID
    return run_query("SELECT gaji_pokok, tunjangan, potongan FROM gaji WHERE id=?", (id_gaji,), fetch_one=True)

# --- LOGS (UPDATED) ---
def add_log(user, aksi):
    waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    run_query("INSERT INTO logs (waktu, user, aksi) VALUES (?, ?, ?)", (waktu, user, aksi), commit=True)

# Update: Ambil ID juga untuk keperluan hapus
def get_all_logs(): 
    return run_query("SELECT id, waktu, user, aksi FROM logs ORDER BY id DESC", fetch_all=True)

# BARU: Hapus satu log spesifik
def delete_log(log_id):
    return run_query("DELETE FROM logs WHERE id=?", (log_id,), commit=True)

# BARU: Hapus SEMUA log (Clear History)
def clear_all_logs():
    return run_query("DELETE FROM logs", commit=True)

# --- FITUR PENGUMUMAN ---
def insert_pengumuman(judul, isi, penulis):
    # Format tanggal: "17 Nov 2025 15:30"
    now = datetime.datetime.now()
    tgl_str = now.strftime("%d %b %Y %H:%M")
    return run_query("INSERT INTO pengumuman (judul, isi, penulis, tanggal) VALUES (?, ?, ?, ?)", 
                     (judul, isi, penulis, tgl_str), commit=True)

def get_all_pengumuman():
    # Ambil data urut dari yang terbaru (DESC)
    return run_query("SELECT * FROM pengumuman ORDER BY id DESC", fetch_all=True)

def delete_pengumuman(id_p):
    return run_query("DELETE FROM pengumuman WHERE id=?", (id_p,), commit=True)