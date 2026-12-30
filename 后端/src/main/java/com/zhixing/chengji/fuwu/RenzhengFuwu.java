package com.zhixing.chengji.fuwu;

import com.zhixing.chengji.gonggong.RenzhengShangxiawen;
import com.zhixing.chengji.gonggong.YewuYichang;
import com.zhixing.chengji.moxing.ShujuMoxing.ChangePasswordRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.ClassGroup;
import com.zhixing.chengji.moxing.ShujuMoxing.LoginRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.LoginResponse;
import com.zhixing.chengji.moxing.ShujuMoxing.Student;
import com.zhixing.chengji.moxing.ShujuMoxing.Teacher;
import com.zhixing.chengji.moxing.ShujuMoxing.User;
import com.zhixing.chengji.moxing.ShujuMoxing.UserProfile;
import com.zhixing.chengji.cangku.JiaowuCangku;
import com.zhixing.chengji.cangku.YonghuCangku;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;

@Service
public class RenzhengFuwu {
    private final YonghuCangku userRepository;
    private final JiaowuCangku academicRepository;
    private final MimaFuwu passwordService;
    private final LingpaiFuwu tokenService;
    private final ShenjiFuwu auditService;

    public RenzhengFuwu(YonghuCangku userRepository, JiaowuCangku academicRepository,
                       MimaFuwu passwordService, LingpaiFuwu tokenService, ShenjiFuwu auditService) {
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
                .orElseThrow(() -> YewuYichang.unauthorized("用户名或密码错误"));
        if (!"ACTIVE".equals(user.status())) {
            throw YewuYichang.forbidden("账号已停用，请联系管理员");
        }
        if (!passwordService.matches(request.password(), user.passwordHash())) {
            throw YewuYichang.unauthorized("用户名或密码错误");
        }
        userRepository.updateLastLogin(user.id(), LocalDateTime.now());
        auditService.log(user, ip, "认证", "LOGIN", "用户登录系统");
        return new LoginResponse(tokenService.issue(user.id()), profile(user));
    }

    public UserProfile me() {
        RenzhengShangxiawen.LoginUser current = RenzhengShangxiawen.require();
        User user = userRepository.findById(current.id())
                .orElseThrow(() -> YewuYichang.unauthorized("账号不存在，请重新登录"));
        return profile(user);
    }

    @Transactional
    public void changePassword(ChangePasswordRequest request) {
        RenzhengShangxiawen.LoginUser current = RenzhengShangxiawen.require();
        User user = userRepository.findById(current.id())
                .orElseThrow(() -> YewuYichang.unauthorized("账号不存在，请重新登录"));
        if (!passwordService.matches(request.oldPassword(), user.passwordHash())) {
            throw YewuYichang.badRequest("原密码不正确");
        }
        String next = request.newPassword();
        if (!next.matches(".*[A-Za-z].*") || !next.matches(".*\\d.*")) {
            throw YewuYichang.badRequest("新密码至少 8 位，且需同时包含字母和数字");
        }
        if (passwordService.matches(next, user.passwordHash())) {
            throw YewuYichang.badRequest("新密码不能与原密码相同");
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
