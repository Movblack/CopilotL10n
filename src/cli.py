# -*- coding: utf-8 -*-
"""命令行兜底入口。

不传参数时启动图形界面；也可通过参数完成探测、启动并注入语言包，便于
自动化或在无图形环境下使用。注入在运行时外置完成，不改动原程序、不
生成整包副本。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional

from .core import compat, launcher
from .core.app_detect import TargetApp, find_first, find_targets, sha256_file
from .core.locale_bundle import LanguageBundle
from .core.process_lock import is_running
from .core.translator import TranslatorService
from .paths import locales_dir


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="GitHub Copilot 桌面端本地化补丁器",
    )
    parser.add_argument("--target", help="目标可执行文件路径（默认自动探测）")
    parser.add_argument("--lang", help="语言包 ID（默认首个可用语言包）")
    parser.add_argument("--plain", action="store_true", help="仅以原版方式启动，不注入译文")
    parser.add_argument("--scan", action="store_true", help="仅扫描并打印目标程序信息")
    parser.add_argument("--list-langs", action="store_true", help="列出可用语言包")
    return parser


def _resolve_target(cli_path: Optional[str]) -> Optional[TargetApp]:
    if cli_path:
        candidate = Path(cli_path)
        if not candidate.is_file():
            return None
        return TargetApp(
            exe_path=candidate,
            install_dir=candidate.parent,
            display_name="GitHub Copilot",
            version="",
            size_bytes=candidate.stat().st_size,
            sha256=sha256_file(candidate),
            source="manual",
        )
    return find_first()


def _list_langs() -> None:
    bundles = LanguageBundle.discover(locales_dir())
    if not bundles:
        print("未发现语言包。")
        return
    for bid, bundle in bundles.items():
        print(f"{bid}\t{bundle.name}\t{bundle.size} 条\t适配 {bundle.target_version}")


def _cmd_launch(args: argparse.Namespace) -> int:
    target = _resolve_target(args.target)
    if target is None:
        print("未找到目标程序，请用 --target 指定。")
        return 1

    bundle: Optional[LanguageBundle] = None
    translator: Optional[TranslatorService] = None
    if not args.plain:
        bundles = LanguageBundle.discover(locales_dir())
        if not bundles:
            print("未发现语言包。")
            return 1
        bundle_id = args.lang or next(iter(bundles))
        bundle = bundles.get(bundle_id)
        if bundle is None:
            print(f"语言包不存在：{bundle_id}")
            return 1
        translator = TranslatorService(bundle.bundle_id)

    status = compat.check_target(target)
    print(f"目标：{target.exe_path}")
    print(f"版本：{status.detected_version}　{status.message}")

    if is_running(target.exe_path):
        print("错误：目标程序已在运行，请先关闭后再启动注入。")
        return 1

    result = launcher.launch(target, bundle, translator, inject=not args.plain)
    print(result.message)
    if not result.injected and result.error:
        print(f"详情：{result.error}")
    return 0


def main(argv: Optional[list[str]] = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.list_langs:
        _list_langs()
        return 0
    if args.scan:
        targets = find_targets()
        if not targets:
            print("未找到目标程序。")
            return 1
        for t in targets:
            print(f"{t.exe_path}\t版本 {t.version}\t{t.size_bytes} 字节")
        return 0
    if args.target or args.lang or args.plain:
        return _cmd_launch(args)

    # 无参数：启动图形界面。
    from .ui.app import run

    run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
