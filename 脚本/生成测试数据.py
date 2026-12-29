#!/usr/bin/env python3
"""Generate deterministic, referentially consistent demo data for 知行成绩.

The generated SQL is plain SQL that works with MySQL 8 and H2 (MODE=MySQL).
在项目根目录运行：python 脚本/生成测试数据.py
"""

from __future__ import annotations

import base64
import hashlib
import json
import random
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RNG_SEED = 20261221
NOW = datetime(2026, 12, 21, 9, 0, 0)


SCHEMA = r"""-- 知行成绩 · 大学成绩管理系统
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
"""


# ---------------------------------------------------------------------------
# Reference data
# ---------------------------------------------------------------------------

MAJORS = [
    {"code": "SE", "name": "软件工程", "degree": "工学", "duration": 4},
    {"code": "CS", "name": "计算机科学与技术", "degree": "工学", "duration": 4},
    {"code": "DS", "name": "数据科学与大数据技术", "degree": "工学", "duration": 4},
    {"code": "AI", "name": "人工智能", "degree": "工学", "duration": 4},
]

COHORTS = [2024, 2025, 2026]
COUNSELORS = ["陈晓雯", "周明远", "林书瑶", "沈嘉禾"]

TEACHERS = [
    # four teachers for each major department, then two public-course teachers
    ("张启明", "男", "教授", "软件工程系", "软件架构、企业级开发"),
    ("刘晓岚", "女", "副教授", "软件工程系", "软件测试、软件工程"),
    ("陈志远", "男", "讲师", "软件工程系", "数据库系统、Web 开发"),
    ("周婉清", "女", "讲师", "软件工程系", "程序设计、项目管理"),
    ("王建国", "男", "教授", "计算机科学系", "计算机体系结构、操作系统"),
    ("李慧敏", "女", "副教授", "计算机科学系", "计算机网络、网络安全"),
    ("赵文博", "男", "讲师", "计算机科学系", "编译原理、程序设计语言"),
    ("孙雅琴", "女", "讲师", "计算机科学系", "数据库系统、数据管理"),
    ("吴海峰", "男", "教授", "数据科学系", "数据挖掘、机器学习"),
    ("郑思雨", "女", "副教授", "数据科学系", "数据可视化、统计分析"),
    ("何嘉木", "男", "讲师", "数据科学系", "大数据技术、分布式计算"),
    ("高欣怡", "女", "讲师", "数据科学系", "数据采集、数据预处理"),
    ("冯立新", "男", "教授", "人工智能系", "机器学习、模式识别"),
    ("蒋书涵", "女", "副教授", "人工智能系", "自然语言处理、知识图谱"),
    ("沈云帆", "男", "讲师", "人工智能系", "计算机视觉、深度学习"),
    ("韩若溪", "女", "讲师", "人工智能系", "Python 程序设计、智能系统"),
    ("许景行", "男", "副教授", "公共教学部", "高等数学、线性代数"),
    ("唐静姝", "女", "讲师", "公共教学部", "大学英语、创新创业"),
]

COMMON_COURSES = [
    ("GEN101", "高等数学A(上)", "BASIC", 5.0, 80, "EXAM", "数学与统计系", 30, 20, 50, "工科基础课程，覆盖极限、导数、积分与级数。"),
    ("GEN102", "高等数学A(下)", "BASIC", 5.0, 80, "EXAM", "数学与统计系", 30, 20, 50, "多元函数微积分、重积分与常微分方程。"),
    ("GEN103", "线性代数", "BASIC", 3.0, 48, "EXAM", "数学与统计系", 30, 20, 50, "矩阵、线性方程组、特征值与二次型。"),
    ("GEN104", "大学英语(一)", "PUBLIC_REQUIRED", 3.0, 48, "EXAM", "外国语学院", 30, 20, 50, "大学英语听说读写综合训练。"),
    ("GEN105", "大学英语(二)", "PUBLIC_REQUIRED", 3.0, 48, "EXAM", "外国语学院", 30, 20, 50, "学术英语阅读与跨文化交流。"),
    ("GEN106", "大学物理", "BASIC", 4.0, 64, "EXAM", "物理与电子科学系", 30, 20, 50, "力学、电磁学与近代物理基础。"),
    ("GEN107", "程序设计基础（Python）", "BASIC", 3.0, 48, "CHECK", "计算机科学系", 40, 0, 60, "面向零基础的程序设计入门，以实践任务为主线。"),
    ("GEN108", "体育与健康", "PUBLIC_REQUIRED", 1.0, 32, "CHECK", "体育学院", 60, 0, 40, "体质健康测试与专项运动技能。"),
    ("GEN109", "创新创业基础", "PUBLIC_REQUIRED", 2.0, 32, "CHECK", "创新创业学院", 50, 0, 50, "创新思维、创业方法与团队项目实践。"),
]

MAJOR_COURSES = {
    "SE": [
        ("SE201", "Java程序设计", "CORE", 3.5, 56, "EXAM", 30, 20, 50, "面向对象程序设计、集合框架与常用 API。"),
        ("SE202", "数据结构与算法", "CORE", 4.0, 64, "EXAM", 30, 20, 50, "线性表、树、图、查找排序与算法复杂度分析。"),
        ("SE203", "数据库系统原理", "CORE", 3.5, 56, "EXAM", 30, 20, 50, "关系模型、SQL、事务与数据库设计。"),
        ("SE204", "软件工程导论", "CORE", 3.0, 48, "CHECK", 40, 0, 60, "软件生命周期、需求工程与团队协作。"),
        ("SE205", "面向对象分析与设计", "BASIC", 3.0, 48, "EXAM", 30, 20, 50, "UML 建模、设计原则与设计模式。"),
        ("SE206", "Web前端开发技术", "CORE", 3.0, 48, "CHECK", 40, 0, 60, "HTML、CSS、JavaScript 与组件化前端开发。"),
        ("SE207", "软件测试与质量保证", "CORE", 3.0, 48, "EXAM", 30, 20, 50, "单元测试、集成测试、自动化测试与质量度量。"),
        ("SE208", "软件项目管理", "ELECTIVE", 2.5, 40, "CHECK", 50, 0, 50, "范围、进度、成本、风险与敏捷项目管理。"),
        ("SE209", "企业级应用开发实践", "PRACTICE", 2.0, 32, "CHECK", 60, 0, 40, "以团队项目完成企业级 Web 应用的设计与交付。"),
    ],
    "CS": [
        ("CS201", "计算机组成原理", "CORE", 4.0, 64, "EXAM", 30, 20, 50, "数据表示、运算器、存储系统与指令流水线。"),
        ("CS202", "数据结构与算法", "CORE", 4.0, 64, "EXAM", 30, 20, 50, "线性表、树、图与经典算法设计。"),
        ("CS203", "操作系统", "CORE", 4.0, 64, "EXAM", 30, 20, 50, "进程管理、内存管理、文件系统与并发控制。"),
        ("CS204", "计算机网络", "CORE", 3.5, 56, "EXAM", 30, 20, 50, "TCP/IP 体系结构、路由交换与网络应用。"),
        ("CS205", "数据库系统原理", "CORE", 3.5, 56, "EXAM", 30, 20, 50, "关系代数、SQL、事务并发与恢复。"),
        ("CS206", "编译原理", "CORE", 3.5, 56, "EXAM", 30, 20, 50, "词法分析、语法分析、语义分析与代码生成。"),
        ("CS207", "计算机体系结构", "BASIC", 3.0, 48, "EXAM", 30, 20, 50, "存储层次、并行体系结构与性能评价。"),
        ("CS208", "网络安全技术", "ELECTIVE", 2.5, 40, "CHECK", 50, 0, 50, "密码基础、身份认证、网络攻防与安全协议。"),
        ("CS209", "嵌入式系统设计实践", "PRACTICE", 2.0, 32, "CHECK", 60, 0, 40, "基于微控制器的软硬件协同设计项目。"),
    ],
    "DS": [
        ("DS201", "Python数据分析", "CORE", 3.5, 56, "EXAM", 30, 20, 50, "NumPy、Pandas 数据处理与探索性分析。"),
        ("DS202", "数据结构与算法", "CORE", 4.0, 64, "EXAM", 30, 20, 50, "面向数据科学问题的基础数据结构与算法。"),
        ("DS203", "数据库系统原理", "CORE", 3.5, 56, "EXAM", 30, 20, 50, "关系数据库、SQL 与数据库应用开发。"),
        ("DS204", "概率论与数理统计", "BASIC", 3.5, 56, "EXAM", 30, 20, 50, "随机变量、参数估计、假设检验与回归初步。"),
        ("DS205", "数据采集与预处理", "CORE", 3.0, 48, "CHECK", 40, 0, 60, "网络数据采集、清洗、转换与质量评估。"),
        ("DS206", "大数据技术原理", "CORE", 3.5, 56, "EXAM", 30, 20, 50, "分布式文件系统、MapReduce 与流处理基础。"),
        ("DS207", "数据可视化技术", "ELECTIVE", 3.0, 48, "CHECK", 40, 0, 60, "视觉编码、交互式图表与数据叙事。"),
        ("DS208", "机器学习基础", "CORE", 3.5, 56, "EXAM", 30, 20, 50, "监督学习、无监督学习与模型评估。"),
        ("DS209", "数据挖掘综合实践", "PRACTICE", 2.0, 32, "CHECK", 60, 0, 40, "围绕真实数据集完成完整的数据挖掘项目。"),
    ],
    "AI": [
        ("AI201", "人工智能导论", "CORE", 3.0, 48, "CHECK", 40, 0, 60, "人工智能发展脉络、核心问题与伦理责任。"),
        ("AI202", "Python程序设计", "CORE", 3.5, 56, "EXAM", 30, 20, 50, "Python 语法、面向对象、数据处理与工程实践。"),
        ("AI203", "数据结构与算法", "CORE", 4.0, 64, "EXAM", 30, 20, 50, "面向智能计算的算法基础与复杂度分析。"),
        ("AI204", "机器学习", "CORE", 4.0, 64, "EXAM", 30, 20, 50, "回归、分类、聚类、集成学习与模型评估。"),
        ("AI205", "深度学习基础", "CORE", 3.5, 56, "EXAM", 30, 20, 50, "神经网络、反向传播、优化方法与正则化。"),
        ("AI206", "计算机视觉", "CORE", 3.0, 48, "CHECK", 40, 0, 60, "图像特征、卷积神经网络与视觉任务实践。"),
        ("AI207", "自然语言处理", "ELECTIVE", 3.0, 48, "CHECK", 40, 0, 60, "文本表示、序列模型与语言理解应用。"),
        ("AI208", "模式识别", "BASIC", 3.0, 48, "EXAM", 30, 20, 50, "特征提取、分类器设计与模式识别方法。"),
        ("AI209", "智能系统综合实践", "PRACTICE", 2.0, 32, "CHECK", 60, 0, 40, "综合运用智能算法完成可演示的智能系统。"),
    ],
}

# For semesters 1 and 2 (2025-2026-1/2), both 2024 and 2025 cohorts use the set.
# For semester 3, 2024/2025 cohorts use set C; the 2026 cohort gets an introduction set.
COMMON_PLAN = {
    "SE": {"A": "GEN101", "B": "GEN103", "C": "GEN107"},
    "CS": {"A": "GEN104", "B": "GEN105", "C": "GEN103"},
    "DS": {"A": "GEN103", "B": "GEN102", "C": "GEN108"},
    "AI": {"A": "GEN106", "B": "GEN104", "C": "GEN109"},
}

SEMESTERS = [
    {"code": "2025-2026-1", "name": "2025-2026学年第一学期", "academic_year": "2025-2026", "term": 1, "start_date": date(2025, 9, 1), "end_date": date(2026, 1, 18), "is_current": False, "status": "FINISHED"},
    {"code": "2025-2026-2", "name": "2025-2026学年第二学期", "academic_year": "2025-2026", "term": 2, "start_date": date(2026, 2, 23), "end_date": date(2026, 7, 5), "is_current": False, "status": "FINISHED"},
    {"code": "2026-2027-1", "name": "2026-2027学年第一学期", "academic_year": "2026-2027", "term": 1, "start_date": date(2026, 9, 7), "end_date": date(2027, 1, 17), "is_current": True, "status": "ACTIVE"},
]

WEEKDAY_NAMES = ["", "周一", "周二", "周三", "周四", "周五", "周六", "周日"]
ROOMS = ["逸夫楼A101", "逸夫楼A203", "逸夫楼A305", "主教楼C102", "主教楼C204", "实验楼B201", "实验楼B305", "实训中心301"]
SLOTS = [(wd, start, start + 1) for wd in range(1, 6) for start in (1, 3, 5, 7)]
CATEGORY_LABEL = {"PUBLIC_REQUIRED": "公共必修", "BASIC": "学科基础", "CORE": "专业核心", "ELECTIVE": "专业选修", "PRACTICE": "实践教学"}


def password_hash(password: str, salt_text: str) -> str:
    salt = salt_text.encode("utf-8").ljust(16, b"0")[:16]
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120000, dklen=32)
    return "pbkdf2$120000$" + base64.b64encode(salt).decode() + "$" + base64.b64encode(digest).decode()


def sql_value(value) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, (int, float, Decimal)):
        return str(value)
    if isinstance(value, (date, datetime)):
        return "'" + value.strftime("%Y-%m-%d" if isinstance(value, date) and not isinstance(value, datetime) else "%Y-%m-%d %H:%M:%S") + "'"
    return "'" + str(value).replace("\\", "\\\\").replace("'", "''") + "'"


def insert_sql(table: str, columns: list[str], rows: list[tuple], batch: int = 40) -> str:
    lines: list[str] = []
    for start in range(0, len(rows), batch):
        part = rows[start:start + batch]
        lines.append(f"INSERT INTO {table} ({', '.join(columns)}) VALUES")
        lines.append(",\n".join("(" + ", ".join(sql_value(v) for v in row) + ")" for row in part) + ";")
    return "\n".join(lines) + ("\n" if lines else "")


def round2(value) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def grade_for(total: float | None):
    if total is None:
        return None, None
    if total >= 90:
        return 4.00, "优秀"
    if total >= 80:
        return 3.00, "良好"
    if total >= 70:
        return 2.00, "中等"
    if total >= 60:
        return 1.00, "及格"
    return 0.00, "不及格"


def clamp_score(value: float) -> int:
    return max(0, min(100, int(round(value))))


def build() -> dict:
    rng_master = random.Random(RNG_SEED)
    majors = []
    for idx, m in enumerate(MAJORS, 1):
        majors.append({**m, "id": idx, "status": "ACTIVE", "created_at": datetime(2025, 6, 1, 9, 0, 0)})

    classes = []
    cid = 0
    for m_idx, m in enumerate(MAJORS, 1):
        for cohort in COHORTS:
            cid += 1
            classes.append({
                "id": cid, "code": f"{m['code']}{str(cohort)[2:]}01", "name": f"{m['name']}{cohort}级01班",
                "major_id": m_idx, "grade_year": cohort, "counselor": COUNSELORS[(m_idx + cohort) % 4],
                "status": "ACTIVE", "created_at": datetime(2025, 6, 15, 9, 0, 0),
            })
    class_by_key = {(c["major_id"], c["grade_year"]): c for c in classes}

    # 30 surnames × 30 given names, shuffled to produce 144 distinct, natural-looking names.
    surnames = list("王李张刘陈杨赵黄周吴徐孙胡朱高林何郭马罗梁宋郑谢韩唐冯于董萧")
    givens = ["思远", "雨桐", "嘉宁", "子涵", "明轩", "欣怡", "宇航", "诗琪", "文博", "雅婷", "俊杰", "梦瑶", "浩然", "若溪", "一鸣", "语嫣", "晨曦", "可馨", "泽宇", "婉清", "景行", "书涵", "天佑", "静姝", "致远", "清妍", "博闻", "安琪", "启航", "佳颖"]
    name_pool = [a + b for a in surnames for b in givens]
    rng_master.shuffle(name_pool)

    students = []
    sid = 0
    student_by_class: dict[int, list[dict]] = defaultdict(list)
    for c in classes:
        m_idx = c["major_id"]
        for seq in range(1, 13):
            sid += 1
            number = f"{c['grade_year']}{m_idx:02d}01{seq:02d}"
            s = {
                "id": sid, "student_no": number, "name": name_pool[sid - 1], "gender": "男" if seq % 2 else "女",
                "major_id": m_idx, "class_id": c["id"], "phone": f"138{sid:08d}", "email": f"{number}@stu.jxust.edu.cn",
                "status": "ACTIVE", "created_at": datetime(2025, 8, 20, 10, 0, 0),
            }
            students.append(s)
            student_by_class[c["id"]].append(s)

    teachers = []
    for i, (name, gender, title, dept, direction) in enumerate(TEACHERS, 1):
        teachers.append({
            "id": i, "teacher_no": f"T{2000 + i}", "name": name, "gender": gender, "title": title,
            "department": dept, "email": f"T{2000 + i}@jxust.edu.cn", "phone": f"139{i:08d}",
            "status": "ACTIVE", "created_at": datetime(2025, 6, 10, 9, 0, 0), "_direction": direction,
        })

    # Users: 1 admin, 2 academic, 3..20 teachers, 21..164 students.
    users = [
        {"id": 1, "username": "admin", "password_hash": password_hash("Admin@123", "zx-demo-admin-salt"), "display_name": "系统管理员", "role": "ADMIN", "status": "ACTIVE", "student_id": None, "teacher_id": None, "last_login_at": datetime(2026, 12, 20, 8, 32, 15), "created_at": datetime(2025, 6, 1, 8, 0, 0)},
        {"id": 2, "username": "jwc", "password_hash": password_hash("Jwc@123", "zx-demo-academic-s"), "display_name": "教务处·周老师", "role": "ACADEMIC", "status": "ACTIVE", "student_id": None, "teacher_id": None, "last_login_at": datetime(2026, 12, 20, 9, 5, 40), "created_at": datetime(2025, 6, 1, 8, 10, 0)},
    ]
    for t in teachers:
        users.append({
            "id": 2 + t["id"], "username": t["teacher_no"],
            "password_hash": password_hash("Teacher@123", "zx-demo-teacher-s"), "display_name": t["name"], "role": "TEACHER",
            "status": "ACTIVE", "student_id": None, "teacher_id": t["id"],
            "last_login_at": datetime(2026, 12, 19, 20, 10 + t["id"] % 30, 0) if t["id"] in (1, 2, 3, 17) else None,
            "created_at": datetime(2025, 6, 10, 9, 30, 0),
        })
    for s in students:
        users.append({
            "id": 20 + s["id"], "username": s["student_no"],
            "password_hash": password_hash("Student@123", "zx-demo-student-s"), "display_name": s["name"], "role": "STUDENT",
            "status": "ACTIVE", "student_id": s["id"], "teacher_id": None,
            "last_login_at": datetime(2026, 12, 20, 12, 10 + s["id"] % 30, 0) if s["id"] in (1, 2, 13, 25) else None,
            "created_at": datetime(2025, 8, 20, 10, 0, 0),
        })
    user_by_teacher = {u["teacher_id"]: u for u in users if u["role"] == "TEACHER"}
    user_by_student = {u["student_id"]: u for u in users if u["role"] == "STUDENT"}

    courses = []
    course_teacher: dict[str, int] = {}
    for i, c in enumerate(COMMON_COURSES, 1):
        code, name, category, credits, hours, atype, dept, uw, mw, fw, desc = c
        courses.append({
            "id": i, "code": code, "name": name, "category": category, "credits": credits, "hours": hours,
            "assessment_type": atype, "department": dept, "usual_weight": uw, "midterm_weight": mw, "final_weight": fw,
            "status": "ACTIVE", "description": desc, "created_at": datetime(2025, 6, 20, 9, 0, 0),
        })
        course_teacher[code] = 17 if i % 2 else 18
    course_by_code = {c["code"]: c for c in courses}
    next_course_id = len(courses) + 1
    for m_idx, m in enumerate(MAJORS):
        for j, c in enumerate(MAJOR_COURSES[m["code"]]):
            code, name, category, credits, hours, atype, uw, mw, fw, desc = c
            row = {
                "id": next_course_id, "code": code, "name": name, "category": category, "credits": credits,
                "hours": hours, "assessment_type": atype, "department": f"{m['name']}系",
                "usual_weight": uw, "midterm_weight": mw, "final_weight": fw, "status": "ACTIVE",
                "description": desc, "created_at": datetime(2025, 6, 20, 9, 0, 0),
            }
            courses.append(row)
            course_by_code[code] = row
            course_teacher[code] = m_idx * 4 + (j % 4) + 1
            next_course_id += 1

    semesters = []
    for i, sem in enumerate(SEMESTERS, 1):
        semesters.append({"id": i, **sem})
    sem_by_id = {s["id"]: s for s in semesters}

    # Build teaching classes.
    offerings = []
    teacher_busy: set[tuple] = set()
    class_busy: set[tuple] = set()
    for sem_id in (1, 2, 3):
        if sem_id in (1, 2):
            plan_key = "A" if sem_id == 1 else "B"
            for m_idx, m in enumerate(MAJORS, 1):
                for cohort in (2024, 2025):
                    cg = class_by_key[(m_idx, cohort)]
                    codes = [c[0] for c in MAJOR_COURSES[m["code"]][0:3]] + [COMMON_PLAN[m["code"]][plan_key]]
                    codes = [c[0] for c in MAJOR_COURSES[m["code"]][sem_id * 3 - 3:sem_id * 3]] + [COMMON_PLAN[m["code"]][plan_key]]
                    for code in codes:
                        offerings.append({"semester_id": sem_id, "course_code": code, "class_id": cg["id"], "cohort": cohort})
        else:
            for m_idx, m in enumerate(MAJORS, 1):
                for cohort in (2024, 2025):
                    cg = class_by_key[(m_idx, cohort)]
                    codes = [c[0] for c in MAJOR_COURSES[m["code"]][6:9]] + [COMMON_PLAN[m["code"]]["C"]]
                    for code in codes:
                        offerings.append({"semester_id": sem_id, "course_code": code, "class_id": cg["id"], "cohort": cohort})
                cg = class_by_key[(m_idx, 2026)]
                codes = [c[0] for c in MAJOR_COURSES[m["code"]][0:2]] + [COMMON_PLAN[m["code"]]["A"], COMMON_PLAN[m["code"]]["C"]]
                for code in codes:
                    offerings.append({"semester_id": sem_id, "course_code": code, "class_id": cg["id"], "cohort": 2026})

    # Greedy conflict-free timetable assignment.
    for oi, o in enumerate(offerings, 1):
        course = course_by_code[o["course_code"]]
        teacher_id = course_teacher[o["course_code"]]
        semi = o["semester_id"]
        chosen = None
        for wd, start, end in SLOTS:
            tb = (semi, teacher_id, wd, start)
            cb = (semi, o["class_id"], wd, start)
            if tb not in teacher_busy and cb not in class_busy:
                chosen = (wd, start, end)
                teacher_busy.add(tb)
                class_busy.add(cb)
                break
        if chosen is None:
            raise RuntimeError(f"cannot place schedule for {o}")
        wd, start, end = chosen
        slot_index = SLOTS.index(chosen)
        o.update({
            "id": oi, "course_id": course["id"], "teacher_id": teacher_id, "capacity": 40,
            "weekday": wd, "start_section": start, "end_section": end, "weeks": "1-16周",
            "classroom": ROOMS[(slot_index + oi * 3) % len(ROOMS)], "code": f"TC-{semi}-{course['id']:03d}-{o['class_id']:02d}",
            "grade_status": "DRAFT", "submitted_at": None, "published_at": None, "review_remark": None,
            "created_by": 2, "created_at": datetime(2025 if semi < 3 else 2026, 8, 25, 10, 0, 0) + timedelta(minutes=oi),
        })
        del o["course_code"], o["cohort"]

    current_idx = 0
    grade_rows = []
    enrollment_rows = []
    logs = []
    log_id = 0
    grade_id = 0
    enrollment_id = 0
    offering_by_status = Counter()
    score_values = []

    for o in offerings:
        sid = o["semester_id"]
        course = next(c for c in courses if c["id"] == o["course_id"])
        teacher = next(t for t in teachers if t["id"] == o["teacher_id"])
        class_group = next(c for c in classes if c["id"] == o["class_id"])
        students_in_class = student_by_class[o["class_id"]]
        sem = sem_by_id[sid]

        mode = "FULL"
        if sid < 3:
            o["grade_status"] = "PUBLISHED"
        else:
            pattern = current_idx % 8
            current_idx += 1
            if pattern == 0:
                o["grade_status"], mode = "DRAFT", "BLANK"
            elif pattern == 1:
                o["grade_status"], mode = "DRAFT", "PARTIAL"
                o["review_remark"] = "请核对未提交学生的成绩，完整后逐人提交。"
            elif pattern == 2:
                o["grade_status"], mode = "DRAFT", "FULL"
            elif pattern in (3, 6):
                o["grade_status"], mode = "SUBMITTED", "FULL"
            else:
                o["grade_status"], mode = "PUBLISHED", "FULL"
            # 让主讲教师 T2005 的演示教学班同时拥有草稿、待审核、已发布三种状态，
            # 且草稿处于“录入一半”的典型场景，便于完整演示与验收。
            if o["teacher_id"] == 5 and o["class_id"] == 5 and o["grade_status"] == "DRAFT":
                mode = "PARTIAL"
                o["review_remark"] = "请核对未提交学生的成绩，完整后逐人提交。"

        if o["grade_status"] == "SUBMITTED":
            o["submitted_at"] = datetime(2026, 12, 18, 9, 0, 0) + timedelta(hours=(current_idx * 3) % 28, minutes=(o["id"] * 7) % 60)
        elif o["grade_status"] == "PUBLISHED":
            if sid == 3:
                o["submitted_at"] = datetime(2026, 12, 18, 9, 0, 0) + timedelta(hours=(current_idx * 3) % 24)
                o["published_at"] = datetime(2026, 12, 20, 10, 0, 0) + timedelta(hours=(current_idx * 2) % 20, minutes=(o["id"] * 5) % 60)
            else:
                o["submitted_at"] = datetime.combine(sem["end_date"] - timedelta(days=10), datetime.min.time()) + timedelta(days=0, hours=9 + (o["id"] % 5), minutes=(o["id"] * 11) % 60)
                o["published_at"] = datetime.combine(sem["end_date"] - timedelta(days=6), datetime.min.time()) + timedelta(hours=10 + (o["id"] % 3), minutes=(o["id"] * 13) % 60)
        if o["grade_status"] == "PUBLISHED" and sid < 3:
            o["review_remark"] = None
        offering_by_status[o["grade_status"]] += 1

        for si, s in enumerate(students_in_class):
            enrollment_id += 1
            enrollment_rows.append((enrollment_id, o["id"], s["id"], datetime.combine(sem["start_date"], datetime.min.time()) + timedelta(hours=8, minutes=30) + timedelta(minutes=o["id"] % 40)))
            grade_id += 1
            local_seed = RNG_SEED + o["id"] * 1009 + s["id"] * 37
            local_rng = random.Random(local_seed)
            generate = True
            if mode == "BLANK":
                generate = False
            elif mode == "PARTIAL" and si >= 6:
                generate = False
            if not generate:
                grade_rows.append((grade_id, o["id"], s["id"], None, None, None, None, None, None, None, None, None, None))
                continue
            ease = 2.0 if course["category"] in ("CHECK", "PRACTICE") else 0.0
            # 混合分布：少数学生处于学业困难区间，形成真实的补考/学业预警样本。
            weak = local_rng.random() < 0.085
            if weak:
                ability = 54.0 + local_rng.gauss(0, 7.0) + ease * 0.3
                usual_center = 78.0 + local_rng.gauss(0, 5.0)
            else:
                ability = 77.0 + local_rng.gauss(0, 7.5) + ease
                usual_center = 85.5 + local_rng.gauss(0, 4.0)
            uw, mw, fw = course["usual_weight"], course["midterm_weight"], course["final_weight"]
            usual = clamp_score(usual_center) if uw > 0 else None
            midterm = clamp_score(local_rng.gauss(ability - 1.0, 8.0)) if mw > 0 else None
            final = clamp_score(local_rng.gauss(ability, 8.5)) if fw > 0 else None
            total_val = None
            if (uw == 0 or usual is not None) and (mw == 0 or midterm is not None) and (fw == 0 or final is not None):
                weighted = (usual or 0) * uw + (midterm or 0) * mw + (final or 0) * fw
                total_val = float(round2(Decimal(weighted) / Decimal(100)))
            gp, letter = grade_for(total_val)
            if total_val is not None:
                score_values.append(total_val)
            if mode == "FULL" and o["grade_status"] == "PUBLISHED" and sid == 3:
                updated_at = o["published_at"] - timedelta(hours=2)
            elif mode == "FULL" and o["grade_status"] == "SUBMITTED":
                updated_at = o["submitted_at"] - timedelta(hours=2)
            elif mode == "FULL":
                updated_at = datetime(2026, 12, 15, 16, 30, 0) + timedelta(days=o["id"] % 3)
            else:
                updated_at = datetime(2026, 12, 19, 15, 20, 0) + timedelta(minutes=o["id"])
            grade_submitted_at = None
            if o["grade_status"] in ("SUBMITTED", "PUBLISHED") and total_val is not None:
                grade_submitted_at = o["submitted_at"]
            grade_rows.append((
                grade_id, o["id"], s["id"], usual, midterm, final, total_val, gp, letter, None,
                (2 + teacher["id"]) if any(v is not None for v in (usual, midterm, final)) else None, updated_at if any(v is not None for v in (usual, midterm, final)) else None,
                grade_submitted_at,
            ))

    # A few seeded audit records help the log page look alive on a fresh import.
    def add_log(user_id, module, action, detail, when, ip="10.20.16.8"):
        nonlocal log_id
        log_id += 1
        u = next(x for x in users if x["id"] == user_id)
        logs.append((log_id, u["id"], u["username"], u["role"], module, action, detail, ip, when))

    for l in [
        (1, "认证", "LOGIN", "用户登录系统", datetime(2026, 12, 20, 8, 32, 15)),
        (2, "认证", "LOGIN", "用户登录系统", datetime(2026, 12, 20, 9, 5, 40)),
        (2, "教学班", "CREATE_OFFERING", "批量创建 2026-2027-1 学期教学班", datetime(2026, 8, 25, 10, 0, 0)),
        (2, "基础数据", "UPDATE_SEMESTER", "将 2026-2027-1 设为当前学期", datetime(2026, 8, 25, 9, 0, 0)),
    ]:
        add_log(*l[:4], l[4])
    for o in offerings:
        if o["grade_status"] == "SUBMITTED":
            t_user = user_by_teacher[o["teacher_id"]]
            c = next(c for c in courses if c["id"] == o["course_id"])
            cg = next(c for c in classes if c["id"] == o["class_id"])
            add_log(t_user["id"], "成绩管理", "SUBMIT_GRADES", f"提交 {c['name']}（{cg['name']}）成绩，等待教务审核", o["submitted_at"] - timedelta(minutes=3), "10.20.16.%d" % (10 + o["teacher_id"]))
        elif o["grade_status"] == "PUBLISHED" and o["semester_id"] == 3:
            c = next(c for c in courses if c["id"] == o["course_id"])
            cg = next(c for c in classes if c["id"] == o["class_id"])
            add_log(2, "成绩管理", "REVIEW_APPROVE", f"审核通过并发布 {c['name']}（{cg['name']}）成绩", o["published_at"] + timedelta(minutes=2), "10.20.16.5")
    logs.sort(key=lambda x: x[8])
    for i, row in enumerate(logs, 1):
        logs[i - 1] = (i,) + row[1:]

    return {
        "majors": majors, "classes": classes, "students": students, "teachers": teachers, "users": users,
        "courses": courses, "semesters": semesters, "offerings": offerings, "enrollments": enrollment_rows,
        "grades": grade_rows, "logs": logs, "grade_id": grade_id, "enrollment_id": enrollment_id, "log_id": len(logs),
        "course_teacher": course_teacher, "student_by_class": student_by_class, "score_values": score_values,
    }


def to_seed_sql(data: dict, h2_sequences: bool) -> str:
    parts = ["-- 知行成绩 · 测试数据（确定性生成，勿手工修改；重新生成请运行 脚本/生成测试数据.py）\n"]
    parts.append("-- 账号、角色与全部业务记录（4 个专业、12 个班级、144 名学生、18 名教师、45 门课程、112 个教学班）\n\n")

    def block(title: str, table: str, cols: list[str], rows: list[tuple], batch: int = 40):
        parts.append(f"-- {title}\n")
        parts.append(insert_sql(table, cols, rows, batch))
        parts.append("\n")

    block("专业", "majors", ["id", "code", "name", "degree", "duration", "status", "created_at"],
          [(x["id"], x["code"], x["name"], x["degree"], x["duration"], x["status"], x["created_at"]) for x in data["majors"]], 20)
    block("行政班", "class_groups", ["id", "code", "name", "major_id", "grade_year", "counselor", "status", "created_at"],
          [(x["id"], x["code"], x["name"], x["major_id"], x["grade_year"], x["counselor"], x["status"], x["created_at"]) for x in data["classes"]], 20)
    block("学生", "students", ["id", "student_no", "name", "gender", "major_id", "class_id", "phone", "email", "status", "created_at"],
          [(x["id"], x["student_no"], x["name"], x["gender"], x["major_id"], x["class_id"], x["phone"], x["email"], x["status"], x["created_at"]) for x in data["students"]], 24)
    block("教师", "teachers", ["id", "teacher_no", "name", "gender", "title", "department", "email", "phone", "status", "created_at"],
          [(x["id"], x["teacher_no"], x["name"], x["gender"], x["title"], x["department"], x["email"], x["phone"], x["status"], x["created_at"]) for x in data["teachers"]], 24)
    block("系统账号（学生、教师账号在业务数据创建时同步生成）", "users",
          ["id", "username", "password_hash", "display_name", "role", "status", "student_id", "teacher_id", "last_login_at", "created_at"],
          [(x["id"], x["username"], x["password_hash"], x["display_name"], x["role"], x["status"], x["student_id"], x["teacher_id"], x["last_login_at"], x["created_at"]) for x in data["users"]], 24)
    block("课程", "courses", ["id", "code", "name", "category", "credits", "hours", "assessment_type", "department", "usual_weight", "midterm_weight", "final_weight", "status", "description", "created_at"],
          [(x["id"], x["code"], x["name"], x["category"], x["credits"], x["hours"], x["assessment_type"], x["department"], x["usual_weight"], x["midterm_weight"], x["final_weight"], x["status"], x["description"], x["created_at"]) for x in data["courses"]], 24)
    block("学期", "semesters", ["id", "code", "name", "academic_year", "term", "start_date", "end_date", "is_current", "status"],
          [(x["id"], x["code"], x["name"], x["academic_year"], x["term"], x["start_date"], x["end_date"], x["is_current"], x["status"]) for x in data["semesters"]], 20)
    block("教学班", "teaching_classes", ["id", "code", "semester_id", "course_id", "teacher_id", "class_id", "capacity", "weekday", "start_section", "end_section", "weeks", "classroom", "grade_status", "submitted_at", "published_at", "review_remark", "created_by", "created_at"],
          [(x["id"], x["code"], x["semester_id"], x["course_id"], x["teacher_id"], x["class_id"], x["capacity"], x["weekday"], x["start_section"], x["end_section"], x["weeks"], x["classroom"], x["grade_status"], x["submitted_at"], x["published_at"], x["review_remark"], x["created_by"], x["created_at"]) for x in data["offerings"]], 24)
    block("选课名单", "enrollments", ["id", "teaching_class_id", "student_id", "enrolled_at"], data["enrollments"], 60)
    block("成绩（含草稿、待审核、已发布及空白未录入记录）", "grades",
          ["id", "teaching_class_id", "student_id", "usual_score", "midterm_score", "final_score", "total_score", "grade_point", "letter_grade", "remark", "updated_by", "updated_at", "submitted_at"],
          data["grades"], 45)
    block("操作日志", "operation_logs", ["id", "user_id", "username", "role", "module", "action", "detail", "ip", "created_at"], data["logs"], 30)

    if h2_sequences:
        parts.append("-- H2 在显式插入主键后需要同步自增序列；MySQL 会随显式主键自动推进 AUTO_INCREMENT。\n")
        for table, max_id in [
            ("majors", len(data["majors"])), ("class_groups", len(data["classes"])), ("students", len(data["students"])),
            ("teachers", len(data["teachers"])), ("users", len(data["users"])), ("courses", len(data["courses"])),
            ("semesters", len(data["semesters"])), ("teaching_classes", len(data["offerings"])),
            ("enrollments", data["enrollment_id"]), ("grades", data["grade_id"]), ("operation_logs", data["log_id"]),
        ]:
            parts.append(f"ALTER TABLE {table} ALTER COLUMN id RESTART WITH {max_id + 1};\n")
    return "".join(parts)


def main():
    data = build()
    schema_sql = SCHEMA
    seed_mysql = to_seed_sql(data, False)
    seed_h2 = to_seed_sql(data, True)
    db_dir = ROOT / "数据库"
    resource_dir = ROOT / "后端/src/main/resources/db"
    db_dir.mkdir(parents=True, exist_ok=True)
    resource_dir.mkdir(parents=True, exist_ok=True)
    # 交付给 MySQL 的建表 / 测试数据脚本使用中文文件名。
    (db_dir / "建表语句.sql").write_text(schema_sql, encoding="utf-8")
    (db_dir / "测试数据.sql").write_text(seed_mysql, encoding="utf-8")
    # 后端资源用 Spring SQL init 约定的文件名；data.sql 仅比 MySQL 版本多出 H2 自增序列同步语句。
    (resource_dir / "schema.sql").write_text(schema_sql, encoding="utf-8")
    (resource_dir / "data.sql").write_text(seed_h2, encoding="utf-8")

    # Seed summary used by README and the report.
    statuses = Counter(o["grade_status"] for o in data["offerings"])
    current = [o for o in data["offerings"] if o["semester_id"] == 3]
    current_statuses = Counter(o["grade_status"] for o in current)
    course_by_id = {c["id"]: c for c in data["courses"]}
    class_by_id = {c["id"]: c for c in data["classes"]}
    teacher_courses = defaultdict(lambda: {"DRAFT": 0, "SUBMITTED": 0, "PUBLISHED": 0})
    for o in current:
        teacher_courses[o["teacher_id"]][o["grade_status"]] += 1
    teacher_candidates = []
    for tid in sorted(teacher_courses):
        st = teacher_courses[tid]
        if st["DRAFT"] >= 1 and st["SUBMITTED"] >= 1 and st["PUBLISHED"] >= 1:
            teacher_candidates.append(tid)
    current_published_by_student = Counter()
    current_by_id = {o["id"]: o for o in current}
    for g in data["grades"]:
        tc = current_by_id.get(g[1])
        if tc is not None and tc["grade_status"] == "PUBLISHED" and g[6] is not None:
            current_published_by_student[g[2]] += 1
    eligible_students = [s for s in data["students"] if current_published_by_student[s["id"]] >= 2]
    demo_student = eligible_students[0] if eligible_students else data["students"][0]
    student_courses = []
    grade_by_tc_student = {(g[1], g[2]): g for g in data["grades"]}
    for o in current:
        if o["class_id"] == demo_student["class_id"]:
            g = grade_by_tc_student[(o["id"], demo_student["id"])]
            student_courses.append({"course": course_by_id[o["course_id"]]["name"], "status": o["grade_status"], "total": g[6]})
    summary = {
        "counts": {
            "majors": len(data["majors"]), "classes": len(data["classes"]), "students": len(data["students"]),
            "teachers": len(data["teachers"]), "courses": len(data["courses"]), "semesters": len(data["semesters"]),
            "users": len(data["users"]), "offerings": len(data["offerings"]), "enrollments": len(data["enrollments"]),
            "grades": len(data["grades"]), "logs": len(data["logs"]),
        },
        "offering_status_all": dict(statuses),
        "offering_status_current": dict(current_statuses),
        "current_semester": data["semesters"][2]["name"],
        "teachers_with_all_three_statuses": [f"T{2000 + t}" for t in teacher_candidates],
        "suggested_demo_teacher": (f"T{2000 + teacher_candidates[0]}" if teacher_candidates else None),
        "suggested_demo_student": demo_student["student_no"],
        "suggested_demo_student_name": demo_student["name"],
        "demo_student_current_courses": student_courses,
        "score_average_all_generated": round(sum(data["score_values"]) / len(data["score_values"]), 2),
        "score_fail_count_all_generated": sum(1 for v in data["score_values"] if v < 60),
        "special_notes": "教师 T2005 拥有草稿（已录入一半）、待审核、已发布三种状态的教学班；演示学生可在当前学期查看已发布成绩和完整成绩单。",
    }
    (ROOT / "脚本/数据概览.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    for rel in ("数据库/建表语句.sql", "数据库/测试数据.sql", "后端/src/main/resources/db/schema.sql", "后端/src/main/resources/db/data.sql"):
        p = ROOT / rel
        print(f"{rel}: {p.stat().st_size / 1024:.1f} KiB")


if __name__ == "__main__":
    main()
