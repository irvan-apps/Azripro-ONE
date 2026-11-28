from datetime import datetime, date
from decimal import Decimal
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for, make_response
from flask_login import login_required, current_user
from app.extensions import db
from app.models.invoice import Invoice, InvoiceItem
from app.models.project import Project
from app.services.number_generator import generate_inv_number
from app.services.finance_service import to_decimal
from app.services.pdf_service import generate_pdf_from_html

invoices_bp = Blueprint('invoices', __name__)

@invoices_bp.route('/')
@login_required
def index():
    status_filter = request.args.get('status', 'Semua')
    search_q = request.args.get('q', '').strip()

    query = Invoice.query.join(Project, Invoice.project_id == Project.id)

    if status_filter and status_filter != 'Semua':
        query = query.filter(Invoice.status == status_filter)
    if search_q:
        query = query.filter(
            (Invoice.inv_number.ilike(f"%{search_q}%")) |
            (Invoice.client.ilike(f"%{search_q}%")) |
            (Project.name.ilike(f"%{search_q}%"))
        )

    invoices = query.order_by(Invoice.issue_date.desc()).all()
    all_invoices = Invoice.query.all()

    total_billed = sum((i.grand_total or Decimal('0.00')) for i in all_invoices)
    total_paid = sum((i.grand_total or Decimal('0.00')) for i in all_invoices if i.status == 'Lunas')
    total_pending = total_billed - total_paid

    context = {
        'invoices': invoices,
        'total_count': len(all_invoices),
        'status_filter': status_filter,
        'search_q': search_q,
        'total_billed': total_billed,
        'total_paid': total_paid,
        'total_pending': total_pending
    }

    if request.headers.get('HX-Request') and request.args.get('partial') == 'table':
        return render_template('invoices/partials/invoice_table.html', **context)

    return render_template('invoices/index.html', **context)

@invoices_bp.route('/modal/new')
@login_required
def modal_new():
    projects = Project.query.order_by(Project.name.asc()).all()
    next_inv_number = generate_inv_number(db.session)
    first_project = projects[0] if projects else None
    return render_template(
        'invoices/partials/modal_form.html',
        projects=projects,
        next_inv_number=next_inv_number,
        first_project=first_project,
        today_iso=date.today().isoformat()
    )

@invoices_bp.route('/create', methods=['POST'])
@login_required
def create():
    inv_number = request.form.get('inv_number', '').strip()
    issue_date_str = request.form.get('issue_date')
    due_date_str = request.form.get('due_date')
    client = request.form.get('client', '').strip()
    client_address = request.form.get('client_address', '').strip()
    project_id = int(request.form.get('project_id'))
    status = request.form.get('status', 'Menunggu')
    include_ppn = request.form.get('include_ppn') in ('on', 'true', '1')
    notes = request.form.get('notes', '').strip()

    try:
        issue_date = datetime.strptime(issue_date_str, '%Y-%m-%d').date()
        due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
    except Exception:
        issue_date = date.today()
        from datetime import timedelta
        due_date = issue_date + timedelta(days=14)

    inv = Invoice(
        inv_number=inv_number or generate_inv_number(db.session, issue_date),
        issue_date=issue_date,
        due_date=due_date,
        client=client,
        client_address=client_address or 'Indonesia',
        project_id=project_id,
        include_ppn=include_ppn,
        status=status,
        notes=notes,
        created_by_id=current_user.id
    )
    db.session.add(inv)
    db.session.flush()

    # Dynamic line items
    item_names = request.form.getlist('item_name[]')
    item_qtys = request.form.getlist('item_qty[]')
    item_prices = request.form.getlist('item_price[]')

    for name, qty, price in zip(item_names, item_qtys, item_prices):
        clean_name = name.strip()
        if clean_name:
            item = InvoiceItem(
                invoice_id=inv.id,
                name=clean_name,
                qty=max(1, int(qty or 1)),
                price=to_decimal(price)
            )
            item.update_subtotal()
            db.session.add(item)

    inv.calculate_totals()
    db.session.commit()

    flash(f'Invoice "{inv.inv_number}" berhasil diterbitkan.', 'sage')
    return redirect(url_for('invoices.index'))

@invoices_bp.route('/<int:inv_id>/pay', methods=['POST'])
@login_required
def mark_paid(inv_id):
    """Mark invoice as paid via HTMX."""
    inv = db.session.get(Invoice, inv_id)
    if not inv:
        return "<span class='text-rosewarm'>Not found</span>", 404

    inv.status = 'Lunas'
    db.session.commit()

    # Trigger custom HTMX event to refresh KPI cards if needed
    response = make_response(render_template('invoices/partials/invoice_row.html', inv=inv))
    response.headers['HX-Trigger'] = 'invoicePaid'
    return response

@invoices_bp.route('/<int:inv_id>/preview')
@login_required
def preview(inv_id):
    inv = db.session.get(Invoice, inv_id)
    if not inv:
        flash('Invoice tidak ditemukan.', 'rose')
        return redirect(url_for('invoices.index'))

    is_modal = request.args.get('modal') == '1' or request.headers.get('HX-Request')
    if is_modal:
        return render_template('invoices/partials/preview_modal.html', doc=inv, type='invoice')
    return render_template('invoices/preview.html', doc=inv, type='invoice')

@invoices_bp.route('/export')
@login_required
def export_csv():
    import io
    import csv

    status_filter = request.args.get('status', 'Semua')
    query = Invoice.query.join(Project, Invoice.project_id == Project.id)
    if status_filter and status_filter != 'Semua':
        query = query.filter(Invoice.status == status_filter)

    invoices = query.order_by(Invoice.issue_date.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output, delimiter=';')
    writer.writerow([
        'Nomor Invoice', 'Tanggal Terbit', 'Jatuh Tempo', 'Klien', 'Alamat Klien', 
        'Proyek Terkait', 'Status', 'Subtotal (IDR)', 'PPN 11% (IDR)', 'Grand Total (IDR)', 'Catatan'
    ])
    for inv in invoices:
        writer.writerow([
            inv.inv_number,
            inv.issue_date.isoformat() if inv.issue_date else '',
            inv.due_date.isoformat() if inv.due_date else '',
            inv.client,
            inv.client_address or '',
            inv.project.name if inv.project else '',
            inv.status,
            f"{inv.subtotal:.2f}",
            f"{inv.ppn:.2f}",
            f"{inv.grand_total:.2f}",
            inv.notes or ''
        ])

    csv_bytes = ('\ufeff' + output.getvalue()).encode('utf-8')
    response = make_response(csv_bytes)
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    response.headers['Content-Disposition'] = f'attachment; filename="Rekap_Invoice_{datetime.now().strftime("%Y%m%d_%H%M")}.csv"'
    return response

@invoices_bp.route('/<int:inv_id>/pdf')
@login_required
def download_pdf(inv_id):
    inv = db.session.get(Invoice, inv_id)
    if not inv:
        flash('Invoice tidak ditemukan.', 'rose')
        return redirect(url_for('invoices.index'))

    rendered_html = render_template('pdf/invoice_pdf.html', doc=inv)
    pdf_bytes = generate_pdf_from_html(rendered_html)

    if pdf_bytes:
        response = make_response(pdf_bytes)
        response.headers['Content-Type'] = 'application/pdf'
        filename = f"{inv.inv_number.replace('/', '_')}.pdf"
        response.headers['Content-Disposition'] = f'inline; filename="{filename}"'
        return response
    else:
        # Graceful fallback: printable HTML view with print trigger
        return render_template('invoices/preview.html', doc=inv, auto_print=True)
