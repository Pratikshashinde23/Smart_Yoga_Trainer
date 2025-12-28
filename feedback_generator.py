import numpy as np

class PoseFeedbackGenerator:
    def __init__(self):
        self.pose_standards = self._load_pose_standards()
    
    def _load_pose_standards(self):
        """Load standards for each pose"""
        return {
            'Tree Pose': {
                'angles': {
                    'hip_knee_ankle': 170,  # Standing leg straightness
                    'hip_knee_foot': 45     # Bent leg angle
                },
                'alignment': 'vertical'
            },
            'Warrior II': {
                'angles': {
                    'front_knee_angle': 90,
                    'back_leg_angle': 130
                },
                'alignment': 'horizontal'
            },
            'Mountain Pose': {
                'angles': {
                    'spine_vertical': 180,
                    'shoulders_level': 0
                },
                'alignment': 'vertical'
            }
        }
    
    def calculate_angle(self, point1, point2, point3):
        """Calculate angle between three points"""
        point1 = np.array(point1[:2])
        point2 = np.array(point2[:2])
        point3 = np.array(point3[:2])
        
        vector1 = point1 - point2
        vector2 = point3 - point2
        
        cosine_angle = np.dot(vector1, vector2) / (np.linalg.norm(vector1) * np.linalg.norm(vector2))
        angle = np.degrees(np.arccos(np.clip(cosine_angle, -1, 1)))
        
        return angle
    
    def generate_feedback(self, pose_name, keypoints):
        """Generate feedback for the current pose"""
        if not keypoints or len(keypoints) < 28:
            return {'feedback': ['Not enough keypoints detected. Please ensure your whole body is visible.']}
        
        feedback = []
        
        if pose_name == 'Tree Pose':
            feedback.extend(self._analyze_tree_pose(keypoints))
        elif pose_name == 'Warrior II':
            feedback.extend(self._analyze_warrior_ii(keypoints))
        elif pose_name == 'Mountain Pose':
            feedback.extend(self._analyze_mountain_pose(keypoints))
        else:
            feedback.append('Try to align your body properly for better pose detection.')
        
        return {'feedback': feedback}
    
    def _analyze_tree_pose(self, keypoints):
        """Analyze Tree Pose specific feedback"""
        feedback = []
        
        # Verify we have enough keypoints
        if len(keypoints) < 28:
            return feedback
        
        try:
            # Check standing leg straightness
            # Using right leg: hip(23), knee(25), ankle(27)
            hip = keypoints[23]  # Right hip
            knee = keypoints[25] # Right knee
            ankle = keypoints[27] # Right ankle
            
            leg_angle = self.calculate_angle(hip, knee, ankle)
            if leg_angle < 160:
                feedback.append('Keep your standing leg straighter for better balance')
            
            # Check foot position
            bent_knee = keypoints[26]  # Left knee
            if bent_knee[1] > hip[1]:
                feedback.append('Try to bring your foot higher on the inner thigh')
            
            # Check hip alignment using left hip(24)
            left_hip = keypoints[24]
            if abs(hip[0] - left_hip[0]) > 0.1:
                feedback.append('Keep your hips level and facing forward')
            
            if not feedback:
                feedback.append('Great Tree Pose! Maintain your balance and focus.')
        except (IndexError, ValueError):
            feedback.append('Unable to analyze pose properly. Try adjusting your position.')
        
        return feedback
    
    def _analyze_warrior_ii(self, keypoints):
        """Analyze Warrior II specific feedback"""
        feedback = []
        
        # Verify we have enough keypoints
        if len(keypoints) < 28:
            return feedback
        
        try:
            # Check front knee angle
            # Using left side: hip(24), knee(26), ankle(28)
            front_hip = keypoints[24]  # Left hip
            front_knee = keypoints[26] # Left knee
            # Use ankle 28 (left foot index) if available, otherwise use 26
            front_ankle = keypoints[28] if len(keypoints) > 28 else keypoints[26]
            
            knee_angle = self.calculate_angle(front_hip, front_knee, front_ankle)
            if knee_angle < 80:
                feedback.append('Bend your front knee deeper to form a 90-degree angle')
            elif knee_angle > 100:
                feedback.append('Your front knee is bent too much, aim for 90 degrees')
            
            # Check arm alignment
            left_shoulder = keypoints[11]
            right_shoulder = keypoints[12]
            if abs(left_shoulder[1] - right_shoulder[1]) > 0.05:
                feedback.append('Keep your shoulders level and arms parallel to the floor')
            
            if not feedback:
                feedback.append('Excellent Warrior II! Strong and stable.')
        except (IndexError, ValueError):
            feedback.append('Unable to analyze pose properly. Try adjusting your position.')
        
        return feedback
    
    def _analyze_mountain_pose(self, keypoints):
        """Analyze Mountain Pose specific feedback"""
        feedback = []
        
        # Verify we have enough keypoints
        if len(keypoints) < 28:
            return feedback
        
        try:
            # Check spine alignment
            shoulder = keypoints[12]  # Right shoulder
            hip = keypoints[24]  # Left hip
            # Use ankle 28 if available, otherwise use 27
            ankle = keypoints[28] if len(keypoints) > 28 else keypoints[27]
            
            if abs(shoulder[0] - hip[0]) > 0.05 or abs(hip[0] - ankle[0]) > 0.05:
                feedback.append('Align your ears, shoulders, hips, and ankles in a straight line')
            
            # Check shoulder position
            if shoulder[1] > 0.4:  # If shoulders are too high
                feedback.append('Relax your shoulders down away from your ears')
            
            if not feedback:
                feedback.append('Perfect Mountain Pose! Ground yourself and breathe deeply.')
        except (IndexError, ValueError):
            feedback.append('Unable to analyze pose properly. Try adjusting your position.')
        
        return feedback