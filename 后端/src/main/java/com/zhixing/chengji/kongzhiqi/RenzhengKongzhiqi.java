package com.zhixing.chengji.kongzhiqi;

import com.zhixing.chengji.gonggong.TongyiFanhui;
import com.zhixing.chengji.peizhi.RenzhengLanjieqi;
import com.zhixing.chengji.moxing.ShujuMoxing.ChangePasswordRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.LoginRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.LoginResponse;
import com.zhixing.chengji.moxing.ShujuMoxing.UserProfile;
import com.zhixing.chengji.fuwu.RenzhengFuwu;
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
public class RenzhengKongzhiqi {
    private final RenzhengFuwu authService;

    public RenzhengKongzhiqi(RenzhengFuwu authService) {
        this.authService = authService;
    }

    @PostMapping("/login")
    public TongyiFanhui<LoginResponse> login(@Valid @RequestBody LoginRequest request, HttpServletRequest http) {
        return TongyiFanhui.ok("登录成功", authService.login(request, RenzhengLanjieqi.clientIp(http)));
    }

    @GetMapping("/me")
    public TongyiFanhui<UserProfile> me() {
        return TongyiFanhui.ok(authService.me());
    }

    @PutMapping("/password")
    public TongyiFanhui<Void> changePassword(@Valid @RequestBody ChangePasswordRequest request) {
        authService.changePassword(request);
        return TongyiFanhui.ok("密码修改成功，请妥善保管新密码");
    }
}
