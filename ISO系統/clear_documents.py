from app import create_app
from app.models.document import Document, DocumentVersion
from app.extensions import db
import os

app = create_app('dev')
with app.app_context():
    # 刪除所有文件紀錄 (串聯刪除會自動處理 versions 和 mappings)
    docs = Document.query.all()
    count = len(docs)
    for doc in docs:
        db.session.delete(doc)
    db.session.commit()
    print(f"Successfully deleted {count} document records.")
    
    # 清理儲存目錄中的檔案 (除了 dummy.pdf)
    upload_path = app.config['UPLOAD_FOLDER']
    if os.path.exists(upload_path):
        for f in os.listdir(upload_path):
            if f != 'dummy.pdf':
                try:
                    os.remove(os.path.join(upload_path, f))
                    print(f"Deleted file: {f}")
                except Exception as e:
                    print(f"Error deleting file {f}: {e}")
