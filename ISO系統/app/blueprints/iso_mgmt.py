from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models.document import ISOClause, Document
from flask_jwt_extended import jwt_required

iso_bp = Blueprint('iso', __name__)

@iso_bp.route('/clauses', methods=['GET'])
@jwt_required()
def get_clauses():
    clauses = ISOClause.query.all()
    # 使用 Python 進行數值化排序，解決字串排序 10 < 4 的問題
    sorted_clauses = sorted(clauses, key=lambda x: [int(s) for s in x.clause_number.split('.') if s.isdigit()])
    return jsonify([c.to_dict() for c in sorted_clauses]), 200

@iso_bp.route('/clauses/<clause_id>/documents', methods=['GET'])
@jwt_required()
def get_clause_documents(clause_id):
    clause = ISOClause.query.get_or_404(clause_id)
    docs = clause.documents
    return jsonify([d.to_dict() for d in docs]), 200

@iso_bp.route('/mapping', methods=['POST'])
@jwt_required()
def link_document_clause():
    data = request.get_json()
    doc_id = data.get('document_id')
    clause_ids = data.get('clause_ids', []) # List of clause IDs
    
    doc = Document.query.get_or_404(doc_id)
    clauses = ISOClause.query.filter(ISOClause.id.in_(clause_ids)).all()
    
    doc.iso_clauses = clauses
    db.session.commit()
    
    return jsonify({"msg": "Mapping updated"}), 200
