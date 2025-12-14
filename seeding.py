import sqlite3
import random
import datetime
import hashlib

DB_NAME = 'sim_karyawan.db'

# --- LIST NAMA INDONESIA PROFESIONAL ---
FIRST_NAMES = [
    "Aditya", "Agus", "Ahmad", "Aisyah", "Alif", "Amalia", "Andi", "Anita", "Anwar", "Arief",
    "Ayu", "Bagus", "Bambang", "Bayu", "Budi", "Cahya", "Chandra", "Citra", "Dedi", "Dewi",
    "Dian", "Dimas", "Dina", "Dwi", "Eka", "Eko", "Endah", "Fajar", "Farhan", "Fauzan",
    "Fitri", "Galih", "Gita", "Gunawan", "Hadi", "Hana", "Hendra", "Heru", "Ika", "Imam",
    "Indah", "Indra", "Irfan", "Joko", "Kartika", "Kurniawan", "Lestari", "Lia", "Linda", "Mamat",
    "Maya", "Mega", "Muhammad", "Nadia", "Nanda", "Nia", "Nina", "Novita", "Nur", "Oscar",
    "Pratiwi", "Putra", "Putri", "Rahmat", "Rahma", "Rina", "Rini", "Rizky", "Rudi", "Ryan",
    "Sari", "Satria", "Setiawan", "Siti", "Sri", "Suharto", "Surya", "Susanti", "Syahrul", "Taufik",
    "Tia", "Tono", "Tri", "Utami", "Vina", "Wahyu", "Wawan", "Winda", "Yanti", "Yanto",
    "Yoga", "Yudha", "Yulia", "Yusuf", "Zainal", "Zara", "Zulfikar", "Samuel", "Raja", "Glenn"
]

LAST_NAMES = [
    "Aditama", "Akbar", "Alfian", "Anggara", "Ardiansyah", "Basuki", "Budiman", "Cahyono", "Darmawan", "Effendi",
    "Fauzi", "Firmansyah", "Gunawan", "Hakim", "Hidayat", "Irawan", "Ismail", "Jaya", "Kartono", "Kusuma",
    "Lesmana", "Mahendra", "Mulyana", "Nasution", "Nugraha", "Nugroho", "Pangestu", "Permadi", "Permana", "Pradana",
    "Prasetyo", "Pratama", "Purnomo", "Putra", "Rahardjo", "Rahman", "Ramadhan", "Riyadi", "Rosidi", "Santoso",
    "Saputra", "Sari", "Setiawan", "Siregar", "Subagyo", "Suharto", "Sulistyo", "Supriyadi", "Susanto", "Syaifuddin",
    "Tanjung", "Utama", "Wibowo", "Wibisono", "Wijaya", "Winata", "Yulian", "Yusuf", "Zainuddin", "Rudolf", "Kiroyan"
]

CITIES = ["Jakarta Selatan", "Jakarta Pusat", "Bandung", "Surabaya", "Tangerang", "Bekasi", "Depok", "Bogor", "Semarang", "Yogyakarta", "Medan", "Makassar", "Denpasar", "Manado"]

def hash_password(password):
    return hashlib.sha256(str(password).encode()).hexdigest()

def get_random_date(start_year, end_year):
    start = datetime.date(start_year, 1, 1)
    end = datetime.date(end_year, 12, 31)
    return start + datetime.timedelta(days=random.randint(0, (end - start).days))

def run_seeding():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    print("🚀 MEMULAI GENERATOR DATA FULL (100 KARYAWAN + LOGS)...")
    
    # 1. BERSIHKAN DATA LAMA
    tables = ['absensi', 'gaji', 'cuti', 'users', 'karyawan', 'jabatan', 'pengumuman', 'logs']
    for t in tables:
        c.execute(f"DELETE FROM {t}")
        c.execute(f"DELETE FROM sqlite_sequence WHERE name='{t}'")
    print("🧹 Database lama dibersihkan.")

    # 2. BUAT STRUKTUR JABATAN & GAJI
    jabatan_map = [
        ("Chief Executive Officer", 25000000, 35000000), 
        ("General Manager", 15000000, 20000000),         
        ("HR Manager", 12000000, 15000000),              
        ("IT Manager", 13000000, 18000000),              
        ("Senior Supervisor", 9000000, 11000000),        
        ("Senior Developer", 8000000, 12000000),         
        ("Accounting Staff", 6000000, 8000000),          
        ("Marketing Executive", 5500000, 7500000),       
        ("HR Staff", 5000000, 7000000),                  
        ("IT Support", 5000000, 7000000),                
        ("General Affair", 4500000, 6000000)             
    ]
    
    jabatan_ids = {} 
    for idx, (name, min_g, max_g) in enumerate(jabatan_map, 1):
        c.execute("INSERT INTO jabatan (nama_jabatan) VALUES (?)", (name,))
        jabatan_ids[idx] = {'name': name, 'min': min_g, 'max': max_g}
    
    print("✅ Jabatan & Struktur Gaji dibuat.")

    # 3. GENERATE 100 KARYAWAN
    roles_distribution = []
    roles_distribution.append(1) # CEO
    roles_distribution.extend([2, 3, 4]) # Managers
    roles_distribution.extend([5] * 6) # Supervisors
    roles_distribution.extend([6] * 10) # Developers
    for _ in range(80): roles_distribution.append(random.randint(7, 11)) # Staff
    
    karyawan_ids = []
    
    print("🔄 Sedang membuat 100 Data Karyawan...")
    start_nik = 1001
    pass_hash_user = hash_password("123456")
    pass_hash_admin = hash_password("admin")
    
    # Admin Account
    c.execute("INSERT INTO users (username, password, level) VALUES (?, ?, ?)", ('admin', pass_hash_admin, 'Admin'))

    for i, j_id in enumerate(roles_distribution):
        nik = str(start_nik + i)
        gender = random.choice(["Laki-laki", "Perempuan"])
        fname = random.choice(FIRST_NAMES)
        lname = random.choice(LAST_NAMES)
        full_name = f"{fname} {lname}"
        telp = f"08{random.randint(11, 99)}{random.randint(10000000, 99999999)}"
        email = f"{fname.lower()}.{lname.lower()}@douze-corp.com"
        
        if j_id <= 4: year = random.randint(1975, 1985)
        elif j_id <= 6: year = random.randint(1986, 1995)
        else: year = random.randint(1996, 2003)
        tgl_lahir = get_random_date(year, year).strftime("%Y-%m-%d")
        alamat = f"Jl. {random.choice(['Merdeka', 'Sudirman', 'Gatot Subroto', 'Rasuna Said'])} No. {random.randint(1, 200)}, {random.choice(CITIES)}"
        
        c.execute("INSERT INTO karyawan (nik, nama, gender, no_telepon, email, tanggal_lahir, id_jabatan, alamat, foto_profil) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                  (nik, full_name, gender, telp, email, tgl_lahir, j_id, alamat, None))
        
        kid = c.lastrowid
        karyawan_ids.append({'id': kid, 'jabatan_id': j_id, 'nama': full_name, 'nik': nik})
        
        level = 'Admin' if j_id <= 4 else 'User'
        c.execute("INSERT INTO users (username, password, level) VALUES (?, ?, ?)", (nik, pass_hash_user, level))

    # 4. GENERATE ABSENSI (30 Hari Terakhir)
    print("📅 Mengisi Log Absensi...")
    today = datetime.date.today()
    
    for day_offset in range(30, -1, -1):
        curr_date = today - datetime.timedelta(days=day_offset)
        if curr_date.weekday() >= 5: continue
        
        tgl_str = curr_date.strftime("%Y-%m-%d")
        
        for emp in karyawan_ids:
            if random.random() > 0.95: continue 
            
            is_late = random.random() > 0.8
            if is_late: h_in, m_in, catatan = 8, random.randint(1, 59), "Terlambat"
            else: h_in, m_in, catatan = 7, random.randint(30, 59), "Tepat Waktu"
            
            is_lembur = random.random() > 0.9
            if is_lembur: h_out, catatan = random.randint(18, 21), catatan + ", Lembur"
            else: h_out = 17
            m_out = random.randint(0, 59)
            
            waktu_masuk = f"{h_in:02d}:{m_in:02d}:00"
            waktu_keluar = f"{h_out:02d}:{m_out:02d}:00"
            
            # Khusus HARI INI: 30% masih kerja (belum pulang)
            if day_offset == 0 and random.random() > 0.7:
                waktu_keluar = None 
            
            c.execute("INSERT INTO absensi (id_karyawan, tanggal, waktu_masuk, waktu_keluar, catatan) VALUES (?, ?, ?, ?, ?)", 
                      (emp['id'], tgl_str, waktu_masuk, waktu_keluar, catatan))

    # 5. GENERATE GAJI
    print("💰 Menghitung Gaji Karyawan...")
    tgl_gaji = today.strftime("%Y-%m-%d")
    for emp in karyawan_ids:
        j_range = jabatan_ids[emp['jabatan_id']]
        gapok = random.randint(j_range['min'], j_range['max'])
        tunjangan = int(gapok * random.uniform(0.1, 0.2))
        potongan = int(gapok * 0.03) 
        if random.random() > 0.8: potongan += 100000
        total = gapok + tunjangan - potongan
        
        c.execute("INSERT INTO gaji (id_karyawan, tanggal, gaji_pokok, tunjangan, potongan, total) VALUES (?, ?, ?, ?, ?, ?)",
                  (emp['id'], tgl_gaji, gapok, tunjangan, potongan, total))

    # 6. GENERATE PENGAJUAN CUTI
    print("📝 Membuat Data Cuti...")
    reasons = ["Sakit Demam", "Acara Keluarga", "Cuti Tahunan", "Istri Melahirkan", "Wisuda Adik"]
    statuses = ["Pending", "Disetujui", "Ditolak"]
    for _ in range(15):
        emp = random.choice(karyawan_ids)
        jenis = random.choice(["Sakit", "Izin", "Cuti Tahunan"])
        reason = random.choice(reasons)
        status = random.choice(statuses)
        d_start = get_random_date(today.year, today.year)
        d_end = d_start + datetime.timedelta(days=random.randint(1, 3))
        c.execute("INSERT INTO cuti (id_karyawan, jenis, tanggal_ajuan, mulai, selesai, alasan, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (emp['id'], jenis, today.strftime("%Y-%m-%d"), d_start.strftime("%Y-%m-%d"), d_end.strftime("%Y-%m-%d"), reason, status))

    # 7. PENGUMUMAN
    print("📢 Memposting Pengumuman...")
    notices = [
        ("UPDATE SISTEM HRIS v1.0", "Sistem DOUZE HRIS telah diperbarui. Mohon update password anda.", "IT Manager"),
        ("LIBUR HARI RAYA", "Diberitahukan bahwa kantor libur pada tanggal 25 Desember.", "HRD"),
        ("DEADLINE PROYEK Q4", "Seluruh tim harap menyelesaikan laporan akhir tahun minggu ini.", "General Manager")
    ]
    for n in notices:
        tgl_post = (datetime.datetime.now() - datetime.timedelta(hours=random.randint(1, 48))).strftime("%d %b %Y %H:%M")
        c.execute("INSERT INTO pengumuman (judul, isi, penulis, tanggal) VALUES (?, ?, ?, ?)", (n[0], n[1], n[2], tgl_post))

    # ====================================================
    # 8. GENERATE LOG AKTIVITAS (SUPAYA RIWAYAT RAMAI)
    # ====================================================
    print("🕵️ Mengisi Riwayat Log Aktivitas...")
    
    log_activities = [
        "Login berhasil",
        "Absen MASUK Berhasil",
        "Absen PULANG Berhasil",
        "Mengubah Password",
        "Melihat Slip Gaji",
        "Mengajukan Cuti",
        "Logout dari sistem"
    ]

    # Log Admin (Pagi ini)
    c.execute("INSERT INTO logs (waktu, user, aksi) VALUES (?, ?, ?)", (f"{today} 07:00:05", "admin", "Login berhasil"))
    c.execute("INSERT INTO logs (waktu, user, aksi) VALUES (?, ?, ?)", (f"{today} 07:15:22", "admin", "Melakukan Approval Cuti"))

    # Log Karyawan (Random hari ini)
    for _ in range(150): # Buat 150 log acak
        emp = random.choice(karyawan_ids) # Ambil random karyawan
        aksi = random.choice(log_activities)
        
        # Random jam hari ini (07:00 - 20:00)
        h = random.randint(7, 20)
        m = random.randint(0, 59)
        s = random.randint(0, 59)
        waktu_log = f"{today} {h:02d}:{m:02d}:{s}"
        
        # Insert ke tabel logs menggunakan NIK
        c.execute("INSERT INTO logs (waktu, user, aksi) VALUES (?, ?, ?)", 
                  (waktu_log, emp['nik'], aksi))

    conn.commit()
    conn.close()
    print("\n✨ SUKSES! DATA DUMMY 100 KARYAWAN + LOGS BERHASIL DIBUAT ✨")
    print(f"Login Admin: admin / admin")
    print(f"Login User: {start_nik} / 123456")

if __name__ == "__main__":
    run_seeding()