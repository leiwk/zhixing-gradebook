package com.zhixing.chengji.kongzhiqi;

import com.zhixing.chengji.gonggong.TongyiFanhui;
import com.zhixing.chengji.gonggong.XuyaoJuese;
import com.zhixing.chengji.moxing.ShujuMoxing.AnalyticsView;
import com.zhixing.chengji.fuwu.FenxiFuwu;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/analytics")
@XuyaoJuese({"ADMIN", "ACADEMIC", "TEACHER"})
public class FenxiKongzhiqi {
    private final FenxiFuwu analyticsService;

    public FenxiKongzhiqi(FenxiFuwu analyticsService) {
        this.analyticsService = analyticsService;
    }

    @GetMapping("/overview")
    public TongyiFanhui<AnalyticsView> overview(@RequestParam(required = false) Long semesterId) {
        return TongyiFanhui.ok(analyticsService.overview(semesterId));
    }
}
