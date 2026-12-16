# -*- coding: utf-8 -*-
"""资源目录与用户数据目录解析（兼容源码运行与打包发布）。"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Dict


def is_frozen() -> bool:
    """是否为打包后的可执行文件。"""
    return bool(getattr(sys, "frozen", False))


def resource_dir() -> Path:
    """返回程序资源根目录（locales、tools 等所在位置）。

    打包后：
    * ``--onefile`` 资源解压到 ``sys._MEIPASS``；
    * ``--onedir``（PyInstaller 6+）资源位于可执行文件同级的 ``_internal/``。
    """
    if is_frozen():
        meipass = getattr(sys, "_MEIPASS", None)
        candidates = [
            Path(meipass) if meipass else None,
            Path(sys.executable).parent / "_internal",
            Path(sys.executable).parent,
        ]
        for candidate in candidates:
            if candidate is not None and (candidate / "locales").is_dir():
                return candidate
        # 未命中 locales 目录时回退到 _MEIPASS / 同级目录。
        if meipass:
            return Path(meipass)
        return Path(sys.executable).parent
    # 源码布局：src/paths.py -> 上两级为仓库根。
    return Path(__file__).resolve().parent.parent


def locales_dir() -> Path:
    return resource_dir() / "locales"


def tools_dir() -> Path:
    return resource_dir() / "tools"


def data_dir() -> Path:
    """返回补丁器用户数据目录（界面偏好等运行数据）。"""
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA") or str(Path.home())
    return Path(base) / "CopilotL10n"


def state_path() -> Path:
    return data_dir() / "state.json"


def cache_path() -> Path:
    """返回译文缓存文件路径（按目标语言归集，避免重复联网）。"""
    return data_dir() / "translate_cache.json"


def load_state() -> Dict[str, object]:
    """读取界面偏好状态；文件缺失或损坏时返回空字典。"""
    path = state_path()
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def save_state(state: Dict[str, object]) -> None:
    """写入界面偏好状态。"""
    data_dir().mkdir(parents=True, exist_ok=True)
    state_path().write_text(
        json.dumps(state, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
