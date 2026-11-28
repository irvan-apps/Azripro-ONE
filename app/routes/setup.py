from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, current_user
from app.extensions import db
from app.models.user import User
from app.models.company_setting import CompanySetting
from app.services.company_service import get_company_settings
from app.services.sample_data_service import populate_sample_data, clear_all_transaction_data

setup_bp = Blueprint('setup', __name__, url_prefix='/setup')

@setup_bp.route('/')
def index():
    company = get_company_settings()
    # If setup already completed and user is logged in, redirect to dashboard
    if company.is_setup_completed and current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    admin = User.query.filter_by(role='Admin').first()
    return render_template('setup/index.html', company=company, admin=admin)

@setup_bp.route('/complete', methods=['POST'])
def complete():
    company = get_company_settings()
    
    data_mode = request.form.get('data_mode', 'sample') # 'sample' or 'blank'
    brand = request.form.get('brand', 'Azripro ONE').strip() or 'Azripro ONE'
    legal_name = request.form.get('legal_name', '').strip() or 'PT Azripro One Solusi Proyek'
    
    admin_username = request.form.get('admin_username', 'admin').strip() or 'admin'
    admin_email = request.form.get('admin_email', 'admin@azripro-one.co.id').strip() or 'admin@azripro-one.co.id'
    admin_name = request.form.get('admin_name', 'Azri Pratama').strip() or 'Azri Pratama'
    admin_password = request.form.get('admin_password', '').strip() or 'admin123'

    # 1. Setup or update Admin User
    admin = User.query.filter_by(role='Admin').first()
    if not admin:
        admin = User(
            username=admin_username,
            email=admin_email,
            full_name=admin_name,
            role='Admin',
            is_active=True
        )
        admin.set_password(admin_password)
        db.session.add(admin)
    else:
        admin.username = admin_username
        admin.email = admin_email
        admin.full_name = admin_name
        if admin_password:
            admin.set_password(admin_password)
    
    db.session.commit()

    # 2. Update Company Details
    company.brand = brand
    company.legal_name = legal_name
    company.bank_holder = f"{brand} ({legal_name})"
    company.is_setup_completed = True
    db.session.commit()

    # 3. Handle Data Mode (Sample vs Blank)
    if data_mode == 'sample':
        populate_sample_data(admin.id)
        flash(f'Selamat datang di {brand}! Sistem telah siap dengan Data Sampel demo.', 'sage')
    else:
        clear_all_transaction_data()
        flash(f'Selamat datang di {brand}! Sistem telah siap dalam mode Bersih (Blank).', 'sage')

    # 4. Auto login admin
    login_user(admin)
    return redirect(url_for('dashboard.index'))
