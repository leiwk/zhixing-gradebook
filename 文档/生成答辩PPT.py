#!/usr/bin/env python3
"""生成答辩演示 PPTX（16:9，15 页）及每页演讲者备注。"""

from __future__ import annotations

import re
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "文档"
CHARTS = DOCS / "图表"
SHOTS = DOCS / "截图"
CACHE = DOCS / "答辩缓存"
OUT = DOCS / "答辩演示-大学成绩管理系统.pptx"

# Palette
INK = "173D34"
INK_DEEP = "0E2A23"
INK_SOFT = "255B4C"
JADE = "1E6A58"
JADE_LIGHT = "E7F2EE"
GOLD = "C9A15D"
GOLD_LIGHT = "F5ECDA"
CLAY = "BC6842"
CLAY_LIGHT = "F8EAE1"
BLUE = "4E7898"
BLUE_LIGHT = "EAF1F7"
PAPER = "F6F3EC"
PAPER_DEEP = "EFEBE1"
WHITE = "FFFFFF"
TEXT = "263731"
TEXT_2 = "536660"
MUTED = "7F8C86"
LINE = "DED6C7"
RED = "B34E43"
GREEN = "2F826B"

BODY = "Microsoft YaHei"
SERIF = "SimSun"


def rgb(hexstr: str) -> RGBColor:
    return RGBColor.from_string(hexstr)


def set_run_font(run, size=18, bold=False, color=TEXT, font=BODY, italic=False, spacing=None):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = rgb(color)
    rpr = run._r.get_or_add_rPr()
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = etree.SubElement(rpr, qn("a:ea"))
    ea.set("typeface", font)
    if spacing is not None:
        rpr.set("spc", str(int(spacing * 100)))


def add_text(slide, x, y, w, h, text, size=18, color=TEXT, bold=False, font=BODY, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, spacing=1.15, margin=0, italic=False, char_spacing=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = anchor
    lines = str(text).split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_before = Pt(0)
        p.space_after = Pt(2)
        p.line_spacing = spacing
        r = p.add_run()
        r.text = line
        set_run_font(r, size=size, bold=bold, color=color, font=font, italic=italic, spacing=char_spacing)
    return tb


def add_rect(slide, x, y, w, h, fill=WHITE, line=None, radius=None, line_width=1.0):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius is not None else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius is not None:
        try:
            shape.adjustments[0] = radius
        except Exception:
            pass
    if fill:
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(fill)
    else:
        shape.fill.background()
    if line:
        shape.line.color.rgb = rgb(line)
        shape.line.width = Pt(line_width)
    else:
        shape.line.fill.background()
    try:
        shape.shadow.inherit = False
    except Exception:
        pass
    shape.text_frame.text = ""
    return shape


def add_circle(slide, x, y, d, fill, line=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    if line:
        shape.line.color.rgb = rgb(line)
    else:
        shape.line.fill.background()
    try:
        shape.shadow.inherit = False
    except Exception:
        pass
    return shape


def add_line(slide, x1, y1, x2, y2, color=LINE, width=1.5):
    connector = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    connector.line.color.rgb = rgb(color)
    connector.line.width = Pt(width)
    return connector


def add_pill(slide, x, y, w, h, text, fill, color, size=11.5, bold=False, line=None):
    shape = add_rect(slide, x, y, w, h, fill=fill, line=line, radius=0.5)
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = False
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    set_run_font(r, size=size, bold=bold, color=color)
    return shape


def add_picture(slide, path, x, y, w=None, h=None, crop_top=0, crop_bottom=0, crop_left=0, crop_right=0):
    kwargs = {}
    if w is not None:
        kwargs["width"] = Inches(w)
    if h is not None:
        kwargs["height"] = Inches(h)
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), **kwargs)
    pic.crop_top = crop_top
    pic.crop_bottom = crop_bottom
    pic.crop_left = crop_left
    pic.crop_right = crop_right
    return pic


def set_bg(slide, color):
    background = slide.background
    background.fill.solid()
    background.fill.fore_color.rgb = rgb(color)


def add_header(slide, eyebrow, title, subtitle=None):
    add_text(slide, 0.65, 0.34, 10.5, 0.3, eyebrow, size=10.5, color=CLAY, bold=True, char_spacing=1.3)
    add_text(slide, 0.65, 0.60, 11.9, 0.62, title, size=25, color=INK, bold=True, font=SERIF)
    if subtitle:
        add_text(slide, 0.67, 1.12, 12.0, 0.34, subtitle, size=12.5, color=MUTED)
    # thin gold rule next to eyebrow
    add_line(slide, 0.65, 1.50 if subtitle else 1.30, 12.66, 1.50 if subtitle else 1.30, color=LINE, width=0.8)


def add_footer(slide, idx):
    add_text(slide, 0.65, 7.18, 8.2, 0.2, "知行成绩 · 大学成绩管理系统 ｜ Java Web应用课程设计答辩", size=9, color=MUTED)
    add_text(slide, 11.8, 7.18, 0.86, 0.2, f"{idx:02d} / 15", size=9, color=MUTED, align=PP_ALIGN.RIGHT)


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def crop_image(src: Path, box: tuple[int, int, int, int], name: str, max_w=1500, quality=88) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    dst = CACHE / name
    with Image.open(src) as img:
        img = img.crop(box).convert("RGB")
        if img.width > max_w:
            img = img.resize((max_w, int(img.height * max_w / img.width)), Image.Resampling.LANCZOS)
        img.save(dst, "JPEG", quality=quality, optimize=True)
    return dst


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ============================================================ 01 Cover
    s = prs.slides.add_slide(blank)
    set_bg(s, INK_DEEP)
    add_circle(s, 8.5, -2.2, 7.4, "153D34")  # big subtle circle
    add_circle(s, 10.15, 1.15, 4.1, "194639")
    add_circle(s, 11.2, 2.2, 2.0, "1A5041")
    add_text(s, 8.15, 0.8, 5.1, 6.3, "绩", size=320, color="1B473B", bold=True, font=SERIF, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    # brand
    add_rect(s, 0.62, 0.55, 0.58, 0.58, fill=GOLD_LIGHT, radius=0.25)
    add_text(s, 0.62, 0.61, 0.58, 0.43, "知", size=26, color=INK, bold=True, font=SERIF, align=PP_ALIGN.CENTER)
    add_text(s, 1.36, 0.53, 4.0, 0.45, "知行成绩", size=25, color=WHITE, bold=True, font=SERIF)
    add_text(s, 1.37, 0.98, 5.0, 0.25, "ZHIXING GRADEBOOK", size=9.5, color="A8BBB3", char_spacing=1.5)
    add_pill(s, 10.65, 0.6, 2.0, 0.36, "2026-2027 · 第一学期", "1C493D", "E8CF9E", size=10.5)
    # title
    add_text(s, 0.66, 2.12, 8.6, 0.36, "JAVA WEB 应用课程设计答辩", size=11, color=GOLD, bold=True, char_spacing=1.5)
    add_text(s, 0.62, 2.54, 9.7, 1.0, "大学成绩管理系统", size=48, color=WHITE, bold=True, font=SERIF)
    add_text(s, 0.68, 3.62, 9.7, 0.7, "让每一份成绩，有据可循。", size=25, color="E6C78D", font=SERIF)
    add_text(s, 0.70, 4.46, 8.6, 0.5, "四类角色 · 全流程成绩流转 · 可验证的数据与部署", size=15, color="B6C8C0")
    for i, (label, fill) in enumerate([("Spring Boot 4.2.1", "1C4D40"), ("Vue 3.5", "1C4D40"), ("MySQL 8.4", "1C4D40"), ("Docker Compose", "1C4D40")]):
        add_pill(s, 0.68 + i * 1.96, 5.22, 1.78, 0.38, label, fill, "DDEAE4", size=11)
    add_line(s, 0.68, 6.25, 8.4, 6.25, color="315B50", width=1)
    add_text(s, 0.68, 6.45, 8.8, 0.32, "答辩人：雷文坤   ·   学号：1120245723   ·   软件开发244班", size=13, color="E7EFEA", bold=True)
    add_text(s, 0.68, 6.86, 8.8, 0.3, "指导教师：刘廷苍   ·   江西理工大学工业软件学院   ·   2026年12月", size=11, color="A2B6AE")
    add_notes(s, "各位老师上午好，我是软件开发244班的雷文坤。我带来的课程设计题目是“大学成绩管理系统——知行成绩”。接下来我会从选题、架构、核心流程、系统演示、测试部署与总结几个方面进行汇报，并现场演示一条完整的成绩流转链路。")

    # ============================================================ 02 Outline
    s = prs.slides.add_slide(blank)
    set_bg(s, PAPER)
    add_header(s, "PRESENTATION MAP", "汇报路线", "从真实教学痛点出发，用可验证的系统交付回答问题")
    agenda = [
        ("01", "选题与目标", "为什么做成绩管理系统，解决什么问题"),
        ("02", "架构与数据", "分层架构、技术选型、数据模型与全量种子"),
        ("03", "核心流程与实现", "成绩状态机、计算口径、权限边界"),
        ("04", "界面与演示路线", "设计系统、核心页面与 4 步现场演示"),
        ("05", "测试与部署", "13 项测试、浏览器验收、Docker/CI"),
        ("06", "AI 使用与反思", "人机协作方式、核验过程、局限与展望"),
    ]
    for i, (num, title, desc) in enumerate(agenda):
        col, row = i % 2, i // 2
        x, y = 0.65 + col * 6.12, 1.67 + row * 1.42
        add_rect(s, x, y, 5.78, 1.19, fill=WHITE, line=LINE, radius=0.08)
        add_text(s, x + 0.22, y + 0.22, 0.76, 0.7, num, size=27, color=GOLD, bold=True, font=SERIF)
        add_text(s, x + 1.02, y + 0.16, 4.5, 0.35, title, size=17, color=INK, bold=True)
        add_text(s, x + 1.02, y + 0.58, 4.55, 0.36, desc, size=11.5, color=MUTED)
    add_rect(s, 0.65, 6.1, 12.03, 0.72, fill=JADE_LIGHT, line=None, radius=0.12)
    add_text(s, 0.88, 6.24, 3.2, 0.4, "现场演示路线", size=13, color=JADE, bold=True)
    add_text(s, 2.82, 6.24, 9.6, 0.4, "教师补录并提交  →  教务审核发布  →  学生查看成绩单  →  管理员回看日志", size=13, color=INK, bold=True)
    add_footer(s, 2)
    add_notes(s, "汇报分为六个部分。我会把重点放在两条线上：一条是成绩从草稿到发布的状态流转，另一条是支撑它可靠运行的数据、权限与测试。最后现场演示教师、教务、学生三角色的真实操作。")

    # ============================================================ 03 Background / goals
    s = prs.slides.add_slide(blank)
    set_bg(s, PAPER)
    add_header(s, "01 / WHY", "从真实教务痛点，到一套可信的成绩底座", "成绩不只是分数，更是培养方案、学业预警与教学质量评价的数据资产")
    add_rect(s, 0.65, 1.68, 6.02, 4.1, fill=INK, line=None, radius=0.06)
    add_text(s, 0.96, 1.93, 4.8, 0.35, "传统方式的三道坎", size=13, color=GOLD, bold=True, char_spacing=1.2)
    pains = [
        ("01", "成绩汇总分散", "Excel 模板版本多，教师、教务之间靠邮件和 U 盘传递，容易错行漏行。"),
        ("02", "审核链路不透明", "谁在什么时候提交、退回、改动过哪门课，缺少一条可查询的痕迹。"),
        ("03", "数据价值沉睡", "及格率、成绩分布、学业预警往往在期末后手工统计，反馈滞后。"),
    ]
    for i, (num, title, desc) in enumerate(pains):
        y = 2.5 + i * 1.02
        add_text(s, 0.98, y, 0.5, 0.4, num, size=18, color="D9B878", bold=True, font=SERIF)
        add_text(s, 1.55, y - 0.02, 4.8, 0.3, title, size=16, color=WHITE, bold=True)
        add_text(s, 1.55, y + 0.33, 4.75, 0.48, desc, size=11.2, color="B2C6BD")
    goals = [
        ("业务闭环", "草稿 → 待审核 → 已发布\n退回、撤回均可追溯", JADE_LIGHT, JADE),
        ("数据可信", "权重计算由服务端统一\n11 张表、外键/CHECK 约束", BLUE_LIGHT, BLUE),
        ("权限清晰", "角色注解 + 数据域双层控制\n教师只看本人、学生只见已发布", GOLD_LIGHT, "8C6A2F"),
        ("数据驱动", "分布、趋势、排行、预警\n从成绩数据反哺教学改进", CLAY_LIGHT, CLAY),
    ]
    for i, (title, desc, light, accent) in enumerate(goals):
        col, row = i % 2, i // 2
        x, y = 6.95 + col * 2.93, 1.68 + row * 2.06
        add_rect(s, x, y, 2.76, 1.88, fill=WHITE, line=LINE, radius=0.08)
        add_rect(s, x, y, 0.08, 1.88, fill=accent, line=None, radius=0.05)
        add_text(s, x + 0.25, y + 0.2, 2.3, 0.4, title, size=17, color=INK, bold=True, font=SERIF)
        add_text(s, x + 0.25, y + 0.7, 2.35, 0.9, desc, size=11.2, color=TEXT_2, spacing=1.35)
    add_text(s, 0.65, 6.12, 12.1, 0.3, "交付规模", size=11, color=CLAY, bold=True, char_spacing=1.2)
    stats = [("4 类角色", "管理员 · 教务 · 教师 · 学生"), ("11 张业务表", "MySQL 8.4 / H2 同构"), ("48 个接口", "统一 /api 与响应封装"), ("1,344 条成绩", "覆盖 3 个学期 · 112 个教学班")]
    for i, (num, desc) in enumerate(stats):
        x = 0.65 + i * 3.06
        add_text(s, x, 6.47, 2.8, 0.38, num, size=22, color=INK, bold=True, font=SERIF)
        add_text(s, x + 0.01, 6.88, 2.8, 0.24, desc, size=10.3, color=MUTED)
    add_footer(s, 3)
    add_notes(s, "选择成绩管理系统，是因为它是高校里高频、敏感、参与角色多的核心教务场景。传统方式的三个问题是汇总分散、审核不透明、数据难分析。针对这三点，我确立了业务闭环、数据可信、权限清晰、数据驱动四个目标，并准备了覆盖多专业、多班级、多课程、多状态的 1344 条成绩数据。")

    # ============================================================ 04 Roles
    s = prs.slides.add_slide(blank)
    set_bg(s, PAPER)
    add_header(s, "01 / WHO", "四类角色，职责分离，又共享一条业务主线", "系统把“谁可以做什么、能看到哪些数据”做成服务端不可绕过的约束")
    roles = [
        ("管", "系统管理员", "基础数据维护\n账号与密码治理\n操作日志审计", "全局数据 · 不代录、不代审", "A38A5E", "F7EFE0"),
        ("教", "教务人员", "教学班与排课\n成绩审核、退回、撤回重审\n全校成绩分析", "全局教学数据 · 不维护基础数据", "5A7F9B", "EAF1F7"),
        ("师", "授课教师", "查看本人教学班\n录入、保存、提交成绩\n本人课程质量分析", "仅本人任教教学班", "2B7B66", "E6F2ED"),
        ("学", "学生", "查看已发布成绩\n成绩单、GPA、课表\n关注学业提醒", "仅本人成绩与本班课表", "A45F3C", "F8EAE1"),
    ]
    for i, (glyph, title, duties, scope, accent, light) in enumerate(roles):
        x = 0.65 + i * 3.07
        add_rect(s, x, 1.65, 2.87, 3.95, fill=WHITE, line=LINE, radius=0.07)
        add_circle(s, x + 0.22, 1.88, 0.62, light)
        add_text(s, x + 0.22, 1.96, 0.62, 0.4, glyph, size=24, color=accent, bold=True, font=SERIF, align=PP_ALIGN.CENTER)
        add_text(s, x + 0.23, 2.68, 2.4, 0.38, title, size=19, color=INK, bold=True, font=SERIF)
        add_text(s, x + 0.23, 3.15, 2.45, 1.2, duties, size=12.2, color=TEXT_2, spacing=1.55)
        add_rect(s, x + 0.2, 4.6, 2.47, 0.76, fill=light, line=None, radius=0.12)
        add_text(s, x + 0.32, 4.69, 2.25, 0.55, scope, size=10.7, color=accent, bold=True, spacing=1.25)
    add_rect(s, 0.65, 5.87, 12.06, 0.9, fill=INK, line=None, radius=0.14)
    add_text(s, 0.92, 6.02, 1.6, 0.5, "一条成绩主线", size=13, color="E5C589", bold=True)
    add_text(s, 2.84, 6.0, 9.5, 0.6, "教师录入 / 提交   →   教务审核 / 退回 / 撤回   →   学生查询 / 反馈   →   管理端可追溯留痕", size=13.5, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    add_footer(s, 4)
    add_notes(s, "系统有四类角色。管理员负责基础数据与账号治理，教务负责教学班和成绩审核，教师负责本人教学班的成绩录入与提交，学生只查看已经发布的本人成绩。这里强调：前端的按钮隐藏只是体验优化，真正的权限判断在拦截器、角色注解和服务层数据域校验中完成。")

    # ============================================================ 05 Architecture full image
    s = prs.slides.add_slide(blank)
    set_bg(s, "F5F2EA")
    add_picture(s, CHARTS / "图1-系统总体架构图.png", 0.52, 0.44, w=12.3)
    add_footer(s, 5)
    add_notes(s, "这是系统的总体架构。前端是 Vue 3 单页应用，生产环境由 Nginx 托管并反向代理 /api；后端是 Spring Boot 4 单体应用，按接入安全、接口校验、业务服务、持久层分工；数据层开发用 H2、部署用 MySQL 8.4。所有环境使用同一套代码，通过 profile 和环境变量切换。")

    # ============================================================ 06 Data model
    s = prs.slides.add_slide(blank)
    set_bg(s, PAPER)
    add_header(s, "02 / DATA", "数据模型与测试数据：让演示贴近真实高校", "专业 → 行政班 → 学生；教学班连接课程、教师、学期；选课与成绩成对生成")
    er = crop_image(CHARTS / "图3-数据库E-R图.png", (0, 0, 2560, 1760), "ER-slide.jpg", max_w=1500)
    add_rect(s, 0.6, 1.62, 7.48, 5.18, fill=WHITE, line=LINE, radius=0.04)
    add_picture(s, er, 0.72, 1.72, w=7.24)
    metrics = [("4", "专业"), ("12", "行政班"), ("144", "学生"), ("18", "教师"), ("45", "课程"), ("112", "教学班"), ("1,344", "选课 / 成绩"), ("164", "账号")]
    for i, (num, label) in enumerate(metrics):
        col, row = i % 2, i // 2
        x, y = 8.3 + col * 2.24, 1.64 + row * 0.82
        add_text(s, x, y, 1.75, 0.42, num, size=24, color=INK, bold=True, font=SERIF)
        add_text(s, x + 0.01, y + 0.42, 1.8, 0.23, label, size=10.5, color=MUTED)
    add_rect(s, 8.3, 5.13, 4.35, 1.68, fill=JADE_LIGHT, line=None, radius=0.08)
    add_text(s, 8.5, 5.28, 3.9, 0.3, "全量业务数据", size=12.5, color=JADE, bold=True)
    add_text(s, 8.5, 5.63, 3.98, 0.95, "3 个学期 · 112 个教学班\n已发布 82 ｜ 待审核 12 ｜ 草稿 18\n当前学期 48 个教学班 · 216 条已发布成绩", size=11.3, color=INK, spacing=1.38)
    add_pill(s, 8.3, 6.88, 4.35, 0.3, "演示教师 T2005：草稿 6/12 · 待审核 · 已发布 三种状态齐全", WHITE, TEXT_2, size=9.4, line=LINE)
    add_footer(s, 6)
    add_notes(s, "数据模型以成绩为中心：专业、行政班、学生构成学籍主线；课程、教师、学期与教学班连接；教学班与学生通过选课表形成多对多，同时每条选课对应一条成绩。种子数据覆盖 4 个专业、12 个班、144 名学生、45 门课程、112 个教学班和 1344 条成绩。当前学期 48 个教学班中，三种成绩状态都有，便于演示。")

    # ============================================================ 07 State diagram
    s = prs.slides.add_slide(blank)
    set_bg(s, "F6F3EC")
    add_picture(s, CHARTS / "图2-成绩流转状态图.png", 0.5, 0.52, w=12.33)
    add_rect(s, 0.65, 6.72, 12.0, 0.42, fill=INK, line=None, radius=0.2)
    add_text(s, 0.88, 6.78, 11.65, 0.3, "关键实现：仅 DRAFT 可由授课教师修改 · 提交前校验全部学生总评完整 · 退回与撤回必须填写原因 · 每次流转写入 operation_logs", size=10.9, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_footer(s, 7)
    add_notes(s, "这是系统最核心的业务流程。教学班状态从草稿开始，教师可反复保存；提交后进入待审核，教师端锁定；教务审核通过后变为已发布，学生才可见。教务可退回待审核成绩，也可对已发布成绩撤回重审，二者都必须填写原因，且全过程写日志。状态判断全部在服务端，不依赖前端。")

    # ============================================================ 08 Calculation & permission
    s = prs.slides.add_slide(blank)
    set_bg(s, PAPER)
    add_header(s, "03 / RULES", "算得准，也改不了不该改的：计算口径与权限边界", "把会引发争议的业务规则，做成统一、可测试、不可绕过的代码")
    add_rect(s, 0.65, 1.67, 6.45, 4.82, fill=WHITE, line=LINE, radius=0.06)
    add_text(s, 0.92, 1.86, 5.8, 0.36, "统一计算口径 · ScoreCalculator", size=14, color=JADE, bold=True)
    add_text(s, 0.92, 2.3, 5.86, 0.98, "总评 = 平时×w₁ + 期中×w₂ + 期末×w₃\n（三项权重非负，合计 = 100%，保留两位小数）", size=19, color=INK, bold=True, font=SERIF, spacing=1.38)
    add_pill(s, 0.92, 3.24, 1.68, 0.34, "权重为 0 的分项忽略", GOLD_LIGHT, "8C6A2F", size=10.3)
    add_pill(s, 2.72, 3.24, 2.4, 0.34, "草稿可缺项 · 总评置空", BLUE_LIGHT, BLUE, size=10.3)
    add_pill(s, 5.25, 3.24, 1.7, 0.34, "提交必须全部完整", JADE_LIGHT, JADE, size=10.3)
    add_rect(s, 0.92, 3.76, 5.86, 0.62, fill=PAPER, line=None, radius=0.1)
    add_text(s, 1.05, 3.9, 5.58, 0.4, "89×30% + 76×20% + 84×50% = 83.9 → 良好 · 3.00", size=11.8, color=INK, bold=True)
    add_text(s, 0.92, 4.68, 2.8, 0.3, "五级制与绩点", size=12.6, color=TEXT, bold=True)
    grades = [("优秀", "90–100", "4.0", JADE_LIGHT, JADE), ("良好", "80–89", "3.0", "E3F1ED", JADE), ("中等", "70–79", "2.0", BLUE_LIGHT, BLUE), ("及格", "60–69", "1.0", GOLD_LIGHT, "8C6A2F"), ("不及格", "<60", "0.0", CLAY_LIGHT, RED)]
    for i, (label, rng, gp, bg, fg) in enumerate(grades):
        x = 0.92 + i * 1.17
        add_rect(s, x, 5.08, 1.05, 1.02, fill=bg, line=None, radius=0.1)
        add_text(s, x, 5.18, 1.05, 0.25, label, size=10.8, color=fg, bold=True, align=PP_ALIGN.CENTER)
        add_text(s, x, 5.45, 1.05, 0.22, rng, size=9.6, color=TEXT_2, align=PP_ALIGN.CENTER)
        add_text(s, x, 5.69, 1.05, 0.3, gp, size=16, color=fg, bold=True, font=SERIF, align=PP_ALIGN.CENTER)
    add_rect(s, 7.32, 1.67, 5.39, 4.82, fill=INK, line=None, radius=0.06)
    add_text(s, 7.6, 1.88, 4.8, 0.34, "四道权限锁", size=14, color="E5C589", bold=True)
    locks = [
        ("01", "令牌与时效", "HMAC-SHA256 签名；默认 8 小时过期；账号停用立即失效"),
        ("02", "角色注解", "@RequireRole 在拦截器统一校验，越权返回 403"),
        ("03", "数据域校验", "教师只能访问本人教学班；学生只能读取本人已发布记录"),
        ("04", "数据库与审计", "外键/唯一键/CHECK + 操作日志；高风险动作二次确认"),
    ]
    for i, (num, title, desc) in enumerate(locks):
        y = 2.44 + i * 0.92
        add_text(s, 7.62, y, 0.45, 0.35, num, size=16, color=GOLD, bold=True, font=SERIF)
        add_text(s, 7.62 + 0.58, y - 0.02, 4.5, 0.3, title, size=14.5, color=WHITE, bold=True)
        add_text(s, 7.62 + 0.58, y + 0.3, 4.45, 0.48, desc, size=10.7, color="B5C9C0", spacing=1.25)
    add_text(s, 0.65, 6.72, 12.05, 0.32, "安全细节：PBKDF2WithHmacSHA256 / 120000 次迭代 / 16 字节随机盐 / 常量时间比较  ·  新账号随机临时密码只展示一次", size=10.8, color=MUTED)
    add_footer(s, 8)
    add_notes(s, "成绩计算由唯一的 ScoreCalculator 完成：按课程权重加权，四舍五入保留两位小数，再按五级制映射绩点。草稿允许缺项，但缺计权分项时总评为空，提交前再检查完整性。右侧是四道权限锁：令牌、角色注解、数据域校验、数据库约束与审计，四层共同保证“不该看的不看、不该改的改不了”。")

    # ============================================================ 09 Grade entry screen
    s = prs.slides.add_slide(blank)
    set_bg(s, PAPER)
    add_header(s, "04 / SCREEN", "教学现场：一张成绩表，把“录入—校验—试算—流转”放在一起", "下拉即用的成绩明细页，教师关注录入进度，教务关注完整性与审核依据")
    grade_entry = crop_image(SHOTS / "08-教师成绩录入.png", (248, 68, 1440, 1275), "grade-entry-slide.jpg", max_w=1300)
    add_rect(s, 0.6, 1.65, 5.62, 5.28, fill=WHITE, line=LINE, radius=0.05)
    add_picture(s, grade_entry, 0.86, 1.74, w=5.1)
    items = [
        ("01", "状态可视", "草稿 / 待审核 / 已发布 使用统一语义色；页头显示录入进度、平均分、最高分与及格率。"),
        ("02", "即时试算", "老师填写平时、期中、期末分项，总评、绩点、等级即时更新；有权重为 0 的分项自动隐藏。"),
        ("03", "未保存提醒", "输入即出现“有未保存修改”，保存后变为“已保存”；可随时撤销本地修改。"),
        ("04", "流转有据", "退回/撤回意见显示在页面上；确认弹窗说明后果，提交后自动锁定。"),
    ]
    for i, (num, title, desc) in enumerate(items):
        y = 1.7 + i * 1.18
        add_text(s, 6.55, y, 0.55, 0.45, num, size=20, color=GOLD, bold=True, font=SERIF)
        add_text(s, 7.13, y - 0.02, 5.4, 0.32, title, size=16, color=INK, bold=True)
        add_text(s, 7.13, y + 0.32, 5.45, 0.68, desc, size=11.5, color=TEXT_2, spacing=1.35)
    add_pill(s, 7.13, 6.45, 5.37, 0.4, "演示点：补录 6 人 → 保存草稿 → 提交审核", JADE, WHITE, size=11.2, bold=True)
    add_footer(s, 9)
    add_notes(s, "这是教师端的成绩录入页。左边真实截图里，这门“嵌入式系统设计实践”是 60% 平时 + 40% 期末，12 名学生中已录入 6 名。教师补录其余 6 名时，总评和等级会即时试算，未保存有提示，保存后可以提交审核。退回意见也会在页面上清晰显示。")

    # ============================================================ 10 Analytics & transcript
    s = prs.slides.add_slide(blank)
    set_bg(s, PAPER)
    add_header(s, "04 / SCREEN", "从一门课到一个专业：成绩数据变成可读的学情", "学生看到自己的成绩单，教务看到分布、趋势、课程明细和预警名单")
    analytics_crop = crop_image(SHOTS / "12-成绩分析.png", (248, 68, 1440, 980), "analytics-slide2.jpg", max_w=1400)
    transcript_crop = crop_image(SHOTS / "15-学业成绩单.png", (248, 68, 1440, 1000), "transcript-slide2.jpg", max_w=1200)
    add_rect(s, 0.6, 1.64, 6.35, 5.28, fill=WHITE, line=LINE, radius=0.05)
    add_picture(s, analytics_crop, 0.68, 1.72, w=6.19)
    add_text(s, 0.78, 6.52, 5.95, 0.25, "教务 / 教师 · 成绩分析（仅统计本人可见范围内已发布成绩）", size=9.7, color=MUTED)
    add_rect(s, 7.18, 1.64, 5.52, 3.19, fill=WHITE, line=LINE, radius=0.05)
    add_picture(s, transcript_crop, 7.26, 1.72, w=3.72)
    add_text(s, 11.08, 1.82, 1.42, 0.3, "学生成绩单", size=12, color=INK, bold=True)
    add_text(s, 11.08, 2.2, 1.45, 2.3, "3 个学期\n11 门课程\nGPA 2.85\n已获 36.5 学分", size=11.6, color=TEXT_2, bold=True, spacing=1.6)
    add_pill(s, 11.08, 3.95, 1.36, 0.34, "可打印 / PDF", GOLD_LIGHT, "8C6A2F", size=9.5)
    add_rect(s, 7.18, 5.02, 5.52, 1.9, fill=JADE_LIGHT, line=None, radius=0.07)
    add_text(s, 7.42, 5.18, 5.0, 0.3, "可信口径：学生端只读已发布", size=12.5, color=JADE, bold=True)
    add_text(s, 7.42, 5.57, 5.05, 1.14, "平均绩点 = Σ(课程绩点×学分) ÷ Σ学分\n加权平均分 = Σ(总评×学分) ÷ Σ学分\n草稿与待审核记录在 SQL 查询层即被排除", size=11.1, color=INK, spacing=1.42)
    add_footer(s, 10)
    add_notes(s, "第二个界面组合展示学生成绩单和教务分析。成绩分析不是简单画图，而是基于已发布成绩事实表：在数据访问层就过滤掉草稿和待审核记录；教师只能看本人教学班。学生成绩单按学期分组，按学分加权计算 GPA、平均分、已获学分，支持打印和保存 PDF。")

    # ============================================================ 11 Design system / responsive
    s = prs.slides.add_slide(blank)
    set_bg(s, PAPER)
    add_header(s, "04 / DESIGN", "现代 Web 交互规范：有学院气质，也有响应式骨架", "墨绿 × 暖纸白 × 赭金；统一状态语义、操作反馈与移动端抽屉导航")
    add_rect(s, 0.62, 1.65, 7.3, 4.76, fill=WHITE, line=LINE, radius=0.05)
    add_picture(s, SHOTS / "01-登录页.png", 0.91, 1.72, w=6.72)
    chips = [("墨绿 #173D34", INK, WHITE), ("暖纸白 #F3F1EA", "EFEBE1", TEXT), ("赭金 #C7A05A", GOLD, INK), ("语义状态色", JADE, WHITE)]
    for i, (text, bg, fg) in enumerate(chips):
        add_pill(s, 0.66 + i * 1.86, 6.53, 1.74, 0.36, text, bg, fg, size=10.2, line=None if bg != "EFEBE1" else LINE)
    mob1 = SHOTS / "18-移动端学生工作台.png"
    mob2 = SHOTS / "19-移动端导航菜单.png"
    add_rect(s, 8.23, 1.65, 2.0, 4.17, fill=WHITE, line=LINE, radius=0.06)
    add_picture(s, mob1, 8.36, 1.8, w=1.74)
    add_rect(s, 10.52, 1.65, 2.0, 4.17, fill=WHITE, line=LINE, radius=0.06)
    add_picture(s, mob2, 10.65, 1.8, w=1.74)
    add_text(s, 8.2, 5.95, 4.45, 0.28, "390 × 844 触屏验收：scrollWidth = innerWidth = 390", size=10.3, color=JADE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, 8.1, 6.34, 4.58, 0.6, "≤900px 侧栏变为抽屉；≤640px 表单单列、弹窗自适应；\n数据表格保留横向滚动，避免把数字压到不可读。", size=10.7, color=TEXT_2, spacing=1.35)
    add_footer(s, 11)
    add_notes(s, "界面设计采用墨绿、暖纸白与赭金，带有学院档案气质。交互上统一了状态标签、弹窗确认、空态和错误提示。响应式方面，桌面侧栏固定，窄屏变成抽屉；390×844 实测没有页面级横向溢出，宽表在卡片内横向滚动。")

    # ============================================================ 12 Testing
    s = prs.slides.add_slide(blank)
    set_bg(s, PAPER)
    add_header(s, "05 / VERIFY", "不是“能打开”，而是每一步都可验证", "单元测试 + Spring 集成测试 + MySQL/H2 脚本核对 + 真实浏览器端到端验收")
    topstats = [("13 / 13", "后端测试通过", JADE), ("1,344", "成绩记录核对", BLUE), ("10", "管理员路由巡检", "8C6A2F"), ("0", "浏览器控制台错误", CLAY)]
    for i, (num, label, accent) in enumerate(topstats):
        x = 0.65 + i * 3.08
        add_rect(s, x, 1.6, 2.87, 0.94, fill=WHITE, line=LINE, radius=0.08)
        add_text(s, x + 0.18, 1.70, 1.36, 0.5, num, size=23, color=accent, bold=True, font=SERIF)
        add_text(s, x + 1.43, 1.82, 1.35, 0.4, label, size=10.5, color=TEXT_2)
    add_rect(s, 0.65, 2.75, 6.34, 3.86, fill=WHITE, line=LINE, radius=0.06)
    add_text(s, 0.9, 2.94, 5.8, 0.3, "自动化用例（13 项）", size=13, color=INK, bold=True)
    cases = [
        ("13 / 13", "ScoreCalculatorTest 5 项 + WorkflowIntegrationTest 8 项，0 失败、0 错误"),
        ("全生命周期", "保存 → 提交 → 退回 → 重提 → 通过 → 学生可见 → 撤回 → 不可见"),
        ("未完整拒绝", "6/12 人成绩未完整时调用提交，被服务端拒绝且状态保持 DRAFT"),
        ("数据域", "T2005 访问其他教师教学班返回 403；学生调用分析接口被拒绝"),
        ("口径一致", "当前学期 216 条已发布成绩：均分 79.20、及格率 96.30%、不及格 8 人"),
    ]
    for i, (tag, desc) in enumerate(cases):
        y = 3.38 + i * 0.6
        add_circle(s, 0.93, y + 0.05, 0.23, JADE_LIGHT)
        add_text(s, 0.93, y + 0.055, 0.23, 0.2, "✓", size=10.5, color=JADE, bold=True, align=PP_ALIGN.CENTER)
        add_text(s, 1.28, y, 1.25, 0.28, tag, size=10.9, color=JADE, bold=True)
        add_text(s, 2.58, y - 0.01, 4.17, 0.5, desc, size=10.5, color=TEXT_2, spacing=1.22)
    add_rect(s, 7.22, 2.75, 5.48, 3.86, fill=INK, line=None, radius=0.06)
    add_text(s, 7.46, 2.94, 4.9, 0.3, "真实浏览器验收日志 · 节选", size=13, color="E6C68A", bold=True)
    loglines = [
        "✓ 管理员 10 条路由巡检 + 新建/删除测试专业",
        "✓ 教师 #83 草稿：6/12 → 补录 6 人 → 保存 → 提交",
        "✓ 教务搜索并审核通过 → 状态变为已发布",
        "✓ 学生成绩单：3 个学期 / 11 门课程",
        "✓ 移动端 390×844：菜单抽屉 / 成绩单 / 无横向溢出",
        "✓ console error = 0 · pageerror = 0",
    ]
    for i, line in enumerate(loglines):
        add_text(s, 7.46, 3.42 + i * 0.42, 4.9, 0.32, line, size=10.9, color="D6E5DF", spacing=1.1)
    add_text(s, 7.46, 6.08, 4.85, 0.38, "接口中位耗时：登录 26.4ms · 分析 4.1ms · 成绩表 1.9ms", size=9.8, color="9FB8AC")
    add_text(s, 0.65, 6.77, 12.06, 0.28, "同时完成了 MySQL 8.0.46 的建表/种子脚本导入与聚合核对；Compose 配置通过 Docker Compose v5.8.1 静态校验。", size=10.3, color=MUTED)
    add_footer(s, 12)
    add_notes(s, "测试方面，后端 13 个测试全部通过，覆盖成绩计算、完整生命周期、跨教师越权、学生可见性和分析口径。我们还用真实的 Microsoft Edge 执行了四类角色的浏览器验收，包括管理员新建/删除专业，教师补录 6 名学生成绩并提交，教务审核发布，学生查看成绩单，以及 390×844 的移动端检查，控制台错误为 0。")

    # ============================================================ 13 Docker / CI
    s = prs.slides.add_slide(blank)
    set_bg(s, PAPER)
    add_header(s, "05 / DELIVER", "一键部署：Compose 编排三服务，CI 自动验证", "前端 Nginx 同源接入，后端无状态，MySQL 自动初始化种子数据")
    boxes = [
        (0.65, "浏览器", "学生 / 教师 / 教务 / 管理员", BLUE, BLUE_LIGHT),
        (3.25, "前端 Nginx", "静态资源 · SPA 回退 · /api 代理\n端口 80 → 宿主机 ${WEB_PORT:-8080}", GOLD, GOLD_LIGHT),
        (6.05, "后端 Spring Boot", "mysql profile · /api/health 健康检查\n容器内端口 8080", JADE, JADE_LIGHT),
        (8.85, "MySQL 8.4", "utf8mb4 · 命名卷 zhixing-mysql-data\n首次启动建表 + 种子数据", "6B778C", "EDF0F4"),
    ]
    for i, (x, title, desc, accent, light) in enumerate(boxes):
        add_rect(s, x, 1.68, 2.4, 1.5, fill=WHITE, line=LINE, radius=0.08)
        add_rect(s, x, 1.68, 2.4, 0.07, fill=accent, line=None, radius=0.02)
        add_text(s, x + 0.16, 1.86, 2.1, 0.3, title, size=14, color=INK, bold=True, font=SERIF)
        add_text(s, x + 0.16, 2.25, 2.1, 0.75, desc, size=9.6, color=TEXT_2, spacing=1.3)
        if i < 3:
            add_text(s, x + 2.42, 2.15, 0.22, 0.3, "→", size=18, color=GOLD, bold=True, align=PP_ALIGN.CENTER)
    add_rect(s, 0.65, 3.45, 6.0, 2.0, fill=INK, line=None, radius=0.06)
    add_text(s, 0.88, 3.6, 5.6, 0.28, "docker compose up -d --build", size=13, color="E6C68A", bold=True)
    add_text(s, 0.88, 3.98, 5.55, 1.3, "1  Copy-Item .env.example .env（修改密码与密钥）\n2  docker compose up -d --build\n3  http://localhost:8080 → 登录四类演示账号\n4  重置数据：docker compose down -v", size=10.6, color="D6E5DF", spacing=1.42)
    add_rect(s, 6.9, 3.45, 5.8, 2.0, fill=WHITE, line=LINE, radius=0.06)
    add_text(s, 7.14, 3.6, 5.2, 0.3, "验证进展（如实报告）", size=13, color=INK, bold=True)
    add_text(s, 7.14, 3.98, 5.3, 1.34, "✓  Compose v5.8.1 config --quiet 通过\n✓  MySQL 8.0.46 实际导入脚本并核对\n✓  H2 + Edge 四角色浏览器验收通过\n●  Docker 引擎在本机不可用 → 生成 CI 工作流\n    GitHub Actions 上执行真实 compose up + 冒烟", size=10.7, color=TEXT_2, spacing=1.36)
    add_rect(s, 0.65, 5.7, 12.05, 0.9, fill=JADE_LIGHT, line=None, radius=0.1)
    add_text(s, 0.9, 5.85, 11.55, 0.6, "不虚构环境结果：当前 Windows 会话无 Docker 引擎且无法启用 WSL2\nCI 将自动验证：docker compose up -d --build → /api/health → /api/auth/login → 首页 HTML → down -v", size=11.2, color=INK, spacing=1.35)
    add_text(s, 0.65, 6.8, 12.05, 0.25, "交付文件：后端/Dockerfile · 前端/Dockerfile · 前端/nginx.conf · docker-compose.yml · .env.example · .github/workflows/ci.yml", size=10.0, color=MUTED)
    add_footer(s, 13)
    add_notes(s, "部署方面，项目提供 docker compose 一键编排：前端 Nginx 对 8080 端口提供页面并反向代理 API，后端连接 MySQL 8.4，数据库首次启动自动执行建表和种子 SQL。必须如实说明：本机没有 Docker 引擎，所以我只完成了 Compose 配置校验、MySQL 脚本导入和等效 H2 运行验收；同时提供了 GitHub Actions 工作流，会在有 Docker 的 Ubuntu 运行器上实际构建启动并做健康检查。")

    # ============================================================ 14 AI usage
    s = prs.slides.add_slide(blank)
    set_bg(s, PAPER)
    add_header(s, "06 / AI & ME", "AI 是编码助手，不是核验者，更不是答辩替身", "报告附录4 已附真实交互记录；所有 AI 产出经本地验证后才进入项目")
    add_rect(s, 0.65, 1.66, 5.65, 2.3, fill=INK, line=None, radius=0.06)
    add_text(s, 0.92, 1.85, 5.0, 0.3, "使用何种 AI", size=13, color="E6C68A", bold=True)
    add_text(s, 0.92, 2.26, 5.08, 0.95, "DeepSeek · deepseek-flash 模型\n通过 DeepSeek Harness 桌面端编码代理协作", size=17, color=WHITE, bold=True, font=SERIF, spacing=1.35)
    add_text(s, 0.92, 3.35, 5.08, 0.4, "AI 不在系统运行时中 · 未使用 AI 图像生成", size=10.8, color="B4C8BF")
    add_rect(s, 0.65, 4.15, 5.65, 2.46, fill=WHITE, line=LINE, radius=0.06)
    add_text(s, 0.9, 4.3, 5.1, 0.3, "AI 参与了什么", size=12.5, color=INK, bold=True)
    add_text(s, 0.9, 4.68, 5.15, 1.75, "设计梳理与数据建模 · 后端 35 个 Java 文件\n前端 34 个 Vue/TS 文件与视觉样式\n种子数据、13 个测试用例、浏览器验收脚本\nDocker/README/报告/答辩材料初稿", size=11.2, color=TEXT_2, spacing=1.45)
    steps = [("1", "AI 起草", "代码、SQL、测试脚本、文档", GOLD, GOLD_LIGHT), ("2", "本地核验", "编译 / 13 测试 / MySQL 导入 / Edge 实跑 / 截图", JADE, JADE_LIGHT), ("3", "本人负责", "需求确认 · 数据核对 · 源码理解 · 独立答辩", BLUE, BLUE_LIGHT)]
    for i, (num, title, desc, accent, light) in enumerate(steps):
        x = 6.62 + i * 2.08
        add_rect(s, x, 1.66, 1.94, 2.5, fill=WHITE, line=LINE, radius=0.08)
        add_circle(s, x + 0.2, 1.86, 0.5, light)
        add_text(s, x + 0.2, 1.91, 0.5, 0.38, num, size=18, color=accent, bold=True, font=SERIF, align=PP_ALIGN.CENTER)
        add_text(s, x + 0.2, 2.52, 1.58, 0.32, title, size=15, color=INK, bold=True, font=SERIF)
        add_text(s, x + 0.2, 2.95, 1.58, 1.05, desc, size=10.0, color=TEXT_2, spacing=1.32)
        if i < 2:
            add_text(s, x + 1.94, 2.65, 0.15, 0.28, "›", size=20, color=GOLD, bold=True, align=PP_ALIGN.CENTER)
    add_rect(s, 6.62, 4.41, 6.08, 2.2, fill=JADE_LIGHT, line=None, radius=0.06)
    add_text(s, 6.86, 4.57, 5.62, 0.3, "一次真实的 AI 纠错", size=12.5, color=JADE, bold=True)
    add_text(s, 6.86, 4.95, 5.62, 1.45, "初次生成种子数据时，历史学期教学班被误留为草稿，\n学生成绩单只显示当前学期。\n用测试发现 → 定位生成脚本 → 修复为已发布 → 重新生成并核对\n112 个教学班状态为 82 / 12 / 18，13 个测试回归通过。", size=11.0, color=INK, spacing=1.38)
    add_text(s, 0.65, 6.78, 12.05, 0.3, "完整说明、参与功能、人工核验与 5 轮真实交互：报告附录4 ｜ 文档/AI使用说明与交互记录.md", size=10.8, color=CLAY, bold=True)
    add_footer(s, 14)
    add_notes(s, "AI 使用方面，我使用的是 DeepSeek 的 deepseek-flash 模型，通过 DeepSeek Harness 桌面端编码代理协作。AI 用于设计梳理、前后端编码、种子数据、测试脚本与文档初稿。但我没有把 AI 输出直接当作正确结果：例如历史学期成绩被误标为草稿，是通过测试发现、定位并修复的。报告附录4 和单独的 Markdown 都完整记录了五轮真实交互与核验过程。")

    # ============================================================ 15 Closing
    s = prs.slides.add_slide(blank)
    set_bg(s, INK_DEEP)
    add_circle(s, 9.4, -1.2, 5.6, "173F35")
    add_circle(s, 10.8, 3.7, 2.4, "1B4A3D")
    add_text(s, 8.6, 1.0, 4.2, 5.3, "知", size=270, color="1C463A", bold=True, font=SERIF, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_text(s, 0.7, 0.62, 6.0, 0.35, "THANK YOU · Q & A", size=11, color=GOLD, bold=True, char_spacing=1.8)
    add_text(s, 0.68, 1.5, 8.5, 0.9, "让每一份成绩，", size=42, color=WHITE, bold=True, font=SERIF)
    add_text(s, 0.68, 2.45, 8.5, 0.9, "有据可循。", size=42, color="E6C68D", bold=True, font=SERIF)
    add_text(s, 0.72, 3.72, 8.0, 0.45, "谢谢各位老师，敬请批评指正。", size=22, color="D8E6DF", font=SERIF)
    for i, (label, desc) in enumerate([("全流程", "草稿 → 提交 → 审核 → 发布 → 撤回"), ("全角色", "管理员 · 教务 · 教师 · 学生"), ("可验证", "13 项测试 · 浏览器验收 · 双数据库脚本")]):
        y = 4.62 + i * 0.57
        add_text(s, 0.74, y, 1.0, 0.36, label, size=12.5, color=GOLD, bold=True)
        add_text(s, 1.86, y, 7.6, 0.36, desc, size=12.5, color="C6D7CF")
    add_line(s, 0.72, 6.45, 8.5, 6.45, color="315B50", width=1)
    add_text(s, 0.72, 6.62, 8.4, 0.3, "答辩人：雷文坤  ·  1120245723  ·  软件开发244班  ·  指导教师：刘廷苍", size=11.8, color="AFC2BA")
    add_pill(s, 9.25, 6.55, 2.95, 0.44, "知行成绩 · 2026", "1C493D", "E8CF9E", size=11.5)
    add_notes(s, "我的汇报到这里。知行成绩希望做到的是：让每一份成绩都有清晰的状态、可信的计算和可追溯的依据。谢谢各位老师，下面我愿意接受提问，也可以现场演示教师录入、教务审核或学生成绩单。")

    # add page numbers to slide notes? done
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print("saved", OUT, f"({OUT.stat().st_size / 1024:.0f} KiB), slides:", len(prs.slides))


if __name__ == "__main__":
    build()
