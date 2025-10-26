import os
import uuid
from werkzeug.utils import secure_filename
from config.settings import Config
from config.security import allowed_file

def save_uploaded_file(file, subfolder=''):
    """Save uploaded file and return filename"""
    if file and allowed_file(file.filename):
        # Generate unique filename
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        
        # Create upload directory if it doesn't exist
        upload_dir = os.path.join(Config.UPLOAD_FOLDER, subfolder)
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save file
        file_path = os.path.join(upload_dir, unique_filename)
        file.save(file_path)
        
        return unique_filename
    return None

def get_file_path(filename, subfolder=''):
    """Get full path for uploaded file"""
    return os.path.join(Config.UPLOAD_FOLDER, subfolder, filename)

def delete_uploaded_file(filename, subfolder=''):
    """Delete uploaded file"""
    try:
        file_path = get_file_path(filename, subfolder)
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
    except Exception as e:
        print(f"Error deleting file: {e}")
    return False