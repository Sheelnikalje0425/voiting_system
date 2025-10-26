import os
import shutil
import sqlite3

def reset_database():
    """Completely reset the database"""
    print("🔄 Resetting database...")
    
    # List of database files to remove
    db_files = [
        'database/voting_system.db',
        'voting_system.db',
        'test.db'
    ]
    
    # Remove database files
    for db_file in db_files:
        if os.path.exists(db_file):
            os.remove(db_file)
            print(f"✅ Removed: {db_file}")
    
    # Remove database directory if empty
    if os.path.exists('database') and not os.listdir('database'):
        os.rmdir('database')
        print("✅ Removed empty database directory")
    
    # Create fresh database directory
    os.makedirs('database', exist_ok=True)
    print("✅ Created fresh database directory")
    
    # Create a proper SQLite database file
    db_path = 'database/voting_system.db'
    try:
        conn = sqlite3.connect(db_path)
        
        # Test the database
        cursor = conn.cursor()
        cursor.execute("SELECT sqlite_version();")
        version = cursor.fetchone()
        print(f"✅ SQLite version: {version[0]}")
        
        conn.close()
        print("✅ Database file created and tested successfully")
        
    except Exception as e:
        print(f"❌ Error creating database: {e}")

if __name__ == "__main__":
    reset_database()