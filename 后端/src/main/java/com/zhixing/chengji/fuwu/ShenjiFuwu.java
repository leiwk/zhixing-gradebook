package com.zhixing.chengji.fuwu;

import com.zhixing.chengji.gonggong.RenzhengShangxiawen;
import com.zhixing.chengji.moxing.ShujuMoxing.User;
import com.zhixing.chengji.cangku.RizhiCangku;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;

@Service
public class ShenjiFuwu {
    private final RizhiCangku logRepository;

    public ShenjiFuwu(RizhiCangku logRepository) {
        this.logRepository = logRepository;
    }

    public void log(String module, String action, String detail) {
        RenzhengShangxiawen.LoginUser user = RenzhengShangxiawen.current();
        if (user == null) {
            return;
        }
        logRepository.insert(user.id(), user.username(), user.role(), module, action, trim(detail), user.ip(),
                LocalDateTime.now());
    }

    public void log(User user, String ip, String module, String action, String detail) {
        logRepository.insert(user.id(), user.username(), user.role(), module, action, trim(detail), ip,
                LocalDateTime.now());
    }

    private String trim(String detail) {
        if (detail == null) {
            return "";
        }
        return detail.length() > 490 ? detail.substring(0, 490) + "…" : detail;
    }
}
