import os
import sqlite3

def fix_database_issue():
    """Fix database file and directory issues"""
    print("🔧 Fixing database issues...")
    
    # Create database directory if it doesn't exist
    database_dir = 'database'
    if not os.path.exists(database_dir):
        os.makedirs(database_dir)
        print(f"✅ Created directory: {database_dir}")
    
    # Create database file
    db_path = os.path.join(database_dir, 'voting_system.db')
    try:
        # Try to create the database file
        conn = sqlite3.connect(db_path)
        conn.close()
        print(f"✅ Database file created: {db_path}")
        
        # Set file permissions (Windows)
        if os.name == 'nt':  # Windows
            os.chmod(db_path, 0o666)
            print("✅ Set database file permissions")
            
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        
        # Alternative: Create in current directory
        alt_db_path = 'voting_system.db'
        try:
            conn = sqlite3.connect(alt_db_path)
            conn.close()
            print(f"✅ Created database in current directory: {alt_db_path}")
        except Exception as e2:
            print(f"❌ Alternative also failed: {e2}")
    
    # Create other necessary directories
    directories = ['uploads', 'data', 'backups']
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created directory: {directory}")

if __name__ == "__main__":
    fix_database_issue()