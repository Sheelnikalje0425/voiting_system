from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, session
from flask_login import login_required, current_user
from app import db
from app.models.user import User, Voter, EventRegistration
from app.models.event import Event
from app.models.vote import Vote
from app.models.forum import ForumPost
from app.utils.face_recognition import face_recognizer
from datetime import datetime
import cv2
import numpy as np

# Define blueprint with explicit template folder
voter_bp = Blueprint('voter', __name__, template_folder='templates')

def get_voter_profile():
    """Safely get voter profile with error handling"""
    if not current_user.is_authenticated or current_user.role != 'voter':
        return None
    
    # Ensure we're getting the fresh profile from database
    voter_profile = Voter.query.filter_by(user_id=current_user.id).first()
    return voter_profile

def voter_required(f):
    """Decorator to ensure user is a voter with valid profile"""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.role != 'voter':
            flash('Access denied! Voter area only.', 'danger')
            return redirect(url_for('auth.login'))
        
        voter_profile = get_voter_profile()
        if not voter_profile:
            flash('Voter profile not found. Please contact administrator.', 'danger')
            return redirect(url_for('auth.logout'))
        
        return f(*args, **kwargs)
    return decorated_function

@voter_bp.route('/dashboard')
@login_required
@voter_required
def dashboard():
    try:
        voter_profile = get_voter_profile()
        
        # Get voter's registered events
        registrations = EventRegistration.query.filter_by(voter_id=voter_profile.id).all()
        registered_events = [reg.event for reg in registrations if reg.approved]
        pending_events = [reg.event for reg in registrations if not reg.approved]
        
        # Get available events to join
        available_events = Event.query.filter(
            Event.phase == 'registration',
            Event.is_active == True,
            Event.end_time > datetime.utcnow()
        ).all()
        
        # Filter out events already registered
        available_events = [event for event in available_events 
                           if event not in [reg.event for reg in registrations]]
        
        stats = {
            'registered_events': len(registered_events),
            'pending_approval': len(pending_events),
            'votes_cast': Vote.query.filter_by(voter_id=voter_profile.id).count(),
            'available_events': len(available_events)
        }
        
        return render_template('voter_dashboard.html',
                             registered_events=registered_events,
                             pending_events=pending_events,
                             available_events=available_events,
                             stats=stats)
                             
    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}', 'danger')
        return redirect(url_for('auth.logout'))

@voter_bp.route('/events/join', methods=['GET', 'POST'])
@login_required
@voter_required
def join_event():
    voter_profile = get_voter_profile()
    
    if request.method == 'POST':
        event_code = request.form.get('event_code')
        
        event = Event.query.filter_by(event_code=event_code).first()
        
        if not event:
            flash('Invalid event code!', 'danger')
            return redirect(url_for('voter.join_event'))
        
        # Check if already registered
        existing_reg = EventRegistration.query.filter_by(
            event_id=event.id,
            voter_id=voter_profile.id
        ).first()
        
        if existing_reg:
            flash('You are already registered for this event!', 'warning')
            return redirect(url_for('voter.dashboard'))
        
        # Register for event
        registration = EventRegistration(
            event_id=event.id,
            voter_id=voter_profile.id
        )
        
        db.session.add(registration)
        db.session.commit()
        
        flash('Successfully registered for the event! Waiting for admin approval.', 'success')
        return redirect(url_for('voter.dashboard'))
    
    return render_template('join_event.html')

@voter_bp.route('/vote/<string:event_code>/verify', methods=['GET', 'POST'])
@login_required
@voter_required
def verify_face_for_voting(event_code):
    """Face verification before voting"""
    voter_profile = get_voter_profile()
    
    event = Event.query.filter_by(event_code=event_code).first_or_404()
    
    # Check if voter is approved for this event
    registration = EventRegistration.query.filter_by(
        event_id=event.id,
        voter_id=voter_profile.id,
        approved=True
    ).first()
    
    if not registration:
        flash('You are not approved to vote in this event!', 'danger')
        return redirect(url_for('voter.dashboard'))
    
    # Check if already voted
    existing_vote = Vote.query.filter_by(
        event_id=event.id,
        voter_id=voter_profile.id
    ).first()
    
    if existing_vote:
        flash('You have already voted in this event!', 'warning')
        return redirect(url_for('voter.dashboard'))
    
    # Check if event is in voting phase
    if event.phase != 'voting':
        flash('Voting is not active for this event!', 'warning')
        return redirect(url_for('voter.dashboard'))
    
    if request.method == 'POST':
        if 'face_frame' in request.files:
            face_file = request.files['face_frame']
            
            # Convert to OpenCV format
            file_bytes = np.frombuffer(face_file.read(), np.uint8)
            frame = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
            
            if frame is not None:
                # Perform face recognition
                recognized_voter_id = face_recognizer.recognize_face(frame)
                
                # Get expected voter identifier (using email)
                expected_voter_id = current_user.email
                
                if recognized_voter_id and recognized_voter_id == expected_voter_id:
                    # Store verification in session
                    session[f'face_verified_{event_code}'] = True
                    session[f'verification_time_{event_code}'] = datetime.utcnow().isoformat()
                    
                    flash('Face verification successful! Proceeding to voting...', 'success')
                    return redirect(url_for('voter.vote', event_code=event_code))
                else:
                    flash('Face verification failed. Please try again.', 'danger')
            else:
                flash('Error processing face image.', 'danger')
    
    return render_template('face_verification.html', event=event)

@voter_bp.route('/vote/<string:event_code>', methods=['GET', 'POST'])
@login_required
@voter_required
def vote(event_code):
    """Voting booth - requires face verification"""
    # Check if face verification was completed
    if not session.get(f'face_verified_{event_code}'):
        flash('Face verification required before voting.', 'warning')
        return redirect(url_for('voter.verify_face_for_voting', event_code=event_code))
    
    # Check verification timeout (5 minutes)
    verification_time = session.get(f'verification_time_{event_code}')
    if verification_time:
        verification_dt = datetime.fromisoformat(verification_time)
        if (datetime.utcnow() - verification_dt).seconds > 300:
            session.pop(f'face_verified_{event_code}', None)
            session.pop(f'verification_time_{event_code}', None)
            flash('Face verification expired. Please verify again.', 'warning')
            return redirect(url_for('voter.verify_face_for_voting', event_code=event_code))
    
    voter_profile = get_voter_profile()
    event = Event.query.filter_by(event_code=event_code).first_or_404()
    
    # Check if voter is approved for this event
    registration = EventRegistration.query.filter_by(
        event_id=event.id,
        voter_id=voter_profile.id,
        approved=True
    ).first()
    
    if not registration:
        flash('You are not approved to vote in this event!', 'danger')
        return redirect(url_for('voter.dashboard'))
    
    # Check if already voted
    existing_vote = Vote.query.filter_by(
        event_id=event.id,
        voter_id=voter_profile.id
    ).first()
    
    if existing_vote:
        flash('You have already voted in this event!', 'warning')
        return redirect(url_for('voter.dashboard'))
    
    # Check if event is in voting phase
    if event.phase != 'voting':
        flash('Voting is not active for this event!', 'warning')
        return redirect(url_for('voter.dashboard'))
    
    if request.method == 'POST':
        vote_option = request.form.get('vote_option')
        
        if not vote_option:
            flash('Please select an option!', 'danger')
            return redirect(url_for('voter.vote', event_code=event_code))
        
        # Record vote
        vote = Vote(
            event_id=event.id,
            voter_id=voter_profile.id,
            vote_option=vote_option,
            ip_address=request.remote_addr
        )
        
        db.session.add(vote)
        db.session.commit()
        
        # Clear verification after voting
        session.pop(f'face_verified_{event_code}', None)
        session.pop(f'verification_time_{event_code}', None)
        
        flash('Your vote has been recorded successfully!', 'success')
        return redirect(url_for('voter.dashboard'))
    
    options = event.get_options_list()
    return render_template('voting_booth.html', event=event, options=options)

@voter_bp.route('/my_events')
@login_required
@voter_required
def my_events():
    voter_profile = get_voter_profile()
    
    registrations = EventRegistration.query.filter_by(voter_id=voter_profile.id).all()
    
    approved_events = [reg for reg in registrations if reg.approved]
    pending_events = [reg for reg in registrations if not reg.approved]
    
    return render_template('my_events.html',
                         approved_events=approved_events,
                         pending_events=pending_events)

@voter_bp.route('/results/<string:event_code>')
@login_required
@voter_required
def view_results(event_code):
    voter_profile = get_voter_profile()
    
    event = Event.query.filter_by(event_code=event_code).first_or_404()
    
    # Check if voter is registered and approved
    registration = EventRegistration.query.filter_by(
        event_id=event.id,
        voter_id=voter_profile.id,
        approved=True
    ).first()
    
    if not registration:
        flash('You are not registered for this event!', 'danger')
        return redirect(url_for('voter.dashboard'))
    
    # Check if results are available
    if event.phase != 'results':
        flash('Results are not available yet!', 'warning')
        return redirect(url_for('voter.dashboard'))
    
    results = event.get_results()
    voter_vote = Vote.query.filter_by(
        event_id=event.id,
        voter_id=voter_profile.id
    ).first()
    
    return render_template('vote_results.html',
                         event=event, 
                         results=results,
                         voter_vote=voter_vote)

@voter_bp.route('/forum/<string:event_code>', methods=['GET', 'POST'])
@login_required
@voter_required
def event_forum(event_code):
    voter_profile = get_voter_profile()
    
    event = Event.query.filter_by(event_code=event_code).first_or_404()
    
    # Check if voter is registered
    registration = EventRegistration.query.filter_by(
        event_id=event.id,
        voter_id=voter_profile.id,
        approved=True
    ).first()
    
    if not registration:
        flash('You are not registered for this event!', 'danger')
        return redirect(url_for('voter.dashboard'))
    
    if request.method == 'POST':
        content = request.form.get('content')
        parent_id = request.form.get('parent_id')
        
        if content:
            post = ForumPost(
                event_id=event.id,
                user_id=current_user.id,
                content=content,
                parent_id=parent_id if parent_id else None
            )
            
            db.session.add(post)
            db.session.commit()
            
            flash('Post added successfully!', 'success')
            return redirect(url_for('voter.event_forum', event_code=event_code))
    
    # Get forum posts
    posts = ForumPost.query.filter_by(
        event_id=event.id,
        parent_id=None
    ).order_by(ForumPost.created_at.desc()).all()
    
    return render_template('forum.html', event=event, posts=posts)