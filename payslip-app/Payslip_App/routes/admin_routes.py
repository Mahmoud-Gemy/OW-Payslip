# payslip_app/routes/admin_routes.py
import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, jsonify
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash # لتشفير كلمة المرور الجديدة
from sqlalchemy.orm import sessionmaker, joinedload
from datetime import datetime

from ..db import get_db_engine
from ..models import Employee, UploadJob, Payslip
from ..utils import admin_required
from ..services.payslip_processing import process_payslip_file

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def get_db_session():
    """إنشاء جلسة اتصال جديدة مع قاعدة البيانات"""
    engine = get_db_engine()
    Session = sessionmaker(bind=engine)
    return Session()

# --- قسم لوحة التحكم الرئيسية ---

@admin_bp.route('/overview')
@admin_required
def payslips_overview():
    """لوحة تحكم الأدمن: عرض الرواتب المتاحة ومتابعة عمليات الرفع"""
    db = get_db_session()
    
    # 1. تجهيز بيانات الـ Accordion (السنين والشهور المتاحة في الداتابيز)
    all_payslips = db.query(Payslip.year, Payslip.month).distinct().all()
    
    payslip_data = {}
    for year, month in all_payslips:
        if year not in payslip_data:
            payslip_data[year] = []
        if month not in payslip_data[year]:
            payslip_data[year].append(month)
    
    # --- الكود السحري الجديد لترتيب السنين والشهور ---
    sorted_payslip_data = {}
    
    # ترتيب السنين تنازلياً (السنة الأحدث تظهر الأول)
    for year in sorted(payslip_data.keys(), reverse=True):
        
        # دالة مساعدة لترتيب الشهور بأي صيغة
        def month_sort_key(m):
            m_str = str(m).strip()
            # لو الشهر رقم (مثال: '1', '02', '12')
            if m_str.isdigit():
                return int(m_str)
            # لو الشهر مكتوب نص بالعربي
            months_ar = {
                "يناير": 1, "فبراير": 2, "مارس": 3, "ابريل": 4, "إبريل": 4, "أبريل": 4,
                "مايو": 5, "يونيو": 6, "يوليو": 7, "اغسطس": 8, "أغسطس": 8,
                "سبتمبر": 9, "اكتوبر": 10, "أكتوبر": 10, "نوفمبر": 11, "ديسمبر": 12
            }
            return months_ar.get(m_str, 99) # 99 عشان لو اسم غريب يظهر في الآخر

        # ترتيب الشهور جوه السنة تصاعدياً (من 1 لـ 12)
        sorted_payslip_data[year] = sorted(payslip_data[year], key=month_sort_key)

    # 2. التحقق من وجود عملية رفع جارية حالياً لتحديث الـ Spinner في الواجهة
    last_job = db.query(UploadJob).order_by(UploadJob.created_at.desc()).first()
    new_job_id = last_job.id if last_job and last_job.status == 'processing' else None
    
    db.close()
    return render_template('payslips_overview.html', payslip_data=sorted_payslip_data, new_job_id=new_job_id)

@admin_bp.route('/check_job_status/<int:job_id>')
@admin_required
def check_job_status(job_id):
    """دالة API يستخدمها JavaScript لتحديث حالة معالجة الملف تلقائياً"""
    db = get_db_session()
    job = db.query(UploadJob).get(job_id)
    if not job:
        db.close()
        return jsonify({"status": "not_found"}), 404
    
    response = {
        "status": job.status,
        "details": job.details or "جاري المعالجة..."
    }
    db.close()
    return jsonify(response)

@admin_bp.route('/upload', methods=['GET', 'POST'])
@admin_required
def upload_payslips():
    """رفع ومعالجة ملف رواتب جديد"""
    if request.method == 'POST':
        year = request.form.get('pay_year')
        month = request.form.get('pay_month')
        file = request.files.get('payslip_file')

        if not file or file.filename == '':
            flash('الرجاء اختيار ملف.', 'error')
            return redirect(request.url)

        if file and (file.filename.endswith('.xlsx') or file.filename.endswith('.csv')):
            filename = secure_filename(file.filename)
            file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], f"{year}_{month}_{filename}")
            file.save(file_path)

            db = get_db_session()
            new_job = UploadJob(filename=filename, year=int(year), month=month, status='processing')
            db.add(new_job)
            db.commit()
            
            # تشغيل المعالجة في الخلفية عبر Celery
            process_payslip_file.delay(new_job.id, file_path, int(year), month)
            
            flash('تم بدء معالجة الملف بنجاح. تابع الحالة في لوحة التحكم.', 'success')
            db.close()
            return redirect(url_for('admin.payslips_overview'))
        else:
            flash('صيغة الملف غير مدعومة. يرجى رفع ملف Excel أو CSV.', 'error')

    current_year = datetime.now().year
    return render_template('upload_payslips.html', current_year=current_year)

# --- قسم إدارة الموظفين ---

@admin_bp.route('/employees')
@admin_required
def employees():
    """عرض قائمة بجميع الموظفين المسجلين"""
    db = get_db_session()
    employees_list = db.query(Employee).all()
    db.close()
    return render_template('employees.html', employees=employees_list)

@admin_bp.route('/edit_employee/<int:employee_id>', methods=['GET', 'POST'])
@admin_required
def edit_employee(employee_id):
    """تعديل بيانات موظف (الاسم، الكود، كلمة المرور)"""
    db = get_db_session()
    employee = db.query(Employee).get(employee_id)
    
    if not employee:
        flash('الموظف غير موجود.', 'error')
        db.close()
        return redirect(url_for('admin.employees'))

    if request.method == 'POST':
        try:
            employee.name = request.form.get('name')
            employee.code = request.form.get('code')
            
            # تغيير كلمة المرور فقط إذا تم إدخال قيمة جديدة
            new_password = request.form.get('password')
            if new_password and new_password.strip() != "":
                employee.password_hash = generate_password_hash(new_password)
                employee.is_first_login = False 

            # حفظ اسم الموظف في متغير قبل قفل الداتا بيز (لحل مشكلة الخطأ 500)
            emp_name = employee.name
            
            db.commit()
            db.close()
            flash(f'تم تحديث بيانات الموظف {emp_name} بنجاح.', 'success')
            return redirect(url_for('admin.employees'))
            
        except Exception as e:
            db.rollback()
            db.close()
            flash('حدث خطأ أثناء التحديث (ربما يكون الكود مستخدم لموظف آخر).', 'error')
            return redirect(url_for('admin.employees'))

    db.close()
    return render_template('edit_employee.html', employee=employee)

@admin_bp.route('/reset_password/<int:employee_id>', methods=['POST'])
@admin_required
def reset_employee_password(employee_id):
    """إعادة تعيين كلمة مرور الموظف لتصبح رقمه القومي"""
    db = get_db_session()
    employee = db.query(Employee).get(employee_id)
    
    if not employee:
        flash('الموظف غير موجود.', 'error')
    elif not employee.national_id:
        flash('عذراً، هذا الموظف ليس لديه رقم قومي مسجل لإعادة التعيين إليه.', 'error')
    else:
        # حفظ الاسم قبل الإغلاق
        emp_name = employee.name
        employee.password_hash = generate_password_hash(employee.national_id)
        employee.is_first_login = True
        db.commit()
        flash(f'تم إعادة تعيين كلمة المرور للموظف {emp_name} بنجاح.', 'success')
    
    db.close()
    return redirect(url_for('admin.employees'))

@admin_bp.route('/delete_employee/<int:employee_id>', methods=['POST'])
@admin_required
def delete_employee(employee_id):
    """حذف موظف نهائياً من النظام"""
    db = get_db_session()
    employee = db.query(Employee).get(employee_id)
    if employee:
        db.delete(employee)
        db.commit()
        flash('تم حذف الموظف وكافة سجلاته بنجاح.', 'success')
    db.close()
    return redirect(url_for('admin.employees'))

# --- قسم استعراض تفاصيل الرواتب ---

@admin_bp.route('/payslip_details/<int:year>/<string:month>')
@admin_required
def payslip_details(year, month):
    """عرض قائمة بجميع الرواتب لشهر وسنة معينة"""
    db = get_db_session()
    payslips = db.query(Payslip).options(joinedload(Payslip.employee)).filter_by(year=year, month=month).all()
    
    total_net = sum(p.net_salary for p in payslips) if payslips else 0
    summary = {
        'year': year,
        'month': month,
        'total_employees': len(payslips),
        'total_net_salary': total_net
    }
    db.close()
    return render_template('payslip_details.html', payslips=payslips, summary=summary)

@admin_bp.route('/view_employee_payslip/<int:employee_id>/<int:year>/<string:month>')
@admin_required
def admin_view_employee_payslip(employee_id, year, month):
    """عرض شاشة 'مفردات مرتب' لموظف محدد كما يراها الموظف نفسه"""
    db = get_db_session()
    payslip = db.query(Payslip).options(joinedload(Payslip.employee)).filter_by(
        employee_id=employee_id, year=year, month=month
    ).first()
    
    if not payslip:
        flash('بيانات الراتب المطلوبة غير موجودة.', 'error')
        db.close()
        return redirect(url_for('admin.payslips_overview'))

    db.close()
    return render_template('my_payslip_detail.html', payslip=payslip)