from app import db
from datetime import datetime

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_code = db.Column(db.String(20), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    admin_id = db.Column(db.Integer, db.ForeignKey('admin.id'), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)  # election, poll, survey
    options = db.Column(db.Text, nullable=False)  # JSON string of options/candidates
    phase = db.Column(db.String(20), default='registration')  # registration, voting, results
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    votes = db.relationship('Vote', backref='event', lazy=True)
    registrations = db.relationship('EventRegistration', backref='event', lazy=True)
    forum_posts = db.relationship('ForumPost', backref='event', lazy=True)
    
    def __repr__(self):
        return f"Event('{self.title}', '{self.event_code}')"
    
    def get_options_list(self):
        """Convert options string to list"""
        import json
        return json.loads(self.options) if self.options else []

    def get_vote_count(self):
        """Get total votes for this event"""
        from app.models.vote import Vote
        return Vote.query.filter_by(event_id=self.id).count()
    
    def get_results(self):
        """Calculate voting results"""
        from app.models.vote import Vote
        from collections import Counter
        
        votes = Vote.query.filter_by(event_id=self.id).all()
        vote_counts = Counter([vote.vote_option for vote in votes])
        
        results = []
        for option in self.get_options_list():
            results.append({
                'option': option,
                'votes': vote_counts.get(option, 0),
                'percentage': (vote_counts.get(option, 0) / len(votes)) * 100 if votes else 0
            })
        
        return results