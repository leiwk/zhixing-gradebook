package com.zhixing.grade.config;

import com.zhixing.grade.common.AuthContext;
import com.zhixing.grade.common.BizException;
import com.zhixing.grade.common.RequireRole;
import com.zhixing.grade.model.Models.User;
import com.zhixing.grade.repo.UserRepository;
import com.zhixing.grade.service.TokenService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.stereotype.Component;
import org.springframework.web.method.HandlerMethod;
import org.springframework.web.servlet.HandlerInterceptor;

import java.io.IOException;
import java.util.Arrays;

@Component
public class AuthInterceptor implements HandlerInterceptor {
    private final TokenService tokenService;
    private final UserRepository userRepository;

    public AuthInterceptor(TokenService tokenService, UserRepository userRepository) {
        this.tokenService = tokenService;
        this.userRepository = userRepository;
    }

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) throws IOException {
        if ("OPTIONS".equalsIgnoreCase(request.getMethod())) {
            return true;
        }
        try {
            String header = request.getHeader("Authorization");
            if (header == null || !header.startsWith("Bearer ")) {
                throw BizException.unauthorized("请先登录系统");
            }
            long userId = tokenService.parseUserId(header.substring(7).trim());
            User user = userRepository.findById(userId)
                    .orElseThrow(() -> BizException.unauthorized("账号不存在，请重新登录"));
            if (!"ACTIVE".equals(user.status())) {
                throw BizException.unauthorized("账号已停用，请联系管理员");
            }
            AuthContext.LoginUser loginUser = new AuthContext.LoginUser(user.id(), user.username(),
                    user.displayName(), user.role(), user.studentId(), user.teacherId(), clientIp(request));
            AuthContext.set(loginUser);
            if (handler instanceof HandlerMethod method) {
                RequireRole required = method.getMethodAnnotation(RequireRole.class);
                if (required == null) {
                    required = method.getBeanType().getAnnotation(RequireRole.class);
                }
                if (required != null && Arrays.stream(required.value()).noneMatch(loginUser::hasRole)) {
                    throw BizException.forbidden("当前账号无权执行该操作");
                }
            }
            return true;
        } catch (BizException ex) {
            AuthContext.clear();
            writeError(response, ex.getStatus().value(), ex.getMessage());
            return false;
        }
    }

    @Override
    public void afterCompletion(HttpServletRequest request, HttpServletResponse response, Object handler, Exception ex) {
        AuthContext.clear();
    }

    private void writeError(HttpServletResponse response, int status, String message) throws IOException {
        response.setStatus(status);
        response.setCharacterEncoding("UTF-8");
        response.setContentType("application/json;charset=UTF-8");
        String safe = message == null ? "请求失败" : message.replace("\\", "\\\\").replace("\"", "\\\"");
        response.getWriter().write("{\"success\":false,\"message\":\"" + safe + "\",\"data\":null}");
    }

    public static String clientIp(HttpServletRequest request) {
        String forwarded = request.getHeader("X-Forwarded-For");
        if (forwarded != null && !forwarded.isBlank()) {
            return forwarded.split(",")[0].trim();
        }
        String realIp = request.getHeader("X-Real-IP");
        if (realIp != null && !realIp.isBlank()) {
            return realIp.trim();
        }
        return request.getRemoteAddr();
    }
}
