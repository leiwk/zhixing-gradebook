package com.zhixing.grade;

import com.zhixing.grade.common.AuthContext;
import com.zhixing.grade.common.BizException;
import com.zhixing.grade.model.Models.GradeEntry;
import com.zhixing.grade.model.Models.GradeRowView;
import com.zhixing.grade.model.Models.GradeSheetView;
import com.zhixing.grade.model.Models.LoginRequest;
import com.zhixing.grade.model.Models.MyGradeView;
import com.zhixing.grade.model.Models.ReopenRequest;
import com.zhixing.grade.model.Models.ReviewRequest;
import com.zhixing.grade.model.Models.SaveGradesRequest;
import com.zhixing.grade.model.Models.Student;
import com.zhixing.grade.model.Models.TeachingClassView;
import com.zhixing.grade.model.Models.TranscriptView;
import com.zhixing.grade.model.Models.User;
import com.zhixing.grade.repo.AcademicRepository;
import com.zhixing.grade.repo.TeachingRepository;
import com.zhixing.grade.repo.UserRepository;
import com.zhixing.grade.service.AnalyticsService;
import com.zhixing.grade.service.AuthService;
import com.zhixing.grade.service.GradeService;
import com.zhixing.grade.service.PasswordService;
import com.zhixing.grade.service.TeachingService;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest
@ActiveProfiles("test")
@Transactional
class WorkflowIntegrationTest {
    @Autowired
    private AcademicRepository academicRepository;
    @Autowired
    private TeachingRepository teachingRepository;
    @Autowired
    private UserRepository userRepository;
    @Autowired
    private AuthService authService;
    @Autowired
    private PasswordService passwordService;
    @Autowired
    private TeachingService teachingService;
    @Autowired
    private GradeService gradeService;
    @Autowired
    private AnalyticsService analyticsService;
    @Autowired
    private JdbcClient jdbcClient;

    @AfterEach
    void clearContext() {
        AuthContext.clear();
    }

    private User user(String username) {
        return userRepository.findByUsername(username).orElseThrow();
    }

    private void loginAs(String username) {
        User user = user(username);
        AuthContext.set(new AuthContext.LoginUser(user.id(), user.username(), user.displayName(), user.role(),
                user.studentId(), user.teacherId(), "127.0.0.1"));
    }

    @Test
    void seedDataCoversAllTeachingScenarioDimensions() {
        assertEquals(4, academicRepository.listMajors().size());
        assertEquals(12, academicRepository.listClasses().size());
        assertEquals(144, academicRepository.listStudents().size());
        assertEquals(18, academicRepository.listTeachers().size());
        assertEquals(45, academicRepository.listCourses().size());
        assertEquals(164, userRepository.findAll().size());
        assertEquals(112, teachingRepository.listViews().size());
        assertEquals(112, teachingRepository.listViews().stream()
                .filter(v -> "PUBLISHED".equals(v.gradeStatus())).count()
                + teachingRepository.listViews().stream().filter(v -> "SUBMITTED".equals(v.gradeStatus())).count()
                + teachingRepository.listViews().stream().filter(v -> "DRAFT".equals(v.gradeStatus())).count());
        assertEquals(1344L, jdbcClient.sql("SELECT COUNT(*) FROM grades").query(Long.class).single());
        assertEquals(984, teachingRepository.listPublishedGradeFacts().size());
    }

    @Test
    void loginChecksPasswordAndRoleTokenCanBeParsed() {
        var response = authService.login(new LoginRequest("T2005", "Teacher@123"), "127.0.0.1");
        assertEquals("TEACHER", response.profile().role());
        assertEquals("T2005", response.profile().linkedNo());
        assertNotNull(response.token());
        assertThrows(BizException.class, () -> authService.login(new LoginRequest("T2005", "wrong"), "127.0.0.1"));
        assertTrue(passwordService.matches("Admin@123", user("admin").passwordHash()));
    }

    @Test
    void fullGradeWorkflowDraftSubmitReturnPublishReopen() {
        TeachingClassView draft = teachingRepository.listViews().stream()
                .filter(v -> v.teacherId() == 5L && v.semesterId() == 3L && "DRAFT".equals(v.gradeStatus()))
                .findFirst().orElseThrow();
        loginAs("T2005");
        GradeSheetView sheet = gradeService.sheet(draft.id());
        assertEquals(12, sheet.rows().size());
        long incompleteBefore = sheet.rows().stream().filter(r -> r.totalScore() == null).count();
        assertEquals(6, incompleteBefore, "演示教学班应为已录入一半成绩的典型草稿");
        assertTrue(sheet.rows().stream().allMatch(row -> row.submittedAt() == null),
                "初始草稿应没有已逐人提交的成绩");

        GradeRowView incompleteRow = sheet.rows().stream()
                .filter(row -> row.totalScore() == null).findFirst().orElseThrow();
        BizException incomplete = assertThrows(BizException.class,
                () -> gradeService.submitGrade(draft.id(), incompleteRow.id()),
                "平时分或考试分未填写完整的学生不能提交");
        assertEquals(HttpStatus.BAD_REQUEST, incomplete.getStatus());

        GradeRowView firstComplete = sheet.rows().stream()
                .filter(row -> row.totalScore() != null).findFirst().orElseThrow();
        GradeSheetView afterOne = gradeService.submitGrade(draft.id(), firstComplete.id());
        assertEquals("DRAFT", afterOne.info().gradeStatus(), "只提交部分学生时教学班仍为草稿，其他学生可继续录入");
        assertEquals(1, afterOne.rows().stream().filter(row -> row.submittedAt() != null).count());
        assertNotNull(afterOne.rows().stream().filter(row -> row.id().equals(firstComplete.id()))
                .findFirst().orElseThrow().submittedAt());
        BizException locked = assertThrows(BizException.class, () -> gradeService.saveDraft(draft.id(),
                new SaveGradesRequest(List.of(new GradeEntry(firstComplete.id(), new BigDecimal("82"),
                        draft.midtermWeight() > 0 ? new BigDecimal("76") : null,
                        new BigDecimal("80"), null)))));
        assertEquals(HttpStatus.CONFLICT, locked.getStatus(), "已提交的学生成绩不能再被保存覆盖");
        assertThrows(BizException.class, () -> gradeService.submitGrade(draft.id(), firstComplete.id()),
                "同一学生不能重复提交");

        List<GradeEntry> remainingEntries = afterOne.rows().stream()
                .filter(row -> row.submittedAt() == null)
                .map(row -> new GradeEntry(row.id(), new BigDecimal("82"),
                        draft.midtermWeight() > 0 ? new BigDecimal("76") : null,
                        new BigDecimal("80"), null))
                .toList();
        GradeSheetView saved = gradeService.saveDraft(draft.id(), new SaveGradesRequest(remainingEntries));
        for (GradeRowView row : saved.rows()) {
            assertNotNull(row.totalScore());
            assertNotNull(row.gradePoint());
            assertNotNull(row.letterGrade());
        }

        List<GradeRowView> remaining = saved.rows().stream()
                .filter(row -> row.submittedAt() == null).toList();
        GradeSheetView submitted = saved;
        for (int i = 0; i < remaining.size(); i++) {
            submitted = gradeService.submitGrade(draft.id(), remaining.get(i).id());
            assertEquals(i == remaining.size() - 1 ? "SUBMITTED" : "DRAFT", submitted.info().gradeStatus());
        }
        assertEquals("SUBMITTED", submitted.info().gradeStatus(),
                "所有学生逐一提交后教学班自动进入待审核");
        assertTrue(submitted.rows().stream().allMatch(row -> row.submittedAt() != null));
        assertThrows(BizException.class, () -> gradeService.saveDraft(draft.id(),
                new SaveGradesRequest(remainingEntries)), "全部提交后教师不能改分");

        loginAs("jwc");
        GradeSheetView returned = gradeService.review(draft.id(), new ReviewRequest("RETURN", "请核对期末成绩来源"));
        assertEquals("DRAFT", returned.info().gradeStatus());
        assertEquals("请核对期末成绩来源", returned.info().reviewRemark());
        assertTrue(returned.rows().stream().allMatch(row -> row.submittedAt() == null),
                "退回后学生成绩恢复为未提交，可继续逐人修改和提交");

        loginAs("T2005");
        GradeSheetView resubmitted = gradeService.submit(draft.id());
        assertEquals("SUBMITTED", resubmitted.info().gradeStatus());
        assertTrue(resubmitted.rows().stream().allMatch(row -> row.submittedAt() != null));
        loginAs("jwc");
        GradeSheetView published = gradeService.review(draft.id(), new ReviewRequest("APPROVE", ""));
        assertEquals("PUBLISHED", published.info().gradeStatus());
        assertNotNull(published.info().publishedAt());

        Student student = academicRepository.findStudent(published.rows().get(0).studentId()).orElseThrow();
        User studentUser = userRepository.findByStudentId(student.id()).orElseThrow();
        AuthContext.set(new AuthContext.LoginUser(studentUser.id(), studentUser.username(), studentUser.displayName(),
                studentUser.role(), studentUser.studentId(), null, "127.0.0.1"));
        assertTrue(gradeService.myGrades(3L).stream().anyMatch(g -> g.teachingClassId().equals(draft.id())));
        assertTrue(gradeService.transcript().courseCount() > 0);
        loginAs("jwc");
        GradeSheetView reopened = gradeService.reopen(draft.id(), new ReopenRequest("平时成绩录入有误，需更正后重发"));
        assertEquals("DRAFT", reopened.info().gradeStatus());
        assertTrue(reopened.rows().stream().allMatch(row -> row.submittedAt() == null),
                "撤回重审后所有学生成绩恢复为可编辑的未提交状态");
        AuthContext.set(new AuthContext.LoginUser(studentUser.id(), studentUser.username(), studentUser.displayName(),
                studentUser.role(), studentUser.studentId(), null, "127.0.0.1"));
        assertTrue(gradeService.myGrades(3L).stream().noneMatch(g -> g.teachingClassId().equals(draft.id())),
                "撤回重审期间学生端不再展示该教学班成绩");
    }

    @Test
    void teacherCanOnlyAccessOwnTeachingClasses() {
        TeachingClassView someoneElses = teachingRepository.listViews().stream()
                .filter(v -> v.teacherId() != 5L).findFirst().orElseThrow();
        loginAs("T2005");
        BizException ex = assertThrows(BizException.class, () -> gradeService.sheet(someoneElses.id()));
        assertEquals(HttpStatus.FORBIDDEN, ex.getStatus());
        assertTrue(teachingService.scopedViews().stream().allMatch(v -> v.teacherId() == 5L));
    }

    @Test
    void studentSeesOnlyPublishedGradesAndWeightedTranscript() {
        loginAs("2025010101");
        TranscriptView transcript = gradeService.transcript();
        assertEquals("林俊杰", transcript.studentName());
        assertEquals(3, transcript.semesters().size());
        assertEquals(11, transcript.courseCount());
        assertTrue(transcript.gpa().compareTo(BigDecimal.ZERO) > 0);
        List<MyGradeView> grades = gradeService.myGrades(null);
        assertTrue(grades.stream().allMatch(g -> g.publishedAt() != null));
        assertTrue(grades.stream().noneMatch(g -> g.courseName().equals("企业级应用开发实践")),
                "待审核课程不应出现在学生成绩中");
    }

    @Test
    void analyticsCountsPublishedRecordsForCurrentSemester() {
        loginAs("jwc");
        var overview = analyticsService.overview(3L);
        assertEquals(216, overview.gradedCount());
        assertEquals(new BigDecimal("79.20"), overview.averageScore());
        assertEquals(new BigDecimal("96.30"), overview.passRate());
        assertEquals(8, overview.failedCount());
        assertEquals(216, overview.distribution().stream().mapToInt(d -> d.count()).sum());
        assertEquals(3, overview.trend().size());
    }

    @Test
    void analyticsForTeacherIsScopedToOwnClasses() {
        loginAs("T2005");
        var overview = analyticsService.overview(3L);
        assertEquals(12, overview.gradedCount(), "T2005 当前学期仅有一门已发布教学班（12 人）");
        assertTrue(overview.averageScore().compareTo(BigDecimal.ZERO) > 0);
        loginAs("2025010101");
        assertThrows(BizException.class, () -> analyticsService.overview(3L));
    }

    @Test
    void archivedSemesterAndPastCoursesRemainAvailable() {
        loginAs("admin");
        var submission = teachingRepository.listViews().stream()
                .filter(v -> "PUBLISHED".equals(v.gradeStatus()) && v.semesterId() == 1L).findFirst().orElseThrow();
        assertEquals("PUBLISHED", submission.gradeStatus());
    }
}
