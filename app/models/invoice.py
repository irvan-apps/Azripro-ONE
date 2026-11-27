from datetime import datetime
from decimal import Decimal
from app.extensions import db
from app.models import AuditMixin

class Invoice(db.Model, AuditMixin):
    __tablename__ = 'invoices'

    id = db.Column(db.Integer, primary_key=True)
    inv_number = db.Column(db.String(64), unique=True, nullable=False, index=True)
    issue_date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    due_date = db.Column(db.Date, nullable=False)
    
    client = db.Column(db.String(255), nullable=False, index=True)
    client_address = db.Column(db.Text, nullable=True)
    
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False, index=True)
    include_ppn = db.Column(db.Boolean, default=True, nullable=False)
    status = db.Column(db.String(32), default='Menunggu', nullable=False, index=True) # Draft, Menunggu, Lunas, Jatuh Tempo
    notes = db.Column(db.Text, nullable=True)

    # Financial totals calculated and stored as NUMERIC(15, 2)
    subtotal = db.Column(db.Numeric(15, 2), nullable=False, default=Decimal('0.00'))
    ppn = db.Column(db.Numeric(15, 2), nullable=False, default=Decimal('0.00'))
    grand_total = db.Column(db.Numeric(15, 2), nullable=False, default=Decimal('0.00'))

    # Relationships
    project = db.relationship('Project', back_populates='invoices')
    items = db.relationship('InvoiceItem', back_populates='invoice', cascade='all, delete-orphan', lazy=True)

    def calculate_totals(self):
        sub = Decimal('0.00')
        for item in self.items:
            sub += Decimal(str(item.qty)) * Decimal(str(item.price))
        self.subtotal = sub.quantize(Decimal('0.01'))
        if self.include_ppn:
            self.ppn = (self.subtotal * Decimal('0.11')).quantize(Decimal('0.01'))
        else:
            self.ppn = Decimal('0.00')
        self.grand_total = (self.subtotal + self.ppn).quantize(Decimal('0.01'))

    def __repr__(self):
        return f'<Invoice {self.inv_number}>'


class InvoiceItem(db.Model):
    __tablename__ = 'invoice_items'

    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey('invoices.id', ondelete='CASCADE'), nullable=False, index=True)
    
    name = db.Column(db.String(255), nullable=False)
    qty = db.Column(db.Integer, nullable=False, default=1)
    price = db.Column(db.Numeric(15, 2), nullable=False, default=Decimal('0.00'))
    subtotal = db.Column(db.Numeric(15, 2), nullable=False, default=Decimal('0.00'))

    invoice = db.relationship('Invoice', back_populates='items')

    def update_subtotal(self):
        self.subtotal = (Decimal(str(self.qty)) * Decimal(str(self.price))).quantize(Decimal('0.01'))

    def __repr__(self):
        return f'<InvoiceItem {self.name} x {self.qty}>'
