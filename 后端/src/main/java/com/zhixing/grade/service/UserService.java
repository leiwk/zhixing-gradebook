package com.zhixing.grade.service;

import com.zhixing.grade.common.AuthContext;
import com.zhixing.grade.common.BizException;
import com.zhixing.grade.common.PageResult;
import com.zhixing.grade.model.Models.CreateStaffRequest;
import com.zhixing.grade.model.Models.CreateStaffResult;
import com.zhixing.grade.model.Models.ResetPasswordView;
import com.zhixing.grade.model.Models.User;
import com.zhixing.grade.model.Models.UserView;
import com.zhixing.grade.repo.UserRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Comparator;
import java.util.List;
import java.util.Locale;

@Service
public class UserService {
    private final UserRepository userRepository;
    private final PasswordService passwordService;
    private final AuditService auditService;

    public UserService(UserRepository userRepository, PasswordService passwordService, AuditService auditService) {
        this.userRepository = userRepository;
        this.passwordService = passwordService;
        this.auditService = auditService;
    }

    public PageResult<UserView> list(String role, String keyword, int page, int size) {
        String kw = keyword == null ? "" : keyword.trim().toLowerCase(Locale.ROOT);
        List<UserView> all = userRepository.findAll().stream()
                .filter(u -> role == null || role.isBlank() || u.role().equals(role))
                .filter(u -> kw.isEmpty() || u.username().toLowerCase(Locale.ROOT).contains(kw)
                        || u.displayName().toLowerCase(Locale.ROOT).contains(kw))
                .sorted(Comparator.comparing(User::id))
                .map(this::toView)
                .toList();
        return PageResult.of(all, page, size);
    }

    @Transactional
    public CreateStaffResult createStaff(CreateStaffRequest request) {
        String username = request.username().trim();
        String role = request.role().trim().toUpperCase(Locale.ROOT);
        if (!username.matches("[A-Za-z0-9_]{3,30}")) {
            throw BizException.badRequest("账号需为 3-30 位字母、数字或下划线");
        }
        if (!role.equals("ADMIN") && !role.equals("ACADEMIC")) {
            throw BizException.badRequest("此处仅可新增管理员或教务账号，教师和学生账号由基础数据自动生成");
        }
        if (userRepository.findByUsername(username).isPresent()) {
            throw BizException.conflict("该登录账号已存在");
        }
        String temporary = passwordService.generateTemporaryPassword();
        long id = userRepository.insertStaff(username, passwordService.encode(temporary), request.displayName().trim(), role);
        User user = userRepository.findById(id).orElseThrow();
        auditService.log("系统管理", "CREATE_STAFF", "新增" + role + "账号：" + username);
        return new CreateStaffResult(toView(user), temporary);
    }

    @Transactional
    public void updateStatus(long id, String status) {
        User target = userRepository.findById(id).orElseThrow(() -> BizException.notFound("账号不存在"));
        if (!"ACTIVE".equals(status) && !"DISABLED".equals(status)) {
            throw BizException.badRequest("不支持的账号状态");
        }
        AuthContext.LoginUser current = AuthContext.require();
        if (target.id().equals(current.id()) && "DISABLED".equals(status)) {
            throw BizException.badRequest("不能停用当前登录的管理员账号");
        }
        if ("ADMIN".equals(target.role()) && "ACTIVE".equals(target.status()) && "DISABLED".equals(status)
                && userRepository.countActiveAdmins() <= 1) {
            throw BizException.badRequest("系统至少需要保留一个可用的管理员账号");
        }
        userRepository.updateStatus(id, status);
        auditService.log("系统管理", "UPDATE_USER_STATUS",
                ("ACTIVE".equals(status) ? "启用" : "停用") + "账号：" + target.username());
    }

    @Transactional
    public ResetPasswordView resetPassword(long id) {
        User target = userRepository.findById(id).orElseThrow(() -> BizException.notFound("账号不存在"));
        String temporary = passwordService.generateTemporaryPassword();
        userRepository.updatePassword(id, passwordService.encode(temporary));
        auditService.log("系统管理", "RESET_PASSWORD", "重置账号密码：" + target.username());
        return new ResetPasswordView(temporary);
    }

    private UserView toView(User u) {
        return new UserView(u.id(), u.username(), u.displayName(), u.role(), u.status(), u.studentId(),
                u.teacherId(), u.lastLoginAt(), u.createdAt());
    }
}
