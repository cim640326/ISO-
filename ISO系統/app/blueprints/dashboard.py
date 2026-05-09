from flask import Blueprint, jsonify
from app.extensions import db
from app.models.document import Document, DocumentVersion, ISOClause, document_clause_mapping
from app.models.auth import User, SystemLog
from sqlalchemy import func
from datetime import datetime, timedelta
from flask_jwt_extended import jwt_required

dash_bp = Blueprint('dashboard', __name__)

@dash_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    # 1. 基礎統計
    total_docs = Document.query.count()
    obsolete_docs = Document.query.filter_by(status='obsolete').count()
    pending_approvals = 5 # 模擬數據
    rejected_docs = Document.query.filter_by(status='rejected').count()
    
    # 2. ISO 總體覆蓋率
    total_clauses = ISOClause.query.count()
    covered_clauses = db.session.query(func.count(func.distinct(document_clause_mapping.c.iso_clause_id))).scalar()
    coverage_rate = (covered_clauses / total_clauses * 100) if total_clauses > 0 else 0

    # 3. ISO 章節覆蓋分佈 (Chapter Breakdown)
    chapters = {
        "4": "組織背景", "5": "領導力", "6": "規劃", 
        "7": "支援", "8": "營運", "9": "績效評估", "10": "改善"
    }
    chapter_stats = []
    for c_prefix, c_name in chapters.items():
        total = ISOClause.query.filter(ISOClause.clause_number.like(f"{c_prefix}.%")).count()
        if total == 0: continue
        # 覆蓋數：該章節下至少連結一個文件的條文數
        covered = db.session.query(func.count(func.distinct(document_clause_mapping.c.iso_clause_id)))\
            .join(ISOClause, document_clause_mapping.c.iso_clause_id == ISOClause.id)\
            .filter(ISOClause.clause_number.like(f"{c_prefix}.%")).scalar()
        chapter_stats.append({
            "chapter": c_prefix,
            "name": c_name,
            "rate": round((covered / total * 100), 1) if total > 0 else 0
        })

    # 4. 最近活動 (文件履歷)
    recent_logs = db.session.query(SystemLog, Document.doc_number, Document.title)\
        .join(Document, SystemLog.target_id == Document.id)\
        .filter(SystemLog.target_type == 'document')\
        .order_by(SystemLog.created_at.desc())\
        .limit(10).all()
    
    activity_data = []
    for log, doc_num, doc_title in recent_logs:
        action_map = {
            'DOC_CREATE': '新增文件', 'DOC_UPLOAD': '上傳檔案', 
            'DOC_SUBMIT': '文件送審', 'DOC_APPROVE': '簽核核准', 
            'DOC_REJECT': '簽核駁回', 'CONV_CREATE': '建立改版對照', 
            'VERSION_ROLLBACK': '版本回復'
        }
        activity_data.append({
            "doc_number": doc_num, "title": doc_title,
            "action": action_map.get(log.action, log.action),
            "time": log.created_at.strftime('%m-%d %H:%M')
        })

    return jsonify({
        "cards": {
            "total_docs": total_docs,
            "pending_approvals": pending_approvals,
            "rejected_docs": rejected_docs,
            "obsolete_docs": obsolete_docs
        },
        "iso_coverage": round(coverage_rate, 1),
        "chapter_stats": chapter_stats,
        "recent_activities": activity_data
    }), 200
