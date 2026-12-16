# -*- coding: utf-8 -*-
"""构建安装包：把 dist\\CopilotL10n 打成 payload.zip，再用 PyInstaller 生成单文件安装程序。

用法：py -3.14 scripts\\build_installer.py
产物：dist\\CopilotL10n-Setup.exe
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist" / "CopilotL10n"
INSTALLER = ROOT / "installer"
PAYLOAD = INSTALLER / "payload.zip"
SETUP_DIR = ROOT / "build" / "setup"


def main() -> int:
    if not (DIST / "CopilotL10n.exe").exists():
        print(f"[x] 找不到 {DIST / 'CopilotL10n.exe'}，请先构建主程序")
        return 1

    # 清掉不应进安装包的残留
    for junk in DIST.rglob("__pycache__"):
        shutil.rmtree(junk, ignore_errors=True)
    for junk in DIST.rglob("*.pyc"):
        junk.unlink(missing_ok=True)
    for junk in DIST.rglob("*.log"):
        junk.unlink(missing_ok=True)

    print("[1/3] 压缩 payload …")
    if PAYLOAD.exists():
        PAYLOAD.unlink()
    count = 0
    with zipfile.ZipFile(PAYLOAD, "w", zipfile.ZIP_LZMA) as zf:
        for f in DIST.rglob("*"):
            if f.is_file():
                zf.write(f, f.relative_to(DIST))
                count += 1
    print(f"      {count} 个文件 → {PAYLOAD.stat().st_size / 1048576:.2f} MB")

    print("[2/3] 调用 PyInstaller …")
    for d in (SETUP_DIR,):
        shutil.rmtree(d, ignore_errors=True)
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean", "--onefile", "--windowed",
        "--name", "CopilotL10n-Setup",
        "--icon", str(ROOT / "assets" / "app.ico"),
        "--add-data", f"{PAYLOAD};.",
        "--add-data", f"{ROOT / 'assets' / 'app.ico'};assets",
        "--add-data", f"{ROOT / 'assets' / 'app_icon.png'};assets",
        "--exclude-module", "numpy",
        "--exclude-module", "pandas", "--exclude-module", "matplotlib",
        "--exclude-module", "pytest", "--exclude-module", "setuptools",
        "--distpath", str(SETUP_DIR / "dist"),
        "--workpath", str(SETUP_DIR / "work"),
        "--specpath", str(SETUP_DIR),
        str(INSTALLER / "setup_ui.py"),
    ]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print("[x] 打包失败")
        print((r.stdout or "")[-3000:])
        print((r.stderr or "")[-3000:])
        return 1
    print(f"      完成，用时 {time.time() - t0:.1f} 秒")

    src = SETUP_DIR / "dist" / "CopilotL10n-Setup.exe"
    out = ROOT / "dist" / "CopilotL10n-Setup.exe"
    shutil.copy2(src, out)
    print(f"[3/3] 产物：{out}  {out.stat().st_size / 1048576:.2f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
