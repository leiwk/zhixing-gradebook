package com.zhixing.grade.common;

import java.math.BigDecimal;
import java.math.RoundingMode;

/**
 * 百分制综合成绩与五级制绩点换算，是所有入口共用的唯一计算口径。
 */
public final class ScoreCalculator {
    private ScoreCalculator() {
    }

    public record Outcome(BigDecimal totalScore, BigDecimal gradePoint, String letterGrade) {
    }

    public static BigDecimal normalize(BigDecimal value, String label) {
        if (value == null) {
            return null;
        }
        if (value.compareTo(BigDecimal.ZERO) < 0 || value.compareTo(BigDecimal.valueOf(100)) > 0) {
            throw BizException.badRequest(label + "必须在 0-100 之间");
        }
        return value.setScale(2, RoundingMode.HALF_UP);
    }

    /**
     * 未设置权重的分项（权重为 0）不参与计算，成绩统一保留两位小数。
     */
    public static Outcome calculate(int usualWeight, int midtermWeight, int finalWeight,
                                    BigDecimal usual, BigDecimal midterm, BigDecimal finalScore) {
        Outcome outcome = tryCalculate(usualWeight, midtermWeight, finalWeight, usual, midterm, finalScore);
        if (outcome == null) {
            if (usualWeight > 0 && usual == null) {
                throw BizException.badRequest("请填写平时成绩");
            }
            if (midtermWeight > 0 && midterm == null) {
                throw BizException.badRequest("请填写期中成绩");
            }
            throw BizException.badRequest("请填写期末成绩");
        }
        return outcome;
    }

    /**
     * 草稿保存允许分项未录完：只要计权分项缺任意一项，就返回 null，由调用方清空总评、绩点和等级。
     */
    public static Outcome tryCalculate(int usualWeight, int midtermWeight, int finalWeight,
                                       BigDecimal usual, BigDecimal midterm, BigDecimal finalScore) {
        if (usualWeight < 0 || midtermWeight < 0 || finalWeight < 0 || usualWeight + midtermWeight + finalWeight != 100) {
            throw BizException.badRequest("课程成绩权重设置不正确，三项权重之和必须为 100");
        }
        BigDecimal u = normalize(usual, "平时成绩");
        BigDecimal m = normalize(midterm, "期中成绩");
        BigDecimal f = normalize(finalScore, "期末成绩");
        if ((usualWeight > 0 && u == null) || (midtermWeight > 0 && m == null) || (finalWeight > 0 && f == null)) {
            return null;
        }
        BigDecimal total = BigDecimal.ZERO;
        if (usualWeight > 0) {
            total = total.add(u.multiply(BigDecimal.valueOf(usualWeight)));
        }
        if (midtermWeight > 0) {
            total = total.add(m.multiply(BigDecimal.valueOf(midtermWeight)));
        }
        if (finalWeight > 0) {
            total = total.add(f.multiply(BigDecimal.valueOf(finalWeight)));
        }
        return forTotal(total.divide(BigDecimal.valueOf(100), 2, RoundingMode.HALF_UP));
    }

    public static Outcome forTotal(BigDecimal totalScore) {
        BigDecimal total = totalScore.setScale(2, RoundingMode.HALF_UP);
        if (total.compareTo(BigDecimal.valueOf(90)) >= 0) {
            return new Outcome(total, new BigDecimal("4.00"), "优秀");
        }
        if (total.compareTo(BigDecimal.valueOf(80)) >= 0) {
            return new Outcome(total, new BigDecimal("3.00"), "良好");
        }
        if (total.compareTo(BigDecimal.valueOf(70)) >= 0) {
            return new Outcome(total, new BigDecimal("2.00"), "中等");
        }
        if (total.compareTo(BigDecimal.valueOf(60)) >= 0) {
            return new Outcome(total, new BigDecimal("1.00"), "及格");
        }
        return new Outcome(total, new BigDecimal("0.00"), "不及格");
    }
}
