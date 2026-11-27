from datetime import datetime, date
from decimal import Decimal
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from app.extensions import db
from app.models.project import Project
from app.services.number_generator import generate_project_code
from app.services.finance_service import to_decimal

projects_bp = Blueprint('projects', __name__)

def get_timeline_bounds(projects):
    """Computes start month, end month, and day counts for Gantt rendering."""
    min_date = date(2026, 10, 1)
    max_date = date(2027, 3, 31)

    for p in projects:
        if p.start_date and p.start_date < min_date:
            min_date = date(p.start_date.year, p.start_date.month, 1)
        if p.end_date and p.end_date > max_date:
            # End of month
            if p.end_date.month == 12:
                next_month = date(p.end_date.year + 1, 1, 1)
            else:
                next_month = date(p.end_date.year, p.end_date.month + 1, 1)
            max_date = next_month

    months = []
    curr = date(min_date.year, min_date.month, 1)
    while curr <= max_date:
        year = curr.year
        month = curr.month
        if month == 12:
            days_in_month = 31
            next_curr = date(year + 1, 1, 1)
        else:
            days_in_month = (date(year, month + 1, 1) - date(year, month, 1)).days
            next_curr = date(year, month + 1, 1)

        MONTH_NAMES = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
        months.append({
            'year': year,
            'month': month,
            'label': f"{MONTH_NAMES[month - 1]} {year}",
            'days': days_in_month
        })
        curr = next_curr

    total_days = max(1, (max_date - min_date).days + 1)
    return {
        'min_date': min_date,
        'max_date': max_date,
        'months': months,
        'total_days': total_days
    }

@projects_bp.route('/')
@login_required
def index():
    status_filter = request.args.get('status', 'Semua')
    search_q = request.args.get('q', '').strip()
    zoom_mode = request.args.get('zoom', 'monthly') # 'monthly' or 'weekly'

    query = Project.query
    if status_filter and status_filter != 'Semua':
        query = query.filter(Project.status == status_filter)
    if search_q:
        query = query.filter(
            (Project.name.ilike(f"%{search_q}%")) |
            (Project.client.ilike(f"%{search_q}%")) |
            (Project.code.ilike(f"%{search_q}%"))
        )

    projects = query.order_by(Project.start_date.asc()).all()
    all_projects = Project.query.all()
    bounds = get_timeline_bounds(all_projects if all_projects else projects)

    today = date.today()
    today_offset_days = (today - bounds['min_date']).days
    show_today_line = 0 <= today_offset_days <= bounds['total_days']

    day_width = 11.0 if zoom_mode == 'weekly' else 5.6
    timeline_width = int(bounds['total_days'] * day_width)
    today_left_px = int(today_offset_days * day_width)

    # Weekly ticks calculation
    week_ticks = []
    if zoom_mode == 'weekly':
        curr_tick = bounds['min_date']
        from datetime import timedelta
        MONTH_NAMES = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
        while curr_tick <= bounds['max_date']:
            left = int((curr_tick - bounds['min_date']).days * day_width)
            span_days = min(7, (bounds['max_date'] - curr_tick).days + 1)
            week_ticks.append({
                'label': f"{curr_tick.day} {MONTH_NAMES[curr_tick.month - 1]}",
                'left': left,
                'width': int(span_days * day_width)
            })
            curr_tick += timedelta(days=7)

    # Process each project for Gantt bar layout
    gantt_items = []
    for p in projects:
        start_d = p.start_date or bounds['min_date']
        end_d = p.end_date or bounds['max_date']
        offset_days = max(0, (start_d - bounds['min_date']).days)
        duration_days = max(1, (end_d - start_d).days + 1)
        bar_left = int(offset_days * day_width)
        bar_width = max(int(duration_days * day_width), 46)

        gantt_items.append({
            'project': p,
            'bar_left': bar_left,
            'bar_width': bar_width,
            'duration_days': duration_days
        })

    context = {
        'projects': projects,
        'gantt_items': gantt_items,
        'total_count': len(all_projects),
        'status_filter': status_filter,
        'search_q': search_q,
        'zoom_mode': zoom_mode,
        'bounds': bounds,
        'timeline_width': timeline_width,
        'show_today_line': show_today_line,
        'today_left_px': today_left_px,
        'week_ticks': week_ticks,
        'day_width': day_width
    }

    if request.headers.get('HX-Request') and request.args.get('partial') == 'table':
        return render_template('projects/partials/gantt_table.html', **context)

    return render_template('projects/index.html', **context)

@projects_bp.route('/modal/new')
@login_required
def modal_new():
    next_code = generate_project_code(db.session)
    return render_template('projects/partials/modal_form.html', project=None, next_code=next_code)

@projects_bp.route('/modal/<int:project_id>')
@login_required
def modal_edit(project_id):
    p = db.session.get(Project, project_id)
    if not p:
        return "<div class='p-6 text-center text-rosewarm'>Proyek tidak ditemukan.</div>", 404
    return render_template('projects/partials/modal_form.html', project=p)

@projects_bp.route('/save', methods=['POST'])
@login_required
def save():
    project_id = request.form.get('id')
    code = request.form.get('code', '').strip()
    name = request.form.get('name', '').strip()
    client = request.form.get('client', '').strip()
    client_address = request.form.get('client_address', '').strip()
    start_date_str = request.form.get('start_date')
    end_date_str = request.form.get('end_date')
    value_str = request.form.get('value', '0')
    progress = int(request.form.get('progress', 0) or 0)
    status = request.form.get('status', 'Berjalan')
    notes = request.form.get('notes', '').strip()

    try:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
    except Exception:
        flash('Format tanggal tidak valid.', 'rose')
        return redirect(url_for('projects.index'))

    if end_date < start_date:
        flash('Tanggal selesai tidak boleh lebih awal dari tanggal mulai.', 'rose')
        return redirect(url_for('projects.index'))

    if status == 'Selesai':
        progress = 100
    elif progress == 100:
        status = 'Selesai'

    if project_id and project_id.isdigit():
        p = db.session.get(Project, int(project_id))
        if not p:
            flash('Proyek tidak ditemukan.', 'rose')
            return redirect(url_for('projects.index'))
        p.code = code
        p.name = name
        p.client = client
        p.client_address = client_address
        p.start_date = start_date
        p.end_date = end_date
        p.value = to_decimal(value_str)
        p.progress = progress
        p.status = status
        p.notes = notes
        action_msg = f'Proyek "{p.name}" berhasil diperbarui.'
    else:
        p = Project(
            code=code or generate_project_code(db.session),
            name=name,
            client=client,
            client_address=client_address,
            start_date=start_date,
            end_date=end_date,
            value=to_decimal(value_str),
            progress=progress,
            status=status,
            notes=notes,
            created_by_id=current_user.id
        )
        db.session.add(p)
        action_msg = f'Proyek "{p.name}" berhasil ditambahkan ke Gantt Chart.'

    db.session.commit()
    flash(action_msg, 'sage')
    return redirect(url_for('projects.index'))

@projects_bp.route('/<int:project_id>/progress', methods=['POST'])
@login_required
def update_progress(project_id):
    """Inline progress slider update via HTMX."""
    p = db.session.get(Project, project_id)
    if not p:
        return jsonify({'error': 'Not found'}), 404

    progress = int(request.form.get('progress', p.progress) or 0)
    p.progress = max(0, min(100, progress))
    if p.progress == 100:
        p.status = 'Selesai'
    elif p.status == 'Selesai' and p.progress < 100:
        p.status = 'Berjalan'

    db.session.commit()
    return jsonify({'success': True, 'progress': p.progress, 'status': p.status})

@projects_bp.route('/<int:project_id>/delete', methods=['POST', 'DELETE'])
@login_required
def delete(project_id):
    p = db.session.get(Project, project_id)
    if not p:
        flash('Proyek tidak ditemukan.', 'rose')
        return redirect(url_for('projects.index'))

    name = p.name
    db.session.delete(p)
    db.session.commit()
    flash(f'Proyek "{name}" telah dihapus.', 'rose')
    return redirect(url_for('projects.index'))
