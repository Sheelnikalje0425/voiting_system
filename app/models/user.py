from app import db, login_manager
from flask_login import UserMixin
from datetime import datetime, date
from sqlalchemy import Date

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin' or 'voter'
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    admin_profile = db.relationship('Admin', backref='user', uselist=False, lazy=True)
    voter_profile = db.relationship('Voter', backref='user', uselist=False, lazy=True)
    
    def __repr__(self):
        return f"User('{self.email}', '{self.role}')"

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    organization = db.Column(db.String(200))
    bio = db.Column(db.Text)
    
    # Relationships
    events = db.relationship('Event', backref='admin', lazy=True)
    
    def __repr__(self):
        return f"Admin('{self.user.email}')"

class Voter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    address = db.Column(db.Text)
    voter_id_proof = db.Column(db.String(300))  # Path to ID proof file
    date_of_birth = db.Column(db.Date, nullable=False)  # FIXED: Added nullable=False
    verification_status = db.Column(db.String(20), default='pending')  # pending, verified, rejected
    
    # Relationships
    votes = db.relationship('Vote', backref='voter', lazy=True)
    event_registrations = db.relationship('EventRegistration', backref='voter', lazy=True)
    
    def __repr__(self):
        return f"Voter('{self.user.email}')"

class EventRegistration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    voter_id = db.Column(db.Integer, db.ForeignKey('voter.id'), nullable=False)
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)
    approved = db.Column(db.Boolean, default=False)
    approved_at = db.Column(db.DateTime)
    
    def __repr__(self):
        return f"EventRegistration('{self.voter.user.email}', '{self.event.title}')"