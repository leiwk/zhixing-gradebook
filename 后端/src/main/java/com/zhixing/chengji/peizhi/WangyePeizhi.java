package com.zhixing.chengji.peizhi;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

import java.util.Arrays;

@Configuration
public class WangyePeizhi implements WebMvcConfigurer {
    private final RenzhengLanjieqi authInterceptor;
    private final String corsOrigins;

    public WangyePeizhi(RenzhengLanjieqi authInterceptor,
                     @Value("${app.cors-origins:http://localhost:5173,http://127.0.0.1:5173}") String corsOrigins) {
        this.authInterceptor = authInterceptor;
        this.corsOrigins = corsOrigins;
    }

    @Override
    public void addInterceptors(InterceptorRegistry registry) {
        registry.addInterceptor(authInterceptor)
                .addPathPatterns("/api/**")
                .excludePathPatterns("/api/auth/login", "/api/health");
    }

    @Override
    public void addCorsMappings(CorsRegistry registry) {
        String[] origins = Arrays.stream(corsOrigins.split(",")).map(String::trim)
                .filter(s -> !s.isBlank()).toArray(String[]::new);
        registry.addMapping("/api/**")
                .allowedOrigins(origins)
                .allowedMethods("GET", "POST", "PUT", "DELETE", "OPTIONS")
                .allowedHeaders("*")
                .maxAge(3600);
    }
}
