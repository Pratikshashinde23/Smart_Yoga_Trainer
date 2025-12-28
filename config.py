import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    UPLOAD_FOLDER = 'app/static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # Model paths
    POSE_MODEL_PATH = 'app/static/models/pose_classifier.h5'
    
    # MediaPipe settings
    STATIC_IMAGE_MODE = False
    MODEL_COMPLEXITY = 1
    SMOOTH_LANDMARKS = True
    MIN_DETECTION_CONFIDENCE = 0.5
    MIN_TRACKING_CONFIDENCE = 0.5