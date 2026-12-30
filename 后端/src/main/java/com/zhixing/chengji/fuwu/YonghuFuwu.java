package com.zhixing.chengji.fuwu;

import com.zhixing.chengji.gonggong.RenzhengShangxiawen;
import com.zhixing.chengji.gonggong.YewuYichang;
import com.zhixing.chengji.gonggong.FenyeJieguo;
import com.zhixing.chengji.moxing.ShujuMoxing.CreateStaffRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.CreateStaffResult;
import com.zhixing.chengji.moxing.ShujuMoxing.ResetPasswordView;
import com.zhixing.chengji.moxing.ShujuMoxing.User;
import com.zhixing.chengji.moxing.ShujuMoxing.UserView;
import com.zhixing.chengji.cangku.YonghuCangku;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Comparator;
import java.util.List;
import java.util.Locale;

@Service
public class YonghuFuwu {
    private final YonghuCangku userRepository;
    private final MimaFuwu passwordService;
    private final ShenjiFuwu auditService;

    public YonghuFuwu(YonghuCangku userRepository, MimaFuwu passwordService, ShenjiFuwu auditService) {
        this.userRepository = userRepository;
        this.passwordService = passwordService;
        this.auditService = auditService;
    }

    public FenyeJieguo<UserView> list(String role, String keyword, int page, int size) {
        String kw = keyword == null ? "" : keyword.trim().toLowerCase(Locale.ROOT);
        List<UserView> all = userRepository.findAll().stream()
                .filter(u -> role == null || role.isBlank() || u.role().equals(role))
                .filter(u -> kw.isEmpty() || u.username().toLowerCase(Locale.ROOT).contains(kw)
                        || u.displayName().toLowerCase(Locale.ROOT).contains(kw))
                .sorted(Comparator.comparing(User::id))
                .map(this::toView)
                .toList();
        return FenyeJieguo.of(all, page, size);
    }

    @Transactional
    public CreateStaffResult createStaff(CreateStaffRequest request) {
        String username = request.username().trim();
        String role = request.role().trim().toUpperCase(Locale.ROOT);
        if (!username.matches("[A-Za-z0-9_]{3,30}")) {
            throw YewuYichang.badRequest("账号需为 3-30 位字母、数字或下划线");
        }
        if (!role.equals("ADMIN") && !role.equals("ACADEMIC")) {
            throw YewuYichang.badRequest("此处仅可新增管理员或教务账号，教师和学生账号由基础数据自动生成");
        }
        if (userRepository.findByUsername(username).isPresent()) {
            throw YewuYichang.conflict("该登录账号已存在");
        }
        String temporary = passwordService.generateTemporaryPassword();
        long id = userRepository.insertStaff(username, passwordService.encode(temporary), request.displayName().trim(), role);
        User user = userRepository.findById(id).orElseThrow();
        auditService.log("系统管理", "CREATE_STAFF", "新增" + role + "账号：" + username);
        return new CreateStaffResult(toView(user), temporary);
    }

    @Transactional
    public void updateStatus(long id, String status) {
        User target = userRepository.findById(id).orElseThrow(() -> YewuYichang.notFound("账号不存在"));
        if (!"ACTIVE".equals(status) && !"DISABLED".equals(status)) {
            throw YewuYichang.badRequest("不支持的账号状态");
        }
        RenzhengShangxiawen.LoginUser current = RenzhengShangxiawen.require();
        if (target.id().equals(current.id()) && "DISABLED".equals(status)) {
            throw YewuYichang.badRequest("不能停用当前登录的管理员账号");
        }
        if ("ADMIN".equals(target.role()) && "ACTIVE".equals(target.status()) && "DISABLED".equals(status)
                && userRepository.countActiveAdmins() <= 1) {
            throw YewuYichang.badRequest("系统至少需要保留一个可用的管理员账号");
        }
        userRepository.updateStatus(id, status);
        auditService.log("系统管理", "UPDATE_USER_STATUS",
                ("ACTIVE".equals(status) ? "启用" : "停用") + "账号：" + target.username());
    }

    @Transactional
    public ResetPasswordView resetPassword(long id) {
        User target = userRepository.findById(id).orElseThrow(() -> YewuYichang.notFound("账号不存在"));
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
