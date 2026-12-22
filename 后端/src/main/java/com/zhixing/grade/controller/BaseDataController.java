package com.zhixing.grade.controller;

import com.zhixing.grade.common.ApiResponse;
import com.zhixing.grade.common.PageResult;
import com.zhixing.grade.common.RequireRole;
import com.zhixing.grade.model.Models.ClassRequest;
import com.zhixing.grade.model.Models.ClassView;
import com.zhixing.grade.model.Models.CourseRequest;
import com.zhixing.grade.model.Models.CourseView;
import com.zhixing.grade.model.Models.MajorRequest;
import com.zhixing.grade.model.Models.MajorView;
import com.zhixing.grade.model.Models.SemesterRequest;
import com.zhixing.grade.model.Models.SemesterView;
import com.zhixing.grade.model.Models.StudentRequest;
import com.zhixing.grade.model.Models.StudentView;
import com.zhixing.grade.model.Models.TeacherRequest;
import com.zhixing.grade.model.Models.TeacherView;
import com.zhixing.grade.service.BaseDataService;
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
public class BaseDataController {
    private final BaseDataService baseDataService;

    public BaseDataController(BaseDataService baseDataService) {
        this.baseDataService = baseDataService;
    }

    // ---- majors
    @GetMapping("/majors")
    public ApiResponse<List<MajorView>> majors() {
        return ApiResponse.ok(baseDataService.listMajors());
    }

    @PostMapping("/majors")
    @RequireRole("ADMIN")
    public ApiResponse<Map<String, Long>> createMajor(@Valid @RequestBody MajorRequest request) {
        return ApiResponse.ok("专业创建成功", Map.of("id", baseDataService.createMajor(request)));
    }

    @PutMapping("/majors/{id}")
    @RequireRole("ADMIN")
    public ApiResponse<Void> updateMajor(@PathVariable long id, @Valid @RequestBody MajorRequest request) {
        baseDataService.updateMajor(id, request);
        return ApiResponse.ok("专业更新成功");
    }

    @DeleteMapping("/majors/{id}")
    @RequireRole("ADMIN")
    public ApiResponse<Void> deleteMajor(@PathVariable long id) {
        baseDataService.deleteMajor(id);
        return ApiResponse.ok("专业删除成功");
    }

    // ---- classes
    @GetMapping("/classes")
    public ApiResponse<List<ClassView>> classes(@RequestParam(required = false) Long majorId,
                                                @RequestParam(required = false) Integer gradeYear,
                                                @RequestParam(required = false) String keyword) {
        return ApiResponse.ok(baseDataService.listClasses(majorId, gradeYear, keyword));
    }

    @PostMapping("/classes")
    @RequireRole("ADMIN")
    public ApiResponse<Map<String, Long>> createClass(@Valid @RequestBody ClassRequest request) {
        return ApiResponse.ok("班级创建成功", Map.of("id", baseDataService.createClass(request)));
    }

    @PutMapping("/classes/{id}")
    @RequireRole("ADMIN")
    public ApiResponse<Void> updateClass(@PathVariable long id, @Valid @RequestBody ClassRequest request) {
        baseDataService.updateClass(id, request);
        return ApiResponse.ok("班级更新成功");
    }

    @DeleteMapping("/classes/{id}")
    @RequireRole("ADMIN")
    public ApiResponse<Void> deleteClass(@PathVariable long id) {
        baseDataService.deleteClass(id);
        return ApiResponse.ok("班级删除成功");
    }

    // ---- students
    @GetMapping("/students")
    @RequireRole({"ADMIN", "ACADEMIC"})
    public ApiResponse<PageResult<StudentView>> students(@RequestParam(required = false) String keyword,
                                                         @RequestParam(required = false) Long majorId,
                                                         @RequestParam(required = false) Long classId,
                                                         @RequestParam(required = false) String status,
                                                         @RequestParam(defaultValue = "1") int page,
                                                         @RequestParam(defaultValue = "10") int size) {
        return ApiResponse.ok(baseDataService.listStudents(keyword, majorId, classId, status, page, size));
    }

    @PostMapping("/students")
    @RequireRole("ADMIN")
    public ApiResponse<Map<String, Long>> createStudent(@Valid @RequestBody StudentRequest request) {
        long id = baseDataService.createStudent(request);
        return ApiResponse.ok("学生创建成功，初始密码 Student@123", Map.of("id", id));
    }

    @PutMapping("/students/{id}")
    @RequireRole("ADMIN")
    public ApiResponse<Void> updateStudent(@PathVariable long id, @Valid @RequestBody StudentRequest request) {
        baseDataService.updateStudent(id, request);
        return ApiResponse.ok("学生信息更新成功");
    }

    @DeleteMapping("/students/{id}")
    @RequireRole("ADMIN")
    public ApiResponse<Void> deleteStudent(@PathVariable long id) {
        baseDataService.deleteStudent(id);
        return ApiResponse.ok("学生删除成功");
    }

    // ---- teachers
    @GetMapping("/teachers")
    public ApiResponse<PageResult<TeacherView>> teachers(@RequestParam(required = false) String keyword,
                                                         @RequestParam(required = false) String department,
                                                         @RequestParam(required = false) String status,
                                                         @RequestParam(defaultValue = "1") int page,
                                                         @RequestParam(defaultValue = "10") int size) {
        return ApiResponse.ok(baseDataService.listTeachers(keyword, department, status, page, size));
    }

    @PostMapping("/teachers")
    @RequireRole("ADMIN")
    public ApiResponse<Map<String, Long>> createTeacher(@Valid @RequestBody TeacherRequest request) {
        long id = baseDataService.createTeacher(request);
        return ApiResponse.ok("教师创建成功，初始密码 Teacher@123", Map.of("id", id));
    }

    @PutMapping("/teachers/{id}")
    @RequireRole("ADMIN")
    public ApiResponse<Void> updateTeacher(@PathVariable long id, @Valid @RequestBody TeacherRequest request) {
        baseDataService.updateTeacher(id, request);
        return ApiResponse.ok("教师信息更新成功");
    }

    @DeleteMapping("/teachers/{id}")
    @RequireRole("ADMIN")
    public ApiResponse<Void> deleteTeacher(@PathVariable long id) {
        baseDataService.deleteTeacher(id);
        return ApiResponse.ok("教师删除成功");
    }

    // ---- courses
    @GetMapping("/courses")
    public ApiResponse<PageResult<CourseView>> courses(@RequestParam(required = false) String keyword,
                                                       @RequestParam(required = false) String category,
                                                       @RequestParam(required = false) String department,
                                                       @RequestParam(required = false) String status,
                                                       @RequestParam(defaultValue = "1") int page,
                                                       @RequestParam(defaultValue = "10") int size) {
        return ApiResponse.ok(baseDataService.listCourses(keyword, category, department, status, page, size));
    }

    @PostMapping("/courses")
    @RequireRole("ADMIN")
    public ApiResponse<Map<String, Long>> createCourse(@Valid @RequestBody CourseRequest request) {
        return ApiResponse.ok("课程创建成功", Map.of("id", baseDataService.createCourse(request)));
    }

    @PutMapping("/courses/{id}")
    @RequireRole("ADMIN")
    public ApiResponse<Void> updateCourse(@PathVariable long id, @Valid @RequestBody CourseRequest request) {
        baseDataService.updateCourse(id, request);
        return ApiResponse.ok("课程更新成功");
    }

    @DeleteMapping("/courses/{id}")
    @RequireRole("ADMIN")
    public ApiResponse<Void> deleteCourse(@PathVariable long id) {
        baseDataService.deleteCourse(id);
        return ApiResponse.ok("课程删除成功");
    }

    // ---- semesters
    @GetMapping("/semesters")
    public ApiResponse<List<SemesterView>> semesters() {
        return ApiResponse.ok(baseDataService.listSemesters());
    }

    @PostMapping("/semesters")
    @RequireRole("ADMIN")
    public ApiResponse<Map<String, Long>> createSemester(@Valid @RequestBody SemesterRequest request) {
        return ApiResponse.ok("学期创建成功", Map.of("id", baseDataService.createSemester(request)));
    }

    @PutMapping("/semesters/{id}")
    @RequireRole("ADMIN")
    public ApiResponse<Void> updateSemester(@PathVariable long id, @Valid @RequestBody SemesterRequest request) {
        baseDataService.updateSemester(id, request);
        return ApiResponse.ok("学期更新成功");
    }

    @DeleteMapping("/semesters/{id}")
    @RequireRole("ADMIN")
    public ApiResponse<Void> deleteSemester(@PathVariable long id) {
        baseDataService.deleteSemester(id);
        return ApiResponse.ok("学期删除成功");
    }

    @PutMapping("/semesters/{id}/current")
    @RequireRole("ADMIN")
    public ApiResponse<Void> setCurrentSemester(@PathVariable long id) {
        baseDataService.setCurrentSemester(id);
        return ApiResponse.ok("当前学期设置成功");
    }
}
