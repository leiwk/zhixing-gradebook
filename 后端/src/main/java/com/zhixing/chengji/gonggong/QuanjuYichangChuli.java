package com.zhixing.chengji.gonggong;

import jakarta.validation.ConstraintViolationException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import java.util.stream.Collectors;

@RestControllerAdvice
public class QuanjuYichangChuli {
    private static final Logger log = LoggerFactory.getLogger(QuanjuYichangChuli.class);

    @ExceptionHandler(YewuYichang.class)
    public ResponseEntity<TongyiFanhui<Void>> handleBiz(YewuYichang ex) {
        return ResponseEntity.status(ex.getStatus()).body(TongyiFanhui.error(ex.getMessage()));
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<TongyiFanhui<Void>> handleValidation(MethodArgumentNotValidException ex) {
        String message = ex.getBindingResult().getAllErrors().stream()
                .map(error -> error instanceof FieldError fieldError && fieldError.getDefaultMessage() != null
                        ? fieldError.getDefaultMessage() : error.getDefaultMessage())
                .filter(s -> s != null && !s.isBlank())
                .distinct()
                .collect(Collectors.joining("；"));
        return ResponseEntity.badRequest().body(TongyiFanhui.error(message.isBlank() ? "请求参数校验未通过" : message));
    }

    @ExceptionHandler(ConstraintViolationException.class)
    public ResponseEntity<TongyiFanhui<Void>> handleConstraint(ConstraintViolationException ex) {
        String message = ex.getConstraintViolations().stream()
                .map(v -> v.getMessage()).distinct().collect(Collectors.joining("；"));
        return ResponseEntity.badRequest().body(TongyiFanhui.error(message.isBlank() ? "请求参数不合法" : message));
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    public ResponseEntity<TongyiFanhui<Void>> handleUnreadable(HttpMessageNotReadableException ex) {
        return ResponseEntity.badRequest().body(TongyiFanhui.error("请求数据格式不正确，请检查输入内容"));
    }

    @ExceptionHandler(DataIntegrityViolationException.class)
    public ResponseEntity<TongyiFanhui<Void>> handleIntegrity(DataIntegrityViolationException ex) {
        log.warn("Data integrity violation: {}", ex.getMostSpecificCause().getMessage());
        return ResponseEntity.status(HttpStatus.CONFLICT)
                .body(TongyiFanhui.error("数据约束冲突：记录可能已存在，或仍被其他业务数据引用"));
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<TongyiFanhui<Void>> handleOther(Exception ex) {
        log.error("Unhandled server error", ex);
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(TongyiFanhui.error("服务器暂时无法处理该请求，请稍后重试"));
    }
}
