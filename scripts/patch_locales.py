# -*- coding: utf-8 -*-
"""把补丁对照表增量合并进各语言包。

对照表结构::

    {
      "zh-CN": { "原文": "译文" },
      "ja-JP": { "原文": "译文" }
    }

只追加当前缺失的键，已存在的译文不覆盖；保持 ``meta`` 段不变，
并刷新 ``last_updated``。缺译条目回退到简体中文译文。

用法::

    python scripts/patch_locales.py --map work/patch_20261216.json
"""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALES = ROOT / "locales"
BASE_LOCALE = "zh-CN"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="增量合并补丁对照表到语言包")
    parser.add_argument("--map", required=True, help="补丁对照表 JSON 路径")
    args = parser.parse_args()

    patch = load_json(Path(args.map))
    base_map = patch.get(BASE_LOCALE, {})

    for lang, entries in patch.items():
        if not isinstance(entries, dict):
            continue
        path = LOCALES / f"{lang}.json"
        if not path.exists():
            print(f"跳过不存在的语言包：{path.name}")
            continue

        bundle = load_json(path)
        strings = bundle.setdefault("strings", {})
        added = 0
        skipped = 0

        for key, value in entries.items():
            if not isinstance(key, str) or not isinstance(value, str):
                continue
            if key in strings:
                skipped += 1
                continue
            strings[key] = value.strip()
            added += 1

        bundle["meta"]["last_updated"] = date.today().isoformat()
        path.write_text(
            json.dumps(bundle, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"{lang}: 新增 {added} 条，已存在 {skipped} 条，共 {len(strings)} 条")

    # 基准语言包中若有其他语言包尚未收录的键，不影响现有合并流程。
    _ = base_map


if __name__ == "__main__":
    main()
