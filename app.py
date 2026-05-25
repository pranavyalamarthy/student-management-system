"""
Flask web application for Academic Management System.

Run: python app.py
"""

import os
from functools import wraps

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from database import ADMIN_PASSWORD, ADMIN_USERNAME, test_connection
from services import (
    create_student,
    delete_student_record,
    get_dashboard_data,
    get_departments_list,
    get_reports_data,
    get_student,
    get_students_filtered,
    update_student_record,
)
from utils import SUBJECT_LABELS, SUBJECTS

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "academic-mgmt-secret-key-2025")


def login_required(view):
    """Decorator to protect routes that require admin login."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Please login to access the system.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


@app.route("/")
def index():
    """Redirect root to dashboard or login."""
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    """Admin login page."""
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["logged_in"] = True
            session["username"] = username
            flash("Login successful. Welcome!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    """Logout admin session."""
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    """Main dashboard with statistics cards."""
    data = get_dashboard_data()
    if data is None:
        flash("Could not load dashboard. Check database connection.", "danger")
        data = {
            "total_students": 0,
            "pass_percentage": 0,
            "avg_gpa": 0,
            "avg_percentage": 0,
            "topper": None,
            "department_stats": [],
            "recent_students": [],
        }
    return render_template("dashboard.html", data=data)


@app.route("/students")
@login_required
def students_list():
    """View all students with search, filter, sort, pagination."""
    search = request.args.get("search", "").strip()
    department = request.args.get("department", "").strip()
    semester = request.args.get("semester", "").strip()
    sort_by = request.args.get("sort", "percentage")
    page = request.args.get("page", 1, type=int)

    result = get_students_filtered(
        search=search,
        department=department,
        semester=semester,
        sort_by=sort_by,
        page=page,
        per_page=10,
    )

    return render_template(
        "students/list.html",
        students=result["students"],
        total=result["total"],
        pages=result["pages"],
        page=result["page"],
        search=search,
        department=department,
        semester=semester,
        sort_by=sort_by,
        departments=get_departments_list(),
    )


@app.route("/students/add", methods=["GET", "POST"])
@login_required
def add_student():
    """Add new student form."""
    if request.method == "POST":
        success, message = create_student(request.form)
        if success:
            flash(message, "success")
            return redirect(url_for("students_list"))
        flash(message, "danger")
        return render_template(
            "students/form.html",
            student=request.form,
            subjects=SUBJECTS,
            subject_labels=SUBJECT_LABELS,
            mode="add",
        )

    return render_template(
        "students/form.html",
        student={},
        subjects=SUBJECTS,
        subject_labels=SUBJECT_LABELS,
        mode="add",
    )


@app.route("/students/<student_id>")
@login_required
def student_detail(student_id):
    """Student details page."""
    student = get_student(student_id)
    if not student:
        flash("Student not found.", "danger")
        return redirect(url_for("students_list"))
    return render_template("students/detail.html", student=student, subject_labels=SUBJECT_LABELS)


@app.route("/students/<student_id>/edit", methods=["GET", "POST"])
@login_required
def edit_student(student_id):
    """Update student form."""
    student = get_student(student_id)
    if not student:
        flash("Student not found.", "danger")
        return redirect(url_for("students_list"))

    if request.method == "POST":
        success, message = update_student_record(student_id, request.form)
        if success:
            flash(message, "success")
            return redirect(url_for("student_detail", student_id=student_id))
        flash(message, "danger")
        merged = {**student, **request.form}
        return render_template(
            "students/form.html",
            student=merged,
            subjects=SUBJECTS,
            subject_labels=SUBJECT_LABELS,
            mode="edit",
        )

    return render_template(
        "students/form.html",
        student=student,
        subjects=SUBJECTS,
        subject_labels=SUBJECT_LABELS,
        mode="edit",
    )


@app.route("/students/<student_id>/delete", methods=["POST"])
@login_required
def delete_student(student_id):
    """Delete student record."""
    success, message = delete_student_record(student_id)
    flash(message, "success" if success else "danger")
    return redirect(url_for("students_list"))


@app.route("/students/<student_id>/report-card")
@login_required
def report_card(student_id):
    """Student report card page."""
    student = get_student(student_id)
    if not student:
        flash("Student not found.", "danger")
        return redirect(url_for("students_list"))
    return render_template(
        "report_card.html",
        student=student,
        subject_labels=SUBJECT_LABELS,
    )


@app.route("/reports")
@login_required
def reports():
    """Reports overview page."""
    data = get_reports_data()
    return render_template("reports.html", data=data)


if __name__ == "__main__":
    if not test_connection():
        print("Warning: Database connection failed. Check database.py and MySQL.")
    print("Starting Academic Management System at http://127.0.0.1:5000")
    app.run(debug=True, host="127.0.0.1", port=5000)
