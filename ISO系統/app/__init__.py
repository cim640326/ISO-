from flask import Flask
from config import config_by_name
from app.extensions import db, migrate, jwt, cors

def create_app(config_name='dev'):
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])
    
    # 初始化擴展
    from app.extensions import bcrypt
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app)
    bcrypt.init_app(app)
    
    # 註冊 Blueprints
    from app.blueprints.auth import auth_bp
    from app.blueprints.document import doc_bp
    from app.blueprints.audit import audit_bp
    from app.blueprints.views import views_bp
    from app.blueprints.iso_mgmt import iso_bp
    from app.blueprints.dashboard import dash_bp
    from app.blueprints.workflow import workflow_bp
    from app.blueprints.conversion import conv_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(doc_bp, url_prefix='/api/docs')
    app.register_blueprint(audit_bp, url_prefix='/api/audit')
    app.register_blueprint(iso_bp, url_prefix='/api/iso')
    app.register_blueprint(dash_bp, url_prefix='/api/dash')
    app.register_blueprint(workflow_bp, url_prefix='/api/workflow')
    app.register_blueprint(conv_bp, url_prefix='/api/conversions')
    app.register_blueprint(views_bp)
    
    @app.route('/health')
    def health_check():
        return {'status': 'healthy'}, 200

    from app.utils.seed import seed_data
    @app.cli.command("seed")
    def seed():
        seed_data()
        print("Database seeded!")
        
    return app
