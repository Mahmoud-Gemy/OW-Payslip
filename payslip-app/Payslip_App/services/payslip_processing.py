# payslip_app/services/payslip_processing.py
import pandas as pd
import json
from werkzeug.security import generate_password_hash
from celery.utils.log import get_task_logger
from ..models import Employee, Payslip, UploadJob
from ..db import get_db_engine
from sqlalchemy.orm import sessionmaker
from .. import celery

logger = get_task_logger(__name__)

def safe_float(val):
    if pd.isna(val):
        return 0.0
    try:
        return float(val)
    except (ValueError, TypeError):
        return 0.0

def clean_excel_value(val):
    """دالة لتنظيف قيم الإكسيل من الـ .0 وتحويلها لنص نظيف"""
    if pd.isna(val):
        return ""
    str_val = str(val).strip()
    if str_val.endswith('.0'):
        return str_val[:-2]
    return str_val

@celery.task(bind=True)
def process_payslip_file(self, job_id, file_path, year, month):
    engine = get_db_engine()
    Session = sessionmaker(bind=engine)
    db = Session()
    
    job = db.query(UploadJob).get(job_id)
    if not job:
        db.close()
        return "Job not found"

    # متغير لحفظ الحالة قبل إغلاق قاعدة البيانات
    final_status = "unknown"

    try:
        if file_path.endswith('.csv'):
            try:
                df = pd.read_csv(file_path, encoding='utf-8')
            except UnicodeDecodeError:
                df = pd.read_csv(file_path, encoding='windows-1256')
        else:
            df = pd.read_excel(file_path, engine='openpyxl')

        df.columns = df.columns.str.strip()
        processed_count = 0
        
        core_cols = ['كود', 'اسم الموظف', 'National ID', 'كلمة المرور', 'اجمالى الاستحقاقات', 'اجمالى الاستقطاعات', 'صافى الراتب']
        info_cols = ['الوظيفة', 'اسم البنك', 'الادارة الفرعية المجمعه', 'رقم الحساب', 'تاريخ التعيين']
        
        for index, row in df.iterrows():
            # تنظيف البيانات الأساسية من الـ .0 قبل التعامل معها
            emp_code = clean_excel_value(row.get('كود', ''))
            emp_name = str(row.get('اسم الموظف', '')).strip()
            national_id = clean_excel_value(row.get('National ID', ''))
            
            if not emp_code or emp_code == 'nan':
                continue

            employee = db.query(Employee).filter_by(code=emp_code).first()
            if not employee:
                # تنظيف كلمة المرور الافتراضية أيضاً
                default_pass_raw = row.get('كلمة المرور', national_id)
                default_password = clean_excel_value(default_pass_raw)
                
                if not default_password or default_password == 'nan':
                    default_password = emp_code 
                    
                employee = Employee(
                    code=emp_code,
                    name=emp_name,
                    national_id=national_id if national_id != 'nan' else None,
                    password_hash=generate_password_hash(default_password),
                    role='employee',
                    is_first_login=True
                )
                db.add(employee)
                db.flush()

            # تحويل المبالغ المالية بأمان
            total_entitlements = safe_float(row.get('اجمالى الاستحقاقات', 0))
            total_deductions = abs(safe_float(row.get('اجمالى الاستقطاعات', 0)))
            net_salary = safe_float(row.get('صافى الراتب', 0))

            basic_info = {}
            entitlements = {}
            deductions = {}
            
            for col_name, val in row.items():
                col_name = str(col_name).strip()
                if col_name in core_cols or pd.isna(val):
                    continue
                
                if col_name in info_cols:
                    val_str = clean_excel_value(val)
                    if val_str and val_str not in ('nan', 'NaT', 'None'):
                        basic_info[col_name] = val_str
                    continue
                    
                num_val = safe_float(val)
                if num_val > 0:
                    entitlements[col_name] = round(num_val, 2)
                elif num_val < 0:
                    deductions[col_name] = abs(round(num_val, 2))

            clean_details = {
                "basic_info": basic_info,
                "entitlements": entitlements,
                "deductions": deductions
            }

            existing_payslip = db.query(Payslip).filter_by(
                employee_id=employee.id, year=year, month=month
            ).first()

            if existing_payslip:
                existing_payslip.total_entitlements = total_entitlements
                existing_payslip.total_deductions = total_deductions
                existing_payslip.net_salary = net_salary
                existing_payslip.details = clean_details
            else:
                new_payslip = Payslip(
                    employee_id=employee.id,
                    year=year,
                    month=month,
                    total_entitlements=total_entitlements,
                    total_deductions=total_deductions,
                    net_salary=net_salary,
                    details=clean_details
                )
                db.add(new_payslip)
                
            processed_count += 1

        job.status = 'success'
        job.details = f'تمت معالجة عدد {processed_count} موظف بنجاح.'
        db.commit()
        final_status = job.status

    except Exception as e:
        db.rollback()
        logger.error(f"❌ حدث خطأ أثناء معالجة الملف: {str(e)}", exc_info=True)
        job = db.query(UploadJob).get(job_id)
        if job:
            job.status = 'failed'
            # إضافة رسالة مخصصة لمشكلة الرقم القومي المكرر
            if "employees_national_id_key" in str(e):
                job.details = 'خطأ: يوجد موظف في الإكسيل يحمل رقم قومي مسجل مسبقاً لموظف آخر.'
            else:
                job.details = f'خطأ: {str(e)}'
            db.commit()
            final_status = job.status
        else:
            final_status = 'failed'
            
    finally:
        db.close()
        
    return final_status