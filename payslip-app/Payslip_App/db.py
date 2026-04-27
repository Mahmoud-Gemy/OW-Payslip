# payslip_app/db.py
from sqlalchemy import create_engine, text
from .config import AppConfig
import logging

logger = logging.getLogger(__name__)

# متغير عام يبدأ بـ None
engine = None

def get_db_engine():
    """
    دالة ذكية تنشئ محرك قاعدة البيانات عند أول طلب فقط (Lazy Loading).
    وتعيد نفس المحرك في الطلبات التالية.
    """
    global engine
    
    if engine is None:
        try:
            logger.info("Initializing new Database Engine (Lazy Loading)...")
            
            # إنشاء المحرك
            engine = create_engine(
                AppConfig.SQLALCHEMY_DATABASE_URI,
                pool_size=50,
                max_overflow=100,
                pool_timeout=30,
                pool_recycle=1800,
            )
            
            # اختبار الاتصال فوراً
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
                logger.info("✅ Database connection established successfully.")
                
        except Exception as e:
            logger.error(f"❌ FATAL ERROR: Could not connect to the database. Details: {e}")
            raise

    return engine

def init_db():
    """إنشاء جميع الجداول في قاعدة البيانات بناءً على الـ Models"""
    from .models import Base
    engine = get_db_engine()
    Base.metadata.create_all(engine)
    print("✅ Database tables created successfully.")