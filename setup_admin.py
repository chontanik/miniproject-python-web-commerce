from app import create_app, db
from app.models import User
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    # Check if admin already exists
    admin = User.query.filter_by(email='admin@vongola.com').first()
    if not admin:
        print("Creating admin user...")
        admin = User(
            username='Admin',
            email='admin@vongola.com',
            password_hash=generate_password_hash('admin123', method='scrypt'),
            is_admin=True
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin created. Email: admin@vongola.com, Pass: admin123")
    else:
        print("Admin user already exists.")
