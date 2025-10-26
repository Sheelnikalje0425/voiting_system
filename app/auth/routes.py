from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models.user import User, Admin, Voter
from config.security import hash_password, verify_password
from datetime import datetime, date
import cv2
import numpy as np
import os
import pickle

# Define blueprint with explicit template folder
auth_bp = Blueprint('auth', __name__, template_folder='templates')

def register_face_for_voter(voter_email, face_file):
    """Register face for voter after account creation"""
    try:
        # Convert uploaded file to OpenCV image
        file_bytes = np.frombuffer(face_file.read(), np.uint8)
        frame = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        
        if frame is None:
            return False, "Invalid image"
        
        # Load face detector
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        if face_cascade.empty():
            return False, "Face detector not available"
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) == 0:
            return False, "No face detected in the image"
        
        # Process detected face
        faces_data = []
        for (x, y, w, h) in faces:
            crop_img = frame[y:y+h, x:x+w]
            resized_img = cv2.resize(crop_img, (50, 50))
            faces_data.append(resized_img)
        
        # Save face data
        from config.settings import Config
        os.makedirs(Config.FACE_DATA_PATH, exist_ok=True)
        
        faces_data = np.asarray(faces_data)
        faces_data = faces_data.reshape((len(faces_data), -1))
        
        # Update names file
        names_file = os.path.join(Config.FACE_DATA_PATH, 'names.pkl')
        if os.path.exists(names_file):
            with open(names_file, 'rb') as f:
                names = pickle.load(f)
        else:
            names = []
        
        names.extend([voter_email] * len(faces_data))
        
        with open(names_file, 'wb') as f:
            pickle.dump(names, f)
        
        # Update faces data file
        faces_file_path = os.path.join(Config.FACE_DATA_PATH, 'faces_data.pkl')
        if os.path.exists(faces_file_path):
            with open(faces_file_path, 'rb') as f:
                existing_faces = pickle.load(f)
            faces_data = np.append(existing_faces, faces_data, axis=0)
        
        with open(faces_file_path, 'wb') as f:
            pickle.dump(faces_data, f)
        
        print(f"✅ Face data saved for {voter_email}: {len(faces_data)} total faces")
        return True, "Face registered successfully"
        
    except Exception as e:
        print(f"❌ Face registration error: {e}")
        return False, f"Face registration error: {str(e)}"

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
            
            # Store voter info in session for face registration
            session['pending_face_registration'] = {
                'voter_id': voter.id,
                'email': email,
                'name': name
            }
            
            flash('Voter account created! Please complete face registration.', 'success')
            return redirect(url_for('auth.register_face'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Registration failed: {str(e)}', 'danger')
            return render_template('register_voter.html')
    
    return render_template('register_voter.html')

@auth_bp.route('/register/face', methods=['GET', 'POST'])
def register_face():
    """Face registration after voter registration"""
    if 'pending_face_registration' not in session:
        flash('Please complete voter registration first.', 'warning')
        return redirect(url_for('auth.register_voter'))
    
    voter_info = session['pending_face_registration']
    
    if request.method == 'POST':
        if 'face_data' in request.files:
            face_file = request.files['face_data']
            if face_file and face_file.filename != '':
                # Process face registration
                success, message = register_face_for_voter(voter_info['email'], face_file)
                
                if success:
                    session.pop('pending_face_registration', None)
                    flash('Face registration completed successfully! You can now login.', 'success')
                    return redirect(url_for('auth.login'))
                else:
                    flash(f'Face registration failed: {message}', 'danger')
            else:
                flash('Please capture your face before submitting.', 'danger')
    
    return render_template('register_face.html', voter_info=voter_info)

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))