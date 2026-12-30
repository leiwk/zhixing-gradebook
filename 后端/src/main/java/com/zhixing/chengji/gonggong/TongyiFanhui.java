package com.zhixing.chengji.gonggong;

import java.time.Instant;

public record TongyiFanhui<T>(boolean success, String message, T data, Instant timestamp) {
    public static <T> TongyiFanhui<T> ok(T data) {
        return new TongyiFanhui<>(true, "操作成功", data, Instant.now());
    }

    public static <T> TongyiFanhui<T> ok(String message, T data) {
        return new TongyiFanhui<>(true, message, data, Instant.now());
    }

    public static TongyiFanhui<Void> ok(String message) {
        return new TongyiFanhui<>(true, message, null, Instant.now());
    }

    public static TongyiFanhui<Void> error(String message) {
        return new TongyiFanhui<>(false, message, null, Instant.now());
    }
}
