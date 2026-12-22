#!/usr/bin/env python3
"""从 LibreOffice 导出的 PDF 中定位各标题所在正文页，并回填 目录页码.json。

用法：python 回填目录页码.py <报告PDF路径>
正文页码从“一 引言”所在的 PDF 物理页起重新计为第 1 页，与 Word 正文节起始页码一致。
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

from pypdf import PdfReader

DOCS = Path(__file__).resolve().parent


def load_entries():
    spec = importlib.util.spec_from_file_location("report_gen", DOCS / "生成设计报告.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.TOC_ENTRIES


def norm(text: str) -> str:
    return re.sub(r"\s+", "", text or "")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("请提供报告 PDF 路径")
    reader = PdfReader(sys.argv[1])
    pages = [norm(page.extract_text() or "") for page in reader.pages]
    body_start = None
    for i, text in enumerate(pages):
        if "随着高校招生规模扩大" in text and "1.1项目介绍" in text:
            body_start = i
            break
    if body_start is None:
        raise SystemExit("无法定位正文起始页")
    print(f"PDF 总页数 {len(pages)}，正文起始物理页 {body_start + 1}")
    entries = load_entries()
    mapping: dict[str, int] = {}
    missing: list[str] = []
    cursor = body_start
    for level, title in entries:
        target = norm(title)
        found = None
        for i in range(cursor, len(pages)):
            if target in pages[i]:
                found = i
                break
        if found is None:
            missing.append(title)
            continue
        cursor = found
        mapping[title] = found - body_start + 1
    if missing:
        print("未找到标题：", missing)
    out = DOCS / "目录页码.json"
    out.write_text(json.dumps(mapping, ensure_ascii=False, indent=2), encoding="utf-8")
    for level, title in entries:
        print(f"{'  ' * (level - 1)}{title} .... {mapping.get(title, '??')}")
    print("已写入", out, "条目数", len(mapping))


if __name__ == "__main__":
    main()
