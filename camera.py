import cv2
import base64
from app.models.pose_classifier import YogaPoseClassifier

class VideoCamera:
    def __init__(self):
        self.video = cv2.VideoCapture(0)
        self.pose_classifier = YogaPoseClassifier()
    
    def __del__(self):
        self.video.release()
    
    def get_frame(self):
        success, image = self.video.read()
        if not success:
            return None
        
        # Analyze pose
        result = self.pose_classifier.analyze_frame(image)
        
        # Draw landmarks if detected
        if result['landmarks_detected']:
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = self.pose_classifier.pose.process(rgb_image)
            if results.pose_landmarks:
                self.pose_classifier.draw_landmarks(image, results.pose_landmarks)
        
        # Add pose text to image
        cv2.putText(image, f"Pose: {result['pose']}", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(image, f"Confidence: {result['confidence']}%", (10, 70), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        ret, jpeg = cv2.imencode('.jpg', image)
        return jpeg.tobytes()
    
    def generate_frames(self):
        while True:
            frame = self.get_frame()
            if frame is None:
                break
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')