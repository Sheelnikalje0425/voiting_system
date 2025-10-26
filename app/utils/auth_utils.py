from flask import session
from functools import wraps

def role_required(role):
    """Decorator to require specific role"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not hasattr(session, 'user_role') or session.get('user_role') != role:
                return "Access denied", 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def admin_required(f):
    """Decorator to require admin role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        from flask_login import current_user
        if not current_user.is_authenticated or current_user.role != 'admin':
            from flask import redirect, url_for, flash
            flash('Access denied! Admin only.', 'danger')
            return redirect(url_for('voter.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def voter_required(f):
    """Decorator to require voter role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        from flask_login import current_user
        if not current_user.is_authenticated or current_user.role != 'voter':
            from flask import redirect, url_for, flash
            flash('Access denied! Voter only.', 'danger')
            return redirect(url_for('admin.dashboard'))
        return f(*args, **kwargs)
    return decorated_function