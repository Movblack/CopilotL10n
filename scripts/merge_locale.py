# -*- coding: utf-8 -*-
"""把译文对照表合并成一份完整语言包。

译文来源可以是机器翻译导出、人工校对表或第三方 CAT 工具导出，只要是
``{"原文": "译文"}`` 的 JSON 即可。脚本以简体中文语言包的键为基准，
按原顺序生成目标语言包，缺译条目直接跳过（运行时由在线兜底补齐）。

用法::

    python scripts/merge_locale.py --lang ja-JP --map work/ja-JP.json
    python scripts/merge_locale.py --lang de-DE --map work/de-DE.json --status release

对照表的键按“空白折叠后的原文”匹配：原文里的换行、连续空格在送翻时
通常会被压平，这里做同样处理后再比对，避免因空白差异丢条目。
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALES = ROOT / "locales"
BASE_LOCALE = "zh-CN"

#: 语言 id 到语言包 meta 信息。
META: dict[str, dict[str, str]] = {
    "zh-TW": {"name": "繁体中文", "english_name": "Chinese (Traditional)"},
    "ja-JP": {"name": "日本語", "english_name": "Japanese"},
    "ko-KR": {"name": "한국어", "english_name": "Korean"},
    "ru-RU": {"name": "Русский", "english_name": "Russian"},
    "fr-FR": {"name": "Français", "english_name": "French"},
    "de-DE": {"name": "Deutsch", "english_name": "German"},
    "es-ES": {"name": "Español", "english_name": "Spanish"},
}

TARGET_VERSION = "1.8.0"


def normalize(text: str) -> str:
    """折叠空白，与送翻前的处理保持一致。"""
    return re.sub(r"\s+", " ", text).strip()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def build(lang: str, map_path: Path, status: str) -> tuple[int, int, int]:
    base = load_json(LOCALES / f"{BASE_LOCALE}.json")
    base_strings: dict[str, str] = base["strings"]

    raw_map = load_json(map_path)
    # 允许对照表既可以是纯映射，也可以是 {"strings": {...}} 结构。
    if isinstance(raw_map, dict) and "strings" in raw_map and isinstance(raw_map["strings"], dict):
        raw_map = raw_map["strings"]
    mapping: dict[str, str] = {}
    for key, value in raw_map.items():
        if not isinstance(key, str) or not isinstance(value, str):
            continue
        value = value.strip()
        if not value:
            continue
        mapping[normalize(key)] = value

    strings: dict[str, str] = {}
    missing = 0
    identical = 0
    for key in base_strings:
        translated = mapping.get(normalize(key))
        if not translated:
            missing += 1
            continue
        # 与原文相同的条目（产品名、代号等）照样收录，避免运行时反复送翻。
        if translated == normalize(key):
            identical += 1
        strings[key] = translated

    meta = META.get(lang)
    if meta is None:
        raise SystemExit(f"未登记的语言 id：{lang}")

    payload = {
        "meta": {
            "id": lang,
            "name": meta["name"],
            "english_name": meta["english_name"],
            "target": base["meta"].get("target", "GitHub Copilot Desktop"),
            "target_version": TARGET_VERSION,
            "last_updated": base["meta"].get("last_updated", ""),
            "status": status,
            "contributors": ["CopilotL10n"],
        },
        "strings": strings,
    }
    out = LOCALES / f"{lang}.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(strings), missing, identical


def main() -> None:
    parser = argparse.ArgumentParser(description="合并译文对照表生成语言包")
    parser.add_argument("--lang", required=True, help="目标语言 id，例如 ja-JP")
    parser.add_argument("--map", required=True, help="译文对照表 JSON 路径")
    parser.add_argument("--status", default="release", choices=["draft", "beta", "release"])
    args = parser.parse_args()

    written, missing, identical = build(args.lang, Path(args.map), args.status)
    print(f"语言包已写入 locales/{args.lang}.json：{written} 条，缺译 {missing} 条，与原文相同 {identical} 条")


if __name__ == "__main__":
    main()
