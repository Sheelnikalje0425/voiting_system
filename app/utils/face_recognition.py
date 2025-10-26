import cv2
import pickle
import numpy as np
import os
from sklearn.neighbors import KNeighborsClassifier
from config.settings import Config

class FaceRecognition:
    def __init__(self):
        try:
            self.face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            if self.face_cascade.empty():
                print("❌ Error: Could not load face detector")
                self.face_cascade = None
            else:
                print("✅ Face detector loaded successfully")
        except Exception as e:
            print(f"❌ Error loading face detector: {e}")
            self.face_cascade = None
        
        self.model = None
        self.labels = None
        self.load_model()
    
    def load_model(self):
        """Load trained face recognition model"""
        try:
            faces_data_path = os.path.join(Config.FACE_DATA_PATH, 'faces_data.pkl')
            names_path = os.path.join(Config.FACE_DATA_PATH, 'names.pkl')
            
            if os.path.exists(faces_data_path) and os.path.exists(names_path):
                with open(faces_data_path, 'rb') as f:
                    faces_data = pickle.load(f)
                with open(names_path, 'rb') as f:
                    self.labels = pickle.load(f)
                
                if len(faces_data) > 0 and len(self.labels) > 0:
                    self.model = KNeighborsClassifier(n_neighbors=5)
                    self.model.fit(faces_data, self.labels)
                    print("✅ Face recognition model loaded successfully")
                    print(f"📊 Training data: {len(faces_data)} faces, {len(set(self.labels))} users")
                else:
                    print("⚠️  No face data available for training")
                    self.model = None
            else:
                print("⚠️  Face data files not found. Please register faces first.")
                self.model = None
        except Exception as e:
            print(f"❌ Error loading face recognition model: {e}")
            self.model = None
    
    def recognize_face(self, frame):
        """Recognize face in frame and return user identifier"""
        if self.model is None or self.face_cascade is None:
            print("⚠️  Face recognition model or detector not loaded")
            return None
        
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            for (x, y, w, h) in faces:
                crop_img = frame[y:y+h, x:x+w]
                resized_img = cv2.resize(crop_img, (50, 50)).flatten().reshape(1, -1)
                
                try:
                    prediction = self.model.predict(resized_img)
                    confidence = self.model.predict_proba(resized_img).max()
                    
                    # Only return prediction if confidence is high enough
                    if confidence > Config.FACE_CONFIDENCE_THRESHOLD:
                        print(f"✅ Face recognized: {prediction[0]} (confidence: {confidence:.2f})")
                        return prediction[0]
                    else:
                        print(f"⚠️  Low confidence: {prediction[0]} (confidence: {confidence:.2f})")
                except Exception as e:
                    print(f"❌ Error in face prediction: {e}")
        except Exception as e:
            print(f"❌ Error in face detection: {e}")
        
        return None
    
    def verify_voter(self, frame, expected_voter_id):
        """Verify if the face matches the expected voter"""
        recognized_id = self.recognize_face(frame)
        return recognized_id == expected_voter_id

# Global instance
face_recognizer = FaceRecognition()