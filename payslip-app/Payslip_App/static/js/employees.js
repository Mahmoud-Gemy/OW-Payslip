// static/js/employees.js

// دالة الفلترة
function filterTable() {
    const input = document.getElementById("searchInput");
    const filter = input.value.toLowerCase();
    const table = document.getElementById("employeesTable");
    const tr = table.getElementsByTagName("tr");

    for (let i = 1; i < tr.length; i++) { // Start from 1 to skip header row
        let rowVisible = false;
        const nameTd = tr[i].getElementsByTagName("td")[0];
        const idTd = tr[i].getElementsByTagName("td")[1];

        if (nameTd && idTd) {
            const nameText = nameTd.textContent || nameTd.innerText;
            const idText = idTd.textContent || idTd.innerText;
            if (nameText.toLowerCase().indexOf(filter) > -1 || idText.toLowerCase().indexOf(filter) > -1) {
                rowVisible = true;
            }
        }
        tr[i].style.display = rowVisible ? "" : "none";
    }
}

// وظيفة لتصدير البيانات إلى ملف Excel
function exportToExcel() {
    // employeeData is defined in the HTML template
    if (typeof employeeData === 'undefined' || !employeeData || employeeData.length === 0) {
        alert('لا يوجد بيانات لتصديرها.');
        return;
    }

    const dataForExport = employeeData.map(emp => ({
        'اسم الموظف': emp.EmployeeName,
        'كود الموظف': emp.EmployeeID,
        'الرقم القومي': emp.NationalID,
        'رقم الموبايل': emp.MobileNumber || '-',
        'الصلاحية': emp.Role
    }));

    const ws = XLSX.utils.json_to_sheet(dataForExport);

    // حساب وتطبيق العرض المناسب لكل عمود
    const headers = Object.keys(dataForExport[0]);
    const colWidths = headers.map(header => ({
        wch: Math.max(
            header.length,
            ...dataForExport.map(row => (row[header] ? String(row[header]).length : 0))
        ) + 2
    }));
    ws['!cols'] = colWidths;

    // تفعيل خاصية العرض من اليمين إلى اليسار
    ws['!view'] = { RTL: true };
    
    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, ws, 'بيانات الموظفين');
    XLSX.writeFile(wb, `بيانات_الموظفين_${new Date().toISOString().slice(0,10)}.xlsx`);
}

// ربط زر التصدير بالوظيفة الخاصة به
// We wrap it in DOMContentLoaded to ensure the element exists before we attach the listener
document.addEventListener('DOMContentLoaded', function() {
    const exportButton = document.getElementById('exportButton');
    if (exportButton) {
        exportButton.addEventListener('click', exportToExcel);
    }
});