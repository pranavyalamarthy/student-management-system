/**
 * Academic Management System - Frontend JavaScript
 */

document.addEventListener("DOMContentLoaded", function () {
    initSidebarToggle();
    initGpaPreview();
    initDeleteConfirm();
    autoDismissAlerts();
});

/** Toggle sidebar on mobile */
function initSidebarToggle() {
    const toggleBtn = document.getElementById("sidebarToggle");
    const sidebar = document.getElementById("sidebar");

    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener("click", function () {
            sidebar.classList.toggle("show");
        });
    }
}

/** Live GPA/grade preview on student form */
function initGpaPreview() {
    const form = document.getElementById("studentForm");
    if (!form) return;

    const subjects = [
        "mathematics",
        "physics",
        "chemistry",
        "english",
        "computer_science",
    ];

    function calculateGrade(percentage) {
        if (percentage >= 90) return "A+";
        if (percentage >= 80) return "A";
        if (percentage >= 70) return "B";
        if (percentage >= 60) return "C";
        return "Fail";
    }

    function updatePreview() {
        let total = 0;
        let valid = true;

        subjects.forEach(function (sub) {
            const input = form.querySelector('[name="' + sub + '"]');
            const val = parseFloat(input ? input.value : NaN);
            if (isNaN(val) || val < 0 || val > 100) {
                valid = false;
            } else {
                total += val;
            }
        });

        const previewGpa = document.getElementById("previewGpa");
        const previewGrade = document.getElementById("previewGrade");
        const previewPercentage = document.getElementById("previewPercentage");
        const previewTotal = document.getElementById("previewTotal");

        if (!valid) {
            if (previewGpa) previewGpa.textContent = "--";
            if (previewGrade) previewGrade.textContent = "--";
            if (previewPercentage) previewPercentage.textContent = "--";
            if (previewTotal) previewTotal.textContent = "--";
            return;
        }

        const avg = total / 5;
        const gpa = (avg / 10).toFixed(2);
        const grade = calculateGrade(avg);

        if (previewGpa) previewGpa.textContent = gpa;
        if (previewGrade) previewGrade.textContent = grade;
        if (previewPercentage) previewPercentage.textContent = avg.toFixed(2) + "%";
        if (previewTotal) previewTotal.textContent = total.toFixed(0);
    }

    subjects.forEach(function (sub) {
        const input = form.querySelector('[name="' + sub + '"]');
        if (input) {
            input.addEventListener("input", updatePreview);
        }
    });

    const attendanceInput = form.querySelector('[name="attendance_percentage"]');
    const previewAttendance = document.getElementById("previewAttendance");

    if (attendanceInput && previewAttendance) {
        attendanceInput.addEventListener("input", function () {
            const val = parseFloat(attendanceInput.value);
            if (isNaN(val)) {
                previewAttendance.textContent = "--";
                previewAttendance.className = "badge bg-secondary";
                return;
            }
            let status = "Critical";
            let cls = "badge-attendance-critical";
            if (val >= 85) {
                status = "Good";
                cls = "badge-attendance-good";
            } else if (val >= 75) {
                status = "Warning";
                cls = "badge-attendance-warning";
            }
            previewAttendance.textContent = status;
            previewAttendance.className = "badge " + cls;
        });
    }

    updatePreview();
}

/** Confirm before delete */
function initDeleteConfirm() {
    const deleteForms = document.querySelectorAll(".delete-form");
    deleteForms.forEach(function (form) {
        form.addEventListener("submit", function (e) {
            if (!confirm("Are you sure you want to delete this student?")) {
                e.preventDefault();
            }
        });
    });
}

/** Auto-dismiss flash alerts after 5 seconds */
function autoDismissAlerts() {
    const alerts = document.querySelectorAll(".alert-dismissible");
    alerts.forEach(function (alert) {
        setTimeout(function () {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) bsAlert.close();
        }, 5000);
    });
}

/** Client-side form validation */
function validateStudentForm() {
    const form = document.getElementById("studentForm");
    if (!form) return true;

    let valid = true;
    const required = form.querySelectorAll("[required]");

    required.forEach(function (field) {
        if (!field.value.trim()) {
            field.classList.add("is-invalid");
            valid = false;
        } else {
            field.classList.remove("is-invalid");
        }
    });

    return valid;
}
