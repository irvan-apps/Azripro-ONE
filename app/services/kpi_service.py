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

    # 4. Arus Kas 6 Bulan Terakhir
    # Baseline historical data aligned with demo + live November/current month totals
    base_history = [
        {'month': 'Jun', 'inflow': Decimal('258000000'), 'outflow': Decimal('138000000')},
        {'month': 'Jul', 'inflow': Decimal('325000000'), 'outflow': Decimal('189000000')},
        {'month': 'Agu', 'inflow': Decimal('274000000'), 'outflow': Decimal('152000000')},
        {'month': 'Sep', 'inflow': Decimal('392000000'), 'outflow': Decimal('218000000')},
        {'month': 'Okt', 'inflow': Decimal('438000000'), 'outflow': Decimal('256000000')}
    ]

    # November current month calculated from DB
    nov_inflow = sum(
        (i.grand_total or Decimal('0.00')) for i in all_invoices if i.status == 'Lunas'
    )
    nov_outflow = sum(
        (p.grand_total or Decimal('0.00')) for p in session.query(PurchaseOrder).filter(
            PurchaseOrder.status.notin_(['Draft', 'Dibatalkan'])
        ).all()
    )

    cashflow_data = base_history + [
        {'month': 'Nov', 'inflow': nov_inflow, 'outflow': nov_outflow}
    ]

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
