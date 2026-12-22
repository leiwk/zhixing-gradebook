package com.zhixing.grade.controller;

import com.zhixing.grade.common.ApiResponse;
import com.zhixing.grade.config.AuthInterceptor;
import com.zhixing.grade.model.Models.ChangePasswordRequest;
import com.zhixing.grade.model.Models.LoginRequest;
import com.zhixing.grade.model.Models.LoginResponse;
import com.zhixing.grade.model.Models.UserProfile;
import com.zhixing.grade.service.AuthService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/auth")
public class AuthController {
    private final AuthService authService;

    public AuthController(AuthService authService) {
        this.authService = authService;
    }

    @PostMapping("/login")
    public ApiResponse<LoginResponse> login(@Valid @RequestBody LoginRequest request, HttpServletRequest http) {
        return ApiResponse.ok("登录成功", authService.login(request, AuthInterceptor.clientIp(http)));
    }

    @GetMapping("/me")
    public ApiResponse<UserProfile> me() {
        return ApiResponse.ok(authService.me());
    }

    @PutMapping("/password")
    public ApiResponse<Void> changePassword(@Valid @RequestBody ChangePasswordRequest request) {
        authService.changePassword(request);
        return ApiResponse.ok("密码修改成功，请妥善保管新密码");
    }
}
