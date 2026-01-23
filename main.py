import cv2
import numpy as np
import time
import csv
from datetime import datetime
import mediapipe as mp

class CognitiveLoadEstimator:
    def __init__(self):
        # Initialize MediaPipe Face Mesh
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Metrics storage
        self.blink_counter = 0
        self.blink_timestamps = []
        self.previous_ear = 0
        self.gaze_points = []
        self.head_positions = []
        self.session_data = []
        
        # Constants
        self.EAR_THRESHOLD = 0.21
        self.BLINK_CONSEC_FRAMES = 2
        self.blink_frame_counter = 0
        
    def calculate_ear(self, eye_landmarks):
        """Calculate Eye Aspect Ratio for blink detection"""
        # Vertical distances
        v1 = np.linalg.norm(eye_landmarks[1] - eye_landmarks[5])
        v2 = np.linalg.norm(eye_landmarks[2] - eye_landmarks[4])
        # Horizontal distance
        h = np.linalg.norm(eye_landmarks[0] - eye_landmarks[3])
        
        ear = (v1 + v2) / (2.0 * h)
        return ear
    
    def get_eye_landmarks(self, landmarks, indices, w, h):
        """Extract eye landmarks"""
        coords = []
        for idx in indices:
            x = int(landmarks[idx].x * w)
            y = int(landmarks[idx].y * h)
            coords.append(np.array([x, y]))
        return np.array(coords)
    
    def calculate_gaze_stability(self, landmarks, w, h):
        """Calculate gaze stability based on pupil movement"""
        # Left eye center (approximate)
        left_eye_center = np.array([
            landmarks[468].x * w,
            landmarks[468].y * h
        ])
        
        self.gaze_points.append(left_eye_center)
        if len(self.gaze_points) > 30:
            self.gaze_points.pop(0)
        
        if len(self.gaze_points) < 2:
            return 100.0
        
        # Calculate variance in gaze position
        gaze_array = np.array(self.gaze_points)
        variance = np.var(gaze_array, axis=0).mean()
        stability = max(0, 100 - variance)
        
        return stability
    
    def calculate_head_movement(self, landmarks, w, h):
        """Calculate head movement/stability"""
        nose_tip = np.array([
            landmarks[1].x * w,
            landmarks[1].y * h
        ])
        
        self.head_positions.append(nose_tip)
        if len(self.head_positions) > 30:
            self.head_positions.pop(0)
        
        if len(self.head_positions) < 2:
            return 0.0
        
        head_array = np.array(self.head_positions)
        movement = np.var(head_array, axis=0).mean()
        
        return min(100, movement)
    
    def calculate_pupil_dilation(self, landmarks, w, h):
        """Estimate pupil dilation (simplified)"""
        # Using eye openness as proxy
        left_eye_indices = [33, 160, 158, 133, 153, 144]
        left_eye = self.get_eye_landmarks(landmarks, left_eye_indices, w, h)
        
        vertical_dist = np.linalg.norm(left_eye[1] - left_eye[5])
        horizontal_dist = np.linalg.norm(left_eye[0] - left_eye[3])
        
        dilation_proxy = (vertical_dist / horizontal_dist) * 100
        return min(100, dilation_proxy * 10)
    
    def estimate_cognitive_load(self, blink_rate, gaze_stability, head_movement, pupil_dilation):
        """Estimate cognitive load based on multiple signals"""
        # Normalize and weight factors
        load_score = (
            (blink_rate / 40 * 100) * 0.3 +
            (100 - gaze_stability) * 0.4 +
            head_movement * 0.2 +
            pupil_dilation * 0.1
        )
        
        if load_score > 70:
            return "High", load_score
        elif load_score > 40:
            return "Medium", load_score
        else:
            return "Low", load_score
    
    def process_frame(self, frame):
        """Process single frame for analysis"""
        h, w, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        metrics = {
            'blink_rate': 0,
            'gaze_stability': 0,
            'head_movement': 0,
            'pupil_dilation': 0,
            'cognitive_load': 'N/A',
            'attention_level': 0
        }
        
        if results.multi_face_landmarks:
            face_landmarks = results.multi_face_landmarks[0]
            landmarks = face_landmarks.landmark
            
            # Draw subtle face outline only
            face_oval_indices = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288,
                                397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136,
                                172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
            
            # Draw face oval with thin, subtle line
            for i in range(len(face_oval_indices)):
                pt1_idx = face_oval_indices[i]
                pt2_idx = face_oval_indices[(i + 1) % len(face_oval_indices)]
                pt1 = (int(landmarks[pt1_idx].x * w), int(landmarks[pt1_idx].y * h))
                pt2 = (int(landmarks[pt2_idx].x * w), int(landmarks[pt2_idx].y * h))
                cv2.line(frame, pt1, pt2, (100, 200, 100), 1)  # Subtle green, thin line
            
            # Draw just small dots for eye centers
            left_iris = (int(landmarks[468].x * w), int(landmarks[468].y * h))
            right_iris = (int(landmarks[473].x * w), int(landmarks[473].y * h))
            cv2.circle(frame, left_iris, 2, (100, 200, 100), -1)
            cv2.circle(frame, right_iris, 2, (100, 200, 100), -1)
            
            # Left eye landmarks for blink detection
            left_eye_indices = [33, 160, 158, 133, 153, 144]
            left_eye = self.get_eye_landmarks(landmarks, left_eye_indices, w, h)
            ear = self.calculate_ear(left_eye)
            
            # Blink detection
            if ear < self.EAR_THRESHOLD:
                self.blink_frame_counter += 1
            else:
                if self.blink_frame_counter >= self.BLINK_CONSEC_FRAMES:
                    self.blink_counter += 1
                    self.blink_timestamps.append(time.time())
                self.blink_frame_counter = 0
            
            # Calculate blink rate (blinks per minute)
            current_time = time.time()
            self.blink_timestamps = [t for t in self.blink_timestamps if current_time - t < 60]
            blink_rate = len(self.blink_timestamps)
            
            # Calculate other metrics
            gaze_stability = self.calculate_gaze_stability(landmarks, w, h)
            head_movement = self.calculate_head_movement(landmarks, w, h)
            pupil_dilation = self.calculate_pupil_dilation(landmarks, w, h)
            
            # Estimate cognitive load
            cognitive_load, load_score = self.estimate_cognitive_load(
                blink_rate, gaze_stability, head_movement, pupil_dilation
            )
            
            attention_level = gaze_stability
            
            metrics = {
                'blink_rate': blink_rate,
                'gaze_stability': round(gaze_stability, 1),
                'head_movement': round(head_movement, 1),
                'pupil_dilation': round(pupil_dilation, 1),
                'cognitive_load': cognitive_load,
                'attention_level': round(attention_level, 1),
                'load_score': round(load_score, 1)
            }
            
            # Draw metrics on frame - original style
            y_offset = 30
            cv2.putText(frame, f"Blink Rate: {blink_rate} /min", (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            y_offset += 30
            cv2.putText(frame, f"Gaze Stability: {gaze_stability:.1f}%", (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            y_offset += 30
            cv2.putText(frame, f"Head Movement: {head_movement:.1f}", (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            y_offset += 30
            cv2.putText(frame, f"Attention: {attention_level:.1f}%", (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            y_offset += 30
            
            # Cognitive load with color coding
            color = (100, 255, 100) if cognitive_load == "Low" else (100, 200, 255) if cognitive_load == "Medium" else (100, 100, 255)
            cv2.putText(frame, f"Cognitive Load: {cognitive_load}", (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        return frame, metrics
    
    def save_session_data(self, filename='session_data.csv'):
        """Save collected session data to CSV"""
        if not self.session_data:
            print("No data to save")
            return
        
        with open(filename, 'w', newline='') as csvfile:
            fieldnames = ['timestamp', 'blink_rate', 'gaze_stability', 'head_movement', 
                         'pupil_dilation', 'cognitive_load', 'attention_level', 'load_score']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for data in self.session_data:
                writer.writerow(data)
        
        print(f"Session data saved to {filename}")
    
    def run(self):
        """Main loop to run the estimator"""
        cap = cv2.VideoCapture(0)
        
        print("Starting Cognitive Load Estimator...")
        print("Press 'q' to quit")
        print("Press 's' to save session data")
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            processed_frame, metrics = self.process_frame(frame)
            
            # Add timestamp and store metrics
            if metrics['cognitive_load'] != 'N/A':
                metrics['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                self.session_data.append(metrics.copy())
            
            cv2.imshow('Cognitive Load & Attention Estimator', processed_frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                self.save_session_data()
        
        cap.release()
        cv2.destroyAllWindows()
        
        # Auto-save on exit
        if self.session_data:
            self.save_session_data(f'session_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')

if __name__ == "__main__":
    estimator = CognitiveLoadEstimator()
    estimator.run()