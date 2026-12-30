package com.zhixing.chengji.fuwu;

import com.zhixing.chengji.gonggong.RenzhengShangxiawen;
import com.zhixing.chengji.gonggong.YewuYichang;
import com.zhixing.chengji.moxing.ShujuMoxing.AnalyticsView;
import com.zhixing.chengji.moxing.ShujuMoxing.AtRiskStudent;
import com.zhixing.chengji.moxing.ShujuMoxing.ClassGroup;
import com.zhixing.chengji.moxing.ShujuMoxing.ClassStat;
import com.zhixing.chengji.moxing.ShujuMoxing.CourseStat;
import com.zhixing.chengji.moxing.ShujuMoxing.DistributionItem;
import com.zhixing.chengji.moxing.ShujuMoxing.GradeFact;
import com.zhixing.chengji.moxing.ShujuMoxing.Major;
import com.zhixing.chengji.moxing.ShujuMoxing.Semester;
import com.zhixing.chengji.moxing.ShujuMoxing.Student;
import com.zhixing.chengji.moxing.ShujuMoxing.TeachingClassView;
import com.zhixing.chengji.moxing.ShujuMoxing.TrendItem;
import com.zhixing.chengji.cangku.JiaowuCangku;
import com.zhixing.chengji.cangku.JiaoxueCangku;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

@Service
public class FenxiFuwu {
    private static final BigDecimal SIXTY = BigDecimal.valueOf(60);
    private static final BigDecimal EIGHTY = BigDecimal.valueOf(80);
    private static final BigDecimal NINETY = BigDecimal.valueOf(90);
    private static final BigDecimal SEVENTY = BigDecimal.valueOf(70);

    private final JiaoxueCangku teachingRepository;
    private final JiaowuCangku academicRepository;

    public FenxiFuwu(JiaoxueCangku teachingRepository, JiaowuCangku academicRepository) {
        this.teachingRepository = teachingRepository;
        this.academicRepository = academicRepository;
    }

    public AnalyticsView overview(Long requestedSemesterId) {
        RenzhengShangxiawen.LoginUser user = RenzhengShangxiawen.require();
        if (!user.hasRole("ADMIN", "ACADEMIC", "TEACHER")) {
            throw YewuYichang.forbidden("当前角色不能查看成绩分析");
        }
        List<Semester> semesters = new ArrayList<>(academicRepository.listSemesters());
        Semester selected = requestedSemesterId == null
                ? semesters.stream().filter(s -> Boolean.TRUE.equals(s.current())).findFirst()
                .orElse(semesters.stream().min(Comparator.comparing(Semester::startDate)).orElseThrow())
                : academicRepository.findSemester(requestedSemesterId)
                .orElseThrow(() -> YewuYichang.notFound("学期不存在"));

        List<TeachingClassView> views = teachingRepository.listViews();
        List<GradeFact> facts = teachingRepository.listPublishedGradeFacts();
        if ("TEACHER".equals(user.role())) {
            Long teacherId = user.teacherId();
            views = views.stream().filter(v -> v.teacherId().equals(teacherId)).toList();
            facts = facts.stream().filter(f -> f.teacherId().equals(teacherId)).toList();
        }
        Map<Long, TeachingClassView> viewMap = views.stream()
                .collect(Collectors.toMap(TeachingClassView::id, Function.identity()));
        List<TeachingClassView> selectedViews = views.stream()
                .filter(v -> v.semesterId().equals(selected.id())).toList();
        List<GradeFact> selectedFacts = facts.stream()
                .filter(f -> f.semesterId().equals(selected.id()) && viewMap.containsKey(f.teachingClassId())).toList();

        int count = selectedFacts.size();
        BigDecimal average = averageScore(selectedFacts);
        BigDecimal passRate = passRate(selectedFacts);
        BigDecimal excellentRate = rate(selectedFacts, EIGHTY.add(BigDecimal.TEN));
        int failedCount = (int) selectedFacts.stream().filter(f -> f.totalScore().compareTo(SIXTY) < 0).count();
        long publishedClasses = selectedViews.stream().filter(v -> "PUBLISHED".equals(v.gradeStatus())).count();

        List<DistributionItem> distribution = distribution(selectedFacts);
        List<CourseStat> courseStats = courseStats(selectedFacts, viewMap);
        List<ClassStat> classStats = classStats(selectedFacts);
        List<TrendItem> trend = trend(semesters, facts, viewMap);
        List<AtRiskStudent> atRisk = atRisk(selectedFacts);

        return new AnalyticsView(selected.id(), selected.name(), (int) publishedClasses, count, average, passRate,
                excellentRate, failedCount, distribution, courseStats, classStats, trend, atRisk);
    }

    private List<DistributionItem> distribution(List<GradeFact> facts) {
        int[] counts = new int[5];
        for (GradeFact fact : facts) {
            BigDecimal score = fact.totalScore();
            if (score.compareTo(NINETY) >= 0) {
                counts[0]++;
            } else if (score.compareTo(EIGHTY) >= 0) {
                counts[1]++;
            } else if (score.compareTo(SEVENTY) >= 0) {
                counts[2]++;
            } else if (score.compareTo(SIXTY) >= 0) {
                counts[3]++;
            } else {
                counts[4]++;
            }
        }
        String[] labels = {"优秀", "良好", "中等", "及格", "不及格"};
        List<DistributionItem> result = new ArrayList<>();
        for (int i = 0; i < labels.length; i++) {
            result.add(new DistributionItem(labels[i], counts[i], percent(counts[i], facts.size())));
        }
        return result;
    }

    private List<CourseStat> courseStats(List<GradeFact> facts, Map<Long, TeachingClassView> viewMap) {
        Map<Long, List<GradeFact>> grouped = facts.stream()
                .collect(Collectors.groupingBy(GradeFact::teachingClassId, LinkedHashMap::new, Collectors.toList()));
        List<CourseStat> result = new ArrayList<>();
        for (Map.Entry<Long, List<GradeFact>> entry : grouped.entrySet()) {
            TeachingClassView tc = viewMap.get(entry.getKey());
            if (tc == null) {
                continue;
            }
            List<GradeFact> list = entry.getValue();
            int failed = (int) list.stream().filter(f -> f.totalScore().compareTo(SIXTY) < 0).count();
            BigDecimal max = list.stream().map(GradeFact::totalScore).max(Comparator.naturalOrder()).orElse(BigDecimal.ZERO);
            BigDecimal min = list.stream().map(GradeFact::totalScore).min(Comparator.naturalOrder()).orElse(BigDecimal.ZERO);
            result.add(new CourseStat(tc.id(), tc.courseName(), tc.className(), tc.teacherName(),
                    averageScore(list), max, min, passRate(list), rate(list, NINETY), list.size(), failed));
        }
        result.sort(Comparator.comparing(CourseStat::averageScore).reversed()
                .thenComparing(CourseStat::courseName).thenComparing(CourseStat::className));
        return result;
    }

    private List<ClassStat> classStats(List<GradeFact> facts) {
        Map<Long, ClassGroup> classMap = academicRepository.listClasses().stream()
                .collect(Collectors.toMap(ClassGroup::id, Function.identity()));
        Map<Long, Major> majorMap = academicRepository.listMajors().stream()
                .collect(Collectors.toMap(Major::id, Function.identity()));
        Map<Long, List<GradeFact>> grouped = facts.stream()
                .collect(Collectors.groupingBy(GradeFact::classId, LinkedHashMap::new, Collectors.toList()));
        List<ClassStat> result = new ArrayList<>();
        for (Map.Entry<Long, List<GradeFact>> entry : grouped.entrySet()) {
            ClassGroup cg = classMap.get(entry.getKey());
            if (cg == null) {
                continue;
            }
            Major major = majorMap.get(cg.majorId());
            List<GradeFact> list = entry.getValue();
            int failed = (int) list.stream().filter(f -> f.totalScore().compareTo(SIXTY) < 0).count();
            result.add(new ClassStat(cg.id(), cg.name(), major == null ? "-" : major.name(), averageScore(list),
                    passRate(list), list.size(), failed));
        }
        result.sort(Comparator.comparing(ClassStat::averageScore).reversed().thenComparing(ClassStat::className));
        return result;
    }

    private List<TrendItem> trend(List<Semester> semesters, List<GradeFact> facts,
                                  Map<Long, TeachingClassView> viewMap) {
        List<TrendItem> result = new ArrayList<>();
        List<Semester> ascending = semesters.stream().sorted(Comparator.comparing(Semester::startDate)).toList();
        for (Semester semester : ascending) {
            List<GradeFact> list = facts.stream()
                    .filter(f -> f.semesterId().equals(semester.id()) && viewMap.containsKey(f.teachingClassId()))
                    .toList();
            if (!list.isEmpty()) {
                result.add(new TrendItem(semester.id(), semester.name(), semester.code(), averageScore(list),
                        passRate(list), list.size()));
            }
        }
        return result;
    }

    private List<AtRiskStudent> atRisk(List<GradeFact> facts) {
        Map<Long, Student> studentMap = academicRepository.listStudents().stream()
                .collect(Collectors.toMap(Student::id, Function.identity()));
        Map<Long, ClassGroup> classMap = academicRepository.listClasses().stream()
                .collect(Collectors.toMap(ClassGroup::id, Function.identity()));
        Map<Long, Major> majorMap = academicRepository.listMajors().stream()
                .collect(Collectors.toMap(Major::id, Function.identity()));
        Map<Long, List<GradeFact>> grouped = facts.stream()
                .collect(Collectors.groupingBy(GradeFact::studentId, LinkedHashMap::new, Collectors.toList()));
        List<AtRiskStudent> result = new ArrayList<>();
        for (Map.Entry<Long, List<GradeFact>> entry : grouped.entrySet()) {
            List<GradeFact> list = entry.getValue();
            long failed = list.stream().filter(f -> f.totalScore().compareTo(SIXTY) < 0).count();
            if (failed == 0) {
                continue;
            }
            Student student = studentMap.get(entry.getKey());
            if (student == null) {
                continue;
            }
            ClassGroup cg = classMap.get(student.classId());
            Major major = majorMap.get(student.majorId());
            BigDecimal credits = list.stream().map(GradeFact::credits).reduce(BigDecimal.ZERO, BigDecimal::add);
            BigDecimal weightedPoint = list.stream().map(f -> f.gradePoint().multiply(f.credits()))
                    .reduce(BigDecimal.ZERO, BigDecimal::add);
            BigDecimal weightedScore = list.stream().map(f -> f.totalScore().multiply(f.credits()))
                    .reduce(BigDecimal.ZERO, BigDecimal::add);
            result.add(new AtRiskStudent(student.id(), student.studentNo(), student.name(),
                    cg == null ? "-" : cg.name(), major == null ? "-" : major.name(), (int) failed,
                    divide(weightedPoint, credits), divide(weightedScore, credits)));
        }
        result.sort(Comparator.comparing(AtRiskStudent::failedCourses).reversed()
                .thenComparing(AtRiskStudent::gpa).thenComparing(AtRiskStudent::studentNo));
        return result.size() > 20 ? result.subList(0, 20) : result;
    }

    private BigDecimal averageScore(List<GradeFact> facts) {
        if (facts.isEmpty()) {
            return BigDecimal.ZERO.setScale(2, RoundingMode.HALF_UP);
        }
        BigDecimal sum = facts.stream().map(GradeFact::totalScore).reduce(BigDecimal.ZERO, BigDecimal::add);
        return sum.divide(BigDecimal.valueOf(facts.size()), 2, RoundingMode.HALF_UP);
    }

    private BigDecimal passRate(List<GradeFact> facts) {
        return rate(facts, SIXTY);
    }

    private BigDecimal rate(List<GradeFact> facts, BigDecimal threshold) {
        if (facts.isEmpty()) {
            return BigDecimal.ZERO.setScale(2, RoundingMode.HALF_UP);
        }
        long hit = facts.stream().filter(f -> f.totalScore().compareTo(threshold) >= 0).count();
        return percent(hit, facts.size());
    }

    private BigDecimal percent(long value, long total) {
        if (total == 0) {
            return BigDecimal.ZERO.setScale(2, RoundingMode.HALF_UP);
        }
        return BigDecimal.valueOf(value).multiply(BigDecimal.valueOf(100))
                .divide(BigDecimal.valueOf(total), 2, RoundingMode.HALF_UP);
    }

    private BigDecimal divide(BigDecimal numerator, BigDecimal denominator) {
        if (denominator == null || denominator.compareTo(BigDecimal.ZERO) == 0) {
            return BigDecimal.ZERO.setScale(2, RoundingMode.HALF_UP);
        }
        return numerator.divide(denominator, 2, RoundingMode.HALF_UP);
    }
}
