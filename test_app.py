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

if __name__ == '__main__':
    unittest.main()
