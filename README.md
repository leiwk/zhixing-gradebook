# 大学成绩管理系统

> Java Web应用课程设计 · 江西理工大学工业软件学院  
> **Spring Boot 4.2.1 + Vue 3.5 + MySQL 8.4 / H2**  
> 学生：雷文坤（1120245723） · 软件开发244班 · 指导教师：刘廷苍

这是面向高校教学场景的大学成绩管理系统课程设计。系统围绕 **管理员、教务人员、授课教师、学生** 四类角色，包含基础数据维护、教学班排课、成绩录入、教务审核发布、学生成绩查询、成绩单和分析预警等功能。界面采用较常见的后台管理系统布局：深灰侧栏、橙色强调色、浅灰背景、白色卡片和表格，桌面端和移动端均可使用。

![登录页](文档/截图/01-登录页.png)

登录页顶部有 **管理员 / 教务人员 / 授课教师 / 学生** 四个身份切换标签，切换后自动填入对应演示账号；也可以手动输入账号密码。登录状态只保留在当前页面内存中，刷新或重新进入系统都会回到登录页面。

## 一、功能概览

| 模块 | 主要能力 |
|---|---|
| 认证与工作台 | 登录页四种身份标签切换并自动填入账号；每次进入系统都需登录；账号密码登录、PBKDF2 加盐哈希、HMAC-SHA256 令牌、修改密码、按角色展示工作台 |
| 基础数据 | 专业、行政班、学生、教师、课程、学期 CRUD；学生/教师账号自动同步；关联删除保护 |
| 教学运行 | 教学班创建、调课、教师/行政班/教室排课冲突校验、在籍学生自动生成选课与空白成绩 |
| 成绩流转 | 教师录入/保存草稿 → 每个学生填写完整平时分、考试分等计权分项后可**逐人提交**（不必等其他学生）→ 全部学生提交后教学班进入待审核 → 教务通过发布/退回修改 → 已发布成绩撤回重审；全程操作日志 |
| 成绩计算 | 课程自定义平时/期中/期末权重（合计 100%），自动计算总评、五级等级与绩点；未完成分项保留为空 |
| 学生服务 | 查看本人已发布成绩、学期与累计 GPA、加权平均分、已获学分、成绩单（可打印/保存 PDF）、周课表 |
| 数据分析 | 五级分布、平均分/及格率/优秀率、教学班成绩明细、班级排行、多学期趋势、学业预警名单 |
| 系统治理 | 用户新增、账号启停用、随机临时密码重置、操作日志检索与分页 |
| 体验与安全 | PC/移动端响应式布局、抽屉导航、空/加载/错误/未保存反馈、按钮级 + 接口级 + 服务层权限校验 |

### 演示账号

| 角色 | 账号 | 密码 | 说明 |
|---|---|---|---|
| 系统管理员 | `admin` | `Admin@123` | 基础数据、用户管理、日志、教学班查看 |
| 教务人员 | `jwc` | `Jwc@123` | 教学班管理、成绩审核、成绩分析 |
| 授课教师 | `T2005` | `Teacher@123` | 当前学期同时有草稿（6/12 人已录入）、待审核、已发布教学班 |
| 学生 | `2025010101` | `Student@123` | 林俊杰，软件工程2025级01班；3 学期 11 门已发布课程 |

> 演示密码用于课程设计演示；正式使用请在“修改密码”中更换，并修改 `.env` 中的数据库密码与 `APP_TOKEN_SECRET`。

## 二、技术栈

- **后端**：Java 21、Spring Boot 4.2.1、Spring Framework 7.1.1、Spring MVC、Spring JDBC `JdbcClient`、HikariCP、Jakarta Bean Validation、H2 2.5.252（开发/测试）、MySQL 驱动。
- **认证**：PBKDF2WithHmacSHA256（120000 次迭代、16 字节随机盐）、HMAC-SHA256 自签无状态令牌、`@RequireRole` 角色拦截、服务层数据域校验。
- **前端**：Vue 3.5.48、Vue Router 4.6.5、Pinia 3.0.4、Element Plus 2.14.10、@element-plus/icons-vue 2.3.2、Vite 7.3.8、TypeScript 5.9.3。
- **测试**：JUnit 5 / Spring Boot Test（13 个用例）、Playwright-core + Microsoft Edge 四角色与移动端实跑验收、H2/MySQL 双数据库脚本核验。
- **部署**：Docker 多阶段构建、Nginx 1.27（静态资源 + SPA history 回退 + `/api` 反向代理 + gzip）、Docker Compose（mysql:8.4 + 后端 + 前端），GitHub Actions 工作流。

## 三、项目结构

```text
大学成绩管理系统/
├─ 后端/                     Spring Boot 4 后端（Maven，JDK 21）
│  ├─ pom.xml、Dockerfile
│  └─ src/main/java/com/zhixing/chengji/
│     ├─ gonggong/ peizhi/ kongzhiqi/ moxing/ cangku/ fuwu/
│     └─ resources/ application*.yml、db/schema.sql、db/data.sql
├─ 前端/                     Vue 3 + TypeScript + Vite 前端
│  ├─ package.json、vite.config.ts、Dockerfile、nginx.conf
│  └─ src/ jiekou/ zhuangtai/ luyou/ buju/ zujian/ shitu/ gongju/ yangshi/
├─ 数据库/
│  ├─ 建表语句.sql            11 张表、外键、唯一键、CHECK、索引
│  └─ 测试数据.sql            确定性全量测试数据（MySQL 版本）
├─ 脚本/                     种子数据生成脚本与数据概览
├─ 文档/
│  ├─ 大学成绩管理系统-课程设计报告.docx   （54页，含 AI 开发过程记录附录）
│  ├─ AI使用说明与开发过程记录.md
│  ├─ 答辩演示-大学成绩管理系统.pptx
│  ├─ 答辩讲稿与常见问答.md
│  ├─ 测试与验收记录.md
│  ├─ 图表/（3张自绘示意图）  截图/（20张真实运行截图）
├─ 提交材料/                 最终提交用压缩包、报告、AI 记录、答辩 PPT
├─ docker-compose.yml、.env.example、.gitignore、README.md
└─ .github/workflows/ci.yml   GitHub Actions 自动测试 + Docker Compose 冒烟
```

## 四、快速开始

### 方式 A：Docker Compose（推荐，需已安装 Docker）

```powershell
# 在项目根目录
Copy-Item .env.example .env      # Linux/macOS 用 cp
# 编辑 .env：至少修改 MYSQL_PASSWORD、MYSQL_ROOT_PASSWORD、APP_TOKEN_SECRET
docker compose up -d --build
docker compose ps
```

等待三个服务健康后，打开 **http://localhost:8080**（若修改 `WEB_PORT` 则用对应端口）。首次启动时 MySQL 容器会自动执行挂载的 `数据库/建表语句.sql` 与 `数据库/测试数据.sql`，无需手工建表。

```powershell
docker compose logs -f backend       # 查看后端日志
docker compose down                  # 停止（保留数据库卷）
docker compose down -v               # 停止并删除数据库卷（重置演示数据，谨慎）
```

**Compose 服务说明**

| 服务 | 镜像/构建 | 对外端口 | 说明 |
|---|---|---|---|
| `frontend` | `./前端` 构建 → `nginx:1.27-alpine` | `${WEB_PORT:-8080}:80` | 托管前端并对 `/api` 反向代理到 backend |
| `backend` | `./后端` 构建 | 仅内部 8080 | `SPRING_PROFILES_ACTIVE=mysql`，连接 mysql 服务 |
| `mysql` | `mysql:8.4` | 仅内部 3306 | 数据卷 `zhixing-mysql-data`，首次初始化 SQL |

> **关于 Docker 验证的说明（如实标注）**：**GitHub Actions 的 Docker Compose 构建与冒烟已在 2026-12-30 实际运行成功**：工作流在 Ubuntu 运行器上构建并启动 MySQL 8.4、后端、前端三个容器，等待服务健康并验证关键 HTTP 接口，全部通过；运行链接见下方“GitHub 与提交材料”。本机 Windows 上已安装 Docker Desktop 4.103.0，但系统缺少 WSL2，因此本机 Docker 引擎尚不能启动；这属于演示环境差异，不影响上述真实 Docker 验证结果。

### 方式 B：本地开发（默认 H2，零数据库配置）

前置：**JDK 21**、Maven 3.9+、Node.js 20.19+（推荐 22/24）与 npm。系统默认 Java 11 不够，请把 `JAVA_HOME` 指向 JDK 21。

```powershell
# 终端 1：启动后端（H2，自动加载建表与种子数据）
cd 后端
mvn spring-boot:run

# 终端 2：启动前端开发服务器
cd 前端
npm install
npm run dev
```

打开 **http://localhost:5173**。前端 Vite 把 `/api` 代理到 `http://127.0.0.1:8080`；可通过环境变量 `VITE_API_TARGET` 修改目标。

生产构建本地预览：

```powershell
cd 前端
npm run build
npm run preview        # http://localhost:4173，/api 同样代理到后端
```

### 方式 C：本地使用 MySQL

1. 创建数据库并导入脚本：

```sql
CREATE DATABASE zhixing_grade CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE zhixing_grade;
SOURCE 数据库/建表语句.sql;
SOURCE 数据库/测试数据.sql;
```

2. 设置环境变量并以 `mysql` profile 启动后端：

```powershell
$env:SPRING_PROFILES_ACTIVE = "mysql"
$env:DB_URL = "jdbc:mysql://127.0.0.1:3306/zhixing_grade?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai&useSSL=false&allowPublicKeyRetrieval=true"
$env:DB_USERNAME = "gradebook"
$env:DB_PASSWORD = "你的数据库密码"
$env:APP_TOKEN_SECRET = "至少24个字符的随机密钥"
cd 后端
mvn spring-boot:run
```

> 脚本用于初始化空库，`建表语句.sql` 开头会 `DROP TABLE IF EXISTS` 同名表，请勿在已有正式数据的数据库直接执行。

## 五、主要接口（节选）

所有接口以 `/api` 开头，除登录与健康检查外均需 `Authorization: Bearer <token>`。统一响应结构：`{ success, message, data, timestamp }`。

| 方法 | 路径 | 角色 | 说明 |
|---|---|---|---|
| POST | `/api/auth/login` | 公开 | 登录并签发令牌 |
| GET | `/api/auth/me`；PUT `/api/auth/password` | 已登录 | 当前用户档案；修改本人密码 |
| GET | `/api/dashboard` | 已登录 | 角色化工作台数据 |
| GET/POST/PUT/DELETE | `/api/teaching-classes...` | 读：已登录并按角色过滤；写：ADMIN/ACADEMIC | 教学班列表、详情、新建、调课、删除 |
| GET | `/api/teaching-classes/{id}/sheet` | ADMIN/ACADEMIC/TEACHER | 成绩明细（教师仅本人教学班；每行含 submittedAt） |
| PUT | `/api/teaching-classes/{id}/grades` | TEACHER | 保存成绩草稿（仅本人 DRAFT，已提交学生不能再改） |
| POST | `/api/teaching-classes/{id}/grades/{gradeId}/submit` | TEACHER | 逐人提交：该生平时的分项全部完整即可提交，不等待其他学生 |
| POST | `/api/teaching-classes/{id}/submit` | TEACHER | 批量提交所有已填写完整的学生；未完整者仍可继续录入，全部提交后进入 SUBMITTED |
| POST | `/api/teaching-classes/{id}/review` | ACADEMIC | `APPROVE` 通过发布 / `RETURN` 退回（必填意见） |
| POST | `/api/teaching-classes/{id}/reopen` | ACADEMIC | 撤回重审（必填原因） |
| GET | `/api/my/grades`；`/api/my/transcript` | STUDENT | 本人已发布成绩、成绩单与 GPA |
| GET | `/api/analytics/overview` | ADMIN/ACADEMIC/TEACHER | 分布、课程明细、班级排行、趋势、预警 |
| GET | `/api/health` | 公开 | 健康检查 |

完整 49 个接口映射可按控制器源码查看：`后端/src/main/java/com/zhixing/chengji/kongzhiqi/`。

## 六、测试与验证结果

- 后端自动化测试：**13 / 13 通过**（`ChengjiJisuanqiCeshi` 5 个 + `GongzuoliuJichengCeshi` 8 个，Maven `mvn test`）。
- 数据库：`数据库/建表语句.sql`、`数据库/测试数据.sql` 在隔离 MySQL 8.0.46 实例实际导入成功；H2 测试/开发环境每次启动自动完成建表与种子载入。
- 前端：`vue-tsc --noEmit` 0 错误；`vite build` 成功（1698 个模块，主 JS gzip 约 353KB）。
- 浏览器端到端：Playwright-core + Edge 完成四角色主要页面巡检、管理员新建/删除专业、教师补录 12 个空成绩→保存→提交、教务审核通过发布、学生成绩单、移动端 390×844 抽屉导航与横向溢出检查；无 console/page error。
- Compose：GitHub Actions 的“Docker Compose 构建与冒烟”已实际构建并启动 MySQL / 后端 / 前端容器，服务健康检查与关键 HTTP 接口验证成功（详见“GitHub 与提交材料”）；本机 Windows 暂无 WSL2，尚未在本机启动 Docker 引擎。

详细数据、用例与性能记录见 [测试与验收记录](文档/测试与验收记录.md)。2026-12-23 已将界面和答辩 PPT 统一调整为简洁风格，并重新生成报告、截图与验收记录。2026-12-29 又将前端强调色改为橙色；报告与 PPT 中的界面图仍是 12-23 的蓝色版本。

## 七、报告、AI 记录与答辩材料

- [大学成绩管理系统-课程设计报告.docx](文档/大学成绩管理系统-课程设计报告.docx)（54 页，按模板封面/目录/章节撰写；目录页码逐项回填；**附录4 为 AI 使用说明与开发过程记录**）
- [AI使用说明与开发过程记录.md](文档/AI使用说明与开发过程记录.md)（Markdown 提交版）
- [答辩演示-大学成绩管理系统.pptx](文档/答辩演示-大学成绩管理系统.pptx)
- [答辩讲稿与常见问答.md](文档/答辩讲稿与常见问答.md)
- [报告预览.pdf](文档/报告预览.pdf)（最终排版预览，便于快速查看）
- 所有截图在 `文档/截图/`，架构图/状态图/E-R 图在 `文档/图表/`。

### AI 使用声明（摘要）

本项目使用 **DeepSeek deepseek-flash 模型**，通过 **DeepSeek Harness 桌面端编码代理**进行多轮人机协作，用于需求/设计梳理、后端与前端编码、SQL 与测试数据生成、自动化测试与浏览器验收、部署配置及文档/报告/答辩材料整理。AI 不是系统运行时的一部分，也没有用于 AI 图像生成；所有系统截图均来自真实运行。完整的使用说明、参与功能、开发过程记录、遇到的问题和核验方式见上述独立 Markdown 文件及报告附录4。该记录只整理 AI 的开发工作过程，不包含问答对话。

## 八、GitHub 与提交材料

项目已上传到 GitHub：[leiwk/zhixing-gradebook](https://github.com/leiwk/zhixing-gradebook)

GitHub Actions 运行记录：[大学成绩管理系统 CI #52657079276](https://github.com/leiwk/zhixing-gradebook/actions/runs/52657079276)（2026-12-30）。后端测试、前端类型检查与构建、Docker Compose 构建与冒烟三个 job 全部成功，其中 Docker job 实际执行了 `docker compose up -d --build`、等待三个服务健康并验证关键 HTTP 接口。

本地仓库已关联该远程仓库，后续修改可直接：

```powershell
git init
git add .
git commit -m "feat: 大学成绩管理系统课程设计"
git branch -M main
git remote add origin <你的 GitHub 仓库地址>
git push -u origin main
```

每次推送到 `main` 分支后，Actions 会运行 `.github/workflows/ci.yml`（后端 13 项测试、前端类型检查与构建、Docker Compose 构建与 HTTP 冒烟）。本机 Docker Desktop 已安装；如果要在本机演示容器，先以管理员身份执行 `wsl --install` 并按提示重启，再启动 Docker Desktop 后执行 `docker compose up -d --build`。

最终提交材料位于 `提交材料/`：

| 文件 | 说明 |
|---|---|
| `源代码与SQL.zip` | 源代码 + 建表/测试 SQL + 部署与文档源文件；**< 2MB**，不含 target、node_modules、dist、运行工具与截图大文件 |
| `大学成绩管理系统-课程设计报告.docx` | Word 设计报告（与 文档/ 中报告相同） |
| `AI使用说明与开发过程记录.md` | AI 使用说明与开发过程记录 Markdown |
| `答辩演示-大学成绩管理系统.pptx` | 答辩用 PPT |

## 九、常见问题

- **8080 端口被占用？** 在 `.env` 中改 `WEB_PORT` 后重新 `docker compose up -d`。
- **重新导入演示数据没有生效？** MySQL 入口 SQL 只在数据卷首次创建时执行。需重置时执行 `docker compose down -v`（会清空数据库）后再 `up -d --build`。
- **后端启动提示 Java 版本不对？** Spring Boot 4 需要 Java 17+，本项目使用 Java 21，请设置 `JAVA_HOME` 并确认 `mvn -v` 显示 Java 21。
- **登录提示用户名或密码错误？** 演示账号区分大小写：`admin` / `Admin@123`、`jwc` / `Jwc@123`、`T2005` / `Teacher@123`、`2025010101` / `Student@123`；如已重置密码，请使用新密码。
- **为什么学生看不到某门成绩？** 只有教学班成绩状态为“已发布（PUBLISHED）”且总评完整的课程才会出现在学生端；草稿与待审核均不可见。
- **如何演示完整审批流程？** 用 `T2005` 登录 → “我的教学班” → 对“嵌入式系统设计实践（计算机科学与技术2025级01班）”草稿点“继续录入”。已录入完整的学生行可单独点“提交”（未填完整平时分和考试分时按钮不可用）；补录其他学生并逐个提交，或点“提交已填完学生”批量提交所有完整行。未提交的学生保持可编辑；全部 12 人提交后教学班自动变为“待审核”。再用 `jwc` 登录 → “成绩审核” / 直接打开该教学班 → 审核通过并发布。演示后重启 H2 后端或 `docker compose down -v` 可恢复初始数据。

---

**课程设计信息**：江西理工大学工业软件学院 · Java Web应用 · 2026-2027学年第一学期 · 指导教师 刘廷苍。
