from datetime import datetime, date
from flask import Flask
from app.config import Config
from app.extensions import db, migrate, login_manager, csrf
from app.services.finance_service import format_currency_idr, format_currency_compact

MONTHS_ID = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']

def format_date_id(d):
    if not d:
        return '-'
    if isinstance(d, str):
        try:
            d = datetime.strptime(d[:10], '%Y-%m-%d').date()
        except Exception:
            return d
    elif isinstance(d, datetime):
        d = d.date()
    month_name = MONTHS_ID[d.month - 1]
    return f"{d.day} {month_name} {d.year}"

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    # User loader
    from app.models.user import User
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Register custom Jinja filters
    @app.template_filter('currency_idr')
    def filter_currency_idr(value):
        return format_currency_idr(value)

    @app.template_filter('currency_compact')
    def filter_currency_compact(value):
        return format_currency_compact(value)

    @app.template_filter('date_id')
    def filter_date_id(value):
        return format_date_id(value)

    # Global context processor
    @app.context_processor
    def inject_global_data():
        try:
            from app.services.company_service import get_company_settings
            setting = get_company_settings()
            comp_data = setting.to_dict()
        except Exception:
            comp_data = {
                'brand': app.config.get('COMPANY_BRAND'),
                'legal_name': app.config.get('COMPANY_LEGAL_NAME'),
                'tagline': app.config.get('COMPANY_TAGLINE'),
                'address': app.config.get('COMPANY_ADDRESS'),
                'phone': app.config.get('COMPANY_PHONE'),
                'email': app.config.get('COMPANY_EMAIL'),
                'npwp': app.config.get('COMPANY_NPWP'),
                'bank_mandiri': app.config.get('COMPANY_BANK_MANDIRI'),
                'bank_bca': app.config.get('COMPANY_BANK_BCA'),
                'bank_holder': app.config.get('COMPANY_BANK_HOLDER'),
                'signer_name': 'Azri Pratama',
                'signer_title': 'Finance & Project Director'
            }

        return {
            'company': comp_data,
            'today_iso': date.today().isoformat()
        }

    # Register Blueprints
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.projects import projects_bp
    from app.routes.po import po_bp
    from app.routes.invoices import invoices_bp
    from app.routes.settings import settings_bp
    from app.routes.setup import setup_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(projects_bp, url_prefix='/projects')
    app.register_blueprint(po_bp, url_prefix='/po')
    app.register_blueprint(invoices_bp, url_prefix='/invoices')
    app.register_blueprint(settings_bp)
    app.register_blueprint(setup_bp)

    from flask import request, redirect, url_for

    @app.before_request
    def check_initial_setup():
        # Allow static files and setup endpoints freely
        if request.path.startswith('/static') or request.path.startswith('/setup'):
            return

        try:
            from app.services.company_service import get_company_settings
            company = get_company_settings()
            if not company.is_setup_completed:
                return redirect(url_for('setup.index'))
        except Exception:
            pass

    return app
