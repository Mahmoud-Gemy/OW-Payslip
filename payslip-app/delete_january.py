# delete_january.py
from payslip_app import create_app
from payslip_app.db import get_db_engine
from payslip_app.models import Payslip, UploadJob  # هنمسح كمان سجل الرفع عشان يختفي من الـ Dashboard
from sqlalchemy.orm import sessionmaker

def delete_january_data():
    app = create_app()
    with app.app_context():
        engine = get_db_engine()
        Session = sessionmaker(bind=engine)
        session = Session()

        try:
            # هنحاول نمسح بكل أشكال شهر يناير الممكنة في السستم عندك
            possible_january_values = ["1", "01", "January", "يناير"]
            
            # 1. مسح سجلات المرتبات
            query_payslips = session.query(Payslip).filter(
                Payslip.year == 2026,
                Payslip.month.in_(possible_january_values)
            )
            
            payslips_count = query_payslips.count()
            if payslips_count > 0:
                query_payslips.delete(synchronize_session=False)

            # 2. مسح سجل عملية الرفع (عشان متبانش في الـ History إنها لسه موجودة)
            query_jobs = session.query(UploadJob).filter(
                UploadJob.year == 2026,
                UploadJob.month.in_(possible_january_values)
            )
            query_jobs.delete(synchronize_session=False)

            session.commit()
            
            if payslips_count > 0:
                print(f"✅ مية مية.. تم مسح {payslips_count} سجل مرتبات لشهـر يناير 2026.")
            else:
                print("⚠️ ملقيتش بيانات لشهـر يناير 2026 عشان أمسحها.")
                
        except Exception as e:
            session.rollback()
            print(f"❌ حصل خطأ أثناء المسح: {e}")
        finally:
            session.close()

if __name__ == "__main__":
    delete_january_data()
