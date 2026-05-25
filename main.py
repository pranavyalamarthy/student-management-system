"""
Main entry point for Academic Management System.

Provides admin login, menu-driven navigation, and routes
user choices to specialized modules.
"""

from analytics import (
    advanced_search,
    filter_by_department,
    show_attendance_warnings,
    show_dashboard,
    show_department_topper,
    show_failed_students,
    show_subject_wise_highest,
    show_top_three_students,
)
from database import ADMIN_PASSWORD, ADMIN_USERNAME, test_connection
from exports import (
    export_full_student_data,
    export_report_cards_csv,
    export_topper_list_csv,
)
from operations import (
    add_student,
    delete_student,
    search_student_by_id,
    update_student,
    view_all_students,
    view_student_details,
)
from reports import (
    generate_department_report,
    generate_report_card,
    generate_topper_report,
)


def display_banner():
    """Display application welcome banner."""
    print("\n" + "=" * 55)
    print("     ACADEMIC MANAGEMENT SYSTEM v2.0")
    print("     Python + MySQL | College Academic Portal")
    print("=" * 55)


def admin_login():
    """Authenticate admin before granting system access."""
    print("\n--- Admin Login ---")
    max_attempts = 3

    for attempt in range(1, max_attempts + 1):
        username = input("Username: ").strip()
        password = input("Password: ").strip()

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            print("\nLogin successful. Welcome, Admin!")
            return True

        remaining = max_attempts - attempt
        if remaining > 0:
            print(f"Invalid credentials. {remaining} attempt(s) remaining.")
        else:
            print("Maximum login attempts exceeded. Exiting.")

    return False


def display_menu():
    """Display the main application menu."""
    print("\n" + "-" * 55)
    print(" MAIN MENU")
    print("-" * 55)
    print("  STUDENT MANAGEMENT")
    print("   1.  Add Student")
    print("   2.  View All Students")
    print("   3.  View Student Profile")
    print("   4.  Search by Student ID")
    print("   5.  Advanced Search")
    print("   6.  Update Student")
    print("   7.  Delete Student")
    print("   8.  Filter by Department")
    print()
    print("  ANALYTICS & PERFORMANCE")
    print("   9.  Dashboard Statistics")
    print("  10.  Top 3 Students")
    print("  11.  Failed Students")
    print("  12.  Department Topper")
    print("  13.  Subject-wise Highest Marks")
    print("  14.  Attendance Warnings")
    print()
    print("  REPORTS")
    print("  15.  Student Report Card")
    print("  16.  Department Report")
    print("  17.  Topper Report")
    print()
    print("  EXPORT")
    print("  18.  Export Full Student Data (CSV)")
    print("  19.  Export Report Cards (CSV)")
    print("  20.  Export Topper List (CSV)")
    print()
    print("  21.  Exit System")
    print("-" * 55)


def handle_menu_choice(choice):
    """Route menu selection to the appropriate module function."""
    actions = {
        "1": add_student,
        "2": view_all_students,
        "3": view_student_details,
        "4": search_student_by_id,
        "5": advanced_search,
        "6": update_student,
        "7": delete_student,
        "8": filter_by_department,
        "9": show_dashboard,
        "10": show_top_three_students,
        "11": show_failed_students,
        "12": show_department_topper,
        "13": show_subject_wise_highest,
        "14": show_attendance_warnings,
        "15": generate_report_card,
        "16": generate_department_report,
        "17": generate_topper_report,
        "18": export_full_student_data,
        "19": export_report_cards_csv,
        "20": export_topper_list_csv,
        "21": None,
    }

    if choice == "21":
        print("\nThank you for using Academic Management System. Goodbye!")
        return False

    action = actions.get(choice)
    if action:
        action()
    else:
        print("\nInvalid choice. Enter a number between 1 and 21.")

    return True


def main():
    """Run the Academic Management System."""
    display_banner()

    print("\nChecking database connection...")
    if not test_connection():
        print(
            "\nSetup required:"
            "\n  1. Start MySQL Server"
            "\n  2. Run: mysql -u root -p < schema.sql"
            "\n  3. Update DB_CONFIG in database.py"
        )
        return

    print("Database connection: OK")

    if not admin_login():
        return

    running = True
    while running:
        display_menu()
        choice = input("Enter your choice (1-21): ").strip()
        running = handle_menu_choice(choice)

        if running and choice != "21":
            input("\nPress Enter to continue...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted. Goodbye!")
    except Exception as error:
        print(f"\n[Unexpected Error] {error}")
