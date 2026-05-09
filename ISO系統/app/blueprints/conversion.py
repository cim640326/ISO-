from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models.document import Document, DocumentConversion
from app.models.auth import User, SystemLog
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

conv_bp = Blueprint('conversion', __name__)

@conv_bp.route('/', methods=['GET'])
@jwt_required()
def get_conversions():
    conversions = DocumentConversion.query.order_by(DocumentConversion.created_at.desc()).all()
    return jsonify([c.to_dict() for c in conversions]), 200

@conv_bp.route('/', methods=['POST'])
@jwt_required()
def create_conversion():
    data = request.get_json()
    username = get_jwt_identity()
    user = User.query.filter_by(username=username).first()
    
    new_conv = DocumentConversion(
        old_doc_number=data.get('old_doc_number'),
        old_doc_title=data.get('old_doc_title'),
        new_document_id=data.get('new_document_id'),
        conversion_type=data.get('conversion_type'),
        reason=data.get('reason'),
        description=data.get('description'),
        effective_date=datetime.strptime(data.get('effective_date'), '%Y-%m-%d').date() if data.get('effective_date') else None,
        created_by=user.id
    )
    
    db.session.add(new_conv)
    db.session.flush()
    
    # 紀錄日誌
    log = SystemLog(
        user_id=user.id,
        action='CONV_CREATE',
        target_type='document',
        target_id=new_conv.new_document_id,
        detail={"old": data.get('old_doc_number'), "conv_id": str(new_conv.id)}
    )
    db.session.add(log)
    db.session.commit()
    
    return jsonify(new_conv.to_dict()), 201

@conv_bp.route('/<id>', methods=['DELETE'])
@jwt_required()
def delete_conversion(id):
    conv = DocumentConversion.query.get_or_404(id)
    db.session.delete(conv)
    db.session.commit()
    return jsonify({"msg": "Record deleted"}), 200
