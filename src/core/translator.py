# -*- coding: utf-8 -*-
"""在线翻译服务：静态词典之外的兜底译文。

译文优先取自本地静态语言包；未收录的界面文本由本服务调用在线翻译接口，
结果写入本地缓存，同一文本在同一目标语言下不会重复联网。接口不可用或
返回异常时回退为原文，不影响主程序运行。

当前接入 MyMemory 公共接口（免密钥）；请求与解析均做异常兜底，预留
``base_url`` 以便后续替换为自定义翻译服务。
"""

from __future__ import annotations

import json
import threading
import urllib.parse
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, List, Optional

from ..paths import cache_path

#: 目标语言 id 到在线接口语言对的映射。
LANG_PAIRS: Dict[str, str] = {
    "zh-CN": "en|zh-CN",
    "zh-TW": "en|zh-TW",
    "ja-JP": "en|ja",
    "ko-KR": "en|ko",
    "ru-RU": "en|ru",
    "fr-FR": "en|fr",
    "de-DE": "en|de",
    "es-ES": "en|es",
}

#: 在线接口地址占位；{pair} 与 {q} 由请求时替换。
DEFAULT_ENDPOINT = "https://api.mymemory.translated.net/get?q={q}&langpair={pair}"

#: 单次请求超时（秒）。
REQUEST_TIMEOUT = 12.0

#: 单条译文允许的最大长度，过长内容不送在线接口。
MAX_TEXT_LENGTH = 80

#: 批量翻译的并发请求数，兼顾速度与公共接口限额。
ONLINE_CONCURRENCY = 3


class TranslatorService:
    """按目标语言提供译文查询，带本地缓存与线程安全。"""

    def __init__(self, target_lang: str, *, base_url: Optional[str] = None) -> None:
        self.target_lang = target_lang
        self.pair = LANG_PAIRS.get(target_lang, "en|zh-CN")
        self.base_url = base_url or DEFAULT_ENDPOINT
        self._lock = threading.Lock()
        self._cache: Dict[str, str] = {}
        self._cache_hits = 0
        self._online_count = 0
        self._load_cache()

    # ---- 缓存持久化 ----

    def _cache_file(self) -> Path:
        return cache_path()

    def _load_cache(self) -> None:
        path = self._cache_file()
        if not path.is_file():
            return
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                self._cache = dict(raw.get(self.target_lang, {}) or {})
        except (OSError, json.JSONDecodeError):
            self._cache = {}

    def _save_cache(self) -> None:
        path = self._cache_file()
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            stored: Dict[str, Dict[str, str]] = {}
            if path.is_file():
                stored = json.loads(path.read_text(encoding="utf-8"))
            stored[self.target_lang] = self._cache
            path.write_text(
                json.dumps(stored, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError:
            # 缓存写盘失败不影响翻译主流程。
            pass

    # ---- 在线请求 ----

    def _request_online(self, text: str) -> Optional[str]:
        q = urllib.parse.quote(text)
        pair = urllib.parse.quote(self.pair, safe="|")
        url = self.base_url.format(q=q, pair=pair)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
                payload = json.loads(resp.read().decode("utf-8", "replace"))
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
            return None
        data = payload.get("responseData") or {}
        translated = data.get("translatedText")
        if not isinstance(translated, str) or not translated.strip():
            return None
        # 接口偶尔返回错误说明文本，原样保留原文更稳妥。
        if translated.upper() in ("QUERY LENGTH LIMIT EXCEEDED", "INVALID SOURCE LANGUAGE"):
            return None
        return translated.strip()

    # ---- 对外接口 ----

    @staticmethod
    def _is_translatable(text: str) -> bool:
        """判断文本是否值得送翻：非空、含拉丁字母、长度受控。"""
        if not text or len(text) > MAX_TEXT_LENGTH:
            return False
        return any("a" <= ch.lower() <= "z" for ch in text)

    def translate(self, text: str) -> str:
        """返回单条译文；不可译或失败时返回原文。"""
        source = text.strip()
        if not self._is_translatable(source):
            return source

        with self._lock:
            if source in self._cache:
                self._cache_hits += 1
                return self._cache[source]

        translated = self._request_online(source)
        if translated is None:
            return source

        with self._lock:
            self._cache[source] = translated
            self._online_count += 1
            self._save_cache()
        return translated

    def translate_many(self, texts: List[str]) -> Dict[str, str]:
        """批量翻译，返回原文到译文的映射；已收录原文不会重复联网。

        译文与原文一致的条目（不可译或接口失败回退）不进入映射，避免
        占用页面侧已译字典。联网请求以固定并发数下发。
        """
        sources: List[str] = []
        seen: set = set()
        for raw in texts:
            source = (raw or "").strip()
            if source and source not in seen and self._is_translatable(source):
                seen.add(source)
                sources.append(source)

        result: Dict[str, str] = {}
        if not sources:
            return result
        with ThreadPoolExecutor(max_workers=ONLINE_CONCURRENCY) as pool:
            for source, translated in zip(sources, pool.map(self.translate, sources)):
                if translated and translated != source:
                    result[source] = translated
        return result

    def stats(self) -> Dict[str, int]:
        """返回缓存命中与在线翻译条数统计。"""
        with self._lock:
            return {
                "cached": self._cache_hits,
                "online": self._online_count,
                "entries": len(self._cache),
            }
