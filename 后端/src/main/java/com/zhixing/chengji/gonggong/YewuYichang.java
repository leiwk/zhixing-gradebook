package com.zhixing.chengji.gonggong;

import org.springframework.http.HttpStatus;

public class YewuYichang extends RuntimeException {
    private final HttpStatus status;

    public YewuYichang(HttpStatus status, String message) {
        super(message);
        this.status = status;
    }

    public HttpStatus getStatus() {
        return status;
    }

    public static YewuYichang badRequest(String message) {
        return new YewuYichang(HttpStatus.BAD_REQUEST, message);
    }

    public static YewuYichang unauthorized(String message) {
        return new YewuYichang(HttpStatus.UNAUTHORIZED, message);
    }

    public static YewuYichang forbidden(String message) {
        return new YewuYichang(HttpStatus.FORBIDDEN, message);
    }

    public static YewuYichang notFound(String message) {
        return new YewuYichang(HttpStatus.NOT_FOUND, message);
    }

    public static YewuYichang conflict(String message) {
        return new YewuYichang(HttpStatus.CONFLICT, message);
    }
}
