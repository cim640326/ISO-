from datetime import datetime
import uuid
from sqlalchemy.dialects.postgresql import UUID
from app.extensions import db

class ApprovalTask(db.Model):
    __tablename__ = 'approval_tasks'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    version_id = db.Column(db.String(36), db.ForeignKey('document_versions.id', ondelete='CASCADE'))
    approver_id = db.Column(db.String(36), db.ForeignKey('users.id'))
    status = db.Column(db.String(20), default='pending') # pending, approved, rejected
    comment = db.Column(db.Text)
    processed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    version = db.relationship('DocumentVersion', backref=db.backref('approval_tasks', lazy=True, cascade="all, delete-orphan"))
    approver = db.relationship('User', backref='pending_tasks', lazy=True)

    def to_dict(self):
        return {
            "id": str(self.id),
            "doc_title": self.version.document.title,
            "doc_number": self.version.document.doc_number,
            "version_label": self.version.version_label,
            "status": self.status,
            "created_at": self.created_at.strftime('%Y-%m-%d %H:%M')
        }
