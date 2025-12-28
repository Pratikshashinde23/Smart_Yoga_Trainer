from app import app, db
from app.models.user import User
import sys

def make_admin(username):
    """Gives a user admin privileges."""
    with app.app_context():
        user = User.query.filter_by(username=username).first()
        if not user:
            print(f"User '{username}' not found.")
            # Optional: create the user if they don't exist
            password = input(f"Enter a password for new admin user '{username}': ")
            user = User(username=username)
            user.set_password(password)
            db.session.add(user)
            print(f"Creating new user '{username}'...")

        user.is_admin = True
        db.session.commit()
        print(f"User '{username}' is now an admin.")

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python create_admin.py <username>")
        sys.exit(1)
    
    username_to_admin = sys.argv[1]
    make_admin(username_to_admin)