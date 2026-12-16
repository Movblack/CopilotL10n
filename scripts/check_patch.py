# -*- coding: utf-8 -*-
"""核查补丁对照表与现有语言包的重复/缺失情况。"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALES = ROOT / "locales"


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--map", required=True)
    args = parser.parse_args()

    patch = json.loads(Path(args.map).read_text(encoding="utf-8"))
    base = json.loads((LOCALES / "zh-CN.json").read_text(encoding="utf-8"))["strings"]
    base_norm = {normalize(k): k for k in base}

    existing, missing = [], []
    for key in patch:
        if normalize(key) in base_norm:
            existing.append(key)
        else:
            missing.append(key)

    print(f"对照表 {len(patch)} 条，已存在 {len(existing)}，缺失 {len(missing)}")
    print("== 已存在 ==")
    for k in existing:
        print("  ", k)
    print("== 缺失 ==")
    for k in missing:
        print("  ", k)


if __name__ == "__main__":
    main()
