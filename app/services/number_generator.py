from datetime import datetime
from app.models.po import PurchaseOrder
from app.models.invoice import Invoice
from app.models.project import Project

def generate_po_number(session, date_val=None) -> str:
    """
    Generate sequential PO number in the format:
    PO/AZP/YYYY/MM/XXX
    Example: PO/AZP/2026/11/049
    """
    if date_val is None:
        date_val = datetime.utcnow().date()
    elif isinstance(date_val, datetime):
        date_val = date_val.date()

    year = date_val.year
    month = f"{date_val.month:02d}"

    prefix = f"PO/AZP/{year}/{month}/"
    latest = session.query(PurchaseOrder).filter(
        PurchaseOrder.po_number.like(f"{prefix}%")
    ).order_by(PurchaseOrder.id.desc()).first()

    if latest and latest.po_number:
        try:
            seq_part = latest.po_number.split('/')[-1]
            next_num = int(seq_part) + 1
        except (ValueError, IndexError):
            count = session.query(PurchaseOrder).count()
            next_num = count + 40
    else:
        count = session.query(PurchaseOrder).count()
        next_num = count + 40

    return f"{prefix}{next_num:03d}"

def generate_inv_number(session, date_val=None) -> str:
    """
    Generate sequential Invoice number in the format:
    INV/AZP/YYYY/MM/XXX
    Example: INV/AZP/2026/11/089
    """
    if date_val is None:
        date_val = datetime.utcnow().date()
    elif isinstance(date_val, datetime):
        date_val = date_val.date()

    year = date_val.year
    month = f"{date_val.month:02d}"

    prefix = f"INV/AZP/{year}/{month}/"
    latest = session.query(Invoice).filter(
        Invoice.inv_number.like(f"{prefix}%")
    ).order_by(Invoice.id.desc()).first()

    if latest and latest.inv_number:
        try:
            seq_part = latest.inv_number.split('/')[-1]
            next_num = int(seq_part) + 1
        except (ValueError, IndexError):
            count = session.query(Invoice).count()
            next_num = count + 80
    else:
        count = session.query(Invoice).count()
        next_num = count + 80

    return f"{prefix}{next_num:03d}"

def generate_project_code(session) -> str:
    """
    Generate project code:
    AZP-YYYY-XXX
    Example: AZP-2026-007
    """
    current_year = datetime.utcnow().year
    prefix = f"AZP-{current_year}-"
    count = session.query(Project).count()
    next_num = count + 1
    return f"{prefix}{next_num:03d}"
