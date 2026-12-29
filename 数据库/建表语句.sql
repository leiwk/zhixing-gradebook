-- 知行成绩 · 大学成绩管理系统
-- 数据库：MySQL 8.0+（也可在 H2 的 MySQL 兼容模式下执行）
-- 注意：本脚本用于初始化空库，会先删除同名表，请勿在已有正式数据的库上直接执行。

DROP TABLE IF EXISTS operation_logs;
DROP TABLE IF EXISTS grades;
DROP TABLE IF EXISTS enrollments;
DROP TABLE IF EXISTS teaching_classes;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS semesters;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS teachers;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS class_groups;
DROP TABLE IF EXISTS majors;

CREATE TABLE majors (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    code VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(60) NOT NULL,
    degree VARCHAR(20) NOT NULL,
    duration INT NOT NULL DEFAULT 4,
    status VARCHAR(16) NOT NULL DEFAULT 'ACTIVE',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE class_groups (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    code VARCHAR(24) NOT NULL UNIQUE,
    name VARCHAR(80) NOT NULL,
    major_id BIGINT NOT NULL,
    grade_year INT NOT NULL,
    counselor VARCHAR(40),
    status VARCHAR(16) NOT NULL DEFAULT 'ACTIVE',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_class_major FOREIGN KEY (major_id) REFERENCES majors(id)
);

CREATE TABLE students (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    student_no VARCHAR(24) NOT NULL UNIQUE,
    name VARCHAR(40) NOT NULL,
    gender VARCHAR(8) NOT NULL,
    major_id BIGINT NOT NULL,
    class_id BIGINT NOT NULL,
    phone VARCHAR(24),
    email VARCHAR(100),
    status VARCHAR(16) NOT NULL DEFAULT 'ACTIVE',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_student_major FOREIGN KEY (major_id) REFERENCES majors(id),
    CONSTRAINT fk_student_class FOREIGN KEY (class_id) REFERENCES class_groups(id),
    CONSTRAINT chk_student_gender CHECK (gender IN ('男', '女'))
);

CREATE TABLE teachers (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    teacher_no VARCHAR(24) NOT NULL UNIQUE,
    name VARCHAR(40) NOT NULL,
    gender VARCHAR(8) NOT NULL,
    title VARCHAR(24) NOT NULL,
    department VARCHAR(60) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(24),
    status VARCHAR(16) NOT NULL DEFAULT 'ACTIVE',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_teacher_gender CHECK (gender IN ('男', '女'))
);

CREATE TABLE users (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(40) NOT NULL UNIQUE,
    password_hash VARCHAR(220) NOT NULL,
    display_name VARCHAR(40) NOT NULL,
    role VARCHAR(16) NOT NULL,
    status VARCHAR(16) NOT NULL DEFAULT 'ACTIVE',
    student_id BIGINT,
    teacher_id BIGINT,
    last_login_at DATETIME,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_user_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE SET NULL,
    CONSTRAINT fk_user_teacher FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE SET NULL,
    CONSTRAINT chk_user_role CHECK (role IN ('ADMIN', 'ACADEMIC', 'TEACHER', 'STUDENT')),
    CONSTRAINT chk_user_status CHECK (status IN ('ACTIVE', 'DISABLED'))
);

CREATE TABLE courses (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    code VARCHAR(24) NOT NULL UNIQUE,
    name VARCHAR(80) NOT NULL,
    category VARCHAR(24) NOT NULL,
    credits DECIMAL(3,1) NOT NULL,
    hours INT NOT NULL,
    assessment_type VARCHAR(12) NOT NULL,
    department VARCHAR(60) NOT NULL,
    usual_weight INT NOT NULL,
    midterm_weight INT NOT NULL,
    final_weight INT NOT NULL,
    status VARCHAR(16) NOT NULL DEFAULT 'ACTIVE',
    description VARCHAR(300),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_course_credits CHECK (credits > 0),
    CONSTRAINT chk_course_weights CHECK (usual_weight >= 0 AND midterm_weight >= 0 AND final_weight >= 0 AND usual_weight + midterm_weight + final_weight = 100),
    CONSTRAINT chk_course_category CHECK (category IN ('PUBLIC_REQUIRED', 'BASIC', 'CORE', 'ELECTIVE', 'PRACTICE')),
    CONSTRAINT chk_course_assessment CHECK (assessment_type IN ('EXAM', 'CHECK'))
);

CREATE TABLE semesters (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    code VARCHAR(24) NOT NULL UNIQUE,
    name VARCHAR(80) NOT NULL,
    academic_year VARCHAR(16) NOT NULL,
    term INT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    is_current BOOLEAN NOT NULL DEFAULT FALSE,
    status VARCHAR(16) NOT NULL DEFAULT 'PLANNED',
    CONSTRAINT chk_semester_term CHECK (term IN (1, 2))
);

CREATE TABLE teaching_classes (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    code VARCHAR(48) NOT NULL UNIQUE,
    semester_id BIGINT NOT NULL,
    course_id BIGINT NOT NULL,
    teacher_id BIGINT NOT NULL,
    class_id BIGINT NOT NULL,
    capacity INT NOT NULL DEFAULT 40,
    weekday INT NOT NULL,
    start_section INT NOT NULL,
    end_section INT NOT NULL,
    weeks VARCHAR(30) NOT NULL,
    classroom VARCHAR(60) NOT NULL,
    grade_status VARCHAR(16) NOT NULL DEFAULT 'DRAFT',
    submitted_at DATETIME,
    published_at DATETIME,
    review_remark VARCHAR(300),
    created_by BIGINT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_tc_semester FOREIGN KEY (semester_id) REFERENCES semesters(id),
    CONSTRAINT fk_tc_course FOREIGN KEY (course_id) REFERENCES courses(id),
    CONSTRAINT fk_tc_teacher FOREIGN KEY (teacher_id) REFERENCES teachers(id),
    CONSTRAINT fk_tc_class FOREIGN KEY (class_id) REFERENCES class_groups(id),
    CONSTRAINT fk_tc_creator FOREIGN KEY (created_by) REFERENCES users(id),
    CONSTRAINT chk_tc_weekday CHECK (weekday BETWEEN 1 AND 7),
    CONSTRAINT chk_tc_sections CHECK (start_section >= 1 AND end_section >= start_section AND end_section <= 14),
    CONSTRAINT chk_tc_status CHECK (grade_status IN ('DRAFT', 'SUBMITTED', 'PUBLISHED'))
);

CREATE TABLE enrollments (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    teaching_class_id BIGINT NOT NULL,
    student_id BIGINT NOT NULL,
    enrolled_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uk_enrollment UNIQUE (teaching_class_id, student_id),
    CONSTRAINT fk_enrollment_tc FOREIGN KEY (teaching_class_id) REFERENCES teaching_classes(id) ON DELETE CASCADE,
    CONSTRAINT fk_enrollment_student FOREIGN KEY (student_id) REFERENCES students(id)
);

CREATE TABLE grades (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    teaching_class_id BIGINT NOT NULL,
    student_id BIGINT NOT NULL,
    usual_score DECIMAL(5,2),
    midterm_score DECIMAL(5,2),
    final_score DECIMAL(5,2),
    total_score DECIMAL(5,2),
    grade_point DECIMAL(3,2),
    letter_grade VARCHAR(12),
    remark VARCHAR(200),
    updated_by BIGINT,
    updated_at DATETIME,
    submitted_at DATETIME,
    CONSTRAINT uk_grade UNIQUE (teaching_class_id, student_id),
    CONSTRAINT fk_grade_tc FOREIGN KEY (teaching_class_id) REFERENCES teaching_classes(id) ON DELETE CASCADE,
    CONSTRAINT fk_grade_student FOREIGN KEY (student_id) REFERENCES students(id),
    CONSTRAINT fk_grade_updater FOREIGN KEY (updated_by) REFERENCES users(id) ON DELETE SET NULL,
    CONSTRAINT chk_grade_usual CHECK (usual_score IS NULL OR (usual_score >= 0 AND usual_score <= 100)),
    CONSTRAINT chk_grade_midterm CHECK (midterm_score IS NULL OR (midterm_score >= 0 AND midterm_score <= 100)),
    CONSTRAINT chk_grade_final CHECK (final_score IS NULL OR (final_score >= 0 AND final_score <= 100))
);

CREATE TABLE operation_logs (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT,
    username VARCHAR(40),
    role VARCHAR(16),
    module VARCHAR(40) NOT NULL,
    action VARCHAR(40) NOT NULL,
    detail VARCHAR(500) NOT NULL,
    ip VARCHAR(64),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_log_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX idx_class_major ON class_groups(major_id);
CREATE INDEX idx_student_class ON students(class_id);
CREATE INDEX idx_student_major ON students(major_id);
CREATE INDEX idx_user_student ON users(student_id);
CREATE INDEX idx_user_teacher ON users(teacher_id);
CREATE INDEX idx_tc_semester ON teaching_classes(semester_id);
CREATE INDEX idx_tc_teacher ON teaching_classes(teacher_id);
CREATE INDEX idx_tc_class ON teaching_classes(class_id);
CREATE INDEX idx_tc_course ON teaching_classes(course_id);
CREATE INDEX idx_tc_status ON teaching_classes(grade_status);
CREATE INDEX idx_enrollment_student ON enrollments(student_id);
CREATE INDEX idx_grade_student ON grades(student_id);
CREATE INDEX idx_log_created ON operation_logs(created_at);
