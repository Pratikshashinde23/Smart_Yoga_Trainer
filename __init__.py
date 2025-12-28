from flask import Flask
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('YOGA_SECRET_KEY', 'your-secret-key-here')
app.config['UPLOAD_FOLDER'] = 'app/static/uploads'
# Database config (SQLite in app folder)
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'yoga.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Try to initialize SocketIO if available. If not, socketio will be None
socketio = None
try:
	from flask_socketio import SocketIO
	# Use threading async mode to avoid forcing eventlet/gevent installs for local dev
	socketio = SocketIO(cors_allowed_origins="*", async_mode='threading')
	# We will initialize with the app after the app exists
	socketio.init_app(app)
except Exception:
	socketio = None

# Initialize database and login manager before importing routes to avoid
# circular imports (routes import `db` etc.). If extensions aren't
# installed, fall back to placeholders so the app can still import.
try:
	from flask_sqlalchemy import SQLAlchemy
	from flask_login import LoginManager

	db = SQLAlchemy(app)
	login_manager = LoginManager(app)
	login_manager.login_view = 'login'

	@login_manager.user_loader
	def load_user(user_id):
		try:
			from app.models.user import User
			return User.query.get(int(user_id))
		except Exception:
			return None
except Exception:
	db = None
	login_manager = None

# Now import routes and optional socket events (they may depend on db/login_manager)
from app import routes

try:
	from app import socketio_events  # noqa: F401
except Exception:
	pass