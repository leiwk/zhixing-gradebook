package com.zhixing.grade.controller;

import com.zhixing.grade.common.ApiResponse;
import com.zhixing.grade.common.RequireRole;
import com.zhixing.grade.model.Models.MyGradeView;
import com.zhixing.grade.model.Models.TranscriptView;
import com.zhixing.grade.service.GradeService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/my")
@RequireRole("STUDENT")
public class StudentGradeController {
    private final GradeService gradeService;

    public StudentGradeController(GradeService gradeService) {
        this.gradeService = gradeService;
    }

    @GetMapping("/grades")
    public ApiResponse<List<MyGradeView>> grades(@RequestParam(required = false) Long semesterId) {
        return ApiResponse.ok(gradeService.myGrades(semesterId));
    }

    @GetMapping("/transcript")
    public ApiResponse<TranscriptView> transcript() {
        return ApiResponse.ok(gradeService.transcript());
    }
}
