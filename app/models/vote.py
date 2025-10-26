from app import db
from datetime import datetime

class Vote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    voter_id = db.Column(db.Integer, db.ForeignKey('voter.id'), nullable=False)
    vote_option = db.Column(db.String(200), nullable=False)
    voted_at = db.Column(db.DateTime, default=datetime.utcnow)
    ip_address = db.Column(db.String(45))
    
    # Ensure one vote per voter per event
    __table_args__ = (db.UniqueConstraint('event_id', 'voter_id', name='unique_vote_per_event'),)
    
    def __repr__(self):
        return f"Vote('{self.voter.user.email}', '{self.event.title}', '{self.vote_option}')"