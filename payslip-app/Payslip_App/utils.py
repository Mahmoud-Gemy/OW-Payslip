# payslip_app/utils.py
from functools import wraps
from flask import session, redirect, url_for, flash

def login_required(f):
    """حارس أمان للتأكد إن المستخدم مسجل دخول"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'employee_id' not in session:
            flash('يرجى تسجيل الدخول أولاً.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """حارس أمان للتأكد إن المستخدم له صلاحية مدير"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # لازم يكون مسجل دخول الأول
        if 'employee_id' not in session:
            flash('يرجى تسجيل الدخول أولاً.', 'error')
            return redirect(url_for('auth.login'))
        # لازم يكون دوره مدير
        if session.get('role') != 'admin':
            flash('عفواً، هذه الصفحة مخصصة للمديرين فقط.', 'error')
            # لو مش مدير، نرجعه لصفحته
            return redirect(url_for('main.my_payslips')) 
        return f(*args, **kwargs)
    return decorated_function