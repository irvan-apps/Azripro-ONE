from datetime import datetime
from decimal import Decimal
from app.extensions import db
from app.models import AuditMixin

class Project(db.Model, AuditMixin):
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(32), unique=True, nullable=False, index=True)
    name = db.Column(db.String(255), nullable=False)
    client = db.Column(db.String(255), nullable=False, index=True)
    client_address = db.Column(db.Text, nullable=True)
    
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    
    # Financial Rule: NUMERIC(15, 2)
    value = db.Column(db.Numeric(15, 2), nullable=False, default=Decimal('0.00'))
    
    progress = db.Column(db.Integer, nullable=False, default=0) # 0 to 100
    status = db.Column(db.String(32), nullable=False, default='Berjalan', index=True) # Berjalan, Perencanaan, Selesai, Tertunda
    notes = db.Column(db.Text, nullable=True)

    # Relationships
    purchase_orders = db.relationship('PurchaseOrder', back_populates='project', cascade='all, delete-orphan', lazy=True)
    invoices = db.relationship('Invoice', back_populates='project', cascade='all, delete-orphan', lazy=True)

    @property
    def duration_days(self):
        if self.start_date and self.end_date:
            return max(1, (self.end_date - self.start_date).days + 1)
        return 1

    @property
    def total_invoiced(self) -> Decimal:
        return sum((inv.grand_total or Decimal('0.00')) for inv in self.invoices)

    @property
    def total_paid(self) -> Decimal:
        return sum((inv.grand_total or Decimal('0.00')) for inv in self.invoices if inv.status == 'Lunas')

    @property
    def total_po_cost(self) -> Decimal:
        return sum((po.grand_total or Decimal('0.00')) for po in self.purchase_orders if po.status != 'Dibatalkan')

    @property
    def gross_profit(self) -> Decimal:
        val = self.value or Decimal('0.00')
        return val - self.total_po_cost

    @property
    def gross_margin_pct(self) -> float:
        val = float(self.value or 0)
        if val > 0:
            return round((float(self.gross_profit) / val) * 100, 1)
        return 0.0

    @property
    def billing_progress_pct(self) -> float:
        val = float(self.value or 0)
        if val > 0:
            return min(100.0, round((float(self.total_invoiced) / val) * 100, 1))
        return 0.0

    @property
    def unbilled_value(self) -> Decimal:
        val = self.value or Decimal('0.00')
        return max(Decimal('0.00'), val - self.total_invoiced)

    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'client': self.client,
            'client_address': self.client_address,
            'start_date': self.start_date.isoformat() if self.start_date else '',
            'end_date': self.end_date.isoformat() if self.end_date else '',
            'value': float(self.value) if self.value is not None else 0.0,
            'progress': self.progress,
            'status': self.status,
            'notes': self.notes or ''
        }

    def __repr__(self):
        return f'<Project {self.code} - {self.name}>'
