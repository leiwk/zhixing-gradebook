package com.zhixing.chengji.fuwu;

import com.zhixing.chengji.gonggong.RenzhengShangxiawen;
import com.zhixing.chengji.gonggong.YewuYichang;
import com.zhixing.chengji.moxing.ShujuMoxing.AnalyticsView;
import com.zhixing.chengji.moxing.ShujuMoxing.ClassGroup;
import com.zhixing.chengji.moxing.ShujuMoxing.LogView;
import com.zhixing.chengji.moxing.ShujuMoxing.Major;
import com.zhixing.chengji.moxing.ShujuMoxing.MyGradeView;
import com.zhixing.chengji.moxing.ShujuMoxing.Semester;
import com.zhixing.chengji.moxing.ShujuMoxing.Student;
import com.zhixing.chengji.moxing.ShujuMoxing.TeachingClassView;
import com.zhixing.chengji.moxing.ShujuMoxing.TranscriptView;
import com.zhixing.chengji.cangku.JiaowuCangku;
import com.zhixing.chengji.cangku.RizhiCangku;
import com.zhixing.chengji.cangku.JiaoxueCangku;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Service
public class GongzuotaiFuwu {
    private final JiaoxueCangku teachingRepository;
    private final JiaowuCangku academicRepository;
    private final RizhiCangku logRepository;
    private final JiaoxuebanFuwu teachingService;
    private final FenxiFuwu analyticsService;
    private final ChengjiFuwu gradeService;

    public GongzuotaiFuwu(JiaoxueCangku teachingRepository, JiaowuCangku academicRepository,
                            RizhiCangku logRepository, JiaoxuebanFuwu teachingService,
                            FenxiFuwu analyticsService, ChengjiFuwu gradeService) {
        this.teachingRepository = teachingRepository;
        this.academicRepository = academicRepository;
        this.logRepository = logRepository;
        this.teachingService = teachingService;
        this.analyticsService = analyticsService;
        this.gradeService = gradeService;
    }

    public Map<String, Object> overview() {
        RenzhengShangxiawen.LoginUser user = RenzhengShangxiawen.require();
        Semester current = academicRepository.listSemesters().stream()
                .filter(s -> Boolean.TRUE.equals(s.current())).findFirst()
                .orElse(academicRepository.listSemesters().stream().findFirst().orElse(null));
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("role", user.role());
        result.put("currentSemester", current);
        if ("ADMIN".equals(user.role()) || "ACADEMIC".equals(user.role())) {
            managerDashboard(result, current);
        } else if ("TEACHER".equals(user.role())) {
            teacherDashboard(result, current, user);
        } else if ("STUDENT".equals(user.role())) {
            studentDashboard(result, current, user);
        } else {
            throw YewuYichang.forbidden("未知角色");
        }
        return result;
    }

    private void managerDashboard(Map<String, Object> result, Semester current) {
        List<TeachingClassView> all = teachingRepository.listViews();
        List<TeachingClassView> currentViews = current == null ? List.of() : all.stream()
                .filter(v -> v.semesterId().equals(current.id())).toList();
        AnalyticsView analytics = current == null ? null : analyticsService.overview(current.id());
        Map<String, Object> stats = new LinkedHashMap<>();
        stats.put("majors", academicRepository.listMajors().size());
        stats.put("classes", academicRepository.listClasses().size());
        stats.put("students", academicRepository.listStudents().size());
        stats.put("teachers", academicRepository.listTeachers().size());
        stats.put("courses", academicRepository.listCourses().size());
        stats.put("currentOfferings", currentViews.size());
        stats.put("draftCount", count(currentViews, "DRAFT"));
        stats.put("submittedCount", count(currentViews, "SUBMITTED"));
        stats.put("publishedCount", count(currentViews, "PUBLISHED"));
        stats.put("pendingReview", count(currentViews, "SUBMITTED"));
        stats.put("averageScore", analytics == null ? BigDecimal.ZERO : analytics.averageScore());
        stats.put("passRate", analytics == null ? BigDecimal.ZERO : analytics.passRate());
        result.put("stats", stats);
        result.put("distribution", analytics == null ? List.of() : analytics.distribution());
        List<TeachingClassView> pending = currentViews.stream()
                .filter(v -> "SUBMITTED".equals(v.gradeStatus()))
                .sorted(Comparator.comparing(TeachingClassView::submittedAt,
                        Comparator.nullsLast(Comparator.naturalOrder())))
                .limit(6).toList();
        result.put("pendingClasses", pending);
        result.put("recentLogs", logRepository.listAll().stream().limit(6).toList());
        result.put("gradeStatusCounts", Map.of(
                "DRAFT", count(currentViews, "DRAFT"),
                "SUBMITTED", count(currentViews, "SUBMITTED"),
                "PUBLISHED", count(currentViews, "PUBLISHED")));
    }

    private void teacherDashboard(Map<String, Object> result, Semester current, RenzhengShangxiawen.LoginUser user) {
        List<TeachingClassView> mine = teachingRepository.listViews().stream()
                .filter(v -> v.teacherId().equals(user.teacherId()))
                .filter(v -> current != null && v.semesterId().equals(current.id()))
                .toList();
        AnalyticsView analytics = current == null ? null : analyticsService.overview(current.id());
        Map<String, Object> stats = new LinkedHashMap<>();
        stats.put("myClasses", mine.size());
        stats.put("studentCount", mine.stream().mapToInt(TeachingClassView::enrolledCount).sum());
        stats.put("draftCount", count(mine, "DRAFT"));
        stats.put("submittedCount", count(mine, "SUBMITTED"));
        stats.put("publishedCount", count(mine, "PUBLISHED"));
        stats.put("pendingInput", mine.stream().filter(v -> "DRAFT".equals(v.gradeStatus()))
                .mapToInt(v -> Math.max(0, v.enrolledCount() - v.enteredCount())).sum());
        stats.put("averageScore", analytics == null ? BigDecimal.ZERO : analytics.averageScore());
        stats.put("passRate", analytics == null ? BigDecimal.ZERO : analytics.passRate());
        result.put("stats", stats);
        result.put("classes", mine.stream().sorted(Comparator.comparingInt(this::gradeStatusPriority)
                .thenComparing(TeachingClassView::weekday)
                .thenComparing(TeachingClassView::startSection)).toList());
        result.put("distribution", analytics == null ? List.of() : analytics.distribution());
        result.put("recentLogs", logRepository.listAll().stream()
                .filter(l -> user.id().equals(l.userId())).limit(6).toList());
    }

    private void studentDashboard(Map<String, Object> result, Semester current, RenzhengShangxiawen.LoginUser user) {
        if (user.studentId() == null) {
            throw YewuYichang.forbidden("学生档案未绑定");
        }
        Student student = academicRepository.findStudent(user.studentId())
                .orElseThrow(() -> YewuYichang.notFound("学生档案不存在"));
        ClassGroup classGroup = academicRepository.findClass(student.classId()).orElse(null);
        Major major = academicRepository.findMajor(student.majorId()).orElse(null);
        TranscriptView transcript = gradeService.buildTranscript(student.id());
        List<MyGradeView> published = teachingRepository.listStudentPublishedGrades(student.id());
        List<TeachingClassView> schedule = current == null ? List.of()
                : teachingRepository.listViews().stream()
                .filter(v -> v.classId().equals(student.classId()) && v.semesterId().equals(current.id()))
                .sorted(Comparator.comparing(TeachingClassView::weekday)
                        .thenComparing(TeachingClassView::startSection)).toList();
        Map<String, Object> stats = new LinkedHashMap<>();
        stats.put("gpa", transcript.gpa());
        stats.put("averageScore", transcript.averageScore());
        stats.put("earnedCredits", transcript.earnedCredits());
        stats.put("attemptedCredits", transcript.attemptedCredits());
        stats.put("courseCount", transcript.courseCount());
        stats.put("failedCourses", transcript.failedCourses());
        stats.put("passedCourses", transcript.passedCourses());
        stats.put("currentCourseCount", schedule.size());
        stats.put("publishedCurrentCount", schedule.stream()
                .filter(v -> "PUBLISHED".equals(v.gradeStatus())).count());
        result.put("stats", stats);
        Map<String, Object> info = new LinkedHashMap<>();
        info.put("studentNo", student.studentNo());
        info.put("studentName", student.name());
        info.put("className", classGroup == null ? "-" : classGroup.name());
        info.put("majorName", major == null ? "-" : major.name());
        info.put("gradeYear", classGroup == null ? null : classGroup.gradeYear());
        result.put("studentInfo", info);
        result.put("recentGrades", published.stream().limit(5).toList());
        result.put("schedule", schedule);
        List<String> warnings = new ArrayList<>();
        for (MyGradeView grade : published) {
            if (grade.totalScore() != null && grade.totalScore().compareTo(BigDecimal.valueOf(60)) < 0) {
                warnings.add(grade.courseName() + "（" + grade.semesterName() + "）未达到及格线，请及时关注补考或重修安排");
            }
        }
        if (transcript.gpa().compareTo(new BigDecimal("2.00")) < 0 && transcript.courseCount() > 0) {
            warnings.add("累计平均绩点低于 2.0，请重视学业预警并主动联系辅导员");
        }
        result.put("warnings", warnings);
    }

    private int count(List<TeachingClassView> views, String status) {
        return (int) views.stream().filter(v -> status.equals(v.gradeStatus())).count();
    }

    private int gradeStatusPriority(TeachingClassView v) {
        return switch (v.gradeStatus()) {
            case "DRAFT" -> 0;
            case "SUBMITTED" -> 1;
            default -> 2;
        };
    }
}
