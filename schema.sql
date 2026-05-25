-- ============================================================
-- Academic Management System - Database Schema (v2.0)
-- ============================================================
-- Run: mysql -u root -p < schema.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS student_management_db;
USE student_management_db;

DROP TABLE IF EXISTS students;

CREATE TABLE students (
    student_id VARCHAR(20) PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    department VARCHAR(50) NOT NULL,
    phone_number VARCHAR(15) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    semester INT NOT NULL CHECK (semester BETWEEN 1 AND 8),
    section VARCHAR(10) NOT NULL,
    academic_year VARCHAR(20) NOT NULL,

    -- Subject-wise marks (each out of 100)
    mathematics DECIMAL(5, 2) NOT NULL CHECK (mathematics >= 0 AND mathematics <= 100),
    physics DECIMAL(5, 2) NOT NULL CHECK (physics >= 0 AND physics <= 100),
    chemistry DECIMAL(5, 2) NOT NULL CHECK (chemistry >= 0 AND chemistry <= 100),
    english DECIMAL(5, 2) NOT NULL CHECK (english >= 0 AND english <= 100),
    computer_science DECIMAL(5, 2) NOT NULL CHECK (computer_science >= 0 AND computer_science <= 100),

    -- Auto-calculated academic fields (updated by application)
    total_marks DECIMAL(6, 2) NOT NULL,
    average_marks DECIMAL(5, 2) NOT NULL,
    percentage DECIMAL(5, 2) NOT NULL,
    gpa DECIMAL(4, 2) NOT NULL,
    grade VARCHAR(5) NOT NULL,

    -- Attendance
    attendance_percentage DECIMAL(5, 2) NOT NULL CHECK (attendance_percentage >= 0 AND attendance_percentage <= 100),
    attendance_status VARCHAR(10) NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ============================================================
-- Sample data: run seed script after creating the table
-- ============================================================
--   python seed_data.py
--
-- This generates 60 realistic students (CSE, ECE, EEE, MECH, CIVIL, IT)
-- with toppers, average, failed, and low-attendance profiles.
-- Also creates sample_data.sql for reference.

-- ============================================================
-- Reference queries
-- ============================================================
-- Top 3 students: SELECT * FROM students ORDER BY percentage DESC LIMIT 3;
-- Failed students: SELECT * FROM students WHERE grade = 'Fail';
-- Department topper: SELECT * FROM students WHERE department='CS' ORDER BY percentage DESC LIMIT 1;
-- Low attendance: SELECT * FROM students WHERE attendance_status IN ('Warning','Critical');
