from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models.user import User, Admin, Voter
from config.security import hash_password, verify_password
from datetime import datetime, date
import os

# Define blueprint with explicit template folder
auth_bp = Blueprint('auth', __name__, template_folder='templates')

# Then define routes
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('voter.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and verify_password(password, user.password_hash):
            login_user(user)
            user.last_login = db.func.now()
            db.session.commit()
            
            flash('Login successful!', 'success')
            
            if user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            else:
                return redirect(url_for('voter.dashboard'))
        else:
            flash('Login failed. Check email and password.', 'danger')
    
    return render_template('login.html')

@auth_bp.route('/register/admin', methods=['GET', 'POST'])
def register_admin():
    if current_user.is_authenticated:
        return redirect(url_for('admin.dashboard'))
    
    if request.method == 'POST':
        try:
            email = request.form.get('email')
            password = request.form.get('password')
            name = request.form.get('name')
            organization = request.form.get('organization')
            phone = request.form.get('phone')
            
            # Validate required fields
            if not all([email, password, name]):
                flash('Please fill all required fields.', 'danger')
                return render_template('register_admin.html')
            
            # Check if user already exists
            if User.query.filter_by(email=email).first():
                flash('Email already registered!', 'danger')
                return render_template('register_admin.html')
            
            # Create user
            user = User(
                email=email,
                password_hash=hash_password(password),
                role='admin',
                name=name,
                phone=phone
            )
            db.session.add(user)
            db.session.flush()  # Get user ID without committing
            
            # Create admin profile
            admin = Admin(
                user_id=user.id,
                organization=organization or 'Default Organization'
            )
            db.session.add(admin)
            db.session.commit()
            
            flash('Admin account created successfully! Please login.', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Registration failed: {str(e)}', 'danger')
            return render_template('register_admin.html')
    
    return render_template('register_admin.html')

@auth_bp.route('/register/voter', methods=['GET', 'POST'])
def register_voter():
    if current_user.is_authenticated:
        return redirect(url_for('voter.dashboard'))
    
    if request.method == 'POST':
        try:
            email = request.form.get('email')
            password = request.form.get('password')
            name = request.form.get('name')
            address = request.form.get('address')
            date_of_birth_str = request.form.get('date_of_birth')
            phone = request.form.get('phone')
            
            # Validate required fields
            if not all([email, password, name, date_of_birth_str]):
                flash('Please fill all required fields.', 'danger')
                return render_template('register_voter.html')
            
            # Check if user already exists
            if User.query.filter_by(email=email).first():
                flash('Email already registered!', 'danger')
                return render_template('register_voter.html')
            
            # Convert date string to Python date object
            try:
                date_of_birth = datetime.strptime(date_of_birth_str, '%Y-%m-%d').date()
            except ValueError as e:
                flash(f'Invalid date format. Please use YYYY-MM-DD format.', 'danger')
                return render_template('register_voter.html')
            
            # Validate date is not in the future
            if date_of_birth > date.today():
                flash('Date of birth cannot be in the future.', 'danger')
                return render_template('register_voter.html')
            
            # Validate age (at least 18 years old)
            today = date.today()
            age = today.year - date_of_birth.year - ((today.month, today.day) < (date_of_birth.month, date_of_birth.day))
            if age < 18:
                flash('You must be at least 18 years old to register as a voter.', 'danger')
                return render_template('register_voter.html')
            
            # Create user
            user = User(
                email=email,
                password_hash=hash_password(password),
                role='voter',
                name=name,
                phone=phone
            )
            db.session.add(user)
            db.session.flush()  # Get user ID without committing
            
            # Create voter profile with proper date object
            voter = Voter(
                user_id=user.id,
                address=address or 'Not provided',
                date_of_birth=date_of_birth
            )
            db.session.add(voter)
            db.session.commit()
            
            flash('Voter account created successfully! Please login.', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Registration failed: {str(e)}', 'danger')
            return render_template('register_voter.html')
    
    return render_template('register_voter.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))