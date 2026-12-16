# -*- coding: utf-8 -*-
"""生成便携 zip 与源码 zip。

用法：py -3.14 scripts\\make_archives.py
产物（输出到 dist/）：
  CopilotL10n-v<ver>-portable.zip   绿色 onedir 整目录
  CopilotL10n-source-v<ver>.zip     仓库源码，排除构建/临时产物
"""
from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"

# 源码包排除：目录名、文件后缀、相对前缀
SRC_EXCLUDE_DIRS = {"dist", "build", "work", ".venv", "venv", "env",
                    ".idea", ".vscode", "__pycache__", ".git"}
SRC_EXCLUDE_SUFFIX = {".pyc", ".pyo", ".bak", ".tmp", ".spec"}
SRC_EXCLUDE_FILES = {"installer/payload.zip", "assets/app.ico"}


def _ver() -> str:
    ns: dict[str, object] = {}
    exec((ROOT / "src" / "__init__.py").read_text(encoding="utf-8"), ns)
    return str(ns["__version__"])


def make_portable(ver: str) -> Path:
    src = DIST / "CopilotL10n"
    out = DIST / f"CopilotL10n-v{ver}-portable.zip"
    if out.exists():
        out.unlink()
    count = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for f in src.rglob("*"):
            if f.is_file():
                zf.write(f, f.relative_to(DIST))
                count += 1
    print(f"[portable] {count} 个文件 → {out.name}  "
          f"{out.stat().st_size / 1048576:.2f} MB")
    return out


def make_source(ver: str) -> Path:
    out = DIST / f"CopilotL10n-source-v{ver}.zip"
    if out.exists():
        out.unlink()
    count = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for f in ROOT.rglob("*"):
            if not f.is_file():
                continue
            rel = f.relative_to(ROOT).as_posix()
            parts = f.relative_to(ROOT).parts
            if any(p in SRC_EXCLUDE_DIRS for p in parts):
                continue
            if f.suffix in SRC_EXCLUDE_SUFFIX:
                continue
            if rel in SRC_EXCLUDE_FILES:
                continue
            zf.write(f, rel)
            count += 1
    print(f"[source]   {count} 个文件 → {out.name}  "
          f"{out.stat().st_size / 1048576:.2f} MB")
    return out


def main() -> int:
    ver = _ver()
    DIST.mkdir(exist_ok=True)
    make_portable(ver)
    make_source(ver)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
