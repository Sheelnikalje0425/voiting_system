#!/usr/bin/env python3
"""
Database setup script for Smart Election System
"""
import os
import sys

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

def create_directories():
    """Create necessary directories"""
    directories = [
        'uploads/id_proofs',
        'uploads/event_banners', 
        'uploads/user_photos',
        'data/models',
        'database/migrations',
        'backups'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Created directory: {directory}")

def setup_complete_system():
    """Setup complete system including environment and database"""
    print("🚀 Setting up Smart Election System...")
    
    # Create directories
    create_directories()
    
    # Initialize database
    try:
        from database.init_database import init_database
        init_database()
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        print("Please install dependencies first")
        return
    
    print("🎉 System setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Run: python run.py")
    print("2. Access: http://localhost:5000")
    print("3. Login with:")
    print("   - Admin: admin@smartelection.com / admin123")
    print("   - Voter: voter@example.com / voter123")

if __name__ == "__main__":
    setup_complete_system()