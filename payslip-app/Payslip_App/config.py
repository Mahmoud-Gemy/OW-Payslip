# payslip_app/config.py
import os
import configparser

class Config:
    def __init__(self):
        # دي بتجيب مسار الفولدر الرئيسي اللي بره payslip_app
        root_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        config_file_path = os.path.join(root_path, "config.ini")
        
        config = configparser.ConfigParser()
        
        if not os.path.exists(config_file_path):
            raise FileNotFoundError(f"ملف الإعدادات غير موجود في: {config_file_path}")
            
        config.read(config_file_path, encoding="utf-8")
        
        # قراءة الإعدادات
        self.SECRET_KEY = config["Application"].get("SecretKey")
        self.UPLOAD_FOLDER = config["Application"].get("UploadFolder", "uploads")
        self.DB_SERVER = config["Database"].get("Server")
        self.DB_NAME = config["Database"].get("Database")
        self.DB_USER = config["Database"].get("User")
        self.DB_PASSWORD = config["Database"].get("Password")
        self.DB_PORT = config["Database"].get("Port", "5432")
        self.CELERY_BROKER_URL = config["Celery"].get("BrokerUrl")
        self.CELERY_RESULT_BACKEND = config["Celery"].get("ResultBackend")

    @property
    def SQLALCHEMY_DATABASE_URI(self):
        from urllib.parse import quote_plus
        return f"postgresql+psycopg2://{self.DB_USER}:{quote_plus(self.DB_PASSWORD)}@{self.DB_SERVER}:{self.DB_PORT}/{self.DB_NAME}"

AppConfig = Config()