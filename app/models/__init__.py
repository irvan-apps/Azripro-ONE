from datetime import datetime
from decimal import Decimal
from sqlalchemy.orm import declared_attr
from app.extensions import db

class AuditMixin:
    """Audit Trail fields required for compliance."""
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    @declared_attr
    def created_by_id(cls):
        return db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)

    @declared_attr
    def created_by(cls):
        return db.relationship('User', foreign_keys=[cls.created_by_id], lazy=True)


from app.models.user import User
from app.models.project import Project
from app.models.po import PurchaseOrder, POItem
from app.models.invoice import Invoice, InvoiceItem
from app.models.company_setting import CompanySetting

__all__ = [
    'AuditMixin',
    'User',
    'Project',
    'PurchaseOrder',
    'POItem',
    'Invoice',
    'InvoiceItem',
    'CompanySetting'
]
