#!/usr/bin/env python3
"""生成答辩演示 PPTX（16:9，15 页）及每页演讲者备注。

视觉风格：白底、深蓝与蓝色作为主色，普通无衬线字体，简洁的高校课程设计答辩版式。
"""
from __future__ import annotations

from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "文档"
SHOTS = DOCS / "截图"
CHARTS = DOCS / "图表"
CACHE = DOCS / "答辩缓存"
OUT = DOCS / "答辩演示-大学成绩管理系统.pptx"

NAVY = "1f3a5f"
BLUE = "2f6fed"
BLUE_LIGHT = "eaf1ff"
BLUE_PALE = "f4f7fc"
BORDER = "dce3ed"
TEXT = "1f2937"
TEXT2 = "526174"
MUTED = "8491a3"
ORANGE = "c1842d"
ORANGE_LIGHT = "fff6e8"
GREEN = "3f8f6f"
GREEN_LIGHT = "edf7f2"
RED = "c9574e"
RED_LIGHT = "fdf0ed"
WHITE = "ffffff"
PAPER = "f7f9fc"
FONT = "Microsoft YaHei"

W = 13.333
H = 7.5


def rgb(h):
    return RGBColor.from_string(h)


def set_font(run, size=16, bold=False, color=TEXT, name=FONT, italic=False, spacing=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = rgb(color)
    r = run._r.get_or_add_rPr()
    ea = r.find(qn("a:ea"))
    if ea is None:
        ea = etree.SubElement(r, qn("a:ea"))
    ea.set("typeface", name)
    if spacing is not None:
        r.set("spc", str(int(spacing * 100)))


def text(slide, x, y, w, h, s, size=16, color=TEXT, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, line=1.25, font=FONT, margin=0):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = anchor
    for i, row in enumerate(str(s).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_before = Pt(0)
        p.space_after = Pt(2)
        p.line_spacing = line
        run = p.add_run()
        run.text = row
        set_font(run, size=size, bold=bold, color=color, name=font)
    return shape


def rect(slide, x, y, w, h, fill=WHITE, line=None, radius=0.06, line_w=1):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius:
        try:
            sh.adjustments[0] = radius
        except Exception:
            pass
    if fill:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb = rgb(line)
        sh.line.width = Pt(line_w)
    else:
        sh.line.fill.background()
    try:
        sh.shadow.inherit = False
    except Exception:
        pass
    return sh


def hline(slide, x1, y, x2, color=BORDER, width=1):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y), Inches(x2), Inches(y))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(width)
    return c


def picture(slide, path, x, y, w=None, h=None, crop=None):
    kw = {}
    if w is not None:
        kw["width"] = Inches(w)
    if h is not None:
        kw["height"] = Inches(h)
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), **kw)
    if crop:
        l, t, r, b = [v / 1000 for v in crop]
        pic.crop_left, pic.crop_top, pic.crop_right, pic.crop_bottom = l, t, r, b
    return pic


def crop(src, box, name, max_w=1500):
    CACHE.mkdir(parents=True, exist_ok=True)
    dst = CACHE / name
    with Image.open(src) as im:
        im = im.crop(box).convert("RGB")
        if im.width > max_w:
            im = im.resize((max_w, int(im.height * max_w / im.width)), Image.Resampling.LANCZOS)
        im.save(dst, "JPEG", quality=90, optimize=True)
    return dst


def bg(slide, c=WHITE):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = rgb(c)


def header(slide, section, title, subtitle=None):
    text(slide, 0.65, 0.27, 11.9, 0.28, section, 10.5, BLUE, True)
    text(slide, 0.65, 0.55, 11.95, 0.58, title, 24.5, NAVY, True)
    if subtitle:
        text(slide, 0.67, 1.07, 11.9, 0.35, subtitle, 12, MUTED)
        hline(slide, 0.65, 1.46, 12.67)
    else:
        hline(slide, 0.65, 1.26, 12.67)


def footer(slide, page):
    text(slide, 0.65, 7.18, 8.5, 0.2, "大学成绩管理系统 · Java Web应用课程设计答辩", 9, MUTED)
    text(slide, 11.6, 7.18, 1.07, 0.2, f"{page:02d} / 15", 9, MUTED, align=PP_ALIGN.RIGHT)


def notes(slide, s):
    slide.notes_slide.notes_text_frame.text = s


def bar(slide, x, y, w, textstr, scale=1.0):
    """浅蓝提示条。"""
    rect(slide, x, y, w, 0.42 * scale, BLUE_PALE, None, 0.1)
    text(slide, x + 0.16, y + 0.065 * scale, w - 0.3, 0.3 * scale, textstr, 11.2 * scale, NAVY, False, anchor=MSO_ANCHOR.MIDDLE)


def build():
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    blank = prs.slide_layouts[6]

    # 01 封面
    s = prs.slides.add_slide(blank); bg(s, WHITE)
    rect(s, 0, 0, W, 0.16, BLUE, None, 0)
    rect(s, 0.8, 0.8, 0.62, 0.62, BLUE, None, 0.15)
    text(s, 0.8, 0.88, 0.62, 0.45, "成", 30, WHITE, True, PP_ALIGN.CENTER)
    text(s, 1.62, 0.83, 6.0, 0.34, "大学成绩管理系统", 17, NAVY, True)
    text(s, 1.62, 1.17, 6.0, 0.28, "高校教务成绩管理", 10.5, MUTED)
    text(s, 0.82, 2.17, 11.7, 0.9, "大学成绩管理系统", 43, NAVY, True)
    text(s, 0.86, 3.18, 11.0, 0.5, "Java Web应用课程设计答辩", 21, TEXT2)
    hline(s, 0.86, 3.97, 6.4, BLUE, 1.5)
    text(s, 0.86, 4.37, 5.8, 0.35, "答辩人：雷文坤", 15, TEXT)
    text(s, 0.86, 4.87, 6.0, 0.35, "学号：1120245723", 15, TEXT)
    text(s, 0.86, 5.37, 6.0, 0.35, "专业班级：软件开发244班", 15, TEXT)
    text(s, 0.86, 5.87, 6.0, 0.35, "指导教师：刘廷苍", 15, TEXT)
    rect(s, 0.8, 6.7, 11.75, 0.03, BORDER, None, 0)
    text(s, 0.86, 6.86, 8.0, 0.3, "江西理工大学工业软件学院", 12, MUTED)
    text(s, 10.5, 6.86, 2.0, 0.3, "2026 年 12 月", 12, MUTED, align=PP_ALIGN.RIGHT)
    notes(s, "各位老师好，我是软件开发244班的雷文坤。我的课程设计题目是大学成绩管理系统。下面汇报系统从需求、设计、实现、测试到部署的过程。")

    # 02 目录
    s = prs.slides.add_slide(blank); bg(s, WHITE)
    header(s, "汇报提纲", "汇报内容", "按照课程设计的过程，介绍选题、设计、实现与验证结果")
    agenda = [
        ("01", "选题背景与目标", "为什么做成绩管理系统，要解决哪些问题"),
        ("02", "系统角色与业务", "管理员、教务、教师、学生四类角色及其数据范围"),
        ("03", "系统设计与数据", "总体架构、数据库模型与测试数据"),
        ("04", "核心业务实现", "成绩流转、计算口径、权限控制与界面"),
        ("05", "测试与部署", "自动化测试、浏览器验收、Docker Compose 配置"),
        ("06", "AI 使用与总结", "AI 协助的工作、核验方式、不足与后续改进"),
    ]
    for i, (num, title, desc) in enumerate(agenda):
        col, row = i % 2, i // 2
        x = 0.7 + col * 6.1
        y = 1.72 + row * 1.36
        text(s, x, y, 0.63, 0.42, num, 22, BLUE, True)
        text(s, x + 0.68, y - 0.03, 4.95, 0.36, title, 18, NAVY, True)
        text(s, x + 0.68, y + 0.4, 5.0, 0.34, desc, 11.5, TEXT2)
        hline(s, x, y + 1.02, x + 5.5, BORDER, 0.8)
    bar(s, 0.66, 6.1, 12.0, "现场演示：教师补录成绩并提交  →  教务审核发布  →  学生查看成绩单  →  管理员查看日志")
    footer(s, 2)
    notes(s, "汇报分六部分。重点在成绩流转、系统设计与测试验证，最后会说明 AI 使用和后续改进。")

    # 03 选题背景与目标
    s = prs.slides.add_slide(blank); bg(s, WHITE)
    header(s, "一、选题背景", "选题背景与目标", "高校成绩管理需要同时满足多角色协作、成绩审核和查询统计等需求")
    rect(s, 0.65, 1.65, 6.02, 4.16, PAPER, BORDER, 0.03)
    text(s, 0.94, 1.88, 5.4, 0.34, "传统成绩管理方式的问题", 15, NAVY, True)
    pains = [
        ("01", "成绩汇总分散", "教师提交的平时、期中、期末成绩分散在 Excel 中，汇总时容易错行、漏录，修改后不易追踪。"),
        ("02", "审核过程缺少记录", "谁在什么时间提交、退回或修改了成绩，缺少统一记录，出现问题时难以查清。"),
        ("03", "统计反馈滞后", "平均分、及格率、成绩分布和不及格情况要在期末后手工统计，不能及时用于学业提醒。"),
    ]
    for i, (num, t, d) in enumerate(pains):
        yy = 2.42 + i * 1.06
        text(s, 0.94, yy, 0.46, 0.35, num, 16, BLUE, True)
        text(s, 1.42, yy - 0.01, 4.95, 0.31, t, 14.5, TEXT, True)
        text(s, 1.42, yy + 0.32, 4.99, 0.62, d, 10.8, TEXT2, line=1.35)
    text(s, 6.98, 1.67, 5.4, 0.34, "本系统完成的主要工作", 15, NAVY, True)
    goals = [
        ("分角色使用", "管理员、教务、教师、学生各自进入不同功能页面，按角色限制数据和操作。"),
        ("成绩全流程管理", "支持教学班排课、成绩录入、提交、审核、发布、退回和撤回重审。"),
        ("统一计算规则", "按课程设定的权重计算总评、等级和绩点，学生成绩单按学分加权统计。"),
        ("数据查询与分析", "提供成绩分布、平均分、及格率、多学期趋势、班级排行和学业预警名单。"),
    ]
    for i, (t, d) in enumerate(goals):
        yy = 2.17 + i * 0.9
        rect(s, 6.95, yy + 0.04, 0.07, 0.51, BLUE, None, 0)
        text(s, 7.18, yy - 0.02, 5.2, 0.31, t, 14, TEXT, True)
        text(s, 7.18, yy + 0.3, 5.28, 0.5, d, 10.8, TEXT2, line=1.3)
    text(s, 0.67, 6.05, 1.52, 0.3, "交付规模", 11, MUTED, True)
    stats = [("4 类角色", "管理员 / 教务 / 教师 / 学生"), ("11 张业务表", "MySQL 8.4 与 H2"), ("48 个接口", "统一 /api，JSON 响应"), ("1,344 条成绩", "3 个学期，112 个教学班")]
    for i, (n, d) in enumerate(stats):
        xx = 0.65 + i * 3.05
        text(s, xx, 6.35, 2.8, 0.38, n, 20, NAVY, True)
        text(s, xx, 6.79, 2.8, 0.25, d, 10.2, MUTED)
    footer(s, 3)
    notes(s, "成绩管理涉及多个角色，传统手工汇总存在错误、审核无记录、统计滞后等问题。针对这些问题，系统实现了四类角色、成绩全流程、统一计算规则和成绩分析四部分功能，覆盖 4 个专业 12 个班级 144 名学生，共 1344 条成绩记录。")

    # 04 角色与业务流程
    s = prs.slides.add_slide(blank); bg(s, WHITE)
    header(s, "二、角色与业务流程", "系统角色与主要业务", "不同角色只处理自己职责范围内的数据，成绩流转形成完整闭环")
    xs = [0.65, 1.95, 5.9, 9.15]
    ws = [1.22, 3.86, 3.16, 3.46]
    heads = ["角色", "主要功能", "数据范围", "对应页面"]
    for i in range(4):
        rect(s, xs[i], 1.64, ws[i] - 0.03, 0.44, NAVY, None, 0.02)
        text(s, xs[i] + 0.14, 1.73, ws[i] - 0.22, 0.28, heads[i], 11.5, WHITE, True)
    rows = [
        ("管理员", "基础数据维护、账号管理、密码重置、操作日志查看", "全校基础数据与操作日志；不代替教师或教务录入、审核成绩", "基础数据、用户管理、操作日志"),
        ("教务人员", "教学班与排课、成绩审核、退回与撤回重审、成绩分析", "全校教学班与成绩；不维护基础数据和用户", "教学班管理、成绩审核、成绩分析"),
        ("授课教师", "查看本人教学班、录入和保存成绩、提交审核、本人课程分析", "仅本人任教教学班及其中学生成绩", "我的教学班、成绩明细、成绩分析"),
        ("学生", "查看本人已发布成绩、成绩单、GPA 和学期课表", "仅本人已发布成绩及本行政班课表", "工作台、我的成绩、成绩单、课表"),
    ]
    for r, row in enumerate(rows):
        y = 2.08 + r * 0.88
        fill = WHITE if r % 2 == 0 else PAPER
        for i in range(4):
            rect(s, xs[i], y, ws[i] - 0.03, 0.86, fill, BORDER, 0.02, 0.6)
            text(s, xs[i] + 0.14, y + 0.12, ws[i] - 0.24, 0.66, row[i], 11.2 if i else 13.5, NAVY if i == 0 else TEXT, i == 0, line=1.28, anchor=MSO_ANCHOR.MIDDLE)
    # 流程条：五个环节
    steps = ["教师录入 / 提交", "教务审核 / 退回 / 撤回", "学生查询成绩", "管理员查看日志"]
    bx = 0.65
    for i, st in enumerate(steps):
        bw = [2.52, 3.36, 2.62, 2.95][i]
        rect(s, bx, 6.1, bw, 0.53, BLUE_LIGHT if i != 1 else ORANGE_LIGHT, None, 0.08)
        text(s, bx + 0.06, 6.2, bw - 0.12, 0.3, st, 11.5, NAVY, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        if i < 3:
            text(s, bx + bw + 0.04, 6.17, 0.26, 0.32, "→", 15, MUTED, align=PP_ALIGN.CENTER)
        bx += bw + 0.33
    footer(s, 4)
    notes(s, "系统有管理员、教务人员、授课教师和学生四类角色。管理员负责基础数据和账号，教务负责教学班和成绩审核，教师只操作本人教学班，学生只查看本人已发布的成绩。业务流程从教师录入提交开始，经教务审核或退回，最后学生可以查询已发布成绩，管理端可以查看操作日志。")

    # 05 架构
    s = prs.slides.add_slide(blank); bg(s, WHITE)
    picture(s, CHARTS / "图1-系统总体架构图.png", 0.55, 0.42, w=12.23)
    footer(s, 5)
    notes(s, "架构分为用户层、接入层、应用层和数据层。前端是 Vue 3 单页应用，开发时由 Vite 提供热更新，部署后由 Nginx 托管并反向代理 API。后端是 Spring Boot 4.2.1 单体应用，使用 Spring JDBC 的 JdbcClient 访问数据库，开发测试用 H2，Docker 部署用 MySQL 8.4。")

    # 06 数据模型与测试数据
    s = prs.slides.add_slide(blank); bg(s, WHITE)
    header(s, "三、系统设计与数据", "数据库设计与测试数据", "专业、行政班、学生、课程、教学班、选课和成绩之间建立关联")
    er = CACHE / "er-slide.jpg"
    CACHE.mkdir(exist_ok=True)
    with Image.open(CHARTS / "图3-数据库E-R图.png") as im:
        im.crop((0, 0, 2560, 1760)).convert("RGB").resize((1500, int(1500 * 1760 / 2560)), Image.Resampling.LANCZOS).save(er, "JPEG", quality=90)
    rect(s, 0.6, 1.61, 7.55, 5.32, WHITE, BORDER, 0.03)
    picture(s, er, 0.7, 1.7, w=7.34)
    metrics = [("4", "专业"), ("12", "行政班"), ("144", "学生"), ("18", "教师"), ("45", "课程"), ("112", "教学班"), ("1,344", "选课 / 成绩"), ("164", "账号")]
    for i, (num, label) in enumerate(metrics):
        col, row = i % 2, i // 2
        x = 8.45 + col * 2.19
        y = 1.63 + row * 0.76
        text(s, x, y, 1.65, 0.4, num, 22, NAVY, True)
        text(s, x + 0.01, y + 0.38, 1.75, 0.23, label, 10.3, MUTED)
    rect(s, 8.42, 4.78, 4.25, 1.38, BLUE_PALE, BORDER, 0.04)
    text(s, 8.62, 4.9, 3.8, 0.28, "当前教学运行数据", 11.5, NAVY, True)
    text(s, 8.62, 5.21, 3.95, 0.86, "112 个教学班：已发布 82 ｜ 待审核 12 ｜ 草稿 18\n当前学期 48 个教学班，其中 216 条已发布成绩", 10.7, TEXT2, line=1.45)
    text(s, 8.42, 6.28, 4.25, 0.3, "示例：T2005 同时任教草稿、待审核、已发布教学班", 10.0, MUTED)
    # 图注
    text(s, 0.65, 6.97, 12.0, 0.22, "图 1  数据库 E-R 图（核心实体与关系）", 9.2, MUTED, align=PP_ALIGN.CENTER)
    footer(s, 6)
    notes(s, "数据模型围绕成绩建立。专业与行政班、班级与学生是一对多关系；教学班连接学期、课程、教师和行政班；教学班与学生通过选课表形成多对多，每条选课对应一条成绩。测试数据由脚本生成，共有 4 个专业、12 个班级、144 名学生、18 名教师、45 门课程、112 个教学班、164 个账号和 1344 条选课成绩记录。")

    # 07 成绩流转
    s = prs.slides.add_slide(blank); bg(s, WHITE)
    picture(s, CHARTS / "图2-成绩流转状态图.png", 0.45, 0.34, w=12.42)
    rect(s, 0.65, 6.68, 12.0, 0.4, BLUE_PALE, None, 0.1)
    text(s, 0.84, 6.75, 11.7, 0.28, "关键：状态由服务端校验；提交前检查所有学生总评是否完整；退回、撤回必须填写意见，并写入操作日志。", 10.8, NAVY, False, PP_ALIGN.CENTER)
    footer(s, 7)
    notes(s, "成绩状态放在教学班上，同一教学班的所有学生共享一个状态。教师保存草稿时学生看不到；提交后进入待审核，不能修改；教务审核通过后发布，学生可以查询。教务可以退回待审核成绩，也可以撤回已发布成绩，两种情况都必须填写原因，状态回到草稿，修改后再重新提交和审核。")

    # 08 成绩计算与权限控制
    s = prs.slides.add_slide(blank); bg(s, WHITE)
    header(s, "四、核心业务实现", "成绩计算与权限控制", "把容易出错和容易越权的部分统一放在服务端处理")
    rect(s, 0.65, 1.64, 6.36, 4.96, WHITE, BORDER, 0.03)
    text(s, 0.92, 1.84, 5.75, 0.33, "成绩计算（ScoreCalculator）", 14, NAVY, True)
    text(s, 0.92, 2.27, 5.82, 0.45, "总评 = 平时 × w₁ + 期中 × w₂ + 期末 × w₃", 18, TEXT, True)
    text(s, 0.92, 2.78, 5.82, 0.3, "三项权重非负且合计为 100%，总评四舍五入保留两位小数。", 11.5, TEXT2)
    for i, (t, bgc, fg) in enumerate([("权重为 0 的分项不参与计算", BLUE_LIGHT, NAVY), ("草稿可缺项，此时总评留空", ORANGE_LIGHT, "92601f"), ("提交前检查全部总评非空", GREEN_LIGHT, "2c6b55")]):
        xx = 0.92 + i * 1.95
        rect(s, xx, 3.2, 1.82, 0.34, bgc, None, 0.12)
        text(s, xx + 0.05, 3.25, 1.72, 0.24, t, 9.4, fg, False, PP_ALIGN.CENTER)
    rect(s, 0.92, 3.76, 5.84, 0.31, PAPER, None, 0.08)
    text(s, 1.05, 3.81, 5.6, 0.26, "示例：89×30% + 76×20% + 84×50% = 83.9 → 良好（绩点 3.00）", 10.9, TEXT)
    text(s, 0.92, 4.32, 3.0, 0.28, "五级制与绩点", 12.4, TEXT, True)
    grades = [("优秀", "90–100", "4.0", GREEN_LIGHT, "2c6b55"), ("良好", "80–89", "3.0", "e8f4ef", "2c6b55"), ("中等", "70–79", "2.0", BLUE_LIGHT, NAVY), ("及格", "60–69", "1.0", ORANGE_LIGHT, "8a5d1e"), ("不及格", "<60", "0.0", RED_LIGHT, RED)]
    for i, (lab, rng, gp, bgc, fg) in enumerate(grades):
        x = 0.92 + i * 1.17
        rect(s, x, 4.72, 1.05, 0.93, bgc, None, 0.06)
        text(s, x, 4.79, 1.05, 0.22, lab, 10.4, fg, True, PP_ALIGN.CENTER)
        text(s, x, 5.04, 1.05, 0.2, rng, 9.2, TEXT2, align=PP_ALIGN.CENTER)
        text(s, x, 5.26, 1.05, 0.3, gp, 15, fg, True, PP_ALIGN.CENTER)
    text(s, 0.92, 5.9, 5.8, 0.5, "平均绩点按已发布课程的学分加权；不及格课程绩点为 0，不计入已获学分。", 10.4, MUTED, line=1.35)
    # 右侧权限
    rect(s, 7.25, 1.64, 5.42, 4.96, PAPER, BORDER, 0.03)
    text(s, 7.53, 1.84, 4.9, 0.33, "权限与数据范围", 14, NAVY, True)
    locks = [
        ("01", "令牌与账号状态", "HMAC-SHA256 签名令牌，默认 8 小时有效；账号停用后不能继续访问。"),
        ("02", "角色权限注解", "拦截器按 @RequireRole 检查角色，权限不足返回 403。"),
        ("03", "服务层数据范围", "教师只能访问本人教学班；学生只查询本人已发布成绩。"),
        ("04", "数据库约束与日志", "外键、唯一键、CHECK 约束；关键操作写入 operation_logs，便于审计。"),
    ]
    for i, (num, t, d) in enumerate(locks):
        yy = 2.35 + i * 0.99
        text(s, 7.53, yy, 0.46, 0.3, num, 15, BLUE, True)
        text(s, 8.03, yy - 0.02, 4.4, 0.3, t, 13.3, TEXT, True)
        text(s, 8.03, yy + 0.31, 4.4, 0.6, d, 10.1, TEXT2, line=1.35)
    text(s, 0.65, 6.75, 12.0, 0.3, "密码保存：PBKDF2WithHmacSHA256，120000 次迭代，每个用户 16 字节随机盐，使用常量时间比较；日志不记录密码和令牌。", 10.2, MUTED)
    footer(s, 8)
    notes(s, "成绩计算由统一的 ScoreCalculator 完成，按课程设置的权重计算总评，然后按五级制换算绩点。草稿允许有未录入项，但此时总评为空，提交前必须检查完整。权限控制分为四层：令牌和账号状态、角色注解、服务层数据范围和数据库约束与操作日志。密码用 PBKDF2 加随机盐保存。")

    # 09 教师成绩录入
    s = prs.slides.add_slide(blank); bg(s, WHITE)
    header(s, "四、核心业务实现 · 页面", "教师成绩录入页面", "一张成绩表集中展示录入进度、分项成绩、总评、等级和审核意见")
    ge = crop(SHOTS / "08-教师成绩录入.png", (248, 68, 1440, 1240), "grade-entry-slide.jpg")
    rect(s, 0.6, 1.62, 5.67, 5.34, WHITE, BORDER, 0.02)
    picture(s, ge, 0.75, 1.72, w=5.36)
    items = [
        ("01", "录入进度", "页面顶部显示已录入人数、平均分、最高分和及格率，教师能直接看到当前进度。"),
        ("02", "即时试算", "填写平时、期中、期末分项成绩后，总评、等级和绩点会即时计算；权重为 0 的分项不显示。"),
        ("03", "保存与提交", "输入后有未保存提示；可先保存草稿，补全全部学生成绩后再提交审核。"),
        ("04", "审核意见", "教务退回或撤回时填写的意见显示在页面上，教师按意见修改后重新提交。"),
    ]
    for i, (num, t, d) in enumerate(items):
        yy = 1.69 + i * 1.22
        text(s, 6.58, yy, 0.5, 0.37, num, 18, BLUE, True)
        text(s, 7.13, yy - 0.02, 5.4, 0.32, t, 15, NAVY, True)
        text(s, 7.13, yy + 0.33, 5.42, 0.78, d, 11.2, TEXT2, line=1.4)
    rect(s, 7.13, 6.47, 5.36, 0.38, BLUE_LIGHT, None, 0.1)
    text(s, 7.25, 6.53, 5.12, 0.27, "演示：草稿 #83 已录入 6/12 人 → 补录 6 人 → 保存 → 提交", 10.5, NAVY, False, PP_ALIGN.CENTER)
    footer(s, 9)
    notes(s, "这是教师的成绩录入页面。以草稿教学班嵌入式系统设计实践为例，页面显示已录入 6/12 人，下方成绩表列出了 12 名学生的平时和期末成绩输入框。教师补录另外 6 名学生后，可以保存草稿，再提交审核。提交后页面会显示待审核状态。")

    # 10 分析与成绩单
    s = prs.slides.add_slide(blank); bg(s, WHITE)
    header(s, "四、核心业务实现 · 页面", "成绩分析与学生成绩单", "教师和教务查看成绩统计，学生查看按学期和学分统计的个人成绩")
    an = crop(SHOTS / "12-成绩分析.png", (248, 68, 1440, 950), "analytics-slide.jpg", max_w=1400)
    tr = crop(SHOTS / "15-学业成绩单.png", (248, 68, 1440, 1000), "transcript-slide.jpg", max_w=1200)
    rect(s, 0.6, 1.64, 6.32, 5.26, WHITE, BORDER, 0.03)
    picture(s, an, 0.7, 1.73, w=6.12)
    text(s, 0.78, 6.36, 5.95, 0.26, "成绩分析：按学期统计已发布成绩，教师只能查看本人教学班", 9.5, MUTED)
    rect(s, 7.13, 1.64, 5.56, 3.19, WHITE, BORDER, 0.03)
    picture(s, tr, 7.24, 1.73, w=3.7)
    text(s, 11.06, 1.84, 1.5, 0.3, "学生成绩单", 12.2, NAVY, True)
    text(s, 11.06, 2.21, 1.5, 1.9, "3 个学期\n11 门课程\n平均绩点 2.85\n加权平均分 84.0\n已获 36.5 学分", 11.1, TEXT2, True, line=1.55)
    rect(s, 11.05, 3.82, 1.38, 0.34, BLUE_LIGHT, None, 0.1)
    text(s, 11.1, 3.88, 1.28, 0.24, "可打印 / PDF", 9.4, NAVY, False, PP_ALIGN.CENTER)
    rect(s, 7.13, 4.99, 5.56, 1.91, BLUE_PALE, BORDER, 0.03)
    text(s, 7.38, 5.12, 5.0, 0.3, "学生端数据统计说明", 12.1, NAVY, True)
    text(s, 7.38, 5.49, 5.1, 1.18, "平均绩点 = Σ(课程绩点 × 学分) ÷ Σ学分\n加权平均分 = Σ(总评 × 学分) ÷ Σ学分\n成绩单只读取已审核发布的课程，待审核与草稿不显示", 10.7, TEXT2, line=1.45)
    footer(s, 10)
    notes(s, "页面展示的是教务的成绩分析和学生成绩单。成绩分析包含成绩等级分布、多学期趋势、教学班成绩明细、班级学情排行和学业预警名单。学生成绩单按学期列出课程，按学分加权计算平均绩点和加权平均分，支持打印或保存 PDF。")

    # 11 界面与响应式
    s = prs.slides.add_slide(blank); bg(s, WHITE)
    header(s, "四、核心业务实现 · 界面", "界面设计与响应式布局", "采用常见的后台管理系统布局：左侧导航、顶部标题栏、内容区卡片和表格")
    rect(s, 0.62, 1.65, 7.12, 4.82, WHITE, BORDER, 0.03)
    picture(s, SHOTS / "01-登录页.png", 0.83, 1.74, w=6.7)
    text(s, 0.65, 6.5, 7.05, 0.32, "登录页：左侧系统说明，右侧账号登录与演示账号入口", 9.8, MUTED, align=PP_ALIGN.CENTER)
    for i, (label, desc) in enumerate([("主色", "蓝色 #2F6FED"), ("侧栏", "深蓝 #1F2937"), ("背景", "浅灰 #F4F6F9"), ("字体", "微软雅黑")]):
        xx = 0.65 + i * 1.77
        text(s, xx, 6.87, 1.68, 0.26, f"{label}：{desc}", 9.4, MUTED)
    rect(s, 8.24, 1.65, 2.0, 4.1, WHITE, BORDER, 0.03)
    picture(s, SHOTS / "18-移动端学生工作台.png", 8.37, 1.8, w=1.74)
    rect(s, 10.43, 1.65, 2.0, 4.1, WHITE, BORDER, 0.03)
    picture(s, SHOTS / "19-移动端导航菜单.png", 10.56, 1.8, w=1.74)
    text(s, 8.2, 5.83, 4.4, 0.27, "390 × 844 移动端：抽屉导航，无页面级横向溢出", 10.3, NAVY, True, PP_ALIGN.CENTER)
    text(s, 8.24, 6.16, 4.34, 0.72, "≤900px 时侧栏变为抽屉；≤640px 时表单单列、按钮和卡片自适应；数据表格保留容器内横向滚动，避免数字被挤压。", 10.2, TEXT2, line=1.4)
    footer(s, 11)
    notes(s, "界面采用常见的高校管理系统布局：左侧深色导航栏，顶部是面包屑和当前用户信息，内容区使用白色卡片和表格。页面统一使用微软雅黑和蓝色主色，减少无关的装饰。在 390×844 的手机屏幕上验收了学生工作台、导航抽屉和成绩单，没有页面级横向滚动。")

    # 12 测试与验证
    s = prs.slides.add_slide(blank); bg(s, WHITE)
    header(s, "五、测试与部署", "测试与验证结果", "后端单元测试、数据库脚本核对、前端类型检查与构建、真实浏览器验收")
    stats = [("13 / 13", "后端测试通过", GREEN), ("1,344", "成绩记录核对", BLUE), ("10", "管理员页面巡检", NAVY), ("0", "浏览器控制台错误", ORANGE)]
    for i, (num, label, color) in enumerate(stats):
        xx = 0.65 + i * 3.06
        rect(s, xx, 1.59, 2.82, 0.9, WHITE, BORDER, 0.05)
        text(s, xx + 0.18, 1.72, 1.3, 0.45, num, 21, color, True)
        text(s, xx + 1.35, 1.82, 1.38, 0.3, label, 10.2, TEXT2)
    # 左：测试内容
    rect(s, 0.65, 2.73, 6.3, 3.88, WHITE, BORDER, 0.03)
    text(s, 0.9, 2.9, 5.8, 0.3, "测试内容与结果", 13.4, NAVY, True)
    rows = [
        ("后端自动测试", "13 个 JUnit 用例：ScoreCalculatorTest 5 个，WorkflowIntegrationTest 8 个，全部通过。"),
        ("成绩生命周期", "保存→提交→退回→重新提交→审核发布→学生可见→撤回重审→学生不可见，状态校验正确。"),
        ("权限与数据范围", "未补全成绩时提交被拒绝；教师访问其他教师教学班返回 403；待审核成绩不会出现在学生端。"),
        ("数据库脚本", "建表语句和测试数据在 MySQL 8.0.46 实际导入成功；H2 在开发、测试时自动执行 schema.sql 与 data.sql。"),
        ("前端构建", "vue-tsc --noEmit 无错误；vite build 成功，共 1698 个模块；浏览器 console error 为 0。"),
    ]
    for i, (a, b) in enumerate(rows):
        yy = 3.36 + i * 0.57
        text(s, 0.92, yy, 1.3, 0.28, a, 10.7, BLUE, True)
        text(s, 2.24, yy - 0.01, 4.5, 0.54, b, 10.1, TEXT2, line=1.22)
    # 右：验收记录
    rect(s, 7.2, 2.73, 5.48, 3.88, PAPER, BORDER, 0.03)
    text(s, 7.44, 2.9, 5.0, 0.3, "浏览器验收（2026-12-23 重新执行）", 12.7, NAVY, True)
    logs = [
        "✓ 管理员：10 条路由巡检，新建并删除测试专业",
        "✓ 教师 T2005：#83 教学班 24 个分项输入框，补录 12 个空项",
        "✓ 保存草稿 → 提交审核：状态由草稿变为待审核",
        "✓ 教务 jwc：搜索教学班 → 审核通过并发布",
        "✓ 学生 2025010101：3 个学期、11 门课程成绩单正常",
        "✓ 移动端 390×844：导航抽屉、成绩单正常，无横向溢出",
    ]
    for i, line in enumerate(logs):
        text(s, 7.44, 3.39 + i * 0.4, 4.95, 0.31, line, 10.5, TEXT2, line=1.15)
    text(s, 7.44, 5.96, 4.95, 0.42, "接口中位耗时：登录 26.4ms，成绩分析 4.1ms，成绩表 1.9ms。", 9.5, MUTED)
    text(s, 0.65, 6.73, 12.0, 0.28, "详细记录见：文档/测试与验收记录.md、文档/测试记录/浏览器验收日志.txt、后端测试日志.txt。", 10.1, MUTED)
    footer(s, 12)
    notes(s, "测试包括四部分。后端 13 个 JUnit 测试全部通过，覆盖成绩计算、成绩生命周期、越权访问、数据范围和种子数据规模。MySQL 8.0.46 实际导入验证通过，H2 在开发和测试中自动执行建表和种子脚本。前端类型检查和构建通过。浏览器用 Edge 重新完成了管理员、教务、教师、学生四类角色的验收，其中教师补录 6 名学生的成绩并提交，教务审核发布。控制台错误为 0。")

    # 13 部署方案
    s = prs.slides.add_slide(blank); bg(s, WHITE)
    header(s, "五、测试与部署", "部署方案：Docker Compose", "前端使用 Nginx 提供一个访问入口，后端连接 MySQL 容器；开发环境仍可使用 H2")
    boxes = [
        (0.65, "浏览器", "学生 / 教师 / 教务 / 管理员", NAVY, PAPER),
        (3.2, "前端 Nginx", "静态资源 + SPA 路由回退\n/api 反向代理到 backend", BLUE, BLUE_LIGHT),
        (5.95, "后端 Spring Boot", "SPRING_PROFILES_ACTIVE=mysql\n/service 8080，/api/health 健康检查", BLUE, BLUE_LIGHT),
        (8.85, "MySQL 8.4", "utf8mb4，命名卷保存数据\n首次启动建表并导入测试数据", NAVY, PAPER),
    ]
    for i, (xx, t, d, accent, light) in enumerate(boxes):
        rect(s, xx, 1.66, 2.38, 1.46, WHITE, BORDER, 0.05)
        rect(s, xx, 1.66, 2.38, 0.06, accent, None, 0)
        text(s, xx + 0.16, 1.84, 2.08, 0.3, t, 13.2, NAVY, True)
        text(s, xx + 0.16, 2.22, 2.1, 0.6, d, 9.4, TEXT2, line=1.3)
        if i < 3:
            text(s, xx + 2.4, 2.15, 0.2, 0.3, "→", 15, MUTED, align=PP_ALIGN.CENTER)
    rect(s, 0.65, 3.4, 6.0, 1.95, PAPER, BORDER, 0.03)
    text(s, 0.88, 3.54, 5.55, 0.28, "在项目根目录执行", 11.8, NAVY, True)
    text(s, 0.88, 3.91, 5.55, 1.25, "Copy-Item .env.example .env        （修改数据库密码与令牌密钥）\ndocker compose up -d --build\ndocker compose ps                    # 等待 mysql、backend、frontend 健康\nhttp://localhost:8080                # 登录四类演示账号", 10.3, TEXT2, line=1.44)
    rect(s, 6.9, 3.4, 5.78, 1.95, WHITE, BORDER, 0.03)
    text(s, 7.14, 3.54, 5.2, 0.28, "配置与验证情况", 11.8, NAVY, True)
    text(s, 7.14, 3.9, 5.24, 1.4, "✓ Docker Compose v5.8.1 执行 config --quiet 通过\n✓ MySQL 8.0.46 实际导入建表语句和测试数据脚本\n✓ H2 + Edge 完成四类角色和移动端浏览器验收\n● 本机没有 Docker 引擎，未实际执行 docker compose up\n● 项目附带 .github/workflows/ci.yml，在有 Docker 的 Ubuntu 上运行构建与冒烟", 9.4, TEXT2, line=1.34)
    rect(s, 0.65, 5.62, 12.03, 0.98, BLUE_PALE, BORDER, 0.03)
    text(s, 0.9, 5.77, 11.55, 0.72, "关于 Docker 的说明：当前 Windows 环境没有可用的 Docker 引擎，无法在本机启动容器；已完成 Compose 配置解析、数据库脚本导入和等效 H2 环境验收。\nGitHub Actions 工作流会在 ubuntu-latest 运行 docker compose up -d --build，检查 /api/health、登录接口和首页 HTML，结束后 docker compose down -v。", 10.3, TEXT2, line=1.44)
    text(s, 0.65, 6.84, 12.0, 0.25, "配置文件：后端/Dockerfile · 前端/Dockerfile · 前端/nginx.conf · docker-compose.yml · .env.example · .github/workflows/ci.yml", 9.4, MUTED)
    footer(s, 13)
    notes(s, "项目提供 Docker Compose 部署配置。三个服务是 mysql、backend 和 frontend：前端 Nginx 对宿主机提供 8080 端口并反向代理 API，后端使用 mysql profile 连接数据库，MySQL 首次启动时自动执行建表和种子数据 SQL。需要如实说明：当前本机没有 Docker 引擎，因此我只验证了 Compose 配置解析、MySQL 脚本导入和 H2 下的完整功能；项目中附了 GitHub Actions 工作流，在有 Docker 的 GitHub 运行器上会真正构建和启动，并检查健康接口和登录接口。")

    # 14 AI 使用情况
    s = prs.slides.add_slide(blank); bg(s, WHITE)
    header(s, "六、AI 使用与总结", "AI 使用情况", "AI 作为开发辅助工具，对生成的内容都做了本地核验")
    rect(s, 0.65, 1.65, 3.84, 1.75, PAPER, BORDER, 0.03)
    text(s, 0.9, 1.82, 3.35, 0.28, "使用的 AI 工具", 11.5, NAVY, True)
    text(s, 0.9, 2.2, 3.38, 0.95, "DeepSeek deepseek-flash 模型\nDeepSeek Harness 桌面端编码代理", 14.4, NAVY, True, line=1.42)
    rect(s, 4.72, 1.65, 3.93, 1.75, PAPER, BORDER, 0.03)
    text(s, 4.96, 1.82, 3.5, 0.28, "参与了哪些工作", 11.5, NAVY, True)
    text(s, 4.96, 2.18, 3.5, 1.05, "需求梳理、Spring Boot 后端与 Vue 前端编码\n数据库与种子数据、测试脚本、部署配置\n报告、PPT 与答辩讲稿初稿", 10.8, TEXT2, line=1.5)
    rect(s, 8.82, 1.65, 3.86, 1.75, PAPER, BORDER, 0.03)
    text(s, 9.06, 1.82, 3.4, 0.28, "如何核验", 11.5, NAVY, True)
    text(s, 9.06, 2.18, 3.45, 1.0, "mvn test 13/13 通过；MySQL 实际导入\nEdge 四角色流程验收；页面截图来自真实运行\n不把 AI 生成内容直接当作测试结果", 10.8, TEXT2, line=1.45)
    text(s, 0.65, 3.71, 8.3, 0.3, "开发过程中发现并修正的问题", 13, NAVY, True)
    probs = [
        ("01", "历史学期教学班状态错误", "第一次生成种子数据时，历史学期教学班被留为草稿，导致学生成绩单只显示当前学期。通过集成测试发现后修正种子脚本，重新生成数据并验证 112 个教学班的状态为已发布 82、待审核 12、草稿 18。"),
        ("02", "报告字段与界面文字错误", "复核报告时发现 teacher_id 被写成了 teaching_id；界面上的部分英文说明与中文标题不统一，已统一改为中文学期、课程和角色名称，并重新生成截图。"),
        ("03", "预览代理的跨域问题", "本地预览首次访问接口时，代理仍转发浏览器 Origin，导致登录接口返回 403。修改代理清除 Origin 并保留 Host，同时把 4173 加入本地开发 CORS 白名单后恢复正常。"),
    ]
    for i, (n, t, d) in enumerate(probs):
        yy = 4.12 + i * 0.8
        text(s, 0.68, yy, 0.5, 0.3, n, 14, BLUE, True)
        text(s, 1.2, yy - 0.02, 4.6, 0.3, t, 12.3, TEXT, True)
        text(s, 5.26, yy - 0.02, 7.4, 0.7, d, 10.1, TEXT2, line=1.36)
    rect(s, 0.65, 6.58, 12.03, 0.4, BLUE_PALE, None, 0.08)
    text(s, 0.85, 6.65, 11.8, 0.28, "AI 使用说明与完整开发过程记录：设计报告附录4 ｜ 文档/AI使用说明与开发过程记录.md", 10.3, NAVY, False, PP_ALIGN.CENTER)
    footer(s, 14)
    notes(s, "我使用了 DeepSeek 的 deepseek-flash 模型，通过 DeepSeek Harness 桌面端编码代理协作。AI 参与了前后端代码、测试数据、测试脚本和文档初稿等工作，但所有结果都经过本地编译、测试和浏览器验证。过程中例如历史学期成绩状态错误，是通过集成测试发现后修改的。详细的 AI 使用说明和开发过程记录在报告附录4和单独的文档里。")

    # 15 总结
    s = prs.slides.add_slide(blank); bg(s, WHITE)
    header(s, "六、AI 使用与总结", "总结与后续工作")
    text(s, 0.67, 1.56, 5.8, 0.3, "本次课程设计完成的内容", 13.5, NAVY, True)
    done = [
        ("系统功能", "四类角色、教学班管理、成绩录入与审核发布、成绩单与 GPA、成绩分析与学业预警、用户与日志管理。"),
        ("数据与接口", "11 张业务表、48 个接口；多专业、多班级、多课程、多状态的全量测试数据 1,344 条成绩。"),
        ("质量验证", "13 个后端测试、MySQL 脚本导入、前端类型检查与构建、四类角色和移动端浏览器验收。"),
        ("交付材料", "README、数据库脚本、Docker 部署配置、设计报告、AI 开发过程记录、答辩 PPT 与讲稿。"),
    ]
    for i, (t, d) in enumerate(done):
        yy = 2.03 + i * 1.04
        rect(s, 0.67, yy + 0.03, 0.07, 0.4, BLUE, None, 0)
        text(s, 0.94, yy - 0.02, 5.35, 0.3, t, 13.5, TEXT, True)
        text(s, 0.94, yy + 0.31, 5.4, 0.62, d, 10.7, TEXT2, line=1.36)
    text(s, 6.86, 1.56, 5.8, 0.3, "不足与后续改进方向", 13.5, NAVY, True)
    future = [
        ("统一身份认证", "目前是账号密码登录。后续可接入学校统一身份认证，并可增加令牌刷新与注销机制。"),
        ("更好的成绩管理", "增加 Excel 批量导入导出、成绩复核申请、重修与补考成绩处理等功能。"),
        ("并发与数据安全", "可为成绩表增加版本号，使用乐观锁处理多人同时修改的情况；关键操作增加更细的日志。"),
        ("实际环境验证", "在具备 Docker 的机器上完成容器部署演示，并继续完善 CI 中的自动化测试。"),
    ]
    for i, (t, d) in enumerate(future):
        yy = 2.03 + i * 1.04
        text(s, 6.9, yy - 0.02, 5.4, 0.3, f"{i+1}. {t}", 13.2, TEXT, True)
        text(s, 6.9, yy + 0.31, 5.45, 0.62, d, 10.7, TEXT2, line=1.36)
    hline(s, 0.67, 6.25, 12.66, BORDER, 1)
    text(s, 0.67, 6.38, 8.8, 0.45, "谢谢各位老师，请批评指正", 21, NAVY, True)
    text(s, 0.67, 6.94, 8.5, 0.22, "答辩人：雷文坤 · 1120245723 · 软件开发244班 · 指导教师：刘廷苍", 9.7, MUTED)
    footer(s, 15)
    notes(s, "最后总结。系统完成了四类角色的教学班管理、成绩录入审核、成绩单和分析预警等功能；有 11 张业务表、48 个接口和 1344 条成绩记录，13 个后端测试，以及真实浏览器验收。不足是还没有接入统一身份认证，也还没有在本机实际运行 Docker 容器。后续可以在这些方面继续完善。我的汇报到这里，谢谢各位老师，请批评指正。")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print("saved", OUT, f"{OUT.stat().st_size / 1024:.0f} KiB", "slides", len(prs.slides))


if __name__ == "__main__":
    build()
