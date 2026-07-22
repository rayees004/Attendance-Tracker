document.addEventListener('DOMContentLoaded', function () {
    const dataEl = document.getElementById('students-data');
    if (!dataEl) return; // not on the mark-attendance page

    let students = JSON.parse(dataEl.textContent);
    const tbody = document.getElementById('attendance-body');
    const dateInput = document.getElementById('attendance-date');
    const saveBtn = document.getElementById('save-attendance-btn');
    const saveStatus = document.getElementById('save-status');

    function getCookie(name) {
        const value = `; ${document.cookie}`;
        const parts = value.split(`; ${name}=`);
        if (parts.length === 2) return parts.pop().split(';').shift();
        return null;
    }

    function renderRows() {
        tbody.innerHTML = '';
        students.forEach(function (s) {
            const tr = document.createElement('tr');
            tr.dataset.studentId = s.id;

            const statusLabels = { P: 'Present', A: 'Absent', L: 'Late' };
            let buttonsHtml = '';
            ['P', 'A', 'L'].forEach(function (code) {
                const activeClass = s.status === code ? `active-${code}` : '';
                buttonsHtml += `<button type="button" class="status-btn ${activeClass}" data-status="${code}">${statusLabels[code]}</button>`;
            });

            tr.innerHTML = `
                <td>${s.roll_number}</td>
                <td>${s.name}</td>
                <td><div class="status-toggle">${buttonsHtml}</div></td>
            `;
            tbody.appendChild(tr);
        });
    }

    tbody.addEventListener('click', function (e) {
        const btn = e.target.closest('.status-btn');
        if (!btn) return;
        const row = btn.closest('tr');
        const studentId = parseInt(row.dataset.studentId, 10);
        const newStatus = btn.dataset.status;

        students = students.map(function (s) {
            if (s.id === studentId) s.status = newStatus;
            return s;
        });

        row.querySelectorAll('.status-btn').forEach(function (b) {
            b.classList.remove('active-P', 'active-A', 'active-L');
        });
        btn.classList.add(`active-${newStatus}`);
        saveStatus.textContent = 'Unsaved changes';
    });

    document.getElementById('mark-all-present').addEventListener('click', function () {
        students = students.map(function (s) { s.status = 'P'; return s; });
        renderRows();
        saveStatus.textContent = 'Unsaved changes';
    });

    document.getElementById('mark-all-absent').addEventListener('click', function () {
        students = students.map(function (s) { s.status = 'A'; return s; });
        renderRows();
        saveStatus.textContent = 'Unsaved changes';
    });

    dateInput.addEventListener('change', function () {
        const url = new URL(window.location.href);
        url.searchParams.set('date', dateInput.value);
        window.location.href = url.toString();
    });

    saveBtn.addEventListener('click', function () {
        saveStatus.textContent = 'Saving...';
        const records = students.map(function (s) {
            return { student_id: s.id, status: s.status };
        });

        fetch(window.SAVE_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
            },
            body: JSON.stringify({ date: dateInput.value, records: records }),
        })
            .then(function (res) { return res.json(); })
            .then(function (data) {
                if (data.ok) {
                    saveStatus.textContent = `Saved ${data.saved} record(s) for ${data.date}`;
                } else {
                    saveStatus.textContent = 'Error saving attendance';
                }
            })
            .catch(function () {
                saveStatus.textContent = 'Network error while saving';
            });
    });

    renderRows();
});
