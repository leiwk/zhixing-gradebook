package com.zhixing.grade.service;

import com.zhixing.grade.common.AuthContext;
import com.zhixing.grade.model.Models.User;
import com.zhixing.grade.repo.LogRepository;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;

@Service
public class AuditService {
    private final LogRepository logRepository;

    public AuditService(LogRepository logRepository) {
        this.logRepository = logRepository;
    }

    public void log(String module, String action, String detail) {
        AuthContext.LoginUser user = AuthContext.current();
        if (user == null) {
            return;
        }
        logRepository.insert(user.id(), user.username(), user.role(), module, action, trim(detail), user.ip(),
                LocalDateTime.now());
    }

    public void log(User user, String ip, String module, String action, String detail) {
        logRepository.insert(user.id(), user.username(), user.role(), module, action, trim(detail), ip,
                LocalDateTime.now());
    }

    private String trim(String detail) {
        if (detail == null) {
            return "";
        }
        return detail.length() > 490 ? detail.substring(0, 490) + "…" : detail;
    }
}
