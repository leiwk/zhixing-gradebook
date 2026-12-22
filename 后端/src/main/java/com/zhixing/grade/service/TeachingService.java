package com.zhixing.grade.service;

import com.zhixing.grade.common.AuthContext;
import com.zhixing.grade.common.BizException;
import com.zhixing.grade.common.PageResult;
import com.zhixing.grade.model.Models.Course;
import com.zhixing.grade.model.Models.Semester;
import com.zhixing.grade.model.Models.Student;
import com.zhixing.grade.model.Models.Teacher;
import com.zhixing.grade.model.Models.TeachingClassRequest;
import com.zhixing.grade.model.Models.TeachingClassView;
import com.zhixing.grade.model.Models.ClassGroup;
import com.zhixing.grade.repo.AcademicRepository;
import com.zhixing.grade.repo.TeachingRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

@Service
public class TeachingService {
    private static final Pattern WEEK_RANGE = Pattern.compile("(\\d+)\\s*[-~至]\\s*(\\d+)");
    private final TeachingRepository teachingRepository;
    private final AcademicRepository academicRepository;
    private final AuditService auditService;

    public TeachingService(TeachingRepository teachingRepository, AcademicRepository academicRepository,
                           AuditService auditService) {
        this.teachingRepository = teachingRepository;
        this.academicRepository = academicRepository;
        this.auditService = auditService;
    }

    /**
     * 数据范围在服务端统一收口：教师只能看到自己的教学班，学生只能看到本行政班的开课。
     */
    public List<TeachingClassView> scopedViews() {
        AuthContext.LoginUser user = AuthContext.require();
        List<TeachingClassView> all = teachingRepository.listViews();
        if ("TEACHER".equals(user.role())) {
            return all.stream().filter(v -> v.teacherId().equals(user.teacherId())).toList();
        }
        if ("STUDENT".equals(user.role())) {
            Student student = academicRepository.findStudent(user.studentId())
                    .orElseThrow(() -> BizException.notFound("学生档案不存在"));
            return all.stream().filter(v -> v.classId().equals(student.classId())).toList();
        }
        return all;
    }

    public PageResult<TeachingClassView> list(Long semesterId, Long teacherId, Long classId, String gradeStatus,
                                              String keyword, int page, int size) {
        String kw = keyword == null ? "" : keyword.trim().toLowerCase(Locale.ROOT);
        List<TeachingClassView> filtered = scopedViews().stream()
                .filter(v -> semesterId == null || v.semesterId().equals(semesterId))
                .filter(v -> teacherId == null || v.teacherId().equals(teacherId))
                .filter(v -> classId == null || v.classId().equals(classId))
                .filter(v -> gradeStatus == null || gradeStatus.isBlank() || v.gradeStatus().equals(gradeStatus))
                .filter(v -> kw.isEmpty() || v.courseName().toLowerCase(Locale.ROOT).contains(kw)
                        || v.courseCode().toLowerCase(Locale.ROOT).contains(kw)
                        || v.className().toLowerCase(Locale.ROOT).contains(kw)
                        || v.teacherName().toLowerCase(Locale.ROOT).contains(kw)
                        || v.classroom().toLowerCase(Locale.ROOT).contains(kw)
                        || v.code().toLowerCase(Locale.ROOT).contains(kw))
                .toList();
        return PageResult.of(filtered, page, size);
    }

    public TeachingClassView requireVisible(long id) {
        AuthContext.LoginUser user = AuthContext.require();
        TeachingClassView tc = teachingRepository.findView(id)
                .orElseThrow(() -> BizException.notFound("教学班不存在"));
        if ("TEACHER".equals(user.role()) && !tc.teacherId().equals(user.teacherId())) {
            throw BizException.forbidden("只能访问本人任教的教学班");
        }
        if ("STUDENT".equals(user.role())) {
            Student student = academicRepository.findStudent(user.studentId())
                    .orElseThrow(() -> BizException.notFound("学生档案不存在"));
            if (!tc.classId().equals(student.classId())) {
                throw BizException.forbidden("只能访问本行政班的开课信息");
            }
        }
        return tc;
    }

    @Transactional
    public TeachingClassView create(TeachingClassRequest request) {
        validateRequest(request);
        List<Student> activeStudents = academicRepository.listStudents().stream()
                .filter(s -> s.classId().equals(request.classId()) && "ACTIVE".equals(s.status())).toList();
        if (request.capacity() < activeStudents.size()) {
            throw BizException.badRequest("教学班容量不能小于该行政班在籍学生数（" + activeStudents.size() + " 人）");
        }
        checkConflicts(request, null);
        String code = generateCode(request);
        long id = teachingRepository.insert(request, code, AuthContext.require().id());
        LocalDateTime now = LocalDateTime.now();
        for (Student student : activeStudents) {
            teachingRepository.enrollStudent(id, student.id(), now);
        }
        TeachingClassView created = teachingRepository.findView(id).orElseThrow();
        auditService.log("教学班", "CREATE_OFFERING", "新增教学班：" + created.courseName() + " · " + created.className());
        return created;
    }

    @Transactional
    public TeachingClassView update(long id, TeachingClassRequest request) {
        TeachingClassView existing = teachingRepository.findView(id)
                .orElseThrow(() -> BizException.notFound("教学班不存在"));
        if (!"DRAFT".equals(existing.gradeStatus())) {
            throw BizException.conflict("只有草稿状态的教学班可以调整排课信息");
        }
        if (teachingRepository.countEnteredGrades(id) > 0) {
            throw BizException.conflict("已有成绩录入，不能再调整教学班安排");
        }
        if (!existing.semesterId().equals(request.semesterId()) || !existing.courseId().equals(request.courseId())
                || !existing.classId().equals(request.classId())) {
            throw BizException.badRequest("教学班创建后不能更换学期、课程或行政班");
        }
        validateRequest(request);
        long activeCount = academicRepository.listStudents().stream()
                .filter(s -> s.classId().equals(request.classId()) && "ACTIVE".equals(s.status())).count();
        if (request.capacity() < activeCount) {
            throw BizException.badRequest("教学班容量不能小于该行政班在籍学生数（" + activeCount + " 人）");
        }
        checkConflicts(request, id);
        teachingRepository.updateArrangement(id, request);
        TeachingClassView updated = teachingRepository.findView(id).orElseThrow();
        auditService.log("教学班", "UPDATE_OFFERING", "调整教学班安排：" + updated.courseName() + " · " + updated.className());
        return updated;
    }

    @Transactional
    public void delete(long id) {
        TeachingClassView existing = teachingRepository.findView(id)
                .orElseThrow(() -> BizException.notFound("教学班不存在"));
        if (!"DRAFT".equals(existing.gradeStatus())) {
            throw BizException.conflict("只有草稿状态的教学班可以删除");
        }
        if (teachingRepository.countEnteredGrades(id) > 0) {
            throw BizException.conflict("已有成绩录入的教学班不能删除");
        }
        teachingRepository.delete(id);
        auditService.log("教学班", "DELETE_OFFERING", "删除教学班：" + existing.courseName() + " · " + existing.className());
    }

    private void validateRequest(TeachingClassRequest r) {
        if (r.endSection() < r.startSection()) {
            throw BizException.badRequest("结束节次不能早于开始节次");
        }
        if (r.startSection() < 1 || r.endSection() > 14) {
            throw BizException.badRequest("节次需在 1-14 节之间");
        }
        Semester semester = academicRepository.findSemester(r.semesterId())
                .orElseThrow(() -> BizException.badRequest("所选学期不存在"));
        if ("FINISHED".equals(semester.status())) {
            throw BizException.badRequest("已结束的学期不能安排教学班");
        }
        Course course = academicRepository.findCourse(r.courseId())
                .orElseThrow(() -> BizException.badRequest("所选课程不存在"));
        if (!"ACTIVE".equals(course.status())) {
            throw BizException.badRequest("所选课程已停用");
        }
        Teacher teacher = academicRepository.findTeacher(r.teacherId())
                .orElseThrow(() -> BizException.badRequest("所选教师不存在"));
        if (!"ACTIVE".equals(teacher.status())) {
            throw BizException.badRequest("所选教师当前不可授课");
        }
        ClassGroup classGroup = academicRepository.findClass(r.classId())
                .orElseThrow(() -> BizException.badRequest("所选行政班不存在"));
        if (!"ACTIVE".equals(classGroup.status())) {
            throw BizException.badRequest("所选行政班已停用");
        }
    }

    private void checkConflicts(TeachingClassRequest r, Long excludeId) {
        List<TeachingClassView> sameSemester = teachingRepository.listViews().stream()
                .filter(v -> v.semesterId().equals(r.semesterId()))
                .filter(v -> excludeId == null || !v.id().equals(excludeId))
                .filter(v -> v.weekday().equals(r.weekday()))
                .filter(v -> v.startSection() <= r.endSection() && v.endSection() >= r.startSection())
                .filter(v -> weeksOverlap(v.weeks(), r.weeks()))
                .toList();
        for (TeachingClassView v : sameSemester) {
            if (v.teacherId().equals(r.teacherId())) {
                throw BizException.conflict("授课教师在该时段已有教学任务：" + v.courseName() + "（" + v.className() + "）");
            }
            if (v.classId().equals(r.classId())) {
                throw BizException.conflict("该行政班在该时段已有课程：" + v.courseName());
            }
            if (v.classroom().trim().equalsIgnoreCase(r.classroom().trim())) {
                throw BizException.conflict("该教室在该时段已被占用：" + v.courseName() + "（" + v.className() + "）");
            }
        }
    }

    private boolean weeksOverlap(String a, String b) {
        int[] x = weekRange(a);
        int[] y = weekRange(b);
        if (x == null || y == null) {
            return true;
        }
        return x[0] <= y[1] && y[0] <= x[1];
    }

    private int[] weekRange(String text) {
        if (text == null) {
            return null;
        }
        Matcher matcher = WEEK_RANGE.matcher(text);
        if (matcher.find()) {
            try {
                return new int[]{Integer.parseInt(matcher.group(1)), Integer.parseInt(matcher.group(2))};
            } catch (NumberFormatException ignored) {
                return null;
            }
        }
        return null;
    }

    private String generateCode(TeachingClassRequest r) {
        String base = "TC-" + r.semesterId() + "-" + r.courseId() + "-" + r.classId();
        String code = base;
        int suffix = 2;
        while (teachingRepository.codeExists(code)) {
            code = base + "-" + suffix++;
        }
        return code;
    }
}
