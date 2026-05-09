from app import create_app
from app.models.document import DocumentVersion
from app.extensions import db

app = create_app('dev')
with app.app_context():
    versions = DocumentVersion.query.filter_by(file_path='PENDING').all()
    for v in versions:
        v.file_path = 'dummy.pdf'
    db.session.commit()
    print(f"Updated {len(versions)} versions to point to dummy.pdf")
