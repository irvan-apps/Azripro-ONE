from datetime import datetime
from app.extensions import db

class CompanySetting(db.Model):
    __tablename__ = 'company_settings'

    id = db.Column(db.Integer, primary_key=True)
    brand = db.Column(db.String(128), default='Azripro ONE', nullable=False)
    legal_name = db.Column(db.String(255), default='PT Azripro One Solusi Proyek', nullable=False)
    tagline = db.Column(db.String(255), default='Project Management, Procurement & Financial Operations', nullable=True)
    address = db.Column(db.Text, default='BSD Green Office Park 6 Lt. 4, Jl. Grand Boulevard, Tangerang Selatan 15345', nullable=True)
    phone = db.Column(db.String(64), default='(021) 5091-7740', nullable=True)
    email = db.Column(db.String(128), default='finance@azripro-one.co.id', nullable=True)
    npwp = db.Column(db.String(64), default='04.921.630.8-411.000', nullable=True)
    
    bank_mandiri = db.Column(db.String(255), default='Bank Mandiri (Cab. BSD City) — 164-00-0882914-2', nullable=True)
    bank_bca = db.Column(db.String(255), default='Bank BCA (KCP Bintaro Jaya) — 680-554-1920', nullable=True)
    bank_holder = db.Column(db.String(255), default='Azripro ONE (PT Azripro One Solusi Proyek)', nullable=True)
    
    signer_name = db.Column(db.String(128), default='Azri Pratama', nullable=True)
    signer_title = db.Column(db.String(128), default='Finance & Project Director', nullable=True)
    
    # First install onboarding status
    is_setup_completed = db.Column(db.Boolean, default=False, nullable=False)
    
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'brand': self.brand,
            'legal_name': self.legal_name,
            'tagline': self.tagline,
            'address': self.address,
            'phone': self.phone,
            'email': self.email,
            'npwp': self.npwp,
            'bank_mandiri': self.bank_mandiri,
            'bank_bca': self.bank_bca,
            'bank_holder': self.bank_holder,
            'signer_name': self.signer_name,
            'signer_title': self.signer_title,
            'is_setup_completed': self.is_setup_completed,
        }

    def __repr__(self):
        return f'<CompanySetting {self.brand}>'
