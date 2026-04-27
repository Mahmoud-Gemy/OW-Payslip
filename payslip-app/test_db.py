from payslip_app import create_app
from payslip_app.db import get_db_engine
from sqlalchemy import inspect, text

# تشغيل التطبيق عشان نقرأ الإعدادات
app = create_app()

with app.app_context():
    print("\n" + "="*50)
    print("🔍 جاري فحص وتحديث قاعدة بيانات PostgreSQL...")
    print("="*50)
    
    try:
        engine = get_db_engine()
        
        # 1. محاولة إضافة العمود الجديد (Migration)
        with engine.connect() as conn:
            try:
                # التأكد من إضافة العمود في حالة عدم وجوده
                conn.execute(text("ALTER TABLE employees ADD COLUMN IF NOT EXISTS is_first_login BOOLEAN DEFAULT TRUE;"))
                conn.commit()
                print("✅ تم فحص/إضافة خانة 'is_first_login' بنجاح!")
            except Exception as sql_e:
                print(f"⚠️ تنبيه أثناء تحديث الجدول: {sql_e}")

        # 2. فحص اسم قاعدة البيانات المتصل بيها
        with engine.connect() as conn:
            result = conn.execute(text("SELECT current_database();"))
            db_name = result.scalar()
            print(f"✅ متصل حالياً بقاعدة بيانات: {db_name}")

        # 3. فحص الجداول الموجودة
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"🗂️ الجداول المكتشفة: {tables}")

        # 4. عرض ملخص للمستخدمين للتأكد من الحالة الجديدة
        if 'employees' in tables:
            with engine.connect() as conn:
                # سحب البيانات بما فيها العمود الجديد
                query = text("SELECT code, name, role, is_first_login FROM employees")
                users = conn.execute(query).fetchall()
                
                print(f"\n👥 عدد المستخدمين المسجلين: {len(users)}")
                print("-" * 50)
                for u in users:
                    status = "يجب تغيير الباسورد" if u[3] else "حساب مفعل"
                    print(f"   - كود: {u[0]} | اسم: {u[1]} | الحالة: [{status}]")
        else:
            print("\n❌ خطأ: جدول 'employees' غير موجود!")
            
    except Exception as e:
        print(f"\n❌ فشل الاتصال أو التحديث! السبب:\n{e}")
        
    print("\n" + "="*50 + "\n")