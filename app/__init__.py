from flask import Flask, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config.settings import Config
import os

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Ensure all required directories exist
    required_dirs = [
        os.path.dirname(Config.DATABASE_PATH),  # database directory
        Config.UPLOAD_FOLDER,
        os.path.join(Config.UPLOAD_FOLDER, 'id_proofs'),
        os.path.join(Config.UPLOAD_FOLDER, 'event_banners'),
        os.path.join(Config.UPLOAD_FOLDER, 'user_photos'),
        Config.FACE_DATA_PATH,
        Config.MODEL_PATH
    ]
    
    for directory in required_dirs:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Directory ensured: {directory}")
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    
    # Login manager configuration
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'
    
    # Import models here to avoid circular imports
    with app.app_context():
        # Import all models
        from app.models.user import User, Admin, Voter
        from app.models.event import Event
        from app.models.vote import Vote
        from app.models.forum import ForumPost
        
        # Create all tables with error handling
        try:
            db.create_all()
            print("✅ Database tables created/verified successfully!")
        except Exception as e:
            print(f"❌ Error creating database tables: {e}")
            # Try to recreate the database file
            try:
                if os.path.exists(Config.DATABASE_PATH):
                    os.remove(Config.DATABASE_PATH)
                    print("✅ Removed corrupted database file")
                
                db.create_all()
                print("✅ Successfully recreated database tables")
            except Exception as e2:
                print(f"❌ Critical error: Could not create database - {e2}")
                raise
    
    # Register blueprints
    from app.auth.routes import auth_bp
    from app.admin.routes import admin_bp
    from app.voter.routes import voter_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(voter_bp, url_prefix='/voter')
    
    # User loader for Flask-Login
    from app.models.user import User
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Main dashboard route
    @app.route('/')
    def dashboard():
        from flask_login import current_user
        
        if current_user.is_authenticated:
            if current_user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            else:
                return redirect(url_for('voter.dashboard'))
        
        # Show public dashboard for non-authenticated users
        stats = {
            'total_events': 0,
            'active_events': 0, 
            'total_votes': 0,
            'pending_approvals': 0
        }
        return render_template('dashboard.html', stats=stats)
    
    return app