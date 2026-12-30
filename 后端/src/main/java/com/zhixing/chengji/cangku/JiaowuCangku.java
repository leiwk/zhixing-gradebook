package com.zhixing.chengji.cangku;

import com.zhixing.chengji.moxing.ShujuMoxing.ClassGroup;
import com.zhixing.chengji.moxing.ShujuMoxing.ClassRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.Course;
import com.zhixing.chengji.moxing.ShujuMoxing.CourseRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.Major;
import com.zhixing.chengji.moxing.ShujuMoxing.MajorRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.Semester;
import com.zhixing.chengji.moxing.ShujuMoxing.SemesterRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.Student;
import com.zhixing.chengji.moxing.ShujuMoxing.StudentRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.Teacher;
import com.zhixing.chengji.moxing.ShujuMoxing.TeacherRequest;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public class JiaowuCangku {
    private static final RowMapper<Major> MAJOR = (rs, n) -> new Major(
            rs.getLong("id"), rs.getString("code"), rs.getString("name"), rs.getString("degree"),
            rs.getInt("duration"), rs.getString("status"), ShujukuHang.dateTime(rs, "created_at"));
    private static final RowMapper<ClassGroup> CLASS_GROUP = (rs, n) -> new ClassGroup(
            rs.getLong("id"), rs.getString("code"), rs.getString("name"), rs.getLong("major_id"),
            rs.getInt("grade_year"), rs.getString("counselor"), rs.getString("status"),
            ShujukuHang.dateTime(rs, "created_at"));
    private static final RowMapper<Student> STUDENT = (rs, n) -> new Student(
            rs.getLong("id"), rs.getString("student_no"), rs.getString("name"), rs.getString("gender"),
            rs.getLong("major_id"), rs.getLong("class_id"), rs.getString("phone"), rs.getString("email"),
            rs.getString("status"), ShujukuHang.dateTime(rs, "created_at"));
    private static final RowMapper<Teacher> TEACHER = (rs, n) -> new Teacher(
            rs.getLong("id"), rs.getString("teacher_no"), rs.getString("name"), rs.getString("gender"),
            rs.getString("title"), rs.getString("department"), rs.getString("email"), rs.getString("phone"),
            rs.getString("status"), ShujukuHang.dateTime(rs, "created_at"));
    private static final RowMapper<Course> COURSE = (rs, n) -> new Course(
            rs.getLong("id"), rs.getString("code"), rs.getString("name"), rs.getString("category"),
            rs.getBigDecimal("credits"), rs.getInt("hours"), rs.getString("assessment_type"),
            rs.getString("department"), rs.getInt("usual_weight"), rs.getInt("midterm_weight"),
            rs.getInt("final_weight"), rs.getString("status"), rs.getString("description"),
            ShujukuHang.dateTime(rs, "created_at"));
    private static final RowMapper<Semester> SEMESTER = (rs, n) -> new Semester(
            rs.getLong("id"), rs.getString("code"), rs.getString("name"), rs.getString("academic_year"),
            rs.getInt("term"), ShujukuHang.date(rs, "start_date"), ShujukuHang.date(rs, "end_date"),
            rs.getBoolean("is_current"), rs.getString("status"));

    private final JdbcClient jdbc;

    public JiaowuCangku(JdbcClient jdbc) {
        this.jdbc = jdbc;
    }

    // ---------------------------------------------------------------- majors
    public List<Major> listMajors() {
        return jdbc.sql("SELECT * FROM majors ORDER BY code").query(MAJOR).list();
    }

    public Optional<Major> findMajor(long id) {
        return jdbc.sql("SELECT * FROM majors WHERE id = ?").param(id).query(MAJOR).optional();
    }

    public Optional<Major> findMajorByCode(String code) {
        return jdbc.sql("SELECT * FROM majors WHERE code = ?").param(code).query(MAJOR).optional();
    }

    public long insertMajor(MajorRequest r) {
        return ShujukuHang.insert(jdbc,
                "INSERT INTO majors (code, name, degree, duration, status) VALUES (?, ?, ?, ?, 'ACTIVE')",
                r.code(), r.name(), r.degree(), r.duration());
    }

    public void updateMajor(long id, MajorRequest r) {
        jdbc.sql("UPDATE majors SET code = ?, name = ?, degree = ?, duration = ? WHERE id = ?")
                .params(r.code(), r.name(), r.degree(), r.duration(), id).update();
    }

    public void deleteMajor(long id) {
        jdbc.sql("DELETE FROM majors WHERE id = ?").param(id).update();
    }

    public long countClassesByMajor(long id) {
        return jdbc.sql("SELECT COUNT(*) FROM class_groups WHERE major_id = ?").param(id).query(Long.class).single();
    }

    // ---------------------------------------------------------------- classes
    public List<ClassGroup> listClasses() {
        return jdbc.sql("SELECT * FROM class_groups ORDER BY grade_year DESC, code").query(CLASS_GROUP).list();
    }

    public Optional<ClassGroup> findClass(long id) {
        return jdbc.sql("SELECT * FROM class_groups WHERE id = ?").param(id).query(CLASS_GROUP).optional();
    }

    public Optional<ClassGroup> findClassByCode(String code) {
        return jdbc.sql("SELECT * FROM class_groups WHERE code = ?").param(code).query(CLASS_GROUP).optional();
    }

    public long insertClass(ClassRequest r) {
        return ShujukuHang.insert(jdbc,
                "INSERT INTO class_groups (code, name, major_id, grade_year, counselor, status) VALUES (?, ?, ?, ?, ?, 'ACTIVE')",
                r.code(), r.name(), r.majorId(), r.gradeYear(), r.counselor());
    }

    public void updateClass(long id, ClassRequest r) {
        jdbc.sql("UPDATE class_groups SET code = ?, name = ?, major_id = ?, grade_year = ?, counselor = ? WHERE id = ?")
                .params(r.code(), r.name(), r.majorId(), r.gradeYear(), r.counselor(), id).update();
    }

    public void deleteClass(long id) {
        jdbc.sql("DELETE FROM class_groups WHERE id = ?").param(id).update();
    }

    public long countStudentsByClass(long id) {
        return jdbc.sql("SELECT COUNT(*) FROM students WHERE class_id = ?").param(id).query(Long.class).single();
    }

    // ---------------------------------------------------------------- students
    public List<Student> listStudents() {
        return jdbc.sql("SELECT * FROM students ORDER BY student_no").query(STUDENT).list();
    }

    public Optional<Student> findStudent(long id) {
        return jdbc.sql("SELECT * FROM students WHERE id = ?").param(id).query(STUDENT).optional();
    }

    public Optional<Student> findStudentByNo(String studentNo) {
        return jdbc.sql("SELECT * FROM students WHERE student_no = ?").param(studentNo).query(STUDENT).optional();
    }

    public long insertStudent(StudentRequest r) {
        return ShujukuHang.insert(jdbc,
                "INSERT INTO students (student_no, name, gender, major_id, class_id, phone, email, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                r.studentNo(), r.name(), r.gender(), r.majorId(), r.classId(), r.phone(), r.email(), r.status());
    }

    public void updateStudent(long id, StudentRequest r) {
        jdbc.sql("UPDATE students SET student_no = ?, name = ?, gender = ?, major_id = ?, class_id = ?, phone = ?, email = ?, status = ? WHERE id = ?")
                .params(r.studentNo(), r.name(), r.gender(), r.majorId(), r.classId(), r.phone(), r.email(),
                        r.status(), id).update();
    }

    public void deleteStudent(long id) {
        jdbc.sql("DELETE FROM students WHERE id = ?").param(id).update();
    }

    public void updateStudentStatus(long id, String status) {
        jdbc.sql("UPDATE students SET status = ? WHERE id = ?").params(status, id).update();
    }

    // ---------------------------------------------------------------- teachers
    public List<Teacher> listTeachers() {
        return jdbc.sql("SELECT * FROM teachers ORDER BY teacher_no").query(TEACHER).list();
    }

    public Optional<Teacher> findTeacher(long id) {
        return jdbc.sql("SELECT * FROM teachers WHERE id = ?").param(id).query(TEACHER).optional();
    }

    public Optional<Teacher> findTeacherByNo(String teacherNo) {
        return jdbc.sql("SELECT * FROM teachers WHERE teacher_no = ?").param(teacherNo).query(TEACHER).optional();
    }

    public long insertTeacher(TeacherRequest r) {
        return ShujukuHang.insert(jdbc,
                "INSERT INTO teachers (teacher_no, name, gender, title, department, email, phone, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                r.teacherNo(), r.name(), r.gender(), r.title(), r.department(), r.email(), r.phone(), r.status());
    }

    public void updateTeacher(long id, TeacherRequest r) {
        jdbc.sql("UPDATE teachers SET teacher_no = ?, name = ?, gender = ?, title = ?, department = ?, email = ?, phone = ?, status = ? WHERE id = ?")
                .params(r.teacherNo(), r.name(), r.gender(), r.title(), r.department(), r.email(), r.phone(),
                        r.status(), id).update();
    }

    public void deleteTeacher(long id) {
        jdbc.sql("DELETE FROM teachers WHERE id = ?").param(id).update();
    }

    // ---------------------------------------------------------------- courses
    public List<Course> listCourses() {
        return jdbc.sql("SELECT * FROM courses ORDER BY code").query(COURSE).list();
    }

    public Optional<Course> findCourse(long id) {
        return jdbc.sql("SELECT * FROM courses WHERE id = ?").param(id).query(COURSE).optional();
    }

    public Optional<Course> findCourseByCode(String code) {
        return jdbc.sql("SELECT * FROM courses WHERE code = ?").param(code).query(COURSE).optional();
    }

    public long insertCourse(CourseRequest r) {
        return ShujukuHang.insert(jdbc,
                "INSERT INTO courses (code, name, category, credits, hours, assessment_type, department, usual_weight, midterm_weight, final_weight, status, description) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'ACTIVE', ?)",
                r.code(), r.name(), r.category(), r.credits(), r.hours(), r.assessmentType(), r.department(),
                r.usualWeight(), r.midtermWeight(), r.finalWeight(), r.description());
    }

    public void updateCourse(long id, CourseRequest r) {
        jdbc.sql("UPDATE courses SET code = ?, name = ?, category = ?, credits = ?, hours = ?, assessment_type = ?, department = ?, usual_weight = ?, midterm_weight = ?, final_weight = ?, description = ? WHERE id = ?")
                .params(r.code(), r.name(), r.category(), r.credits(), r.hours(), r.assessmentType(), r.department(),
                        r.usualWeight(), r.midtermWeight(), r.finalWeight(), r.description(), id).update();
    }

    public void deleteCourse(long id) {
        jdbc.sql("DELETE FROM courses WHERE id = ?").param(id).update();
    }

    // ---------------------------------------------------------------- semesters
    public List<Semester> listSemesters() {
        return jdbc.sql("SELECT * FROM semesters ORDER BY start_date DESC").query(SEMESTER).list();
    }

    public Optional<Semester> findSemester(long id) {
        return jdbc.sql("SELECT * FROM semesters WHERE id = ?").param(id).query(SEMESTER).optional();
    }

    public Optional<Semester> findSemesterByCode(String code) {
        return jdbc.sql("SELECT * FROM semesters WHERE code = ?").param(code).query(SEMESTER).optional();
    }

    public long insertSemester(SemesterRequest r) {
        return ShujukuHang.insert(jdbc,
                "INSERT INTO semesters (code, name, academic_year, term, start_date, end_date, is_current, status) VALUES (?, ?, ?, ?, ?, ?, FALSE, ?)",
                r.code(), r.name(), r.academicYear(), r.term(), r.startDate(), r.endDate(), r.status());
    }

    public void updateSemester(long id, SemesterRequest r) {
        jdbc.sql("UPDATE semesters SET code = ?, name = ?, academic_year = ?, term = ?, start_date = ?, end_date = ?, status = ? WHERE id = ?")
                .params(r.code(), r.name(), r.academicYear(), r.term(), r.startDate(), r.endDate(), r.status(), id).update();
    }

    public void deleteSemester(long id) {
        jdbc.sql("DELETE FROM semesters WHERE id = ?").param(id).update();
    }

    public void clearCurrentSemesters() {
        jdbc.sql("UPDATE semesters SET is_current = FALSE").update();
    }

    public void setCurrentSemester(long id) {
        jdbc.sql("UPDATE semesters SET is_current = TRUE WHERE id = ?").param(id).update();
    }
}
