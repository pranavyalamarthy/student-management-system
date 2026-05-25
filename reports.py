"""
Reports module for Academic Management System.

Generates student report cards, department reports, and topper reports.
"""

from mysql.connector import Error

from database import close_connection, get_connection
from operations import STUDENT_SELECT, display_student_detail
from utils import format_table, is_passing


def generate_report_card():
    """Generate and display a detailed student report card."""
    student_id = input("\nEnter Student ID for Report Card: ").strip()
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
        if not row:
            print(f"No student found with ID: {student_id}")
            return

        result_status = "PASS" if is_passing(row[18]) else "FAIL"

        print("\n" + "#" * 55)
        print("#" + " " * 15 + "STUDENT REPORT CARD" + " " * 17 + "#")
        print("#" * 55)
        display_student_detail(row)
        print(f"\n  FINAL RESULT: {result_status}")
        print("#" * 55)

    except Error as error:
        print(f"\n[Database Error] {error}")
    finally:
        close_connection(connection, cursor)


def generate_department_report():
    """Generate performance report for a department."""
    department = input("\nEnter Department for Report: ").strip()
    if not department:
        return

    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        cursor.execute(
            f"""
            SELECT student_id, full_name, semester, section,
                   percentage, gpa, grade, attendance_status
            FROM students
            WHERE department LIKE %s
            ORDER BY percentage DESC
            """,
            (f"%{department}%",),
        )
        rows = cursor.fetchall()

        if not rows:
            print(f"No students in department: {department}")
            return

        cursor.execute(
            """
            SELECT COUNT(*), ROUND(AVG(percentage),2), ROUND(AVG(gpa),2),
                   SUM(CASE WHEN grade='Fail' THEN 1 ELSE 0 END)
            FROM students WHERE department LIKE %s
            """,
            (f"%{department}%",),
        )
        stats = cursor.fetchone()
        passed = stats[0] - stats[3]
        pass_rate = round((passed / stats[0]) * 100, 2) if stats[0] else 0

        print("\n" + "=" * 55)
        print(f"     DEPARTMENT REPORT: {department}")
        print("=" * 55)
        print(f"  Total Students    : {stats[0]}")
        print(f"  Average Percentage: {stats[1]}%")
        print(f"  Average GPA       : {stats[2]}")
        print(f"  Pass Rate         : {pass_rate}%")
        print(f"  Failed Students   : {stats[3]}")
        print("-" * 55)

        format_table(
            rows,
            ["ID", "Name", "Sem", "Sec", "Percentage", "GPA", "Grade", "Attendance"],
        )

    except Error as error:
        print(f"\n[Database Error] {error}")
    finally:
        close_connection(connection, cursor)


def generate_topper_report():
    """Generate overall and department-wise topper report."""
    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        print("\n" + "=" * 55)
        print("           TOPPER REPORT")
        print("=" * 55)

        cursor.execute(
            f"""
            {STUDENT_SELECT}
            ORDER BY percentage DESC LIMIT 1
            """
        )
        overall = cursor.fetchone()
        if overall:
            print("\n  OVERALL COLLEGE TOPPER")
            print(f"    {overall[1]} ({overall[0]}) - {overall[2]}")
            print(f"    Percentage: {overall[16]}% | GPA: {overall[17]} | Grade: {overall[18]}")

        cursor.execute(
            """
            SELECT department FROM students GROUP BY department
            """
        )
        departments = [row[0] for row in cursor.fetchall()]

        print("\n  DEPARTMENT-WISE TOPPERS")
        print("-" * 55)

        topper_rows = []
        for dept in departments:
            cursor.execute(
                f"""
                SELECT full_name, department, percentage, gpa, grade
                FROM students WHERE department = %s
                ORDER BY percentage DESC LIMIT 1
                """,
                (dept,),
            )
            top = cursor.fetchone()
            if top:
                topper_rows.append(top)

        format_table(
            topper_rows,
            ["Name", "Department", "Percentage", "GPA", "Grade"],
        )
        print("=" * 55)

    except Error as error:
        print(f"\n[Database Error] {error}")
    finally:
        close_connection(connection, cursor)
