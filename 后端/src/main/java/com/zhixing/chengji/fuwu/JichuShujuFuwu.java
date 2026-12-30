package com.zhixing.chengji.fuwu;

import com.zhixing.chengji.gonggong.YewuYichang;
import com.zhixing.chengji.gonggong.FenyeJieguo;
import com.zhixing.chengji.moxing.ShujuMoxing.ClassGroup;
import com.zhixing.chengji.moxing.ShujuMoxing.ClassRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.ClassView;
import com.zhixing.chengji.moxing.ShujuMoxing.Course;
import com.zhixing.chengji.moxing.ShujuMoxing.CourseRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.CourseView;
import com.zhixing.chengji.moxing.ShujuMoxing.Major;
import com.zhixing.chengji.moxing.ShujuMoxing.MajorRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.MajorView;
import com.zhixing.chengji.moxing.ShujuMoxing.Semester;
import com.zhixing.chengji.moxing.ShujuMoxing.SemesterRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.SemesterView;
import com.zhixing.chengji.moxing.ShujuMoxing.Student;
import com.zhixing.chengji.moxing.ShujuMoxing.StudentRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.StudentView;
import com.zhixing.chengji.moxing.ShujuMoxing.Teacher;
import com.zhixing.chengji.moxing.ShujuMoxing.TeacherRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.TeacherView;
import com.zhixing.chengji.moxing.ShujuMoxing.TeachingClassView;
import com.zhixing.chengji.moxing.ShujuMoxing.User;
import com.zhixing.chengji.cangku.JiaowuCangku;
import com.zhixing.chengji.cangku.JiaoxueCangku;
import com.zhixing.chengji.cangku.YonghuCangku;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;

@Service
public class JichuShujuFuwu {
    private static final Set<String> GENDERS = Set.of("男", "女");
    private static final Set<String> STUDENT_STATUSES = Set.of("ACTIVE", "SUSPENDED", "GRADUATED");
    private static final Set<String> TEACHER_STATUSES = Set.of("ACTIVE", "INACTIVE");
    private static final Set<String> COURSE_CATEGORIES = Set.of("PUBLIC_REQUIRED", "BASIC", "CORE", "ELECTIVE", "PRACTICE");
    private static final Set<String> ASSESSMENT_TYPES = Set.of("EXAM", "CHECK");
    private static final Set<String> SEMESTER_STATUSES = Set.of("PLANNED", "ACTIVE", "FINISHED");

    private final JiaowuCangku academicRepository;
    private final JiaoxueCangku teachingRepository;
    private final YonghuCangku userRepository;
    private final MimaFuwu passwordService;
    private final ShenjiFuwu auditService;

    public JichuShujuFuwu(JiaowuCangku academicRepository, JiaoxueCangku teachingRepository,
                           YonghuCangku userRepository, MimaFuwu passwordService, ShenjiFuwu auditService) {
        this.academicRepository = academicRepository;
        this.teachingRepository = teachingRepository;
        this.userRepository = userRepository;
        this.passwordService = passwordService;
        this.auditService = auditService;
    }

    // ------------------------------------------------------------ queries / views
    public List<MajorView> listMajors() {
        List<Major> majors = academicRepository.listMajors();
        List<ClassGroup> classes = academicRepository.listClasses();
        List<Student> students = academicRepository.listStudents();
        Map<Long, Long> classCounts = classes.stream()
                .collect(Collectors.groupingBy(ClassGroup::majorId, Collectors.counting()));
        Map<Long, Long> studentCounts = students.stream()
                .collect(Collectors.groupingBy(Student::majorId, Collectors.counting()));
        return majors.stream().map(m -> new MajorView(m.id(), m.code(), m.name(), m.degree(), m.duration(),
                m.status(), classCounts.getOrDefault(m.id(), 0L), studentCounts.getOrDefault(m.id(), 0L),
                m.createdAt())).toList();
    }

    public List<ClassView> listClasses(Long majorId, Integer gradeYear, String keyword) {
        List<Major> majors = academicRepository.listMajors();
        List<Student> students = academicRepository.listStudents();
        Map<Long, Major> majorMap = majors.stream().collect(Collectors.toMap(Major::id, Function.identity()));
        Map<Long, Long> studentCounts = students.stream()
                .collect(Collectors.groupingBy(Student::classId, Collectors.counting()));
        String kw = keyword == null ? "" : keyword.trim().toLowerCase(Locale.ROOT);
        return academicRepository.listClasses().stream()
                .filter(c -> majorId == null || c.majorId().equals(majorId))
                .filter(c -> gradeYear == null || c.gradeYear().equals(gradeYear))
                .filter(c -> kw.isEmpty() || c.code().toLowerCase(Locale.ROOT).contains(kw)
                        || c.name().toLowerCase(Locale.ROOT).contains(kw)
                        || (c.counselor() != null && c.counselor().toLowerCase(Locale.ROOT).contains(kw)))
                .map(c -> new ClassView(c.id(), c.code(), c.name(), c.majorId(),
                        majorMap.containsKey(c.majorId()) ? majorMap.get(c.majorId()).name() : "-",
                        c.gradeYear(), c.counselor(), c.status(), studentCounts.getOrDefault(c.id(), 0L)))
                .toList();
    }

    public FenyeJieguo<StudentView> listStudents(String keyword, Long majorId, Long classId, String status,
                                                 int page, int size) {
        Map<Long, Major> majorMap = academicRepository.listMajors().stream()
                .collect(Collectors.toMap(Major::id, Function.identity()));
        Map<Long, ClassGroup> classMap = academicRepository.listClasses().stream()
                .collect(Collectors.toMap(ClassGroup::id, Function.identity()));
        String kw = keyword == null ? "" : keyword.trim().toLowerCase(Locale.ROOT);
        List<StudentView> all = academicRepository.listStudents().stream()
                .filter(s -> majorId == null || s.majorId().equals(majorId))
                .filter(s -> classId == null || s.classId().equals(classId))
                .filter(s -> status == null || status.isBlank() || s.status().equals(status))
                .filter(s -> kw.isEmpty() || s.studentNo().toLowerCase(Locale.ROOT).contains(kw)
                        || s.name().toLowerCase(Locale.ROOT).contains(kw)
                        || (s.phone() != null && s.phone().contains(kw)))
                .map(s -> {
                    ClassGroup c = classMap.get(s.classId());
                    Major m = majorMap.get(s.majorId());
                    return new StudentView(s.id(), s.studentNo(), s.name(), s.gender(), s.majorId(),
                            m == null ? "-" : m.name(), s.classId(), c == null ? "-" : c.name(),
                            c == null ? null : c.gradeYear(), s.phone(), s.email(), s.status(), s.createdAt());
                }).toList();
        return FenyeJieguo.of(all, page, size);
    }

    public FenyeJieguo<TeacherView> listTeachers(String keyword, String department, String status, int page, int size) {
        String kw = keyword == null ? "" : keyword.trim().toLowerCase(Locale.ROOT);
        List<TeacherView> all = academicRepository.listTeachers().stream()
                .filter(t -> department == null || department.isBlank() || t.department().equals(department))
                .filter(t -> status == null || status.isBlank() || t.status().equals(status))
                .filter(t -> kw.isEmpty() || t.teacherNo().toLowerCase(Locale.ROOT).contains(kw)
                        || t.name().toLowerCase(Locale.ROOT).contains(kw)
                        || t.department().toLowerCase(Locale.ROOT).contains(kw))
                .map(this::toTeacherView).toList();
        return FenyeJieguo.of(all, page, size);
    }

    public FenyeJieguo<CourseView> listCourses(String keyword, String category, String department, String status,
                                               int page, int size) {
        String kw = keyword == null ? "" : keyword.trim().toLowerCase(Locale.ROOT);
        List<CourseView> all = academicRepository.listCourses().stream()
                .filter(c -> category == null || category.isBlank() || c.category().equals(category))
                .filter(c -> department == null || department.isBlank() || c.department().equals(department))
                .filter(c -> status == null || status.isBlank() || c.status().equals(status))
                .filter(c -> kw.isEmpty() || c.code().toLowerCase(Locale.ROOT).contains(kw)
                        || c.name().toLowerCase(Locale.ROOT).contains(kw)
                        || c.department().toLowerCase(Locale.ROOT).contains(kw))
                .map(this::toCourseView).toList();
        return FenyeJieguo.of(all, page, size);
    }

    public List<SemesterView> listSemesters() {
        Map<Long, Long> counts = teachingRepository.listViews().stream()
                .collect(Collectors.groupingBy(TeachingClassView::semesterId, Collectors.counting()));
        return academicRepository.listSemesters().stream().map(s -> new SemesterView(s.id(), s.code(), s.name(),
                s.academicYear(), s.term(), s.startDate(), s.endDate(), s.current(), s.status(),
                counts.getOrDefault(s.id(), 0L))).toList();
    }

    // ------------------------------------------------------------ majors
    @Transactional
    public long createMajor(MajorRequest request) {
        MajorRequest r = normalizeMajor(request);
        if (academicRepository.findMajorByCode(r.code()).isPresent()) {
            throw YewuYichang.conflict("专业代码已存在");
        }
        long id = academicRepository.insertMajor(r);
        auditService.log("基础数据", "CREATE_MAJOR", "新增专业：" + r.code() + " " + r.name());
        return id;
    }

    @Transactional
    public void updateMajor(long id, MajorRequest request) {
        Major existing = academicRepository.findMajor(id).orElseThrow(() -> YewuYichang.notFound("专业不存在"));
        MajorRequest r = normalizeMajor(request);
        academicRepository.findMajorByCode(r.code()).filter(m -> !m.id().equals(id)).ifPresent(m -> {
            throw YewuYichang.conflict("专业代码已存在");
        });
        academicRepository.updateMajor(id, r);
        auditService.log("基础数据", "UPDATE_MAJOR", "修改专业：" + existing.code() + " → " + r.code());
    }

    @Transactional
    public void deleteMajor(long id) {
        Major existing = academicRepository.findMajor(id).orElseThrow(() -> YewuYichang.notFound("专业不存在"));
        if (academicRepository.countClassesByMajor(id) > 0) {
            throw YewuYichang.conflict("该专业下仍有班级，不能删除");
        }
        academicRepository.deleteMajor(id);
        auditService.log("基础数据", "DELETE_MAJOR", "删除专业：" + existing.code() + " " + existing.name());
    }

    // ------------------------------------------------------------ classes
    @Transactional
    public long createClass(ClassRequest request) {
        ClassRequest r = normalizeClass(request);
        academicRepository.findMajor(r.majorId()).orElseThrow(() -> YewuYichang.badRequest("所选专业不存在"));
        if (academicRepository.findClassByCode(r.code()).isPresent()) {
            throw YewuYichang.conflict("班级代码已存在");
        }
        long id = academicRepository.insertClass(r);
        auditService.log("基础数据", "CREATE_CLASS", "新增班级：" + r.code() + " " + r.name());
        return id;
    }

    @Transactional
    public void updateClass(long id, ClassRequest request) {
        ClassGroup existing = academicRepository.findClass(id).orElseThrow(() -> YewuYichang.notFound("班级不存在"));
        ClassRequest r = normalizeClass(request);
        academicRepository.findMajor(r.majorId()).orElseThrow(() -> YewuYichang.badRequest("所选专业不存在"));
        academicRepository.findClassByCode(r.code()).filter(c -> !c.id().equals(id)).ifPresent(c -> {
            throw YewuYichang.conflict("班级代码已存在");
        });
        if (academicRepository.countStudentsByClass(id) > 0
                && (!existing.majorId().equals(r.majorId()) || !existing.gradeYear().equals(r.gradeYear()))) {
            throw YewuYichang.conflict("该班级已有学生，不能修改所属专业或年级");
        }
        academicRepository.updateClass(id, r);
        auditService.log("基础数据", "UPDATE_CLASS", "修改班级：" + existing.code() + " → " + r.code());
    }

    @Transactional
    public void deleteClass(long id) {
        ClassGroup existing = academicRepository.findClass(id).orElseThrow(() -> YewuYichang.notFound("班级不存在"));
        if (academicRepository.countStudentsByClass(id) > 0) {
            throw YewuYichang.conflict("该班级下仍有学生，不能删除");
        }
        if (teachingRepository.listViews().stream().anyMatch(v -> v.classId().equals(id))) {
            throw YewuYichang.conflict("该班级已被教学班引用，不能删除");
        }
        academicRepository.deleteClass(id);
        auditService.log("基础数据", "DELETE_CLASS", "删除班级：" + existing.code() + " " + existing.name());
    }

    // ------------------------------------------------------------ students
    @Transactional
    public long createStudent(StudentRequest request) {
        StudentRequest r = normalizeStudent(request);
        validateStudent(r, null);
        if (academicRepository.findStudentByNo(r.studentNo()).isPresent()) {
            throw YewuYichang.conflict("学号已存在");
        }
        long id = academicRepository.insertStudent(r);
        userRepository.insertLinked(r.studentNo(), passwordService.encode("Student@123"), r.name(), "STUDENT", id, null);
        if ("ACTIVE".equals(r.status())) {
            enrollNewStudent(id, r.classId());
        }
        auditService.log("基础数据", "CREATE_STUDENT", "新增学生：" + r.studentNo() + " " + r.name());
        return id;
    }

    @Transactional
    public void updateStudent(long id, StudentRequest request) {
        Student existing = academicRepository.findStudent(id).orElseThrow(() -> YewuYichang.notFound("学生不存在"));
        StudentRequest r = normalizeStudent(request);
        validateStudent(r, id);
        boolean moved = !existing.classId().equals(r.classId()) || !existing.majorId().equals(r.majorId());
        if (moved && teachingRepository.countEnrollmentsByStudent(id) > 0) {
            throw YewuYichang.conflict("该学生已有选课/成绩记录，不能变更专业或班级");
        }
        User linked = userRepository.findByStudentId(id).orElse(null);
        if (linked == null) {
            userRepository.insertLinked(r.studentNo(), passwordService.encode("Student@123"), r.name(), "STUDENT", id, null);
        } else {
            userRepository.findByUsername(r.studentNo()).filter(u -> !u.id().equals(linked.id())).ifPresent(u -> {
                throw YewuYichang.conflict("该学号对应的登录账号已被占用");
            });
            userRepository.updateLinkedIdentity(linked.id(), r.studentNo(), r.name(),
                    "ACTIVE".equals(r.status()) ? "ACTIVE" : "DISABLED");
        }
        academicRepository.updateStudent(id, r);
        if (moved && "ACTIVE".equals(r.status())) {
            enrollNewStudent(id, r.classId());
        }
        auditService.log("基础数据", "UPDATE_STUDENT", "修改学生：" + existing.studentNo() + " → " + r.studentNo());
    }

    @Transactional
    public void deleteStudent(long id) {
        Student existing = academicRepository.findStudent(id).orElseThrow(() -> YewuYichang.notFound("学生不存在"));
        if (teachingRepository.countEnrollmentsByStudent(id) > 0) {
            throw YewuYichang.conflict("该学生已有选课或成绩记录，不能删除，请改为调整学籍状态");
        }
        userRepository.findByStudentId(id).ifPresent(u -> userRepository.deleteById(u.id()));
        academicRepository.deleteStudent(id);
        auditService.log("基础数据", "DELETE_STUDENT", "删除学生：" + existing.studentNo() + " " + existing.name());
    }

    // ------------------------------------------------------------ teachers
    @Transactional
    public long createTeacher(TeacherRequest request) {
        TeacherRequest r = normalizeTeacher(request);
        validateTeacher(r, null);
        long id = academicRepository.insertTeacher(r);
        userRepository.insertLinked(r.teacherNo(), passwordService.encode("Teacher@123"), r.name(), "TEACHER", null, id);
        auditService.log("基础数据", "CREATE_TEACHER", "新增教师：" + r.teacherNo() + " " + r.name());
        return id;
    }

    @Transactional
    public void updateTeacher(long id, TeacherRequest request) {
        Teacher existing = academicRepository.findTeacher(id).orElseThrow(() -> YewuYichang.notFound("教师不存在"));
        TeacherRequest r = normalizeTeacher(request);
        validateTeacher(r, id);
        User linked = userRepository.findByTeacherId(id).orElse(null);
        if (linked == null) {
            userRepository.insertLinked(r.teacherNo(), passwordService.encode("Teacher@123"), r.name(), "TEACHER", null, id);
        } else {
            userRepository.findByUsername(r.teacherNo()).filter(u -> !u.id().equals(linked.id())).ifPresent(u -> {
                throw YewuYichang.conflict("该工号对应的登录账号已被占用");
            });
            userRepository.updateLinkedIdentity(linked.id(), r.teacherNo(), r.name(),
                    "ACTIVE".equals(r.status()) ? "ACTIVE" : "DISABLED");
        }
        academicRepository.updateTeacher(id, r);
        auditService.log("基础数据", "UPDATE_TEACHER", "修改教师：" + existing.teacherNo() + " → " + r.teacherNo());
    }

    @Transactional
    public void deleteTeacher(long id) {
        Teacher existing = academicRepository.findTeacher(id).orElseThrow(() -> YewuYichang.notFound("教师不存在"));
        if (teachingRepository.listViews().stream().anyMatch(v -> v.teacherId().equals(id))) {
            throw YewuYichang.conflict("该教师已有教学班，不能删除，请改为调整状态");
        }
        userRepository.findByTeacherId(id).ifPresent(u -> userRepository.deleteById(u.id()));
        academicRepository.deleteTeacher(id);
        auditService.log("基础数据", "DELETE_TEACHER", "删除教师：" + existing.teacherNo() + " " + existing.name());
    }

    // ------------------------------------------------------------ courses
    @Transactional
    public long createCourse(CourseRequest request) {
        CourseRequest r = normalizeCourse(request);
        if (academicRepository.findCourseByCode(r.code()).isPresent()) {
            throw YewuYichang.conflict("课程代码已存在");
        }
        long id = academicRepository.insertCourse(r);
        auditService.log("基础数据", "CREATE_COURSE", "新增课程：" + r.code() + " " + r.name());
        return id;
    }

    @Transactional
    public void updateCourse(long id, CourseRequest request) {
        Course existing = academicRepository.findCourse(id).orElseThrow(() -> YewuYichang.notFound("课程不存在"));
        CourseRequest r = normalizeCourse(request);
        academicRepository.findCourseByCode(r.code()).filter(c -> !c.id().equals(id)).ifPresent(c -> {
            throw YewuYichang.conflict("课程代码已存在");
        });
        boolean hasOfferings = teachingRepository.listViews().stream().anyMatch(v -> v.courseId().equals(id));
        if (hasOfferings && (existing.credits().compareTo(r.credits()) != 0
                || !existing.usualWeight().equals(r.usualWeight())
                || !existing.midtermWeight().equals(r.midtermWeight())
                || !existing.finalWeight().equals(r.finalWeight()))) {
            throw YewuYichang.conflict("该课程已有教学班，不能修改学分或成绩权重，以免历史成绩口径失真");
        }
        academicRepository.updateCourse(id, r);
        auditService.log("基础数据", "UPDATE_COURSE", "修改课程：" + existing.code() + " → " + r.code());
    }

    @Transactional
    public void deleteCourse(long id) {
        Course existing = academicRepository.findCourse(id).orElseThrow(() -> YewuYichang.notFound("课程不存在"));
        if (teachingRepository.listViews().stream().anyMatch(v -> v.courseId().equals(id))) {
            throw YewuYichang.conflict("该课程已有教学班，不能删除");
        }
        academicRepository.deleteCourse(id);
        auditService.log("基础数据", "DELETE_COURSE", "删除课程：" + existing.code() + " " + existing.name());
    }

    // ------------------------------------------------------------ semesters
    @Transactional
    public long createSemester(SemesterRequest request) {
        SemesterRequest r = normalizeSemester(request);
        if (academicRepository.findSemesterByCode(r.code()).isPresent()) {
            throw YewuYichang.conflict("学期代码已存在");
        }
        long id = academicRepository.insertSemester(r);
        auditService.log("基础数据", "CREATE_SEMESTER", "新增学期：" + r.code() + " " + r.name());
        return id;
    }

    @Transactional
    public void updateSemester(long id, SemesterRequest request) {
        Semester existing = academicRepository.findSemester(id).orElseThrow(() -> YewuYichang.notFound("学期不存在"));
        SemesterRequest r = normalizeSemester(request);
        academicRepository.findSemesterByCode(r.code()).filter(s -> !s.id().equals(id)).ifPresent(s -> {
            throw YewuYichang.conflict("学期代码已存在");
        });
        if (Boolean.TRUE.equals(existing.current()) && !"ACTIVE".equals(r.status())) {
            throw YewuYichang.badRequest("当前学期必须保持进行中状态，请先切换其他学期为当前学期");
        }
        academicRepository.updateSemester(id, r);
        auditService.log("基础数据", "UPDATE_SEMESTER", "修改学期：" + existing.code() + " → " + r.code());
    }

    @Transactional
    public void deleteSemester(long id) {
        Semester existing = academicRepository.findSemester(id).orElseThrow(() -> YewuYichang.notFound("学期不存在"));
        if (Boolean.TRUE.equals(existing.current())) {
            throw YewuYichang.conflict("当前学期不能删除，请先切换当前学期");
        }
        if (teachingRepository.listViews().stream().anyMatch(v -> v.semesterId().equals(id))) {
            throw YewuYichang.conflict("该学期下已有教学班，不能删除");
        }
        academicRepository.deleteSemester(id);
        auditService.log("基础数据", "DELETE_SEMESTER", "删除学期：" + existing.code() + " " + existing.name());
    }

    @Transactional
    public void setCurrentSemester(long id) {
        Semester existing = academicRepository.findSemester(id).orElseThrow(() -> YewuYichang.notFound("学期不存在"));
        if ("FINISHED".equals(existing.status())) {
            throw YewuYichang.badRequest("已结束的学期不能设为当前学期");
        }
        academicRepository.clearCurrentSemesters();
        academicRepository.setCurrentSemester(id);
        auditService.log("基础数据", "SET_CURRENT_SEMESTER", "将 " + existing.name() + " 设为当前学期");
    }

    // ------------------------------------------------------------ helpers
    private void validateStudent(StudentRequest r, Long selfId) {
        if (!GENDERS.contains(r.gender())) {
            throw YewuYichang.badRequest("性别只能为男或女");
        }
        if (!STUDENT_STATUSES.contains(r.status())) {
            throw YewuYichang.badRequest("不支持的学籍状态");
        }
        ClassGroup cg = academicRepository.findClass(r.classId()).orElseThrow(() -> YewuYichang.badRequest("所选班级不存在"));
        if (!cg.majorId().equals(r.majorId())) {
            throw YewuYichang.badRequest("所选班级不属于该专业，请重新选择");
        }
        academicRepository.findStudentByNo(r.studentNo()).filter(s -> !Objects.equals(s.id(), selfId)).ifPresent(s -> {
            throw YewuYichang.conflict("学号已存在");
        });
    }

    private void validateTeacher(TeacherRequest r, Long selfId) {
        if (!GENDERS.contains(r.gender())) {
            throw YewuYichang.badRequest("性别只能为男或女");
        }
        if (!TEACHER_STATUSES.contains(r.status())) {
            throw YewuYichang.badRequest("不支持的教师状态");
        }
        academicRepository.findTeacherByNo(r.teacherNo()).filter(t -> !Objects.equals(t.id(), selfId)).ifPresent(t -> {
            throw YewuYichang.conflict("教师工号已存在");
        });
    }

    private void enrollNewStudent(long studentId, long classId) {
        Long currentSemesterId = academicRepository.listSemesters().stream()
                .filter(s -> Boolean.TRUE.equals(s.current())).map(Semester::id).findFirst().orElse(null);
        if (currentSemesterId == null) {
            return;
        }
        LocalDateTime now = LocalDateTime.now();
        for (TeachingClassView tc : teachingRepository.listViews()) {
            if (tc.semesterId().equals(currentSemesterId) && tc.classId().equals(classId)
                    && "DRAFT".equals(tc.gradeStatus())) {
                teachingRepository.enrollStudent(tc.id(), studentId, now);
            }
        }
    }

    private MajorRequest normalizeMajor(MajorRequest r) {
        return new MajorRequest(upper(r.code()), r.name().trim(), r.degree().trim(), r.duration());
    }

    private ClassRequest normalizeClass(ClassRequest r) {
        return new ClassRequest(upper(r.code()), r.name().trim(), r.majorId(), r.gradeYear(), blankToNull(r.counselor()));
    }

    private StudentRequest normalizeStudent(StudentRequest r) {
        return new StudentRequest(upper(r.studentNo()), r.name().trim(), r.gender().trim(), r.majorId(), r.classId(),
                blankToNull(r.phone()), blankToNull(r.email()), r.status().trim());
    }

    private TeacherRequest normalizeTeacher(TeacherRequest r) {
        return new TeacherRequest(upper(r.teacherNo()), r.name().trim(), r.gender().trim(), r.title().trim(),
                r.department().trim(), blankToNull(r.email()), blankToNull(r.phone()), r.status().trim());
    }

    private CourseRequest normalizeCourse(CourseRequest r) {
        String category = upper(r.category());
        String assessment = upper(r.assessmentType());
        if (!COURSE_CATEGORIES.contains(category)) {
            throw YewuYichang.badRequest("不支持的课程类别");
        }
        if (!ASSESSMENT_TYPES.contains(assessment)) {
            throw YewuYichang.badRequest("考核方式只能为考试或考查");
        }
        int total = r.usualWeight() + r.midtermWeight() + r.finalWeight();
        if (total != 100) {
            throw YewuYichang.badRequest("平时、期中、期末三项成绩权重之和必须为 100%");
        }
        if (r.credits().compareTo(new BigDecimal("0.5")) < 0 || r.credits().compareTo(new BigDecimal("20")) > 0) {
            throw YewuYichang.badRequest("学分需在 0.5-20 之间");
        }
        return new CourseRequest(upper(r.code()), r.name().trim(), category, r.credits(), r.hours(), assessment,
                r.department().trim(), r.usualWeight(), r.midtermWeight(), r.finalWeight(), blankToNull(r.description()));
    }

    private SemesterRequest normalizeSemester(SemesterRequest r) {
        if (!SEMESTER_STATUSES.contains(r.status())) {
            throw YewuYichang.badRequest("不支持的学期状态");
        }
        if (!r.startDate().isBefore(r.endDate())) {
            throw YewuYichang.badRequest("学期结束日期必须晚于开始日期");
        }
        return new SemesterRequest(r.code().trim(), r.name().trim(), r.academicYear().trim(), r.term(),
                r.startDate(), r.endDate(), r.status().trim());
    }

    private TeacherView toTeacherView(Teacher t) {
        return new TeacherView(t.id(), t.teacherNo(), t.name(), t.gender(), t.title(), t.department(), t.email(),
                t.phone(), t.status(), t.createdAt());
    }

    private CourseView toCourseView(Course c) {
        return new CourseView(c.id(), c.code(), c.name(), c.category(), c.credits(), c.hours(), c.assessmentType(),
                c.department(), c.usualWeight(), c.midtermWeight(), c.finalWeight(), c.status(), c.description(),
                c.createdAt());
    }

    private String upper(String value) {
        return value.trim().toUpperCase(Locale.ROOT);
    }

    private String blankToNull(String value) {
        return value == null || value.isBlank() ? null : value.trim();
    }
}
