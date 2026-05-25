"""
Utility module for Academic Management System.

Contains validation helpers, grade/GPA calculations,
attendance status logic, and terminal table formatting.
"""

import re

# ------------------------------------------------------------
# Academic constants
# ------------------------------------------------------------
SUBJECTS = [
    "mathematics",
    "physics",
    "chemistry",
    "english",
    "computer_science",
]

SUBJECT_LABELS = {
    "mathematics": "Mathematics",
    "physics": "Physics",
    "chemistry": "Chemistry",
    "english": "English",
    "computer_science": "Computer Science",
}

PASS_PERCENTAGE = 60
ATTENDANCE_GOOD = 85
ATTENDANCE_WARNING = 75

VALID_GRADES = ("A+", "A", "B", "C", "Fail")


def format_table(rows, headers):
    """Display data in a formatted ASCII terminal table."""
    if not rows:
        print("\nNo records found.")
        return

    str_rows = [[str(cell) for cell in row] for row in rows]
    col_widths = [len(header) for header in headers]

    for row in str_rows:
        for index, cell in enumerate(row):
            col_widths[index] = max(col_widths[index], len(cell))

    separator = "+" + "+".join("-" * (width + 2) for width in col_widths) + "+"
    header_line = "|" + "|".join(
        f" {headers[i].ljust(col_widths[i])} " for i in range(len(headers))
    ) + "|"

    print(separator)
    print(header_line)
    print(separator)

    for row in str_rows:
        line = "|" + "|".join(
            f" {row[i].ljust(col_widths[i])} " for i in range(len(row))
        ) + "|"
        print(line)

    print(separator)
    print(f"Total records: {len(rows)}")


def validate_email(email):
    """Validate email format."""
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(pattern, email) is not None


def validate_phone(phone):
    """Validate 10-digit phone number."""
    return phone.isdigit() and len(phone) == 10


def validate_mark(value, subject_name):
    """
    Validate subject mark (0 to 100).

    Returns:
        float or None
    """
    try:
        number = float(value)
        if 0 <= number <= 100:
            return round(number, 2)
        print(f"{subject_name} marks must be between 0 and 100.")
    except ValueError:
        print(f"{subject_name} marks must be a valid number.")
    return None


def validate_attendance(value):
    """Validate attendance percentage (0 to 100)."""
    try:
        number = float(value)
        if 0 <= number <= 100:
            return round(number, 2)
        print("Attendance must be between 0 and 100.")
    except ValueError:
        print("Attendance must be a valid number.")
    return None


def validate_semester(semester):
    """Validate semester number (1 to 8)."""
    try:
        number = int(semester)
        if 1 <= number <= 8:
            return number
        print("Semester must be between 1 and 8.")
    except ValueError:
        print("Semester must be a whole number.")
    return None


def calculate_grade(percentage):
    """
    Generate letter grade from percentage.

    A+ >= 90, A >= 80, B >= 70, C >= 60, Fail < 60
    """
    if percentage >= 90:
        return "A+"
    if percentage >= 80:
        return "A"
    if percentage >= 70:
        return "B"
    if percentage >= 60:
        return "C"
    return "Fail"


def calculate_gpa(percentage):
    """
    Calculate GPA on 10-point scale from percentage.

    CGPA uses same formula for single-semester records in this system.
    """
    return round(percentage / 10, 2)


def calculate_academic_stats(subject_marks):
    """
    Compute total, average, percentage, GPA, and grade from subject marks.

    Args:
        subject_marks: dict with keys from SUBJECTS and float values.

    Returns:
        dict with total_marks, average_marks, percentage, gpa, grade
    """
    total = sum(subject_marks[subject] for subject in SUBJECTS)
    average = round(total / len(SUBJECTS), 2)
    percentage = average
    grade = calculate_grade(percentage)
    gpa = calculate_gpa(percentage)

    return {
        "total_marks": round(total, 2),
        "average_marks": average,
        "percentage": percentage,
        "gpa": gpa,
        "grade": grade,
    }


def get_attendance_status(attendance_percentage):
    """
    Determine attendance status label.

    Good >= 85%, Warning 75-84%, Critical < 75%
    """
    if attendance_percentage >= ATTENDANCE_GOOD:
        return "Good"
    if attendance_percentage >= ATTENDANCE_WARNING:
        return "Warning"
    return "Critical"


def is_passing(grade):
    """Return True if student grade is not Fail."""
    return grade != "Fail"


def round_display(value, decimals=2):
    """Format numeric values for display."""
    return f"{float(value):.{decimals}f}"
