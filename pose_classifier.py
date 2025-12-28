import cv2
import mediapipe as mp
import numpy as np
import json
import os
from app.models.custom_pose import CustomPose

class YogaPoseClassifier:
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.mp_drawing = mp.solutions.drawing_utils
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            smooth_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Pre-defined pose templates (simplified)
        # self.pose_templates are now loaded from the database as custom poses
        # self.pose_templates = self._load_pose_templates()
    
    def _load_pose_templates(self):
        """This method is no longer used. Poses are loaded from the database."""
        return {}
    
    def extract_keypoints(self, image):
        """Extract pose keypoints using MediaPipe"""
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb_image)
        
        keypoints = []
        if results.pose_landmarks:
            for landmark in results.pose_landmarks.landmark:
                keypoints.append([landmark.x, landmark.y, landmark.z])
        
        return keypoints, results.pose_landmarks
    
    def calculate_similarity(self, keypoints1, keypoints2):
        """Calculate similarity between two sets of keypoints"""
        if not keypoints1 or not keypoints2:
            return 0
        
        # Use only major joints for comparison
        major_joints = [23, 24, 25, 26, 27, 28, 11, 12, 13, 14, 15, 16]
        
        total_distance = 0
        valid_points = 0
        
        for joint in major_joints:
            # Add bounds checking before accessing indices
            if joint < len(keypoints1) and joint < len(keypoints2):
                try:
                    point1 = np.array(keypoints1[joint][:2])  # Use only x,y
                    point2 = np.array(keypoints2[joint][:2])
                    distance = np.linalg.norm(point1 - point2)
                    total_distance += distance
                    valid_points += 1
                except (IndexError, TypeError, ValueError):
                    # Skip this joint if there's an error accessing it
                    continue
        
        if valid_points == 0:
            return 0
            
        avg_distance = total_distance / valid_points
        similarity = max(0, 1 - avg_distance * 2)  # Convert to similarity score
        return similarity
    
    def load_custom_poses(self):
        """Load admin-uploaded custom poses from database"""
        try:
            poses = CustomPose.query.all()
            custom_templates = {}
            for p in poses:
                custom_templates[p.pose_name.lower()] = {
                    "name": p.pose_name,
                    "sanskrit": "",
                    "keypoints": json.loads(p.keypoints)
                }
            return custom_templates
        except Exception:
            return {}
    
    def analyze_frame(self, image):
        """Analyze frame and classify pose"""
        keypoints, landmarks = self.extract_keypoints(image)
        
        if not keypoints:
            return {
                'pose': 'No pose detected',
                'confidence': 0,
                'keypoints': [],
                'landmarks_detected': False
            }
        
        # Load custom poses
        custom_templates = self.load_custom_poses()
        
        # Merge predefined + custom poses
        all_templates = custom_templates
        
        # Compare with known poses
        best_pose = 'Unknown Pose'
        best_confidence = 0
        best_pose_data = None
        
        for pose_name, pose_data in all_templates.items():
            similarity = self.calculate_similarity(keypoints, pose_data['keypoints'])
            if similarity > best_confidence:
                best_confidence = similarity
                best_pose = pose_data['name']
                best_pose_data = pose_data
        
        return {
            'pose': best_pose,
            'sanskrit': best_pose_data['sanskrit'] if best_pose_data else '',
            'confidence': round(best_confidence * 100, 2),
            'keypoints': keypoints,
            'landmarks_detected': True
        }
    
    def draw_landmarks(self, image, landmarks):
        """Draw pose landmarks on image"""
        if landmarks:
            self.mp_drawing.draw_landmarks(
                image, landmarks, self.mp_pose.POSE_CONNECTIONS,
                self.mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                self.mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2, circle_radius=2)
            )
        return image