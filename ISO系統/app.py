import os
from app import create_app

env = os.environ.get('FLASK_ENV', 'dev')
app = create_app(env)

@app.cli.command("seed")
def seed():
    """Seed the database with initial data."""
    from app.utils.seed import seed_data
    seed_data()
    print("Database seeded!")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
