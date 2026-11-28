from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models.user import User
from app.models.company_setting import CompanySetting
from app.services.company_service import get_company_settings, update_company_settings
from app.services.sample_data_service import populate_sample_data, clear_all_transaction_data

settings_bp = Blueprint('settings', __name__, url_prefix='/settings')

# ==========================================
# 1. PENGATURAN PERUSAHAAN (COMPANY SETTINGS)
# ==========================================
@settings_bp.route('/company', methods=['GET', 'POST'])
@login_required
def company():
    company_setting = get_company_settings()

    if request.method == 'POST':
        data = {
            'brand': request.form.get('brand', '').strip(),
            'legal_name': request.form.get('legal_name', '').strip(),
            'tagline': request.form.get('tagline', '').strip(),
            'address': request.form.get('address', '').strip(),
            'phone': request.form.get('phone', '').strip(),
            'email': request.form.get('email', '').strip(),
            'npwp': request.form.get('npwp', '').strip(),
            'bank_mandiri': request.form.get('bank_mandiri', '').strip(),
            'bank_bca': request.form.get('bank_bca', '').strip(),
            'bank_holder': request.form.get('bank_holder', '').strip(),
            'signer_name': request.form.get('signer_name', '').strip(),
            'signer_title': request.form.get('signer_title', '').strip(),
        }

        update_company_settings(data)
        flash('Pengaturan perusahaan berhasil disimpan dan diperbarui!', 'sage')
        return redirect(url_for('settings.company'))

    from app.models.project import Project
    projects_count = Project.query.count()
    return render_template('settings/company.html', company=company_setting, projects_count=projects_count)

@settings_bp.route('/data/load-sample', methods=['POST'])
@login_required
def load_sample():
    populate_sample_data(current_user.id)
    flash('Data Sampel demo (6 Proyek, PO, dan Invoice) berhasil dimuat ke sistem!', 'sage')
    return redirect(url_for('settings.company'))

@settings_bp.route('/data/clear-all', methods=['POST'])
@login_required
def clear_data():
    clear_all_transaction_data()
    flash('Seluruh data transaksi telah dibersihkan. Sistem kini berada dalam mode Blank.', 'terracotta')
    return redirect(url_for('settings.company'))


# ==========================================
# 2. MANAJEMEN PENGGUNA (USER MANAGEMENT)
# ==========================================
@settings_bp.route('/users')
@login_required
def users():
    all_users = User.query.order_by(User.id.asc()).all()
    return render_template('settings/users.html', users=all_users)

@settings_bp.route('/users/modal/new')
@login_required
def user_modal_new():
    return render_template('settings/partials/user_modal_form.html', user=None)

@settings_bp.route('/users/modal/<int:user_id>/edit')
@login_required
def user_modal_edit(user_id):
    target_user = db.session.get(User, user_id)
    if not target_user:
        return "<div class='p-6 text-center text-rosewarm'>Pengguna tidak ditemukan.</div>", 404
    return render_template('settings/partials/user_modal_form.html', user=target_user)

@settings_bp.route('/users/create', methods=['POST'])
@login_required
def user_create():
    username = request.form.get('username', '').strip()
    email = request.form.get('email', '').strip()
    full_name = request.form.get('full_name', '').strip()
    role = request.form.get('role', 'Staff')
    password = request.form.get('password', '')

    if not username or not email or not password:
        flash('Username, email, dan kata sandi wajib diisi.', 'rose')
        return redirect(url_for('settings.users'))

    # Check unique
    existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
    if existing_user:
        flash('Username atau email sudah digunakan oleh pengguna lain.', 'rose')
        return redirect(url_for('settings.users'))

    new_user = User(
        username=username,
        email=email,
        full_name=full_name or username,
        role=role,
        is_active=True
    )
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()

    flash(f'Pengguna "{new_user.username}" berhasil ditambahkan!', 'sage')
    return redirect(url_for('settings.users'))

@settings_bp.route('/users/<int:user_id>/edit', methods=['POST'])
@login_required
def user_edit(user_id):
    target_user = db.session.get(User, user_id)
    if not target_user:
        flash('Pengguna tidak ditemukan.', 'rose')
        return redirect(url_for('settings.users'))

    username = request.form.get('username', '').strip()
    email = request.form.get('email', '').strip()
    full_name = request.form.get('full_name', '').strip()
    role = request.form.get('role', target_user.role)
    password = request.form.get('password', '').strip()
    is_active = request.form.get('is_active') in ('on', 'true', '1')

    # Check unique if changed
    conflict = User.query.filter(
        (User.id != user_id) & ((User.username == username) | (User.email == email))
    ).first()
    if conflict:
        flash('Username atau email sudah digunakan oleh pengguna lain.', 'rose')
        return redirect(url_for('settings.users'))

    target_user.username = username
    target_user.email = email
    target_user.full_name = full_name
    target_user.role = role
    
    # Prevent self-deactivation of current logged in admin
    if target_user.id == current_user.id:
        target_user.is_active = True
    else:
        target_user.is_active = is_active

    if password:
        target_user.set_password(password)

    db.session.commit()
    flash(f'Data pengguna "{target_user.username}" berhasil diperbarui!', 'sage')
    return redirect(url_for('settings.users'))

@settings_bp.route('/users/<int:user_id>/toggle', methods=['POST'])
@login_required
def user_toggle(user_id):
    if user_id == current_user.id:
        flash('Anda tidak dapat menonaktifkan akun yang sedang aktif digunakan.', 'amber')
        return redirect(url_for('settings.users'))

    target_user = db.session.get(User, user_id)
    if not target_user:
        flash('Pengguna tidak ditemukan.', 'rose')
        return redirect(url_for('settings.users'))

    target_user.is_active = not target_user.is_active
    db.session.commit()

    status_str = 'diaktifkan' if target_user.is_active else 'dinonaktifkan'
    flash(f'Pengguna "{target_user.username}" telah {status_str}.', 'sage')
    return redirect(url_for('settings.users'))

@settings_bp.route('/users/<int:user_id>/delete', methods=['POST', 'DELETE'])
@login_required
def user_delete(user_id):
    if user_id == current_user.id:
        flash('Anda tidak dapat menghapus akun Anda sendiri.', 'rose')
        return redirect(url_for('settings.users'))

    target_user = db.session.get(User, user_id)
    if not target_user:
        flash('Pengguna tidak ditemukan.', 'rose')
        return redirect(url_for('settings.users'))

    username = target_user.username
    db.session.delete(target_user)
    db.session.commit()

    flash(f'Pengguna "{username}" berhasil dihapus.', 'rose')
    return redirect(url_for('settings.users'))
