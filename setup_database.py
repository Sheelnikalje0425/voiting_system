import os
import sys

# Add the project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app import create_app, db
from app.models.user import User, Admin, Voter
from config.security import hash_password

def setup_database():
    """Initialize the database with sample data"""
    app = create_app()
    
    with app.app_context():
        # Create all tables (already done in create_app, but ensure)
        db.create_all()
        print("✅ Database tables verified")
        
        # Create sample admin if none exists
        if not User.query.filter_by(role='admin').first():
            admin_user = User(
                email='admin@smartelection.com',
                password_hash=hash_password('admin123'),
                role='admin',
                name='System Administrator',
                phone='+1234567890'
            )
            db.session.add(admin_user)
            db.session.commit()
            
            admin_profile = Admin(
                user_id=admin_user.id,
                organization='Smart Election System'
            )
            db.session.add(admin_profile)
            db.session.commit()
            print("✅ Sample admin created: admin@smartelection.com / admin123")
        
        # Create sample voter if none exists
        if not User.query.filter_by(role='voter').first():
            voter_user = User(
                email='voter@example.com',
                password_hash=hash_password('voter123'),
                role='voter',
                name='John Voter',
                phone='+1234567891'
            )
            db.session.add(voter_user)
            db.session.commit()
            
            voter_profile = Voter(
                user_id=voter_user.id,
                address='123 Main Street, City, State'
            )
            db.session.add(voter_profile)
            db.session.commit()
            print("✅ Sample voter created: voter@example.com / voter123")
        
        print("🎉 Database setup completed!")

if __name__ == "__main__":
    setup_database()