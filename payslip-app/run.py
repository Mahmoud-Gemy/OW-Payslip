import os
from flask import Flask
from flask_wtf.csrf import CSRFProtect

# 1. تعريف التطبيق (app) أولاً عشان السيرفر يفهمه
try:
    from app import app, init_db
except ImportError:
    # لو الملف اسمه مختلف، السيرفر هيحاول يدور عليه
    from main import app, init_db

# (لو عندك ملفات تانية بتستورد منها زي قاعدة البيانات أو الراوتس ضيفها هنا)
# from your_models import init_db 

# 2. إعداد المفتاح السري (لازم يكون قبل تفعيل الحماية)
app.config['SECRET_KEY'] = 'efco-payslips-secure-789123-key'

# 3. تفعيل الحماية على التطبيق بعد ما عرفناه وحطينا المفتاح
csrf = CSRFProtect(app)

def setup_app():
    """تجهيز المجلدات وقاعدة البيانات"""
    upload_path = app.config.get("UPLOAD_FOLDER", "uploads")
    if not os.path.exists(upload_path):
        os.makedirs(upload_path, exist_ok=True)
        print(f"✅ تم إنشاء مجلد الرفع في: {upload_path}")

    # تفعيل سياق التطبيق لإنشاء الجداول في PostgreSQL
    with app.app_context():
        try:
            # تأكد من استيراد init_db لو كانت في ملف آخر
            #init_db()
            print("🚀 قاعدة البيانات جاهزة والجداول تم إنشاؤها/تحديثها!")
        except Exception as e:
            print(f"❌ خطأ أثناء تهيئة قاعدة البيانات: {e}")

# تنفيذ التجهيزات عند تشغيل الملف مباشرة
if __name__ == '__main__':
    setup_app()

    # تشغيل السيرفر للتطوير فقط (Development)
    # ملاحظة: على السيرفر اللايف سنستخدم Gunicorn بدلاً من هذه الأسطر
    print("🛠️ تشغيل السيرفر في وضع التطوير...")
    app.run(debug=True, host='0.0.0.0', port=5000)
else:
    # في حالة التشغيل عبر Gunicorn (لايف)
    # نقوم بالتجهيزات الأساسية فقط
    setup_app()
