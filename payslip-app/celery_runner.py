# celery_runner.py
from payslip_app import create_app

# 1. إنشاء التطبيق لتحميل الإعدادات (بما في ذلك روابط Redis)
app = create_app()

# 2. استيراد كائن celery بعد أن تم تهيئته داخل create_app
from payslip_app import celery