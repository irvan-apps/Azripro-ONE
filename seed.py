import os
from datetime import datetime, date
from decimal import Decimal
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.project import Project
from app.models.po import PurchaseOrder, POItem
from app.models.invoice import Invoice, InvoiceItem
from app.models.company_setting import CompanySetting

def seed_database():
    app = create_app()
    with app.app_context():
        # Create all tables
        db.create_all()
        print("Creating tables if not exists...")

        # 1. Admin User
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@azripro-one.co.id',
                full_name='Azri Pratama',
                role='Admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Default admin user created: admin / admin123")
        else:
            print("Admin user already exists.")

        # 1.1 Company Settings
        company_setting = CompanySetting.query.first()
        if not company_setting:
            company_setting = CompanySetting(
                brand='Azripro ONE',
                legal_name='PT Azripro One Solusi Proyek',
                tagline='Project Management, Procurement & Financial Operations',
                address='BSD Green Office Park 6 Lt. 4, Jl. Grand Boulevard, Tangerang Selatan 15345',
                phone='(021) 5091-7740',
                email='finance@azripro-one.co.id',
                npwp='04.921.630.8-411.000',
                bank_mandiri='Bank Mandiri (Cab. BSD City) — 164-00-0882914-2',
                bank_bca='Bank BCA (KCP Bintaro Jaya) — 680-554-1920',
                bank_holder='Azripro ONE (PT Azripro One Solusi Proyek)',
                signer_name='Azri Pratama',
                signer_title='Finance & Project Director'
            )
            db.session.add(company_setting)
            db.session.commit()
            print("Default company settings initialized.")
        else:
            print("Company settings already exist.")

        # Check if projects already seeded
        if Project.query.count() > 0:
            print("Database already contains projects. Skipping full data reseeding.")
            return

        print("Seeding realistic Indonesian business demo data...")

        # 2. Projects (6 Proyek)
        projects_data = [
            {
                'code': 'AZP-2026-001',
                'name': 'Instalasi CCTV AI & Access Control Gedung Utama',
                'client': 'PT Graha Sentosa Properti',
                'client_address': 'Jl. Jenderal Sudirman Kav. 52, Jakarta Selatan',
                'start_date': date(2026, 10, 5),
                'end_date': date(2026, 12, 20),
                'value': Decimal('425000000.00'),
                'progress': 72,
                'status': 'Berjalan',
                'notes': 'Pemasangan 48 unit kamera IP 4K AI, NVR redundansi RAID-5, serta 12 titik pintu akses biometrik.'
            },
            {
                'code': 'AZP-2026-002',
                'name': 'Upgrade Jaringan Backbone FO & Server Rack 42U',
                'client': 'PT Mitra Logistik Nusantara',
                'client_address': 'Kawasan Industri Cikarang Blok C-14, Bekasi',
                'start_date': date(2026, 10, 14),
                'end_date': date(2026, 11, 21),
                'value': Decimal('315000000.00'),
                'progress': 85,
                'status': 'Tertunda',
                'notes': 'Tertunda karena penyesuaian jadwal jendela downtime operasional gudang distribusi utama.'
            },
            {
                'code': 'AZP-2026-003',
                'name': 'Pemeliharaan & Audit Sistem Keamanan Q4',
                'client': 'RS Medika Harapan Bintaro',
                'client_address': 'Jl. Boulevard Bintaro Jaya Sektor 7, Tangerang Selatan',
                'start_date': date(2026, 10, 1),
                'end_date': date(2026, 11, 15),
                'value': Decimal('165000000.00'),
                'progress': 100,
                'status': 'Selesai',
                'notes': 'Kalibrasi sensor darurat, pembaruan firmware NVR, dan serah terima BAST selesai tepat waktu.'
            },
            {
                'code': 'AZP-2026-004',
                'name': 'Implementasi Sistem ERP Gudang & Integrasi Barcode',
                'client': 'CV Sentosa Pangan Mandiri',
                'client_address': 'Jl. Raya Serpong KM 8 No. 19, Tangerang Selatan',
                'start_date': date(2026, 11, 8),
                'end_date': date(2027, 1, 28),
                'value': Decimal('380000000.00'),
                'progress': 40,
                'status': 'Berjalan',
                'notes': 'Pengembangan modul stok multi-cabang, API scanner handheld, dan laporan HPP otomatis.'
            },
            {
                'code': 'AZP-2026-005',
                'name': 'Renovasi Command Center & Video Wall 3x3',
                'client': 'PT Bank Daerah Sejahtera',
                'client_address': 'Jl. MH Thamrin No. 28, Jakarta Pusat',
                'start_date': date(2026, 12, 7),
                'end_date': date(2027, 2, 22),
                'value': Decimal('560000000.00'),
                'progress': 15,
                'status': 'Perencanaan',
                'notes': 'Perencanaan akustik ruang kontrol, meja konsol operator, dan panel video wall bezel tipis.'
            },
            {
                'code': 'AZP-2026-006',
                'name': 'Sistem Kontrol Gerbang Otomatis & ANPR Kawasan',
                'client': 'Kawasan Industri Cikarang Prima',
                'client_address': 'Jl. Jababeka Raya Blok F-2, Cikarang',
                'start_date': date(2027, 1, 10),
                'end_date': date(2027, 3, 24),
                'value': Decimal('490000000.00'),
                'progress': 10,
                'status': 'Perencanaan',
                'notes': 'Survei lokasi 4 gerbang logistik dan integrasi pembacaan plat nomor otomatis ke portal manajemen.'
            }
        ]

        project_map = {}
        for pdata in projects_data:
            p = Project(**pdata, created_by_id=admin.id)
            db.session.add(p)
            db.session.flush()
            project_map[p.code] = p

        # 3. Purchase Orders & Items
        pos_data = [
            {
                'po_number': 'PO/AZP/2026/10/041',
                'date': date(2026, 10, 8),
                'vendor': 'PT Distribusi Sekuriti Nusantara',
                'vendor_address': 'Harco Mangga Dua Blok B No. 18, Jakarta Pusat',
                'project_id': project_map['AZP-2026-001'].id,
                'include_ppn': True,
                'status': 'Disetujui',
                'notes': 'Pengiriman bertahap ke lokasi Sudirman, wajib sertakan kartu garansi resmi 3 tahun.',
                'items': [
                    {'name': 'IP Camera Dome 4K AI Night Vision', 'qty': 48, 'price': Decimal('2450000.00')},
                    {'name': 'NVR 64-Channel Enterprise + 4x HDD 8TB', 'qty': 1, 'price': Decimal('38500000.00')},
                    {'name': 'Terminal Access Control Biometrik + RFID', 'qty': 12, 'price': Decimal('3200000.00')}
                ]
            },
            {
                'po_number': 'PO/AZP/2026/10/044',
                'date': date(2026, 10, 16),
                'vendor': 'CV Solusi Jaringan Utama',
                'vendor_address': 'Ruko Golden Madrid Blok G-9, BSD City, Tangerang Selatan',
                'project_id': project_map['AZP-2026-002'].id,
                'include_ppn': True,
                'status': 'Dikirim',
                'notes': 'Unit rack 42U dikirim lengkap dengan PDU vertikal dan cable management.',
                'items': [
                    {'name': 'Managed Core Switch 48-Port 10G SFP+', 'qty': 2, 'price': Decimal('36000000.00')},
                    {'name': 'Close Rack Server 42U Depth 1000mm + Fan', 'qty': 2, 'price': Decimal('14500000.00')},
                    {'name': 'Kabel Fiber Optic OM4 & Transceiver SFP+', 'qty': 1, 'price': Decimal('14200000.00')}
                ]
            },
            {
                'po_number': 'PO/AZP/2026/10/039',
                'date': date(2026, 10, 3),
                'vendor': 'CV Mitra Teknis Mandiri',
                'vendor_address': 'Jl. Raya Serpong KM 7, Tangerang Selatan',
                'project_id': project_map['AZP-2026-003'].id,
                'include_ppn': False,
                'status': 'Selesai',
                'notes': 'Penggantian baterai cadangan & kalibrasi sensor pintu darurat selesai.',
                'items': [
                    {'name': 'Paket Sparepart Sensor Pintu & Baterai Backup 12V', 'qty': 1, 'price': Decimal('29500000.00')},
                    {'name': 'Jasa Kalibrasi & Preventive Maintenance 60 Titik', 'qty': 1, 'price': Decimal('18500000.00')}
                ]
            },
            {
                'po_number': 'PO/AZP/2026/11/048',
                'date': date(2026, 11, 12),
                'vendor': 'PT Perangkat Otomasi Digital',
                'vendor_address': 'Jl. Daan Mogot KM 11 No. 22, Jakarta Barat',
                'project_id': project_map['AZP-2026-004'].id,
                'include_ppn': True,
                'status': 'Disetujui',
                'notes': 'Termasuk lisensi SDK integrasi Android & dukungan teknis 1 tahun.',
                'items': [
                    {'name': 'Handheld Industrial Barcode Scanner Android 2D', 'qty': 18, 'price': Decimal('4850000.00')},
                    {'name': 'Thermal Label Printer Industri 300 DPI', 'qty': 4, 'price': Decimal('7200000.00')}
                ]
            },
            {
                'po_number': 'PO/AZP/2026/11/052',
                'date': date(2026, 11, 24),
                'vendor': 'Studio Display & Akustik Indonesia',
                'vendor_address': 'Jl. Panglima Polim IX No. 19, Jakarta Selatan',
                'project_id': project_map['AZP-2026-005'].id,
                'include_ppn': True,
                'status': 'Draft',
                'notes': 'Menunggu persetujuan akhir gambar kerja ruang command center.',
                'items': [
                    {'name': 'Commercial Video Wall Display 55" 0.88mm Bezel', 'qty': 9, 'price': Decimal('24500000.00')},
                    {'name': 'Video Wall Controller Matrix 4K', 'qty': 1, 'price': Decimal('32000000.00')}
                ]
            }
        ]

        for pod in pos_data:
            items_raw = pod.pop('items')
            po = PurchaseOrder(**pod, created_by_id=admin.id)
            db.session.add(po)
            db.session.flush()

            for item_d in items_raw:
                item = POItem(
                    po_id=po.id,
                    name=item_d['name'],
                    qty=item_d['qty'],
                    price=item_d['price']
                )
                item.update_subtotal()
                db.session.add(item)

            po.calculate_totals()

        # 4. Invoices & Items
        invoices_data = [
            {
                'inv_number': 'INV/AZP/2026/11/081',
                'client': 'RS Medika Harapan Bintaro',
                'client_address': 'Jl. Boulevard Bintaro Jaya Sektor 7, Tangerang Selatan',
                'project_id': project_map['AZP-2026-003'].id,
                'issue_date': date(2026, 11, 15),
                'due_date': date(2026, 11, 25),
                'include_ppn': True,
                'status': 'Lunas',
                'notes': 'Pelunasan 100% sesuai BAST Pemeliharaan & Audit Sistem Keamanan Q4.',
                'items': [
                    {'name': 'Pemeliharaan & Audit Sistem Keamanan Q4 (100%)', 'qty': 1, 'price': Decimal('148648649.00')}
                ]
            },
            {
                'inv_number': 'INV/AZP/2026/10/076',
                'client': 'PT Graha Sentosa Properti',
                'client_address': 'Jl. Jenderal Sudirman Kav. 52, Jakarta Selatan',
                'project_id': project_map['AZP-2026-001'].id,
                'issue_date': date(2026, 10, 25),
                'due_date': date(2026, 11, 14),
                'include_ppn': True,
                'status': 'Jatuh Tempo',
                'notes': 'Termin 1 (50%) Pengadaan & Instalasi CCTV AI serta Access Control Gedung.',
                'items': [
                    {'name': 'Termin 1 (50%) Perangkat IP Camera 4K AI, NVR & Biometrik', 'qty': 1, 'price': Decimal('191441441.00')}
                ]
            },
            {
                'inv_number': 'INV/AZP/2026/11/084',
                'client': 'PT Mitra Logistik Nusantara',
                'client_address': 'Kawasan Industri Cikarang Blok C-14, Bekasi',
                'project_id': project_map['AZP-2026-002'].id,
                'issue_date': date(2026, 11, 4),
                'due_date': date(2026, 11, 19),
                'include_ppn': True,
                'status': 'Lunas',
                'notes': 'Termin 1 (60%) Pengiriman Core Switch 10G & Server Rack 42U.',
                'items': [
                    {'name': 'Termin 1 (60%) Upgrade Jaringan Backbone FO & Server Rack', 'qty': 1, 'price': Decimal('170270270.00')}
                ]
            },
            {
                'inv_number': 'INV/AZP/2026/11/088',
                'client': 'CV Sentosa Pangan Mandiri',
                'client_address': 'Jl. Raya Serpong KM 8 No. 19, Tangerang Selatan',
                'project_id': project_map['AZP-2026-004'].id,
                'issue_date': date(2026, 11, 16),
                'due_date': date(2026, 12, 6),
                'include_ppn': True,
                'status': 'Menunggu',
                'notes': 'Uang Muka (DP 40%) Pengembangan Sistem ERP Gudang & Perangkat Scanner.',
                'items': [
                    {'name': 'Down Payment (40%) Implementasi ERP Gudang & Barcode', 'qty': 1, 'price': Decimal('136936937.00')}
                ]
            },
            {
                'inv_number': 'INV/AZP/2026/11/091',
                'client': 'PT Bank Daerah Sejahtera',
                'client_address': 'Jl. MH Thamrin No. 28, Jakarta Pusat',
                'project_id': project_map['AZP-2026-005'].id,
                'issue_date': date(2026, 11, 26),
                'due_date': date(2026, 12, 16),
                'include_ppn': True,
                'status': 'Draft',
                'notes': 'Draft tagihan DP 25% Persiapan Renovasi Command Center.',
                'items': [
                    {'name': 'Uang Muka (25%) Desain & Persiapan Command Center 3x3', 'qty': 1, 'price': Decimal('126126126.00')}
                ]
            }
        ]

        for invd in invoices_data:
            items_raw = invd.pop('items')
            inv = Invoice(**invd, created_by_id=admin.id)
            db.session.add(inv)
            db.session.flush()

            for item_d in items_raw:
                item = InvoiceItem(
                    invoice_id=inv.id,
                    name=item_d['name'],
                    qty=item_d['qty'],
                    price=item_d['price']
                )
                item.update_subtotal()
                db.session.add(item)

            inv.calculate_totals()

        db.session.commit()
        print("Database seeding completed successfully!")

if __name__ == '__main__':
    seed_database()
