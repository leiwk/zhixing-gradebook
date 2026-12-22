# 知行成绩 · 前端镜像（构建产物由 Nginx 托管）
FROM node:22-alpine AS builder
WORKDIR /web

COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund

COPY index.html tsconfig.json vite.config.ts ./
COPY src ./src
RUN npm run build

FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /web/dist /usr/share/nginx/html

ENV TZ=Asia/Shanghai
EXPOSE 80
