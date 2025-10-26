from app import db
from datetime import datetime

class ForumPost(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    upvotes = db.Column(db.Integer, default=0)
    downvotes = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    parent_id = db.Column(db.Integer, db.ForeignKey('forum_post.id'), nullable=True)
    
    # Relationships
    user = db.relationship('User', backref='forum_posts')
    replies = db.relationship('ForumPost', backref=db.backref('parent', remote_side=[id]), lazy=True)
    
    def __repr__(self):
        return f"ForumPost('{self.user.email}', '{self.content[:50]}...')"