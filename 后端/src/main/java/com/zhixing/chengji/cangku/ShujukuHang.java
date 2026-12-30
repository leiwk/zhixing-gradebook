package com.zhixing.chengji.cangku;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.jdbc.support.GeneratedKeyHolder;
import org.springframework.jdbc.support.KeyHolder;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.time.LocalDate;
import java.time.LocalDateTime;

final class ShujukuHang {
    private ShujukuHang() {
    }

    static Long nullableLong(ResultSet rs, String column) throws SQLException {
        long value = rs.getLong(column);
        return rs.wasNull() ? null : value;
    }

    static Integer nullableInt(ResultSet rs, String column) throws SQLException {
        int value = rs.getInt(column);
        return rs.wasNull() ? null : value;
    }

    static LocalDateTime dateTime(ResultSet rs, String column) throws SQLException {
        Timestamp value = rs.getTimestamp(column);
        return value == null ? null : value.toLocalDateTime();
    }

    static LocalDate date(ResultSet rs, String column) throws SQLException {
        java.sql.Date value = rs.getDate(column);
        return value == null ? null : value.toLocalDate();
    }

    static long insert(JdbcClient jdbc, String sql, Object... params) {
        KeyHolder keyHolder = new GeneratedKeyHolder();
        jdbc.sql(sql).params(params).update(keyHolder, "id");
        Number key = keyHolder.getKey();
        if (key == null && keyHolder.getKeys() != null) {
            for (Object value : keyHolder.getKeys().values()) {
                if (value instanceof Number number) {
                    key = number;
                    break;
                }
            }
        }
        if (key == null) {
            throw new IllegalStateException("数据库未返回新增记录的主键");
        }
        return key.longValue();
    }
}
