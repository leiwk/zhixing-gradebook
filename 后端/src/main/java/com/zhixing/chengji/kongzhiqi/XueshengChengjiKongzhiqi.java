package com.zhixing.chengji.kongzhiqi;

import com.zhixing.chengji.gonggong.TongyiFanhui;
import com.zhixing.chengji.gonggong.XuyaoJuese;
import com.zhixing.chengji.moxing.ShujuMoxing.MyGradeView;
import com.zhixing.chengji.moxing.ShujuMoxing.TranscriptView;
import com.zhixing.chengji.fuwu.ChengjiFuwu;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/my")
@XuyaoJuese("STUDENT")
public class XueshengChengjiKongzhiqi {
    private final ChengjiFuwu gradeService;

    public XueshengChengjiKongzhiqi(ChengjiFuwu gradeService) {
        this.gradeService = gradeService;
    }

    @GetMapping("/grades")
    public TongyiFanhui<List<MyGradeView>> grades(@RequestParam(required = false) Long semesterId) {
        return TongyiFanhui.ok(gradeService.myGrades(semesterId));
    }

    @GetMapping("/transcript")
    public TongyiFanhui<TranscriptView> transcript() {
        return TongyiFanhui.ok(gradeService.transcript());
    }
}
