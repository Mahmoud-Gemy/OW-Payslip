// static/js/upload_handler.js

document.addEventListener('DOMContentLoaded', function() {
    const uploadForm = document.getElementById('uploadForm');
    const submitBtn = document.getElementById('submitBtn');
    const loaderContainer = document.getElementById('loaderContainer');
    const fileInput = document.getElementById('payslip_file');

    if (uploadForm) {
        uploadForm.addEventListener('submit', function() {
            // التأكد من اختيار ملف
            if (fileInput.files.length > 0) {
                // إظهار علامة التحميل
                if(loaderContainer) loaderContainer.style.display = 'block';
                
                // تعطيل الزر مؤقتاً لتجنب الضغط المتكرر
                if(submitBtn) {
                    submitBtn.disabled = true;
                    const btnSpan = submitBtn.querySelector('span');
                    if(btnSpan) btnSpan.innerText = 'جاري إرسال الملف...';
                }

                // بما أن المعالجة تتم في الخلفية (Celery)، سنعيد تفعيل الواجهة بعد ثوانٍ 
                // ليتمكن المستخدم من رؤية رسائل النجاح/الفشل التي تظهر أعلى الصفحة
                setTimeout(function() {
                    if(submitBtn) {
                        submitBtn.disabled = false;
                        const btnSpan = submitBtn.querySelector('span');
                        if(btnSpan) btnSpan.innerText = 'بدء عملية الرفع والمعالجة';
                    }
                    if(loaderContainer) loaderContainer.style.display = 'none';
                }, 4000); // 4 ثوانٍ كافية لوصول رد السيرفر الأولي
            }
        });
    }
});