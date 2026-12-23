#!/usr/bin/env python3
"""将源代码、SQL、部署配置和 AI 说明打包为 <2MB 的“源代码与SQL.zip”。

不包含：target、node_modules、dist、.git、开发工具、图片/截图、Word/PPT 与报告缓存。
"""

from __future__ import annotations

import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "提交材料" / "源代码与SQL.zip"
TOP = "大学成绩管理系统"

ROOTS = [
    "README.md", ".gitignore", ".env.example", "docker-compose.yml",
    ".github/workflows/ci.yml",
    "数据库/建表语句.sql", "数据库/测试数据.sql",
    "脚本/生成测试数据.py", "脚本/数据概览.json",
    "文档/AI使用说明与开发过程记录.md", "文档/答辩讲稿与常见问答.md", "文档/测试与验收记录.md",
]

DIRS = [
    ("后端", ["pom.xml", "Dockerfile", ".dockerignore"], ["src/main/java", "src/main/resources", "src/test/java"]),
    ("前端", ["package.json", "package-lock.json", "tsconfig.json", "vite.config.ts", "index.html",
              "Dockerfile", "nginx.conf", ".dockerignore"], ["src"]),
]


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    files: list[Path] = []
    for rel in ROOTS:
        p = ROOT / rel
        if not p.is_file():
            raise FileNotFoundError(p)
        files.append(p)
    for folder, plain_files, dirs in DIRS:
        base = ROOT / folder
        for name in plain_files:
            p = base / name
            if not p.is_file():
                raise FileNotFoundError(p)
            files.append(p)
        for rel_dir in dirs:
            p = base / rel_dir
            if not p.exists():
                raise FileNotFoundError(p)
            files.extend(x for x in p.rglob("*") if x.is_file()
                         and not any(part in {"target", "node_modules", "dist", ".git", "__pycache__"} for part in x.parts))
    for p in files:
        if any(part in {"target", "node_modules", "dist", ".git", "__pycache__"} for part in p.relative_to(ROOT).parts):
            raise RuntimeError(f"不应打包构建产物: {p}")
    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for p in sorted(set(files)):
            zf.write(p, f"{TOP}/{p.relative_to(ROOT).as_posix()}")
    size = OUT.stat().st_size
    print(f"{OUT} — {size:,} bytes ({size / 1024:.1f} KiB), files={len(set(files))}")
    if size >= 2_000_000:
        raise SystemExit("压缩包超过 2,000,000 字节，需要继续裁剪")
    with zipfile.ZipFile(OUT) as zf:
        bad = [n for n in zf.namelist() if any(x in n.split("/") for x in ("target", "node_modules", "dist", ".git", "__pycache__"))]
        print("含禁用目录条目：", bad)
        print("顶层条目示例：", zf.namelist()[:8])


if __name__ == "__main__":
    main()
