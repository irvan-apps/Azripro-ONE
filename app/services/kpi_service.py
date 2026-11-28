from datetime import datetime, date
from decimal import Decimal
from sqlalchemy import func
from app.models.project import Project
from app.models.po import PurchaseOrder
from app.models.invoice import Invoice

def compute_dashboard_kpis(session):
    """
    Calculates the 4 main KPIs:
    1. Active Projects Value & Count (status != 'Selesai')
    2. Paid Invoices Total (status == 'Lunas')
    3. Pending / Overdue Invoices Total & Overdue Count
    4. Active POs Total & Count (status not in ('Selesai', 'Dibatalkan'))
    5. Dynamic 6-Month Cash Flow Inflow & Outflow
    """
    # 1. Proyek Aktif
    active_projects = session.query(Project).filter(Project.status != 'Selesai').all()
    total_active_project_val = sum((p.value or Decimal('0.00')) for p in active_projects)
    active_projects_count = len(active_projects)

    # 2. Invoices
    all_invoices = session.query(Invoice).all()
    total_paid = Decimal('0.00')
    total_unpaid = Decimal('0.00')
    overdue_count = 0
    today = date.today()

    for inv in all_invoices:
        gt = inv.grand_total or Decimal('0.00')
        if inv.status == 'Lunas':
            total_paid += gt
        else:
            total_unpaid += gt
            if inv.status == 'Jatuh Tempo' or (inv.due_date and inv.due_date < today):
                overdue_count += 1

    # 3. Purchase Orders
    active_pos = session.query(PurchaseOrder).filter(
        PurchaseOrder.status.notin_(['Selesai', 'Dibatalkan'])
    ).all()
    total_active_po = sum((po.grand_total or Decimal('0.00')) for po in active_pos)
    active_po_count = len(active_pos)

    # 4. Arus Kas 6 Bulan Terakhir (Dinamis dari transaksi riil)
    MONTH_NAMES = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
    
    # 6 bulan terakhir mundur dari bulan ini
    month_list = []
    for i in range(5, -1, -1):
        m = today.month - i
        y = today.year
        while m <= 0:
            m += 12
            y -= 1
        month_list.append((y, m, MONTH_NAMES[m - 1]))

    # Cek apakah sistem memiliki sample demo data aktif (kode AZP-2026-001)
    is_sample_dataset = session.query(Project).filter_by(code='AZP-2026-001').first() is not None
    sample_baseline = {
        (2026, 6): (Decimal('258000000'), Decimal('138000000')),
        (2026, 7): (Decimal('325000000'), Decimal('189000000')),
        (2026, 8): (Decimal('274000000'), Decimal('152000000')),
        (2026, 9): (Decimal('392000000'), Decimal('218000000')),
        (2026, 10): (Decimal('438000000'), Decimal('256000000')),
    }

    all_pos = session.query(PurchaseOrder).all()
    cashflow_data = []

    for y, m, m_label in month_list:
        # Sum invoice lunas pada bulan tersebut
        inflow = sum(
            (i.grand_total or Decimal('0.00')) for i in all_invoices 
            if i.status == 'Lunas' and i.issue_date and i.issue_date.year == y and i.issue_date.month == m
        )
        # Sum PO aktif/selesai pada bulan tersebut
        outflow = sum(
            (p.grand_total or Decimal('0.00')) for p in all_pos
            if p.status not in ('Draft', 'Dibatalkan') and p.date and p.date.year == y and p.date.month == m
        )

        # Jika mode sample data aktif dan bulan historis belum memiliki transaksi riil, gunakan data demo
        if is_sample_dataset and (y, m) in sample_baseline and inflow == Decimal('0.00') and outflow == Decimal('0.00'):
            inflow, outflow = sample_baseline[(y, m)]

        cashflow_data.append({
            'month': m_label,
            'inflow': inflow,
            'outflow': outflow
        })

    return {
        'active_projects_count': active_projects_count,
        'total_active_project_value': total_active_project_val,
        'total_paid': total_paid,
        'total_unpaid': total_unpaid,
        'overdue_count': overdue_count,
        'total_active_po': total_active_po,
        'active_po_count': active_po_count,
        'cashflow_history': cashflow_data
    }
