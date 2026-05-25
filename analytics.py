"""
Analytics module for Academic Management System.

Dashboard statistics, performance analysis, attendance alerts,
and advanced search functionality.
"""

from mysql.connector import Error

from database import close_connection, get_connection
from operations import STUDENT_SELECT, row_to_summary, SUMMARY_COLUMNS
from utils import (
    ATTENDANCE_WARNING,
    PASS_PERCENTAGE,
    SUBJECTS,
    format_table,
)

SUBJECT_COLUMNS = {
    "mathematics": "Mathematics",
    "physics": "Physics",
    "chemistry": "Chemistry",
    "english": "English",
    "computer_science": "Computer Science",
}


def show_dashboard():
    """Display comprehensive dashboard statistics."""
    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM students")
        total = cursor.fetchone()[0]

        if total == 0:
            print("\nNo students in database.")
            return

        cursor.execute(
            f"SELECT COUNT(*) FROM students WHERE percentage >= {PASS_PERCENTAGE}"
        )
        passed = cursor.fetchone()[0]
        pass_pct = round((passed / total) * 100, 2)

        cursor.execute("SELECT AVG(percentage), AVG(gpa), AVG(attendance_percentage) FROM students")
        avg_row = cursor.fetchone()

        cursor.execute(
            f"""
            SELECT student_id, full_name, department, percentage, gpa, grade
            FROM students ORDER BY percentage DESC LIMIT 1
            """
        )
        topper = cursor.fetchone()

        cursor.execute(
            f"SELECT COUNT(*) FROM students WHERE attendance_percentage < {ATTENDANCE_WARNING}"
        )
        low_attendance = cursor.fetchone()[0]

        print("\n" + "=" * 55)
        print("           ACADEMIC DASHBOARD")
        print("=" * 55)
        print(f"  Total Students           : {total}")
        print(f"  Pass Percentage          : {pass_pct}% ({passed}/{total})")
        print(f"  Class Avg Performance    : {round(avg_row[0], 2)}%")
        print(f"  Class Average GPA        : {round(avg_row[1], 2)}")
        print(f"  Class Avg Attendance     : {round(avg_row[2], 2)}%")
        print(f"  Low Attendance Alerts    : {low_attendance} student(s)")
        print("-" * 55)
        if topper:
            print("  CLASS TOPPER")
            print(f"    ID         : {topper[0]}")
            print(f"    Name       : {topper[1]}")
            print(f"    Department : {topper[2]}")
            print(f"    Percentage : {topper[3]}%")
            print(f"    GPA        : {topper[4]}")
            print(f"    Grade      : {topper[5]}")
        print("=" * 55)

        cursor.execute(
            """
            SELECT department, COUNT(*), ROUND(AVG(percentage), 2)
            FROM students GROUP BY department ORDER BY AVG(percentage) DESC
            """
        )
        dept_rows = cursor.fetchall()
        print("\nDepartment Performance:")
        format_table(dept_rows, ["Department", "Students", "Avg %"])

    except Error as error:
        print(f"\n[Database Error] Dashboard failed: {error}")
    finally:
        close_connection(connection, cursor)


def show_top_three_students():
    """Display top 3 students by percentage."""
    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        cursor.execute(
            f"""
            {STUDENT_SELECT}
            ORDER BY percentage DESC LIMIT 3
            """
        )
        rows = [row_to_summary(r) for r in cursor.fetchall()]
        print("\n========== TOP 3 STUDENTS ==========")
        format_table(rows, SUMMARY_COLUMNS)
    except Error as error:
        print(f"\n[Database Error] {error}")
    finally:
        close_connection(connection, cursor)


def show_failed_students():
    """Display students with Fail grade (percentage < 60)."""
    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        cursor.execute(
            f"""
            {STUDENT_SELECT}
            WHERE grade = 'Fail'
            ORDER BY percentage ASC
            """
        )
        rows = [row_to_summary(r) for r in cursor.fetchall()]
        print("\n========== FAILED STUDENTS ==========")
        format_table(rows, SUMMARY_COLUMNS)
    except Error as error:
        print(f"\n[Database Error] {error}")
    finally:
        close_connection(connection, cursor)


def show_department_topper():
    """Display highest scoring student in a department."""
    department = input("\nEnter Department: ").strip()
    if not department:
        return

    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        cursor.execute(
            f"""
            {STUDENT_SELECT}
            WHERE department LIKE %s
            ORDER BY percentage DESC LIMIT 1
            """,
            (f"%{department}%",),
        )
        row = cursor.fetchone()
        print(f"\n========== DEPARTMENT TOPPER: {department} ==========")
        if row:
            from operations import display_student_detail
            display_student_detail(row)
        else:
            print("No students found in this department.")
    except Error as error:
        print(f"\n[Database Error] {error}")
    finally:
        close_connection(connection, cursor)


def show_subject_wise_highest():
    """Display highest mark in each subject across all students."""
    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        print("\n========== SUBJECT-WISE HIGHEST MARKS ==========")
        results = []

        for subject in SUBJECTS:
            cursor.execute(
                f"""
                SELECT full_name, department, {subject}
                FROM students
                WHERE {subject} = (SELECT MAX({subject}) FROM students)
                LIMIT 1
                """
            )
            row = cursor.fetchone()
            if row:
                results.append((
                    SUBJECT_COLUMNS[subject],
                    row[0],
                    row[1],
                    row[2],
                ))

        format_table(results, ["Subject", "Student", "Department", "Marks"])

    except Error as error:
        print(f"\n[Database Error] {error}")
    finally:
        close_connection(connection, cursor)


def show_attendance_warnings():
    """Display students with Warning or Critical attendance status."""
    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        cursor.execute(
            f"""
            SELECT student_id, full_name, department, semester,
                   attendance_percentage, attendance_status
            FROM students
            WHERE attendance_status IN ('Warning', 'Critical')
            ORDER BY attendance_percentage ASC
            """
        )
        rows = cursor.fetchall()
        print("\n========== ATTENDANCE WARNINGS ==========")
        print("(Students below 85% attendance)\n")
        format_table(
            rows,
            ["ID", "Name", "Department", "Sem", "Attendance %", "Status"],
        )

        critical = sum(1 for r in rows if r[5] == "Critical")
        warning = sum(1 for r in rows if r[5] == "Warning")
        print(f"\n  Critical (<75%): {critical} | Warning (75-84%): {warning}")

    except Error as error:
        print(f"\n[Database Error] {error}")
    finally:
        close_connection(connection, cursor)


def advanced_search():
    """Search students by name, department, semester, or grade."""
    print("\n--- Advanced Search ---")
    print("Leave fields blank to skip that filter.")

    name = input("Name (partial): ").strip()
    department = input("Department: ").strip()
    semester = input("Semester (1-8): ").strip()
    grade = input("Grade (A+, A, B, C, Fail): ").strip().upper()

    query = f"{STUDENT_SELECT} WHERE 1=1"
    params = []

    if name:
        query += " AND full_name LIKE %s"
        params.append(f"%{name}%")
    if department:
        query += " AND department LIKE %s"
        params.append(f"%{department}%")
    if semester:
        try:
            query += " AND semester = %s"
            params.append(int(semester))
        except ValueError:
            print("Invalid semester.")
            return
    if grade:
        grade_map = {"A+": "A+", "A": "A", "B": "B", "C": "C", "FAIL": "Fail"}
        grade_val = grade_map.get(grade, grade)
        query += " AND grade = %s"
        params.append(grade_val)

    if not params:
        print("Enter at least one search filter.")
        return

    query += " ORDER BY percentage DESC"

    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        cursor.execute(query, tuple(params))
        rows = [row_to_summary(r) for r in cursor.fetchall()]
        print("\n========== ADVANCED SEARCH RESULTS ==========")
        format_table(rows, SUMMARY_COLUMNS)
    except Error as error:
        print(f"\n[Database Error] {error}")
    finally:
        close_connection(connection, cursor)


def filter_by_department():
    """Filter and display students by department."""
    department = input("\nEnter Department: ").strip()
    if not department:
        return

    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        cursor.execute(
            f"""
            {STUDENT_SELECT}
            WHERE department LIKE %s
            ORDER BY percentage DESC
            """,
            (f"%{department}%",),
        )
        rows = [row_to_summary(r) for r in cursor.fetchall()]
        print(f"\n========== DEPARTMENT: {department} ==========")
        format_table(rows, SUMMARY_COLUMNS)
    except Error as error:
        print(f"\n[Database Error] {error}")
    finally:
        close_connection(connection, cursor)
