# payslip_app/__init__.py
import os
import logging
from flask_wtf.csrf import CSRFProtect
from logging.handlers import RotatingFileHandler
from flask import Flask
from celery import Celery # ضيفنا الاستيراد ده هنا

# استيراد الوحدات الداخلية
from .config import AppConfig
from .tasks import make_celery

# --- تعديل: تهيئة كائن Celery بإعدادات افتراضية عشان الـ Worker يشوفها ---
celery = Celery(__name__, broker=AppConfig.CELERY_BROKER_URL)

csrf = CSRFProtect()
def create_app(config_object=AppConfig):
    """
    Application Factory لإنشاء وتهيئة تطبيق Flask.
    """
    global celery

    # --- 1. تهيئة تطبيق Flask ---
    app = Flask(__name__)

    app.config.from_mapping(
        SECRET_KEY=config_object.SECRET_KEY,
        UPLOAD_FOLDER=config_object.UPLOAD_FOLDER,
        CELERY_BROKER_URL=config_object.CELERY_BROKER_URL,
        CELERY_RESULT_BACKEND=config_object.CELERY_RESULT_BACKEND,
        SESSION_COOKIE_SECURE=True,     # بتخلي الكوكيز مشفرة دايماً
        SESSION_COOKIE_HTTPONLY=True,   # بتمنع أي سكريبت خبيث يسرق الجلسة
        SESSION_COOKIE_SAMESITE='Lax',  # حماية احترافية ضد الـ CSRF
    )
    csrf.init_app(app)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # --- 2. إعدادات الـ Logging ---
    if not os.path.exists("logs"):
        os.makedirs("logs")
        
    handler = RotatingFileHandler("logs/app.log", maxBytes=1_000_000, backupCount=5)
    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
    )
    handler.setFormatter(formatter)
    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)

    # --- 3. ربط Celery بالتطبيق ---
    celery.conf.update(app.config) # تحديث إعدادات سيري من إعدادات فلاسك

    # --- 4. تسجيل الـ Blueprints ---
    with app.app_context():
        from .routes.auth_routes import auth_bp
        from .routes.main_routes import main_bp
        from .routes.admin_routes import admin_bp

        app.register_blueprint(auth_bp)
        app.register_blueprint(main_bp)
        app.register_blueprint(admin_bp)

    return app
