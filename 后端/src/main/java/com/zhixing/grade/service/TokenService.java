package com.zhixing.grade.service;

import com.zhixing.grade.common.BizException;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.time.Instant;
import java.util.Base64;

/**
 * Compact HMAC-SHA256 signed bearer token (header-less, payload is uid.exp.nonce).
 * No external JWT library is required for this course project.
 */
@Service
public class TokenService {
    private static final Base64.Encoder ENCODER = Base64.getUrlEncoder().withoutPadding();
    private static final Base64.Decoder DECODER = Base64.getUrlDecoder();
    private static final SecureRandom RANDOM = new SecureRandom();
    private final byte[] secret;
    private final long ttlSeconds;

    public TokenService(@Value("${app.token-secret}") String secret,
                        @Value("${app.token-ttl-hours:8}") long ttlHours) {
        if (secret == null || secret.length() < 24) {
            throw new IllegalStateException("APP_TOKEN_SECRET 至少需要 24 个字符");
        }
        this.secret = secret.getBytes(StandardCharsets.UTF_8);
        this.ttlSeconds = ttlHours * 3600;
    }

    public String issue(long userId) {
        long exp = Instant.now().getEpochSecond() + ttlSeconds;
        String payload = userId + "." + exp + "." + Long.toHexString(RANDOM.nextLong());
        String body = ENCODER.encodeToString(payload.getBytes(StandardCharsets.UTF_8));
        return body + "." + ENCODER.encodeToString(sign(body));
    }

    public long parseUserId(String token) {
        if (token == null || token.isBlank()) {
            throw BizException.unauthorized("请先登录系统");
        }
        try {
            String[] parts = token.split("\\.");
            if (parts.length != 2) {
                throw new IllegalArgumentException("token format");
            }
            byte[] expected = sign(parts[0]);
            byte[] actual = DECODER.decode(parts[1]);
            if (!MessageDigest.isEqual(expected, actual)) {
                throw new IllegalArgumentException("bad signature");
            }
            String payload = new String(DECODER.decode(parts[0]), StandardCharsets.UTF_8);
            String[] values = payload.split("\\.");
            if (values.length != 3) {
                throw new IllegalArgumentException("bad payload");
            }
            long exp = Long.parseLong(values[1]);
            if (exp < Instant.now().getEpochSecond()) {
                throw BizException.unauthorized("登录已过期，请重新登录");
            }
            return Long.parseLong(values[0]);
        } catch (BizException ex) {
            throw ex;
        } catch (Exception ex) {
            throw BizException.unauthorized("登录凭证无效，请重新登录");
        }
    }

    private byte[] sign(String body) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret, "HmacSHA256"));
            return mac.doFinal(body.getBytes(StandardCharsets.UTF_8));
        } catch (Exception ex) {
            throw new IllegalStateException("无法签发登录凭证", ex);
        }
    }
}
