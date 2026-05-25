"""
CRUD operations for Academic Management System.

Handles student add, view, update, delete, and detail display.
"""

from mysql.connector import Error

from database import close_connection, get_connection
from utils import (
    SUBJECT_LABELS,
    SUBJECTS,
    calculate_academic_stats,
    format_table,
    get_attendance_status,
    validate_attendance,
    validate_email,
    validate_mark,
    validate_phone,
    validate_semester,
)

# Summary columns for list views
SUMMARY_COLUMNS = [
    "ID", "Name", "Department", "Sem", "Section",
    "Year", "Percentage", "GPA", "Grade", "Attendance", "Status",
]

STUDENT_SELECT = """
    SELECT student_id, full_name, department, phone_number, email,
           semester, section, academic_year,
           mathematics, physics, chemistry, english, computer_science,
           total_marks, average_marks, percentage, gpa, grade,
           attendance_percentage, attendance_status
    FROM students
"""


def student_id_exists(cursor, student_id):
    """Check if student ID already exists."""
    cursor.execute(
        "SELECT student_id FROM students WHERE student_id = %s",
        (student_id,),
    )
    return cursor.fetchone() is not None


def get_subject_marks_input():
    """Collect and validate marks for all five subjects."""
    print("\n--- Subject Marks (0-100 each) ---")
    marks = {}
    for subject in SUBJECTS:
        label = SUBJECT_LABELS[subject]
        value = input(f"{label}: ").strip()
        mark = validate_mark(value, label)
        if mark is None:
            return None
        marks[subject] = mark
    return marks


def get_student_input(existing_id=None):
    """
    Collect full student record from user input.

    Returns:
        dict or None
    """
    print("\n--- Student Information ---")

    if existing_id:
        student_id = existing_id
        print(f"Student ID: {student_id}")
    else:
        student_id = input("Student ID: ").strip()
        if not student_id:
            print("Student ID cannot be empty.")
            return None

    full_name = input("Full Name: ").strip()
    if len(full_name) < 2:
        print("Full name must be at least 2 characters.")
        return None

    department = input("Department: ").strip()
    if not department:
        print("Department cannot be empty.")
        return None

    phone = input("Phone Number (10 digits): ").strip()
    if not validate_phone(phone):
        print("Invalid phone number.")
        return None

    email = input("Email: ").strip()
    if not validate_email(email):
        print("Invalid email format.")
        return None

    semester = validate_semester(input("Semester (1-8): ").strip())
    if semester is None:
        return None

    section = input("Section (e.g. A, B, C): ").strip().upper()
    if not section:
        print("Section cannot be empty.")
        return None

    academic_year = input("Academic Year (e.g. 2024-2025): ").strip()
    if not academic_year:
        print("Academic year cannot be empty.")
        return None

    subject_marks = get_subject_marks_input()
    if not subject_marks:
        return None

    attendance = validate_attendance(
        input("Attendance Percentage (0-100): ").strip()
    )
    if attendance is None:
        return None

    stats = calculate_academic_stats(subject_marks)

    return {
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


def row_to_summary(row):
    """Convert full DB row to summary display tuple."""
    return (
        row[0], row[1], row[2], row[5], row[6], row[7],
        row[15], row[16], row[17], row[18], row[19],
    )


def display_student_detail(row):
    """Print detailed student academic profile."""
    if not row:
        print("Student not found.")
        return

    print("\n" + "=" * 55)
    print("           STUDENT ACADEMIC PROFILE")
    print("=" * 55)
    print(f"  Student ID      : {row[0]}")
    print(f"  Full Name       : {row[1]}")
    print(f"  Department      : {row[2]}")
    print(f"  Phone           : {row[3]}")
    print(f"  Email           : {row[4]}")
    print(f"  Semester        : {row[5]}")
    print(f"  Section         : {row[6]}")
    print(f"  Academic Year   : {row[7]}")
    print("-" * 55)
    print("  SUBJECT MARKS")
    print(f"    Mathematics      : {row[8]}")
    print(f"    Physics            : {row[9]}")
    print(f"    Chemistry          : {row[10]}")
    print(f"    English            : {row[11]}")
    print(f"    Computer Science   : {row[12]}")
    print("-" * 55)
    print("  ACADEMIC RESULTS (Auto-calculated)")
    print(f"    Total Marks        : {row[13]}")
    print(f"    Average Marks      : {row[14]}")
    print(f"    Percentage         : {row[15]}%")
    print(f"    GPA / CGPA         : {row[16]}")
    print(f"    Grade              : {row[17]}")
    print("-" * 55)
    print("  ATTENDANCE")
    print(f"    Percentage         : {row[18]}%")
    print(f"    Status             : {row[19]}")
    print("=" * 55)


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


INSERT_QUERY = """
    INSERT INTO students (
        student_id, full_name, department, phone_number, email,
        semester, section, academic_year,
        mathematics, physics, chemistry, english, computer_science,
        total_marks, average_marks, percentage, gpa, grade,
        attendance_percentage, attendance_status
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
              %s, %s, %s, %s, %s, %s, %s)
"""


UPDATE_QUERY = """
    UPDATE students SET
        full_name=%s, department=%s, phone_number=%s, email=%s,
        semester=%s, section=%s, academic_year=%s,
        mathematics=%s, physics=%s, chemistry=%s, english=%s, computer_science=%s,
        total_marks=%s, average_marks=%s, percentage=%s, gpa=%s, grade=%s,
        attendance_percentage=%s, attendance_status=%s
    WHERE student_id=%s
"""


def add_student():
    """Add a new student with subject marks and auto-calculated results."""
    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        data = get_student_input()
        if not data:
            return

        if student_id_exists(cursor, data["student_id"]):
            print(f"\nError: Student ID '{data['student_id']}' already exists.")
            return

        cursor.execute(INSERT_QUERY, _insert_values(data))
        connection.commit()
        print(f"\nSuccess: Student '{data['full_name']}' added.")
        print(f"  Grade: {data['grade']} | GPA: {data['gpa']} | "
              f"Percentage: {data['percentage']}%")

    except Error as error:
        connection.rollback()
        if error.errno == 1062:
            print("\nError: Email already registered.")
        else:
            print(f"\n[Database Error] Add failed: {error}")
    finally:
        close_connection(connection, cursor)


def view_all_students():
    """Display summary of all students."""
    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        cursor.execute(
            f"{STUDENT_SELECT} ORDER BY percentage DESC"
        )
        rows = [row_to_summary(r) for r in cursor.fetchall()]
        print("\n========== ALL STUDENTS (Academic Summary) ==========")
        format_table(rows, SUMMARY_COLUMNS)
    except Error as error:
        print(f"\n[Database Error] {error}")
    finally:
        close_connection(connection, cursor)


def view_student_details():
    """View full academic profile by student ID."""
    student_id = input("\nEnter Student ID: ").strip()
    if not student_id:
        return

    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        cursor.execute(
            f"{STUDENT_SELECT} WHERE student_id = %s",
            (student_id,),
        )
        display_student_detail(cursor.fetchone())
    except Error as error:
        print(f"\n[Database Error] {error}")
    finally:
        close_connection(connection, cursor)


def search_student_by_id():
    """Search student by ID and show summary."""
    student_id = input("\nEnter Student ID: ").strip()
    if not student_id:
        return

    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        cursor.execute(
            f"{STUDENT_SELECT} WHERE student_id = %s",
            (student_id,),
        )
        row = cursor.fetchone()
        print("\n========== SEARCH RESULT ==========")
        if row:
            display_student_detail(row)
        else:
            print(f"No student found with ID: {student_id}")
    except Error as error:
        print(f"\n[Database Error] {error}")
    finally:
        close_connection(connection, cursor)


def update_student():
    """Update student record; recalculates grades and GPA automatically."""
    student_id = input("\nEnter Student ID to update: ").strip()
    if not student_id:
        return

    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        if not student_id_exists(cursor, student_id):
            print(f"No student found with ID: {student_id}")
            return

        print("\nRe-enter all fields (required for accurate recalculation).")
        data = get_student_input(existing_id=student_id)
        if not data:
            return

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
        print(f"\nSuccess: Student '{student_id}' updated.")
        print(f"  New Grade: {data['grade']} | GPA: {data['gpa']}")

    except Error as error:
        connection.rollback()
        if error.errno == 1062:
            print("\nError: Email already used by another student.")
        else:
            print(f"\n[Database Error] Update failed: {error}")
    finally:
        close_connection(connection, cursor)


def delete_student():
    """Delete student after confirmation."""
    student_id = input("\nEnter Student ID to delete: ").strip()
    if not student_id:
        return

    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        cursor.execute(
            "SELECT full_name, grade FROM students WHERE student_id = %s",
            (student_id,),
        )
        result = cursor.fetchone()
        if not result:
            print(f"No student found with ID: {student_id}")
            return

        confirm = input(
            f"Delete '{result[0]}' (Grade: {result[1]})? (yes/no): "
        ).strip().lower()
        if confirm != "yes":
            print("Deletion cancelled.")
            return

        cursor.execute(
            "DELETE FROM students WHERE student_id = %s",
            (student_id,),
        )
        connection.commit()
        print(f"\nSuccess: Student '{student_id}' deleted.")

    except Error as error:
        connection.rollback()
        print(f"\n[Database Error] Delete failed: {error}")
    finally:
        close_connection(connection, cursor)


def fetch_student_by_id(student_id):
    """
    Fetch student row by ID (used by reports module).

    Returns:
        tuple or None
    """
    connection = get_connection()
    if not connection:
        return None

    cursor = connection.cursor()
    try:
        cursor.execute(
            f"{STUDENT_SELECT} WHERE student_id = %s",
            (student_id,),
        )
        return cursor.fetchone()
    except Error:
        return None
    finally:
        close_connection(connection, cursor)


def fetch_all_students():
    """Fetch all student records (used by reports/exports)."""
    connection = get_connection()
    if not connection:
        return []

    cursor = connection.cursor()
    try:
        cursor.execute(f"{STUDENT_SELECT} ORDER BY student_id")
        return cursor.fetchall()
    except Error:
        return []
    finally:
        close_connection(connection, cursor)
