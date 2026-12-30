package com.zhixing.chengji.cangku;

import com.zhixing.chengji.gonggong.ChengjiJisuanqi;
import com.zhixing.chengji.moxing.ShujuMoxing.GradeEntry;
import com.zhixing.chengji.moxing.ShujuMoxing.GradeFact;
import com.zhixing.chengji.moxing.ShujuMoxing.GradeRowView;
import com.zhixing.chengji.moxing.ShujuMoxing.MyGradeView;
import com.zhixing.chengji.moxing.ShujuMoxing.TeachingClassRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.TeachingClassView;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

@Repository
public class JiaoxueCangku {
    private static final String VIEW_SELECT = """
            SELECT tc.id, tc.code, tc.semester_id, sem.name AS semester_name, sem.code AS semester_code,
                   tc.course_id, co.code AS course_code, co.name AS course_name, co.category AS course_category,
                   co.credits, co.assessment_type, co.usual_weight, co.midterm_weight, co.final_weight,
                   tc.teacher_id, te.name AS teacher_name, te.teacher_no,
                   tc.class_id, cg.name AS class_name, cg.code AS class_code, cg.major_id, ma.name AS major_name,
                   tc.capacity, tc.weekday, tc.start_section, tc.end_section, tc.weeks, tc.classroom,
                   tc.grade_status, tc.submitted_at, tc.published_at, tc.review_remark,
                   (SELECT COUNT(*) FROM enrollments en WHERE en.teaching_class_id = tc.id) AS enrolled_count,
                   (SELECT COUNT(*) FROM grades gr WHERE gr.teaching_class_id = tc.id AND gr.total_score IS NOT NULL) AS entered_count,
                   tc.created_by, tc.created_at
            FROM teaching_classes tc
            JOIN semesters sem ON sem.id = tc.semester_id
            JOIN courses co ON co.id = tc.course_id
            JOIN teachers te ON te.id = tc.teacher_id
            JOIN class_groups cg ON cg.id = tc.class_id
            JOIN majors ma ON ma.id = cg.major_id
            """;

    private static final RowMapper<TeachingClassView> VIEW = (rs, n) -> new TeachingClassView(
            rs.getLong("id"), rs.getString("code"), rs.getLong("semester_id"), rs.getString("semester_name"),
            rs.getString("semester_code"), rs.getLong("course_id"), rs.getString("course_code"),
            rs.getString("course_name"), rs.getString("course_category"), rs.getBigDecimal("credits"),
            rs.getString("assessment_type"), rs.getInt("usual_weight"), rs.getInt("midterm_weight"),
            rs.getInt("final_weight"), rs.getLong("teacher_id"), rs.getString("teacher_name"),
            rs.getString("teacher_no"), rs.getLong("class_id"), rs.getString("class_name"),
            rs.getString("class_code"), rs.getLong("major_id"), rs.getString("major_name"),
            rs.getInt("capacity"), rs.getInt("weekday"), rs.getInt("start_section"), rs.getInt("end_section"),
            rs.getString("weeks"), rs.getString("classroom"), rs.getString("grade_status"),
            ShujukuHang.dateTime(rs, "submitted_at"), ShujukuHang.dateTime(rs, "published_at"),
            rs.getString("review_remark"), rs.getInt("enrolled_count"), rs.getInt("entered_count"),
            ShujukuHang.nullableLong(rs, "created_by"), ShujukuHang.dateTime(rs, "created_at"));

    private static final RowMapper<GradeRowView> GRADE_ROW = (rs, n) -> new GradeRowView(
            rs.getLong("id"), rs.getLong("student_id"), rs.getString("student_no"), rs.getString("student_name"),
            rs.getBigDecimal("usual_score"), rs.getBigDecimal("midterm_score"), rs.getBigDecimal("final_score"),
            rs.getBigDecimal("total_score"), rs.getBigDecimal("grade_point"), rs.getString("letter_grade"),
            rs.getString("remark"), ShujukuHang.dateTime(rs, "updated_at"), ShujukuHang.dateTime(rs, "submitted_at"));

    private static final RowMapper<MyGradeView> MY_GRADE = (rs, n) -> new MyGradeView(
            rs.getLong("id"), rs.getLong("tc_id"), rs.getString("course_code"), rs.getString("course_name"),
            rs.getString("category"), rs.getBigDecimal("credits"), rs.getString("teacher_name"),
            rs.getLong("semester_id"), rs.getString("semester_code"), rs.getString("semester_name"),
            rs.getBigDecimal("usual_score"), rs.getBigDecimal("midterm_score"), rs.getBigDecimal("final_score"),
            rs.getBigDecimal("total_score"), rs.getBigDecimal("grade_point"), rs.getString("letter_grade"),
            rs.getString("remark"), ShujukuHang.dateTime(rs, "published_at"), rs.getInt("usual_weight"),
            rs.getInt("midterm_weight"), rs.getInt("final_weight"));

    private static final RowMapper<GradeFact> GRADE_FACT = (rs, n) -> new GradeFact(
            rs.getLong("grade_id"), rs.getLong("teaching_class_id"), rs.getLong("student_id"),
            rs.getLong("semester_id"), rs.getLong("course_id"), rs.getLong("class_id"), rs.getLong("teacher_id"),
            rs.getBigDecimal("total_score"), rs.getBigDecimal("grade_point"), rs.getBigDecimal("credits"));

    private final JdbcClient jdbc;

    public JiaoxueCangku(JdbcClient jdbc) {
        this.jdbc = jdbc;
    }

    public List<TeachingClassView> listViews() {
        return jdbc.sql(VIEW_SELECT + " ORDER BY sem.start_date DESC, tc.weekday, tc.start_section, tc.code")
                .query(VIEW).list();
    }

    public Optional<TeachingClassView> findView(long id) {
        return jdbc.sql(VIEW_SELECT + " WHERE tc.id = ?").param(id).query(VIEW).optional();
    }

    public long insert(TeachingClassRequest r, String code, Long createdBy) {
        return ShujukuHang.insert(jdbc,
                "INSERT INTO teaching_classes (code, semester_id, course_id, teacher_id, class_id, capacity, weekday, start_section, end_section, weeks, classroom, grade_status, created_by) "
                        + "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'DRAFT', ?)",
                code, r.semesterId(), r.courseId(), r.teacherId(), r.classId(), r.capacity(), r.weekday(),
                r.startSection(), r.endSection(), r.weeks(), r.classroom(), createdBy);
    }

    public void updateArrangement(long id, TeachingClassRequest r) {
        jdbc.sql("UPDATE teaching_classes SET teacher_id = ?, capacity = ?, weekday = ?, start_section = ?, end_section = ?, weeks = ?, classroom = ? WHERE id = ?")
                .params(r.teacherId(), r.capacity(), r.weekday(), r.startSection(), r.endSection(), r.weeks(),
                        r.classroom(), id).update();
    }

    public void delete(long id) {
        jdbc.sql("DELETE FROM teaching_classes WHERE id = ?").param(id).update();
    }

    public boolean codeExists(String code) {
        return jdbc.sql("SELECT COUNT(*) FROM teaching_classes WHERE code = ?").param(code)
                .query(Long.class).single() > 0;
    }

    public void enrollStudent(long teachingClassId, long studentId, LocalDateTime now) {
        jdbc.sql("INSERT INTO enrollments (teaching_class_id, student_id, enrolled_at) VALUES (?, ?, ?)")
                .params(teachingClassId, studentId, now).update();
        jdbc.sql("INSERT INTO grades (teaching_class_id, student_id) VALUES (?, ?)")
                .params(teachingClassId, studentId).update();
    }

    public long countEnrollmentsByStudent(long studentId) {
        return jdbc.sql("SELECT COUNT(*) FROM enrollments WHERE student_id = ?").param(studentId)
                .query(Long.class).single();
    }

    public long countEnteredGrades(long teachingClassId) {
        return jdbc.sql("SELECT COUNT(*) FROM grades WHERE teaching_class_id = ? AND (usual_score IS NOT NULL OR midterm_score IS NOT NULL OR final_score IS NOT NULL OR total_score IS NOT NULL)")
                .param(teachingClassId).query(Long.class).single();
    }

    public List<GradeRowView> listGradeRows(long teachingClassId) {
        return jdbc.sql("""
                        SELECT g.id, g.student_id, s.student_no, s.name AS student_name,
                               g.usual_score, g.midterm_score, g.final_score, g.total_score,
                               g.grade_point, g.letter_grade, g.remark, g.updated_at, g.submitted_at
                        FROM grades g JOIN students s ON s.id = g.student_id
                        WHERE g.teaching_class_id = ? ORDER BY s.student_no
                        """).param(teachingClassId).query(GRADE_ROW).list();
    }

    public int updateGrade(long teachingClassId, long gradeId, BigDecimal usual, BigDecimal midterm,
                           BigDecimal finalScore, ChengjiJisuanqi.Outcome outcome, String remark,
                           Long userId, LocalDateTime now) {
        BigDecimal total = outcome == null ? null : outcome.totalScore();
        BigDecimal point = outcome == null ? null : outcome.gradePoint();
        String letter = outcome == null ? null : outcome.letterGrade();
        return jdbc.sql("""
                        UPDATE grades SET usual_score = ?, midterm_score = ?, final_score = ?, total_score = ?,
                               grade_point = ?, letter_grade = ?, remark = ?, updated_by = ?, updated_at = ?
                        WHERE id = ? AND teaching_class_id = ? AND submitted_at IS NULL
                        """).params(usual, midterm, finalScore, total, point, letter, remark, userId, now,
                        gradeId, teachingClassId).update();
    }

    public void markSubmitted(long id, LocalDateTime now) {
        jdbc.sql("UPDATE teaching_classes SET grade_status = 'SUBMITTED', submitted_at = ?, published_at = NULL, review_remark = NULL WHERE id = ?")
                .params(now, id).update();
    }

    /** 提交一名学生的成绩；只有尚未提交过的成绩行会被更新。 */
    public int markGradeSubmitted(long teachingClassId, long gradeId, LocalDateTime now) {
        return jdbc.sql("UPDATE grades SET submitted_at = ? WHERE id = ? AND teaching_class_id = ? AND submitted_at IS NULL")
                .params(now, gradeId, teachingClassId).update();
    }

    public long countUnsubmittedGrades(long teachingClassId) {
        return jdbc.sql("SELECT COUNT(*) FROM grades WHERE teaching_class_id = ? AND submitted_at IS NULL")
                .param(teachingClassId).query(Long.class).single();
    }

    /** 教务退回或撤回后，所有学生成绩恢复为可编辑状态，需重新逐人提交。 */
    public void clearGradeSubmissions(long teachingClassId) {
        jdbc.sql("UPDATE grades SET submitted_at = NULL WHERE teaching_class_id = ?")
                .param(teachingClassId).update();
    }

    public void markPublished(long id, LocalDateTime now) {
        jdbc.sql("UPDATE teaching_classes SET grade_status = 'PUBLISHED', published_at = ?, review_remark = NULL WHERE id = ?")
                .params(now, id).update();
    }

    public void markReturned(long id, String remark) {
        jdbc.sql("UPDATE teaching_classes SET grade_status = 'DRAFT', submitted_at = NULL, published_at = NULL, review_remark = ? WHERE id = ?")
                .params(remark, id).update();
    }

    public void markReopened(long id, String remark) {
        jdbc.sql("UPDATE teaching_classes SET grade_status = 'DRAFT', submitted_at = NULL, published_at = NULL, review_remark = ? WHERE id = ?")
                .params(remark, id).update();
    }

    public List<MyGradeView> listStudentPublishedGrades(long studentId) {
        return jdbc.sql("""
                        SELECT g.id, g.usual_score, g.midterm_score, g.final_score, g.total_score, g.grade_point,
                               g.letter_grade, g.remark, tc.id AS tc_id, tc.published_at,
                               co.code AS course_code, co.name AS course_name, co.category, co.credits,
                               co.usual_weight, co.midterm_weight, co.final_weight,
                               te.name AS teacher_name, sem.id AS semester_id, sem.code AS semester_code,
                               sem.name AS semester_name
                        FROM grades g
                        JOIN teaching_classes tc ON tc.id = g.teaching_class_id
                        JOIN courses co ON co.id = tc.course_id
                        JOIN teachers te ON te.id = tc.teacher_id
                        JOIN semesters sem ON sem.id = tc.semester_id
                        WHERE g.student_id = ? AND tc.grade_status = 'PUBLISHED' AND g.total_score IS NOT NULL
                        ORDER BY sem.start_date DESC, co.code
                        """).param(studentId).query(MY_GRADE).list();
    }

    public List<GradeFact> listPublishedGradeFacts() {
        return jdbc.sql("""
                        SELECT g.id AS grade_id, g.teaching_class_id, g.student_id, tc.semester_id,
                               tc.course_id, tc.class_id, tc.teacher_id, g.total_score, g.grade_point, co.credits
                        FROM grades g
                        JOIN teaching_classes tc ON tc.id = g.teaching_class_id
                        JOIN courses co ON co.id = tc.course_id
                        WHERE tc.grade_status = 'PUBLISHED' AND g.total_score IS NOT NULL
                        """).query(GRADE_FACT).list();
    }
}
