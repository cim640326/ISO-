from app import create_app
from app.extensions import db
from app.models.document import DocumentConversion, ConversionAttachment

app = create_app('dev')
with app.app_context():
    try:
        # 建立所有新資料表 (如果不存在)
        db.create_all()
        print("Database tables checked/created successfully.")
    except Exception as e:
        print(f"Error creating tables: {e}")
