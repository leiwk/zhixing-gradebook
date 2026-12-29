package com.zhixing.grade.service;

import com.zhixing.grade.common.AuthContext;
import com.zhixing.grade.common.BizException;
import com.zhixing.grade.common.ScoreCalculator;
import com.zhixing.grade.model.Models.ClassGroup;
import com.zhixing.grade.model.Models.GradeEntry;
import com.zhixing.grade.model.Models.GradeRowView;
import com.zhixing.grade.model.Models.GradeSheetView;
import com.zhixing.grade.model.Models.Major;
import com.zhixing.grade.model.Models.MyGradeView;
import com.zhixing.grade.model.Models.ReopenRequest;
import com.zhixing.grade.model.Models.ReviewRequest;
import com.zhixing.grade.model.Models.SaveGradesRequest;
import com.zhixing.grade.model.Models.Student;
import com.zhixing.grade.model.Models.TeachingClassView;
import com.zhixing.grade.model.Models.TranscriptSemester;
import com.zhixing.grade.model.Models.TranscriptView;
import com.zhixing.grade.repo.AcademicRepository;
import com.zhixing.grade.repo.TeachingRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;

@Service
public class GradeService {
    private final TeachingRepository teachingRepository;
    private final AcademicRepository academicRepository;
    private final TeachingService teachingService;
    private final AuditService auditService;

    public GradeService(TeachingRepository teachingRepository, AcademicRepository academicRepository,
                        TeachingService teachingService, AuditService auditService) {
        this.teachingRepository = teachingRepository;
        this.academicRepository = academicRepository;
        this.teachingService = teachingService;
        this.auditService = auditService;
    }

    public GradeSheetView sheet(long id) {
        AuthContext.LoginUser user = AuthContext.require();
        if ("STUDENT".equals(user.role())) {
            throw BizException.forbidden("学生不能查看教学班成绩录入表");
        }
        TeachingClassView tc = teachingService.requireVisible(id);
        if ("TEACHER".equals(user.role()) && !tc.teacherId().equals(user.teacherId())) {
            throw BizException.forbidden("只能查看本人任教教学班的成绩");
        }
        return new GradeSheetView(tc, teachingRepository.listGradeRows(id));
    }

    @Transactional
    public GradeSheetView saveDraft(long id, SaveGradesRequest request) {
        AuthContext.LoginUser user = AuthContext.require();
        if (!"TEACHER".equals(user.role())) {
            throw BizException.forbidden("只有授课教师可以录入成绩");
        }
        TeachingClassView tc = teachingService.requireVisible(id);
        if (!"DRAFT".equals(tc.gradeStatus())) {
            throw BizException.conflict("当前教学班不在草稿状态，不能修改成绩");
        }
        Map<Long, GradeRowView> rowMap = teachingRepository.listGradeRows(id).stream()
                .collect(Collectors.toMap(GradeRowView::id, Function.identity()));
        Set<Long> seen = new HashSet<>();
        LocalDateTime now = LocalDateTime.now();
        for (GradeEntry entry : request.entries()) {
            if (!seen.add(entry.gradeId())) {
                throw BizException.badRequest("成绩列表中存在重复记录");
            }
            if (!rowMap.containsKey(entry.gradeId())) {
                throw BizException.badRequest("成绩记录不属于当前教学班，请刷新后重试");
            }
            GradeRowView existing = rowMap.get(entry.gradeId());
            if (existing.submittedAt() != null) {
                throw BizException.conflict(existing.studentName() + " 的成绩已提交审核，不能修改");
            }
            BigDecimal usual = ScoreCalculator.normalize(entry.usualScore(), "平时成绩");
            BigDecimal midterm = ScoreCalculator.normalize(entry.midtermScore(), "期中成绩");
            BigDecimal finalScore = ScoreCalculator.normalize(entry.finalScore(), "期末成绩");
            // 权重为 0 的分项不保存，也不参与总评计算。
            if (tc.usualWeight() == 0) {
                usual = null;
            }
            if (tc.midtermWeight() == 0) {
                midterm = null;
            }
            if (tc.finalWeight() == 0) {
                finalScore = null;
            }
            ScoreCalculator.Outcome outcome = ScoreCalculator.tryCalculate(tc.usualWeight(), tc.midtermWeight(),
                    tc.finalWeight(), usual, midterm, finalScore);
            String remark = entry.remark() == null || entry.remark().isBlank() ? null : entry.remark().trim();
            int updated = teachingRepository.updateGrade(id, entry.gradeId(), usual, midterm, finalScore, outcome, remark,
                    user.id(), now);
            if (updated == 0) {
                throw BizException.conflict(existing.studentName() + " 的成绩已提交审核，不能修改");
            }
        }
        auditService.log("成绩管理", "SAVE_GRADES", "保存成绩草稿：" + tc.courseName() + "（" + tc.className() + "），共 "
                + request.entries().size() + " 条");
        return sheet(id);
    }

    @Transactional
    public GradeSheetView submit(long id) {
        AuthContext.LoginUser user = AuthContext.require();
        if (!"TEACHER".equals(user.role())) {
            throw BizException.forbidden("只有授课教师可以提交成绩");
        }
        TeachingClassView tc = teachingService.requireVisible(id);
        if (!"DRAFT".equals(tc.gradeStatus())) {
            throw BizException.conflict("当前教学班不是草稿状态，不能提交待审核");
        }
        List<GradeRowView> rows = teachingRepository.listGradeRows(id);
        if (rows.isEmpty()) {
            throw BizException.badRequest("教学班没有学生，不能提交成绩");
        }
        List<GradeRowView> ready = rows.stream()
                .filter(row -> row.submittedAt() == null && row.totalScore() != null)
                .toList();
        if (ready.isEmpty()) {
            boolean nothingEntered = rows.stream().allMatch(row -> row.submittedAt() == null);
            throw BizException.badRequest(nothingEntered
                    ? "还没有填写完整的学生成绩，不能提交"
                    : "没有待提交的完整学生成绩");
        }
        LocalDateTime now = LocalDateTime.now();
        for (GradeRowView row : ready) {
            int updated = teachingRepository.markGradeSubmitted(id, row.id(), now);
            if (updated == 0) {
                throw BizException.conflict("成绩记录状态已变化，请刷新后重试");
            }
        }
        long remaining = teachingRepository.countUnsubmittedGrades(id);
        auditService.log("成绩管理", "SUBMIT_STUDENT_GRADE",
                "提交 " + tc.courseName() + "（" + tc.className() + "）成绩，本次提交 " + ready.size()
                        + " 人，剩余 " + remaining + " 人未提交");
        if (remaining == 0) {
            teachingRepository.markSubmitted(id, now);
            auditService.log("成绩管理", "SUBMIT_GRADES",
                    "全部学生成绩已提交 " + tc.courseName() + "（" + tc.className() + "），等待教务审核");
        }
        return sheet(id);
    }

    /**
     * 逐人提交：每一位学生只要自己的计权分项齐全即可单独提交，不要求其他学生已填写。
     * 当最后一位学生提交后，教学班自动进入 SUBMITTED 状态，交给教务审核。
     */
    @Transactional
    public GradeSheetView submitGrade(long id, long gradeId) {
        AuthContext.LoginUser user = AuthContext.require();
        if (!"TEACHER".equals(user.role())) {
            throw BizException.forbidden("只有授课教师可以提交学生成绩");
        }
        TeachingClassView tc = teachingService.requireVisible(id);
        if (!"DRAFT".equals(tc.gradeStatus())) {
            throw BizException.conflict("当前教学班不是草稿状态，不能提交学生成绩");
        }
        GradeRowView row = teachingRepository.listGradeRows(id).stream()
                .filter(r -> r.id().equals(gradeId))
                .findFirst()
                .orElseThrow(() -> BizException.badRequest("成绩记录不属于当前教学班，请刷新后重试"));
        if (row.submittedAt() != null) {
            throw BizException.conflict(row.studentName() + " 的成绩已提交，不能重复提交");
        }
        if (row.totalScore() == null) {
            throw BizException.badRequest(row.studentName() + " 的平时分、考试分等计权成绩尚未填写完整，不能提交");
        }
        LocalDateTime now = LocalDateTime.now();
        int updated = teachingRepository.markGradeSubmitted(id, gradeId, now);
        if (updated == 0) {
            throw BizException.conflict("成绩记录状态已变化，请刷新后重试");
        }
        auditService.log("成绩管理", "SUBMIT_STUDENT_GRADE",
                "提交 " + tc.courseName() + "（" + tc.className() + "）学生 " + row.studentName() + "（"
                        + row.studentNo() + "）的成绩，等待教务审核");
        long remaining = teachingRepository.countUnsubmittedGrades(id);
        if (remaining == 0) {
            teachingRepository.markSubmitted(id, now);
            auditService.log("成绩管理", "SUBMIT_GRADES",
                    "全部学生成绩已提交 " + tc.courseName() + "（" + tc.className() + "），等待教务审核");
        }
        return sheet(id);
    }

    @Transactional
    public GradeSheetView review(long id, ReviewRequest request) {
        AuthContext.LoginUser user = AuthContext.require();
        if (!"ACADEMIC".equals(user.role())) {
            throw BizException.forbidden("只有教务人员可以审核成绩");
        }
        TeachingClassView tc = teachingService.requireVisible(id);
        if (!"SUBMITTED".equals(tc.gradeStatus())) {
            throw BizException.conflict("只有待审核状态的教学班可以进行审核");
        }
        String decision = request.decision().trim().toUpperCase(Locale.ROOT);
        String remark = request.remark() == null ? "" : request.remark().trim();
        if ("APPROVE".equals(decision)) {
            teachingRepository.markPublished(id, LocalDateTime.now());
            auditService.log("成绩管理", "REVIEW_APPROVE",
                    "审核通过并发布 " + tc.courseName() + "（" + tc.className() + "）成绩");
        } else if ("RETURN".equals(decision)) {
            if (remark.isBlank()) {
                throw BizException.badRequest("退回成绩时必须填写审核意见");
            }
            teachingRepository.markReturned(id, remark);
            teachingRepository.clearGradeSubmissions(id);
            auditService.log("成绩管理", "REVIEW_RETURN",
                    "退回 " + tc.courseName() + "（" + tc.className() + "）成绩：" + remark);
        } else {
            throw BizException.badRequest("审核结果只能为 APPROVE 或 RETURN");
        }
        return sheet(id);
    }

    @Transactional
    public GradeSheetView reopen(long id, ReopenRequest request) {
        AuthContext.LoginUser user = AuthContext.require();
        if (!"ACADEMIC".equals(user.role())) {
            throw BizException.forbidden("只有教务人员可以撤回已发布成绩");
        }
        TeachingClassView tc = teachingService.requireVisible(id);
        if (!"PUBLISHED".equals(tc.gradeStatus())) {
            throw BizException.conflict("只有已发布的教学班可以撤回重审");
        }
        String remark = request.remark().trim();
        teachingRepository.markReopened(id, remark);
        teachingRepository.clearGradeSubmissions(id);
        auditService.log("成绩管理", "REOPEN_GRADES",
                "撤回已发布成绩 " + tc.courseName() + "（" + tc.className() + "），原因：" + remark);
        return sheet(id);
    }

    public List<MyGradeView> myGrades(Long semesterId) {
        AuthContext.LoginUser user = AuthContext.require();
        if (!"STUDENT".equals(user.role()) || user.studentId() == null) {
            throw BizException.forbidden("仅学生可查看本人成绩");
        }
        return teachingRepository.listStudentPublishedGrades(user.studentId()).stream()
                .filter(g -> semesterId == null || g.semesterId().equals(semesterId)).toList();
    }

    public TranscriptView transcript() {
        AuthContext.LoginUser user = AuthContext.require();
        if (!"STUDENT".equals(user.role()) || user.studentId() == null) {
            throw BizException.forbidden("仅学生可查看本人成绩单");
        }
        return buildTranscript(user.studentId());
    }

    /**
     * 供学生端与工作台复用：只统计已发布课程，不把草稿或待审核成绩暴露给学生。
     */
    public TranscriptView buildTranscript(long studentId) {
        Student student = academicRepository.findStudent(studentId)
                .orElseThrow(() -> BizException.notFound("学生档案不存在"));
        ClassGroup classGroup = academicRepository.findClass(student.classId()).orElse(null);
        Major major = academicRepository.findMajor(student.majorId()).orElse(null);
        List<MyGradeView> grades = teachingRepository.listStudentPublishedGrades(studentId);

        Map<Long, List<MyGradeView>> grouped = new LinkedHashMap<>();
        for (MyGradeView grade : grades) {
            grouped.computeIfAbsent(grade.semesterId(), k -> new ArrayList<>()).add(grade);
        }
        List<TranscriptSemester> semesters = new ArrayList<>();
        BigDecimal allCredits = BigDecimal.ZERO;
        BigDecimal allEarned = BigDecimal.ZERO;
        BigDecimal allWeightedPoint = BigDecimal.ZERO;
        BigDecimal allWeightedScore = BigDecimal.ZERO;
        int failedTotal = 0;
        for (Map.Entry<Long, List<MyGradeView>> entry : grouped.entrySet()) {
            List<MyGradeView> list = entry.getValue();
            MyGradeView first = list.get(0);
            BigDecimal credits = sumCredits(list);
            BigDecimal earned = list.stream().filter(g -> g.totalScore().compareTo(BigDecimal.valueOf(60)) >= 0)
                    .map(MyGradeView::credits).reduce(BigDecimal.ZERO, BigDecimal::add);
            BigDecimal weightedPoint = list.stream().map(g -> g.gradePoint().multiply(g.credits()))
                    .reduce(BigDecimal.ZERO, BigDecimal::add);
            BigDecimal weightedScore = list.stream().map(g -> g.totalScore().multiply(g.credits()))
                    .reduce(BigDecimal.ZERO, BigDecimal::add);
            int failed = (int) list.stream().filter(g -> g.totalScore().compareTo(BigDecimal.valueOf(60)) < 0).count();
            semesters.add(new TranscriptSemester(entry.getKey(), first.semesterCode(), first.semesterName(),
                    divide(weightedPoint, credits), divide(weightedScore, credits), earned, credits,
                    list.size(), failed, List.copyOf(list)));
            allCredits = allCredits.add(credits);
            allEarned = allEarned.add(earned);
            allWeightedPoint = allWeightedPoint.add(weightedPoint);
            allWeightedScore = allWeightedScore.add(weightedScore);
            failedTotal += failed;
        }
        int passed = grades.size() - failedTotal;
        return new TranscriptView(student.id(), student.studentNo(), student.name(),
                major == null ? "-" : major.name(), classGroup == null ? "-" : classGroup.name(),
                classGroup == null ? null : classGroup.gradeYear(), divide(allWeightedPoint, allCredits),
                divide(allWeightedScore, allCredits), allEarned, allCredits, grades.size(), passed, failedTotal,
                List.copyOf(semesters));
    }

    private BigDecimal sumCredits(List<MyGradeView> list) {
        return list.stream().map(MyGradeView::credits).reduce(BigDecimal.ZERO, BigDecimal::add);
    }

    private BigDecimal divide(BigDecimal numerator, BigDecimal denominator) {
        if (denominator == null || denominator.compareTo(BigDecimal.ZERO) == 0) {
            return BigDecimal.ZERO.setScale(2, RoundingMode.HALF_UP);
        }
        return numerator.divide(denominator, 2, RoundingMode.HALF_UP);
    }
}
