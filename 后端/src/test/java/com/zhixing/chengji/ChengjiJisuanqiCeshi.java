package com.zhixing.chengji;

import com.zhixing.chengji.gonggong.YewuYichang;
import com.zhixing.chengji.gonggong.ChengjiJisuanqi;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

class ChengjiJisuanqiCeshi {
    @Test
    void weightedTotalUsesCourseWeightsAndRoundsHalfUp() {
        ChengjiJisuanqi.Outcome result = ChengjiJisuanqi.calculate(30, 20, 50,
                new BigDecimal("85.5"), new BigDecimal("78"), new BigDecimal("91.25"));
        // 25.65 + 15.60 + 45.625 = 86.875 -> 86.88
        assertEquals(new BigDecimal("86.88"), result.totalScore());
        assertEquals(new BigDecimal("3.00"), result.gradePoint());
        assertEquals("良好", result.letterGrade());
    }

    @Test
    void draftMayBeIncompleteAndClearsDerivedFields() {
        ChengjiJisuanqi.Outcome result = ChengjiJisuanqi.tryCalculate(30, 20, 50,
                new BigDecimal("90"), null, new BigDecimal("70"));
        assertNull(result);
        assertThrows(YewuYichang.class, () -> ChengjiJisuanqi.calculate(30, 20, 50,
                new BigDecimal("90"), null, new BigDecimal("70")));
    }

    @Test
    void zeroWeightComponentIsIgnored() {
        ChengjiJisuanqi.Outcome result = ChengjiJisuanqi.calculate(40, 0, 60,
                new BigDecimal("88"), null, new BigDecimal("72"));
        assertEquals(new BigDecimal("78.40"), result.totalScore());
        assertEquals("中等", result.letterGrade());
    }

    @Test
    void gradeBoundariesFollowFiveLevelScale() {
        assertEquals("优秀", ChengjiJisuanqi.forTotal(new BigDecimal("90")).letterGrade());
        assertEquals("良好", ChengjiJisuanqi.forTotal(new BigDecimal("80")).letterGrade());
        assertEquals("中等", ChengjiJisuanqi.forTotal(new BigDecimal("70")).letterGrade());
        assertEquals("及格", ChengjiJisuanqi.forTotal(new BigDecimal("60")).letterGrade());
        assertEquals("不及格", ChengjiJisuanqi.forTotal(new BigDecimal("59.99")).letterGrade());
        assertEquals(new BigDecimal("0.00"), ChengjiJisuanqi.forTotal(new BigDecimal("59.99")).gradePoint());
    }

    @Test
    void rejectsOutOfRangeAndBadWeights() {
        assertThrows(YewuYichang.class, () -> ChengjiJisuanqi.normalize(new BigDecimal("100.01"), "成绩"));
        assertThrows(YewuYichang.class, () -> ChengjiJisuanqi.calculate(40, 30, 40,
                new BigDecimal("80"), new BigDecimal("80"), new BigDecimal("80")));
    }
}
