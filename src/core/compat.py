# -*- coding: utf-8 -*-
"""目标应用适配信息与兼容性校验。

记录补丁器当前适配的目标程序版本与已知原版哈希，用于在打补丁前提示
版本是否匹配。哈希不匹配不一定代表失败（可能是官方小版本更新），但
意味着界面文案可能已变动，需要重新核对语言包。
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional

from .app_detect import TargetApp

#: 补丁器面向的目标程序名称。
TARGET_NAME = "GitHub Copilot Desktop"

#: 已完成适配的版本列表。
SUPPORTED_VERSIONS: List[str] = ["1.8.0", "1.7.0"]

#: 已知原版可执行文件 SHA-256（小写十六进制），用于识别未改动的原版。
#: 留空时仅做版本号比对，不做强哈希校验。
KNOWN_ORIGINAL_HASHES: Dict[str, List[str]] = {
    "1.8.0": [
        "85cff8c1c1c391e89ece2bb72fee33a2e3e908c0224b868e9d348f48d30fe9c6",
    ],
    "1.7.0": [
        "6a43ee45a5209a3ee91f2b7e553c94d66ef7496649adb1199d0d927b92218eca",
    ],
    "1.5.0": [
        "254961afa2465d9fcd18bde02649cb21bbf70ed5b70e808ef286ac83ebc18f78",
    ],
}


class CompatLevel(Enum):
    """兼容性结论等级。"""

    MATCHED = "matched"
    VERSION_MISMATCH = "version_mismatch"
    HASH_MISMATCH = "hash_mismatch"
    UNKNOWN = "unknown"


@dataclass
class CompatStatus:
    level: CompatLevel
    target_version: str
    detected_version: str
    message: str
    is_supported_version: bool
    hash_is_known_original: bool

    @property
    def ok(self) -> bool:
        return self.level in (CompatLevel.MATCHED, CompatLevel.HASH_MISMATCH)


def check_target(target: TargetApp) -> CompatStatus:
    """比对目标程序与当前适配信息，返回兼容性状态。"""
    detected = target.version or "未知"
    supported = detected in SUPPORTED_VERSIONS

    known_hashes = KNOWN_ORIGINAL_HASHES.get(detected, [])
    hash_original = bool(known_hashes) and target.sha256 in known_hashes

    if not target.version:
        return CompatStatus(
            level=CompatLevel.UNKNOWN,
            target_version=", ".join(SUPPORTED_VERSIONS),
            detected_version=detected,
            message="未能读取程序版本，建议先确认版本后再打补丁。",
            is_supported_version=False,
            hash_is_known_original=hash_original,
        )

    if not supported:
        return CompatStatus(
            level=CompatLevel.VERSION_MISMATCH,
            target_version=", ".join(SUPPORTED_VERSIONS),
            detected_version=detected,
            message=(
                f"当前程序版本 {detected} 未在适配列表 "
                f"({', '.join(SUPPORTED_VERSIONS)}) 中，界面文案可能已变动。"
            ),
            is_supported_version=False,
            hash_is_known_original=hash_original,
        )

    if not hash_original:
        return CompatStatus(
            level=CompatLevel.HASH_MISMATCH,
            target_version=", ".join(SUPPORTED_VERSIONS),
            detected_version=detected,
            message="版本匹配，但文件哈希与已知原版不一致，可能已被修改或更新。",
            is_supported_version=True,
            hash_is_known_original=False,
        )

    return CompatStatus(
        level=CompatLevel.MATCHED,
        target_version=", ".join(SUPPORTED_VERSIONS),
        detected_version=detected,
        message=f"版本 {detected} 与适配信息一致。",
        is_supported_version=True,
        hash_is_known_original=True,
    )
