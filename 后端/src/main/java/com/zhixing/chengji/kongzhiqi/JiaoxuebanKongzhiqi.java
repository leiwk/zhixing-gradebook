package com.zhixing.chengji.kongzhiqi;

import com.zhixing.chengji.gonggong.TongyiFanhui;
import com.zhixing.chengji.gonggong.FenyeJieguo;
import com.zhixing.chengji.gonggong.XuyaoJuese;
import com.zhixing.chengji.moxing.ShujuMoxing.GradeSheetView;
import com.zhixing.chengji.moxing.ShujuMoxing.ReopenRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.ReviewRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.SaveGradesRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.TeachingClassRequest;
import com.zhixing.chengji.moxing.ShujuMoxing.TeachingClassView;
import com.zhixing.chengji.fuwu.ChengjiFuwu;
import com.zhixing.chengji.fuwu.JiaoxuebanFuwu;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/teaching-classes")
public class JiaoxuebanKongzhiqi {
    private final JiaoxuebanFuwu teachingService;
    private final ChengjiFuwu gradeService;

    public JiaoxuebanKongzhiqi(JiaoxuebanFuwu teachingService, ChengjiFuwu gradeService) {
        this.teachingService = teachingService;
        this.gradeService = gradeService;
    }

    @GetMapping
    public TongyiFanhui<FenyeJieguo<TeachingClassView>> list(@RequestParam(required = false) Long semesterId,
                                                           @RequestParam(required = false) Long teacherId,
                                                           @RequestParam(required = false) Long classId,
                                                           @RequestParam(required = false) String gradeStatus,
                                                           @RequestParam(required = false) String keyword,
                                                           @RequestParam(defaultValue = "1") int page,
                                                           @RequestParam(defaultValue = "10") int size) {
        return TongyiFanhui.ok(teachingService.list(semesterId, teacherId, classId, gradeStatus, keyword, page, size));
    }

    @GetMapping("/{id}")
    public TongyiFanhui<TeachingClassView> detail(@PathVariable long id) {
        return TongyiFanhui.ok(teachingService.requireVisible(id));
    }

    @PostMapping
    @XuyaoJuese({"ADMIN", "ACADEMIC"})
    public TongyiFanhui<TeachingClassView> create(@Valid @RequestBody TeachingClassRequest request) {
        return TongyiFanhui.ok("教学班创建成功，已为行政班在籍学生生成选课名单", teachingService.create(request));
    }

    @PutMapping("/{id}")
    @XuyaoJuese({"ADMIN", "ACADEMIC"})
    public TongyiFanhui<TeachingClassView> update(@PathVariable long id,
                                                 @Valid @RequestBody TeachingClassRequest request) {
        return TongyiFanhui.ok("教学班安排已更新", teachingService.update(id, request));
    }

    @DeleteMapping("/{id}")
    @XuyaoJuese({"ADMIN", "ACADEMIC"})
    public TongyiFanhui<Void> delete(@PathVariable long id) {
        teachingService.delete(id);
        return TongyiFanhui.ok("教学班已删除");
    }

    @GetMapping("/{id}/sheet")
    @XuyaoJuese({"ADMIN", "ACADEMIC", "TEACHER"})
    public TongyiFanhui<GradeSheetView> sheet(@PathVariable long id) {
        return TongyiFanhui.ok(gradeService.sheet(id));
    }

    @PutMapping("/{id}/grades")
    @XuyaoJuese("TEACHER")
    public TongyiFanhui<GradeSheetView> saveDraft(@PathVariable long id,
                                                 @Valid @RequestBody SaveGradesRequest request) {
        return TongyiFanhui.ok("成绩草稿已保存，总评成绩已按课程权重自动重算", gradeService.saveDraft(id, request));
    }

    @PostMapping("/{id}/submit")
    @XuyaoJuese("TEACHER")
    public TongyiFanhui<GradeSheetView> submit(@PathVariable long id) {
        GradeSheetView result = gradeService.submit(id);
        String message = "SUBMITTED".equals(result.info().gradeStatus())
                ? "全部学生成绩已提交教务处审核，审核期间不可修改"
                : "已提交本次填写完整的学生成绩，其余学生可继续录入";
        return TongyiFanhui.ok(message, result);
    }

    @PostMapping("/{id}/grades/{gradeId}/submit")
    @XuyaoJuese("TEACHER")
    public TongyiFanhui<GradeSheetView> submitGrade(@PathVariable long id, @PathVariable long gradeId) {
        GradeSheetView result = gradeService.submitGrade(id, gradeId);
        String message = "SUBMITTED".equals(result.info().gradeStatus())
                ? "该学生成绩已提交，且全部学生成绩均已提交，教学班进入待审核"
                : "该学生成绩已提交，其他学生可继续录入";
        return TongyiFanhui.ok(message, result);
    }

    @PostMapping("/{id}/review")
    @XuyaoJuese("ACADEMIC")
    public TongyiFanhui<GradeSheetView> review(@PathVariable long id, @Valid @RequestBody ReviewRequest request) {
        GradeSheetView result = gradeService.review(id, request);
        String message = "PUBLISHED".equals(result.info().gradeStatus())
                ? "审核通过，成绩已向学生发布" : "已退回授课教师修改";
        return TongyiFanhui.ok(message, result);
    }

    @PostMapping("/{id}/reopen")
    @XuyaoJuese("ACADEMIC")
    public TongyiFanhui<GradeSheetView> reopen(@PathVariable long id, @Valid @RequestBody ReopenRequest request) {
        return TongyiFanhui.ok("已撤回重审，该教学班成绩已暂停向学生展示", gradeService.reopen(id, request));
    }
}
