import os
import sys
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.company_setting import CompanySetting
from app.services.sample_data_service import populate_sample_data

def seed_database(force_sample=False):
    app = create_app()
    with app.app_context():
        # Create all database tables
        db.create_all()
        print("Database schema verified.")

        # 1. Default Admin User
        admin = User.query.filter_by(role='Admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@azripro-one.co.id',
                full_name='Azri Pratama',
                role='Admin',
                is_active=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Default admin user ready: admin / admin123")
        else:
            print("Admin user verified.")

        # 2. Company Setting
        company_setting = CompanySetting.query.first()
        if not company_setting:
            company_setting = CompanySetting(
                brand='Azripro ONE',
                legal_name='PT Azripro One Solusi Proyek',
                tagline='Project Management, Procurement & Financial Operations',
                address='BSD Green Office Park 6 Lt. 4, Jl. Grand Boulevard, Tangerang Selatan 15345',
                phone='(021) 5091-7740',
                email='finance@azripro-one.co.id',
                npwp='04.921.630.8-411.000',
                bank_mandiri='Bank Mandiri (Cab. BSD City) — 164-00-0882914-2',
                bank_bca='Bank BCA (KCP Bintaro Jaya) — 680-554-1920',
                bank_holder='Azripro ONE (PT Azripro One Solusi Proyek)',
                signer_name='Azri Pratama',
                signer_title='Finance & Project Director',
                is_setup_completed=False
            )
            db.session.add(company_setting)
            db.session.commit()
            print("Company settings initialized.")

        # Check if sample data is requested via CLI or env
        if force_sample or os.environ.get('INITIAL_DATA_MODE') == 'sample':
            populate_sample_data(admin.id)
            company_setting.is_setup_completed = True
            db.session.commit()
            print("Sample data populated successfully.")
        else:
            print("Database ready. First-run setup wizard enabled (Sample vs Blank).")

if __name__ == '__main__':
    force = '--sample' in sys.argv
    seed_database(force_sample=force)
