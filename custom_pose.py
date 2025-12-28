from app import db
from datetime import datetime

class CustomPose(db.Model):
    __tablename__ = 'custom_poses'
    id = db.Column(db.Integer, primary_key=True)
    pose_name = db.Column(db.String(120), nullable=False)
    image_path = db.Column(db.String(255), nullable=False)
    keypoints = db.Column(db.Text, nullable=False)  # store JSON keypoints
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "pose_name": self.pose_name,
            "image_path": self.image_path,
            "keypoints": self.keypoints,
            "created_at": self.created_at.isoformat()
        }
