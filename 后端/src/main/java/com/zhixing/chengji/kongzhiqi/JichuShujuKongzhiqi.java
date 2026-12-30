package com.zhixing.chengji.kongzhiqi;

import com.zhixing.chengji.gonggong.TongyiFanhui;
import com.zhixing.chengji.gonggong.FenyeJieguo;
import com.zhixing.chengji.gonggong.XuyaoJuese;
import com.zhixing.chengji.moxing.ShujuMoxing.ClassRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.ClassView;
import com.zhixing.chengji.moxing.ShujuMoxing.CourseRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.CourseView;
import com.zhixing.chengji.moxing.ShujuMoxing.MajorRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.MajorView;
import com.zhixing.chengji.moxing.ShujuMoxing.SemesterRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.SemesterView;
import com.zhixing.chengji.moxing.ShujuMoxing.StudentRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.StudentView;
import com.zhixing.chengji.moxing.ShujuMoxing.TeacherRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.TeacherView;
import com.zhixing.chengji.fuwu.JichuShujuFuwu;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api")
public class JichuShujuKongzhiqi {
    private final JichuShujuFuwu baseDataService;

    public JichuShujuKongzhiqi(JichuShujuFuwu baseDataService) {
        this.baseDataService = baseDataService;
    }

    // ---- majors
    @GetMapping("/majors")
    public TongyiFanhui<List<MajorView>> majors() {
        return TongyiFanhui.ok(baseDataService.listMajors());
    }

    @PostMapping("/majors")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Map<String, Long>> createMajor(@Valid @RequestBody MajorRequest request) {
        return TongyiFanhui.ok("专业创建成功", Map.of("id", baseDataService.createMajor(request)));
    }

    @PutMapping("/majors/{id}")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Void> updateMajor(@PathVariable long id, @Valid @RequestBody MajorRequest request) {
        baseDataService.updateMajor(id, request);
        return TongyiFanhui.ok("专业更新成功");
    }

    @DeleteMapping("/majors/{id}")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Void> deleteMajor(@PathVariable long id) {
        baseDataService.deleteMajor(id);
        return TongyiFanhui.ok("专业删除成功");
    }

    // ---- classes
    @GetMapping("/classes")
    public TongyiFanhui<List<ClassView>> classes(@RequestParam(required = false) Long majorId,
                                                @RequestParam(required = false) Integer gradeYear,
                                                @RequestParam(required = false) String keyword) {
        return TongyiFanhui.ok(baseDataService.listClasses(majorId, gradeYear, keyword));
    }

    @PostMapping("/classes")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Map<String, Long>> createClass(@Valid @RequestBody ClassRequest request) {
        return TongyiFanhui.ok("班级创建成功", Map.of("id", baseDataService.createClass(request)));
    }

    @PutMapping("/classes/{id}")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Void> updateClass(@PathVariable long id, @Valid @RequestBody ClassRequest request) {
        baseDataService.updateClass(id, request);
        return TongyiFanhui.ok("班级更新成功");
    }

    @DeleteMapping("/classes/{id}")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Void> deleteClass(@PathVariable long id) {
        baseDataService.deleteClass(id);
        return TongyiFanhui.ok("班级删除成功");
    }

    // ---- students
    @GetMapping("/students")
    @XuyaoJuese({"ADMIN", "ACADEMIC"})
    public TongyiFanhui<FenyeJieguo<StudentView>> students(@RequestParam(required = false) String keyword,
                                                         @RequestParam(required = false) Long majorId,
                                                         @RequestParam(required = false) Long classId,
                                                         @RequestParam(required = false) String status,
                                                         @RequestParam(defaultValue = "1") int page,
                                                         @RequestParam(defaultValue = "10") int size) {
        return TongyiFanhui.ok(baseDataService.listStudents(keyword, majorId, classId, status, page, size));
    }

    @PostMapping("/students")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Map<String, Long>> createStudent(@Valid @RequestBody StudentRequest request) {
        long id = baseDataService.createStudent(request);
        return TongyiFanhui.ok("学生创建成功，初始密码 Student@123", Map.of("id", id));
    }

    @PutMapping("/students/{id}")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Void> updateStudent(@PathVariable long id, @Valid @RequestBody StudentRequest request) {
        baseDataService.updateStudent(id, request);
        return TongyiFanhui.ok("学生信息更新成功");
    }

    @DeleteMapping("/students/{id}")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Void> deleteStudent(@PathVariable long id) {
        baseDataService.deleteStudent(id);
        return TongyiFanhui.ok("学生删除成功");
    }

    // ---- teachers
    @GetMapping("/teachers")
    public TongyiFanhui<FenyeJieguo<TeacherView>> teachers(@RequestParam(required = false) String keyword,
                                                         @RequestParam(required = false) String department,
                                                         @RequestParam(required = false) String status,
                                                         @RequestParam(defaultValue = "1") int page,
                                                         @RequestParam(defaultValue = "10") int size) {
        return TongyiFanhui.ok(baseDataService.listTeachers(keyword, department, status, page, size));
    }

    @PostMapping("/teachers")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Map<String, Long>> createTeacher(@Valid @RequestBody TeacherRequest request) {
        long id = baseDataService.createTeacher(request);
        return TongyiFanhui.ok("教师创建成功，初始密码 Teacher@123", Map.of("id", id));
    }

    @PutMapping("/teachers/{id}")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Void> updateTeacher(@PathVariable long id, @Valid @RequestBody TeacherRequest request) {
        baseDataService.updateTeacher(id, request);
        return TongyiFanhui.ok("教师信息更新成功");
    }

    @DeleteMapping("/teachers/{id}")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Void> deleteTeacher(@PathVariable long id) {
        baseDataService.deleteTeacher(id);
        return TongyiFanhui.ok("教师删除成功");
    }

    // ---- courses
    @GetMapping("/courses")
    public TongyiFanhui<FenyeJieguo<CourseView>> courses(@RequestParam(required = false) String keyword,
                                                       @RequestParam(required = false) String category,
                                                       @RequestParam(required = false) String department,
                                                       @RequestParam(required = false) String status,
                                                       @RequestParam(defaultValue = "1") int page,
                                                       @RequestParam(defaultValue = "10") int size) {
        return TongyiFanhui.ok(baseDataService.listCourses(keyword, category, department, status, page, size));
    }

    @PostMapping("/courses")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Map<String, Long>> createCourse(@Valid @RequestBody CourseRequest request) {
        return TongyiFanhui.ok("课程创建成功", Map.of("id", baseDataService.createCourse(request)));
    }

    @PutMapping("/courses/{id}")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Void> updateCourse(@PathVariable long id, @Valid @RequestBody CourseRequest request) {
        baseDataService.updateCourse(id, request);
        return TongyiFanhui.ok("课程更新成功");
    }

    @DeleteMapping("/courses/{id}")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Void> deleteCourse(@PathVariable long id) {
        baseDataService.deleteCourse(id);
        return TongyiFanhui.ok("课程删除成功");
    }

    // ---- semesters
    @GetMapping("/semesters")
    public TongyiFanhui<List<SemesterView>> semesters() {
        return TongyiFanhui.ok(baseDataService.listSemesters());
    }

    @PostMapping("/semesters")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Map<String, Long>> createSemester(@Valid @RequestBody SemesterRequest request) {
        return TongyiFanhui.ok("学期创建成功", Map.of("id", baseDataService.createSemester(request)));
    }

    @PutMapping("/semesters/{id}")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Void> updateSemester(@PathVariable long id, @Valid @RequestBody SemesterRequest request) {
        baseDataService.updateSemester(id, request);
        return TongyiFanhui.ok("学期更新成功");
    }

    @DeleteMapping("/semesters/{id}")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Void> deleteSemester(@PathVariable long id) {
        baseDataService.deleteSemester(id);
        return TongyiFanhui.ok("学期删除成功");
    }

    @PutMapping("/semesters/{id}/current")
    @XuyaoJuese("ADMIN")
    public TongyiFanhui<Void> setCurrentSemester(@PathVariable long id) {
        baseDataService.setCurrentSemester(id);
        return TongyiFanhui.ok("当前学期设置成功");
    }
}
