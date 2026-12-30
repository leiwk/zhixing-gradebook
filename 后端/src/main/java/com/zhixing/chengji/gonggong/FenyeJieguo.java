package com.zhixing.chengji.gonggong;

import java.util.Collections;
import java.util.List;

public record FenyeJieguo<T>(List<T> items, long total, int page, int size) {
    public static <T> FenyeJieguo<T> of(List<T> all, int page, int size) {
        int p = Math.max(page, 1);
        int s = Math.min(Math.max(size, 1), 100);
        long total = all.size();
        int from = (int) Math.min((long) (p - 1) * s, total);
        int to = (int) Math.min((long) p * s, total);
        List<T> slice = from >= to ? Collections.emptyList() : List.copyOf(all.subList(from, to));
        return new FenyeJieguo<>(slice, total, p, s);
    }
}
