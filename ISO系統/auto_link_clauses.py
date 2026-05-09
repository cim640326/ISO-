from app import create_app
from app.extensions import db
from app.models.document import Document, ISOClause

def auto_link():
    app = create_app()
    with app.app_context():
        # 定義精確對應關係 (文件編號 -> 條文編號清單)
        mapping = {
            "TK-QP-401": ["4.1", "4.2", "4.4"],
            "TK-QP-501": ["5.2", "6.2"],
            "TK-QP-502": ["5.3"],
            "TK-QP-601": ["6.1"],
            "TK-QP-602": ["6.3"],
            "TK-QP-701": ["7.2", "7.3"],
            "TK-QP-702": ["7.1"],
            "TK-QP-703": ["7.5"],
            "TK-QP-801": ["8.1"],
            "TK-QP-802": ["8.2"],
            "TK-QP-803": ["8.3"],
            "TK-QP-804": ["8.4"],
            "TK-QP-805": ["8.5", "8.6"],
            "TK-QP-806": ["7.1"],
            "TK-QP-901": ["9.1"],
            "TK-QP-902": ["9.2"],
            "TK-QP-903": ["9.3"],
            "TK-QP-1001": ["8.7", "10.2"],
            "TK-QP-1002": ["10.3"]
        }

        print("Starting auto-linkage of procedures and clauses...")
        
        for doc_num, clause_nums in mapping.items():
            doc = Document.query.filter_by(doc_number=doc_num).first()
            if not doc:
                print(f"Warning: Document {doc_num} not found.")
                continue
            
            # 清除舊的對應 (如果有)
            doc.iso_clauses = []
            
            clauses = ISOClause.query.filter(ISOClause.clause_number.in_(clause_nums)).all()
            doc.iso_clauses = clauses
            
            linked_nums = [c.clause_number for c in clauses]
            print(f"Linked {doc_num} -> {linked_nums}")

        db.session.commit()
        print("Auto-linkage completed successfully.")

if __name__ == "__main__":
    auto_link()
