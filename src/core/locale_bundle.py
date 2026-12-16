# -*- coding: utf-8 -*-
"""语言包模型与加载校验。

语言包是可插拔的 JSON 文件，位于 ``locales/`` 目录。新增一种语言只需
复制一份 JSON 并填写 ``strings``，无需改动补丁器代码。

JSON 结构::

    {
      "meta": {
        "id": "zh-CN",
        "name": "简体中文",
        "english_name": "Chinese (Simplified)",
        "target": "GitHub Copilot Desktop",
        "target_version": "1.7.0",
        "last_updated": "2026-12-14",
        "status": "draft"
      },
      "strings": {
        "Add a project": "添加项目"
      }
    }
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Optional


@dataclass
class LanguageBundle:
    """已加载并通过基础校验的语言包。"""

    bundle_id: str
    name: str
    english_name: str
    target: str
    target_version: str
    last_updated: str
    status: str
    strings: Dict[str, str] = field(default_factory=dict)
    source_path: Optional[Path] = None

    @property
    def size(self) -> int:
        return len(self.strings)

    def translate(self, source: str) -> Optional[str]:
        """返回译文；原文未收录时返回 ``None``。"""
        return self.strings.get(source)

    @classmethod
    def load(cls, path: Path) -> "LanguageBundle":
        """从 JSON 文件加载语言包并做结构校验。

        :raises ValueError: 文件结构不合法或缺关键字段。
        """
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError(f"语言包根节点必须是对象：{path}")

        meta = raw.get("meta")
        if not isinstance(meta, dict):
            raise ValueError(f"缺少 meta 段：{path}")

        strings = raw.get("strings")
        if not isinstance(strings, dict):
            raise ValueError(f"缺少 strings 段：{path}")

        cleaned: Dict[str, str] = {}
        for key, value in strings.items():
            if not isinstance(key, str) or not isinstance(value, str):
                raise ValueError(f"strings 键值必须都是字符串：{path}")
            if key.strip() == "":
                continue
            cleaned[key] = value

        return cls(
            bundle_id=str(meta.get("id", path.stem)),
            name=str(meta.get("name", path.stem)),
            english_name=str(meta.get("english_name", "")),
            target=str(meta.get("target", "")),
            target_version=str(meta.get("target_version", "")),
            last_updated=str(meta.get("last_updated", "")),
            status=str(meta.get("status", "draft")),
            strings=cleaned,
            source_path=path,
        )

    @staticmethod
    def discover(locales_dir: Path) -> Dict[str, "LanguageBundle"]:
        """扫描目录下所有 ``*.json`` 语言包，按 ``id`` 索引。"""
        bundles: Dict[str, LanguageBundle] = {}
        if not locales_dir.is_dir():
            return bundles
        for item in sorted(locales_dir.glob("*.json")):
            try:
                bundle = LanguageBundle.load(item)
            except (ValueError, json.JSONDecodeError) as exc:
                # 损坏的语言包不影响其他包加载，记录后跳过。
                print(f"[locale] 跳过损坏的语言包 {item.name}: {exc}")
                continue
            bundles[bundle.bundle_id] = bundle
        return bundles
