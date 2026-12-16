# -*- coding: utf-8 -*-
"""补丁器打包脚本（PyInstaller）。

用法::

    python scripts/build.py            # 目录模式（启动快，推荐分发）
    python scripts/build.py --onefile  # 单文件模式

脚本会把 ``locales/`` 与界面图标一并打入产物。打包前请确认：

* 在带完整 Tcl/Tk 运行时的 Python 解释器下执行（tkinter 可正常创建窗口）；
* 已安装依赖：``pip install pyinstaller websocket-client``；
* 如需自定义图标，放置 ``assets/app.ico``。

打包始终使用当前解释器调用 ``python -m PyInstaller``，避免误用其他
解释器的 PyInstaller 导致 Tcl/Tk 数据丢失。
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP_NAME = "CopilotL10n"
ICON_PATH = ROOT / "assets" / "app.ico"


def _run(cmd: list[str]) -> int:
    print("执行：", " ".join(cmd))
    result = subprocess.run(cmd, cwd=ROOT)
    return result.returncode


def build(onefile: bool = False) -> int:
    sep = ";" if sys.platform.startswith("win") else ":"
    add_data = [
        f"--add-data=locales{sep}locales",
        f"--add-data=assets/app_icon.png{sep}assets",
    ]

    # 本项目不使用数值计算栈，排除被可选依赖间接带入的 numpy，缩小产物体积。
    excludes = ["--exclude-module", "numpy"]

    # websocket（CDP 注入通道）在函数体内延迟导入，静态分析可能漏掉；
    # pystray 是托盘常驻，一并显式声明，避免打包后功能静默失效。
    hidden = [
        "--hidden-import", "websocket",
        "--hidden-import", "pystray",
    ]

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--name",
        APP_NAME,
        *add_data,
        *excludes,
        *hidden,
    ]

    if ICON_PATH.is_file():
        cmd.extend(["--icon", str(ICON_PATH)])

    if onefile:
        cmd.append("--onefile")
    else:
        cmd.append("--onedir")

    cmd.append(str(ROOT / "main.py"))
    return _run(cmd)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="打包本地化补丁器")
    parser.add_argument("--onefile", action="store_true", help="打包为单个可执行文件")
    args = parser.parse_args(argv)
    return build(onefile=args.onefile)


if __name__ == "__main__":
    raise SystemExit(main())
