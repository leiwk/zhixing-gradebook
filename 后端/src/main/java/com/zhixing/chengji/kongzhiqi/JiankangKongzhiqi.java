package com.zhixing.chengji.kongzhiqi;

import com.zhixing.chengji.gonggong.TongyiFanhui;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/health")
public class JiankangKongzhiqi {
    @GetMapping
    public TongyiFanhui<Map<String, Object>> health() {
        Map<String, Object> data = new LinkedHashMap<>();
        data.put("status", "UP");
        data.put("service", "zhixing-gradebook");
        data.put("time", Instant.now());
        data.put("javaVersion", System.getProperty("java.version"));
        return TongyiFanhui.ok(data);
    }
}
