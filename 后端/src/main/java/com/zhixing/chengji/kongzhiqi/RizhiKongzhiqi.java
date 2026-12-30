package com.zhixing.chengji.kongzhiqi;

import com.zhixing.chengji.gonggong.TongyiFanhui;
import com.zhixing.chengji.gonggong.FenyeJieguo;
import com.zhixing.chengji.gonggong.XuyaoJuese;
import com.zhixing.chengji.moxing.ShujuMoxing.LogView;
import com.zhixing.chengji.cangku.RizhiCangku;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Locale;

@RestController
@RequestMapping("/api/logs")
@XuyaoJuese("ADMIN")
public class RizhiKongzhiqi {
    private final RizhiCangku logRepository;

    public RizhiKongzhiqi(RizhiCangku logRepository) {
        this.logRepository = logRepository;
    }

    @GetMapping
    public TongyiFanhui<FenyeJieguo<LogView>> list(@RequestParam(required = false) String keyword,
                                                 @RequestParam(required = false) String module,
                                                 @RequestParam(defaultValue = "1") int page,
                                                 @RequestParam(defaultValue = "15") int size) {
        String kw = keyword == null ? "" : keyword.trim().toLowerCase(Locale.ROOT);
        List<LogView> all = logRepository.listAll().stream()
                .filter(l -> module == null || module.isBlank() || module.equals(l.module()))
                .filter(l -> kw.isEmpty()
                        || (l.username() != null && l.username().toLowerCase(Locale.ROOT).contains(kw))
                        || l.action().toLowerCase(Locale.ROOT).contains(kw)
                        || l.detail().toLowerCase(Locale.ROOT).contains(kw))
                .toList();
        return TongyiFanhui.ok(FenyeJieguo.of(all, page, size));
    }
}
