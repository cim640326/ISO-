from flask import jsonify, request
from . import auth_bp
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app.models.auth import User, Role, Permission, Department, SystemLog
from app.extensions import db
from app.utils.decorators import permission_required

# --- Login API ---
@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    user = User.query.filter_by(username=username).first()
    
    if user and user.check_password(password):
        if not user.is_active:
            return jsonify({"msg": "Account is disabled"}), 403
            
        access_token = create_access_token(identity=username)
        
        # 紀錄登入日誌
        log = SystemLog(
            user_id=user.id,
            action='LOGIN',
            ip_address=request.remote_addr,
            detail={"status": "success"}
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            "access_token": access_token,
            "user": user.to_dict()
        }), 200
        
    return jsonify({"msg": "Invalid username or password"}), 401

# --- Role & Permission API ---
@auth_bp.route('/roles', methods=['POST'])
@permission_required('role_manage')
def create_role():
    data = request.get_json()
    name = data.get('name')
    desc = data.get('description')
    
    if Role.query.filter_by(name=name).first():
        return jsonify({"msg": "Role already exists"}), 400
        
    role = Role(name=name, description=desc)
    db.session.add(role)
    db.session.commit()
    
    return jsonify(role.to_dict()), 201

@auth_bp.route('/roles/<role_id>/permissions', methods=['POST'])
@permission_required('role_manage')
def assign_permissions(role_id):
    data = request.get_json()
    perm_codes = data.get('permissions', []) # List of permission codes
    
    role = Role.query.get(role_id)
    if not role:
        return jsonify({"msg": "Role not found"}), 404
        
    # 清除舊權限並加入新權限
    perms = Permission.query.filter(Permission.code.in_(perm_codes)).all()
    role.permissions = perms
    db.session.commit()
    
    return jsonify(role.to_dict()), 200

# --- Department API ---
@auth_bp.route('/departments', methods=['POST'])
@permission_required('dept_manage')
def create_dept():
    data = request.get_json()
    name = data.get('name')
    
    if Department.query.filter_by(name=name).first():
        return jsonify({"msg": "Department already exists"}), 400
        
    dept = Department(name=name)
    db.session.add(dept)
    db.session.commit()
    
    return jsonify({"id": str(dept.id), "name": dept.name}), 201

# --- User Profile ---
@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_me():
    username = get_jwt_identity()
    user = User.query.filter_by(username=username).first()
    return jsonify(user.to_dict()), 200
