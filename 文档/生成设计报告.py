#!/usr/bin/env python3
"""生成《大学成绩管理系统》课程设计报告（按模板重排，含目录页码与 AI 开发过程记录附录）。

依赖：python-docx、Pillow。目录为静态文本，页码由“从 PDF 提取标题页码”脚本回填。
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "文档"
CHARTS = DOCS / "图表"
SHOTS = DOCS / "截图"
CACHE = DOCS / "报告缓存"
OUT = DOCS / "大学成绩管理系统-课程设计报告.docx"
TOC_JSON = DOCS / "目录页码.json"

INK = "1F3A5F"
JADE = "2F6FED"
JADE_LIGHT = "EAF1FF"
PAPER = "F7F9FC"
LINE = "DCE3ED"
CLAY = "C1842D"
GRAY = "6B7788"

TOC_ENTRIES: list[tuple[int, str]] = [
    (1, "一 引言"), (2, "1.1 项目介绍"), (2, "1.2 系统开发环境"), (2, "1.3 主要技术与工具简介"),
    (1, "二 需求分析"), (2, "2.1 功能需求"), (2, "2.2 非功能需求"),
    (1, "三 系统设计"), (2, "3.1 系统总体结构"), (2, "3.2 功能模块划分与设计"),
    (3, "3.2.1 表现层设计（接口设计）"), (3, "3.2.2 业务层设计（核心业务逻辑与实现）"),
    (3, "3.2.3 持久层设计（Repository 接口）"), (2, "3.3 数据库设计"),
    (3, "3.3.1 E-R图"), (3, "3.3.2 数据表结构"), (2, "3.4 界面设计"),
    (1, "四 系统实现"), (2, "4.1 开发环境配置"), (2, "4.2 后端公共基础设施"),
    (2, "4.3 主要功能模块实现"), (3, "4.3.1 用户登录与权限控制模块"),
    (3, "4.3.2 教学班管理与排课冲突校验模块"), (3, "4.3.3 成绩录入、审核与发布模块"),
    (3, "4.3.4 学生成绩单与学业分析模块"), (2, "4.4 响应式前端与交互实现"),
    (1, "五 系统测试"), (2, "5.1 测试环境"), (2, "5.2 功能测试用例及结果"),
    (2, "5.3 性能与兼容性测试"),
    (1, "六 部署与运行说明"), (2, "6.1 部署步骤"), (2, "6.2 系统运行环境要求与访问方式"),
    (1, "七 总结与展望"), (2, "7.1 项目总结"), (2, "7.2 遇到的问题及解决方法"),
    (2, "7.3 系统不足与改进方向"),
    (1, "参考文献"), (1, "附录"), (2, "附录1：主要源代码目录结构"),
    (2, "附录2：数据库建表SQL脚本（节选）"), (2, "附录3：系统运行截图"),
    (2, "附录4：AI 使用说明与开发过程记录"),
]

try:
    TOC_PAGES: dict[str, int] = json.loads(TOC_JSON.read_text(encoding="utf-8"))
except Exception:
    TOC_PAGES = {}


def set_cell_shading(cell, fill: str):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=70, start=90, bottom=70, end=90):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_cell_borders(cell, color=LINE, sz=4):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def prevent_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


def set_run_font(run, east="宋体", latin="Times New Roman", size=12, bold=False, color=None):
    run.font.name = latin
    run.font.size = Pt(size)
    run.font.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), latin)
    rfonts.set(qn("w:hAnsi"), latin)
    rfonts.set(qn("w:eastAsia"), east)
    rfonts.set(qn("w:cs"), latin)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def set_first_line_chars(paragraph, chars=2):
    p_pr = paragraph._p.get_or_add_pPr()
    ind = p_pr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind")
        p_pr.append(ind)
    ind.set(qn("w:firstLineChars"), str(chars * 100))


def set_paragraph_border_bottom(paragraph, color="D8D1C2", sz=6):
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), "3")
    bottom.set(qn("w:color"), color)
    p_bdr.append(bottom)
    p_pr.append(p_bdr)


def shade_paragraph(paragraph, fill="F8F6F0"):
    p_pr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    p_pr.append(shd)


def add_field(run, instruction: str):
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instruction} "
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(text)
    run._r.append(fld_end)


class ReportBuilder:
    def __init__(self, doc: Document):
        self.doc = doc
        self.figure_no: dict[int, int] = {}
        self.table_no: dict[int, int] = {}
        self.chapter = 0

    def start_chapter(self, no: int):
        self.chapter = no

    # ---- paragraphs -------------------------------------------------------
    def _rich(self, paragraph, text: str, east="宋体", size=12, color=None, bold=False):
        parts = re.split(r"(\*\*.*?\*\*)", text)
        for part in parts:
            if not part:
                continue
            is_bold = part.startswith("**") and part.endswith("**")
            content = part[2:-2] if is_bold else part
            run = paragraph.add_run(content)
            set_run_font(run, east=east, size=size, bold=bold or is_bold, color=color)

    def h1(self, text: str, page_break: bool = True):
        if page_break and len(self.doc.paragraphs) > 0 and not getattr(self, "_at_start", False):
            self.doc.add_page_break()
        self._at_start = False
        p = self.doc.add_paragraph(style="Heading 1")
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(12)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        set_run_font(run, east="黑体", latin="Times New Roman", size=14, bold=False, color="000000")
        set_paragraph_border_bottom(p, "B8AA90", 8)
        self._rich = self._rich
        return p

    def h2(self, text: str):
        p = self.doc.add_paragraph(style="Heading 2")
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        set_run_font(run, east="黑体", size=12, bold=False, color="000000")
        return p

    def h3(self, text: str):
        p = self.doc.add_paragraph(style="Heading 3")
        p.paragraph_format.space_before = Pt(7)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        set_run_font(run, east="黑体", size=12, bold=False, color="000000")
        return p

    def p(self, text: str, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=12, space_after=0, color=None):
        paragraph = self.doc.add_paragraph()
        paragraph.alignment = align
        pf = paragraph.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(20)
        pf.space_before = Pt(0)
        pf.space_after = Pt(space_after)
        if indent:
            set_first_line_chars(paragraph, 2)
        self._rich(paragraph, text, size=size, color=color)
        return paragraph

    def bullets(self, items: list[str]):
        for item in items:
            paragraph = self.doc.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf = paragraph.paragraph_format
            pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            pf.line_spacing = Pt(20)
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.left_indent = Cm(0.74)
            pf.first_line_indent = Cm(-0.37)
            run = paragraph.add_run("• ")
            set_run_font(run, size=12)
            self._rich(paragraph, item)

    def small_note(self, text: str):
        paragraph = self.doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf = paragraph.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(15)
        pf.space_before = Pt(3)
        pf.space_after = Pt(7)
        self._rich(paragraph, text, east="宋体", size=9.5, color=GRAY)
        return paragraph

    def caption(self, text: str, before=True):
        paragraph = self.doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = paragraph.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(15)
        pf.space_before = Pt(4 if before else 2)
        pf.space_after = Pt(8 if not before else 3)
        pf.keep_with_next = before
        run = paragraph.add_run(text)
        set_run_font(run, east="黑体", size=10.5, color="333333")
        return paragraph

    def image(self, filename: str, caption: str, width_cm=14.3, subdir="图表"):
        path = (CHARTS if subdir == "图表" else SHOTS) / filename
        if not path.exists():
            raise FileNotFoundError(path)
        CACHE.mkdir(parents=True, exist_ok=True)
        jpg = CACHE / (re.sub(r"[^\w\u4e00-\u9fff-]", "_", Path(filename).stem) + ".jpg")
        with Image.open(path) as img:
            img = img.convert("RGB")
            max_w = 1560
            if img.width > max_w:
                img = img.resize((max_w, int(img.height * max_w / img.width)), Image.Resampling.LANCZOS)
            img.save(jpg, "JPEG", quality=88, optimize=True)
        paragraph = self.doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        paragraph.paragraph_format.line_spacing = 1.0
        paragraph.paragraph_format.space_before = Pt(5)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.keep_with_next = True
        paragraph.add_run().add_picture(str(jpg), width=Cm(width_cm))
        self.caption(caption, before=False)

    def next_figure(self, caption: str, width_cm=14.3, subdir="图表", filename=None):
        no = self.figure_no.get(self.chapter, 0) + 1
        self.figure_no[self.chapter] = no
        label = f"图{self.chapter}-{no}　{caption}"
        if filename:
            self.image(filename, label, width_cm=width_cm, subdir=subdir)
        else:
            self.caption(label, before=True)
        return label

    def table(self, caption: str, headers: list[str], rows: list[list[str]], widths: list[float] | None = None,
              font_size=9.5, center_cols: set[int] | None = None, header_fill=JADE):
        center_cols = center_cols or set()
        no = self.table_no.get(self.chapter, 0) + 1
        self.table_no[self.chapter] = no
        self.caption(f"表{self.chapter}-{no}　{caption}", before=True)
        table = self.doc.add_table(rows=1, cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        table.style = "Table Grid"
        if widths is None:
            widths = [14.65 / len(headers)] * len(headers)
        # table layout fixed
        tbl_pr = table._tbl.tblPr
        layout = OxmlElement("w:tblLayout")
        layout.set(qn("w:type"), "fixed")
        tbl_pr.append(layout)
        for i, width in enumerate(widths):
            table.columns[i].width = Cm(width)
        tbl_w = OxmlElement("w:tblW")
        tbl_w.set(qn("w:w"), str(int(sum(widths) / 2.54 * 1440)))
        tbl_w.set(qn("w:type"), "dxa")
        old_w = tbl_pr.find(qn("w:tblW"))
        if old_w is not None:
            tbl_pr.remove(old_w)
        tbl_pr.append(tbl_w)
        header_cells = table.rows[0].cells
        for i, (cell, text) in enumerate(zip(header_cells, headers)):
            cell.width = Cm(widths[i])
            set_cell_shading(cell, header_fill)
            set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            paragraph = cell.paragraphs[0]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf = paragraph.paragraph_format
            pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            run = paragraph.add_run(text)
            set_run_font(run, east="黑体", size=font_size, bold=True, color="FFFFFF")
        set_repeat_table_header(table.rows[0])
        prevent_row_split(table.rows[0])
        for ridx, row_data in enumerate(rows):
            cells = table.add_row().cells
            prevent_row_split(table.rows[-1])
            for i, (cell, text) in enumerate(zip(cells, row_data)):
                cell.width = Cm(widths[i])
                set_cell_margins(cell)
                if ridx % 2 == 1:
                    set_cell_shading(cell, "F8F6F0")
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                paragraph = cell.paragraphs[0]
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if i in center_cols else WD_ALIGN_PARAGRAPH.LEFT
                pf = paragraph.paragraph_format
                pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
                pf.line_spacing = Pt(font_size + 4.2)
                pf.space_before = Pt(0)
                pf.space_after = Pt(0)
                self._rich(paragraph, str(text), east="宋体", size=font_size)
        # small spacing paragraph after the table
        spacer = self.doc.add_paragraph()
        spacer.paragraph_format.space_before = Pt(0)
        spacer.paragraph_format.space_after = Pt(0)
        spacer.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        spacer.paragraph_format.line_spacing = Pt(5)
        run = spacer.add_run("")
        set_run_font(run, size=1)
        return table

    def code(self, text: str, size=8.3):
        for line in text.strip("\n").split("\n"):
            paragraph = self.doc.add_paragraph()
            pf = paragraph.paragraph_format
            pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            pf.line_spacing = Pt(size + 4.0)
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.left_indent = Cm(0.35)
            shade_paragraph(paragraph, "F6F3EC")
            run = paragraph.add_run(line if line else " ")
            set_run_font(run, east="宋体", latin="Consolas", size=size, color="293C36")
        spacer = self.doc.add_paragraph()
        spacer.paragraph_format.space_before = Pt(0)
        spacer.paragraph_format.space_after = Pt(0)
        spacer.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        spacer.paragraph_format.line_spacing = Pt(5)


def add_page_field_footer(section):
    footer = section.footer
    footer.is_linked_to_previous = False
    paragraph = footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    r1 = paragraph.add_run("— ")
    set_run_font(r1, size=9, color="777777")
    r2 = paragraph.add_run()
    add_field(r2, "PAGE")
    set_run_font(r2, size=9, color="777777")
    r3 = paragraph.add_run(" —")
    set_run_font(r3, size=9, color="777777")
    pg_num_type = OxmlElement("w:pgNumType")
    pg_num_type.set(qn("w:start"), "1")
    section._sectPr.append(pg_num_type)


def configure_document():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(3.175)
    sec.right_margin = Cm(3.175)
    sec.header_distance = Cm(1.5)
    sec.footer_distance = Cm(1.5)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "宋体")
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    normal.paragraph_format.line_spacing = Pt(20)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)
    for name, size in (("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 12)):
        st = doc.styles[name]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = False
        st.font.color.rgb = RGBColor(0, 0, 0)
        st._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "黑体")
    props = doc.core_properties
    props.title = "大学成绩管理系统——Java Web应用课程设计报告"
    props.subject = "Java Web应用课程设计"
    props.author = "雷文坤"
    props.keywords = "Spring Boot 4, Vue 3, 大学成绩管理系统, 课程设计"
    props.comments = "江西理工大学工业软件学院 Java Web应用课程设计"
    return doc


def build_cover(doc: Document):
    def line(text="", size=12, east="宋体", bold=False, space_before=0, space_after=0):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        r = p.add_run(text)
        set_run_font(r, east=east, size=size, bold=bold)
        return p

    line("江西理工大学工业软件学院", 22, "宋体", True, 14, 0)
    line("", 12)
    line("", 12)
    line("《Java Web应用》", 27, "宋体", False, 10, 0)
    line("课程设计报告", 34, "黑体", True, 4, 0)
    line("2026-2027学年第一学期", 16, "宋体", False, 10, 0)
    for _ in range(5):
        line("", 12)

    table = doc.add_table(rows=7, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.style = "Table Grid"
    widths = (Cm(3.7), Cm(10.6))
    table.columns[0].width = widths[0]
    table.columns[1].width = widths[1]
    tbl_pr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    tbl_w = OxmlElement("w:tblW")
    tbl_w.set(qn("w:w"), str(int((3.7 + 10.6) / 2.54 * 1440)))
    tbl_w.set(qn("w:type"), "dxa")
    old_w = tbl_pr.find(qn("w:tblW"))
    if old_w is not None:
        tbl_pr.remove(old_w)
    tbl_pr.append(tbl_w)
    fields = [
        ("课程名称：", "Java Web应用"),
        ("题    目：", "大学成绩管理系统"),
        ("专业班级：", "软件开发244班"),
        ("姓    名：", "雷文坤"),
        ("学    号：", "1120245723"),
        ("指导教师：", "刘廷苍"),
    ]
    for i, (label, value) in enumerate(fields):
        row = table.rows[i]
        row.height = Cm(1.25)
        for j, text in enumerate((label, value)):
            cell = row.cells[j]
            cell.width = widths[j]
            set_cell_margins(cell, 110, 130, 110, 130)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            r = p.add_run(text)
            set_run_font(r, east="宋体" if j == 0 else "宋体", size=14, bold=False)
    row = table.rows[6]
    row.height = Cm(1.45)
    merged = row.cells[0].merge(row.cells[1])
    merged.width = Cm(14.3)
    set_cell_margins(merged, 140, 100, 100, 100)
    merged.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p = merged.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("2026年12月31日")
    set_run_font(r, east="宋体", size=14)
    # style the cover table borders
    for r_idx, row in enumerate(table.rows):
        for cell in row.cells:
            tc_pr = cell._tc.get_or_add_tcPr()
            borders = tc_pr.first_child_found_in("w:tcBorders")
            if borders is not None:
                for e in borders:
                    e.set(qn("w:color"), "444444")
                    e.set(qn("w:sz"), "6")


def build_toc(doc: Document):
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run("目  录")
    set_run_font(r, east="黑体", size=20, bold=True)
    for level, title in TOC_ENTRIES:
        paragraph = doc.add_paragraph()
        pf = paragraph.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(20)
        pf.space_before = Pt(0)
        pf.space_after = Pt(2)
        if level == 2:
            pf.left_indent = Cm(0.65)
        elif level == 3:
            pf.left_indent = Cm(1.35)
        pf.tab_stops.add_tab_stop(Cm(14.55), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        r1 = paragraph.add_run(title)
        set_run_font(r1, east="黑体", size=12 if level < 3 else 11, bold=(level == 1))
        r2 = paragraph.add_run("\t" + str(TOC_PAGES.get(title, "00")))
        set_run_font(r2, east="宋体", latin="Times New Roman", size=11)


def write_intro(r: ReportBuilder):
    r.start_chapter(1)
    r._at_start = True
    r.h1("一 引言")
    r.p("随着高校招生规模扩大、学分制改革持续推进以及工程教育专业认证的深入，课程成绩已不再只是学期末的一张分数表，而是贯穿培养方案、教学过程、学业预警与质量评价的重要数据资产。传统依赖电子表格汇总、线下签字审核的成绩管理方式，容易产生模板版本不统一、多角色协作链路断裂、审核过程难以追溯、数据统计滞后等问题。本项目面向高校教学场景，实现了一套前后端分离的大学成绩管理系统。")

    r.h2("1.1 项目介绍")
    r.p("大学成绩管理系统是一个前后端分离的 Web 信息系统，覆盖管理员、教务人员、授课教师、学生四类角色，以及专业、行政班、学生、教师、课程、学期、教学班、选课名单、成绩、用户和操作日志等核心业务对象。系统以成绩管理为主线，将基础数据维护、教学班排课、教师成绩录入、教务审核发布、学生成绩查询、成绩分析与学业预警串联为完整闭环。")
    r.p("系统围绕以下五个目标展开设计：")
    r.bullets([
        "**业务闭环**：实现“草稿 → 待审核 → 已发布”的成绩流转，支持教务退回修改与已发布成绩撤回重审，每次流转均写入操作日志，保证过程可追溯。",
        "**数据可信**：成绩总评按课程各自的平时、期中、期末权重由服务端统一计算；所有写操作经过参数校验、业务校验与事务边界保护，数据库设置主键、外键、唯一键和 CHECK 约束。",
        "**权限清晰**：采用“角色注解 + 服务层数据域校验”的双层控制，教师只能操作本人任教的教学班，学生只能查询本人已发布成绩，教务人员承担审核职责，管理员聚焦基础数据与系统治理。",
        "**数据驱动**：提供成绩等级分布、多学期趋势、教学班/班级排行、课程成绩明细与学业预警名单，为课程建设、班级学情分析和学业帮扶提供依据。",
        "**界面简洁实用**：Vue 3 单页应用配合 Element Plus 组件，采用蓝白配色的后台管理界面和响应式布局，提供加载、空状态、错误提示和二次确认等交互，兼顾桌面端与移动端。",
    ])
    r.p("项目采用 Spring Boot 4.2.1 + Vue 3.5 + MySQL 8.4（开发与测试环境使用 H2）实现。后端共 35 个 Java 源文件、约 3299 行代码，提供 49 个接口映射；前端共 34 个 Vue/TypeScript 文件、约 8775 行代码。种子数据覆盖 4 个专业、12 个行政班、144 名学生、18 名教师、45 门课程、164 个账号、112 个教学班、1344 条选课及成绩记录，并包含 3 个学期的完整业务数据，能够支撑四类角色的主要功能场景演示与验收。")

    r.h2("1.2 系统开发环境")
    r.p("本项目在 Windows 11 环境下完成开发、编译与浏览器验收，同时提供面向 Docker 的 Linux 运行配置。具体开发、构建与测试环境如表1-1所示。")
    r.table("开发与测试环境", ["类别", "环境 / 版本", "用途与说明"], [
        ["操作系统与硬件", "Windows 11 x64；Intel i7-13650HX", "开发、Maven 构建、Edge 浏览器验收"],
        ["JDK", "Microsoft OpenJDK 21.0.13.1 LTS", "Spring Boot 4 要求 Java 17+，项目统一使用 21"],
        ["后端框架", "Spring Boot 4.2.1 / Spring Framework 7.1.1", "Web MVC、依赖注入、自动配置、事务"],
        ["持久化", "Spring JDBC JdbcClient + HikariCP", "显式 SQL、RowMapper、GeneratedKeyHolder"],
        ["构建工具", "Apache Maven 3.9.16", "编译、测试、打包可执行 JAR"],
        ["数据库", "MySQL 8.0.46（脚本实测）；生产配置 MySQL 8.4", "MySQL 8.4 为 Docker Compose 主库"],
        ["开发数据库", "H2 2.5.252（MODE=MySQL）", "启动时自动建表并载入 1344 条成绩种子"],
        ["前端框架", "Vue 3.5.48、Vue Router 4.6.5、Pinia 3.0.4", "组合式 API、路由守卫、登录状态管理"],
        ["组件与样式", "Element Plus 2.14.10、@element-plus/icons-vue 2.3.2", "表格、表单、弹窗、通知与图标"],
        ["构建与类型", "Vite 7.3.8、TypeScript 5.9.3、vue-tsc 3.4.4", "生产构建、类型检查、路由级按需分包"],
        ["开发运行时", "Node.js 24.16.0、npm 10.9.9", "安装前端依赖与执行构建"],
        ["测试", "JUnit 5 Jupiter、Spring Boot Test、Playwright-core + Edge", "单元、集成测试与浏览器端到端验收"],
        ["容器与校验", "Docker 29.10.2 CLI、Docker Compose v5.8.1", "执行 compose config 静态校验"],
    ], widths=[2.9, 6.3, 5.4], font_size=9.3)
    r.p("需要说明的是，开发机默认安装的 Java 11 不满足 Spring Boot 4 的编译要求，因此项目构建与运行均显式使用 JDK 21；当前操作环境未安装且无法在无管理员权限下启用 Docker 引擎，Compose 配置由 Docker Compose v5.8.1 完成静态校验，容器实际启动步骤详见第六章。")

    r.h2("1.3 主要技术与工具简介")
    r.p("**Spring Boot 4 与 Spring MVC。**后端以 Spring Boot 4.2.1 作为基础框架，采用嵌入式 Tomcat 11，利用自动配置和 Starter 依赖完成 Web、校验、数据访问和测试基础设施的装配。控制器负责参数接收与响应封装，业务规则集中在 Service 层，便于测试与复用。")
    r.p("**Spring JDBC 与 JdbcClient。**项目没有引入 ORM 框架，而是使用 Spring Framework 7 提供的 JdbcClient 直接编写 SQL。Repository 通过 RowMapper 将结果集映射为 Java record，通过 JdbcClient 的参数绑定避免 SQL 注入，通过 GeneratedKeyHolder 获取自增主键，并使用 @Transactional 保证成绩保存、提交、审核等多步操作的原子性。这种方案对课程设计规模而言更加透明，也便于在报告中直接说明持久层设计与数据库约束的对应关系。")
    r.p("**双数据库与 SQL 初始化。**开发与自动化测试使用 H2 的 MySQL 兼容模式，Spring SQL Init 在启动时加载 classpath 下的 schema.sql 与 data.sql，实现零配置启动；Docker 部署使用 MySQL 8.4，通过数据库官方镜像的 /docker-entrypoint-initdb.d 机制挂载建表语句和测试数据脚本。两种数据库共用同一份表结构，种子生成脚本额外为 H2 追加显式主键后的自增序列同步语句。")
    r.p("**认证与安全。**用户口令使用 PBKDF2WithHmacSHA256 进行 120000 次迭代哈希，每个新密码使用 16 字节随机盐，数据库不存储明文。登录成功后签发使用 HMAC-SHA256 签名的无状态令牌，载荷包含用户编号、过期时间与随机数，有效期默认 8 小时；RenzhengLanjieqi 统一校验令牌、账号状态与角色注解 @XuyaoJuese，业务层继续校验数据归属。")
    r.p("**Vue 3、TypeScript 与组件化前端。**前端使用 Vue 3 组合式 API 与 <script setup> 编写，Pinia 管理登录状态，Vue Router 通过路由元信息实现角色访问控制与路由级懒加载，Element Plus 提供表格、表单、弹窗与消息反馈。Vite 7 负责开发服务器、代理与生产构建，TypeScript 5.9 保证组件与接口数据的类型一致性。页面样式采用手写 CSS 设计系统，不依赖外部在线字体和图片资源，保证离线演示稳定。")
    r.p("**测试与验收工具。**后端使用 JUnit 5 与 Spring Boot Test 编写纯计算单元测试和带事务回滚的业务集成测试；浏览器端使用 Playwright-core 驱动本机 Microsoft Edge，按管理员、教务、教师、学生四种身份完成页面巡检、真实表单交互和 390×844 移动端视口检查，并自动收集控制台错误和横向溢出指标。")
    r.p("**Docker、Nginx 与持续集成。**后端镜像采用 Maven + Eclipse Temurin 多阶段构建，前端镜像采用 Node + Nginx 多阶段构建；Nginx 托管静态资源、执行 SPA history 回退并将 /api 反向代理到后端；Compose 编排 MySQL、后端与前端三个服务及命名数据卷。项目同时提供 GitHub Actions 工作流，在具备 Docker 的 Ubuntu 运行器上执行测试、构建与 Compose 冒烟。")


def write_requirements(r: ReportBuilder):
    r.start_chapter(2)
    r.h1("二 需求分析")
    r.p("需求分析阶段围绕“高校教学场景下，不同角色在成绩全生命周期中各自需要完成什么”展开。通过对成绩录入、审核发布、学生查询、教务统计和基础数据维护等典型业务的分析，将系统需求归纳为功能需求与非功能需求两部分。")

    r.h2("2.1 功能需求")
    r.p("系统设置四类角色，彼此职责分离又围绕同一成绩流程协作。各角色的主要职责与数据访问范围如表2-1所示。")
    r.table("角色权限与数据范围设计", ["角色", "主要职责", "数据范围与边界"], [
        ["管理员", "维护专业、班级、学生、教师、课程、学期等基础数据；新增管理账号、启停用账号、重置密码；查看教学班、成绩与分析；查看操作日志", "全局数据；不代替教师录入或教务审核，业务接口上由 @XuyaoJuese 与 Service 双重限制"],
        ["教务人员", "管理教学班与排课；审核通过、退回、撤回重审成绩；查看并分析全校已发布成绩、学业预警名单", "全局教学数据；不负责基础数据增删改和用户管理"],
        ["授课教师", "查看本人教学班与学生名单；按课程权重录入、保存草稿、提交本人课程成绩；查看本人课程成绩分析", "仅本人任教教学班；不能修改非本人教学班，不能审核本人提交的成绩"],
        ["学生", "查看本人已发布课程成绩、学期加权绩点与成绩单；查看本专业本班本学期课表", "仅本人成绩与本班课表；草稿、待审核成绩完全不可见"],
    ], widths=[1.75, 7.7, 5.2], font_size=9.3, center_cols={0})
    r.p("根据业务流程，将功能需求划分为六个模块：")
    r.bullets([
        "**认证与工作台**：账号密码登录、获取当前用户、修改本人密码；按角色显示不同工作台统计与快捷入口。",
        "**基础数据管理**：专业、行政班、学生、教师、课程、学期的增删改查、分页筛选和关联约束校验；学生与教师档案变更时同步关联登录账号。",
        "**教学班与排课管理**：按学期创建教学班、指定课程/教师/行政班、设置容量与上课时间地点；系统校验同一学期内教师、行政班、教室的排课冲突，并在创建时为行政班在籍学生自动生成选课与空白成绩记录。",
        "**成绩录入与审核**：教师录入分项成绩，系统实时计算总评、绩点与等级；保存草稿、提交审核；教务审核通过并发布、退回修改、撤回已发布成绩；所有流转动作可追溯。",
        "**学生学业服务**：学生查看已发布课程成绩、学期与累计平均绩点、加权平均分、已获学分和成绩单；成绩单支持打印/保存为 PDF；查看当前学期课表。",
        "**分析与系统治理**：基于已发布成绩计算平均分、及格率、优秀率、五级分布、课程/教学班明细、班级排行、多学期趋势与学业预警名单；提供账号管理与只增不改的操作日志查询。",
    ])
    r.p("为保证业务规则一致，系统明确以下关键约束，并在实现中由前后端共同落实，其中不可绕过的校验全部放在服务端：", indent=True)
    r.bullets([
        "课程平时、期中、期末三项权重由课程档案定义，必须为非负数且总和为 100%；未设置权重的分项不参与计算，教师无需填写。",
        "成绩草稿允许部分学生或部分分项为空；每位学生只要自己的全部计权分项填写完整即可单独提交，不需要等其他学生；全部学生都提交后教学班才自动进入待审核。",
        "仅 DRAFT 状态的授课教师可修改成绩；SUBMITTED 状态锁定，等待教务审核；PUBLISHED 状态学生可见。",
        "教务退回必须填写审核意见；撤回已发布成绩必须填写原因；撤回或退回后成绩恢复为 DRAFT，原成绩保留，待教师修改并重新提交、审核通过后再次发布。",
        "排课冲突判定考虑同一学期、同一星期、节次区间重叠以及教学周区间重叠；容量不得小于该行政班在籍学生数；已有成绩录入的教学班不可调整排课。",
        "基础数据被引用时禁止删除：专业下有班级、班级下有学生或教学班、课程/教师/学期已有教学班等均拒绝删除，并给出明确提示；已有关联成绩的学生不能直接删除或变更班级。",
        "学生查询成绩与成绩单时只读取所在教学班状态为 PUBLISHED 的完整成绩记录，不暴露任何草稿或待审核数据；教师分析数据同样限制在本人任教范围。",
    ])
    r.p("测试数据需求方面，系统要求覆盖多角色、多专业、多班级、多课程、多学期以及不同成绩状态的业务记录。种子数据生成结果如表1-1相关说明及第三章所示：当前学期 48 个教学班中，草稿 18 个、待审核 12 个、已发布 18 个；草稿中同时包含空白、只录入一半和已录完整三种形态；演示教师 T2005 同时拥有三种状态的教学班，演示学生可查看 3 个学期共 11 门已发布课程。")

    r.h2("2.2 非功能需求")
    r.p("**安全性与隐私。**所有非登录接口须携带有效令牌；密码使用带盐慢哈希，令牌签名使用独立服务端密钥并设置过期时间；角色权限在拦截器统一校验，数据范围在服务层二次校验，避免仅靠前端隐藏按钮造成的越权风险。参数使用 Jakarta Bean Validation 校验，输入长度与取值范围受限；错误响应不返回堆栈和数据库细节。日志中不记录密码、令牌等敏感信息。")
    r.p("**数据一致性与可追溯性。**数据库采用 InnoDB 事务与外键约束，服务层在成绩保存、提交、审核、删除、创建教学班等跨表操作上使用 @Transactional。成绩计算统一由 ChengjiJisuanqi 完成，避免前端试算与后端落库口径不一致。所有关键写操作写入 operation_logs，包含操作人、角色、模块、动作、详情、来源 IP 与时间。")
    r.p("**易用性与响应式。**系统遵循现代 Web 应用交互规范：表单有必填标识和提示；危险操作有二次确认；状态使用一致的语义色标签；列表提供加载态、空状态、错误提示和分页；成绩录入页显示录入进度、未保存标记、逐行试算和行内校验；布局在 1200px、900px、640px 等断点自适应，移动端使用抽屉式导航，数据表格可横向滚动。")
    r.p("**性能与可维护性。**数据库为外键、状态和常用查询列建立索引；列表请求使用分页；前端按路由懒加载，生产构建压缩后主包约 353KB（gzip），避免首次加载全部业务页面。后端采用分层架构，公共响应、异常处理、认证、审计、成绩计算等横切逻辑集中封装，新增业务模块可按 Controller → Service → Repository 的模式扩展。")
    r.p("**兼容性与可部署性。**前端面向现代 Chromium、Firefox、Safari 等支持 ES2022 的浏览器；后端仅依赖标准 Java 21 与数据库，开发时使用 H2 实现零配置启动，部署时通过环境变量切换 MySQL 与密钥，同一套源代码可运行于 Windows、Linux 和 Docker。系统对时区统一采用 Asia/Shanghai，避免跨时区成绩发布时间显示异常。")
    r.p("**可测试性。**成绩计算、权限边界、状态流转等关键规则均可在服务层直接测试；种子数据具有确定性与完整外键关系，支持每次测试前自动重建。前端每个接口统一通过 http.ts 封装，便于注入错误处理和统一处理 401 会话过期。")


def write_design(r: ReportBuilder):
    r.start_chapter(3)
    r.h1("三 系统设计")
    r.p("系统设计遵循“分层清晰、责任单一、规则集中、数据可追溯”的原则。总体结构上采用 B/S 架构与前后端分离模式；业务上按角色与成绩生命周期划分模块；数据上以课程、教学班、学生和成绩为核心组织实体关系，并用数据库约束保障引用完整性。")

    r.h2("3.1 系统总体结构")
    r.p("系统由客户端、接入层、Spring Boot 应用层和数据层构成，总体架构如图3-1所示。用户通过浏览器访问前端单页应用：生产环境由 Nginx 托管构建后的静态资源，并在 /api 路径将请求反向代理到后端；开发环境由 Vite 提供热更新和 /api 代理。后端为无状态单体应用，依次经过认证拦截与角色校验、REST 控制器、业务服务、Repository 与 JdbcClient，最终访问 MySQL 或 H2 数据库。")
    r.next_figure("系统总体架构图", filename="图1-系统总体架构图.png", width_cm=14.5)
    r.p("在部署视图上，Docker Compose 定义三个服务：frontend 为 Nginx 前端容器（默认对宿主机暴露 8080 端口）、backend 为 Spring Boot 容器（容器内 8080 端口）、mysql 为 MySQL 8.4 数据库容器。后端通过环境变量 SPRING_PROFILES_ACTIVE=mysql 激活 MySQL 配置；数据库首次创建时自动执行挂载的建表与测试数据脚本；后端与 MySQL 均配置健康检查，前端在 backend 健康后启动。开发、测试与生产环境的差异被收敛到配置文件和环境变量中。")
    r.p("从代码组织看，后端按 common、config、model、repo、service、controller 六个包划分：common 提供统一响应、分页、业务异常、全局异常处理、认证上下文与成绩计算；config 提供拦截器和 Web 配置；repo 封装全部 SQL；service 承担业务规则与事务；controller 只做参数绑定与响应包装。前端按 api、stores、router、layout、components、views、utils 分层，与后端资源边界一一对应。")

    r.h2("3.2 功能模块划分与设计")
    r.p("系统模块划分为六个部分：认证与工作台模块负责身份认证与角色化入口；基础数据模块管理专业、班级、学生、教师、课程、学期；教学运行模块维护教学班、排课与选课名单；成绩管理模块实现录入、提交、审核、退回与撤回；学业服务模块提供个人成绩、成绩单、GPA 与课表；分析与系统治理模块提供成绩统计、学业预警、用户管理与操作日志。模块之间通过主键关联、服务调用和统一响应衔接，不共享可变全局状态。")

    r.h3("3.2.1 表现层设计（接口设计）")
    r.p("后端对外提供 49 个接口映射，统一使用 /api 前缀和 JSON 数据格式。所有成功响应采用统一结构 TongyiFanhui<T>，包含 success、message、data、timestamp 四个字段；分页结果采用 FenyeJieguo<T>，包含 items、total、page、size。错误响应遵循相同外层结构，并根据情况返回 400、401、403、404、409 或 500 状态码。")
    r.p("除 /api/auth/login 与 /api/health 外，所有 /api/** 请求均经过 RenzhengLanjieqi：从 Authorization: Bearer <token> 中读取令牌，验证签名、过期时间与账号状态，将登录用户写入线程级 RenzhengShangxiawen；随后检查 @XuyaoJuese 声明的允许角色。对同一 HTTP 方法路径，服务层还会根据业务归属进一步限制数据范围。主要接口如表3-1所示。")
    r.table("主要 REST 接口设计", ["模块", "方法与路径", "允许角色", "说明"], [
        ["认证", "POST /api/auth/login", "公开", "校验用户名与密码，更新最近登录时间并签发令牌"],
        ["认证", "GET /api/auth/me；PUT /api/auth/password", "已登录", "获取当前用户档案；校验原密码后修改本人密码"],
        ["工作台", "GET /api/dashboard", "已登录", "按角色返回统计卡片、待审核/教学班、最近成绩、课表、预警等"],
        ["基础数据", "GET /api/majors、/classes、/teachers、/courses、/semesters；/students 仅管理/教务可读", "已登录（学生列表仅 ADMIN/ACADEMIC）", "列表查询、筛选项与分页；写操作均限 ADMIN"],
        ["教学班", "GET /api/teaching-classes；GET /api/teaching-classes/{id}", "已登录", "教师仅见本人教学班、学生仅见本班开课，服务端自动过滤"],
        ["教学班", "POST/PUT/DELETE /api/teaching-classes", "ADMIN、ACADEMIC", "创建、调整排课、删除；执行排课冲突校验与草稿态限制"],
        ["成绩录入", "GET /api/teaching-classes/{id}/sheet", "ADMIN、ACADEMIC、TEACHER", "查看成绩明细表；学生不可访问，教师只可查看本人教学班"],
        ["成绩录入", "PUT /api/teaching-classes/{id}/grades", "TEACHER", "保存成绩草稿：权重计算总评、绩点与等级；仅本人 DRAFT 可操作"],
        ["成绩流转", "POST /api/teaching-classes/{id}/submit；POST .../grades/{gradeId}/submit", "TEACHER", "逐人提交：该生计权分项完整即可提交；全部学生提交后状态改为 SUBMITTED"],
        ["成绩审核", "POST /api/teaching-classes/{id}/review", "ACADEMIC", "decision=APPROVE 通过并发布；RETURN 退回且必须填写意见"],
        ["成绩审核", "POST /api/teaching-classes/{id}/reopen", "ACADEMIC", "已发布成绩撤回重审，状态恢复 DRAFT 并暂停展示"],
        ["学生服务", "GET /api/my/grades；GET /api/my/transcript", "STUDENT", "仅返回本人已发布课程；成绩单按学期分组并计算 GPA"],
        ["成绩分析", "GET /api/analytics/overview?semesterId=", "ADMIN、ACADEMIC、TEACHER", "统计分布、课程明细、班级排行、趋势与预警；教师限定本人范围"],
        ["系统治理", "/api/users/**；/api/logs；GET /api/health", "ADMIN（health 公开）", "账号新增/状态/重置密码；日志分页；健康检查"],
    ], widths=[1.5, 5.0, 2.7, 5.45], font_size=8.7)
    r.p("前端通过 src/api/http.ts 统一封装 fetch 请求，自动在请求头附带令牌，检查响应体 success 标志，对 401 统一清理会话并跳转登录页。路由 meta.roles 声明页面允许的角色，全局前置守卫在路由跳转前校验登录状态与角色权限；页面功能按钮再根据当前角色和业务状态显示，但前端的隐藏只是体验优化，真正的权限判断始终在后端完成。")

    r.h3("3.2.2 业务层设计（核心业务逻辑与实现）")
    r.p("**成绩计算口径。**每门课程在 courses 表中保存平时、期中、期末三项权重 w_u、w_m、w_f，满足 w_u+w_m+w_f=100。教师录入的分项成绩经 ChengjiJisuanqi 统一校验为非空或 0～100 的两位小数，总评计算公式为：")
    r.p("总评 =（平时 × w_u + 期中 × w_m + 期末 × w_f）÷ 100，四舍五入保留两位小数。", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
    r.p("若某分项权重为 0，则该分项不要求填写，也不参与总评。保存草稿时，若任一有权重的分项缺失，则总评、绩点、等级均置为空，并由页面即时提示；仅当全部计权分项完整时才写入三者的计算结果。每位学生提交时再次检查该生的全部计权分项和总评非空，防止通过前端绕过或异常数据提交不完整成绩；不要求其他学生已填写完整。五级制绩点换算规则如表3-2所示，总评按 90、80、70、60 四个边界划分，均采用“大于等于”判断。")
    r.table("百分制总评与五级制绩点换算", ["等级", "总评分数区间", "绩点", "学业含义"], [
        ["优秀", "90 ≤ 总评 ≤ 100", "4.00", "表现优秀，计入通过学分"],
        ["良好", "80 ≤ 总评 < 90", "3.00", "表现良好，计入通过学分"],
        ["中等", "70 ≤ 总评 < 80", "2.00", "达到课程要求，计入通过学分"],
        ["及格", "60 ≤ 总评 < 70", "1.00", "达到及格线，计入通过学分"],
        ["不及格", "0 ≤ 总评 < 60", "0.00", "未获得学分，进入学业预警统计"],
    ], widths=[1.8, 4.8, 2.2, 5.85], font_size=9.5, center_cols={0, 1, 2})
    r.p("**成绩流转状态机。**成绩直接关系到学生权益，必须做到状态清晰、操作留痕。系统以教学班为状态载体，在 teaching_classes.grade_status 上维护 DRAFT、SUBMITTED、PUBLISHED 三种状态，同一教学班内所有成绩记录共享状态，从而避免逐条成绩状态不一致。完整状态转换如图3-2所示。")
    r.next_figure("成绩流转状态图", filename="图2-成绩流转状态图.png", width_cm=14.4)
    r.bullets([
        "**DRAFT（草稿）**：授课教师可录入、修改、保存和提交；学生端完全不可见。只有该状态且未录入任何成绩时，教学班管理端才允许调整排课或删除教学班。",
        "**SUBMITTED（待审核）**：教师提交后进入锁定状态，教师端保存与提交接口会因状态校验而拒绝修改；教务可查看并选择通过或退回。",
        "**PUBLISHED（已发布）**：教务审核通过后写入 published_at，学生成绩查询、成绩单、GPA 与各项分析立即可见；如需更正，只能由教务填写原因后撤回重审。",
        "**退回（SUBMITTED → DRAFT）**：必须填写审核意见；退回后保留原成绩供教师修改，重新提交并审核通过后再次发布。",
        "**撤回重审（PUBLISHED → DRAFT）**：必须填写原因；撤回后立即暂停向学生展示该教学班成绩，重新发布后恢复。",
        "每次保存、提交、审核通过、退回、撤回及相关基础操作均由 ShenjiFuwu 写入 operation_logs，记录操作人、角色、来源 IP、动作编码与中文详情。",
    ])
    r.p("状态校验采用显式的服务层判断：ChengjiFuwu.saveDraft 仅接受 DRAFT；submit 仅接受 DRAFT 且所有总评完整；review 仅接受 SUBMITTED；reopen 仅接受 PUBLISHED。同时，JiaoxuebanFuwu.create/update 校验行政班在籍人数与容量、教学班唯一编码以及教师/行政班/教室的排课冲突。冲突算法以同一学期为范围，当星期相同、节次区间 [start_section, end_section] 有交集，且从“1-16周”等文本解析出的教学周范围也有交集时，分别报告授课教师、行政班或教室已被占用。")
    r.p("**数据范围与事务边界。**JiaoxuebanFuwu.scopedViews() 根据当前登录角色返回可见教学班：教师强制过滤 teacher_id 为本人，学生过滤 class_id 为本人所在行政班，管理员与教务可见全部。教务分析接口采用相同的教师范围过滤。写操作均标注 @Transactional：例如创建教学班时插入 teaching_classes 后为所有在籍学生批量插入 enrollments 与 grades，任何一步失败都会回滚，不会出现有教学班而无选课记录的中间状态。")
    r.p("**GPA、成绩单与分析口径。**学生成绩单仅取已发布且有总评的记录，按学期分组，分别计算学期与累计指标：平均绩点 = Σ(课程绩点 × 学分) ÷ Σ学分；加权平均分 = Σ(总评 × 学分) ÷ Σ学分；已获学分为总评不低于 60 分的课程学分之和；不及格门数为总评低于 60 分的记录数。分析服务基于已发布成绩，统计优秀/良好/中等/及格/不及格五个区间、及格率、优秀率、各教学班成绩明细、各行政班排行、跨学期平均分与及格率趋势，以及对有不及格课程学生的学业预警名单。")

    r.h3("3.2.3 持久层设计（Repository 接口）")
    r.p("根据课程设计模板中“持久层设计（Mapper 接口）”的要求，本项目在保持分层思想的前提下，使用 Spring JDBC 的 Repository 组件代替 MyBatis Mapper。每个 Repository 依赖 JdbcClient，使用参数占位符绑定用户输入，避免 SQL 注入；结果集通过 RowMapper 映射为 ShujuMoxing 中定义的不可变 record，不将数据库行直接暴露给前端。表3-3列出了四个主要 Repository 的职责和代表方法。")
    r.table("Repository 职责与代表方法", ["Repository", "职责", "代表方法", "涉及主要表"], [
        ["YonghuCangku", "按用户名/用户编号/关联档案查询用户；新增账号；同步用户名、显示名与启用状态；更新密码与最近登录时间；维护状态", "findByUsername、findById、findByStudentId、insertLinked、updateLinkedIdentity、countActiveAdmins", "users"],
        ["JiaowuCangku", "专业、行政班、学生、教师、课程、学期等基础数据的查询、分页筛选与 CRUD；学期当前标志切换", "listMajors、findStudentByNo、insertCourse、updateSemester、clearCurrentSemesters", "majors、class_groups、students、teachers、courses、semesters"],
        ["JiaoxueCangku", "教学班联表查询、排课调整与删除、选课与空白成绩初始化、成绩行查询与更新、状态流转、已发布成绩事实查询", "listViews、insert、enrollStudent、updateGrade、markSubmitted、markPublished、markReturned、markReopened、listStudentPublishedGrades、listPublishedGradeFacts", "teaching_classes、enrollments、grades 及课程/教师/班级/学期"],
        ["RizhiCangku", "操作日志插入与按时间倒序查询", "insert、listAll", "operation_logs"],
    ], widths=[3.05, 4.8, 4.65, 2.15], font_size=8.5)
    r.p("ShujukuHang 工具类统一处理可为空的 BIGINT/INT、LocalDateTime 与 LocalDate 映射，并通过 GeneratedKeyHolder 返回新增记录的主键。与 ORM 相比，显式 SQL 让报告的持久层设计能够直接对应到表结构和约束；分页筛选在各 Repository 返回结果后由 Service 统一使用 FenyeJieguo.of 完成（当前数据规模较小，逻辑清晰且便于测试）。MySQL 版本脚本为纯 SQL，可在 mysql:8.4 容器中自动执行；H2 版本 data.sql 末尾追加 ALTER TABLE ... ALTER COLUMN id RESTART WITH 同步自增序列，保证测试过程中新增记录不会与种子主键冲突。")

    r.h2("3.3 数据库设计")
    r.h3("3.3.1 E-R图")
    r.p("数据库共设计 11 张业务表。核心关系可概括为：专业与行政班为一对多；行政班与学生为一对多；行政班、课程、教师、学期分别与教学班为一对多；教学班与学生通过选课表 enrollments 构成多对多关系，同时每条选课对应一条 grades 成绩记录；用户表通过 student_id、teacher_id 与档案建立零或一条绑定关系，并通过 user_id 关联操作日志。核心实体关系如图3-3所示。")
    r.next_figure("数据库 E-R 图（核心实体与关系）", filename="图3-数据库E-R图.png", width_cm=14.55)
    r.p("在参照完整性方面，majors.id → class_groups.major_id、class_groups.id → students.class_id、students.id → enrollments.student_id 等外键均禁止删除仍被引用的主记录；enrollments 与 grades 对 (teaching_class_id, student_id) 建立联合唯一约束，确保同一学生在同一教学班只有一条选课与一条成绩记录；teaching_classes 对 code 建立唯一约束，教师工号、学号、课程代码、学期代码、用户名等业务编号均设唯一索引。")

    r.h3("3.3.2 数据表结构")
    r.p("全部数据表及其用途、关键约束如表3-4所示。字段类型针对 MySQL 8.0+ 设计，同时兼容 H2 的 MySQL 模式。")
    r.table("数据表总览", ["序号", "表名", "中文含义", "关键约束与说明"], [
        ["1", "majors", "专业", "code 唯一；name、degree、duration、status"],
        ["2", "class_groups", "行政班", "code 唯一；major_id 外键；grade_year、counselor"],
        ["3", "students", "学生档案", "student_no 唯一；major_id、class_id 外键；学籍状态"],
        ["4", "teachers", "教师档案", "teacher_no 唯一；职称、所属院系、状态"],
        ["5", "users", "系统账号", "username 唯一；role/status 检查约束；student_id、teacher_id 可空外键"],
        ["6", "courses", "课程库", "code 唯一；credits>0；三项权重非负且合计 100"],
        ["7", "semesters", "学期", "code 唯一；term∈{1,2}；is_current 当前学期标记"],
        ["8", "teaching_classes", "教学班/开课", "code 唯一；5 个外键；grade_status 检查；weekday 1–7"],
        ["9", "enrollments", "选课名单", "(teaching_class_id, student_id) 联合唯一；删除教学班级联"],
        ["10", "grades", "成绩记录", "(teaching_class_id, student_id) 联合唯一；分数范围 CHECK；外键更新人"],
        ["11", "operation_logs", "操作日志", "user_id 外键（删除用户时置空）；模块、动作、详情、IP、时间"],
    ], widths=[1.05, 3.0, 2.25, 8.35], font_size=8.9, center_cols={0})
    r.p("除总览之外，下面给出与成绩业务最密切的主要核心表字段设计，完整字段以数据库/建表语句.sql 为准。")
    r.table("users 用户表", ["字段名", "类型", "允许空", "约束/说明"], [
        ["id", "BIGINT", "否", "主键，自增"],
        ["username", "VARCHAR(40)", "否", "登录账号，唯一；学生/教师账号随档案同步"],
        ["password_hash", "VARCHAR(220)", "否", "PBKDF2 口令哈希，格式为 算法$迭代次数$盐$哈希"],
        ["display_name", "VARCHAR(40)", "否", "显示姓名"],
        ["role", "VARCHAR(16)", "否", "CHECK 限定 ADMIN / ACADEMIC / TEACHER / STUDENT"],
        ["status", "VARCHAR(16)", "否", "ACTIVE / DISABLED；停用后拦截器拒绝访问"],
        ["student_id", "BIGINT", "是", "外键 students(id)，学生账号绑定；删除学生时 SET NULL"],
        ["teacher_id", "BIGINT", "是", "外键 teachers(id)，教师账号绑定；删除教师时 SET NULL"],
        ["last_login_at", "DATETIME", "是", "最近成功登录时间"],
        ["created_at", "DATETIME", "否", "创建时间，默认当前时间"],
    ], widths=[3.0, 2.6, 1.25, 7.8], font_size=8.9)
    r.table("courses 课程表", ["字段名", "类型", "约束/说明"], [
        ["id / code / name", "BIGINT / VARCHAR(24) / VARCHAR(80)", "主键自增 / 唯一课程代码 / 课程名称"],
        ["category", "VARCHAR(24)", "CHECK：PUBLIC_REQUIRED、BASIC、CORE、ELECTIVE、PRACTICE"],
        ["credits / hours", "DECIMAL(3,1) / INT", "学分大于 0；学时用于教学安排展示"],
        ["assessment_type", "VARCHAR(12)", "CHECK：EXAM（考试）/ CHECK（考查）"],
        ["department", "VARCHAR(60)", "开课院系/教研单位"],
        ["usual_weight / midterm_weight / final_weight", "INT", "三项非负且合计等于 100（CHECK 约束）"],
        ["status / description / created_at", "VARCHAR(16) / VARCHAR(300) / DATETIME", "课程状态（启用/停用）、简介、创建时间"],
    ], widths=[5.0, 4.2, 5.45], font_size=8.9)
    r.table("teaching_classes 教学班表", ["字段名", "类型", "约束/说明"], [
        ["id / code", "BIGINT / VARCHAR(48)", "主键自增 / 教学班唯一编码"],
        ["semester_id / course_id / teacher_id / class_id", "BIGINT", "分别外键关联学期、课程、教师、行政班（不可空）"],
        ["capacity / weekday / start_section / end_section", "INT", "容量；星期 1–7；节次 1–14 且结束不早于开始"],
        ["weeks / classroom", "VARCHAR(30) / VARCHAR(60)", "教学周范围、上课地点"],
        ["grade_status", "VARCHAR(16)", "CHECK：DRAFT / SUBMITTED / PUBLISHED，默认 DRAFT"],
        ["submitted_at / published_at", "DATETIME", "提交与发布时间，由状态流转写入"],
        ["review_remark", "VARCHAR(300)", "最近一次退回/撤回意见，教师端可见"],
        ["created_by / created_at", "BIGINT / DATETIME", "创建人外键 users(id)、创建时间"],
    ], widths=[5.4, 3.5, 5.75], font_size=8.9)
    r.table("enrollments 与 grades 核心表", ["表名", "字段名", "类型 / 约束", "说明"], [
        ["enrollments", "id；teaching_class_id；student_id；enrolled_at", "BIGINT 主键；两个外键非空；联合唯一", "教学班选课名单；教学班删除时级联删除"],
        ["grades", "id；teaching_class_id；student_id", "BIGINT 主键；两外键非空；联合唯一", "一行对应一名学生在一门教学班的成绩"],
        ["grades", "usual_score / midterm_score / final_score", "DECIMAL(5,2)，可空；CHECK 0–100", "分项原始分；权重为 0 的分项为空"],
        ["grades", "total_score / grade_point / letter_grade", "DECIMAL(5,2) / DECIMAL(3,2) / VARCHAR(12)", "服务端计算的总评、绩点与等级"],
        ["grades", "remark / updated_by / updated_at", "VARCHAR(200) / BIGINT / DATETIME", "缺考缓考等备注、最后更新人与更新时间"],
    ], widths=[1.9, 5.5, 3.3, 3.95], font_size=8.8)
    r.p("索引方面，除主键与唯一约束自动创建的索引外，建表脚本显式创建了 idx_class_major、idx_student_class、idx_student_major、idx_tc_semester、idx_tc_teacher、idx_tc_class、idx_tc_course、idx_tc_status、idx_enrollment_student、idx_grade_student、idx_log_created 等索引，用于支撑“按学期/教师/班级/状态筛选教学班、按学生查成绩、按时间倒序查日志”等高频查询。所有 DDL 注释与检查约束均写入数据库/建表语句.sql，测试数据由脚本/生成测试数据.py 确定性生成。")

    r.h2("3.4 界面设计")
    r.p("界面设计以清楚、简洁、便于日常使用为原则，采用常见的高校后台管理系统布局。强调色为橙色（#D46211），辅助中性色为深灰（#1F2937）、浅灰背景（#F4F6F9）和白色卡片，状态色仍保留绿色/蓝色/红色等语义区分；标题及正文统一使用微软雅黑。登录页左侧简要说明系统用途和四类角色，右侧顶部是一行“管理员、教务人员、授课教师、学生”四个身份切换标签，切换时自动填入对应演示账号；业务页使用深灰色固定侧栏、白色顶栏和浅灰内容区。")
    r.p("布局上采用“侧栏导航 + 顶栏 + 内容区”的桌面结构：侧栏按角色展示不同菜单，顶栏包含面包屑、日期、用户信息与修改密码/退出入口；内容区最大宽度 1500 像素，以统计卡片、数据表格、筛选条、图表和状态标签形成清晰的视觉层级。移动端（宽度 ≤900px）将侧栏收起为抽屉式导航，通过顶栏菜单按钮打开，带遮罩层和滚动锁定；宽度 ≤640px 时表单网格变为单列、弹窗宽度自适应、表格在卡片内部横向滚动。")
    r.p("交互设计遵循一致性和反馈及时原则：状态标签使用统一语义色（草稿-琥珀、待审核-蓝、已发布-绿）；删除、提交、审核、撤回等不可逆或高风险操作均需二次确认；表格加载使用骨架或加载遮罩，无数据时给出解释性空状态；接口错误以消息提示显示服务端业务原因；成绩录入页在输入时即时试算总评、绩点、等级，并在页面上显示“有未保存修改/已保存”状态和未录完人数；成绩单页面提供打印/保存 PDF 专用样式。登录页提供四类演示账号一键填充，降低演示和验收成本；关键页面截图将在第四章与附录3中展示。")


def write_implementation(r: ReportBuilder):
    r.start_chapter(4)
    r.h1("四 系统实现")
    r.p("本章从开发环境、公共基础设施、登录与权限、教学班排课、成绩录入审核、成绩单与分析、响应式前端等方面说明系统的具体实现，并插入实际运行截图进行佐证。所有截图均由本机运行的 Spring Boot 后端与 Vue 生产构建产物在 Microsoft Edge 中实际渲染后截取。")

    r.h2("4.1 开发环境配置")
    r.p("后端源代码位于 后端/，采用标准 Maven 工程结构，入口类为 com.zhixing.chengji.ChengjiYingyong。pom.xml 继承 spring-boot-starter-parent 4.2.1，声明 Java 21，并引入 spring-boot-starter-webmvc、spring-boot-starter-jdbc、spring-boot-starter-validation、h2、mysql-connector-j 与 spring-boot-starter-test 六个依赖。其中 Web Starter 使用 Spring Boot 4 的 webmvc 命名；测试 Starter 自带 JUnit Jupiter。")
    r.p("默认配置 application.yml 使用 H2 内存数据库，并以 MODE=MySQL 兼容 MySQL 语法；Spring SQL Init 在每次启动时自动执行 db/schema.sql 与 db/data.sql，因此本地开发无需安装 MySQL 即可运行完整演示。application-mysql.yml 通过 SPRING_PROFILES_ACTIVE=mysql 激活，数据源 URL、用户名和密码均从环境变量 DB_URL、DB_USERNAME、DB_PASSWORD 读取。核心配置节选如下：")
    r.code("""
spring:
  datasource:
    url: jdbc:h2:mem:gradebook;MODE=MySQL;DATABASE_TO_LOWER=TRUE;DB_CLOSE_DELAY=-1
    driver-class-name: org.h2.Driver
    username: sa
  sql:
    init:
      mode: always
      encoding: UTF-8
      schema-locations: classpath:db/schema.sql
      data-locations: classpath:db/data.sql
app:
  token-secret: ${APP_TOKEN_SECRET:zhixing-gradebook-local-demo-secret-change-me-2026}
  token-ttl-hours: ${APP_TOKEN_TTL_HOURS:8}
  cors-origins: ${APP_CORS_ORIGINS:http://localhost:5173,http://127.0.0.1:5173,...}
""")
    r.p("前端源代码位于 前端/，package.json 声明 Vue 3.5.48、Vue Router 4.6.5、Pinia 3.0.4、Element Plus 2.14.10 等运行依赖，以及 Vite 7.3.8、TypeScript 5.9.3、vue-tsc 3.4.4 等开发依赖。vite.config.ts 配置 /api 代理：开发模式指向 127.0.0.1:8080，并允许通过环境变量 VITE_API_TARGET 覆盖；构建时将各路由页面拆分为独立 chunk，并通过 @vitejs/plugin-vue 编译单文件组件。开发时分别执行 mvn spring-boot:run（后端）与 npm run dev（前端），访问 http://localhost:5173 即可联调。")
    r.p("种子数据由脚本/生成测试数据.py 确定性生成：先构造 4 个专业 × 3 个年级共 12 个行政班与 144 名学生，再构造 18 位教师、45 门课程、3 个学期和 112 个教学班，在满足教师/班级不冲突的约束下排课，最后按权重生成各分项成绩并写入成绩、选课和日志。脚本同时输出 MySQL 版本（数据库/建表语句.sql、测试数据.sql）和供 H2 使用的后端资源版本（schema.sql、data.sql），两种版本仅在 H2 序列同步语句上存在差异。")

    r.h2("4.2 后端公共基础设施")
    r.p("**统一响应与异常处理。**所有 Controller 返回 TongyiFanhui<T>，静态工厂方法统一构造 success、message、data 与 timestamp。全局异常处理器 QuanjuYichangChuli 捕获 YewuYichang（携带业务 HTTP 状态码与中文提示）、参数校验异常、消息不可读异常、数据库完整性异常与兜底异常，返回统一错误结构，不向前端暴露堆栈。参数校验失败时，从 FieldError 中收集可读信息并以分号拼接，例如“平时、期中、期末三项成绩权重之和必须为 100%”。")
    r.p("**认证上下文与角色校验。**RenzhengLanjieqi 在 preHandle 中解析 Bearer 令牌，验证签名与过期时间，查询用户并确认状态为 ACTIVE，再构造 RenzhengShangxiawen.LoginUser 放入 ThreadLocal；afterCompletion 中清理，避免线程复用导致身份泄漏。拦截器同时读取处理方法或控制器类上的 @XuyaoJuese，若当前用户角色不在允许集合中则返回 403。RenzhengShangxiawen.LoginUser 同时记录用户编号、姓名、角色、学生/教师档案 ID 与来源 IP，供 Service 层做数据归属判断和审计日志使用。")
    r.p("**事务与日志。**所有会修改多张表的 Service 方法使用 @Transactional，例如学生创建（插入学生、创建账号、生成当前学期选课与成绩）、教学班创建（插入教学班、批量生成选课与成绩）、成绩提交与审核。ShenjiFuwu 对关键操作统一写入 operation_logs：来源 IP 从 X-Forwarded-For、X-Real-IP 或 remoteAddr 解析，登录时传入实际用户；详情字段在前端显示为中文业务描述，动作编码保留用于检索与统计。以下是 RenzhengLanjieqi 与 ChengjiJisuanqi 的关键代码节选：")
    r.code("""
long userId = tokenService.parseUserId(header.substring(7).trim());
User user = userRepository.findById(userId)
        .orElseThrow(() -> YewuYichang.unauthorized("账号不存在，请重新登录"));
if (!"ACTIVE".equals(user.status())) throw YewuYichang.unauthorized("账号已停用，请联系管理员");
RenzhengShangxiawen.set(new LoginUser(user.id(), user.username(), user.displayName(), user.role(),
        user.studentId(), user.teacherId(), clientIp(request)));
XuyaoJuese required = method.getMethodAnnotation(XuyaoJuese.class);
if (required == null) required = method.getBeanType().getAnnotation(XuyaoJuese.class);
if (required != null && Arrays.stream(required.value()).noneMatch(loginUser::hasRole)) {
    throw YewuYichang.forbidden("当前账号无权执行该操作");
}
// AfterCompletion: RenzhengShangxiawen.clear();

// ChengjiJisuanqi.calculate：统一计算口径
BigDecimal total = BigDecimal.ZERO;
if (usualWeight > 0) total = total.add(usual.multiply(BigDecimal.valueOf(usualWeight)));
if (midtermWeight > 0) total = total.add(midterm.multiply(BigDecimal.valueOf(midtermWeight)));
if (finalWeight > 0) total = total.add(finalScore.multiply(BigDecimal.valueOf(finalWeight)));
return forTotal(total.divide(BigDecimal.valueOf(100), 2, RoundingMode.HALF_UP));
""")

    r.h2("4.3 主要功能模块实现")
    r.h3("4.3.1 用户登录与权限控制模块")
    r.p("登录接口 RenzhengFuwu.login 首先以不区分大小写的方式按用户名查找账号（用户名由 userRepository.findByUsername 使用 LOWER(username)=LOWER(?) 查询），确认账号为 ACTIVE 后，调用 MimaFuwu.matches 以 PBKDF2WithHmacSHA256 重算哈希并使用 MessageDigest.isEqual 做常量时间比较；验证通过后更新 last_login_at，记录 LOGIN 日志，再由 LingpaiFuwu 签发令牌。令牌正文采用 URL 安全的 Base64 编码，不包含敏感信息；签名使用独立的 app.token-secret，默认有效期 8 小时。")
    r.p("登录页顶部提供管理员、教务人员、授课教师、学生四个身份标签，切换时自动填入对应演示账号。前端 Pinia 的 useAuthStore 只把 token 与 UserProfile 保存在当前页面的 JavaScript 内存中（不在 localStorage 中持久化）；页面刷新或重新进入系统时会回到登录页，并通过 redirect 参数在重新登录后回到原页面。登录页表单校验通过后调用登录接口并跳转 redirect 参数或工作台。路由守卫在非公开页面检查 token 与 profile，通过 /api/auth/me 补全档案、按 meta.roles 判断角色，未登录时跳转登录页并保留回跳地址。http.ts 在收到 401 时清理会话并跳转到登录页；权限不足返回 403 时仅显示错误提示，不泄露敏感信息。管理员工作台如图4-1所示，页面根据当前角色展示统计数据、待审核教学班、质量速览与最近动态。")
    r.next_figure("管理员工作台", filename="02-管理员工作台.png", subdir="截图", width_cm=14.2)
    r.p("账号安全还体现在：新建学生/教师时自动生成对应账号并初始化为 Student@123 / Teacher@123；管理员新增管理账号或重置密码时由 MimaFuwu.generateTemporaryPassword 生成 12 位包含大小写字母与数字的随机密码，仅在弹窗中展示一次且不写入日志；用户修改密码必须验证原密码、新密码不少于 8 位且同时包含字母与数字，并且不能与原密码相同。")

    r.h3("4.3.2 教学班管理与排课冲突校验模块")
    r.p("教学班管理页支持按学期、状态与关键字筛选，显示课程、行政班、授课教师、上课安排、录入进度与操作入口。管理员和教务可以新建教学班；只有 DRAFT 状态且未录入任何成绩的教学班才允许调整授课教师/容量/时间地点或删除。创建教学班时，JiaoxuebanFuwu.create 依次完成：校验学期未结束、课程/教师/班级存在且启用；校验容量不小于该行政班在籍学生数；校验同一学期内的排课冲突；生成唯一编码（基础格式 TC-学期ID-课程ID-班级ID，冲突时追加序号）；插入教学班并为所有在籍学生生成 enrollments 与 grades 空记录。")
    r.p("排课冲突校验同时比较三类资源：授课教师在同一时间是否有其他教学任务、行政班是否已有课程、教室是否已被占用。教学周“1-16周”“1-8周”等通过正则提取起止周并判断区间是否有交集，避免仅按固定周次简化处理而漏判。课程权重信息在新建弹窗内直接提示，帮助教务在排课时就能确认该课程的总评构成。教学班管理页面如图4-2所示。")
    r.next_figure("教学班管理页面", filename="03-教学班管理.png", subdir="截图", width_cm=14.2)

    r.h3("4.3.3 成绩录入、审核与发布模块")
    r.p("成绩录入页依据教学班当前状态和当前登录角色呈现不同操作。教师进入本人 DRAFT 教学班时，表格显示每名学生的平时、期中、期末输入框（权重为 0 的分项不显示）、实时试算的总评与等级以及备注输入框；页头显示成绩构成、进度条、已录入人数与未录完人数。每次输入使“有未保存修改”标记出现；点击“保存草稿”时，前端将全部行组装为 {gradeId, usualScore, midtermScore, finalScore, remark} 数组提交。")
    r.p("后端 ChengjiFuwu.saveDraft 首先验证当前用户角色为 TEACHER、教学班属于本人且状态为 DRAFT；随后将数据库中的成绩行按 ID 建立映射，拒绝重复、不属于本教学班的 gradeId 或已经提交的学生成绩；对分项进行 0–100 和两位小数规范化，权重为 0 的分项强制置空，再调用 ChengjiJisuanqi.tryCalculate 计算结果。未录入完整的行允许保存，此时总评、绩点、等级置空；全部完整时写入计算结果。每位学生单独提交前会检查该生的全部计权分项是否完整（平时分、期中分（如设置）、期末分），完整后把该成绩行的 submitted_at 写入提交时间；已提交的学生在草稿阶段不能修改，其他学生仍可继续录入。教学班仍为 DRAFT，直到所有学生都完成提交后才自动变为 SUBMITTED。顶部的“提交已填完学生”按当前完整行批量提交，未完整的学生保持草稿。")
    r.p("教务人员进入 SUBMITTED 教学班后，可查看同一张成绩明细表，并选择“审核通过并发布”或“退回修改”。审核通过调用 markPublished 写入 published_at；退回必须填写审核意见，状态恢复 DRAFT 并清空每个学生的 submitted_at，使所有成绩重新变为可编辑、未提交；对已发布教学班可填写原因后撤回重审，系统同样恢复 DRAFT、清空逐人提交标记并暂停学生端展示。图4-3为教师端已录入一半成绩的草稿页面，图4-4为教务端审核待审核成绩的页面。")
    r.next_figure("教师成绩录入页面（草稿·部分已录入）", filename="08-教师成绩录入.png", subdir="截图", width_cm=14.2)
    r.next_figure("教务审核成绩页面（待审核）", filename="11-教务审核成绩.png", subdir="截图", width_cm=14.2)
    r.p("从工程实现看，成绩模块的核心约束是“状态守卫 + 数据范围 + 权重计算 + 审计”四件事。例如 saveDraft 入口的代码节选如下：")
    r.code("""
@Transactional
public GradeSheetView saveDraft(long id, SaveGradesRequest request) {
    RenzhengShangxiawen.LoginUser user = RenzhengShangxiawen.require();
    if (!"TEACHER".equals(user.role())) throw YewuYichang.forbidden("只有授课教师可以录入成绩");
    TeachingClassView tc = teachingService.requireVisible(id); // 教师只能访问本人教学班
    if (!"DRAFT".equals(tc.gradeStatus())) throw YewuYichang.conflict("当前教学班不在草稿状态，不能修改成绩");
    Map<Long, GradeRowView> rowMap = teachingRepository.listGradeRows(id).stream()
            .collect(Collectors.toMap(GradeRowView::id, Function.identity()));
    // 校验重复/跨班 gradeId，规范化三个分项，调用 ChengjiJisuanqi.tryCalculate，
    // 使用 updateGrade 写回总评、绩点、等级、备注、更新人与时间；异常时事务整体回滚。
}
""")

    r.h3("4.3.4 学生成绩单与学业分析模块")
    r.p("学生成绩单模块只从已发布（PUBLISHED）教学班的成绩中读取数据。ChengjiFuwu.buildTranscript 按学期分组，使用学分加权公式计算学期与累计 GPA、加权平均分、已获学分并统计不及格门数；每个学期返回课程代码、名称、性质、学分、分项、总评、绩点、等级和任课教师。前端成绩单页面使用档案风格的版式，支持浏览器打印；打印样式通过 @media print 隐藏侧栏、顶栏和操作按钮，使输出适合另存为 PDF。图4-5与图4-6分别展示了成绩分析页面和学业成绩单页面。")
    r.next_figure("成绩分析页面", filename="12-成绩分析.png", subdir="截图", width_cm=13.4)
    r.next_figure("学生学业成绩单页面", filename="15-学业成绩单.png", subdir="截图", width_cm=14.0)
    r.p("FenxiFuwu.overview 接收可选学期 ID，默认选择当前学期。其流程为：按角色确定数据范围（教师过滤 teacher_id 为本人编号的教学班，其他管理角色取全部）；读取已发布成绩事实表（teaching_classes.grade_status='PUBLISHED' 且 total_score 非空）；计算平均分、及格率、优秀率、五级分布；按教学班、行政班分组生成课程明细与班级排行；对所有学期生成趋势；按学生汇总不及格课程并给出预警名单与建议。返回结果通过类型化 record 序列化为 JSON，前端以自绘的横向分布条和 SVG 折线图展示，避免额外引入大型图表库。")
    r.p("对于未发布的课程，学生端接口 myGrades 与 transcript 都以状态过滤，因此无论前端如何请求都不会返回；对教师端，成绩分析同样只统计本人任教班级的已发布数据。图4-5中当前学期已发布教学班、成绩条数、平均分、及格率、分布与预警名单均来自种子数据的实时计算，页面同时展示多学期趋势折线，用于观察不同学期的平均分与及格率变化。")

    r.h2("4.4 响应式前端与交互实现")
    r.p("前端路由表按角色与页面职责组织：/login 公开；/dashboard 登录可见；/offerings 与 /review 面向 ADMIN、ACADEMIC；/my-classes 面向 TEACHER；/my-grades、/transcript、/schedule 面向 STUDENT；/base/:section 与 /system/** 面向 ADMIN；/analytics 面向 ADMIN、ACADEMIC、TEACHER。所有业务页面通过动态 import 懒加载，主包仅包含框架、Element Plus 样式与公共组件。")
    r.p("组件复用方面，PageHeader、StatusTag、StatCard、TrendChart 等公共组件统一页面标题、状态标签、统计卡片与趋势图表的视觉和交互；基础数据六个管理面板采用一致的筛选条 + 表格 + 分页 + 弹窗表单模式，并针对各自业务字段定制校验。AppShell 组件通过 v-if 与移动端媒体查询实现响应式侧栏：桌面端固定，窄屏隐藏并浮动为带遮罩的抽屉；路由切换时自动关闭菜单，并恢复 body 滚动。")
    r.p("响应式与可用性在真实浏览器中进行了验收：桌面视口 1440×1000 下各主要页面无控件重叠与横向溢出；移动视口 390×844 下学生工作台和成绩单的 documentElement.scrollWidth 均等于窗口宽度 390，没有页面级横向滚动。成绩表格在窄屏下保留横向滑动能力，避免因强行压缩列宽导致数字不可读。移动端实例如图4-7和图4-8所示。")
    r.next_figure("移动端学生工作台", filename="18-移动端学生工作台.png", subdir="截图", width_cm=7.4)
    r.next_figure("移动端侧栏导航", filename="19-移动端导航菜单.png", subdir="截图", width_cm=7.4)


def write_testing(r: ReportBuilder):
    r.start_chapter(5)
    r.h1("五 系统测试")
    r.p("测试的目标是验证三个层面：第一，成绩计算、权限控制和状态流转等业务规则是否正确；第二，完整种子数据下四类角色的实际页面与交互是否可用；第三，系统的响应性能、构建体积、响应式布局及部署配置是否满足课程设计要求。")

    r.h2("5.1 测试环境")
    r.p("测试分为后端自动化测试、数据库脚本验证、浏览器端到端验收和接口性能测量四部分，均在与开发相同的 Windows 11 / JDK 21 / Node 24 环境执行。后端自动化测试使用独立的 H2 内存库（profile=test），每次测试上下文启动时重新执行 schema.sql 与 data.sql，测试方法事务回滚，不会污染种子数据。数据库脚本验证使用隔离的 MySQL 8.0.46 实例（端口 33307，独立数据目录）导入数据库/建表语句.sql 与 测试数据.sql，并通过 SQL 聚合查询对照种子规模与状态数量。")
    r.p("测试数据规模复核结果：专业 4 个、行政班 12 个、学生 144 名、教师 18 名、课程 45 门、学期 3 个、账号 164 个、教学班 112 个、选课 1344 条、成绩 1344 条、初始日志 34 条。112 个教学班中已发布 82 个、待审核 12 个、草稿 18 个；当前学期 48 个教学班中，已发布 18 个、待审核 12 个、草稿 18 个。当前学期 18 个已发布教学班共 216 条完整成绩，平均分 79.20，及格率 96.30%，不及格 8 人次；全库有总评的成绩 1230 条，其中不及格 40 条，能够支撑学业预警场景。")
    r.p("自动化测试使用命令 mvn test（使用 JDK 21 与 Maven 3.9.16），共 13 个测试方法、0 失败、0 错误，耗时约 7.8 秒；浏览器验收使用 Playwright-core 驱动 Microsoft Edge 无头模式，桌面视口 1440×1000，移动视口 390×844。Compose 配置使用 Docker Compose v5.8.1 的 config --quiet 校验，无输出且退出码为 0。")

    r.h2("5.2 功能测试用例及结果")
    r.p("后端自动化测试由 ChengjiJisuanqiCeshi（5 个纯单元测试）和 GongzuoliuJichengCeshi（8 个 Spring 上下文集成测试）组成，覆盖加权计算、缺项与零权重、等级边界、参数校验、种子数据规模、登录校验、完整成绩生命周期、跨教师访问拒绝、学生可见性、GPA 与成绩单、教务/教师分析范围等。主要用例如表5-1所示。")
    r.table("后端自动化测试用例及结果", ["编号", "测试内容", "输入/操作要点", "预期结果", "结果"], [
        ["T01", "加权总评与舍入", "权重30/20/50，分项85.5/78/91.25", "总评86.88（四舍五入），等级良好", "通过"],
        ["T02", "草稿缺项处理", "权重30/20/50，缺少期中", "tryCalculate返回null；calculate抛出业务异常", "通过"],
        ["T03", "零权重分项忽略", "权重40/0/60，期中为空", "总评78.40，等级中等", "通过"],
        ["T04", "等级边界与非法输入", "59.99/60/80/90；100.01；权重和110", "边界映射正确；越界与错误权重被拒绝", "通过"],
        ["T05", "种子数据完整性", "查询各类记录数量、状态分布与关联总数", "4/12/144/18/45/112/1344 等与设计一致", "通过"],
        ["T06", "登录与密码校验", "T2005+正确密码、错误密码；PBKDF2校验", "正确登录并返回TEACHER档案；错误密码被拒绝", "通过"],
        ["T07", "成绩全生命周期", "教师保存→提交→教务退回→重提→通过→学生可见→撤回", "每步状态、审核意见、可见性与时间戳符合状态机", "通过"],
        ["T08", "未完整不能提交", "草稿仅6/12人完整时调用提交", "抛出业务异常，状态保持DRAFT", "通过"],
        ["T09", "跨教师访问与角色边界", "T2005访问其他教师教学班；学生调用分析", "返回FORBIDDEN（403）", "通过"],
        ["T10", "学生成绩与成绩单", "2025010101查询成绩单及成绩列表", "3个学期11门课程；仅已发布，待审核课程不出现", "通过"],
        ["T11", "教务与教师分析口径", "教务查询当前学期；教师查询T2005范围", "教务216条、均分79.20、及格率96.30%；教师仅12条", "通过"],
    ], widths=[1.2, 2.8, 4.2, 4.85, 1.1], font_size=8.8, center_cols={0, 4})
    r.p("浏览器端到端验收进一步验证了界面层与后端接口的协作。验收脚本逐页访问管理员、教务、教师、学生的全部主要页面，收集 console.error 与 pageerror；在真实页面中完成下列操作：新建并删除一个测试专业；教师打开草稿教学班，先对已填写完整的学生逐人点“提交”，再补录其他学生并逐人提交，确认已提交学生不能修改、未录完学生提交按钮不可用；全部学生提交后教学班自动变为待审核，教务审核通过并发布；另外验证登录页四个身份标签切换、刷新后回到登录页并重新登录、390×844 移动端布局。结果如表5-2所示。")
    r.table("浏览器端到端验收结果", ["验收场景", "操作/页面", "结果"], [
        ["管理员页面巡检", "工作台、教学班、成绩分析、专业/班级/学生/教师/课程/学期管理、用户管理、操作日志共10条路由", "全部正常渲染，标题与列表数据正确，无控制台错误"],
        ["管理员真实 CRUD", "新建专业 TST/课程设计测试专业 → 列表出现 → 删除 → 列表消失", "成功，列表刷新与确认弹窗正常"],
        ["教师草稿录入", "T2005登录 → 我的教学班 → 继续录入 → 草稿教学班#83（嵌入式系统设计实践，6/12人已录入）", "12行成绩表正常；未完整行的“提交”按钮不可用；补录后实时试算并保存"],
        ["教师逐人提交", "先提交已完整的学生，再补录其他学生后逐人提交；也可点“提交已填完学生”批量提交完整行", "单个学生提交后教学班仍为草稿，已提交行锁定；全部学生提交后自动变为待审核"],
        ["教务审核发布", "jwc登录 → 成绩审核 → 搜索并打开上述教学班 → 审核通过并发布", "状态变为已发布，页面出现发布时间与已发布提示"],
        ["教务成绩分析", "打开成绩分析，等待趋势图渲染", "分布条、SVG趋势图、课程明细表与学业预警均正常"],
        ["学生页面巡检", "工作台、我的成绩、成绩单、我的课表；成绩单学期/课程块完整", "页面正常；仅展示已发布3门当前学期成绩；成绩单包含3个学期"],
        ["移动端适配", "390×844、DPR=2触屏上下文：登录、学生工作台、打开导航抽屉、进入成绩单", "控制台无错误；dashboard/transcript 的 scrollWidth=innerWidth=390，无页面级横向溢出"],
    ], widths=[2.55, 6.2, 5.85], font_size=8.8)
    r.p("浏览器验收同时发现了两个与全页截图和代理相关的问题并已处理：本地静态预览代理最初将 Host 改写为后端端口且保留了 Origin，导致登录 POST 被 Spring CORS 拒绝（403）；修复代理实现与 Nginx 配置后，同源代理不再触发误判。另一个是界面视觉问题：管理员工作台右侧“2026-2027-1”印章区域因宽度与字号导致换行，经截图检查后调整宽度与字号并重新构建验证。")

    r.h2("5.3 性能与兼容性测试")
    r.p("在种子数据全量载入的本机开发环境中，对六个代表性接口各进行 1 次预热后连续请求 8 次，记录耗时并取中位数与最大值，结果如表5-3所示。测量对象为 Spring Boot 进程内处理时间与本地 HTTP 往返，不含浏览器渲染和网络传输；H2 内存数据库避免了磁盘 I/O，因此结果主要反映业务逻辑、SQL 集成与序列化开销，不能等同于生产 SLA。")
    r.table("核心接口响应时间实测（单位：ms）", ["接口", "最小值", "中位数", "最大值", "说明"], [
        ["POST /api/auth/login", "24.97", "26.43", "27.66", "PBKDF2 120000次迭代口令校验，安全成本占比高"],
        ["GET /api/dashboard", "10.18", "12.90", "25.91", "按角色聚合统计，含当前学期分析调用"],
        ["GET /api/teaching-classes?page=1&size=10", "2.45", "3.29", "9.77", "分页教学班联表查询"],
        ["GET /api/analytics/overview", "3.33", "4.12", "5.92", "216条当前学期成绩聚合及趋势"],
        ["GET /api/logs?page=1&size=15", "2.06", "2.85", "4.83", "日志分页与关键字过滤"],
        ["GET /api/teaching-classes/83/sheet", "1.45", "1.94", "2.62", "12名学生成绩明细读取"],
    ], widths=[5.6, 1.7, 1.7, 1.7, 3.95], font_size=9.0, center_cols={1, 2, 3})
    r.p("前端构建方面，vite build 在约 4.2 秒内完成 1698 个模块转换；主入口 JavaScript 为 1,067.73KB（gzip 352.98KB），主样式 379.49KB（gzip 52.82KB），路由级业务页面 chunk 多在 3.5～48KB（未压缩）。Element Plus 与常用工具函数集中在主包，业务页面按需懒加载，适合校内网络与普通云服务器部署。")
    r.p("兼容性方面，在 Chromium 内核的 Microsoft Edge 上完成了 1440×1000 与 390×844 两种视口验收；CSS 仅使用常规 Flex/Grid、媒体查询与 CSS 变量，不依赖实验性 API。响应式验证表明桌面端各行、分页器、筛选条均未溢出，移动端页面级宽度与视口一致；成绩单等宽表在窄屏下保留容器内横向滚动，保证信息完整可读。Docker Compose 配置通过 v5.8.1 config --quiet 校验，服务依赖与健康检查表达式可解析。")


def write_deployment(r: ReportBuilder):
    r.start_chapter(6)
    r.h1("六 部署与运行说明")
    r.p("项目同时支持 Docker Compose 一键部署和本地开发运行。推荐在有 Docker 引擎的 Linux/Windows 机器上使用 Compose：它会同时启动 MySQL 8.4、Spring Boot 后端与 Nginx 前端，并自动完成建表与测试数据初始化。")

    r.h2("6.1 部署步骤")
    r.p("**方式一：Docker Compose（推荐）。**在项目根目录按以下步骤执行：")
    r.code("""
# 1. 准备环境变量（Windows 可用 Copy-Item，Linux/macOS 使用 cp）
Copy-Item .env.example .env
#    编辑 .env：至少修改 MYSQL_PASSWORD、MYSQL_ROOT_PASSWORD、APP_TOKEN_SECRET

# 2. 构建镜像并在后台启动 mysql、backend、frontend 三个服务
docker compose up -d --build

# 3. 查看容器与健康状态；当三个服务均为 healthy/running 后访问
docker compose ps
docker compose logs -f backend

# 4. 浏览器访问 http://localhost:8080 （若修改了 WEB_PORT 则使用对应端口）
#    前端 Nginx 将 /api 反向代理到后端容器；健康检查地址：/api/health

# 5. 需要重置演示数据时（会删除 MySQL 数据卷，谨慎操作）
docker compose down -v
docker compose up -d --build
""")
    r.p("Compose 中 mysql 服务使用 mysql:8.4 镜像，挂载 mysql_data 命名卷与数据库/建表语句.sql、数据库/测试数据.sql 到 /docker-entrypoint-initdb.d/；MySQL 官方入口脚本只在数据卷首次创建时执行初始化 SQL，因此重复 up 不会重复导入或覆盖已有数据。mysql 健康检查使用 mysqladmin ping，backend 通过 depends_on 的 service_healthy 条件等待 MySQL 就绪；backend 使用 SPRING_PROFILES_ACTIVE=mysql 与 DB_URL/DB_USERNAME/DB_PASSWORD 环境变量连接数据库；frontend 在 backend 健康后启动，并把 /api 请求代理给后端。三个容器均设置了 restart: unless-stopped 与健康检查，数据卷名为 zhixing-mysql-data。")
    r.p("后端 Dockerfile 采用多阶段构建：第一阶段基于 maven:3.9-eclipse-temurin-21，复制 pom.xml 与 src 后执行 mvn -B -q -DskipTests package；第二阶段基于 eclipse-temurin:21-jre-alpine，创建非 root 用户 spring，仅复制可执行 JAR，并以 sh -c exec java 方式启动。前端 Dockerfile 同样采用两阶段：node:22-alpine 中执行 npm ci 与 npm run build，运行阶段使用 nginx:1.27-alpine，复制 nginx.conf 与 dist 产物。Nginx 配置对 /api/ 设置反向代理，对 /assets/ 使用长缓存，对 SPA 路由使用 try_files $uri $uri/ /index.html 回退，并开启 gzip 与 /healthz 健康端点。")
    r.p("**方式二：本地开发。**后端默认使用 H2，无需安装 MySQL：在 后端/ 目录执行 mvn spring-boot:run（要求 JDK 21、Maven 3.9+），启动于 8080；在 前端/ 目录执行 npm install 与 npm run dev，浏览器访问 http://localhost:5173。也可以先在 前端/ 中执行 npm run build，再执行 npm run preview，在 http://localhost:4173 预览生产构建（Vite 的 /api 代理指向 VITE_API_TARGET，默认 http://127.0.0.1:8080）。如需本地使用 MySQL，可先创建数据库 zhixing_grade，依次执行数据库/建表语句.sql 与 测试数据.sql，再设置 SPRING_PROFILES_ACTIVE=mysql、DB_URL、DB_USERNAME、DB_PASSWORD 启动后端。")
    r.p("**验证边界与 CI 说明。**当前编写环境为非管理员 Windows 会话，没有可用的 Docker 引擎，也无法启用 WSL2/Hyper-V，因此本报告不声称在本机实际启动过 Compose 容器；已完成的验证包括：Docker Compose v5.8.1 对 docker-compose.yml 执行 config --quiet 通过、解析出 mysql/backend/frontend 三个服务与对应镜像；后端在等效 H2 配置下通过 13 个测试与真实浏览器验收；MySQL 8.0.46 实例成功导入同版本 SQL。该 GitHub Actions 工作流已于 2026-12-30 实际运行成功（运行编号 52657079276）：在 GitHub 托管的 Ubuntu 运行器上使用真实 Docker 构建并启动 MySQL 8.4、后端、前端三个服务，等待服务健康并验证关键 HTTP 接口，全部通过。本机 Windows 上 Docker Desktop 4.103.0 已安装，但缺少 WSL2，尚未在本机启动 Docker 引擎；容器部署验证以 GitHub Actions 的真实 Docker 运行结果为准。")

    r.h2("6.2 系统运行环境要求与访问方式")
    r.p("系统运行环境要求如表6-1所示。生产部署建议服务器至少 2 核 CPU、4GB 内存、10GB 可用磁盘，并为 MySQL 数据卷预留持久存储。")
    r.table("运行环境要求", ["运行方式", "环境要求", "启动与访问"], [
        ["Docker Compose（推荐）", "Docker Engine 24+ 或 Docker Desktop，Docker Compose v2+；首次构建需要访问 Docker 镜像仓库和 Maven/npm 仓库；默认占用宿主机 8080 端口", "docker compose up -d --build；浏览器访问 http://localhost:8080；/api/health 检查后端"],
        ["本地开发（H2）", "JDK 21；Maven 3.9+；Node.js 20.19+/22+ 与 npm；默认无需数据库", "后端 mvn spring-boot:run；前端 npm install && npm run dev；访问 http://localhost:5173"],
        ["本地预览 / 手工 MySQL", "在上述环境基础上安装 MySQL 8.0+；可选 Nginx 或 npm run preview", "执行数据库脚本后使用 SPRING_PROFILES_ACTIVE=mysql 启动；访问 4173 或其他部署地址"],
        ["浏览器", "Microsoft Edge / Google Chrome / Firefox / Safari 的现代版本；移动端使用 390px 左右视口", "桌面 1440×1000 与移动 390×844 已验收；无需安装额外字体或插件"],
    ], widths=[2.9, 6.8, 4.9], font_size=8.9)
    r.p("系统账号与访问入口如表6-2所示。除登录与健康检查外，所有接口都要求 Bearer 令牌；令牌过期为 8 小时，可通过环境变量 APP_TOKEN_TTL_HOURS 调整。演示账号的密码仅用于课程设计演示，正式使用前应在“修改密码”中更换，并在 .env 中设置独立的数据库密码与随机令牌密钥。")
    r.table("演示账号与访问入口", ["角色", "账号 / 密码", "可体验的主要入口"], [
        ["系统管理员", "admin / Admin@123", "工作台、教学班管理、成绩分析、专业/班级/学生/教师/课程/学期管理、用户管理、操作日志"],
        ["教务人员", "jwc / Jwc@123", "工作台、教学班管理、成绩审核（通过/退回/撤回重审）、成绩分析"],
        ["授课教师", "T2005 / Teacher@123", "工作台、我的教学班、成绩录入（草稿 6/12 人：嵌入式系统设计实践）、逐人提交、本人成绩分析"],
        ["学生", "2025010101 / Student@123", "工作台、我的成绩、学业成绩单（可打印/保存 PDF）、我的课表"],
        ["健康检查", "GET /api/health（无需登录）", "返回 status、service、time、javaVersion 等运行状态信息"],
    ], widths=[2.2, 4.2, 8.25], font_size=9.2)
    r.p("常见运维操作：查看日志使用 docker compose logs -f backend 或 docker compose logs -f frontend；重启单个服务使用 docker compose restart backend；容器内 MySQL 数据保存在命名卷 zhixing-mysql-data，删除容器不会丢失数据；若只需重建镜像而不改数据库，执行 docker compose build --no-cache backend frontend && docker compose up -d。若 8080 端口已被占用，在 .env 中设置 WEB_PORT=18080 等可用端口后重新 up。")


def write_conclusion(r: ReportBuilder):
    r.start_chapter(7)
    r.h1("七 总结与展望")
    r.h2("7.1 项目总结")
    r.p("本项目完成了大学成绩管理系统的需求分析、系统设计、编码实现、测试验证与部署配置。系统使用 Spring Boot 4.2.1 + Vue 3.5 + H2/MySQL 8.4，实现四类角色、十一个业务实体、完整成绩流转闭环和 49 个 REST 接口；数据层构建了 4 个专业、12 个班级、144 名学生、18 名教师、45 门课程、112 个教学班、1344 条选课及成绩记录的全量测试数据，覆盖多专业、多班级、多课程、多状态的教学场景。")
    r.p("在功能上，系统不仅实现了基础的录入与查询，还把“谁在什么状态下可以改什么”落实到服务端：教师只能在 DRAFT 状态修改本人教学班中尚未提交的学生成绩，学生填写完整后可逐人提交并锁定该生；全部学生提交后教学班进入待审核，教务审核通过后才面向学生发布，退回与撤回必须填写原因并全程留痕；学生成绩单按学分加权计算 GPA、平均分与已获学分；成绩分析提供五级分布、多学期趋势、课程/班级排行和学业预警。在工程上，项目形成了统一响应与异常处理、认证拦截、数据域校验、审计日志、显式 SQL Repository、JWT 式自签令牌、PBKDF2 密码哈希、种子数据生成脚本、自动化测试与浏览器验收脚本等可复用实践。")
    r.p("通过本次课程设计，我进一步理解了“需求—设计—实现—测试—部署”之间的内在联系：一个看似简单的成绩页面背后，需要由状态机、事务、权限、数据完整性与交互反馈共同支撑；同时，AI 编码助手可以显著加快代码编写、测试脚本与文档整理的速度，但最终的判断、核验与表达必须由开发者自己完成。本项目中使用 AI 的情况及开发过程记录完整附于附录4。")
    r.h2("7.2 遇到的问题及解决方法")
    r.bullets([
        "**Spring Boot 4 / Jackson 3 配置差异。**首次启动时在 application.yml 中沿用了 Jackson 2 的 spring.jackson.serialization.write-dates-as-timestamps 配置，Spring Boot 4 使用 Jackson 3 后该枚举项不存在，应用启动失败。排查启动日志后移除该配置，改由默认 ISO-8601 时间序列化输出，问题解决并重新打包验证。",
        "**种子数据中历史学期成绩未发布。**第一次生成数据后测试学生成绩单时，发现当前学期正常而历史学期只有草稿状态；定位到生成脚本在 sem_id 为 1、2 时未设置 PUBLISHED，导致 64 个历史教学班被误标为 DRAFT。修复脚本将历史学期统一设为已发布，并增加演示教师草稿只录一半、待审核、已发布三种状态的定向场景，重新生成并核对全部计数为 82/12/18，后端与数据库测试再次通过。",
        "**H2 自增序列与显式主键冲突。**种子数据插入显式主键后，H2 的 AUTO_INCREMENT 序列不会自动推进到最大主键之后，新增专业/教学班可能主键冲突。生成脚本对 H2 资源版本在末尾追加 ALTER TABLE ... ALTER COLUMN id RESTART WITH max+1，MySQL 版本保持原生自增；同时将演示数据数更新到最大 ID 之后，使集成测试中插入与回滚稳定。",
        "**本地预览代理的同源 CORS 误判。**通过本地静态代理访问后端时，登录 POST 返回 403。排查发现代理改写 Host 后浏览器仍发送 Origin，Spring 将同源请求误判为跨域。修复代理移除 Origin 头，并在 Nginx 配置中保留 Host、清除 Origin；将 4173 加入本地 CORS 白名单后，浏览器登录与全部 E2E 流程恢复正常。",
        "**界面与 PPT 风格调整。**初版界面使用墨绿、暖纸白、赭金和衬线大标题，装饰性较强。2026-12-23 将界面整体改为蓝白后台管理风格，去掉英文小标题、宣传语和大幅装饰，重做架构图、状态图、E-R 图、20 张截图以及 15 页答辩 PPT；随后重新执行类型检查、生产构建和浏览器验收，控制台错误为 0。",
        "**容器部署验证。**本机 Windows 缺少 WSL2，Docker Desktop 4.103.0 虽已安装但引擎无法启动，因此本机未实际运行容器。项目推送到 GitHub 后，GitHub Actions 在 Ubuntu 运行器上用真实 Docker 执行 Compose 构建与冒烟：MySQL、后端、前端三个服务全部启动，服务健康检查和关键 HTTP 接口验证均成功（运行编号 52657079276）。报告区分本机限制与 CI 实际结果，不虚构本机操作。",
    ])
    r.h2("7.3 系统不足与改进方向")
    r.p("受课程设计周期与运行环境限制，系统仍有以下不足与可改进方向：")
    r.bullets([
        "**统一身份认证与细粒度权限。**当前使用自建账号密码与 HMAC 令牌，尚未接入学校统一身份认证（CAS/OAuth2/LDAP）；后续可接入 SSO，并增加按学院/专业的数据范围授权、令牌黑名单与刷新机制。",
        "**成绩业务功能扩展。**尚未实现成绩录入 Excel 导入导出、批量打印、缓考/缺考标记、重修替换、成绩复核申请与教师申诉答复等高级教务场景；后续可在现有状态机上扩展“复核中”状态与消息通知。",
        "**并发与性能。**目前状态校验依赖事务内读取后再更新，未使用乐观锁版本号；在高并发修改同一教学班时存在竞态窗口。数据量增大后，列表筛选与统计应由内存过滤迁移到 SQL 聚合/分页，并增加 Redis 缓存与异步导出。",
        "**实际容器运行验证。**GitHub Actions 的 Docker Compose 构建与冒烟已真实通过，完成了镜像构建、三个服务启动、健康等待和关键 HTTP 接口验证。本机 Windows 因未启用 WSL2，Docker Desktop 引擎尚未启动，后续在本机安装 WSL2 并重启后可执行 docker compose up -d --build 进行现场演示。",
        "**可访问性与国际化。**当前视觉对比较为克制，但尚未系统进行 WCAG 无障碍审核、键盘焦点顺序测试与 ARIA 标签补全；后续可增强读屏支持、明暗主题与多语言界面。",
        "**测试覆盖深度。**现有测试侧重服务层与关键页面主流程，尚未覆盖所有基础数据校验分支、并发边界、浏览器兼容矩阵和异常网络恢复；可继续补充测试用例与自动化回归流水线。",
    ])


def write_references(r: ReportBuilder):
    r.start_chapter(8)
    r.h1("参考文献")
    refs = [
        "[1] Spring. Spring Boot Reference Documentation 4.2.x[EB/OL]. https://docs.spring.io/spring-boot/.",
        "[2] Spring. Spring Framework Reference Documentation 7.1.x[EB/OL]. https://docs.spring.io/spring-framework/reference/.",
        "[3] Vue.js. Vue 3 Documentation[EB/OL]. https://vuejs.org/guide/introduction.html.",
        "[4] Pinia. Pinia Documentation[EB/OL]. https://pinia.vuejs.org/.",
        "[5] Element Plus. Element Plus 组件库文档[EB/OL]. https://element-plus.org/zh-CN/.",
        "[6] Oracle. MySQL 8.4 Reference Manual[EB/OL]. https://dev.mysql.com/doc/refman/8.4/en/.",
        "[7] OWASP Foundation. Password Storage Cheat Sheet[EB/OL]. https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html.",
        "[8] Docker. Docker Compose Documentation[EB/OL]. https://docs.docker.com/compose/.",
        "[9] Microsoft. Playwright Documentation[EB/OL]. https://playwright.dev/docs/intro.",
        "[10] 王珊, 萨师煊. 数据库系统概论（第5版）[M]. 北京: 高等教育出版社, 2014.",
        "[11] 张海藩, 牟永敏. 软件工程导论（第6版）[M]. 北京: 清华大学出版社, 2013.",
        "[12] 中华人民共和国国家质量监督检验检疫总局, 中国国家标准化管理委员会. 信息与文献 参考文献著录规则: GB/T 7714—2015[S]. 北京: 中国标准出版社, 2015.",
    ]
    for ref in refs:
        r.p(ref, indent=False, align=WD_ALIGN_PARAGRAPH.LEFT)


def write_appendices(r: ReportBuilder):
    r.start_chapter(9)
    r.h1("附录")
    r.h2("附录1：主要源代码目录结构")
    r.p("项目最终只保留一个中文命名的根文件夹，主要目录与文件如下（省略 Maven、npm 依赖与构建产物）：", indent=True)
    r.code("""
大学成绩管理系统/
├─ 后端/
│  ├─ pom.xml、Dockerfile、.dockerignore
│  └─ src/main/java/com/zhixing/grade/
│     ├─ common/       TongyiFanhui、FenyeJieguo、YewuYichang、QuanjuYichangChuli、
│     │                RenzhengShangxiawen、XuyaoJuese、ChengjiJisuanqi
│     ├─ config/       RenzhengLanjieqi、WangyePeizhi
│     ├─ controller/   Auth、Dashboard、BaseData、TeachingClass、StudentGrade、
│     │                Analytics、User、Log、Health
│     ├─ model/        ShujuMoxing.java（领域行 record、请求 DTO、视图 DTO）
│     ├─ repo/         ShujukuHang、YonghuCangku、JiaowuCangku、
│     │                JiaoxueCangku、RizhiCangku
│     └─ service/      RenzhengFuwu、MimaFuwu、LingpaiFuwu、YonghuFuwu、
│                      JichuShujuFuwu、JiaoxuebanFuwu、ChengjiFuwu、
│                      FenxiFuwu、GongzuotaiFuwu、ShenjiFuwu
│  └─ src/main/resources/  application.yml、application-mysql.yml、application-test.yml、
│                          db/schema.sql、db/data.sql
├─ 前端/
│  ├─ package.json、package-lock.json、vite.config.ts、tsconfig.json
│  ├─ Dockerfile、nginx.conf、.dockerignore、index.html
│  └─ src/
│     ├─ api/http.ts、stores/auth.ts、router/index.ts、styles/main.css
│     ├─ layout/AppShell.vue
│     ├─ components/ PageHeader、StatusTag、StatCard、TrendChart
│     ├─ views/ Login、Dashboard、TeachingClasses、TeacherClasses、GradeSheet、
│     │          Analytics、MyGrades、Transcript、Schedule、BaseData、NotFound
│     │          base/ 六个基础数据管理面板；system/ UsersView、LogsView
│     └─ utils/ constants.ts、format.ts、session.ts
├─ 数据库/             建表语句.sql、测试数据.sql
├─ 脚本/               生成测试数据.py、数据概览.json
├─ 文档/               设计报告、答辩PPT、答辩讲稿、AI使用说明与开发过程记录、
│                      图表/（3张自绘示意图）、截图/（20张真实运行截图）
├─ 提交材料/           源代码与SQL.zip、报告Word、AI记录Markdown、答辩PPT
├─ docker-compose.yml、.env.example、.gitignore、README.md
└─ .github/workflows/ci.yml（后端/前端/Docker Compose 自动化验证）
""", size=8.0)
    r.small_note("注：为便于在 Windows 与 Docker 中引用，Java 包名、Vue 源码目录和 Dockerfile 等遵循行业通行命名；面向使用者的顶层目录与交付文件使用中文名称。")

    r.h2("附录2：数据库建表SQL脚本（节选）")
    r.p("以下节选数据库/建表语句.sql 中的前三个核心基础表（专业、行政班、学生），完整 11 张表及索引、检查约束见项目数据库目录中的脚本文件。MySQL 版本可直接导入 MySQL 8.0+；后端 H2 使用同结构的 db/schema.sql 与同步序列后的 db/data.sql。", indent=True)
    ddl = (ROOT / "数据库" / "建表语句.sql").read_text(encoding="utf-8")
    start = ddl.index("CREATE TABLE majors")
    end = ddl.index("CREATE TABLE teachers")
    r.code(ddl[start:end].strip(), size=7.25)

    r.h2("附录3：系统运行截图")
    r.p("以下截图为本系统在 Microsoft Edge 中实际运行后的界面（1440×1000 桌面视口；移动端为 390×844 CSS 像素，DPR=2）。正文已展示登录、工作台、教学班管理、成绩录入、教务审核、成绩分析、成绩单与移动端等关键页面，本附录补充其余主要界面。", indent=True)
    shots = [
        ("13-学生工作台.png", "图附3-1　学生工作台（个人学业首页）", 13.8),
        ("14-我的成绩.png", "图附3-2　我的成绩（当前学期已发布课程）", 13.8),
        ("16-我的课表.png", "图附3-3　我的课表（周课表网格）", 13.8),
        ("07-我的教学班.png", "图附3-4　教师“我的教学班”卡片视图", 13.8),
        ("04-学生档案管理.png", "图附3-5　管理员学生档案管理", 13.8),
        ("05-操作日志.png", "图附3-6　操作日志（关键动作留痕）", 13.8),
        ("10-成绩审核列表.png", "图附3-7　教务成绩审核列表", 13.8),
        ("20-移动端成绩单.png", "图附3-8　移动端成绩单（390×844）", 8.0),
    ]
    for filename, caption, width in shots:
        r.image(filename, caption, width_cm=width, subdir="截图")

    r.h2("附录4：AI 使用说明与开发过程记录")
    r.p("**一、AI 使用说明。**本项目在开发与文档整理过程中使用了 DeepSeek 公司提供的 deepseek-flash 模型，通过 DeepSeek Harness 桌面端编码代理进行开发辅助，使用时间为 2026 年 12 月 21 日至 12 月 30 日。AI 未接入系统运行时，也不是系统功能的一部分；它只作为开发辅助工具。没有使用 AI 图像生成服务，系统中的截图均来自真实运行页面；总体架构图、成绩流转状态图和 E-R 图由程序按项目设计绘制。本附录只记录 AI 的开发工作过程，不整理问答对话。")
    r.p("**二、AI 参与的工作。**AI 参与了需求与数据模型梳理、Spring Boot 后端和 Vue 3 前端编码、SQL 与测试数据生成、JUnit 测试与 Playwright 浏览器验收脚本、Docker 与 GitHub Actions 配置、README、设计报告、答辩 PPT 和讲稿的初稿编写。AI 生成的代码、数据和文档均在本地经过编译、测试、数据库导入、浏览器运行或页面渲染检查后才进入最终成果。")

    r.p("**三、开发过程记录。**")
    r.p("（1）读题与环境准备。AI 读取《Java Web课程设计报告模板》，结合题目要求选择“大学成绩管理系统”。检查本机环境后安装并使用 JDK 21、Maven 3.9 与 Node.js 运行/构建环境；项目最终统一整理到中文目录“大学成绩管理系统”中。")
    r.p("（2）需求与数据设计。确定管理员、教务人员、授课教师、学生四类角色：管理员负责基础数据、账号与日志，教务负责教学班、排课与成绩审核，教师负责本人教学班成绩录入与提交，学生查看本人已发布成绩与课表。设计 11 张业务表和 49 个接口，确定教学班成绩状态为 DRAFT、SUBMITTED、PUBLISHED，并准备覆盖多专业、多班级、多课程、多状态的测试数据。")
    r.p("（3）后端实现与修正。使用 Spring Boot 4.2.1、Java 21 和 Spring JDBC JdbcClient 实现认证、角色拦截、数据范围校验、教学班排课冲突检查、成绩计算、成绩流转、成绩单、GPA、成绩分析与操作日志。实现后运行 13 个 JUnit 测试；第一次测试发现历史学期教学班被误生成为草稿，导致学生成绩单只显示当前学期，AI 修改种子生成脚本并重新生成后，112 个教学班状态变为已发布 82 个、待审核 12 个、草稿 18 个，13 个测试全部通过。")
    r.p("（4）前端实现与验收问题。使用 Vue 3、TypeScript、Pinia、Vue Router、Element Plus 实现四角色页面并做浏览器验收。第一次用本地预览代理登录时，代理转发了浏览器 Origin，后端返回 CORS 403；AI 修改代理清除 Origin、保留 Host，并将 4173 加入本地开发允许来源，登录恢复正常。随后用 Playwright-core + Microsoft Edge 完成四类角色和移动端验收。")
    r.p("（5）界面风格调整。2026-12-23 将前端由墨绿、赭金、衬线标题和大幅装饰的样式改为更常见的蓝白后台管理界面：深蓝侧栏、蓝色主按钮、浅灰背景、白色卡片与表格，统一使用微软雅黑。登录页、四类工作台重新排版，并同步调整状态标签、图表颜色、成绩单和成绩录入页。随后重新生成 20 张真实运行截图，重新执行类型检查、生产构建与四角色浏览器验收，控制台错误为 0。")
    r.p("（6）数据库与部署验证。MySQL 8.0.46 临时实例实际导入建表语句和测试数据成功，并核对表数量和成绩统计；H2 在开发/测试时自动执行同结构 SQL。编写多阶段 Dockerfile、Nginx 配置、docker-compose.yml、.env.example 与 GitHub Actions 工作流。当前 Windows 环境没有 Docker 引擎且不能启用 WSL2/Hyper-V，故 AI 只完成 Compose v5.8.1 的 config --quiet 解析、MySQL 脚本实际导入、等效 H2 环境验收和 CI 配置，没有把未实际执行的容器运行写成通过，报告中均如实说明。")
    r.p("（7）文档与交付。AI 使用 python-docx 生成设计报告并回填目录页码，使用 python-pptx 重新生成答辩 PPT（含每页演讲者备注）；渲染检查 Word/PDF 和 PPT 的图片、表格与文字是否被裁切或溢出。同步更新 README、测试记录、答辩讲稿和源代码 SQL 压缩包，并在本地 Git 仓库提交。")
    r.p("（8）后续功能调整（2026-12-29 至 12-30）。按反馈把前端主色由蓝色调整为橙色强调色；教师成绩录入改成逐人提交：平时分、考试分等全部计权分项完整即可提交，不必等所有学生，后端在 grades 表增加 submitted_at 字段，提交后只锁定该生，其他学生仍可编辑，全部学生提交后教学班才进入待审核，退回或撤回时清空逐人提交标记；登录页顶部增加管理员、教务人员、授课教师、学生四个身份标签，切换时自动填入账号，登录状态改为只保存在页面内存中，刷新或重新进入都要重新登录。随后把 Java 类名、包目录和前端源码文件名改为拼音，并重新执行后端 13 个测试、前端类型检查与构建、浏览器验收。")

    r.p("**四、开发中遇到的问题与处理。**")
    r.bullets([
        "**历史学期成绩被误标为草稿。**测试学生成绩单时发现历史学期只能显示部分课程；定位为种子脚本的状态设置错误，修改为已发布后重新生成数据并做回归验证。",
        "**预览代理 CORS 403。**本地代理转发 Origin 导致登录请求被拒绝；改为移除 Origin、保留 Host，并调整本地开发允许来源后恢复正常。",
        "**页面与报告细节。**管理员工作台学期编号换行，调整宽度、字号和 nowrap；报告复核时发现 teacher_id 被误写为 teaching_id 并改正；统一了前端的英文说明、中文标题和新的蓝色样式。",
        "**Docker 验证边界。**本机 Windows 缺少 WSL2，Docker Desktop 尚未启动引擎；GitHub Actions 已在真实 Docker 环境完成 MySQL、后端、前端的 Compose 构建、启动和 HTTP 冒烟验证。",
    ])
    r.p("**五、核验与结果。**后端 13 个测试全部通过；MySQL 8.0.46 导入建表和测试数据成功；前端 vue-tsc --noEmit 无错误、vite build 成功；2026-12-23 用 Edge 重新完成管理员 10 条路由巡检与专业新建/删除、教师补录 12 个空成绩项并保存提交、教务搜索并审核通过发布、学生成绩单查看和移动端 390×844 检查，console error 为 0，移动端页面 scrollWidth 与窗口宽度均为 390。")
    r.p("**六、人工核验与责任。**开发者负责确认课程与模板要求、核对封面个人信息（姓名、学号、班级、指导教师）、审阅业务规则与源码、确认测试数据和截图一致，并在答辩中解释系统设计与实现。AI 生成内容经本地核验后使用，AI 不替代学术判断；详细 Markdown 版本为 文档/AI使用说明与开发过程记录.md，随提交材料一并提供。")

def build():
    doc = configure_document()
    build_cover(doc)
    build_toc(doc)
    body_section = doc.add_section(WD_SECTION.NEW_PAGE)
    add_page_field_footer(body_section)
    r = ReportBuilder(doc)
    r._at_start = True
    write_intro(r)
    write_requirements(r)
    write_design(r)
    write_implementation(r)
    write_testing(r)
    write_deployment(r)
    write_conclusion(r)
    write_references(r)
    write_appendices(r)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"saved {OUT} ({OUT.stat().st_size / 1024:.0f} KiB)")
    print("figures", r.figure_no, "tables", r.table_no, "toc entries", len(TOC_ENTRIES))


if __name__ == "__main__":
    build()
