import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production-2024')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # Database - Fix the path issue
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'voting_system.db')
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{DATABASE_PATH}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # File Uploads
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_FILE_SIZE', 16777216))
    
    # Paths
    FACE_DATA_PATH = os.path.join(BASE_DIR, 'data')
    MODEL_PATH = os.path.join(BASE_DIR, 'data', 'models')
    
    # Server
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # Face Recognition Settings
    FACE_CONFIDENCE_THRESHOLD = 0.6
    FACE_TRAINING_SAMPLES = 51
    FACE_IMAGE_SIZE = 50
    
    # Security
    MIN_PASSWORD_LENGTH = 8
    SESSION_TIMEOUT = 3600  # 1 hour
    MAX_LOGIN_ATTEMPTS = 5
    
    # Voting
    MAX_OPTIONS_PER_EVENT = 10
    MIN_VOTERS_PER_EVENT = 1
    AUTO_PHASE_UPDATE = True
    
    # Allowed file extensions
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf'}