from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models.document import Document, DocumentVersion
from app.models.workflow import ApprovalTask
from app.models.auth import User
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

workflow_bp = Blueprint('workflow', __name__)

@workflow_bp.route('/submit/<version_id>', methods=['POST'])
@jwt_required()
def submit_for_approval(version_id):
    data = request.get_json()
    approver_username = data.get('approver_username') # 指定審核人
    
    version = DocumentVersion.query.get_or_404(version_id)
    doc = version.document
    
    if doc.status == 'reviewing':
        return jsonify({"msg": "Document is already under review"}), 400
        
    approver = User.query.filter_by(username=approver_username).first()
    if not approver:
        return jsonify({"msg": "Approver not found"}), 404
        
    # 建立簽核任務
    task = ApprovalTask(
        version_id=version.id,
        approver_id=approver.id,
        status='pending'
    )
    
    doc.status = 'reviewing'
    
    # 紀錄日誌
    from app.models.auth import SystemLog
    log = SystemLog(
        user_id=User.query.filter_by(username=get_jwt_identity()).first().id,
        action='DOC_SUBMIT',
        target_type='document',
        target_id=doc.id,
        detail={"version": version.version_label, "approver": approver_username}
    )
    db.session.add(task)
    db.session.add(log)
    db.session.commit()
    
    return jsonify({"msg": "Submitted for approval", "task_id": str(task.id)}), 200

@workflow_bp.route('/tasks', methods=['GET'])
@jwt_required()
def list_tasks():
    username = get_jwt_identity()
    user = User.query.filter_by(username=username).first()
    
    tasks = ApprovalTask.query.filter_by(approver_id=user.id, status='pending').all()
    return jsonify([t.to_dict() for t in tasks]), 200

@workflow_bp.route('/tasks/<task_id>/process', methods=['POST'])
@jwt_required()
def process_task(task_id):
    data = request.get_json()
    action = data.get('action') # 'approve' or 'reject'
    comment = data.get('comment', '')
    
    task = ApprovalTask.query.get_or_404(task_id)
    version = task.version
    doc = version.document
    
    if action == 'approve':
        task.status = 'approved'
        doc.status = 'published' # 簡化流程：核准即發佈
        
        # 將其他版本設為過期 (Superseded)
        # 這裡可以實作更複雜的邏輯
    else:
        task.status = 'rejected'
        doc.status = 'rejected'
        
    from app.models.auth import SystemLog
    log = SystemLog(
        user_id=User.query.filter_by(username=get_jwt_identity()).first().id,
        action='DOC_APPROVE' if action == 'approve' else 'DOC_REJECT',
        target_type='document',
        target_id=doc.id,
        detail={"comment": comment, "version": version.version_label}
    )
    db.session.add(log)
    db.session.commit()
    
    return jsonify({"msg": f"Task {action}ed successfully"}), 200
