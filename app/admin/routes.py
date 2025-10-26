from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.user import User, Admin, Voter, EventRegistration
from app.models.event import Event
from app.models.vote import Vote
from config.security import generate_event_code
import json
from datetime import datetime

# Define blueprint with explicit template folder
admin_bp = Blueprint('admin', __name__, template_folder='templates')

def get_admin_profile():
    """Safely get admin profile with error handling"""
    if not current_user.is_authenticated or current_user.role != 'admin':
        return None
    
    # Ensure we're getting the fresh profile from database
    admin_profile = Admin.query.filter_by(user_id=current_user.id).first()
    return admin_profile

def admin_required(f):
    """Decorator to ensure user is an admin with valid profile"""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.role != 'admin':
            flash('Access denied! Admin area only.', 'danger')
            return redirect(url_for('auth.login'))
        
        admin_profile = get_admin_profile()
        if not admin_profile:
            flash('Admin profile not found. Please contact administrator.', 'danger')
            return redirect(url_for('auth.logout'))
        
        return f(*args, **kwargs)
    return decorated_function

# Then define routes
@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    admin_profile = get_admin_profile()
    
    # Get admin's events
    events = Event.query.filter_by(admin_id=admin_profile.id).all()
    
    stats = {
        'total_events': len(events),
        'active_events': len([e for e in events if e.is_active]),
        'total_votes': sum([e.get_vote_count() for e in events]),
        'pending_approvals': EventRegistration.query.filter_by(approved=False).count()
    }
    
    return render_template('admin_dashboard.html', events=events, stats=stats)

@admin_bp.route('/events/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_event():
    admin_profile = get_admin_profile()
    
    if request.method == 'POST':
        try:
            title = request.form.get('title')
            description = request.form.get('description')
            event_type = request.form.get('event_type')
            options = request.form.get('options')
            start_time = request.form.get('start_time')
            end_time = request.form.get('end_time')
            
            if not all([title, description, event_type, options, start_time, end_time]):
                flash('Please fill all required fields.', 'danger')
                return render_template('create_event.html')
            
            # Convert options to JSON
            options_list = [opt.strip() for opt in options.split(',')]
            options_json = json.dumps(options_list)
            
            # Create event
            event = Event(
                event_code=generate_event_code(),
                title=title,
                description=description,
                admin_id=admin_profile.id,
                event_type=event_type,
                options=options_json,
                start_time=datetime.fromisoformat(start_time),
                end_time=datetime.fromisoformat(end_time)
            )
            
            db.session.add(event)
            db.session.commit()
            
            flash(f'Event created successfully! Event Code: {event.event_code}', 'success')
            return redirect(url_for('admin.dashboard'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Event creation failed: {str(e)}', 'danger')
            return render_template('create_event.html')
    
    return render_template('create_event.html')

@admin_bp.route('/events/manage')
@login_required
@admin_required
def manage_events():
    admin_profile = get_admin_profile()
    
    events = Event.query.filter_by(admin_id=admin_profile.id).all()
    return render_template('manage_events.html', events=events)

@admin_bp.route('/events/<int:event_id>/change_phase', methods=['POST'])
@login_required
@admin_required
def change_event_phase(event_id):
    admin_profile = get_admin_profile()
    
    event = Event.query.get_or_404(event_id)
    new_phase = request.json.get('phase')
    
    if event.admin_id != admin_profile.id:
        return jsonify({'success': False, 'message': 'Not authorized'})
    
    event.phase = new_phase
    db.session.commit()
    
    return jsonify({'success': True, 'message': f'Event phase changed to {new_phase}'})

@admin_bp.route('/voters/approve')
@login_required
@admin_required
def voter_approval():
    admin_profile = get_admin_profile()
    
    # Get pending registrations for admin's events
    pending_registrations = db.session.query(EventRegistration).join(Event).filter(
        Event.admin_id == admin_profile.id,
        EventRegistration.approved == False
    ).all()
    
    return render_template('voter_approval.html', registrations=pending_registrations)

@admin_bp.route('/voters/<int:registration_id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_voter(registration_id):
    admin_profile = get_admin_profile()
    
    registration = EventRegistration.query.get_or_404(registration_id)
    
    # Check if admin owns this event
    if registration.event.admin_id != admin_profile.id:
        return jsonify({'success': False, 'message': 'Not authorized'})
    
    registration.approved = True
    registration.approved_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Voter approved successfully'})

@admin_bp.route('/results/<int:event_id>')
@login_required
@admin_required
def event_results(event_id):
    admin_profile = get_admin_profile()
    
    event = Event.query.get_or_404(event_id)
    
    # Check if admin owns this event
    if event.admin_id != admin_profile.id:
        flash('Not authorized to view these results.', 'danger')
        return redirect(url_for('admin.dashboard'))
    
    results = event.get_results()
    return render_template('results_management.html', event=event, results=results)