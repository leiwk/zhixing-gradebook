package com.zhixing.chengji.cangku;

import com.zhixing.chengji.moxing.ShujuMoxing.User;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

@Repository
public class YonghuCangku {
    private static final RowMapper<User> MAPPER = (rs, rowNum) -> new User(
            rs.getLong("id"), rs.getString("username"), rs.getString("password_hash"),
            rs.getString("display_name"), rs.getString("role"), rs.getString("status"),
            ShujukuHang.nullableLong(rs, "student_id"), ShujukuHang.nullableLong(rs, "teacher_id"),
            ShujukuHang.dateTime(rs, "last_login_at"), ShujukuHang.dateTime(rs, "created_at"));

    private final JdbcClient jdbc;

    public YonghuCangku(JdbcClient jdbc) {
        this.jdbc = jdbc;
    }

    public Optional<User> findByUsername(String username) {
        return jdbc.sql("SELECT * FROM users WHERE LOWER(username) = LOWER(?)").param(username).query(MAPPER).optional();
    }

    public Optional<User> findById(long id) {
        return jdbc.sql("SELECT * FROM users WHERE id = ?").param(id).query(MAPPER).optional();
    }

    public List<User> findAll() {
        return jdbc.sql("SELECT * FROM users ORDER BY id").query(MAPPER).list();
    }

    public Optional<User> findByStudentId(long studentId) {
        return jdbc.sql("SELECT * FROM users WHERE student_id = ?").param(studentId).query(MAPPER).optional();
    }

    public Optional<User> findByTeacherId(long teacherId) {
        return jdbc.sql("SELECT * FROM users WHERE teacher_id = ?").param(teacherId).query(MAPPER).optional();
    }

    public long insertStaff(String username, String passwordHash, String displayName, String role) {
        return ShujukuHang.insert(jdbc,
                "INSERT INTO users (username, password_hash, display_name, role, status) VALUES (?, ?, ?, ?, 'ACTIVE')",
                username, passwordHash, displayName, role);
    }

    public long insertLinked(String username, String passwordHash, String displayName, String role,
                             Long studentId, Long teacherId) {
        return ShujukuHang.insert(jdbc,
                "INSERT INTO users (username, password_hash, display_name, role, status, student_id, teacher_id) "
                        + "VALUES (?, ?, ?, ?, 'ACTIVE', ?, ?)",
                username, passwordHash, displayName, role, studentId, teacherId);
    }

    public void updateLinkedIdentity(long id, String username, String displayName, String status) {
        jdbc.sql("UPDATE users SET username = ?, display_name = ?, status = ? WHERE id = ?")
                .params(username, displayName, status, id).update();
    }

    public void updatePassword(long id, String passwordHash) {
        jdbc.sql("UPDATE users SET password_hash = ? WHERE id = ?").params(passwordHash, id).update();
    }

    public void updateLastLogin(long id, LocalDateTime at) {
        jdbc.sql("UPDATE users SET last_login_at = ? WHERE id = ?").params(at, id).update();
    }

    public void updateStatus(long id, String status) {
        jdbc.sql("UPDATE users SET status = ? WHERE id = ?").params(status, id).update();
    }

    public void deleteById(long id) {
        jdbc.sql("DELETE FROM users WHERE id = ?").param(id).update();
    }

    public long countActiveAdmins() {
        return jdbc.sql("SELECT COUNT(*) FROM users WHERE role = 'ADMIN' AND status = 'ACTIVE'")
                .query(Long.class).single();
    }
}
