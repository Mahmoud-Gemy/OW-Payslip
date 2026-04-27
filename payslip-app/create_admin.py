# create_admin.py
from payslip_app import create_app
from payslip_app.db import get_db_engine
from payslip_app.models import Employee
from sqlalchemy.orm import sessionmaker
from werkzeug.security import generate_password_hash

def force_create_admin():
    app = create_app()
    with app.app_context():
        engine = get_db_engine()
        Session = sessionmaker(bind=engine)
        session = Session()

        try:
            # 1. حذف أي محاولة سابقة لليوزر ده عشان نضمن إن البيانات فريش
            session.query(Employee).filter_by(code='sysadmin').delete()
            session.commit()

            # 2. إنشاء المدير بالبيانات الجديدة
            # الباسورد: P@$$@w0rd@!#
            hashed_pw = generate_password_hash('P@$$@w0rd@!#')
            
            admin = Employee(
                code='sysadmin',
                name='System Administrator',
                national_id='12345678901234',
                password_hash=hashed_pw,
                role='admin',
                is_first_login=False
            )
            
            session.add(admin)
            session.commit()
            
            # 3. التأكد من الحفظ في قاعدة البيانات
            check = session.query(Employee).filter_by(code='sysadmin').first()
            if check:
                print("\n" + "="*40)
                print("✅ تم إنشاء حساب الأدمن بنجاح!")
                print(f"اسم المستخدم (User): {check.code}")
                print(f"كلمة المرور (Pass): P@$$@w0rd@!#")
                print("الصلاحية (Role): admin")
                print("="*40)
            else:
                print("❌ فشل التسجيل.. حاول مرة أخرى")
                
        except Exception as e:
            session.rollback()
            print(f"❌ حدث خطأ أثناء الحقن: {e}")
        finally:
            session.close()

if __name__ == "__main__":
    force_create_admin()
