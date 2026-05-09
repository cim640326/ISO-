from datetime import datetime
import uuid
from sqlalchemy.dialects.postgresql import UUID
from app.extensions import db

class DocumentCategory(db.Model):
    __tablename__ = 'document_categories'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code = db.Column(db.String(20), unique=True, nullable=False) # e.g., QM, QP
    name = db.Column(db.String(100), nullable=False)
    
    documents = db.relationship('Document', backref='category', lazy=True)

class Document(db.Model):
    __tablename__ = 'documents'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    doc_number = db.Column(db.String(50), unique=True, nullable=False)
    title = db.Column(db.String(255), nullable=False)
    category_id = db.Column(db.String(36), db.ForeignKey('document_categories.id'))
    current_version_id = db.Column(db.String(36), db.ForeignKey('document_versions.id', ondelete='SET NULL'))
    status = db.Column(db.String(20), default='draft') # draft, reviewing, approved, published, obsolete
    created_by = db.Column(db.String(36), db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # versions = relationship('DocumentVersion', ...) defined via backref in DocumentVersion
    
    def to_dict(self):
        curr_ver = DocumentVersion.query.get(self.current_version_id) if self.current_version_id else None
        return {
            "id": str(self.id),
            "doc_number": self.doc_number,
            "title": self.title,
            "category": self.category.name if self.category else None,
            "status": self.status,
            "version": curr_ver.version_label if curr_ver else "N/A",
            "current_version_id": str(self.current_version_id) if self.current_version_id else None,
            "updated_at": self.updated_at.strftime('%Y-%m-%d %H:%M')
        }

class DocumentVersion(db.Model):
    __tablename__ = 'document_versions'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    document_id = db.Column(db.String(36), db.ForeignKey('documents.id', ondelete='CASCADE'))
    version_label = db.Column(db.String(20), nullable=False) # e.g., A, B, 1.0
    file_path = db.Column(db.Text, nullable=False)
    change_summary = db.Column(db.Text)
    expiry_date = db.Column(db.Date)
    created_by = db.Column(db.String(36), db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    document = db.relationship('Document', foreign_keys=[document_id], backref=db.backref('versions', lazy=True, cascade="all, delete-orphan"))

# 多對多映射表
document_clause_mapping = db.Table(
    'document_clause_mapping',
    db.Column('document_id', db.String(36), db.ForeignKey('documents.id', ondelete='CASCADE'), primary_key=True),
    db.Column('iso_clause_id', db.String(36), db.ForeignKey('iso_clauses.id', ondelete='CASCADE'), primary_key=True)
)

class ISOClause(db.Model):
    __tablename__ = 'iso_clauses'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    clause_number = db.Column(db.String(20), unique=True, nullable=False) # e.g., 7.5.1
    title = db.Column(db.String(255), nullable=False)
    audit_purpose = db.Column(db.Text) # 稽核目的
    correspondence_detail = db.Column(db.Text) # 對應/檢查要點
    
    # 關聯文件
    documents = db.relationship('Document', secondary=document_clause_mapping, backref='iso_clauses')

    def to_dict(self):
        return {
            "id": str(self.id),
            "clause_number": self.clause_number,
            "title": self.title,
            "audit_purpose": self.audit_purpose,
            "correspondence_detail": self.correspondence_detail
        }

class DocumentConversion(db.Model):
    __tablename__ = 'document_conversions'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    old_doc_number = db.Column(db.String(50), nullable=False)
    old_doc_title = db.Column(db.String(255), nullable=False)
    new_document_id = db.Column(db.String(36), db.ForeignKey('documents.id', ondelete='SET NULL'))
    conversion_type = db.Column(db.String(50)) # e.g., 'Revision', 'Renumbering'
    reason = db.Column(db.Text)
    description = db.Column(db.Text)
    effective_date = db.Column(db.Date)
    created_by = db.Column(db.String(36), db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 關聯
    new_document = db.relationship('Document', backref='conversion_history')
    attachments = db.relationship('ConversionAttachment', backref='conversion', lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": str(self.id),
            "old_doc_number": self.old_doc_number,
            "old_doc_title": self.old_doc_title,
            "new_doc_number": self.new_document.doc_number if self.new_document else "N/A",
            "new_doc_title": self.new_document.title if self.new_document else "N/A",
            "new_document_id": self.new_document_id,
            "conversion_type": self.conversion_type,
            "reason": self.reason,
            "description": self.description,
            "effective_date": self.effective_date.strftime('%Y-%m-%d') if self.effective_date else None,
            "created_at": self.created_at.strftime('%Y-%m-%d %H:%M')
        }

class ConversionAttachment(db.Model):
    __tablename__ = 'conversion_attachments'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    conversion_id = db.Column(db.String(36), db.ForeignKey('document_conversions.id', ondelete='CASCADE'))
    file_path = db.Column(db.Text, nullable=False)
    file_name = db.Column(db.String(255), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
