from datetime import datetime, date
from decimal import Decimal
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for, make_response
from flask_login import login_required, current_user
from app.extensions import db
from app.models.po import PurchaseOrder, POItem
from app.models.project import Project
from app.services.number_generator import generate_po_number
from app.services.finance_service import to_decimal
from app.services.pdf_service import generate_pdf_from_html

po_bp = Blueprint('po', __name__)

@po_bp.route('/')
@login_required
def index():
    status_filter = request.args.get('status', 'Semua')
    search_q = request.args.get('q', '').strip()

    query = PurchaseOrder.query.join(Project, PurchaseOrder.project_id == Project.id)

    if status_filter and status_filter != 'Semua':
        query = query.filter(PurchaseOrder.status == status_filter)
    if search_q:
        query = query.filter(
            (PurchaseOrder.po_number.ilike(f"%{search_q}%")) |
            (PurchaseOrder.vendor.ilike(f"%{search_q}%")) |
            (Project.name.ilike(f"%{search_q}%"))
        )

    pos = query.order_by(PurchaseOrder.date.desc()).all()
    all_count = PurchaseOrder.query.count()

    context = {
        'pos': pos,
        'total_count': all_count,
        'status_filter': status_filter,
        'search_q': search_q
    }

    if request.headers.get('HX-Request') and request.args.get('partial') == 'table':
        return render_template('po/partials/po_table.html', **context)

    return render_template('po/index.html', **context)

@po_bp.route('/modal/new')
@login_required
def modal_new():
    projects = Project.query.order_by(Project.name.asc()).all()
    next_po_number = generate_po_number(db.session)
    return render_template('po/partials/modal_form.html', projects=projects, next_po_number=next_po_number, today_iso=date.today().isoformat())

@po_bp.route('/create', methods=['POST'])
@login_required
def create():
    po_number = request.form.get('po_number', '').strip()
    date_str = request.form.get('date')
    vendor = request.form.get('vendor', '').strip()
    vendor_address = request.form.get('vendor_address', '').strip()
    project_id = int(request.form.get('project_id'))
    status = request.form.get('status', 'Disetujui')
    include_ppn = request.form.get('include_ppn') in ('on', 'true', '1')
    notes = request.form.get('notes', '').strip()

    try:
        po_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except Exception:
        po_date = date.today()

    po = PurchaseOrder(
        po_number=po_number or generate_po_number(db.session, po_date),
        date=po_date,
        vendor=vendor,
        vendor_address=vendor_address or 'Indonesia',
        project_id=project_id,
        include_ppn=include_ppn,
        status=status,
        notes=notes,
        created_by_id=current_user.id
    )
    db.session.add(po)
    db.session.flush()

    # Collect dynamic items
    item_names = request.form.getlist('item_name[]')
    item_qtys = request.form.getlist('item_qty[]')
    item_prices = request.form.getlist('item_price[]')

    for name, qty, price in zip(item_names, item_qtys, item_prices):
        clean_name = name.strip()
        if clean_name:
            item = POItem(
                po_id=po.id,
                name=clean_name,
                qty=max(1, int(qty or 1)),
                price=to_decimal(price)
            )
            item.update_subtotal()
            db.session.add(item)

    po.calculate_totals()
    db.session.commit()

    flash(f'Purchase Order "{po.po_number}" berhasil disimpan.', 'sage')
    return redirect(url_for('po.index'))

@po_bp.route('/<int:po_id>/status', methods=['POST'])
@login_required
def update_status(po_id):
    """Inline status update via HTMX."""
    po = db.session.get(PurchaseOrder, po_id)
    if not po:
        return "<span class='text-rosewarm'>Not found</span>", 404

    new_status = request.form.get('status')
    if new_status in ['Draft', 'Dikirim', 'Disetujui', 'Selesai', 'Dibatalkan']:
        po.status = new_status
        db.session.commit()

    return render_template('po/partials/status_badge.html', status=po.status)

@po_bp.route('/<int:po_id>/preview')
@login_required
def preview(po_id):
    po = db.session.get(PurchaseOrder, po_id)
    if not po:
        flash('Purchase Order tidak ditemukan.', 'rose')
        return redirect(url_for('po.index'))

    is_modal = request.args.get('modal') == '1' or request.headers.get('HX-Request')
    if is_modal:
        return render_template('po/partials/preview_modal.html', doc=po, type='po')
    return render_template('po/preview.html', doc=po, type='po')

@po_bp.route('/export')
@login_required
def export_csv():
    import io
    import csv

    status_filter = request.args.get('status', 'Semua')
    query = PurchaseOrder.query.join(Project, PurchaseOrder.project_id == Project.id)
    if status_filter and status_filter != 'Semua':
        query = query.filter(PurchaseOrder.status == status_filter)

    pos = query.order_by(PurchaseOrder.date.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output, delimiter=';')
    writer.writerow([
        'Nomor PO', 'Tanggal', 'Vendor', 'Alamat Vendor', 'Proyek Terkait', 
        'Status', 'Subtotal (IDR)', 'PPN 11% (IDR)', 'Grand Total (IDR)', 'Catatan'
    ])
    for po in pos:
        writer.writerow([
            po.po_number,
            po.date.isoformat() if po.date else '',
            po.vendor,
            po.vendor_address or '',
            po.project.name if po.project else '',
            po.status,
            f"{po.subtotal:.2f}",
            f"{po.ppn:.2f}",
            f"{po.grand_total:.2f}",
            po.notes or ''
        ])

    csv_bytes = ('\ufeff' + output.getvalue()).encode('utf-8')
    response = make_response(csv_bytes)
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    response.headers['Content-Disposition'] = f'attachment; filename="Rekap_PO_{datetime.now().strftime("%Y%m%d_%H%M")}.csv"'
    return response

@po_bp.route('/<int:po_id>/surat-jalan')
@login_required
def surat_jalan(po_id):
    po = db.session.get(PurchaseOrder, po_id)
    if not po:
        flash('Purchase Order tidak ditemukan.', 'rose')
        return redirect(url_for('po.index'))
    return render_template('po/surat_jalan.html', doc=po)

@po_bp.route('/<int:po_id>/surat-jalan/pdf')
@login_required
def surat_jalan_pdf(po_id):
    po = db.session.get(PurchaseOrder, po_id)
    if not po:
        flash('Purchase Order tidak ditemukan.', 'rose')
        return redirect(url_for('po.index'))

    rendered_html = render_template('pdf/surat_jalan_pdf.html', doc=po)
    pdf_bytes = generate_pdf_from_html(rendered_html)

    if pdf_bytes:
        response = make_response(pdf_bytes)
        response.headers['Content-Type'] = 'application/pdf'
        filename = f"Surat_Jalan_{po.po_number.replace('/', '_')}.pdf"
        response.headers['Content-Disposition'] = f'inline; filename="{filename}"'
        return response
    else:
        return render_template('po/surat_jalan.html', doc=po, auto_print=True)

@po_bp.route('/<int:po_id>/pdf')
@login_required
def download_pdf(po_id):
    po = db.session.get(PurchaseOrder, po_id)
    if not po:
        flash('Purchase Order tidak ditemukan.', 'rose')
        return redirect(url_for('po.index'))

    rendered_html = render_template('pdf/po_pdf.html', doc=po)
    pdf_bytes = generate_pdf_from_html(rendered_html)

    if pdf_bytes:
        response = make_response(pdf_bytes)
        response.headers['Content-Type'] = 'application/pdf'
        filename = f"{po.po_number.replace('/', '_')}.pdf"
        response.headers['Content-Disposition'] = f'inline; filename="{filename}"'
        return response
    else:
        # Graceful fallback: printable HTML view with auto-trigger
        return render_template('po/preview.html', doc=po, auto_print=True)
