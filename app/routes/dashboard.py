from datetime import datetime, date
from flask import Blueprint, render_template, request
from flask_login import login_required
from app.extensions import db
from app.models.project import Project
from app.models.invoice import Invoice
from app.models.po import PurchaseOrder
from app.services.kpi_service import compute_dashboard_kpis

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@login_required
def index():
    kpis = compute_dashboard_kpis(db.session)
    
    # Invoices requiring attention (unpaid, ordered by due_date)
    attention_invoices = Invoice.query.filter(
        Invoice.status != 'Lunas'
    ).order_by(Invoice.due_date.asc()).limit(4).all()

    # Active projects for quick widget summary
    active_projects = Project.query.filter(
        Project.status != 'Selesai'
    ).order_by(Project.end_date.asc()).limit(6).all()

    # Determine warm greeting
    hour = datetime.now().hour
    if 4 <= hour < 11:
        greeting = 'Selamat Pagi'
    elif 11 <= hour < 15:
        greeting = 'Selamat Siang'
    elif 15 <= hour < 18:
        greeting = 'Selamat Sore'
    else:
        greeting = 'Selamat Malam'

    # Check if request is HTMX partial refresh
    if request.headers.get('HX-Request') and request.args.get('partial') == 'kpis':
        return render_template('dashboard/partials/kpi_cards.html', kpis=kpis)

    return render_template(
        'dashboard/index.html',
        kpis=kpis,
        attention_invoices=attention_invoices,
        active_projects=active_projects,
        greeting=greeting,
        today_date=date.today()
    )
