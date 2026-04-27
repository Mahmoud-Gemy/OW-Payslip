// static/js/table_filter.js

function filterTable(inputId, tableId) {
    const input = document.getElementById(inputId);
    const filter = input.value.toLowerCase();
    const table = document.getElementById(tableId);
    const trs = table.getElementsByTagName("tr");

    for (let i = 1; i < trs.length; i++) { // Start from 1 to skip header row
        let rowVisible = false;
        // Search in all cells of the row
        const tds = trs[i].getElementsByTagName("td");
        for (let j = 0; j < tds.length; j++) {
            const td = tds[j];
            if (td) {
                const textValue = td.textContent || td.innerText;
                if (textValue.toLowerCase().indexOf(filter) > -1) {
                    rowVisible = true;
                    break; // Found a match, no need to check other cells
                }
            }
        }
        
        trs[i].style.display = rowVisible ? "" : "none";
    }
}