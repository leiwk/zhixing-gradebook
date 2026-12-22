package com.zhixing.grade.controller;

import com.zhixing.grade.common.ApiResponse;
import com.zhixing.grade.common.RequireRole;
import com.zhixing.grade.model.Models.AnalyticsView;
import com.zhixing.grade.service.AnalyticsService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/analytics")
@RequireRole({"ADMIN", "ACADEMIC", "TEACHER"})
public class AnalyticsController {
    private final AnalyticsService analyticsService;

    public AnalyticsController(AnalyticsService analyticsService) {
        this.analyticsService = analyticsService;
    }

    @GetMapping("/overview")
    public ApiResponse<AnalyticsView> overview(@RequestParam(required = false) Long semesterId) {
        return ApiResponse.ok(analyticsService.overview(semesterId));
    }
}
