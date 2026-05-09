from app import create_app
from app.extensions import db
from app.models.auth import User

app = create_app('dev')
with app.app_context():
    users = User.query.all()
    for user in users:
        print(f"Updating password for user: {user.username}")
        user.set_password('123')
    db.session.commit()
    print(f"Successfully updated {len(users)} users.")
