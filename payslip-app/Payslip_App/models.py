# payslip_app/models.py
from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Text, JSON
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

# الفئة الأساسية اللي هترث منها كل الجداول
Base = declarative_base()

class Employee(Base):
    """جدول بيانات الموظفين والمديرين"""
    __tablename__ = 'employees'
    
    id = Column(Integer, primary_key=True)
    code = Column(String(50), unique=True, nullable=False, index=True) # كود الموظف (Username)
    name = Column(String(150), nullable=False)
    national_id = Column(String(20), unique=True, nullable=False) # الرقم القومي
    mobile_number = Column(String(20), nullable=True) # أضفناه ليكون متوافق مع صفحة الموظفين
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default='employee') # الصلاحية: 'admin' أو 'employee'
    
    # الحقل السحري: True تعني أنه سيتم تحويله لصفحة تغيير الباسورد فوراً
    is_first_login = Column(Boolean, default=True) 
    
    # ربط الموظف بجدول الرواتب (علاقة 1 إلى متعدد)
    payslips = relationship('Payslip', back_populates='employee', cascade="all, delete-orphan")

class Payslip(Base):
    """جدول كشوف المرتبات الشهرية"""
    __tablename__ = 'payslips'
    
    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey('employees.id'), nullable=False)
    year = Column(Integer, nullable=False)
    month = Column(String(20), nullable=False)
    
    # ملخص الراتب
    total_entitlements = Column(Float, default=0.0) # إجمالي الاستحقاقات
    total_deductions = Column(Float, default=0.0)   # إجمالي الاستقطاعات
    net_salary = Column(Float, default=0.0)          # الصافي
    
    # التفاصيل الكاملة بتنسيق JSON
    details = Column(JSON, nullable=False) 
    
    # ربط الراتب بالموظف
    employee = relationship('Employee', back_populates='payslips')

class UploadJob(Base):
    """جدول تتبع حالة معالجة ملفات الإكسل"""
    __tablename__ = 'upload_jobs'
    
    id = Column(Integer, primary_key=True)
    filename = Column(String(255), nullable=False)
    year = Column(Integer, nullable=False)
    month = Column(String(20), nullable=False)
    status = Column(String(50), default='processing') # processing, success, failed
    details = Column(Text, nullable=True) 
    created_at = Column(DateTime, default=datetime.utcnow)