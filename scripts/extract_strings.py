# -*- coding: utf-8 -*-
"""从目标程序前端资源提取可译英文短语，与现有词典求差集。

扫描 ``copilot-sdk`` / ``plugins`` / ``app-extensions`` 下的文本资源，
提取引号内自然语言字符串，剔除测试夹具、代码标识符、对象键、路径与
纯符号，输出高置信度未收录条目到 ``work/extracted_missing.json``。
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALES = ROOT / "locales"
SRC_ROOT = ROOT.parent / "GitHub Copilot"

# 扫描目录与文件后缀
SCAN_DIRS = ["copilot-sdk", "plugins", "app-extensions"]
SUFFIXES = (".mjs", ".js", ".html")
EXCLUDE_PARTS = (".test.", ".spec.", ".fixture.", ".browser.", ".dom.test.")

# 引号字符串：单引号 / 双引号 / 反引号
STR_RE = re.compile(r"""(?:"([^"\\\n]{2,})"|'([^'\\\n]{2,})'|`([^`\\\n]{2,})`)""")

# 代码特征：命中即视为非界面文案
CODE_SIGNALS = [
    "${", "%s", "(", ")", ";", "&&", "||", "=>", "===", "==", "!=",
    "typeof", "function", "throw", "RegExp", ".mjs", ".test", ".js",
    "slice(", "includes(", "repeat(", "join(", "push(", "map(", "filter(",
    "deps", "__", "spec", "assert", "expect", "return ", "let ", "const ",
    "var ", "new Error", "new TypeError", "getAttribute", "setAttribute",
    "querySelector", "document.", "window.", "console.", "process.", "import",
    "require(", "node_modules", "http://", "https://", "uuid", "cursor",
]

# 看起来是界面词的短词（无空格也保留）
UI_WORDS = {
    "About", "Name", "Type", "URL", "Local", "HTTP", "SSE", "Settings",
    "Quit", "Close", "Cancel", "Save", "Edit", "Add", "Delete", "Remove",
    "Open", "New", "Search", "Filter", "Sort", "Next", "Back", "Yes", "No",
    "Enable", "Disable", "Start", "Stop", "Retry", "Refresh", "Install",
    "Uninstall", "Update", "Advanced", "General", "Security", "Account",
}

# 非文案符号：出现即剔除（允许结尾省略号与常见句读标点）
NON_TEXT_CHARS = set("=?&<>@;{}[]/\\|*%$!~^()")

# 测试夹具里的人名/示例词
FIXTURE_NAMES = {"Ada", "Alan", "Grace", "Hopper", "Turing", "Lovelace", "Example", "Test"}


def is_translatable(text: str) -> bool:
    t = text.strip().strip(",").strip()
    if len(t) < 2 or len(t) > 120:
        return False
    low = t.lower()
    if any(sig in low for sig in CODE_SIGNALS):
        return False
    # 路径、URL、代码令牌
    if re.fullmatch(r"[\w./\\-]+", t):
        return False
    if re.fullmatch(r"[A-Za-z0-9_./\\-]+", t):
        return False
    # 纯数值段
    if re.fullmatch(r"[\d.,%+\-()\s]+", t):
        return False
    # 含代码符号即剔除（冒号视为对象键/时间，剔除）
    if any(ch in NON_TEXT_CHARS or ch == ":" for ch in t):
        return False
    # 以选择器/标记开头
    if t[:1] in {".", "#", ":", "-", ">", "<", "/"}:
        return False
    # 对象键形式：key: 已在冒号规则剔除
    # 至少含一个小写字母（排除全大写人名/常量）
    if not re.search(r"[a-z]", t):
        return False
    # 至少含一个空格（≥2 个英文单词），或是已知界面短词
    if " " not in t and t not in UI_WORDS:
        return False
    # 全大写常量（缩写除外）
    if re.fullmatch(r"[A-Z][A-Z0-9_]+", t) and t not in UI_WORDS:
        return False
    # 测试夹具人名
    if t.split(" ")[0] in FIXTURE_NAMES:
        return False
    return True


def main() -> None:
    base = json.loads((LOCALES / "zh-CN.json").read_text(encoding="utf-8"))["strings"]
    found: set[str] = set()
    by_file: dict[str, set[str]] = {}
    files = []
    for d in SCAN_DIRS:
        root = SRC_ROOT / d
        if not root.exists():
            continue
        for f in root.rglob("*"):
            if f.suffix not in SUFFIXES:
                continue
            if any(part in f.name for part in EXCLUDE_PARTS):
                continue
            files.append(f)
    for f in files:
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        rel = str(f.relative_to(SRC_ROOT))
        for m in STR_RE.finditer(text):
            raw = next((g for g in m.groups() if g), "")
            if is_translatable(raw):
                s = raw.strip()
                found.add(s)
                by_file.setdefault(rel, set()).add(s)

    missing = sorted(s for s in found if s not in base)
    print(f"扫描文件 {len(files)}，候选 {len(found)}，未收录 {len(missing)}")
    by_file_missing = {
        rel: sorted(s for s in ss if s not in base)
        for rel, ss in sorted(by_file.items(), key=lambda x: -len(x[1]))
    }
    for rel, ss in by_file_missing.items():
        print(f"  {len(ss):4d}  {rel}")
    out = ROOT / "work" / "extracted_missing.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(missing, ensure_ascii=False, indent=2), encoding="utf-8")
    out_by = ROOT / "work" / "extracted_missing_by_file.json"
    out_by.write_text(json.dumps(by_file_missing, ensure_ascii=False, indent=2), encoding="utf-8")
    for s in missing[:200]:
        print(" ", s)


if __name__ == "__main__":
    main()
