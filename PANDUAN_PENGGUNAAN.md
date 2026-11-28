# 📘 Panduan Penggunaan Aplikasi — AZRIPRO ONE
> **Sistem Manajemen Proyek (Gantt Chart), Purchase Order (PO), dan Invoice Terpadu**  
> *Arsitektur: Python Flask, HTMX, Alpine.js, Tailwind CSS, WeasyPrint PDF, PostgreSQL / SQLite.*

---

## 📑 Daftar Isi
1. [Tentang Azripro ONE](#1-tentang-azripro-one)
2. [Instalasi Pertama & Setup Wizard (Blank vs Sample)](#2-instalasi-pertama--setup-wizard)
3. [Manajemen Pengguna & Hak Akses (Admin vs Staff)](#3-manajemen-pengguna--hak-akses)
4. [Pengaturan Perusahaan & Informasi Pembayaran](#4-pengaturan-perusahaan--informasi-pembayaran)
5. [Manajemen Proyek & Gantt Chart Interaktif](#5-manajemen-proyek--gantt-chart-interaktif)
6. [Purchase Order (PO) & Cetak Surat Jalan / BAST](#6-purchase-order-po--cetak-surat-jalan--bast)
7. [Invoice, Perpajakan (PPN 11%), & Cetak PDF](#7-invoice-perpajakan-ppn-11--cetak-pdf)
8. [Export Data Transaksi ke Excel / CSV](#8-export-data-transaksi-ke-excel--csv)
9. [Panduan Deployment di VPS Dokploy](#9-panduan-deployment-di-vps-dokploy)

---

## 1. Tentang Azripro ONE
**Azripro ONE** adalah aplikasi operasional bisnis berstandar enterprise yang dirancang khusus untuk kontraktor, agensi, konsultan, dan studio kreatif. Azripro ONE menghubungkan **pengerjaan proyek di lapangan** secara langsung dengan **arus kas pengadaan (PO)** dan **penagihan klien (Invoice)**.

### ✨ Karakteristik Utama
- **Presisi Finansial Tanpa Toleransi:** Menggunakan tipe data `NUMERIC(15, 2)` dan logika matematika `Decimal(ROUND_HALF_UP)`. Dilarang keras menggunakan tipe `Float` demi mencegah pembulatan selisih sepeser pun.
- **Interaksi Instan Tanpa Reload Penuh:** Didukung **HTMX** dan **Alpine.js** untuk filter pencarian, update status inline, slider progres proyek, dan modal dialog.
- **Dual Theme Cozy & Warm Studio:** Pilihan tema **Oatmeal (Terang Hangat)** dan **Espresso (Gelap Hangat)** yang tersimpan otomatis di browser (`localStorage`).
- **Ekspor Dokumen Siap Cetak:** Generator dokumen PDF resmi berstandar A4 menggunakan engine WeasyPrint.

---

## 2. Instalasi Pertama & Setup Wizard

Saat aplikasi pertama kali dijalankan (baik di server lokal maupun VPS Dokploy), sistem akan otomatis mengarahkan Anda ke **Setup Wizard (`/setup`)**:

```
Buka Browser ➔ http://domain-anda.com ➔ Dialihkan otomatis ke /setup
```

### Dua Pilihan Mode Instalasi:
1. **📦 Mode 1: Pakai Data Sample (Demo Data)**
   - Mengisi database dengan **6 Proyek realistis**, **5 Purchase Order**, **5 Invoice**, serta data historis arus kas 6 bulan terakhir.
   - *Rekomendasi:* Sangat cocok untuk eksplorasi fitur, pelatihan tim, atau demo ke stakeholder.
2. **✨ Mode 2: Mulai Bersih (Blank / Tanpa Data)**
   - Database dimulai dari kondisi nol transaksi (0 proyek, 0 PO, 0 invoice).
   - Penomoran dokumen akan otomatis dimulai dari urutan pertama (`001`).
   - *Rekomendasi:* Dipilih saat sistem siap digunakan langsung untuk operasional perusahaan Anda.

> **💡 Tips Fleksibilitas:** Anda dapat berpindah mode kapan saja dari menu **Pengaturan Perusahaan ➔ Pengelolaan Data Transaksi** (*Isi Ulang Data Sample* atau *Reset ke Blank*).

---

## 3. Manajemen Pengguna & Hak Akses

Kelola akses staf operasional dan manajemen melalui menu **Pengaturan Pengguna** (`/settings/users`):

### Peran (Role):
- **Admin:** Memiliki akses penuh ke seluruh modul, pengaturan profil perusahaan, manajemen pengguna, serta reset database transaksi.
- **Staff:** Berfokus pada kegiatan operasional sehari-hari (membuat proyek, menerbitkan PO, membuat invoice, dan mengubah status dokumen).

### Menambah & Mengedit Pengguna:
1. Klik tombol **Tambah Pengguna Baru**.
2. Masukkan *Nama Lengkap*, *Username*, *Email*, *Role (Admin/Staff)*, dan *Password*.
3. Admin dapat menonaktifkan akun sementara waktu tanpa menghapus data riwayat transaksi staf tersebut (*Status Akun Aktif / Nonaktif*).

---

## 4. Pengaturan Perusahaan & Informasi Pembayaran

Akses menu **Pengaturan Perusahaan** (`/settings/company`) untuk menyesuaikan identitas legal perusahaan:
- **Nama Brand & Nama Legal PT/CV:** Ditampilkan pada logo sidebar, kop surat PDF, dan seluruh preview dokumen.
- **Alamat Kantor, No. Telepon, & Email:** Muncul pada kop resmi surat penagihan dan surat jalan.
- **NPWP:** Dicantumkan otomatis pada invoice dan PO resmi untuk kelengkapan faktur pajak.
- **Informasi Rekening Bank:** Mendukung rekening utama (default: Bank Mandiri & BCA). Informasi nomor rekening dan atas nama akan otomatis dicetak pada lembar invoice resmi klien.

---

## 5. Manajemen Proyek & Gantt Chart Interaktif

Buka menu **Proyek** (`/projects`) untuk memonitor portofolio proyek:

### 1. Navigasi Gantt Chart:
- **Kolom Kiri Sticky:** Menampilkan Kode, Nama Proyek, Klien, Status, Nilai Kontrak, serta **Persentase Margin Laba Kotor**.
- **Timeline Kanan:** Visualisasi batang progres proyek dengan header Bulan & Minggu.
- **Zoom Mode:** Beralih antara tampilan **Mingguan (Weekly)** dan **Bulanan (Monthly)**.
- **Garis Merah "Hari Ini":** Penanda vertikal posisi hari ini secara real-time.

### 2. Profitability & Billing Tracker (Analisis Finansial):
Saat Anda mengklik salah satu proyek, modal detail menampilkan analisis laba kotor:
$$\text{Laba Kotor} = \text{Nilai Kontrak} - \text{Total Biaya PO Vendor}$$
$$\text{Progres Penagihan} = \left(\frac{\text{Total Invoice Diterbitkan}}{\text{Nilai Kontrak}}\right) \times 100\%$$

### 3. Update Progres Live:
- Geser slider **Progres Pengerjaan (0% - 100%)**.
- Jika digeser ke **100%**, sistem otomatis menandai status proyek menjadi **Selesai**.

---

## 6. Purchase Order (PO) & Cetak Surat Jalan / BAST

Modul PO (`/po`) digunakan untuk mencatat pengadaan material, sparepart, atau sub-kontraktor vendor.

### Alur Kerja:
1. Klik **Buat PO Baru**.
2. Pilih Proyek terkait dan masukkan Nama & Alamat Vendor.
3. Tambahkan baris item barang dinamis (*Nama Barang, Qty, Harga Satuan*).
4. Aktifkan/nonaktifkan toggle **Kenakan PPN 11%**.
5. Klik **Simpan Purchase Order**.

### Dokumen Resmi yang Dihasilkan:
1. **Lembar Purchase Order (PDF):** Dokumen pesanan resmi lengkap dengan harga, PPN 11%, dan tanda tangan otorisasi.
2. **Surat Jalan & BAST (Berita Acara Serah Terima):**
   - Klik tombol **"Surat Jalan / BAST"** di halaman preview PO.
   - Dokumen ini menyajikan rincian barang dan cek fisik tanpa menampilkan harga internal, dilengkapi **3 Kolom Tanda Tangan Resmi**:
     - *Yang Menyerahkan (Vendor / Ekspedisi)*
     - *Penerima Lapangan (Teknisi / Gudang)*
     - *Mengetahui (Project Manager)*

---

## 7. Invoice, Perpajakan (PPN 11%), & Cetak PDF

Modul Invoice (`/invoices`) mengelola penagihan piutang termin proyek ke klien.

### Fitur Penagihan:
1. **Auto-Fill Data Klien:** Saat Anda memilih Proyek pada form Buat Invoice, sistem Alpine.js otomatis mengisikan Nama Klien dan Alamat Penagihan.
2. **Kalkulasi PPN 11% Otomatis:** Perhitungan pajak dihitung secara presisi sesuai UU Perpajakan Indonesia.
3. **Tandai Lunas Instan via HTMX:** Klik tombol *"Tandai Lunas"* di tabel invoice; status langsung berubah warna menjadi hijau (*Sage*) dan KPI Dashboard seketika terbarui tanpa perlu refresh browser.
4. **Cetak PDF Resmi:** Menghasilkan faktur penagihan profesional berstandar A4 yang memuat nomor rekening transfer bank resmi perusahaan Anda.

---

## 8. Export Data Transaksi ke Excel / CSV

Tersedia tombol **"Export CSV"** di pojok kanan atas halaman **PO** dan **Invoice**:
- **Format Excel-Ready:** File CSV diekspor menggunakan standar pemisah titik-koma (`;`) dengan penanda UTF-8 BOM (`\ufeff`).
- Anda dapat langsung membuka file tersebut dengan **Microsoft Excel**, **Google Sheets**, atau software akuntansi tanpa kendala teks yang berantakan (*garbled characters*).
- Sangat mempermudah akuntan perusahaan dalam menyusun rekap SPT Masa PPN atau rekonsiliasi mutasi rekening koran.

---

## 9. Panduan Deployment di VPS Dokploy

Aplikasi telah dilengkapi `Dockerfile`, `docker-compose.yml`, dan environment siap pakai untuk Dokploy.

### Langkah Deploy:
1. Buka dashboard **Dokploy** Anda.
2. Buat aplikasi baru bertipe **Application** ➔ Pilih **Docker Compose** atau **Git Repository**.
3. Masukkan URL repositori GitHub:
   ```bash
   git@github.com:irvan-apps/Azripro-ONE.git
   ```
4. Di tab **Environment**, masukkan variabel berikut:
   ```env
   SECRET_KEY=ganti_dengan_kunci_acak_yang_aman
   FLASK_ENV=production
   INITIAL_DATA_MODE=blank
   ```
5. Klik **Deploy**.
6. Arahkan domain/subdomain Anda (misal `app.perusahaan.com`) ke container Azripro ONE dengan SSL otomatis (Let's Encrypt).
7. Buka browser dan selesaikan **Setup Wizard** untuk mulai menggunakan sistem!
