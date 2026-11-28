import unittest
from decimal import Decimal
from app import create_app
from app.extensions import db
from app.models import User, Project, PurchaseOrder, Invoice
from app.services.finance_service import calc_doc_totals, format_currency_idr

class AzriproFinTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.ctx = self.app.app_context()
        self.ctx.push()
        self.client = self.app.test_client()

        # Ensure database tables and completed setup for standard test cases
        db.create_all()
        from app.models.company_setting import CompanySetting
        from app.models.user import User
        comp = CompanySetting.query.first()
        if not comp:
            comp = CompanySetting(is_setup_completed=True)
            db.session.add(comp)
        else:
            comp.is_setup_completed = True
        db.session.commit()

    def tearDown(self):
        self.ctx.pop()

    def test_finance_calculation(self):
        """Test financial precision and Decimal math with PPN 11%."""
        items = [
            {'name': 'IP Camera 4K', 'qty': 2, 'price': Decimal('2500000.00')},
            {'name': 'Switch 24 Port', 'qty': 1, 'price': Decimal('5000000.00')}
        ]
        result = calc_doc_totals(items, include_ppn=True)
        self.assertEqual(result['subtotal'], Decimal('10000000.00'))
        self.assertEqual(result['ppn'], Decimal('1100000.00'))
        self.assertEqual(result['grand_total'], Decimal('11100000.00'))
        self.assertEqual(format_currency_idr(result['grand_total']), 'Rp 11.100.000')

    def test_login_flow(self):
        """Test authentication redirect and valid credentials."""
        # Unauthenticated redirects to login
        res = self.client.get('/dashboard')
        self.assertEqual(res.status_code, 302)

        # Login with demo user
        res = self.client.post('/login', data={
            'username': 'admin',
            'password': 'admin123'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'AZRIPRO', res.data)
        self.assertIn(b'Dashboard Operasional', res.data)

    def test_projects_gantt_chart(self):
        """Test projects page and gantt chart render."""
        # Login
        self.client.post('/login', data={'username': 'admin', 'password': 'admin123'})

        # Visit projects index
        res = self.client.get('/projects/')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Gantt Chart', res.data)
        self.assertIn(b'AZP-2026-001', res.data)

        # Test HTMX partial table request
        res = self.client.get('/projects/?partial=table', headers={'HX-Request': 'true'})
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'gantt-sticky-col', res.data)

    def test_purchase_orders(self):
        """Test PO listing, modal, and inline status update."""
        self.client.post('/login', data={'username': 'admin', 'password': 'admin123'})

        res = self.client.get('/po/')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'PO/AZP/2026/10/041', res.data)

        # Preview PO
        po = PurchaseOrder.query.first()
        res = self.client.get(f'/po/{po.id}/preview')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'PURCHASE ORDER', res.data)

        # Inline status update via HTMX
        res = self.client.post(f'/po/{po.id}/status', data={'status': 'Selesai'})
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Selesai', res.data)

    def test_invoices_and_mark_paid(self):
        """Test invoice listing, mark paid HTMX action, and preview."""
        self.client.post('/login', data={'username': 'admin', 'password': 'admin123'})

        res = self.client.get('/invoices/')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'INV/AZP/2026/10/076', res.data)

        # Find non-paid invoice and mark paid
        inv = Invoice.query.filter(Invoice.status != 'Lunas').first()
        if inv:
            res = self.client.post(f'/invoices/{inv.id}/pay')
            self.assertEqual(res.status_code, 200)
            self.assertEqual(res.headers.get('HX-Trigger'), 'invoicePaid')
            self.assertIn(b'Lunas', res.data)

        # Preview invoice with bank accounts
        first_inv = Invoice.query.first()
        res = self.client.get(f'/invoices/{first_inv.id}/preview')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Bank Mandiri', res.data)
        self.assertIn(b'Bank BCA', res.data)

    def test_company_settings(self):
        """Test updating company name and verifying dynamic reflection across pages."""
        self.client.post('/login', data={'username': 'admin', 'password': 'admin123'})

        # GET company settings page
        res = self.client.get('/settings/company')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Pengaturan Perusahaan', res.data)

        # POST update company brand and details
        res = self.client.post('/settings/company', data={
            'brand': 'PT Global Azri Solusi',
            'legal_name': 'PT Global Azri Solusi Internasional',
            'tagline': 'Enterprise Architecture & Cloud Solutions',
            'address': 'SCBD Lot 28, Jakarta Selatan',
            'phone': '(021) 555-8899',
            'email': 'finance@globalazri.co.id',
            'npwp': '01.234.567.8-999.000',
            'bank_mandiri': 'Bank Mandiri — 111-222-333',
            'bank_bca': 'Bank BCA — 444-555-666',
            'bank_holder': 'PT Global Azri Solusi Internasional',
            'signer_name': 'Budi Santoso',
            'signer_title': 'Managing Director'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'PT Global Azri Solusi', res.data)

        # Verify dashboard now reflects the new company brand
        dash_res = self.client.get('/dashboard')
        self.assertIn(b'PT Global Azri Solusi', dash_res.data)

        # Reset back to Azripro ONE
        self.client.post('/settings/company', data={
            'brand': 'Azripro ONE',
            'legal_name': 'PT Azripro One Solusi Proyek',
            'tagline': 'Project Management, Procurement & Financial Operations',
            'address': 'BSD Green Office Park 6 Lt. 4, Tangerang Selatan',
            'phone': '(021) 5091-7740',
            'email': 'finance@azripro-one.co.id',
            'npwp': '04.921.630.8-411.000',
            'bank_mandiri': 'Bank Mandiri (Cab. BSD City) — 164-00-0882914-2',
            'bank_bca': 'Bank BCA (KCP Bintaro Jaya) — 680-554-1920',
            'bank_holder': 'Azripro ONE (PT Azripro One Solusi Proyek)',
            'signer_name': 'Azri Pratama',
            'signer_title': 'Finance & Project Director'
        }, follow_redirects=True)

    def test_user_management(self):
        """Test listing, adding, editing, and toggling users."""
        self.client.post('/login', data={'username': 'admin', 'password': 'admin123'})

        # GET users list
        res = self.client.get('/settings/users')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Manajemen Pengguna', res.data)
        self.assertIn(b'admin', res.data)

        # Create new user
        test_user = User.query.filter_by(username='staff_test').first()
        if test_user:
            db.session.delete(test_user)
            db.session.commit()

        res = self.client.post('/settings/users/create', data={
            'username': 'staff_test',
            'email': 'staff@azripro-one.co.id',
            'full_name': 'Staff Keuangan',
            'role': 'Staff',
            'password': 'password123'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'staff_test', res.data)

        # Edit user
        created_user = User.query.filter_by(username='staff_test').first()
        self.assertIsNotNone(created_user)
        res = self.client.post(f'/settings/users/{created_user.id}/edit', data={
            'username': 'staff_test',
            'email': 'staff_updated@azripro-one.co.id',
            'full_name': 'Staff Keuangan Senior',
            'role': 'Staff',
            'password': '',
            'is_active': 'on'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Staff Keuangan Senior', res.data)

        # Toggle status
        res = self.client.post(f'/settings/users/{created_user.id}/toggle', follow_redirects=True)
        self.assertEqual(res.status_code, 200)

        # Cleanup
        db.session.delete(created_user)
        db.session.commit()

    def test_first_run_setup_wizard_sample_and_blank(self):
        """Test the first-run installation wizard with both Sample and Blank options."""
        from app.models.company_setting import CompanySetting
        from app.models.project import Project

        comp = CompanySetting.query.first()
        comp.is_setup_completed = False
        db.session.commit()

        # When setup is not completed, visiting /dashboard redirects to /setup
        res = self.client.get('/dashboard')
        self.assertEqual(res.status_code, 302)
        self.assertIn('/setup', res.headers.get('Location', ''))

        # GET /setup renders setup page
        res = self.client.get('/setup/')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Langkah 1: Pilih Mode Data Awal', res.data)
        self.assertIn(b'Pakai Data Sample', res.data)
        self.assertIn(b'Mulai Bersih (Blank)', res.data)

        # 1. Complete with 'blank' mode
        res = self.client.post('/setup/complete', data={
            'data_mode': 'blank',
            'brand': 'Studio Arsitek Mandiri',
            'legal_name': 'PT Studio Arsitek Mandiri',
            'admin_name': 'Admin Studio',
            'admin_username': 'admin',
            'admin_password': 'admin123'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(Project.query.count(), 0) # Blank mode: 0 projects!
        self.assertIn(b'Studio Arsitek Mandiri', res.data)

        # 2. Test switching to 'sample' data via settings
        res = self.client.post('/settings/data/load-sample', follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(Project.query.count(), 6) # Sample mode: 6 projects loaded!

        # 3. Test clearing back to blank via settings
        res = self.client.post('/settings/data/clear-all', follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(Project.query.count(), 0) # Blank again!

        # Restore sample data for subsequent operations
        res = self.client.post('/settings/data/load-sample', follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(Project.query.count(), 6)

if __name__ == '__main__':
    unittest.main()
