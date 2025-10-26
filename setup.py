import os
import sys
import sqlite3

def setup_project():
    """Setup the complete project structure and database"""
    print("🚀 Setting up Smart Election System...")
    
    # Create necessary directories
    directories = [
        'uploads/id_proofs',
        'uploads/event_banners', 
        'uploads/user_photos',
        'data/models',
        'database',
        'backups'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    # First create a basic SQLite database
    db_path = 'database/voting_system.db'
    try:
        # Create and test basic database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Test database operations
        cursor.execute("CREATE TABLE IF NOT EXISTS test (id INTEGER PRIMARY KEY, name TEXT)")
        cursor.execute("INSERT INTO test (name) VALUES ('test')")
        cursor.execute("SELECT * FROM test")
        result = cursor.fetchone()
        
        conn.commit()
        conn.close()
        
        if result and result[1] == 'test':
            print("✅ Basic database operations work")
        else:
            print("❌ Basic database test failed")
            return False
            
    except Exception as e:
        print(f"❌ Error creating basic database: {e}")
        return False
    
    # Now initialize Flask-SQLAlchemy database
    try:
        from app import create_app, db
        from app.models.user import User, Admin, Voter
        from config.security import hash_password
        
        app = create_app()
        
        with app.app_context():
            print("🔄 Creating database tables with SQLAlchemy...")
            db.create_all()
            print("✅ Database tables created successfully!")
            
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
                    organization='Smart Election System',
                    bio='System Administrator'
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
                    address='123 Main Street, City, State',
                    verification_status='verified'
                )
                db.session.add(voter_profile)
                db.session.commit()
                print("✅ Sample voter created: voter@example.com / voter123")
            
            print("🎉 Database initialization completed!")
            
    except Exception as e:
        print(f"❌ Error during Flask-SQLAlchemy setup: {e}")
        return False
    
    print("\n📋 Setup completed successfully!")
    print("You can now run: python run.py")
    return True

if __name__ == "__main__":
    success = setup_project()
    if not success:
        print("\n❌ Setup failed. Please check the errors above.")
        sys.exit(1)