"""
Seed script: populate MySQL with 50-70 realistic sample students.

Usage:
    python seed_data.py              # Insert 60 students (default)
    python seed_data.py --count 65   # Custom count
    python seed_data.py --sql-only     # Generate sample_data.sql only
    python seed_data.py --keep         # Append without clearing existing data

Run after schema.sql has created the database and table.
"""

import argparse
import random
from datetime import datetime

from database import close_connection, get_connection
from operations import INSERT_QUERY
from utils import calculate_academic_stats, get_attendance_status

# ------------------------------------------------------------
# Configuration
# ------------------------------------------------------------
DEFAULT_COUNT = 60
ACADEMIC_YEAR = "2024-2025"
SECTIONS = ["A", "B", "C", "D"]

DEPARTMENTS = {
    "CSE": "Computer Science Engineering",
    "ECE": "Electronics & Communication",
    "EEE": "Electrical & Electronics",
    "MECH": "Mechanical Engineering",
    "CIVIL": "Civil Engineering",
    "IT": "Information Technology",
}

# Indian first and last names for realistic data
FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
    "Krishna", "Ishaan", "Shaurya", "Atharv", "Advik", "Pranav", "Advaith",
    "Dhruv", "Kabir", "Ritvik", "Aarush", "Kian", "Rohan", "Yash", "Dev",
    "Priya", "Ananya", "Diya", "Saanvi", "Aadhya", "Kiara", "Myra", "Sara",
    "Ira", "Avni", "Anika", "Navya", "Trisha", "Sneha", "Pooja", "Neha",
    "Kavya", "Riya", "Meera", "Tanvi", "Ishita", "Nisha", "Lakshmi", "Divya",
    "Karthik", "Rahul", "Suresh", "Vikram", "Manoj", "Deepak", "Naveen",
    "Harish", "Ganesh", "Ramesh", "Srinivas", "Prakash", "Anil", "Rajesh",
]

LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Kumar", "Singh", "Reddy", "Nair", "Iyer",
    "Gupta", "Mehta", "Joshi", "Rao", "Desai", "Kapoor", "Malhotra", "Agarwal",
    "Chopra", "Bhat", "Kulkarni", "Menon", "Pillai", "Saxena", "Mishra", "Pandey",
    "Shah", "Banerjee", "Chatterjee", "Mukherjee", "Das", "Thakur", "Yadav",
    "Chauhan", "Shetty", "Hegde", "Gowda", "Narayan", "Subramanian", "Krishnan",
]

# Performance profiles: (mark_range, weight) for variety
PROFILES = {
    "topper": {"mark_range": (88, 99), "weight": 0.12, "attendance_range": (90, 99)},
    "good": {"mark_range": (75, 87), "weight": 0.28, "attendance_range": (85, 95)},
    "average": {"mark_range": (62, 74), "weight": 0.35, "attendance_range": (78, 88)},
    "below_avg": {"mark_range": (52, 61), "weight": 0.15, "attendance_range": (70, 82)},
    "failed": {"mark_range": (35, 55), "weight": 0.07, "attendance_range": (55, 75)},
    "low_attendance": {"mark_range": (65, 85), "weight": 0.03, "attendance_range": (60, 74)},
}


def pick_profile():
    """Randomly pick a performance profile based on weights."""
    profiles = list(PROFILES.keys())
    weights = [PROFILES[p]["weight"] for p in profiles]
    return random.choices(profiles, weights=weights, k=1)[0]


def generate_subject_marks(profile_name):
    """Generate five subject marks based on performance profile."""
    profile = PROFILES[profile_name]
    low, high = profile["mark_range"]
    marks = {}
    for subject in [
        "mathematics", "physics", "chemistry", "english", "computer_science"
    ]:
        base = random.uniform(low, high)
        variation = random.uniform(-8, 8)
        mark = max(0, min(100, round(base + variation, 2)))
        marks[subject] = mark
    return marks


def generate_attendance(profile_name):
    """Generate attendance percentage and status."""
    profile = PROFILES[profile_name]
    low, high = profile["attendance_range"]
    if profile_name == "low_attendance":
        low, high = 60, 74
    elif profile_name == "failed":
        low, high = max(55, low), min(78, high)
    attendance = round(random.uniform(low, high), 2)
    return attendance, get_attendance_status(attendance)


def generate_phone(used_phones):
    """Generate unique 10-digit Indian mobile number."""
    while True:
        prefix = random.choice(["6", "7", "8", "9"])
        phone = prefix + "".join(str(random.randint(0, 9)) for _ in range(9))
        if phone not in used_phones:
            used_phones.add(phone)
            return phone


def generate_email(first, last, student_id, used_emails):
    """Generate unique college email."""
    base = f"{first.lower()}.{last.lower()}{student_id[-3:]}@college.edu"
    email = base
    counter = 1
    while email in used_emails:
        email = f"{first.lower()}.{last.lower()}{counter}@college.edu"
        counter += 1
    used_emails.add(email)
    return email


def build_student_record(index, used_ids, used_phones, used_emails):
    """Build one complete student record dictionary."""
    dept_code = random.choice(list(DEPARTMENTS.keys()))
    department = DEPARTMENTS[dept_code]

    student_id = f"STU{index:04d}"
    while student_id in used_ids:
        index += 1
        student_id = f"STU{index:04d}"
    used_ids.add(student_id)

    first = random.choice(FIRST_NAMES)
    last = random.choice(LAST_NAMES)
    full_name = f"{first} {last}"

    profile = pick_profile()
    subject_marks = generate_subject_marks(profile)
    stats = calculate_academic_stats(subject_marks)
    attendance, att_status = generate_attendance(profile)

    semester = random.choices(
        [1, 2, 3, 4, 5, 6, 7, 8],
        weights=[5, 10, 15, 20, 20, 15, 10, 5],
        k=1,
    )[0]

    return {
        "student_id": student_id,
        "full_name": full_name,
        "department": department,
        "phone_number": generate_phone(used_phones),
        "email": generate_email(first, last, student_id, used_emails),
        "semester": semester,
        "section": random.choice(SECTIONS),
        "academic_year": ACADEMIC_YEAR,
        "attendance_percentage": attendance,
        "attendance_status": att_status,
        "profile": profile,
        **subject_marks,
        **stats,
    }


def record_to_tuple(data):
    """Convert student dict to INSERT tuple."""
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


def generate_all_students(count):
    """Generate list of student records."""
    used_ids, used_phones, used_emails = set(), set(), set()
    students = []
    for i in range(1, count + 1):
        students.append(build_student_record(i, used_ids, used_phones, used_emails))
    return students


def clear_students_table(cursor):
    """Remove all existing student records."""
    cursor.execute("DELETE FROM students")


def insert_students(students):
    """Insert all students into MySQL."""
    connection = get_connection()
    if not connection:
        print("ERROR: Could not connect to MySQL. Check database.py")
        return False

    cursor = connection.cursor()
    try:
        cursor.executemany(INSERT_QUERY, [record_to_tuple(s) for s in students])
        connection.commit()
        return True
    except Exception as error:
        connection.rollback()
        print(f"ERROR: Insert failed - {error}")
        return False
    finally:
        close_connection(connection, cursor)


def print_summary(students):
    """Print distribution summary after seeding."""
    total = len(students)
    grades = {}
    depts = {}
    attendance = {"Good": 0, "Warning": 0, "Critical": 0}
    failed = 0
    toppers = 0

    for s in students:
        grades[s["grade"]] = grades.get(s["grade"], 0) + 1
        depts[s["department"]] = depts.get(s["department"], 0) + 1
        attendance[s["attendance_status"]] = attendance.get(s["attendance_status"], 0) + 1
        if s["grade"] == "Fail":
            failed += 1
        if s["percentage"] >= 90:
            toppers += 1

    print("\n" + "=" * 55)
    print("           SEED DATA SUMMARY")
    print("=" * 55)
    print(f"  Total Students Inserted : {total}")
    print(f"  Toppers (>= 90%)        : {toppers}")
    print(f"  Failed Students         : {failed}")
    print(f"  Pass Rate               : {round((total - failed) / total * 100, 1)}%")
    print("\n  Grade Distribution:")
    for grade, cnt in sorted(grades.items()):
        print(f"    {grade:6} : {cnt}")
    print("\n  Attendance Status:")
    for status, cnt in attendance.items():
        print(f"    {status:8} : {cnt}")
    print("\n  Department Distribution:")
    for dept, cnt in sorted(depts.items(), key=lambda x: -x[1]):
        print(f"    {dept[:30]:30} : {cnt}")
    print("=" * 55)


def export_sql_file(students, filename="sample_data.sql"):
    """Export INSERT statements to SQL file."""
    lines = [
        "-- Auto-generated sample data for Academic Management System",
        f"-- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"-- Total records: {len(students)}",
        "",
        "USE student_management_db;",
        "",
    ]

    for s in students:
        lines.append(
            f"INSERT INTO students VALUES ("
            f"'{s['student_id']}', '{s['full_name']}', '{s['department']}', "
            f"'{s['phone_number']}', '{s['email']}', {s['semester']}, '{s['section']}', "
            f"'{s['academic_year']}', {s['mathematics']}, {s['physics']}, {s['chemistry']}, "
            f"{s['english']}, {s['computer_science']}, {s['total_marks']}, {s['average_marks']}, "
            f"{s['percentage']}, {s['gpa']}, '{s['grade']}', {s['attendance_percentage']}, "
            f"'{s['attendance_status']}', DEFAULT, DEFAULT);"
        )

    with open(filename, "w", encoding="utf-8") as file:
        file.write("\n".join(lines))
    print(f"\nSQL file saved: {filename}")


def main():
    parser = argparse.ArgumentParser(description="Seed student database")
    parser.add_argument("--count", type=int, default=DEFAULT_COUNT,
                        help="Number of students (50-70 recommended)")
    parser.add_argument("--sql-only", action="store_true",
                        help="Only generate sample_data.sql, do not insert")
    parser.add_argument("--keep", action="store_true",
                        help="Keep existing records (append new ones)")
    args = parser.parse_args()

    count = max(50, min(70, args.count))
    print(f"\nGenerating {count} realistic student records...")

    students = generate_all_students(count)

    if args.sql_only:
        export_sql_file(students)
        print_summary(students)
        return

    connection = get_connection()
    if not connection:
        return
    cursor = connection.cursor()
    try:
        if not args.keep:
            print("Clearing existing student records...")
            clear_students_table(cursor)
            connection.commit()
    finally:
        close_connection(connection, cursor)

    print(f"Inserting {count} students into MySQL...")
    if insert_students(students):
        print("SUCCESS: Database populated!")
        print_summary(students)
        export_sql_file(students)
    else:
        print("FAILED: Could not populate database.")


if __name__ == "__main__":
    main()
