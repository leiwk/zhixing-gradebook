package com.zhixing.grade.service;

import com.zhixing.grade.common.AuthContext;
import com.zhixing.grade.common.BizException;
import com.zhixing.grade.model.Models.ChangePasswordRequest;
import com.zhixing.grade.model.Models.ClassGroup;
import com.zhixing.grade.model.Models.LoginRequest;
import com.zhixing.grade.model.Models.LoginResponse;
import com.zhixing.grade.model.Models.Student;
import com.zhixing.grade.model.Models.Teacher;
import com.zhixing.grade.model.Models.User;
import com.zhixing.grade.model.Models.UserProfile;
import com.zhixing.grade.repo.AcademicRepository;
import com.zhixing.grade.repo.UserRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;

@Service
public class AuthService {
    private final UserRepository userRepository;
    private final AcademicRepository academicRepository;
    private final PasswordService passwordService;
    private final TokenService tokenService;
    private final AuditService auditService;

    public AuthService(UserRepository userRepository, AcademicRepository academicRepository,
                       PasswordService passwordService, TokenService tokenService, AuditService auditService) {
        this.userRepository = userRepository;
        this.academicRepository = academicRepository;
        this.passwordService = passwordService;
        this.tokenService = tokenService;
        this.auditService = auditService;
    }

    @Transactional
    public LoginResponse login(LoginRequest request, String ip) {
        String username = request.username().trim();
        User user = userRepository.findByUsername(username)
                .orElseThrow(() -> BizException.unauthorized("用户名或密码错误"));
        if (!"ACTIVE".equals(user.status())) {
            throw BizException.forbidden("账号已停用，请联系管理员");
        }
        if (!passwordService.matches(request.password(), user.passwordHash())) {
            throw BizException.unauthorized("用户名或密码错误");
        }
        userRepository.updateLastLogin(user.id(), LocalDateTime.now());
        auditService.log(user, ip, "认证", "LOGIN", "用户登录系统");
        return new LoginResponse(tokenService.issue(user.id()), profile(user));
    }

    public UserProfile me() {
        AuthContext.LoginUser current = AuthContext.require();
        User user = userRepository.findById(current.id())
                .orElseThrow(() -> BizException.unauthorized("账号不存在，请重新登录"));
        return profile(user);
    }

    @Transactional
    public void changePassword(ChangePasswordRequest request) {
        AuthContext.LoginUser current = AuthContext.require();
        User user = userRepository.findById(current.id())
                .orElseThrow(() -> BizException.unauthorized("账号不存在，请重新登录"));
        if (!passwordService.matches(request.oldPassword(), user.passwordHash())) {
            throw BizException.badRequest("原密码不正确");
        }
        String next = request.newPassword();
        if (!next.matches(".*[A-Za-z].*") || !next.matches(".*\\d.*")) {
            throw BizException.badRequest("新密码至少 8 位，且需同时包含字母和数字");
        }
        if (passwordService.matches(next, user.passwordHash())) {
            throw BizException.badRequest("新密码不能与原密码相同");
        }
        userRepository.updatePassword(user.id(), passwordService.encode(next));
        auditService.log("认证", "CHANGE_PASSWORD", "用户修改了自己的登录密码");
    }

    public UserProfile profile(User user) {
        String linkedNo = null;
        String linkedName = null;
        if (user.studentId() != null) {
            Student student = academicRepository.findStudent(user.studentId()).orElse(null);
            if (student != null) {
                linkedNo = student.studentNo();
                ClassGroup classGroup = academicRepository.findClass(student.classId()).orElse(null);
                linkedName = classGroup == null ? null : classGroup.name();
            }
        } else if (user.teacherId() != null) {
            Teacher teacher = academicRepository.findTeacher(user.teacherId()).orElse(null);
            if (teacher != null) {
                linkedNo = teacher.teacherNo();
                linkedName = teacher.department();
            }
        }
        return new UserProfile(user.id(), user.username(), user.displayName(), user.role(),
                user.studentId(), user.teacherId(), linkedNo, linkedName);
    }
}
