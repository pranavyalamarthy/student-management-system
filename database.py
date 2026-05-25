"""
Database module for Academic Management System.

Handles MySQL connection, configuration, and reusable
database access helpers used across the application.
"""

import mysql.connector
from mysql.connector import Error

# ------------------------------------------------------------
# Database configuration - update these for your local MySQL
# ------------------------------------------------------------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "1234567890",
    "database": "student_management_db",
    "port": 3306,
}

# Default admin credentials (change before production use)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


def get_connection():
    """
    Establish and return a MySQL database connection.

    Returns:
        connection: Active MySQL connection object, or None on failure.
    """
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            return connection
    except Error as error:
        print(f"\n[Database Error] Could not connect to MySQL: {error}")
        print("Tip: Check DB_CONFIG in database.py and ensure MySQL is running.")
    return None


def close_connection(connection, cursor=None):
    """
    Safely close cursor and database connection.

    Args:
        connection: MySQL connection object to close.
        cursor: Optional cursor object to close first.
    """
    try:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
    except Error as error:
        print(f"\n[Warning] Error while closing connection: {error}")


def test_connection():
    """
    Test database connectivity (used at application startup).

    Returns:
        bool: True if connection succeeds, False otherwise.
    """
    connection = get_connection()
    if connection:
        close_connection(connection)
        return True
    return False
