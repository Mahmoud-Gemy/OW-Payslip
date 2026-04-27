// static/js/protection.js

// Prevent right-click context menu
document.addEventListener('contextmenu', event => event.preventDefault());

// Attempt to block PrintScreen key
document.addEventListener('keyup', (e) => {
    if (e.key === 'PrintScreen') {
        // Hiding the body is a simple deterrent
        document.body.style.display = 'none';
        // Use a brief timeout to ensure the screen capture gets a blank page
        setTimeout(() => {
            alert('لقطات الشاشة غير مسموح بها في هذه الصفحة.');
            document.body.style.display = 'block';
        }, 100);
    }
});