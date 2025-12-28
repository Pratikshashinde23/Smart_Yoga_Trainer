# from flaskwebgui import FlaskUI
from app import app, socketio
import os


if __name__ == "__main__":
    # For development: prefer SocketIO-run if available
    # if os.environ.get('FLASK_ENV') == 'development':
    print("flask start")
    if socketio:
        socketio.run(app, debug=True, host='0.0.0.0', port=5000)
    else:
        app.run(debug=True, host='0.0.0.0', port=5000)
    # else:
    #     print("NO Flask")
    #     # For desktop application: keep FlaskUI behavior
    #     FlaskUI(app=app, width=1200, height=800).run()