from flask import render_template, Response, request, jsonify, session, redirect, url_for, flash
from app import app
import cv2
import numpy as np
import base64
import json
from app.models.pose_classifier import YogaPoseClassifier
from app.models.feedback_generator import PoseFeedbackGenerator
from app.models.custom_pose import CustomPose
import os
from app import db
from flask_login import login_user, logout_user, login_required, current_user
from app.models.user import User
from app.models.progress import Progress
from werkzeug.utils import secure_filename
import tempfile
import uuid
from functools import wraps

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("You do not have permission to access this page.", "danger")
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

# Initialize classifiers
pose_classifier = YogaPoseClassifier()
feedback_generator = PoseFeedbackGenerator()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/practice')
def practice():
    # Allow optional `pose` query parameter to pre-select a pose for practice
    pose_query = request.args.get('pose')
    selected_pose = None
    if pose_query:
        poses_file = os.path.join(app.root_path, 'static', 'data', 'poses.json')
        try:
            with open(poses_file, 'r', encoding='utf-8') as f:
                poses_library = json.load(f)
                for p in poses_library:
                    # Match against either the internal name or display name
                    if p.get('name') == pose_query or p.get('display_name') == pose_query:
                        selected_pose = p
                        break
        except Exception:
            selected_pose = None

    return render_template('practice.html', selected_pose=selected_pose)


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        if not username or not password:
            flash('Username and password required', 'danger')
            return render_template('signup.html')

        existing = User.query.filter((User.username == username) | (User.email == email)).first()
        if existing:
            flash('User already exists', 'warning')
            return render_template('signup.html')

        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        return redirect(url_for('index'))

    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter((User.username == username) | (User.email == username)).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('index'))
        flash('Invalid username or password', 'danger')
        return render_template('login.html')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))


@app.route('/api/progress', methods=['POST'])
@login_required
def save_progress():
    try:
        data = request.get_json() or request.form
        pose = data.get('pose') if isinstance(data, dict) else request.form.get('pose')
        confidence = data.get('confidence')
        details = data.get('details') if isinstance(data, dict) else request.form.get('details')

        entry = Progress(
            user_id=current_user.id,
            pose_name=pose or 'unknown',
            confidence=float(confidence) if confidence else None,
            details=json.dumps(details) if isinstance(details, (dict, list)) else (details or None)
        )
        db.session.add(entry)
        db.session.commit()
        return jsonify({'status': 'ok', 'entry': entry.to_dict()})
    except Exception as e:
        return jsonify({'status': 'error', 'error': str(e)})


@app.route('/api/progress', methods=['GET'])
@login_required
def get_progress():
    entries = [e.to_dict() for e in current_user.progress_entries.order_by(Progress.created_at.desc()).limit(200).all()]
    return jsonify(entries)

@app.route('/poses')
def poses():
    # Load poses from JSON file in static data
    poses_file = os.path.join(app.root_path, 'static', 'data', 'poses.json')
    poses_library = []
    try:
        with open(poses_file, 'r', encoding='utf-8') as f:
            poses_library = json.load(f)
    except Exception as e:
        # Fallback to an empty list if loading fails
        poses_library = []

    return render_template('poses.html', poses=poses_library)

@app.route('/analyze_pose', methods=['POST'])
def analyze_pose():
    try:
        data = request.get_json()
        image_data = data['image'].split(',')[1]
        
        # Decode base64 image
        nparr = np.frombuffer(base64.b64decode(image_data), np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Analyze pose
        result = pose_classifier.analyze_frame(image)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e), 'pose': 'unknown', 'confidence': 0})

@app.route('/get_feedback', methods=['POST'])
def get_feedback():
    try:
        data = request.get_json()
        current_pose = data['current_pose']
        keypoints = data['keypoints']
        
        feedback = feedback_generator.generate_feedback(current_pose, keypoints)
        return jsonify(feedback)
        
    except Exception as e:
        return jsonify({'error': str(e), 'feedback': []})


@app.route('/upload_pose', methods=['POST'])
def upload_pose():
    """Accept an uploaded image file, analyze pose, and return JSON result."""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided', 'pose': 'unknown', 'confidence': 0}), 400

        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No selected file', 'pose': 'unknown', 'confidence': 0}), 400

        # Create unique filename with UUID
        filename = secure_filename(str(uuid.uuid4()) + "_" + file.filename)
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, filename)
        file.save(temp_path)

        # Read image with OpenCV
        image = cv2.imread(temp_path)
        if image is None:
            try:
                os.remove(temp_path)
            except Exception:
                pass
            return jsonify({'error': 'Unable to read uploaded image', 'pose': 'unknown', 'confidence': 0}), 400

        # Analyze pose
        result = pose_classifier.analyze_frame(image)

        # Cleanup temporary file
        try:
            os.remove(temp_path)
        except Exception:
            pass

        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e), 'pose': 'unknown', 'confidence': 0}), 500

@app.route('/video_feed')
def video_feed():
    from app.models.camera import VideoCamera
    return Response(VideoCamera().generate_frames(), 
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/admin/add_pose', methods=['GET'])
@login_required
@admin_required
def admin_add_pose_page():
    return render_template('admin_add_pose.html')

@app.route('/admin/add_pose', methods=['POST'])
@login_required
@admin_required
def admin_add_pose():
    """Admin route to upload a yoga pose image and automatically extract keypoints"""
    try:
        pose_name = request.form.get('pose_name')
        image_file = request.files.get('image')

        if not pose_name or not image_file:
            return jsonify({"error": "pose_name and image required"}), 400

        # Save file to static/pose_templates directory
        filename = secure_filename(image_file.filename)
        save_dir = os.path.join(app.root_path, "static", "pose_templates")
        os.makedirs(save_dir, exist_ok=True)
        save_path = os.path.join(save_dir, filename)
        image_file.save(save_path)

        # Analyze pose keypoints using existing classifier
        image = cv2.imread(save_path)
        if image is None:
            return jsonify({"error": "Invalid image"}), 400

        keypoints, _ = pose_classifier.extract_keypoints(image)
        if not keypoints:
            return jsonify({"error": "Pose could not be detected"}), 400

        # Save in database
        new_pose = CustomPose(
            pose_name=pose_name,
            image_path=f"pose_templates/{filename}",
            keypoints=json.dumps(keypoints)
        )
        db.session.add(new_pose)
        db.session.commit()

        return jsonify({"status": "success", "pose": new_pose.to_dict()})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)