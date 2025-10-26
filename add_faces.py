import cv2
import pickle
import numpy as np
import os
import sys

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

try:
    from app import create_app, db
    from app.models.user import User, Voter
    from config.settings import Config
except ImportError as e:
    print(f"⚠️  Import warning: {e}")
    print("⚠️  Running in standalone mode without database features")

def register_face():
    """Enhanced face registration with database integration"""
    
    # Initialize camera
    video = cv2.VideoCapture(0)
    if not video.isOpened():
        print("❌ Error: Could not access camera")
        return
    
    # Load face detector
    cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    if not os.path.exists(cascade_path):
        print("❌ Error: Face detector file not found")
        video.release()
        return
        
    facedetect = cv2.CascadeClassifier(cascade_path)
    faces_data = []
    
    # Get user details
    aadhar_number = input("Enter your Aadhar number: ").strip()
    email = input("Enter your email: ").strip()
    
    # Verify user exists in database (optional)
    try:
        app = create_app()
        with app.app_context():
            user = User.query.filter_by(email=email).first()
            if not user or user.role != 'voter':
                print("❌ Voter not found in database. Please register first.")
                return
            
            if user.voter_profile.verification_status != 'verified':
                print("❌ Voter not verified. Please contact admin.")
                return
            
            print(f"✅ Verified voter: {user.name}")
    except Exception as e:
        print(f"⚠️  Database check skipped: {e}")
        print("⚠️  Continuing with face capture only...")
    
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    i = 0
    frames_total = 51
    capture_after_frame = 2
    
    print("📸 Starting face capture. Look at the camera and press 'q' when done...")
    
    try:
        while True:
            ret, frame = video.read()
            if not ret:
                print("❌ Error reading frame from camera")
                break
                
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = facedetect.detectMultiScale(gray, 1.3, 5)
            
            for (x, y, w, h) in faces:
                crop_img = frame[y:y+h, x:x+w]
                resized_img = cv2.resize(crop_img, (50, 50))
                
                if len(faces_data) <= frames_total and i % capture_after_frame == 0:
                    faces_data.append(resized_img)
                
                i += 1
                cv2.putText(frame, f"Captured: {len(faces_data)}/{frames_total}", (50, 50), 
                           cv2.FONT_HERSHEY_COMPLEX, 1, (50, 50, 255), 1)
                cv2.rectangle(frame, (x, y), (x+w, y+h), (50, 50, 255), 1)
            
            cv2.imshow('Face Registration', frame)
            k = cv2.waitKey(1) & 0xFF
            
            if k == ord('q') or len(faces_data) >= frames_total:
                break
    except KeyboardInterrupt:
        print("\n⏹️  Face capture interrupted by user")
    finally:
        video.release()
        cv2.destroyAllWindows()
    
    # Process and save face data
    if len(faces_data) > 0:
        try:
            faces_data = np.asarray(faces_data)
            faces_data = faces_data.reshape((len(faces_data), -1))
            
            # Save to pickle files
            names_file = 'data/names.pkl'
            faces_file = 'data/faces_data.pkl'
            
            # Update names
            if os.path.exists(names_file):
                with open(names_file, 'rb') as f:
                    names = pickle.load(f)
                names.extend([aadhar_number] * len(faces_data))
            else:
                names = [aadhar_number] * len(faces_data)
            
            with open(names_file, 'wb') as f:
                pickle.dump(names, f)
            
            # Update faces data
            if os.path.exists(faces_file):
                with open(faces_file, 'rb') as f:
                    existing_faces = pickle.load(f)
                faces_data = np.append(existing_faces, faces_data, axis=0)
            
            with open(faces_file, 'wb') as f:
                pickle.dump(faces_data, f)
            
            print(f"✅ Face data saved successfully for Aadhar: {aadhar_number}")
            print(f"📊 Total faces captured: {len(faces_data)}")
            print(f"📁 Data saved to: {names_file}, {faces_file}")
            
        except Exception as e:
            print(f"❌ Error processing face data: {e}")
    else:
        print("❌ No face data captured. Please try again.")

if __name__ == "__main__":
    register_face()