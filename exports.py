"""
Export module for Academic Management System.

Exports student data, report cards, and topper lists to CSV files.
"""

import csv
from datetime import datetime

from mysql.connector import Error

from database import close_connection, get_connection
from operations import STUDENT_SELECT


CSV_HEADERS = [
    "student_id", "full_name", "department", "phone_number", "email",
    "semester", "section", "academic_year",
    "mathematics", "physics", "chemistry", "english", "computer_science",
    "total_marks", "average_marks", "percentage", "gpa", "grade",
    "attendance_percentage", "attendance_status",
]


REPORT_CARD_HEADERS = [
    "student_id", "full_name", "department", "semester", "section",
    "academic_year", "mathematics", "physics", "chemistry", "english",
    "computer_science", "total_marks", "average_marks", "percentage",
    "gpa", "grade", "attendance_percentage", "attendance_status", "result",
]


def _write_csv(filename, headers, rows):
    """Write rows to a CSV file with error handling."""
    try:
        with open(filename, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(headers)
            writer.writerows(rows)
        print(f"\nSuccess: Exported {len(rows)} record(s) to '{filename}'")
        return True
    except IOError as error:
        print(f"\n[File Error] Could not write CSV: {error}")
        return False


def export_full_student_data():
    """Export complete student academic data to CSV."""
    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        cursor.execute(f"{STUDENT_SELECT} ORDER BY student_id")
        rows = cursor.fetchall()

        if not rows:
            print("\nNo data to export.")
            return

        filename = f"students_full_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        _write_csv(filename, CSV_HEADERS, rows)

    except Error as error:
        print(f"\n[Database Error] Export failed: {error}")
    finally:
        close_connection(connection, cursor)


def export_report_cards_csv():
    """Export report card summary for all students to CSV."""
    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        cursor.execute(f"{STUDENT_SELECT} ORDER BY percentage DESC")
        rows = cursor.fetchall()

        if not rows:
            print("\nNo data to export.")
            return

        report_rows = []
        for row in rows:
            result = "PASS" if row[18] != "Fail" else "FAIL"
            report_rows.append((
                row[0], row[1], row[2], row[6], row[7], row[8],
                row[9], row[10], row[11], row[12], row[13],
                row[14], row[15], row[16], row[17], row[18],
                row[19], row[20], result,
            ))

        filename = f"report_cards_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        _write_csv(filename, REPORT_CARD_HEADERS, report_rows)

    except Error as error:
        print(f"\n[Database Error] Export failed: {error}")
    finally:
        close_connection(connection, cursor)


def export_topper_list_csv():
    """Export top 10 students and department toppers to CSV."""
    connection = get_connection()
    if not connection:
        return

    cursor = connection.cursor()
    try:
        cursor.execute(
            f"""
            SELECT student_id, full_name, department, percentage, gpa, grade,
                   'Overall Top 10' AS category
            FROM students ORDER BY percentage DESC LIMIT 10
            """
        )
        top_rows = list(cursor.fetchall())

        cursor.execute("SELECT DISTINCT department FROM students")
        departments = [d[0] for d in cursor.fetchall()]

        for dept in departments:
            cursor.execute(
                """
                SELECT student_id, full_name, department, percentage, gpa, grade,
                       CONCAT('Dept Topper: ', %s) AS category
                FROM students WHERE department = %s
                ORDER BY percentage DESC LIMIT 1
                """,
                (dept, dept),
            )
            dept_top = cursor.fetchone()
            if dept_top:
                top_rows.append(dept_top)

        if not top_rows:
            print("\nNo data to export.")
            return

        headers = [
            "student_id", "full_name", "department",
            "percentage", "gpa", "grade", "category",
        ]
        filename = f"topper_list_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        _write_csv(filename, headers, top_rows)

    except Error as error:
        print(f"\n[Database Error] Export failed: {error}")
    finally:
        close_connection(connection, cursor)
