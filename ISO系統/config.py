import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    # 基礎設定
    SECRET_KEY = os.environ.get('SECRET_KEY', 'iso-qms-default-secret-key')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT 設定
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-key')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
    
    # 資料庫設定
    DB_USER = os.environ.get('POSTGRES_USER', 'postgres')
    DB_PASSWORD = os.environ.get('POSTGRES_PASSWORD', 'postgres')
    DB_HOST = os.environ.get('POSTGRES_HOST', 'localhost')
    DB_PORT = os.environ.get('POSTGRES_PORT', '5432')
    DB_NAME = os.environ.get('POSTGRES_DB', 'iso_qms_db')
    
    # 優先使用 Postgres，若無則使用 SQLite 作為本地測試
    if os.environ.get('POSTGRES_HOST'):
        SQLALCHEMY_DATABASE_URI = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    else:
        SQLALCHEMY_DATABASE_URI = "sqlite:///iso_qms.db"
    
    UPLOAD_FOLDER = os.path.join(os.getcwd(), 'storage', 'documents')
    MAX_CONTENT_LENGTH = 20 * 1024 * 1024 # 20MB

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False
    # 生產環境應使用更嚴格的設定

config_by_name = {
    'dev': DevelopmentConfig,
    'prod': ProductionConfig
}
