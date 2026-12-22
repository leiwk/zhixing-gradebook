package com.zhixing.grade.controller;

import com.zhixing.grade.common.ApiResponse;
import com.zhixing.grade.common.PageResult;
import com.zhixing.grade.common.RequireRole;
import com.zhixing.grade.model.Models.LogView;
import com.zhixing.grade.repo.LogRepository;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Locale;

@RestController
@RequestMapping("/api/logs")
@RequireRole("ADMIN")
public class LogController {
    private final LogRepository logRepository;

    public LogController(LogRepository logRepository) {
        this.logRepository = logRepository;
    }

    @GetMapping
    public ApiResponse<PageResult<LogView>> list(@RequestParam(required = false) String keyword,
                                                 @RequestParam(required = false) String module,
                                                 @RequestParam(defaultValue = "1") int page,
                                                 @RequestParam(defaultValue = "15") int size) {
        String kw = keyword == null ? "" : keyword.trim().toLowerCase(Locale.ROOT);
        List<LogView> all = logRepository.listAll().stream()
                .filter(l -> module == null || module.isBlank() || module.equals(l.module()))
                .filter(l -> kw.isEmpty()
                        || (l.username() != null && l.username().toLowerCase(Locale.ROOT).contains(kw))
                        || l.action().toLowerCase(Locale.ROOT).contains(kw)
                        || l.detail().toLowerCase(Locale.ROOT).contains(kw))
                .toList();
        return ApiResponse.ok(PageResult.of(all, page, size));
    }
}
