#!/usr/bin/env python3
"""
Data backup script for Smart Election System
"""
import os
import shutil
import sqlite3
from datetime import datetime

def backup_system():
    """Create backup of system data"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = f"backups/backup_{timestamp}"
    
    # Create backup directory
    os.makedirs(backup_dir, exist_ok=True)
    
    # Backup database
    if os.path.exists("database/voting_system.db"):
        shutil.copy2("database/voting_system.db", f"{backup_dir}/voting_system.db")
        print("✅ Database backed up")
    
    # Backup face data
    if os.path.exists("data"):
        shutil.copytree("data", f"{backup_dir}/data", dirs_exist_ok=True)
        print("✅ Face data backed up")
    
    # Backup votes CSV
    if os.path.exists("Votes.csv"):
        shutil.copy2("Votes.csv", f"{backup_dir}/Votes.csv")
        print("✅ Votes CSV backed up")
    
    print(f"🎉 Backup created: {backup_dir}")

if __name__ == "__main__":
    backup_system()