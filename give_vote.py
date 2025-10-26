from sklearn.neighbors import KNeighborsClassifier
import cv2
import pickle
import numpy as np
import os
import csv
import time
from datetime import datetime
from win32com.client import Dispatch
import sys

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app import create_app, db
from app.models.user import User, Voter, EventRegistration
from app.models.event import Event
from app.models.vote import Vote
from app.utils.face_recognition import face_recognizer

def speak(str1):
    speak = Dispatch(("SAPI.SpVoice"))
    speak.Speak(str1)

def check_voting_eligibility(aadhar_number, event_code):
    """Check if user is eligible to vote in this event"""
    app = create_app()
    with app.app_context():
        # Find voter by aadhar (assuming aadhar is stored in voter profile)
        voter = Voter.query.join(User).filter(User.email.like(f"%{aadhar_number}%")).first()
        
        if not voter:
            return False, "Voter not found"
        
        event = Event.query.filter_by(event_code=event_code).first()
        if not event:
            return False, "Event not found"
        
        # Check registration and approval
        registration = EventRegistration.query.filter_by(
            event_id=event.id,
            voter_id=voter.id,
            approved=True
        ).first()
        
        if not registration:
            return False, "Not approved for this event"
        
        # Check if already voted
        existing_vote = Vote.query.filter_by(
            event_id=event.id,
            voter_id=voter.id
        ).first()
        
        if existing_vote:
            return False, "Already voted"
        
        # Check event phase
        if event.phase != 'voting':
            return False, "Voting not active"
        
        return True, "Eligible"

def record_vote(aadhar_number, event_code, vote_option):
    """Record vote in database"""
    app = create_app()
    with app.app_context():
        voter = Voter.query.join(User).filter(User.email.like(f"%{aadhar_number}%")).first()
        event = Event.query.filter_by(event_code=event_code).first()
        
        if voter and event:
            vote = Vote(
                event_id=event.id,
                voter_id=voter.id,
                vote_option=vote_option
            )
            db.session.add(vote)
            db.session.commit()
            
            # Also record in CSV for backup
            ts = time.time()
            date = datetime.fromtimestamp(ts).strftime("%d-%m-%Y")
            timestamp = datetime.fromtimestamp(ts).strftime("%H:%M-%S")
            
            with open("Votes.csv", "a", newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow([aadhar_number, vote_option, date, timestamp])
            
            return True
    return False

def smart_voting_interface(event_code):
    """Enhanced voting interface with face recognition"""
    
    # Verify event exists
    app = create_app()
    with app.app_context():
        event = Event.query.filter_by(event_code=event_code).first()
        if not event:
            speak("Event not found")
            print("❌ Event not found")
            return
        
        options = event.get_options_list()
        print(f"🎯 Event: {event.title}")
        print("Options:")
        for i, option in enumerate(options, 1):
            print(f"  {i}. {option}")
    
    # Initialize camera
    video = cv2.VideoCapture(0)
    
    # Create voting interface background
    imgBackground = np.zeros((600, 800, 3), np.uint8)
    cv2.putText(imgBackground, f"EVENT: {event.title}", (50, 50), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    y_offset = 100
    for i, option in enumerate(options, 1):
        cv2.putText(imgBackground, f"Press '{i}' for: {option}", (50, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        y_offset += 30
    
    cv2.putText(imgBackground, "Press 'q' to quit", (50, 500), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    
    recognized_voter = None
    
    while True:
        ret, frame = video.read()
        if not ret:
            break
        
        # Face recognition
        if recognized_voter is None:
            voter_id = face_recognizer.recognize_face(frame)
            if voter_id:
                recognized_voter = voter_id
                speak(f"Welcome voter {voter_id}")
                print(f"✅ Recognized voter: {voter_id}")
        
        # Display recognition status
        status_text = f"Recognized: {recognized_voter}" if recognized_voter else "Please look at camera"
        cv2.putText(frame, status_text, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Combine with background
        imgBackground[100:100+480, 100:100+640] = frame
        cv2.imshow('Smart Voting System', imgBackground)
        
        k = cv2.waitKey(1)
        
        # Handle voting
        if recognized_voter and k in [ord(str(i)) for i in range(1, len(options)+1)]:
            vote_index = int(chr(k)) - 1
            vote_option = options[vote_index]
            
            # Check eligibility
            eligible, message = check_voting_eligibility(recognized_voter, event_code)
            
            if eligible:
                success = record_vote(recognized_voter, event_code, vote_option)
                if success:
                    speak("Your vote has been recorded. Thank you for voting.")
                    print("✅ Vote recorded successfully!")
                    time.sleep(3)
                    break
                else:
                    speak("Error recording vote. Please try again.")
                    print("❌ Error recording vote")
            else:
                speak(message)
                print(f"❌ {message}")
                break
        
        if k == ord('q'):
            break
    
    video.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        event_code = sys.argv[1]
    else:
        event_code = input("Enter event code: ")
    
    smart_voting_interface(event_code)