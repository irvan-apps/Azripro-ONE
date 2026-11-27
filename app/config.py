import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'azripro-fin-dev-secret-key-2026-fallback')
    
    # Database Configuration with SQLite Fallback
    raw_db_url = os.environ.get('DATABASE_URL')
    if raw_db_url:
        if raw_db_url.startswith('postgres://'):
            raw_db_url = raw_db_url.replace('postgres://', 'postgresql://', 1)
        SQLALCHEMY_DATABASE_URI = raw_db_url
    else:
        # SQLite fallback for local development
        db_path = BASE_DIR / 'azripro_fin.db'
        SQLALCHEMY_DATABASE_URI = f'sqlite:///{db_path}'
        
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # CSRF settings
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = None  # Prevent CSRF token expiry issues during long sessions
    
    # Company Profile Details
    COMPANY_BRAND = os.environ.get('COMPANY_BRAND', 'Azripro ONE')
    COMPANY_LEGAL_NAME = os.environ.get('COMPANY_LEGAL_NAME', 'PT Azripro One Solusi Proyek')
    COMPANY_TAGLINE = os.environ.get('COMPANY_TAGLINE', 'Project Management, Procurement & Financial Operations')
    COMPANY_ADDRESS = os.environ.get('COMPANY_ADDRESS', 'BSD Green Office Park 6 Lt. 4, Jl. Grand Boulevard, Tangerang Selatan 15345')
    COMPANY_PHONE = os.environ.get('COMPANY_PHONE', '(021) 5091-7740')
    COMPANY_EMAIL = os.environ.get('COMPANY_EMAIL', 'finance@azripro-one.co.id')
    COMPANY_NPWP = os.environ.get('COMPANY_NPWP', '04.921.630.8-411.000')
    COMPANY_BANK_MANDIRI = os.environ.get('COMPANY_BANK_MANDIRI', 'Bank Mandiri (Cab. BSD City) — 164-00-0882914-2')
    COMPANY_BANK_BCA = os.environ.get('COMPANY_BANK_BCA', 'Bank BCA (KCP Bintaro Jaya) — 680-554-1920')
    COMPANY_BANK_HOLDER = os.environ.get('COMPANY_BANK_HOLDER', 'Azripro ONE (PT Azripro One Solusi Proyek)')
