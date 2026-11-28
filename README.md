# Azripro ONE — Manajemen Proyek (Gantt Chart), Purchase Order & Invoice

Aplikasi web manajemen finansial dan operasional studio modern bergaya **"Cozy & Warm Studio"** (dual theme: Oatmeal & Espresso) yang dibangun dengan arsitektur bersih, modular, pemisahan *business logic*, dan siap di-deploy ke VPS menggunakan Docker.

---

## 🌟 Fitur Utama

1. **Dashboard Eksekutif Dinamis:**
   - 4 Kartu KPI real-time (Nilai Proyek Aktif, Invoice Lunas, Tagihan Menunggu / Jatuh Tempo, Total PO Berjalan).
   - Grafik interaktif Arus Kas 6 Bulan Terakhir (Pemasukan vs Pengeluaran PO) dengan tooltip hover presisi.
   - Daftar tagihan jatuh tempo & ringkasan proyek aktif berjalan.
   - Sinkronisasi otomatis KPI tanpa reload halaman via event HTMX (`HX-Trigger: invoicePaid`).

2. **Proyek (Tabel Gantt Chart Interaktif):**
   - Kolom kiri *sticky* (Nama Proyek & Klien, Status, Nilai Kontrak, Progres %).
   - Area timeline horizontal scrollable dengan header Bulan & Minggu.
   - Mode zoom toggle: **Mingguan** & **Bulanan**.
   - Penanda vertikal **Hari Ini (Today Indicator)**.
   - Tooltip detail melayang saat hover batang Gantt.
   - Klik baris/batang membuka modal edit proyek dengan slider progres live via HTMX.

3. **Purchase Order (PO):**
   - Filter status dinamis (Draft, Dikirim, Disetujui, Selesai, Dibatalkan).
   - Ubah status PO secara langsung (*inline*) tanpa reload via HTMX.
   - Modal Buat PO dengan baris item dinamis (tambah/hapus baris) + toggle PPN 11% otomatis dihitung secara real-time.
   - Halaman Preview & Cetak Dokumen Resmi ber-kop surat **Azripro ONE**.
   - Ekspor PDF siap cetak dengan WeasyPrint.

4. **Invoice & Penagihan:**
   - Ringkasan strip penagihan (Total Ditagih, Sudah Lunas, Menunggu/Jatuh Tempo).
   - Modal Buat Invoice yang otomatis mengisi data klien saat Proyek dipilih + baris item dinamis + kalkulasi PPN 11%.
   - Tombol **Tandai Lunas** via HTMX yang langsung mengubah status secara inline dan memperbarui KPI Dashboard.
   - Preview & Download PDF dengan rekening transfer bank resmi perusahaan (Bank Mandiri & Bank BCA).

5. **Pengaturan Perusahaan (Company Settings):**
   - Kustomisasi dinamis nama brand tampilan, nama badan hukum (PT), tagline, alamat studio, telepon & email resmi.
   - Pengaturan nomor NPWP dan nomor rekening bank transfer resmi perusahaan (Bank Mandiri & Bank BCA) beserta nama pemilik rekening.
   - Pengaturan pejabat penandatangan dokumen resmi (Nama & Jabatan Direktur).
   - Seluruh perubahan data langsung tersinkronisasi seketika ke seluruh aplikasi, header, sidebar, kop surat, dan cetakan PDF invoice & PO.

6. **Manajemen Pengguna (User Management):**
   - Daftar seluruh anggota tim beserta username, email, peran, dan status akun.
   - Tambah pengguna baru dengan pemilihan peran (**Admin** / **Staff**) dan kata sandi terenkripsi aman (`pbkdf2:sha256`).
   - Modal edit informasi pengguna & reset kata sandi via HTMX.
   - Toggle status aktif/nonaktif akun dan penghapusan pengguna dengan proteksi akun aktif diri sendiri.

7. **Sistem Desain "Cozy & Warm Studio":**
   - Toggle tema **Oatmeal (Terang Hangat)** dan **Espresso (Gelap Hangat)** tersimpan di `localStorage`.
   - Tipografi Google Fonts: **Fraunces** (display/heading) & **Plus Jakarta Sans** (UI & tabel angka tabular).
   - Monogram geometris **Azripro ONE** di sidebar dan kop dokumen resmi.

---

## 🏗️ Tech Stack & Arsitektur

- **Backend:** Python 3.11+, Flask (Application Factory pattern `create_app`), Flask-SQLAlchemy, Flask-Migrate, Flask-Login, Flask-WTF (CSRF Protection terintegrasi dengan header HTMX).
- **Database:** PostgreSQL (produksi) dengan fallback otomatis ke SQLite lokal jika `DATABASE_URL` tidak diset.
- **Frontend:** Jinja2 Templates + Tailwind CSS + Vanilla CSS + **HTMX** (interaksi dinamis & swap partials) + **Alpine.js** (reaktivitas UI, kalkulasi harga lokal).
- **PDF Export:** WeasyPrint (render HTML preview ke file PDF A4 standar percetakan).
- **Deployment:** Docker, Gunicorn multi-workers, Docker Compose (Web + PostgreSQL 15).

---

## 📂 Struktur Proyek

```text
Azripro_One/
├── app/
│   ├── __init__.py           # Application Factory & custom Jinja filters
│   ├── config.py             # Konfigurasi database & environment
│   ├── extensions.py         # Inisialisasi SQLAlchemy, Migrate, LoginManager, CSRF
│   ├── models/               # Model database dengan tipe NUMERIC(15, 2) & Audit Trail
│   │   ├── __init__.py       # AuditMixin (created_at, updated_at, created_by)
│   │   ├── user.py           # User & autentikasi
│   │   ├── project.py        # Proyek & status
│   │   ├── po.py             # PurchaseOrder & POItem
│   │   └── invoice.py        # Invoice & InvoiceItem
│   ├── services/             # Business Logic terpisah dari Route
│   │   ├── __init__.py
│   │   ├── finance_service.py # Kalkulasi subtotal, PPN 11%, format Rupiah (Decimal)
│   │   ├── number_generator.py# Generator nomor otomatis (PO/AZP/..., INV/AZP/...)
│   │   ├── kpi_service.py    # Kalkulasi 4 KPI Dashboard & arus kas 6 bulan
│   │   └── pdf_service.py    # WeasyPrint PDF renderer dengan graceful fallback
│   ├── routes/               # Blueprints Flask
│   │   ├── auth.py           # Login & logout
│   │   ├── dashboard.py      # Dashboard & KPI endpoint
│   │   ├── projects.py       # Gantt Chart, filter, modal CRUD, progress slider
│   │   ├── po.py             # PO list, inline status, create, preview, PDF
│   │   └── invoices.py       # Invoice list, mark paid HTMX, create, preview, PDF
│   └── templates/            # Layouts & partials HTMX
│       ├── base.html         # Base template (Theme switcher, HTMX CSRF, Sidebar, Topbar)
│       ├── auth/login.html   # Halaman masuk
│       ├── dashboard/        # Dashboard view & partials
│       ├── projects/         # Gantt Chart views & modals
│       ├── po/               # PO views, modals & preview
│       ├── invoices/         # Invoice views, modals & preview
│       └── pdf/              # Template cetak PDF (A4 letterhead resmi)
├── seed.py                   # Seeder data realistis Indonesia (6 proyek, PO, Invoice)
├── run.py                    # Entrypoint aplikasi lokal
├── Dockerfile                # Image container dengan dependencies Pango/Cairo WeasyPrint
├── docker-compose.yml        # Orchestration Flask + Gunicorn + PostgreSQL
├── requirements.txt          # Daftar dependencies Python
├── .env.example              # Contoh variabel environment
└── README.md
```

---

## ⚡ Panduan Instalasi & Menjalankan

### Cara 1: Menggunakan Docker Compose (Direkomendasikan untuk VPS / Produksi)

1. Clone repositori atau salin folder ke server:
   ```bash
   cd Azripro_One
   ```

2. Buat file `.env` dari contoh:
   ```bash
   cp .env.example .env
   ```

3. Jalankan container:
   ```bash
   docker-compose up -d --build
   ```

4. Database PostgreSQL dan data demo awal akan otomatis diinisialisasi melalui seeder.
5. Buka browser pada alamat:
   ```text
   http://localhost:5000
   ```
   **Kredensial Default:**
   - **Username:** `admin`
   - **Password:** `admin123`

---

### Cara 2: Menjalankan Secara Lokal (Python Virtualenv & SQLite)

1. Buat dan aktifkan virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. Pasang dependensi:
   ```bash
   pip install -r requirements.txt
   ```

3. Jalankan script seeder untuk membuat tabel dan data demo:
   ```bash
   python seed.py
   ```

4. Jalankan server Flask:
   ```bash
   python run.py
   ```

5. Akses aplikasi di `http://127.0.0.1:5000`.

---

## 💰 Aturan Keuangan & Presisi Angka

- **Tipe Data:** Seluruh kalkulasi uang menggunakan kelas `Decimal` dengan tipe basis data `NUMERIC(15, 2)`. Dilarang keras menggunakan tipe data `Float` untuk mencegah *floating-point rounding errors*.
- **PPN Indonesia:** Dihitung sebesar 11% dengan pembulatan standard akuntansi `ROUND_HALF_UP`.
- **Format Tampilan:** Format mata uang Indonesia `Rp 1.500.000` dengan CSS font tabular `tabular-nums` agar sejajar di seluruh tabel dan dokumen.
- **Audit Trail:** Kolom `created_at`, `updated_at`, dan `created_by_id` otomatis terisi di tabel utama.

---

## 📄 Lisensi
Hak Cipta © 2026 **PT Azripro One Solusi Proyek (Azripro ONE)**.
Semua hak dilindungi undang-undang.
