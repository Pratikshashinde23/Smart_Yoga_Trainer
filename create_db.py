from app import app, db
import sys


def create_database():
    if db is None:
        print("Error: SQLAlchemy (`db`) is not initialized. Did you install dependencies?")
        print("Run: pip install -r requirements.txt")
        sys.exit(1)

    with app.app_context():
        db.create_all()
        print('Database tables created.')


if __name__ == '__main__':
    create_database()
