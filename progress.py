from datetime import datetime
from app import db


class Progress(db.Model):
    __tablename__ = 'progress'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    pose_name = db.Column(db.String(128), nullable=False)
    confidence = db.Column(db.Float, nullable=True)
    details = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('progress_entries', lazy='dynamic'))

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'pose_name': self.pose_name,
            'confidence': self.confidence,
            'details': self.details,
            'created_at': self.created_at.isoformat()
        }
