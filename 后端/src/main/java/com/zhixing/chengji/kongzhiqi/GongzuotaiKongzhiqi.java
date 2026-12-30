package com.zhixing.chengji.kongzhiqi;

import com.zhixing.chengji.gonggong.TongyiFanhui;
import com.zhixing.chengji.fuwu.GongzuotaiFuwu;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/dashboard")
public class GongzuotaiKongzhiqi {
    private final GongzuotaiFuwu dashboardService;

    public GongzuotaiKongzhiqi(GongzuotaiFuwu dashboardService) {
        this.dashboardService = dashboardService;
    }

    @GetMapping
    public TongyiFanhui<Map<String, Object>> overview() {
        return TongyiFanhui.ok(dashboardService.overview());
    }
}
