from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import check_password_hash, generate_password_hash
from sqlalchemy.orm import sessionmaker
from ..models import Employee
from ..db import get_db_engine

# تعريف البلوبرينت
auth_bp = Blueprint('auth', __name__)

def get_db_session():
    engine = get_db_engine()
    Session = sessionmaker(bind=engine)
    return Session()

@auth_bp.route('/', methods=['GET'])
def index():
    return redirect(url_for('auth.login'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # منع الدخول لصفحة اللوجن لو اليوزر مسجل دخول فعلياً
    if 'employee_id' in session:
        if session.get('is_first_login'):
            return redirect(url_for('auth.change_password'))
        # أي حد مسجل دخول يروح للـ dashboard
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        code = request.form.get('code') or request.form.get('username')
        password = request.form.get('password')

        db = get_db_session()
        try:
            if code and str(code).strip().replace('.', '').isdigit():
                clean_code = str(int(float(code)))
            else:
                clean_code = str(code).strip() if code else ""

            employee = db.query(Employee).filter(
                (Employee.code == clean_code) | 
                (Employee.code == clean_code + ".0")
            ).first()

            if employee:
                if check_password_hash(employee.password_hash, password) or \
                   password == employee.password_hash: 
                    
                    session['employee_id'] = employee.id
                    session['role'] = employee.role
                    session['employee_name'] = employee.name
                    session['is_first_login'] = employee.is_first_login
                    
                    # لو أول دخول إجباري يغير الباسورد
                    if employee.is_first_login:
                        flash('يجب تغيير كلمة المرور الافتراضية قبل المتابعة.', 'info')
                        return redirect(url_for('auth.change_password'))
                    
                    # التعديل: الكل يروح للـ Dashboard بعد اللوجن الناجح
                    if employee.role == 'admin':
                        flash(f'أهلاً بك يا {employee.name}', 'success')
                    
                    return redirect(url_for('main.dashboard'))
            
            flash('كود الموظف أو كلمة المرور غير صحيحة.', 'error')
        except Exception as e:
            print(f"[ERROR] حدث خطأ أثناء تسجيل الدخول: {e}")
            flash('حدث خطأ في النظام، يرجى المحاولة لاحقاً.', 'error')
        finally:
            db.close()

    return render_template('login.html')

@auth_bp.route('/change_password', methods=['GET', 'POST'])
def change_password():
    if 'employee_id' not in session:
        return redirect(url_for('auth.login'))
        
    if request.method == 'POST':
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        if not new_password or new_password != confirm_password:
            flash('كلمات المرور غير متطابقة!', 'error')
            return redirect(url_for('auth.change_password'))
            
        db = get_db_session()
        try:
            employee = db.query(Employee).get(session['employee_id'])
            if employee:
                employee.password_hash = generate_password_hash(new_password)
                employee.is_first_login = False
                db.commit()
                
                session['is_first_login'] = False
                flash('تم تحديث كلمة المرور بنجاح. مرحباً بك في النظام.', 'success')
                
                # التعديل: بعد تغيير الباسورد، الكل يروح للـ Dashboard
                return redirect(url_for('main.dashboard')) 
                
        except Exception as e:
            db.rollback()
            flash('حدث خطأ أثناء حفظ البيانات.', 'error')
        finally:
            db.close()
            
    return render_template('change_password.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('تم تسجيل الخروج بنجاح.', 'success')
    return redirect(url_for('auth.login'))