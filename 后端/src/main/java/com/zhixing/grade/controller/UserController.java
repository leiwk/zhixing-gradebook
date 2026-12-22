package com.zhixing.grade.controller;

import com.zhixing.grade.common.ApiResponse;
import com.zhixing.grade.common.PageResult;
import com.zhixing.grade.common.RequireRole;
import com.zhixing.grade.model.Models.CreateStaffRequest;
import com.zhixing.grade.model.Models.CreateStaffResult;
import com.zhixing.grade.model.Models.ResetPasswordView;
import com.zhixing.grade.model.Models.StatusRequest;
import com.zhixing.grade.model.Models.UserView;
import com.zhixing.grade.service.UserService;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/users")
@RequireRole("ADMIN")
public class UserController {
    private final UserService userService;

    public UserController(UserService userService) {
        this.userService = userService;
    }

    @GetMapping
    public ApiResponse<PageResult<UserView>> list(@RequestParam(required = false) String role,
                                                  @RequestParam(required = false) String keyword,
                                                  @RequestParam(defaultValue = "1") int page,
                                                  @RequestParam(defaultValue = "10") int size) {
        return ApiResponse.ok(userService.list(role, keyword, page, size));
    }

    @PostMapping
    public ApiResponse<CreateStaffResult> createStaff(@Valid @RequestBody CreateStaffRequest request) {
        return ApiResponse.ok("管理账号创建成功，请复制并转交一次性初始密码", userService.createStaff(request));
    }

    @PutMapping("/{id}/status")
    public ApiResponse<Void> updateStatus(@PathVariable long id, @Valid @RequestBody StatusRequest request) {
        userService.updateStatus(id, request.status());
        return ApiResponse.ok("账号状态已更新");
    }

    @PostMapping("/{id}/reset-password")
    public ApiResponse<ResetPasswordView> resetPassword(@PathVariable long id) {
        return ApiResponse.ok("密码已重置，请复制并转交临时密码", userService.resetPassword(id));
    }
}
