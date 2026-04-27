# payslip_app/routes/main_routes.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash 
from sqlalchemy.orm import sessionmaker, joinedload  # أضفنا joinedload هنا لحل مشكلة الـ DetachedInstanceError

from ..db import get_db_engine
from ..models import Employee, Payslip
from ..utils import login_required

# تعريف الـ Blueprint الخاص بالموظفين
main_bp = Blueprint('main', __name__)

def get_db_session():
    engine = get_db_engine()
    Session = sessionmaker(bind=engine)
    return Session()

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """الصفحة الرئيسية للموظف"""
    return render_template('dashboard.html')

@main_bp.route('/my_payslips')
@login_required
def my_payslips():
    """صفحة تعرض السنوات والشهور المتاح لها رواتب للموظف"""
    db = get_db_session()
    employee_id = session.get('employee_id')
    
    # جلب جميع رواتب هذا الموظف وترتيبها من الأحدث للأقدم
    payslips = db.query(Payslip).filter_by(employee_id=employee_id).order_by(Payslip.year.desc(), Payslip.month).all()
    
    # تجميع البيانات حسب السنة لعرضها بشكل منظم
    payslip_data = {}
    for p in payslips:
        if p.year not in payslip_data:
            payslip_data[p.year] = []
        payslip_data[p.year].append(p.month)
        
    db.close()
    return render_template('my_payslips.html', payslip_data=payslip_data)

@main_bp.route('/my_payslips/<int:year>/<month>')
@login_required
def my_payslip_detail(year, month):
    """عرض تفاصيل راتب محدد للموظف (تم التعديل هنا)"""
    db = get_db_session()
    employee_id = session.get('employee_id')
    
    # استخدمنا joinedload لسحب بيانات الموظف مع الراتب فوراً قبل إغلاق الجلسة
    payslip = db.query(Payslip).options(joinedload(Payslip.employee)).filter_by(
        employee_id=employee_id, 
        year=year, 
        month=month
    ).first()
    
    if not payslip:
        flash('لم يتم العثور على بيانات هذا الراتب.', 'error')
        db.close()
        return redirect(url_for('main.my_payslips'))
        
    db.close() # الآن يمكن إغلاق الداتابيز بأمان لأن البيانات سُحبت بالكامل
    return render_template('my_payslip_detail.html', payslip=payslip)

@main_bp.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    """تغيير كلمة المرور الاختياري من القائمة الجانبية"""
    if request.method == 'POST':
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')

        if new_password != confirm_password:
            flash('كلمات المرور الجديدة غير متطابقة.', 'error')
            return redirect(url_for('main.change_password'))

        db = get_db_session()
        employee = db.query(Employee).get(session.get('employee_id'))

        # التحقق من كلمة المرور الحالية باستخدام الـ Hash
        if not check_password_hash(employee.password_hash, current_password):
            flash('كلمة المرور الحالية غير صحيحة.', 'error')
            db.close()
            return redirect(url_for('main.change_password'))

        # تحديث كلمة المرور وتشفيرها
        employee.password_hash = generate_password_hash(new_password)
        db.commit()
        db.close()

        flash('تم تغيير كلمة المرور بنجاح.', 'success')
        return redirect(url_for('main.dashboard'))

    return render_template('change_password.html')

@main_bp.route('/change_first_password', methods=['GET', 'POST'])
@login_required
def change_first_password():
    """تغيير كلمة المرور الإجباري عند أول دخول"""
    if request.method == 'POST':
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        if new_password != confirm_password:
            flash('كلمات المرور غير متطابقة.', 'error')
            return redirect(request.url)
            
        db = get_db_session()
        employee = db.query(Employee).get(session.get('employee_id'))
        
        employee.password_hash = generate_password_hash(new_password)
        employee.is_first_login = False 
        db.commit()
        
        session['is_first_login'] = False
        db.close()
        
        flash('تم تأمين حسابك بنجاح!', 'success')
        
        if session.get('role') == 'admin':
            return redirect(url_for('admin.payslips_overview'))
        else:
            return redirect(url_for('main.dashboard'))
            
    return render_template('change_first_password.html')

@main_bp.route('/complaints', methods=['GET', 'POST'])
@login_required
def complaints():
    """صفحة المقترحات والشكاوي"""
    return render_template('complaints.html')