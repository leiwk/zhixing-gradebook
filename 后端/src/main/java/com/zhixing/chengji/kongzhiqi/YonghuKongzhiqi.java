package com.zhixing.chengji.kongzhiqi;

import com.zhixing.chengji.gonggong.TongyiFanhui;
import com.zhixing.chengji.gonggong.FenyeJieguo;
import com.zhixing.chengji.gonggong.XuyaoJuese;
import com.zhixing.chengji.moxing.ShujuMoxing.CreateStaffRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.CreateStaffResult;
import com.zhixing.chengji.moxing.ShujuMoxing.ResetPasswordView;
import com.zhixing.chengji.moxing.ShujuMoxing.StatusRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.UserView;
import com.zhixing.chengji.fuwu.YonghuFuwu;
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
@XuyaoJuese("ADMIN")
public class YonghuKongzhiqi {
    private final YonghuFuwu userService;

    public YonghuKongzhiqi(YonghuFuwu userService) {
        this.userService = userService;
    }

    @GetMapping
    public TongyiFanhui<FenyeJieguo<UserView>> list(@RequestParam(required = false) String role,
                                                  @RequestParam(required = false) String keyword,
                                                  @RequestParam(defaultValue = "1") int page,
                                                  @RequestParam(defaultValue = "10") int size) {
        return TongyiFanhui.ok(userService.list(role, keyword, page, size));
    }

    @PostMapping
    public TongyiFanhui<CreateStaffResult> createStaff(@Valid @RequestBody CreateStaffRequest request) {
        return TongyiFanhui.ok("管理账号创建成功，请复制并转交一次性初始密码", userService.createStaff(request));
    }

    @PutMapping("/{id}/status")
    public TongyiFanhui<Void> updateStatus(@PathVariable long id, @Valid @RequestBody StatusRequest request) {
        userService.updateStatus(id, request.status());
        return TongyiFanhui.ok("账号状态已更新");
    }

    @PostMapping("/{id}/reset-password")
    public TongyiFanhui<ResetPasswordView> resetPassword(@PathVariable long id) {
        return TongyiFanhui.ok("密码已重置，请复制并转交临时密码", userService.resetPassword(id));
    }
}
