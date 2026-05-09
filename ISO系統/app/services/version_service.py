import os
import shutil
from app.extensions import db
from app.models.document import Document, DocumentVersion
from flask import current_app

class VersionService:
    @staticmethod
    def get_next_version_label(current_label):
        """
        自動遞增版次標籤 (A -> B, B -> C, ..., Z -> AA)
        """
        if not current_label:
            return "A"
        
        # 簡單的 A-Z 遞增邏輯
        last_char = current_label[-1]
        if last_char == 'Z':
            return current_label + 'A'
        return current_label[:-1] + chr(ord(last_char) + 1)

    @staticmethod
    def create_new_version(document_id, user_id, file, change_summary):
        """
        為現有文件建立新版次
        """
        doc = Document.query.get(document_id)
        if not doc:
            return None, "Document not found"

        # 1. 取得舊版次資訊
        old_version = DocumentVersion.query.get(doc.current_version_id)
        next_label = VersionService.get_next_version_label(old_version.version_label if old_version else None)

        # 2. 儲存新檔案
        import uuid
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4()}.{ext}"
        upload_path = current_app.config['UPLOAD_FOLDER']
        file.save(os.path.join(upload_path, filename))

        # 3. 建立新版次紀錄
        new_version = DocumentVersion(
            document_id=doc.id,
            version_label=next_label,
            file_path=filename,
            change_summary=change_summary,
            created_by=user_id
        )
        db.session.add(new_version)
        db.session.flush()

        # 4. 更新主文件狀態與指標
        doc.current_version_id = new_version.id
        doc.status = 'draft' # 新版次預設回歸草稿，需重新簽核
        
        # 紀錄日誌
        from app.models.auth import SystemLog
        log = SystemLog(
            user_id=user_id,
            action='DOC_UPLOAD',
            target_type='document',
            target_id=doc.id,
            detail={"version": next_label, "change": change_summary}
        )
        db.session.add(log)
        db.session.commit()

        return new_version, None

    @staticmethod
    def rollback_to_version(document_id, version_id, user_id):
        """
        將文件回復至特定舊版次
        """
        doc = Document.query.get(document_id)
        target_version = DocumentVersion.query.get(version_id)
        
        if not doc or not target_version:
            return None, "Document or Version not found"
        
        if target_version.document_id != doc.id:
            return None, "Version does not belong to this document"

        # ISO 實務通常是「建立一個新版次，其內容等於舊版次」
        # 但為了符合使用者「回復」需求，這裡實作「切換指標」並記錄 Log
        old_id = doc.current_version_id
        doc.current_version_id = target_version.id
        doc.status = 'published' # 回復通常視為恢復先前已核准的狀態
        
        from app.models.auth import SystemLog
        log = SystemLog(
            user_id=user_id,
            action='VERSION_ROLLBACK',
            target_type='document',
            target_id=doc.id,
            detail={
                "from_version_id": str(old_id),
                "to_version_id": str(target_version.id),
                "to_label": target_version.version_label
            }
        )
        db.session.add(log)
        db.session.commit()
        
        return target_version, None
