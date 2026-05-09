from app import create_app
from app.models.document import DocumentVersion
import os

app = create_app('dev')
with app.app_context():
    versions = DocumentVersion.query.all()
    print(f"Total versions: {len(versions)}")
    for v in versions:
        path = os.path.join(app.config['UPLOAD_FOLDER'], v.file_path)
        exists = os.path.exists(path)
        print(f"ID: {v.id}, Path: {v.file_path}, Exists: {exists}")
