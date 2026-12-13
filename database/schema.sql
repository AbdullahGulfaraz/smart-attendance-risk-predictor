-- Smart Attendance Risk Predictor - database schema (MySQL / MariaDB, XAMPP)
-- phpMyAdmin: open the "Import" tab, choose this file, click "Import" (or "Go").
-- Safe to import twice: existing tables and data are left untouched.

CREATE DATABASE IF NOT EXISTS smart_attendance
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE smart_attendance;

CREATE TABLE IF NOT EXISTS users (
  id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  full_name       VARCHAR(100) NOT NULL,
  email           VARCHAR(150) NOT NULL,
  registration_no VARCHAR(40)  NOT NULL DEFAULT '',
  password_hash   VARCHAR(255) NOT NULL,
  created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_users_email (email)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS semesters (
  id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  user_id     INT UNSIGNED NOT NULL,
  name        VARCHAR(80) NOT NULL,
  start_date  DATE NOT NULL,
  end_date    DATE NOT NULL,
  exam_weeks  TINYINT UNSIGNED NOT NULL DEFAULT 0,
  created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_semester_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS holidays (
  id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  semester_id INT UNSIGNED NOT NULL,
  name        VARCHAR(80) NOT NULL,
  start_date  DATE NOT NULL,
  end_date    DATE NOT NULL,
  CONSTRAINT fk_holiday_semester FOREIGN KEY (semester_id) REFERENCES semesters(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS courses (
  id                  INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  semester_id         INT UNSIGNED NOT NULL,
  name                VARCHAR(100) NOT NULL,
  code                VARCHAR(20)  NOT NULL,
  credit_hours        TINYINT UNSIGNED NOT NULL,
  required_percentage DECIMAL(5,2) NOT NULL DEFAULT 75.00,
  created_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_course_code (semester_id, code),
  CONSTRAINT fk_course_semester FOREIGN KEY (semester_id) REFERENCES semesters(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- One row per class day of a course. weekday: 0 = Monday ... 6 = Sunday
CREATE TABLE IF NOT EXISTS class_schedules (
  course_id INT UNSIGNED NOT NULL,
  weekday   TINYINT UNSIGNED NOT NULL,
  PRIMARY KEY (course_id, weekday),
  CONSTRAINT fk_schedule_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Every update is kept, so reports can show the trend. The newest row is current.
CREATE TABLE IF NOT EXISTS attendance_records (
  id           INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  course_id    INT UNSIGNED NOT NULL,
  classes_held SMALLINT UNSIGNED NOT NULL,
  absences     SMALLINT UNSIGNED NOT NULL,
  recorded_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY idx_attendance_course (course_id, id),
  CONSTRAINT fk_attendance_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS predictions (
  id                    INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  attendance_record_id  INT UNSIGNED NOT NULL,
  total_classes         SMALLINT UNSIGNED NOT NULL,
  attendance_percentage DECIMAL(5,2) NOT NULL,
  risk_category         VARCHAR(20) NOT NULL,
  probability_safe      DECIMAL(6,4) NOT NULL,
  probability_careful   DECIMAL(6,4) NOT NULL,
  probability_at_risk   DECIMAL(6,4) NOT NULL,
  created_at            TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_prediction_record (attendance_record_id),
  CONSTRAINT fk_prediction_record FOREIGN KEY (attendance_record_id)
    REFERENCES attendance_records(id) ON DELETE CASCADE
) ENGINE=InnoDB;
