"""
Web service layer for Academic Management System.

Reuses database connection and academic calculation logic
for Flask routes. Returns dicts instead of terminal output.
"""

from math import ceil

from mysql.connector import Error

from database import close_connection, get_connection
from operations import INSERT_QUERY, STUDENT_SELECT, UPDATE_QUERY, student_id_exists
from utils import (
    PASS_PERCENTAGE,
    SUBJECTS,
    calculate_academic_stats,
    get_attendance_status,
    is_passing,
    validate_attendance,
    validate_email,
    validate_mark,
    validate_phone,
    validate_semester,
)


def row_to_dict(row):
    """Convert database row tuple to dictionary for templates."""
    if not row:
        return None
    return {
        "student_id": row[0],
        "full_name": row[1],
        "department": row[2],
        "phone_number": row[3],
        "email": row[4],
        "semester": row[5],
        "section": row[6],
        "academic_year": row[7],
        "mathematics": float(row[8]),
        "physics": float(row[9]),
        "chemistry": float(row[10]),
        "english": float(row[11]),
        "computer_science": float(row[12]),
        "total_marks": float(row[13]),
        "average_marks": float(row[14]),
        "percentage": float(row[15]),
        "gpa": float(row[16]),
        "grade": row[17],
        "attendance_percentage": float(row[18]),
        "attendance_status": row[19],
        "result_status": "PASS" if is_passing(row[17]) else "FAIL",
    }


def _insert_values(data):
    """Build INSERT tuple from student data dict."""
    return (
        data["student_id"], data["full_name"], data["department"],
        data["phone_number"], data["email"],
        data["semester"], data["section"], data["academic_year"],
        data["mathematics"], data["physics"], data["chemistry"],
        data["english"], data["computer_science"],
        data["total_marks"], data["average_marks"], data["percentage"],
        data["gpa"], data["grade"],
        data["attendance_percentage"], data["attendance_status"],
    )


def validate_student_form(form, existing_id=None):
    """
    Validate form data from Flask request.

    Returns:
        (data_dict, errors_list)
    """
    errors = []
    student_id = (form.get("student_id") or "").strip()

    if existing_id:
        student_id = existing_id
    elif not student_id:
        errors.append("Student ID is required.")

    full_name = (form.get("full_name") or "").strip()
    if len(full_name) < 2:
        errors.append("Full name must be at least 2 characters.")

    department = (form.get("department") or "").strip()
    if not department:
        errors.append("Department is required.")

    phone = (form.get("phone_number") or "").strip()
    if not validate_phone(phone):
        errors.append("Phone must be exactly 10 digits.")

    email = (form.get("email") or "").strip()
    if not validate_email(email):
        errors.append("Invalid email format.")

    semester = validate_semester_web(form.get("semester"))
    if semester is None:
        errors.append("Semester must be between 1 and 8.")

    section = (form.get("section") or "").strip().upper()
    if not section:
        errors.append("Section is required.")

    academic_year = (form.get("academic_year") or "").strip()
    if not academic_year:
        errors.append("Academic year is required.")

    subject_marks = {}
    for subject in SUBJECTS:
        mark = validate_mark_web(form.get(subject), subject.replace("_", " ").title())
        if mark is None:
            errors.append(f"Valid marks (0-100) required for {subject.replace('_', ' ').title()}.")
        else:
            subject_marks[subject] = mark

    attendance = validate_attendance_web(form.get("attendance_percentage"))
    if attendance is None:
        errors.append("Attendance must be between 0 and 100.")

    if errors:
        return None, errors

    stats = calculate_academic_stats(subject_marks)
    data = {
        "student_id": student_id,
        "full_name": full_name,
        "department": department,
        "phone_number": phone,
        "email": email,
        "semester": semester,
        "section": section,
        "academic_year": academic_year,
        "attendance_percentage": attendance,
        "attendance_status": get_attendance_status(attendance),
        **subject_marks,
        **stats,
    }
    return data, []


def validate_semester_web(value):
    """Validate semester without print."""
    try:
        number = int(value)
        if 1 <= number <= 8:
            return number
    except (TypeError, ValueError):
        pass
    return None


def validate_mark_web(value, _label):
    """Validate mark without print."""
    try:
        number = float(value)
        if 0 <= number <= 100:
            return round(number, 2)
    except (TypeError, ValueError):
        pass
    return None


def validate_attendance_web(value):
    """Validate attendance without print."""
    try:
        number = float(value)
        if 0 <= number <= 100:
            return round(number, 2)
    except (TypeError, ValueError):
        pass
    return None


def get_student(student_id):
    """Fetch single student as dict."""
    connection = get_connection()
    if not connection:
        return None
    cursor = connection.cursor()
    try:
        cursor.execute(f"{STUDENT_SELECT} WHERE student_id = %s", (student_id,))
        return row_to_dict(cursor.fetchone())
    finally:
        close_connection(connection, cursor)


def get_students_filtered(search="", department="", semester="", sort_by="percentage", page=1, per_page=10):
    """
    Fetch students with search, filters, sort, and pagination.

    Returns:
        dict with students, total, pages, page, filters
    """
    connection = get_connection()
    if not connection:
        return {"students": [], "total": 0, "pages": 0, "page": 1}

    cursor = connection.cursor(dictionary=False)
    try:
        query = f"{STUDENT_SELECT} WHERE 1=1"
        count_query = "SELECT COUNT(*) FROM students WHERE 1=1"
        params = []

        if search:
            clause = " AND (full_name LIKE %s OR student_id LIKE %s OR email LIKE %s)"
            query += clause
            count_query += clause
            term = f"%{search}%"
            params.extend([term, term, term])

        if department:
            clause = " AND department LIKE %s"
            query += clause
            count_query += clause
            params.append(f"%{department}%")

        if semester:
            try:
                sem = int(semester)
                clause = " AND semester = %s"
                query += clause
                count_query += clause
                params.append(sem)
            except ValueError:
                pass

        sort_map = {
            "percentage": "percentage DESC",
            "gpa": "gpa DESC",
            "name": "full_name ASC",
            "attendance": "attendance_percentage DESC",
            "id": "student_id ASC",
        }
        order = sort_map.get(sort_by, "percentage DESC")
        query += f" ORDER BY {order}"

        cursor.execute(count_query, tuple(params))
        total = cursor.fetchone()[0]
        pages = max(1, ceil(total / per_page)) if total else 1
        page = max(1, min(page, pages))
        offset = (page - 1) * per_page

        query += " LIMIT %s OFFSET %s"
        cursor.execute(query, tuple(params) + (per_page, offset))
        students = [row_to_dict(r) for r in cursor.fetchall()]

        return {
            "students": students,
            "total": total,
            "pages": pages,
            "page": page,
            "per_page": per_page,
        }
    except Error:
        return {"students": [], "total": 0, "pages": 0, "page": 1}
    finally:
        close_connection(connection, cursor)


def create_student(form):
    """Add student from web form. Returns (success, message)."""
    data, errors = validate_student_form(form)
    if errors:
        return False, "; ".join(errors)

    connection = get_connection()
    if not connection:
        return False, "Database connection failed."

    cursor = connection.cursor()
    try:
        if student_id_exists(cursor, data["student_id"]):
            return False, f"Student ID '{data['student_id']}' already exists."

        cursor.execute(INSERT_QUERY, _insert_values(data))
        connection.commit()
        return True, f"Student '{data['full_name']}' added successfully."
    except Error as error:
        connection.rollback()
        if error.errno == 1062:
            return False, "Email already registered."
        return False, str(error)
    finally:
        close_connection(connection, cursor)


def update_student_record(student_id, form):
    """Update student from web form."""
    data, errors = validate_student_form(form, existing_id=student_id)
    if errors:
        return False, "; ".join(errors)

    connection = get_connection()
    if not connection:
        return False, "Database connection failed."

    cursor = connection.cursor()
    try:
        if not student_id_exists(cursor, student_id):
            return False, "Student not found."

        values = (
            data["full_name"], data["department"], data["phone_number"],
            data["email"], data["semester"], data["section"],
            data["academic_year"],
            data["mathematics"], data["physics"], data["chemistry"],
            data["english"], data["computer_science"],
            data["total_marks"], data["average_marks"], data["percentage"],
            data["gpa"], data["grade"],
            data["attendance_percentage"], data["attendance_status"],
            student_id,
        )
        cursor.execute(UPDATE_QUERY, values)
        connection.commit()
        return True, f"Student '{student_id}' updated successfully."
    except Error as error:
        connection.rollback()
        if error.errno == 1062:
            return False, "Email already used by another student."
        return False, str(error)
    finally:
        close_connection(connection, cursor)


def delete_student_record(student_id):
    """Delete student by ID."""
    connection = get_connection()
    if not connection:
        return False, "Database connection failed."

    cursor = connection.cursor()
    try:
        cursor.execute(
            "SELECT full_name FROM students WHERE student_id = %s",
            (student_id,),
        )
        result = cursor.fetchone()
        if not result:
            return False, "Student not found."

        cursor.execute("DELETE FROM students WHERE student_id = %s", (student_id,))
        connection.commit()
        return True, f"Student '{result[0]}' deleted successfully."
    except Error as error:
        connection.rollback()
        return False, str(error)
    finally:
        close_connection(connection, cursor)


def get_dashboard_data():
    """Fetch all statistics for dashboard page."""
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM students")
        total = cursor.fetchone()[0]

        if total == 0:
            return {
                "total_students": 0,
                "pass_percentage": 0,
                "avg_gpa": 0,
                "avg_percentage": 0,
                "topper": None,
                "department_stats": [],
                "recent_students": [],
            }

        cursor.execute(
            f"SELECT COUNT(*) FROM students WHERE percentage >= {PASS_PERCENTAGE}"
        )
        passed = cursor.fetchone()[0]
        pass_pct = round((passed / total) * 100, 2)

        cursor.execute("SELECT AVG(gpa), AVG(percentage) FROM students")
        avgs = cursor.fetchone()

        cursor.execute(
            f"""
            {STUDENT_SELECT}
            ORDER BY percentage DESC LIMIT 1
            """
        )
        topper = row_to_dict(cursor.fetchone())

        cursor.execute(
            """
            SELECT department, COUNT(*) AS cnt,
                   ROUND(AVG(percentage), 2) AS avg_pct,
                   ROUND(AVG(gpa), 2) AS avg_gpa
            FROM students GROUP BY department ORDER BY avg_pct DESC
            """
        )
        dept_stats = [
            {"department": r[0], "count": r[1], "avg_percentage": r[2], "avg_gpa": r[3]}
            for r in cursor.fetchall()
        ]

        cursor.execute(f"{STUDENT_SELECT} ORDER BY percentage DESC LIMIT 5")
        recent = [row_to_dict(r) for r in cursor.fetchall()]

        return {
            "total_students": total,
            "pass_percentage": pass_pct,
            "passed_count": passed,
            "avg_gpa": round(float(avgs[0]), 2),
            "avg_percentage": round(float(avgs[1]), 2),
            "topper": topper,
            "department_stats": dept_stats,
            "recent_students": recent,
        }
    except Error:
        return None
    finally:
        close_connection(connection, cursor)


def get_reports_data():
    """Fetch data for reports overview page."""
    connection = get_connection()
    if not connection:
        return {"top_students": [], "failed": [], "departments": []}

    cursor = connection.cursor()
    try:
        cursor.execute(f"{STUDENT_SELECT} ORDER BY percentage DESC LIMIT 5")
        top_students = [row_to_dict(r) for r in cursor.fetchall()]

        cursor.execute(
            f"{STUDENT_SELECT} WHERE grade = 'Fail' ORDER BY percentage ASC"
        )
        failed = [row_to_dict(r) for r in cursor.fetchall()]

        cursor.execute("SELECT DISTINCT department FROM students ORDER BY department")
        departments = [r[0] for r in cursor.fetchall()]

        return {
            "top_students": top_students,
            "failed": failed,
            "departments": departments,
        }
    finally:
        close_connection(connection, cursor)


def get_departments_list():
    """Return unique departments for filter dropdowns."""
    connection = get_connection()
    if not connection:
        return []
    cursor = connection.cursor()
    try:
        cursor.execute("SELECT DISTINCT department FROM students ORDER BY department")
        return [r[0] for r in cursor.fetchall()]
    finally:
        close_connection(connection, cursor)
