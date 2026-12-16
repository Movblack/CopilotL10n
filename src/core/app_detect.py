# -*- coding: utf-8 -*-
"""目标应用探测与身份校验。

负责在本机定位 GitHub Copilot 桌面端可执行文件，读取其版本、体积与
SHA-256，供补丁器做适配校验与备份记录。不修改任何文件。
"""

from __future__ import annotations

import hashlib
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

# 注册表卸载项位置（64 位 / 32 位 / 当前用户）。
_REGISTRY_HIVES = [
    r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
    r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall",
]

# 常见安装根目录。
_DEFAULT_ROOTS = [
    Path(os.environ.get("LOCALAPPDATA", "")) / "Programs",
    Path(r"C:\Program Files"),
    Path(r"C:\Program Files (x86)"),
    Path(r"D:\GitHub Copilot"),
]

# 目标可执行文件名（按实际安装包）。
TARGET_EXE_NAMES = ("github.exe",)

# 注册表 DisplayName 匹配：GitHub Copilot，排除系统自带的 Microsoft Copilot。
_NAME_PATTERN = re.compile(r"github\s*copilot", re.IGNORECASE)
_EXCLUDE_PATTERN = re.compile(r"microsoft|edge", re.IGNORECASE)


@dataclass
class TargetApp:
    """探测到的目标应用实例。"""

    exe_path: Path
    install_dir: Path
    display_name: str
    version: str
    size_bytes: int
    sha256: str
    source: str = "unknown"
    extra: Dict[str, str] = field(default_factory=dict)

    @property
    def name(self) -> str:
        return self.display_name or "GitHub Copilot"


def sha256_file(path: Path, chunk: int = 1024 * 1024) -> str:
    """分块计算文件 SHA-256（十六进制小写）。"""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(chunk)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def _iter_registry_entries() -> List[Dict[str, str]]:
    """读取 Windows 卸载注册表项，返回原始字段字典列表。"""
    if sys.platform != "win32":
        return []

    import winreg

    entries: List[Dict[str, str]] = []
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        for sub in _REGISTRY_HIVES:
            try:
                root = winreg.OpenKey(hive, sub)
            except OSError:
                continue
            try:
                index = 0
                while True:
                    try:
                        child_name = winreg.EnumKey(root, index)
                    except OSError:
                        break
                    index += 1
                    try:
                        child = winreg.OpenKey(root, child_name)
                    except OSError:
                        continue
                    record: Dict[str, str] = {}
                    value_index = 0
                    while True:
                        try:
                            vname, vvalue, _ = winreg.EnumValue(child, value_index)
                        except OSError:
                            break
                        value_index += 1
                        if isinstance(vvalue, str):
                            record[vname] = vvalue
                    winreg.CloseKey(child)
                    if record:
                        entries.append(record)
            finally:
                winreg.CloseKey(root)
    return entries


def _registry_targets() -> List[TargetApp]:
    """从卸载注册表项识别目标应用。"""
    found: List[TargetApp] = []
    for record in _iter_registry_entries():
        name = record.get("DisplayName", "")
        if not _NAME_PATTERN.search(name) or _EXCLUDE_PATTERN.search(name):
            continue

        install_loc = record.get("InstallLocation", "").strip().strip('"')
        exe_candidates: List[Path] = []
        if install_loc:
            loc = Path(install_loc)
            for exe_name in TARGET_EXE_NAMES:
                if (loc / exe_name).is_file():
                    exe_candidates.append(loc / exe_name)

        uninstall = record.get("UninstallString", "")
        if not exe_candidates and uninstall:
            m = re.search(r'"([^"]+\.exe)"', uninstall)
            if m:
                candidate = Path(m.group(1))
                if candidate.is_file():
                    exe_candidates.append(candidate)

        for exe in exe_candidates:
            try:
                found.append(
                    TargetApp(
                        exe_path=exe,
                        install_dir=exe.parent,
                        display_name=name,
                        version=record.get("DisplayVersion", ""),
                        size_bytes=exe.stat().st_size,
                        sha256=sha256_file(exe),
                        source="registry",
                        extra={"publisher": record.get("Publisher", "")},
                    )
                )
            except OSError:
                continue
    return found


def _directory_targets() -> List[TargetApp]:
    """在常见安装目录下直接查找目标可执行文件。"""
    found: List[TargetApp] = []
    seen = set()
    for root in _DEFAULT_ROOTS:
        if not root.is_dir():
            continue
        for exe_name in TARGET_EXE_NAMES:
            for exe in root.rglob(exe_name):
                if exe in seen:
                    continue
                seen.add(exe)
                try:
                    found.append(
                        TargetApp(
                            exe_path=exe,
                            install_dir=exe.parent,
                            display_name="GitHub Copilot",
                            version="",
                            size_bytes=exe.stat().st_size,
                            sha256=sha256_file(exe),
                            source="directory",
                        )
                    )
                except OSError:
                    continue
    return found


def find_targets() -> List[TargetApp]:
    """返回本机识别到的全部目标应用，注册表结果优先。"""
    registry = _registry_targets()
    if registry:
        return registry
    return _directory_targets()


def find_first() -> Optional[TargetApp]:
    """返回首个目标应用；未找到时返回 ``None``。"""
    targets = find_targets()
    return targets[0] if targets else None
