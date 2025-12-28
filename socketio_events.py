import base64
import cv2
import numpy as np
from app import socketio

if socketio:
    from flask_socketio import emit
    from app.models.pose_classifier import YogaPoseClassifier

    # reuse a single classifier instance to avoid reloading models per frame
    pose_classifier = YogaPoseClassifier()

    @socketio.on('connect')
    def handle_connect():
        print('SocketIO client connected')

    @socketio.on('disconnect')
    def handle_disconnect():
        print('SocketIO client disconnected')

    @socketio.on('video_frame')
    def handle_video_frame(frame_data):
        """Expect `frame_data` to be a base64-encoded data URL or raw base64 string.
        Returns a pose analysis JSON via `pose_update` event."""
        try:
            if not frame_data:
                emit('pose_update', {'error': 'no frame data', 'pose': 'unknown', 'confidence': 0})
                return

            # Support data URLs like "data:image/jpeg;base64,/..."
            if isinstance(frame_data, str) and frame_data.startswith('data:'):
                frame_data = frame_data.split(',')[1]

            nparr = np.frombuffer(base64.b64decode(frame_data), np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            result = pose_classifier.analyze_frame(image)
            emit('pose_update', result)
        except Exception as e:
            emit('pose_update', {'error': str(e), 'pose': 'unknown', 'confidence': 0})
