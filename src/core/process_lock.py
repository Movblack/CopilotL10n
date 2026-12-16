# -*- coding: utf-8 -*-
"""进程占用检测与单实例互斥。

分两类用途：

* 目标程序占用检测：启动注入前确认目标程序未在运行，避免重复实例占用
  调试通道，通过系统进程列表判断指定可执行文件名是否存在。
* 补丁器自身单实例：命名互斥体保证同一时刻只有一个图形实例；重复启动时
  唤醒已有窗口并让新进程退出。
"""

from __future__ import annotations

import ctypes
import os
import sys
import subprocess
from ctypes import wintypes
from pathlib import Path

_IS_WINDOWS = sys.platform == "win32"

#: 互斥体句柄需保持到进程结束，模块级持有避免被回收。
_mutex_handle: object = None


def running_processes(exe_name: str) -> list[str]:
    """返回正在运行且同名的进程名列表（小写文件名匹配）。"""
    if not exe_name:
        return []
    target = exe_name.lower()
    try:
        result = subprocess.run(
            ["tasklist", "/FO", "CSV", "/NH"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
        )
    except (OSError, subprocess.TimeoutExpired):
        return []

    found: list[str] = []
    for line in result.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        # CSV: "Image Name","PID","Session Name","Session#","Mem Usage"
        parts = line.split('","')
        if not parts:
            continue
        image = parts[0].strip('"').lower()
        if image == target:
            found.append(image)
    return found


def is_running(exe_path: Path) -> bool:
    """判断目标可执行文件对应的进程是否在运行。"""
    return bool(running_processes(exe_path.name))


def another_instance_running(exe_name: str) -> bool:
    """除自身外，是否已有同名进程在运行（命名互斥体的进程名兜底）。"""
    if not exe_name or not _IS_WINDOWS:
        return False
    target = exe_name.lower()
    my_pid = os.getpid()
    # onefile 打包下引导父进程与 Python 子进程同名，需把父进程一并排除，
    # 否则子进程会把自己的引导父进程误判为另一个实例。
    excluded = {my_pid, os.getppid()}
    try:
        result = subprocess.run(
            ["tasklist", "/FO", "CSV", "/NH"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    for line in result.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split('","')
        if len(parts) < 2:
            continue
        image = parts[0].strip('"').lower()
        pid_str = parts[1].strip('"')
        if image != target:
            continue
        try:
            pid = int(pid_str)
        except ValueError:
            continue
        if pid not in excluded:
            return True
    return False


# ---------------------------------------------------------------- 单实例


def acquire_single_instance(mutex_name: str) -> bool:
    """创建命名互斥体。

    返回 ``True`` 表示本进程是首实例；``False`` 表示已有实例在运行。
    非 Windows 平台或互斥体创建失败时不阻塞启动，返回 ``True``。
    """
    global _mutex_handle
    if not _IS_WINDOWS:
        return True

    kernel32 = ctypes.windll.kernel32
    kernel32.CreateMutexW.restype = wintypes.HANDLE
    handle = kernel32.CreateMutexW(None, False, mutex_name)
    if not handle:
        return True
    # ERROR_ALREADY_EXISTS = 183：互斥体已被其他进程持有。
    if kernel32.GetLastError() == 183:
        kernel32.CloseHandle(handle)
        return False
    _mutex_handle = handle
    return True


def bring_window_to_front(title_prefix: str) -> None:
    """按标题前缀查找已有顶层窗口，还原并置前（用于重复启动时唤醒）。"""
    if not _IS_WINDOWS or not title_prefix:
        return
    user32 = ctypes.windll.user32
    SW_RESTORE = 9

    EnumWindowsProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    matches: list[wintypes.HWND] = []

    def _enum(hwnd: wintypes.HWND, _lparam: wintypes.LPARAM) -> bool:
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        if title_prefix in buf.value:
            matches.append(hwnd)
        return True

    user32.EnumWindows(EnumWindowsProc(_enum), 0)
    for hwnd in matches:
        user32.ShowWindow(hwnd, SW_RESTORE)
        user32.SetForegroundWindow(hwnd)
