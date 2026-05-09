import os
import uuid
from flask import jsonify, request, current_app, send_from_directory
from werkzeug.utils import secure_filename
from . import doc_bp
from app.extensions import db
from app.models.document import Document, DocumentVersion, DocumentCategory
from app.models.auth import User
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.utils.decorators import permission_required

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'pdf', 'doc', 'docx'}

@doc_bp.route('/', methods=['GET'])
@jwt_required()
def list_documents():
    docs = Document.query.all()
    return jsonify([d.to_dict() for d in docs]), 200

@doc_bp.route('/', methods=['POST'])
@jwt_required()
@permission_required('doc_create')
def create_document():
    # 處理 Multipart Form Data
    title = request.form.get('title')
    category_code = request.form.get('category_code')
    doc_number = request.form.get('doc_number')
    
    # 檢查文件編號是否已存在
    if Document.query.filter_by(doc_number=doc_number).first():
        return jsonify({"msg": f"文件編號 '{doc_number}' 已存在。請使用不同的編號，或是在現有文件下建立新版次。"}), 400

    if 'file' not in request.files:
        return jsonify({"msg": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({"msg": "不支援的檔案格式。請上傳 PDF 或 Word 檔案。"}), 400

    # 1. 取得分類
    category = DocumentCategory.query.filter_by(code=category_code).first()
    if not category:
        return jsonify({"msg": "Invalid category"}), 400

    # 2. 儲存檔案
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"{uuid.uuid4()}.{ext}"
    upload_path = current_app.config['UPLOAD_FOLDER']
    if not os.path.exists(upload_path):
        os.makedirs(upload_path)
    
    file.save(os.path.join(upload_path, filename))

    # 3. 建立資料紀錄
    username = get_jwt_identity()
    user = User.query.filter_by(username=username).first()

    new_doc = Document(
        doc_number=doc_number,
        title=title,
        category_id=category.id,
        status='draft',
        created_by=user.id
    )
    db.session.add(new_doc)
    db.session.flush() # 取得 ID

    new_version = DocumentVersion(
        document_id=new_doc.id,
        version_label='A',
        file_path=filename,
        created_by=user.id
    )
    db.session.add(new_version)
    db.session.flush()

    new_doc.current_version_id = new_version.id
    
    # 紀錄日誌
    from app.models.auth import SystemLog
    log = SystemLog(
        user_id=user.id,
        action='DOC_CREATE',
        target_type='document',
        target_id=new_doc.id,
        detail={"doc_number": doc_number}
    )
    db.session.add(log)
    db.session.commit()

    return jsonify(new_doc.to_dict()), 201

@doc_bp.route('/<doc_id>/download', methods=['GET'])
@jwt_required()
def download_document(doc_id):
    doc = Document.query.get_or_404(doc_id)
    version = DocumentVersion.query.get(doc.current_version_id)
    
    if not version:
        return jsonify({"msg": "No version found"}), 404
        
    return send_from_directory(
        current_app.config['UPLOAD_FOLDER'], 
        version.file_path,
        as_attachment=True,
        download_name=f"{doc.doc_number}_{doc.title}.pdf"
    )

@doc_bp.route('/<doc_id>/preview', methods=['GET'])
@jwt_required()
def preview_document(doc_id):
    doc = Document.query.get_or_404(doc_id)
    version = DocumentVersion.query.get(doc.current_version_id)
    
    ext = version.file_path.rsplit('.', 1)[1].lower()
    mimetypes = {
        'pdf': 'application/pdf',
        'doc': 'application/msword',
        'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    }
    
    return send_from_directory(
        current_app.config['UPLOAD_FOLDER'], 
        version.file_path,
        mimetype=mimetypes.get(ext, 'application/octet-stream')
    )

# --- 版次控制 API ---

@doc_bp.route('/<doc_id>/versions', methods=['GET'])
@jwt_required()
def list_versions(doc_id):
    doc = Document.query.get_or_404(doc_id)
    versions = DocumentVersion.query.filter_by(document_id=doc_id).order_by(DocumentVersion.created_at.desc()).all()
    
    return jsonify([{
        "id": str(v.id),
        "version_label": v.version_label,
        "change_summary": v.change_summary,
        "created_at": v.created_at.strftime('%Y-%m-%d %H:%M'),
        "is_current": v.id == doc.current_version_id
    } for v in versions]), 200

@doc_bp.route('/<doc_id>/versions', methods=['POST'])
@jwt_required()
@permission_required('doc_create')
def create_revision(doc_id):
    from app.services.version_service import VersionService
    
    if 'file' not in request.files:
        return jsonify({"msg": "No file part"}), 400
    
    file = request.files['file']
    change_summary = request.form.get('change_summary', '')
    
    username = get_jwt_identity()
    user = User.query.filter_by(username=username).first()
    
    new_ver, error = VersionService.create_new_version(doc_id, user.id, file, change_summary)
    if error:
        return jsonify({"msg": error}), 400
        
    return jsonify({"msg": "Revision created", "version": new_ver.version_label}), 201

@doc_bp.route('/<doc_id>/versions/<version_id>/rollback', methods=['POST'])
@jwt_required()
@permission_required('doc_approve')
def rollback_version(doc_id, version_id):
    from app.services.version_service import VersionService
    
    username = get_jwt_identity()
    user = User.query.filter_by(username=username).first()
    
    ver, error = VersionService.rollback_to_version(doc_id, version_id, user.id)
    if error:
        return jsonify({"msg": error}), 400
        
    return jsonify({"msg": f"Rolled back to version {ver.version_label}"}), 200

@doc_bp.route('/compare', methods=['GET'])
@jwt_required()
def compare_versions():
    v1_id = request.args.get('v1')
    v2_id = request.args.get('v2')
    
    v1 = DocumentVersion.query.get_or_404(v1_id)
    v2 = DocumentVersion.query.get_or_404(v2_id)
    
    return jsonify({
        "v1": {
            "label": v1.version_label,
            "summary": v1.change_summary,
            "date": v1.created_at.isoformat()
        },
        "v2": {
            "label": v2.version_label,
            "summary": v2.change_summary,
            "date": v2.created_at.isoformat()
        },
        "diff_summary": f"Comparing {v1.version_label} and {v2.version_label}"
    }), 200
