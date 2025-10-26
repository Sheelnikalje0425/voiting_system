#!/usr/bin/env python3
"""
Cleanup script for uploaded files
"""
import os
import glob
from datetime import datetime, timedelta

def cleanup_old_uploads(days_old=30):
    """Cleanup uploaded files older than specified days"""
    upload_dirs = ["uploads/id_proofs", "uploads/event_banners", "uploads/user_photos"]
    cutoff_date = datetime.now() - timedelta(days=days_old)
    
    total_deleted = 0
    
    for upload_dir in upload_dirs:
        if os.path.exists(upload_dir):
            for file_path in glob.glob(os.path.join(upload_dir, "*")):
                if os.path.isfile(file_path):
                    file_time = datetime.fromtimestamp(os.path.getctime(file_path))
                    if file_time < cutoff_date:
                        os.remove(file_path)
                        total_deleted += 1
                        print(f"🗑️ Deleted: {file_path}")
    
    print(f"✅ Cleanup completed. Deleted {total_deleted} files.")

if __name__ == "__main__":
    cleanup_old_uploads(30)  # Cleanup files older than 30 days