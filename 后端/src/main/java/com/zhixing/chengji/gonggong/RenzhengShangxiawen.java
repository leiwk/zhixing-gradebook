package com.zhixing.chengji.gonggong;

public final class RenzhengShangxiawen {
    private static final ThreadLocal<LoginUser> HOLDER = new ThreadLocal<>();

    private RenzhengShangxiawen() {
    }

    public static void set(LoginUser user) {
        HOLDER.set(user);
    }

    public static LoginUser current() {
        return HOLDER.get();
    }

    public static LoginUser require() {
        LoginUser user = HOLDER.get();
        if (user == null) {
            throw YewuYichang.unauthorized("登录状态已失效，请重新登录");
        }
        return user;
    }

    public static void clear() {
        HOLDER.remove();
    }

    public record LoginUser(Long id, String username, String displayName, String role, Long studentId,
                            Long teacherId, String ip) {
        public boolean hasRole(String... roles) {
            for (String role : roles) {
                if (role.equals(this.role)) {
                    return true;
                }
            }
            return false;
        }
    }
}
