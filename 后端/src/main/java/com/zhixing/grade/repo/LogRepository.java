package com.zhixing.grade.repo;

import com.zhixing.grade.model.Models.LogView;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;

@Repository
public class LogRepository {
    private static final RowMapper<LogView> MAPPER = (rs, n) -> new LogView(
            rs.getLong("id"), JdbcRows.nullableLong(rs, "user_id"), rs.getString("username"),
            rs.getString("role"), rs.getString("module"), rs.getString("action"), rs.getString("detail"),
            rs.getString("ip"), JdbcRows.dateTime(rs, "created_at"));

    private final JdbcClient jdbc;

    public LogRepository(JdbcClient jdbc) {
        this.jdbc = jdbc;
    }

    public void insert(Long userId, String username, String role, String module, String action, String detail,
                       String ip, LocalDateTime createdAt) {
        jdbc.sql("INSERT INTO operation_logs (user_id, username, role, module, action, detail, ip, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)")
                .params(userId, username, role, module, action, detail, ip, createdAt).update();
    }

    public List<LogView> listAll() {
        return jdbc.sql("SELECT * FROM operation_logs ORDER BY created_at DESC, id DESC").query(MAPPER).list();
    }
}
