from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from app.models.auth import User

def permission_required(permission_code):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # 確保 JWT 有效
            verify_jwt_in_request()
            
            # 取得當前使用者
            username = get_jwt_identity()
            user = User.query.filter_by(username=username).first()
            
            if not user:
                return jsonify({"msg": "User not found"}), 404
            
            # 檢查權限
            if not user.has_permission(permission_code):
                return jsonify({"msg": f"Permission denied: {permission_code} required"}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator
