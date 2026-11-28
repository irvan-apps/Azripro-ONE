from app.extensions import db
from app.models.company_setting import CompanySetting

def get_company_settings():
    """Returns the singleton CompanySetting row or creates a default one if not exists."""
    setting = CompanySetting.query.first()
    if not setting:
        setting = CompanySetting()
        db.session.add(setting)
        db.session.commit()
    return setting

def update_company_settings(data: dict):
    """Updates company setting fields from a dictionary."""
    setting = get_company_settings()
    
    if 'brand' in data and data['brand'].strip():
        setting.brand = data['brand'].strip()
    if 'legal_name' in data and data['legal_name'].strip():
        setting.legal_name = data['legal_name'].strip()
    if 'tagline' in data:
        setting.tagline = data['tagline'].strip()
    if 'address' in data:
        setting.address = data['address'].strip()
    if 'phone' in data:
        setting.phone = data['phone'].strip()
    if 'email' in data:
        setting.email = data['email'].strip()
    if 'npwp' in data:
        setting.npwp = data['npwp'].strip()
    if 'bank_mandiri' in data:
        setting.bank_mandiri = data['bank_mandiri'].strip()
    if 'bank_bca' in data:
        setting.bank_bca = data['bank_bca'].strip()
    if 'bank_holder' in data:
        setting.bank_holder = data['bank_holder'].strip()
    if 'signer_name' in data:
        setting.signer_name = data['signer_name'].strip()
    if 'signer_title' in data:
        setting.signer_title = data['signer_title'].strip()
        
    db.session.commit()
    return setting
