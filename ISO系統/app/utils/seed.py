from app.extensions import db
from app.models.auth import User, Role, Permission, Department
from app.models.document import DocumentCategory, ISOClause
import uuid

def seed_data():
    # 1. 建立基礎權限
    permissions_list = [
        ('role_manage', '管理角色與權限'),
        ('dept_manage', '管理部門'),
        ('doc_create', '建立文件'),
        ('doc_approve', '審核文件'),
        ('audit_manage', '管理稽核計畫')
    ]
    
    perms = {}
    for code, name in permissions_list:
        perm = Permission.query.filter_by(code=code).first()
        if not perm:
            perm = Permission(code=code, name=name)
            db.session.add(perm)
        perms[code] = perm
    
    # 2. 建立管理員角色
    admin_role = Role.query.filter_by(name='Admin').first()
    if not admin_role:
        admin_role = Role(name='Admin', description='系統管理員')
        db.session.add(admin_role)
    
    # 指派所有權限給 Admin
    admin_role.permissions = list(perms.values())
    
    # 3. 建立預設部門
    dept = Department.query.filter_by(name='Management').first()
    if not dept:
        dept = Department(name='Management')
        db.session.add(dept)
    
    db.session.commit() # 先提交以取得 ID
    
    # 3.5 建立文件類別
    categories = [
        ('QM', '品質手冊'),
        ('QP', '程序書'),
        ('WI', '指導書'),
        ('FM', '表單')
    ]
    for code, name in categories:
        if not DocumentCategory.query.filter_by(code=code).first():
            db.session.add(DocumentCategory(code=code, name=name))
    
    # 3.7 建立 ISO 條文 (Chapter 4-10)
    iso_data = [
        ('4.4', '品質管理系統及其過程', '確保組織識別並管理實現品質目標所需的過程。', '檢查是否定義了過程的輸入、輸出、順序與相互關係。'),
        ('5.2', '品質政策', '傳達組織對品質的承諾。', '檢查政策是否適當、是否被理解並可取得。'),
        ('6.1', '應對風險和機遇的措施', '確保品質管理系統能達成其預期結果。', '查看風險評估紀錄與對應措施。'),
        ('7.5', '成文資訊', '確保品質管理系統所需的成文資訊得到控制。', '檢查文件編號、核准、版次與存取控制。'),
        ('8.5', '生產和服務提供', '在受控條件下執行生產。', '檢查作業指導書、設備維護與監測紀錄。'),
        ('9.2', '內部稽核', '判定品質管理系統是否符合要求。', '查看稽核計畫、紀錄與缺失追蹤。'),
        ('10.2', '不合格與糾正措施', '應對不合格並消除原因。', '檢查 NCR 與 CAPA 紀錄。')
    ]
    for num, title, purpose, detail in iso_data:
        if not ISOClause.query.filter_by(clause_number=num).first():
            db.session.add(ISOClause(clause_number=num, title=title, audit_purpose=purpose, correspondence_detail=detail))

    # 4. 建立預設管理員帳號 (密碼: 123)
    admin_user = User.query.filter_by(username='admin').first()
    if not admin_user:
        admin_user = User(
            username='admin',
            email='admin@example.com',
            full_name='System Administrator',
            dept_id=dept.id
        )
        admin_user.set_password('123')
        admin_user.roles.append(admin_role)
        db.session.add(admin_user)
        db.session.commit()
        print("Admin user created: admin / 123")
    else:
        # 強制更新現有 admin 密碼為 123
        admin_user.set_password('123')
        db.session.commit()
        print("Admin user password updated to 123.")
