from app import create_app
from app.extensions import db
from app.models.document import Document, DocumentCategory, DocumentVersion, ISOClause
import uuid

def import_docs():
    app = create_app()
    with app.app_context():
        # 取得類別 ID
        qp_cat = DocumentCategory.query.filter_by(code='QP').first()
        if not qp_cat:
            qp_cat = DocumentCategory(code='QP', name='品質程序書')
            db.session.add(qp_cat)
            db.session.commit()

        docs_data = [
            ("4", "TK-QP-401", "組織背景與利害關係人管理程序"),
            ("5", "TK-QP-501", "品質政策與品質目標管理程序"),
            ("5", "TK-QP-502", "組織角色、職責與權限管理程序"),
            ("6", "TK-QP-601", "風險與機會管理程序"),
            ("6", "TK-QP-602", "品質目標規劃與變更管理程序"),
            ("7", "TK-QP-701", "人力資源與能力管理程序"),
            ("7", "TK-QP-702", "基礎設施與工作環境管理程序"),
            ("7", "TK-QP-703", "文件化資訊管理程序"),
            ("8", "TK-QP-801", "產品與服務規劃管理程序"),
            ("8", "TK-QP-802", "客戶需求與溝通管理程序"),
            ("8", "TK-QP-803", "設計與開發管理程序"),
            ("8", "TK-QP-804", "外部供應商管理程序"),
            ("8", "TK-QP-805", "生產與服務提供管理程序"),
            ("8", "TK-QP-806", "監控與量測設備管理程序"),
            ("9", "TK-QP-901", "客戶滿意度監測程序"),
            ("9", "TK-QP-902", "內部稽核管理程序"),
            ("9", "TK-QP-903", "管理審查程序"),
            ("10", "TK-QP-1001", "不符合事項與矯正措施管理程序"),
            ("10", "TK-QP-1002", "持續改善管理程序")
        ]

        # 取得系統管理員 ID 做為建立者
        from app.models.auth import User
        admin = User.query.filter_by(username='admin').first()
        admin_id = admin.id if admin else None

        for chapter, doc_num, title in docs_data:
            if not Document.query.filter_by(doc_number=doc_num).first():
                doc = Document(
                    doc_number=doc_num,
                    title=title,
                    category_id=qp_cat.id,
                    status='draft',
                    created_by=admin_id
                )
                db.session.add(doc)
                db.session.flush() # 取得 doc.id

                # 建立一個虛擬的 Rev.A 版次 (無檔案)
                version = DocumentVersion(
                    document_id=doc.id,
                    version_label='A',
                    file_path='PENDING', # 標註待上傳
                    change_summary='初始建立',
                    created_by=admin_id
                )
                db.session.add(version)
                db.session.flush()

                doc.current_version_id = version.id
                
                # 自動連結至對應的 ISO 條文 (模糊匹配章節)
                clause = ISOClause.query.filter(ISOClause.clause_number.like(f"{chapter}.%")).first()
                if clause:
                    doc.iso_clauses.append(clause)
                
                print(f"Imported: {doc_num} - {title} (Linked to ISO {clause.clause_number if clause else 'N/A'})")

        db.session.commit()
        print("All documents imported successfully.")

if __name__ == "__main__":
    import_docs()
