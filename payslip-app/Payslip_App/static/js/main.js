/* ==========================================================================
   الكود الأصلي الخاص بالقائمة الجانبية (Sidebar)
   ========================================================================== */

/**
 * Toggles the visibility of the sidebar and the overlay.
 * Adds the 'open' class to the sidebar and 'show' class to the overlay.
 */
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('overlay');
    
    if (sidebar && overlay) {
        sidebar.classList.toggle('open');
        overlay.classList.toggle('show');
    }
}


/* ==========================================================================
   الكود الجديد الخاص بتبديل الثيم (Theme Toggle)
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
    const themeToggleButton = document.getElementById('theme-toggle');
    // نتأكد أن الزر موجود قبل إضافة أي شيء لتجنب الأخطاء في الصفحات التي لا تحتويه
    if (themeToggleButton) {
        const themeIcon = themeToggleButton.querySelector('i');
        const currentTheme = localStorage.getItem('theme') || 'light';

        // تطبيق الثيم المحفوظ عند تحميل الصفحة
        document.documentElement.setAttribute('data-theme', currentTheme);
        if (currentTheme === 'dark') {
            themeIcon.classList.remove('fa-moon');
            themeIcon.classList.add('fa-sun');
        }

        themeToggleButton.addEventListener('click', () => {
            // Get the current theme from the attribute
            let newTheme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
            
            // Set the new theme
            document.documentElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);

            // Change the icon
            if (newTheme === 'dark') {
                themeIcon.classList.remove('fa-moon');
                themeIcon.classList.add('fa-sun');
            } else {
                themeIcon.classList.remove('fa-sun');
                themeIcon.classList.add('fa-moon');
            }
        });
    }
});