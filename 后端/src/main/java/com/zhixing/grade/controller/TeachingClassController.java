package com.zhixing.grade.controller;

import com.zhixing.grade.common.ApiResponse;
import com.zhixing.grade.common.PageResult;
import com.zhixing.grade.common.RequireRole;
import com.zhixing.grade.model.Models.GradeSheetView;
import com.zhixing.grade.model.Models.ReopenRequest;
import com.zhixing.grade.model.Models.ReviewRequest;
import com.zhixing.grade.model.Models.SaveGradesRequest;
import com.zhixing.grade.model.Models.TeachingClassRequest;
import com.zhixing.grade.model.Models.TeachingClassView;
import com.zhixing.grade.service.GradeService;
import com.zhixing.grade.service.TeachingService;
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

@RestController
@RequestMapping("/api/teaching-classes")
public class TeachingClassController {
    private final TeachingService teachingService;
    private final GradeService gradeService;

    public TeachingClassController(TeachingService teachingService, GradeService gradeService) {
        this.teachingService = teachingService;
        this.gradeService = gradeService;
    }

    @GetMapping
    public ApiResponse<PageResult<TeachingClassView>> list(@RequestParam(required = false) Long semesterId,
                                                           @RequestParam(required = false) Long teacherId,
                                                           @RequestParam(required = false) Long classId,
                                                           @RequestParam(required = false) String gradeStatus,
                                                           @RequestParam(required = false) String keyword,
                                                           @RequestParam(defaultValue = "1") int page,
                                                           @RequestParam(defaultValue = "10") int size) {
        return ApiResponse.ok(teachingService.list(semesterId, teacherId, classId, gradeStatus, keyword, page, size));
    }

    @GetMapping("/{id}")
    public ApiResponse<TeachingClassView> detail(@PathVariable long id) {
        return ApiResponse.ok(teachingService.requireVisible(id));
    }

    @PostMapping
    @RequireRole({"ADMIN", "ACADEMIC"})
    public ApiResponse<TeachingClassView> create(@Valid @RequestBody TeachingClassRequest request) {
        return ApiResponse.ok("教学班创建成功，已为行政班在籍学生生成选课名单", teachingService.create(request));
    }

    @PutMapping("/{id}")
    @RequireRole({"ADMIN", "ACADEMIC"})
    public ApiResponse<TeachingClassView> update(@PathVariable long id,
                                                 @Valid @RequestBody TeachingClassRequest request) {
        return ApiResponse.ok("教学班安排已更新", teachingService.update(id, request));
    }

    @DeleteMapping("/{id}")
    @RequireRole({"ADMIN", "ACADEMIC"})
    public ApiResponse<Void> delete(@PathVariable long id) {
        teachingService.delete(id);
        return ApiResponse.ok("教学班已删除");
    }

    @GetMapping("/{id}/sheet")
    @RequireRole({"ADMIN", "ACADEMIC", "TEACHER"})
    public ApiResponse<GradeSheetView> sheet(@PathVariable long id) {
        return ApiResponse.ok(gradeService.sheet(id));
    }

    @PutMapping("/{id}/grades")
    @RequireRole("TEACHER")
    public ApiResponse<GradeSheetView> saveDraft(@PathVariable long id,
                                                 @Valid @RequestBody SaveGradesRequest request) {
        return ApiResponse.ok("成绩草稿已保存，总评成绩已按课程权重自动重算", gradeService.saveDraft(id, request));
    }

    @PostMapping("/{id}/submit")
    @RequireRole("TEACHER")
    public ApiResponse<GradeSheetView> submit(@PathVariable long id) {
        GradeSheetView result = gradeService.submit(id);
        String message = "SUBMITTED".equals(result.info().gradeStatus())
                ? "全部学生成绩已提交教务处审核，审核期间不可修改"
                : "已提交本次填写完整的学生成绩，其余学生可继续录入";
        return ApiResponse.ok(message, result);
    }

    @PostMapping("/{id}/grades/{gradeId}/submit")
    @RequireRole("TEACHER")
    public ApiResponse<GradeSheetView> submitGrade(@PathVariable long id, @PathVariable long gradeId) {
        GradeSheetView result = gradeService.submitGrade(id, gradeId);
        String message = "SUBMITTED".equals(result.info().gradeStatus())
                ? "该学生成绩已提交，且全部学生成绩均已提交，教学班进入待审核"
                : "该学生成绩已提交，其他学生可继续录入";
        return ApiResponse.ok(message, result);
    }

    @PostMapping("/{id}/review")
    @RequireRole("ACADEMIC")
    public ApiResponse<GradeSheetView> review(@PathVariable long id, @Valid @RequestBody ReviewRequest request) {
        GradeSheetView result = gradeService.review(id, request);
        String message = "PUBLISHED".equals(result.info().gradeStatus())
                ? "审核通过，成绩已向学生发布" : "已退回授课教师修改";
        return ApiResponse.ok(message, result);
    }

    @PostMapping("/{id}/reopen")
    @RequireRole("ACADEMIC")
    public ApiResponse<GradeSheetView> reopen(@PathVariable long id, @Valid @RequestBody ReopenRequest request) {
        return ApiResponse.ok("已撤回重审，该教学班成绩已暂停向学生展示", gradeService.reopen(id, request));
    }
}
