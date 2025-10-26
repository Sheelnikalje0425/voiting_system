from app import db
from app.models.event import Event
from app.models.vote import Vote
from app.models.user import EventRegistration
from datetime import datetime

class VotingSystem:
    @staticmethod
    def check_voting_eligibility(voter_id, event_code):
        """Check if voter is eligible to vote in the event"""
        event = Event.query.filter_by(event_code=event_code).first()
        
        if not event:
            return False, "Event not found"
        
        # Check if event is in voting phase
        if event.phase != 'voting':
            return False, "Voting is not active for this event"
        
        # Check if voter is approved for this event
        registration = EventRegistration.query.filter_by(
            event_id=event.id,
            voter_id=voter_id,
            approved=True
        ).first()
        
        if not registration:
            return False, "You are not approved to vote in this event"
        
        # Check if already voted
        existing_vote = Vote.query.filter_by(
            event_id=event.id,
            voter_id=voter_id
        ).first()
        
        if existing_vote:
            return False, "You have already voted in this event"
        
        # Check if event is within voting period
        now = datetime.utcnow()
        if now < event.start_time or now > event.end_time:
            return False, "Voting period has ended"
        
        return True, "Eligible to vote"
    
    @staticmethod
    def cast_vote(voter_id, event_code, vote_option, ip_address=None):
        """Cast a vote in the event"""
        event = Event.query.filter_by(event_code=event_code).first()
        
        if not event:
            return False, "Event not found"
        
        # Check eligibility
        eligible, message = VotingSystem.check_voting_eligibility(voter_id, event_code)
        if not eligible:
            return False, message
        
        # Record vote
        vote = Vote(
            event_id=event.id,
            voter_id=voter_id,
            vote_option=vote_option,
            ip_address=ip_address
        )
        
        try:
            db.session.add(vote)
            db.session.commit()
            return True, "Vote recorded successfully"
        except Exception as e:
            db.session.rollback()
            return False, f"Error recording vote: {str(e)}"
    
    @staticmethod
    def get_event_results(event_code):
        """Get results for an event"""
        event = Event.query.filter_by(event_code=event_code).first()
        
        if not event:
            return None
        
        return event.get_results()
    
    @staticmethod
    def auto_update_event_phases():
        """Automatically update event phases based on time"""
        now = datetime.utcnow()
        events = Event.query.filter_by(is_active=True).all()
        
        updated_count = 0
        for event in events:
            old_phase = event.phase
            
            if now < event.start_time:
                new_phase = 'registration'
            elif event.start_time <= now <= event.end_time:
                new_phase = 'voting'
            else:
                new_phase = 'results'
            
            if old_phase != new_phase:
                event.phase = new_phase
                updated_count += 1
        
        if updated_count > 0:
            db.session.commit()
        
        return updated_count