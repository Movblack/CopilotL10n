# -*- coding: utf-8 -*-
"""后台托盘常驻管理。

补丁器注入后需在后台持续监听目标界面的动态文本，因此关闭主窗口时
收起到系统托盘而非退出进程。托盘运行在独立线程，菜单回调通过
``after`` 回到 Tk 主线程执行，避免跨线程操作控件。
"""

from __future__ import annotations

import threading
from pathlib import Path
from typing import Callable, Optional

from PIL import Image


class TrayManager:
    """封装 pystray 托盘图标与菜单生命周期。"""

    def __init__(
        self,
        icon_path: Path,
        on_show: Callable[[], None],
        on_quit: Callable[[], None],
        tooltip: str = "Copilot 本地化补丁器",
    ) -> None:
        self._icon_path = icon_path
        self._on_show = on_show
        self._on_quit = on_quit
        self._tooltip = tooltip
        self._icon: Optional[object] = None
        self._thread: Optional[threading.Thread] = None
        self._ready = threading.Event()

    def _build_icon(self) -> object:
        import pystray  # 延迟导入，缺失时由调用方降级

        image = Image.open(self._icon_path).convert("RGBA")
        menu = pystray.Menu(
            pystray.MenuItem("显示主界面", self._handle_show, default=True),
            pystray.MenuItem("退出", self._handle_quit),
        )
        return pystray.Icon("copilot-l10n", image, self._tooltip, menu=menu)

    def _handle_show(self, *_args: object) -> None:
        self._on_show()

    def _handle_quit(self, *_args: object) -> None:
        self._on_quit()

    def start(self) -> bool:
        """启动托盘线程；不可用（无 pystray 或图标缺失）时返回 ``False``。"""
        if not self._icon_path.is_file():
            return False
        try:
            self._icon = self._build_icon()
        except Exception:  # noqa: BLE001 - 托盘不可用不阻断主流程
            return False

        def _run() -> None:
            self._ready.set()
            self._icon.run()  # type: ignore[union-attr]

        self._thread = threading.Thread(target=_run, daemon=True)
        self._thread.start()
        return True

    def stop(self) -> None:
        """停止托盘消息循环并释放图标。"""
        if self._icon is not None:
            try:
                self._icon.stop()  # type: ignore[union-attr]
            except Exception:  # noqa: BLE001
                pass
            self._icon = None
