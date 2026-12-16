# -*- coding: utf-8 -*-
"""补丁器图形界面（侧栏向导式，黑白 5:2 横版，圆角控件与弹层）。

布局：左侧深色竖向步骤导航，右侧内容区；「上一项 / 下一项」逐步推进，
后续页可回退查看，末步点击「确定」结束。右上角可切换补丁器界面语言；
语言包选择与界面语言均采用弹展开组件。补丁计算在后台线程执行，界面经
队列刷新，避免卡顿。
"""

from __future__ import annotations

import ctypes
import os
import queue
import sys
import threading
import time
import traceback
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageDraw, ImageFont, ImageTk

from .. import __version__
from ..core import compat, launcher, ui_i18n
from ..core.app_detect import TargetApp, find_first, sha256_file
from ..core.locale_bundle import LanguageBundle
from ..core.process_lock import is_running, another_instance_running
from ..core.translator import TranslatorService
from ..paths import data_dir, load_state, locales_dir, resource_dir, save_state
from .tray import TrayManager

# ---- 高 DPI 感知：避免界面被系统位图拉伸导致模糊 ----
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PER_MONITOR_DPI_AWARE
except Exception:  # noqa: BLE001
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:  # noqa: BLE001
        pass

# ---- 黑白配色 ----
COLOR_DARK = "#111111"
COLOR_DARK_SOFT = "#1c1c1c"
COLOR_ON_DARK = "#ffffff"
COLOR_ON_DARK_SUB = "#9a9a9a"
COLOR_BG = "#ffffff"
COLOR_PANEL = "#f5f5f5"
COLOR_INK = "#101010"
COLOR_SUB = "#666666"
COLOR_LINE = "#e6e6e6"
COLOR_PRIMARY = "#111111"
COLOR_PRIMARY_HOVER = "#2e2e2e"
COLOR_ON_PRIMARY = "#ffffff"
COLOR_GHOST = "#f2f2f2"
COLOR_GHOST_HOVER = "#e7e7e7"
COLOR_WARN = "#8a1f1f"
COLOR_DISABLED_BG = "#dcdcdc"
COLOR_DISABLED_FG = "#888888"

FONT_FAMILY = "Microsoft YaHei UI"
_FONT_REG = "C:/Windows/Fonts/msyh.ttc"
_FONT_BOLD = "C:/Windows/Fonts/msyhbd.ttc"
#: 微软雅黑不含韩文字形，韩文文本改用 Malgun Gothic 绘制。
_FONT_KO_REG = "C:/Windows/Fonts/malgun.ttf"
_FONT_KO_BOLD = "C:/Windows/Fonts/malgunbd.ttf"

WIDTH, HEIGHT = 1000, 470  # 5:约2.14


def _has_korean(text: str) -> bool:
    return any(
        (0x1100 <= ord(ch) <= 0x11FF) or (0x3130 <= ord(ch) <= 0x318F)
        or (0xAC00 <= ord(ch) <= 0xD7A3)
        for ch in text
    )


def _font(text: str, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    if _has_korean(text):
        path = _FONT_KO_BOLD if bold else _FONT_KO_REG
    else:
        path = _FONT_BOLD if bold else _FONT_REG
    return ImageFont.truetype(path, size)


class RoundButton(tk.Canvas):
    """圆角矩形按钮（PIL 绘制底图，支持悬停、禁用态与轮廓样式）。

    样式：``primary`` 黑底白字主操作；``outline`` 白底细边框轻量按钮；
    其余为浅灰实心次按钮。``min_width`` 控制最小宽度。
    """

    #: 按钮固定高度（圆角矩形纵向尺寸）。
    BTN_HEIGHT = 40

    def __init__(
        self,
        master: tk.Widget,
        *,
        primary: bool = False,
        outline: bool = False,
        min_width: int = 0,
        text: str = "",
        command=None,
        radius: int = 12,
        padx: int = 22,
        font_size: int = 13,
    ) -> None:
        self._primary = primary
        self._outline = outline
        self._min_width = min_width
        self._command = command
        self._radius = radius
        self._padx = padx
        self._font_size = font_size
        self._text = text
        self._enabled = True
        self._hover = False
        self._photo: Optional[ImageTk.PhotoImage] = None

        self._btn_w = self._measure(text)
        self._btn_h = self.BTN_HEIGHT

        super().__init__(
            master, width=self._btn_w, height=self._btn_h,
            highlightthickness=0, cursor="hand2", bg=COLOR_BG,
        )
        self.bind("<Button-1>", lambda _e: self._on_click())
        self.bind("<Enter>", lambda _e: self._set_hover(True))
        self.bind("<Leave>", lambda _e: self._set_hover(False))
        self._render()

    def _measure(self, text: str) -> int:
        font = _font(text, self._font_size, self._primary)
        bbox = font.getbbox(text)
        return max(self._min_width, (bbox[2] - bbox[0]) + self._padx * 2)

    def _colors(self) -> Tuple[str, str, str]:
        if not self._enabled:
            return COLOR_DISABLED_BG, COLOR_DISABLED_FG, COLOR_DISABLED_BG
        if self._primary:
            return (COLOR_PRIMARY_HOVER if self._hover else COLOR_PRIMARY), COLOR_ON_PRIMARY, COLOR_PRIMARY
        if self._outline:
            line = COLOR_SUB if self._hover else COLOR_LINE
            return COLOR_BG, COLOR_INK, line
        return (COLOR_GHOST_HOVER if self._hover else COLOR_GHOST), COLOR_INK, COLOR_GHOST

    #: 超采样倍数，先高清绘制再缩回，消除圆角与文字边缘锯齿。
    SCALE = 3

    def _render(self) -> None:
        bg, fg, line = self._colors()
        w, h = self._btn_w, self._btn_h
        sw, sh = w * self.SCALE, h * self.SCALE
        img = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle(
            [0, 0, sw - 1, sh - 1], radius=self._radius * self.SCALE,
            fill=bg, outline=line, width=self.SCALE if self._outline else 0,
        )
        draw.text(
            (sw / 2, sh / 2), self._text,
            font=_font(self._text, self._font_size * self.SCALE, self._primary),
            fill=fg, anchor="mm",
        )
        if self.SCALE != 1:
            img = img.resize((w, h), Image.LANCZOS)
        self._photo = ImageTk.PhotoImage(img)
        self.delete("all")
        self.create_image(0, 0, anchor="nw", image=self._photo)

    def _set_hover(self, hover: bool) -> None:
        if not self._enabled:
            return
        self._hover = hover
        self._render()

    def _on_click(self) -> None:
        if self._enabled and self._command:
            self._command()

    def set_text(self, text: str) -> None:
        self._text = text
        self._btn_w = self._measure(text)
        self.configure(width=self._btn_w)
        self._render()

    def set_enabled(self, enabled: bool) -> None:
        self._enabled = enabled
        self.configure(cursor="hand2" if enabled else "arrow")
        self._render()

    def set_command(self, command) -> None:
        self._command = command


class L10nApp(tk.Tk):
    """补丁器主窗口（侧栏向导式）。"""

    def __init__(self) -> None:
        super().__init__()
        # 标题在 _refresh_texts 中按界面语言设置；尾部固定标识用于单实例唤醒匹配。
        self.geometry(f"{WIDTH}x{HEIGHT}")
        self.minsize(880, 420)
        self.configure(bg=COLOR_BG)
        self._apply_tk_scaling()
        self._build_style()

        self.target: Optional[TargetApp] = None
        self.bundles: Dict[str, LanguageBundle] = {}
        self.selected_bundle_id: Optional[str] = None

        self._ui_lang = ui_i18n.normalize(self._load_saved_lang())
        self._logo_photo: Optional[ImageTk.PhotoImage] = None
        self._taskbar_photo: Optional[ImageTk.PhotoImage] = None
        self._ui_queue: queue.Queue[str] = queue.Queue()
        self._result_queue: queue.Queue[bool] = queue.Queue()
        self._busy = False
        self._step = 0
        self._popup: Optional[tk.Frame] = None
        self._popup_kind: Optional[str] = None
        self._popup_opened_at = 0.0
        self.session: Optional[launcher.LaunchSession] = None
        self._tray: Optional[TrayManager] = None

        self._load_bundles()
        self._build_ui()
        self._load_logo()
        self._refresh_target()
        self._refresh_lang_options()
        self._refresh_texts()
        self._sync_summary()
        self._show_step(0)
        self._setup_tray()
        self.protocol("WM_DELETE_WINDOW", self._on_close_window)
        self.after(120, self._drain_queue)

    # ---- 后台托盘常驻 ----

    def _setup_tray(self) -> None:
        try:
            manager = TrayManager(
                resource_dir() / "assets" / "app_icon.png",
                on_show=lambda: self.after(0, self._show_main),
                on_quit=lambda: self.after(0, self._quit_app),
            )
            if manager.start():
                self._tray = manager
        except Exception:  # noqa: BLE001 - 托盘不可用时退化为直接退出
            self._tray = None

    def _show_main(self) -> None:
        self.deiconify()
        self.lift()
        self.focus_set()

    def _on_close_window(self) -> None:
        if self._tray is not None:
            self.withdraw()
        else:
            self._quit_app()

    def _quit_app(self) -> None:
        if self.session is not None:
            self.session.stop()
        if self._tray is not None:
            self._tray.stop()
        self.destroy()

    # ---- 高清缩放 ----

    def _apply_tk_scaling(self) -> None:
        try:
            dpi = self.winfo_fpixels("1i")
            self.tk.call("tk", "scaling", dpi / 72.0)
        except tk.TclError:
            pass

    # ---- 界面语言持久化 ----

    def _load_saved_lang(self) -> Optional[str]:
        return load_state().get("ui_lang")  # type: ignore[return-value]

    def _save_ui_lang(self) -> None:
        state = load_state()
        state["ui_lang"] = self._ui_lang
        save_state(state)

    # ---- 静态程序图标（打包时固化，不在运行界面切换） ----

    def _load_logo(self) -> None:
        logo_path = resource_dir() / "assets" / "app_icon.png"
        if not logo_path.is_file():
            return
        try:
            img = Image.open(logo_path).convert("RGBA")
            self._logo_photo = ImageTk.PhotoImage(img.resize((44, 44), Image.LANCZOS))
            self.logo.configure(image=self._logo_photo, width=44, height=44)
            # 标题栏与任务栏图标使用原始高清图，避免被系统放大后模糊。
            self._taskbar_photo = ImageTk.PhotoImage(img.resize((256, 256), Image.LANCZOS))
            self.iconphoto(True, self._taskbar_photo)
        except OSError:
            pass

    def t(self, key: str, **kwargs: object) -> str:
        return ui_i18n.text(self._ui_lang, key, **kwargs)

    # ---- 数据加载 ----

    def _load_bundles(self) -> None:
        self.bundles = LanguageBundle.discover(locales_dir())
        self.selected_bundle_id = ui_i18n.DEFAULT_LANG

    # ---- 界面构建 ----

    def _build_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "Horizontal.TProgressbar",
            background=COLOR_PRIMARY, troughcolor=COLOR_PANEL,
            borderwidth=0, thickness=10,
        )
        style.configure(
            "Black.TCheckbutton", background=COLOR_BG, foreground=COLOR_INK,
            font=(FONT_FAMILY, 9), focuscolor=COLOR_BG,
        )
        style.map(
            "Black.TCheckbutton",
            background=[("active", COLOR_BG)],
            foreground=[("active", COLOR_INK)],
        )

    def _build_ui(self) -> None:
        root = tk.Frame(self, bg=COLOR_BG)
        root.pack(fill=tk.BOTH, expand=True)

        self._build_sidebar(root)

        main = tk.Frame(root, bg=COLOR_BG)
        main.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.main = main

        self._build_main_header(main)

        # 导航条先占住底部，否则可伸缩的内容区会把按钮挤出窗口。
        self._build_nav(main)

        self.content = tk.Frame(main, bg=COLOR_BG)
        self.content.pack(fill=tk.BOTH, expand=True, padx=30, pady=(6, 10))

        self.frames = [
            self._build_page_target(self.content),
            self._build_page_language(self.content),
            self._build_page_confirm(self.content),
            self._build_page_done(self.content),
        ]
        for frame in self.frames:
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        # 点击主窗空白处收起弹层。
        self.bind("<Button-1>", self._maybe_close_popup)

    # ---- 左侧深色步骤栏 ----

    def _build_sidebar(self, parent: tk.Frame) -> None:
        bar = tk.Frame(parent, bg=COLOR_DARK, width=232)
        bar.pack(side=tk.LEFT, fill=tk.Y)
        bar.pack_propagate(False)

        brand = tk.Frame(bar, bg=COLOR_DARK)
        brand.pack(fill=tk.X, padx=20, pady=(24, 20))
        self.logo = tk.Label(brand, bg=COLOR_DARK)
        self.logo.pack(side=tk.LEFT, anchor=tk.W)
        text_box = tk.Frame(brand, bg=COLOR_DARK)
        text_box.pack(side=tk.LEFT, padx=(12, 0), anchor=tk.CENTER)
        self.brand_name = tk.Label(text_box, text="Copilot", bg=COLOR_DARK,
                                   fg=COLOR_ON_DARK, font=(FONT_FAMILY, 11, "bold"))
        self.brand_name.pack(anchor=tk.W)
        self.brand_label = tk.Label(text_box, text="", bg=COLOR_DARK, fg=COLOR_ON_DARK_SUB,
                                    font=(FONT_FAMILY, 9), wraplength=170, justify=tk.LEFT)
        self.brand_label.pack(anchor=tk.W, pady=(2, 0))

        steps_box = tk.Frame(bar, bg=COLOR_DARK)
        steps_box.pack(fill=tk.X, padx=10, pady=(4, 0))
        self.step_rows: List[tk.Frame] = []
        self.step_dots: List[tk.Canvas] = []
        self.step_labels: List[tk.Label] = []
        step_keys = ["step_target", "step_lang", "step_confirm", "step_done"]
        for index, key in enumerate(step_keys):
            row = tk.Frame(steps_box, bg=COLOR_DARK, cursor="hand2")
            row.pack(fill=tk.X, pady=4)
            dot = tk.Canvas(row, width=16, height=16, bg=COLOR_DARK, highlightthickness=0)
            dot.pack(side=tk.LEFT, padx=(10, 12))
            text = tk.Label(row, text="", bg=COLOR_DARK, fg=COLOR_ON_DARK_SUB,
                            font=(FONT_FAMILY, 10), cursor="hand2",
                            wraplength=172, justify=tk.LEFT)
            text.pack(side=tk.LEFT, anchor=tk.W)
            text.bind("<Button-1>", lambda _e, i=index: self._jump_to(i))
            row.bind("<Button-1>", lambda _e, i=index: self._jump_to(i))
            self.step_rows.append(row)
            self.step_dots.append(dot)
            self.step_labels.append(text)

        self.version_label = tk.Label(bar, text="", bg=COLOR_DARK, fg=COLOR_ON_DARK_SUB,
                                      font=(FONT_FAMILY, 9))
        self.version_label.pack(side=tk.BOTTOM, pady=(0, 20))

    def _build_main_header(self, parent: tk.Frame) -> None:
        head = tk.Frame(parent, bg=COLOR_BG)
        head.pack(fill=tk.X, padx=30, pady=(22, 0))
        self._header_box = head

        # 标题与右上角界面语言按钮同排，提示独占下一行，长译文不会压到按钮上。
        row = tk.Frame(head, bg=COLOR_BG)
        row.pack(fill=tk.X)
        self.lang_btn = RoundButton(
            row, outline=True, min_width=160, text="", command=self._toggle_lang_popup,
        )
        self.lang_btn.pack(side=tk.RIGHT, anchor=tk.N)
        self.page_title = tk.Label(row, text="", bg=COLOR_BG, fg=COLOR_INK,
                                   font=(FONT_FAMILY, 16, "bold"))
        self.page_title.pack(side=tk.LEFT, anchor=tk.W)

        self.header_hint = tk.Label(head, text="", bg=COLOR_BG, fg=COLOR_SUB,
                                    font=(FONT_FAMILY, 9), wraplength=520, justify=tk.LEFT)
        self.header_hint.pack(anchor=tk.W, pady=(6, 0))
        head.bind("<Configure>", self._sync_header_wrap)

    def _sync_header_wrap(self, _event: object = None) -> None:
        """提示按表头实际宽度换行，长译文不越界也不被裁切。"""
        box = getattr(self, "_header_box", None)
        if box is None:
            return
        avail = max(240, box.winfo_width() - 4)
        try:
            if int(self.header_hint.cget("wraplength")) != avail:
                self.header_hint.configure(wraplength=avail)
        except (tk.TclError, ValueError):
            pass

    # ---- 第 1 页：目标程序 ----

    def _build_page_target(self, parent: tk.Frame) -> tk.Frame:
        page = tk.Frame(parent, bg=COLOR_BG)

        self.target_label = tk.Label(page, text="", bg=COLOR_BG, fg=COLOR_SUB,
                                     font=(FONT_FAMILY, 9))
        self.target_label.pack(anchor=tk.W, pady=(0, 6))
        self.target_path_var = tk.StringVar(value="")
        tk.Label(page, textvariable=self.target_path_var, bg=COLOR_BG, fg=COLOR_INK,
                 wraplength=660, justify=tk.LEFT, font=(FONT_FAMILY, 10)).pack(anchor=tk.W)

        self.compat_var = tk.StringVar(value="")
        self.compat_label = tk.Label(page, textvariable=self.compat_var, bg=COLOR_BG,
                                     fg=COLOR_SUB, justify=tk.LEFT, font=(FONT_FAMILY, 9))
        self.compat_label.pack(anchor=tk.W, pady=(10, 4))

        self.status_var = tk.StringVar(value="")
        self.status_label = tk.Label(page, textvariable=self.status_var, bg=COLOR_BG,
                                     fg=COLOR_SUB, justify=tk.LEFT, font=(FONT_FAMILY, 9))
        self.status_label.pack(anchor=tk.W)

        row = tk.Frame(page, bg=COLOR_BG)
        row.pack(anchor=tk.W, pady=(14, 0))
        self.rescan_btn = RoundButton(row, text="", command=self._refresh_target)
        self.rescan_btn.pack(side=tk.LEFT, padx=(0, 12))
        self.browse_btn = RoundButton(row, text="", command=self._browse_target)
        self.browse_btn.pack(side=tk.LEFT)
        self.plain_btn = RoundButton(row, text="", command=self._on_launch_plain)
        self.plain_btn.pack(side=tk.LEFT, padx=(12, 0))

        self.target_tip = tk.Label(page, text="", bg=COLOR_BG, fg=COLOR_SUB,
                                   wraplength=660, justify=tk.LEFT, font=(FONT_FAMILY, 9))
        self.target_tip.pack(anchor=tk.W, pady=(12, 0))
        return page

    # ---- 第 2 页：语言包（弹层选择） ----

    def _build_page_language(self, parent: tk.Frame) -> tk.Frame:
        page = tk.Frame(parent, bg=COLOR_BG)

        self.lang_select_btn = RoundButton(
            page, min_width=240, text="", command=self._toggle_bundle_popup,
        )
        self.lang_select_btn.pack(anchor=tk.W)

        self.lang_meta_var = tk.StringVar(value="")
        self.lang_meta_label = tk.Label(
            page, textvariable=self.lang_meta_var, bg=COLOR_BG, fg=COLOR_SUB,
            font=(FONT_FAMILY, 9),
        )
        self.lang_meta_label.pack(anchor=tk.W, pady=(16, 0))
        return page

    # ---- 第 3 页：确认摘要 ----

    def _build_page_confirm(self, parent: tk.Frame) -> tk.Frame:
        page = tk.Frame(parent, bg=COLOR_BG)

        self.summary_var = tk.StringVar(value="")
        tk.Label(page, textvariable=self.summary_var, bg=COLOR_BG, fg=COLOR_INK,
                 justify=tk.LEFT, font=(FONT_FAMILY, 10), wraplength=660).pack(anchor=tk.W)

        self.launch_hint = tk.Label(page, text="", bg=COLOR_BG, fg=COLOR_SUB,
                                    wraplength=660, justify=tk.LEFT, font=(FONT_FAMILY, 9))
        self.launch_hint.pack(anchor=tk.W, pady=(12, 0))
        self.online_hint = tk.Label(page, text="", bg=COLOR_BG, fg=COLOR_SUB,
                                    wraplength=660, justify=tk.LEFT, font=(FONT_FAMILY, 9))
        self.online_hint.pack(anchor=tk.W, pady=(6, 0))
        self.resident_hint = tk.Label(page, text="", bg=COLOR_BG, fg=COLOR_SUB,
                                      wraplength=660, justify=tk.LEFT, font=(FONT_FAMILY, 9))
        self.resident_hint.pack(anchor=tk.W, pady=(6, 0))
        return page

    # ---- 第 4 页：执行与结果 ----

    def _build_page_done(self, parent: tk.Frame) -> tk.Frame:
        page = tk.Frame(parent, bg=COLOR_BG)

        self.progress = ttk.Progressbar(page, mode="determinate", maximum=100)
        self.progress.pack(fill=tk.X, pady=(2, 12))

        # 结果行先占底部，日志卡再吃掉剩余高度，避免按钮被日志区挤压。
        bottom = tk.Frame(page, bg=COLOR_BG)
        bottom.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))
        self.result_var = tk.StringVar(value="")
        tk.Label(bottom, textvariable=self.result_var, bg=COLOR_BG, fg=COLOR_INK,
                 justify=tk.LEFT, font=(FONT_FAMILY, 10, "bold")).pack(side=tk.LEFT, anchor=tk.W)

        self.done_dir_btn = RoundButton(bottom, text="", command=self._open_data_dir)
        self.done_dir_btn.pack(side=tk.RIGHT)
        self.done_plain_btn = RoundButton(bottom, text="", command=self._on_launch_plain)
        self.done_plain_btn.pack(side=tk.RIGHT, padx=(0, 12))

        log_card = tk.Frame(page, bg=COLOR_BG, highlightbackground=COLOR_LINE,
                            highlightthickness=1)
        log_card.pack(fill=tk.BOTH, expand=True)
        self.log_box = tk.Text(
            log_card, height=6, wrap=tk.WORD, bg=COLOR_BG, fg=COLOR_INK, relief=tk.FLAT,
            font=(FONT_FAMILY, 10), padx=14, pady=8, state=tk.DISABLED,
        )
        self.log_box.pack(fill=tk.BOTH, expand=True)

        self._append_log(self.t("log_idle"))
        return page

    # ---- 底部导航 ----

    def _build_nav(self, parent: tk.Frame) -> None:
        nav = tk.Frame(parent, bg=COLOR_BG)
        nav.pack(side=tk.BOTTOM, fill=tk.X, padx=30, pady=(6, 18))

        self.back_btn = RoundButton(nav, text="", command=self._go_back)
        self.back_btn.pack(side=tk.LEFT)

        self.next_btn = RoundButton(nav, primary=True, text="", command=self._go_next)
        self.next_btn.pack(side=tk.RIGHT)

    # ---- 文案刷新（界面语言切换） ----

    def _refresh_texts(self) -> None:
        step_keys = ["step_target", "step_lang", "step_confirm", "step_done"]
        self.page_title.configure(text=self.t(step_keys[self._step]))
        self.title(f"{self.t('app_title')} v{__version__} · CopilotL10n")
        self.brand_label.configure(text=self.t("brand_short"))
        self.version_label.configure(text=f"v{__version__}")
        self.header_hint.configure(text=self.t("header_hint"))
        self.target_label.configure(text=self.t("target_label"))
        self.target_tip.configure(text=self.t("target_tip"))
        self.rescan_btn.set_text(self.t("rescan"))
        self.browse_btn.set_text(self.t("browse"))
        self.plain_btn.set_text(self.t("launch_plain"))
        self.done_plain_btn.set_text(self.t("launch_plain"))
        self.done_dir_btn.set_text(self.t("open_dir"))
        self.launch_hint.configure(text=self.t("launch_scope"))
        self.online_hint.configure(text=self.t("online_note"))
        self.resident_hint.configure(text=self.t("resident_note"))
        self._render_steps()
        self._refresh_lang_button()
        self._refresh_nav()
        self._refresh_target()
        self._on_lang_change()
        self._sync_summary()

    def _render_steps(self) -> None:
        step_keys = ["step_target", "step_lang", "step_confirm", "step_done"]
        for i, dot in enumerate(self.step_dots):
            dot.delete("all")
            active = i == self._step
            row_bg = COLOR_DARK_SOFT if active else COLOR_DARK
            if i < self._step:
                fill = COLOR_ON_DARK
                outline = COLOR_ON_DARK
            elif active:
                fill = COLOR_PRIMARY
                outline = COLOR_ON_DARK
            else:
                fill = COLOR_DARK
                outline = COLOR_ON_DARK_SUB
            dot.configure(bg=row_bg)
            dot.create_oval(2, 2, 14, 14, fill=fill, outline=outline)
            self.step_labels[i].configure(
                text=self.t(step_keys[i]),
                bg=row_bg,
                fg=COLOR_ON_DARK if active else COLOR_ON_DARK_SUB,
                font=(FONT_FAMILY, 10, "bold" if active else "normal"),
            )
            self.step_rows[i].configure(bg=row_bg)

    # ---- 导航与步骤切换 ----

    def _jump_to(self, index: int) -> None:
        if self._busy:
            return
        self._show_step(index)

    def _show_step(self, index: int) -> None:
        direction = 1 if index >= self._step else -1
        self._close_popup()
        self._step = index
        frame = self.frames[index]
        frame.tkraise()
        self._animate_in(frame, direction)
        self.page_title.configure(text=self.t(["step_target", "step_lang",
                                               "step_confirm", "step_done"][index]))
        self._render_steps()
        self._refresh_nav()

    def _animate_in(self, frame: tk.Frame, direction: int) -> None:
        """页面切入：前进自右滑入、后退自左滑入，三次缓出，节奏放缓。"""
        try:
            frame.place_configure(x=18 * direction)
        except tk.TclError:
            return
        steps = 16
        start = 18 * direction

        def step(i: int) -> None:
            if not frame.winfo_exists():
                return
            ratio = i / steps
            eased = 1 - (1 - ratio) ** 3
            x = round(start * (1 - eased))
            frame.place_configure(x=x)
            if i < steps:
                self.after(14, lambda: step(i + 1))

        step(0)

    def _refresh_nav(self) -> None:
        self.back_btn.pack_forget() if self._step == 0 else self.back_btn.pack(side=tk.LEFT)
        self.back_btn.set_text(self.t("back"))

        if self._step == 2:
            self.next_btn.set_text(self.t("start"))
        elif self._step == 3:
            self.next_btn.set_text(self.t("ok"))
        else:
            self.next_btn.set_text(self.t("next"))

        if self._step == 0 and self.target is None:
            self.next_btn.set_enabled(False)
        else:
            self.next_btn.set_enabled(True)

    def _go_next(self) -> None:
        if self._busy:
            return
        if self._step == 0 and self.target is None:
            messagebox.showwarning(self.t("missing_target"), self.t("missing_target_msg"))
            return
        if self._step == 1 and self._current_bundle() is None:
            messagebox.showwarning(self.t("missing_lang"), self.t("missing_lang_msg"))
            return

        if self._step == 2:
            self._start_patch()
            return
        if self._step == 3:
            self._finish()
            return
        self._show_step(min(self._step + 1, len(self.frames) - 1))

    def _go_back(self) -> None:
        if self._busy:
            return
        self._show_step(max(self._step - 1, 0))

    def _finish(self) -> None:
        self._on_close_window()

    # ---- 弹层通用 ----

    def _close_popup(self) -> None:
        if self._popup_kind == "bundle" and getattr(self, "lang_meta_label", None) is not None:
            self.lang_meta_label.pack(anchor=tk.W, pady=(16, 0))
        self._popup_kind = None
        if self._popup is not None:
            self._popup.destroy()
            self._popup = None

    def _belongs(self, widget: tk.Widget, ancestor: tk.Widget) -> bool:
        w: Optional[tk.Widget] = widget
        while w is not None:
            if w is ancestor:
                return True
            parent = w.winfo_parent()
            if not parent:
                break
            w = self.nametowidget(parent)
        return False

    def _maybe_close_popup(self, event: tk.Event) -> None:
        if self._popup is None:
            return
        # 点击触发弹层的锚点按钮时，不关闭；打开后短暂窗口内也忽略同事件冒泡。
        anchor = self._popup_anchor
        if anchor is not None and self._belongs(event.widget, anchor):
            return
        if time.monotonic() - self._popup_opened_at < 0.18:
            return
        x, y = event.x_root, event.y_root
        self.update_idletasks()
        px = self._popup.winfo_rootx()
        py = self._popup.winfo_rooty()
        pw = self._popup.winfo_width()
        ph = self._popup.winfo_height()
        if not (px <= x <= px + pw and py <= y <= py + ph):
            self._close_popup()

    def _open_popup(
        self, anchor: tk.Widget, parent: Optional[tk.Widget] = None,
        align: str = "right", kind: str = "lang",
    ) -> tk.Frame:
        self._close_popup()
        parent = parent or self.main
        self._popup_parent = parent
        self._popup_anchor = anchor
        self._popup_align = align
        self._popup_kind = kind
        # 外层 Canvas 承载圆角底板，内嵌 Frame 放置条目。
        popup = tk.Canvas(parent, bg=COLOR_BG, highlightthickness=0, bd=0)
        body = tk.Frame(popup, bg=COLOR_BG)
        body.pack(fill=tk.BOTH, padx=12, pady=10)
        # 先不摆放，待 _layout_popup 完成定位与底板绘制后再显示，避免在 (0,0) 闪现一帧。
        popup.place_forget()
        self._popup = popup
        return body

    def _layout_popup(self) -> None:
        """按条目自然尺寸定位弹层：贴合按钮下方，左/右缘对齐。"""
        popup = self._popup
        if popup is None:
            return
        anchor = self._popup_anchor
        parent = self._popup_parent
        popup.update_idletasks()
        body = popup.winfo_children()[0] if popup.winfo_children() else None
        if body is not None:
            children = body.winfo_children()
            inner_h = sum(child.winfo_reqheight() for child in children)
            inner_w = max((child.winfo_reqwidth() for child in children), default=0)
        else:
            inner_h = inner_w = 0
        pw = max(inner_w + 24, anchor.winfo_width())
        ph = inner_h + 28
        mx = parent.winfo_rootx()
        my = parent.winfo_rooty()
        if self._popup_align == "right":
            right = anchor.winfo_rootx() + anchor.winfo_width()
            x = right - pw - mx
        else:
            x = anchor.winfo_rootx() - mx
        y = anchor.winfo_rooty() + anchor.winfo_height() + 6 - my
        # 空间不足时翻到按钮上方展开；仍不足则贴边收敛，避免弹层被窗口裁切。
        gap = 6
        parent_h = parent.winfo_height()
        parent_w = parent.winfo_width()
        if y + ph > parent_h - gap:
            up_y = anchor.winfo_rooty() - ph - gap - my
            y = up_y if up_y >= gap else max(gap, parent_h - ph - gap)
        x = min(max(gap, x), max(gap, parent_w - pw - gap))
        popup.configure(width=pw, height=ph)
        # 底板先画好，再从动画起点（上移 8px）摆放，避免先出现在目标位置再上跳。
        self._render_popup_panel(popup, pw, ph)
        self._popup_opened_at = time.monotonic()
        self._popup_animate(popup, x, y, pw, ph)

    def _render_popup_panel(self, popup: tk.Canvas, w: int, h: int) -> None:
        """超采样绘制圆角白底底板与细边线，避免边缘锯齿。"""
        scale = 3
        sw, sh = w * scale, h * scale
        img = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle(
            [0, 0, sw - 1, sh - 1], radius=14 * scale,
            fill=COLOR_BG, outline=COLOR_LINE, width=scale,
        )
        img = img.resize((w, h), Image.LANCZOS)
        popup.delete("panel")
        popup.create_image(0, 0, anchor="nw", image=ImageTk.PhotoImage(img), tags="panel")
        popup.tag_lower("panel")

    def _popup_animate(self, popup: tk.Canvas, x: int, base_y: int, pw: int, ph: int) -> None:
        """弹层展开：自上方轻微滑入并归位，缓出。"""
        steps = 8
        popup.place(x=x, y=base_y - 8, width=pw, height=ph)

        def slide(i: int) -> None:
            if not popup.winfo_exists():
                return
            eased = 1 - (1 - i / steps) ** 3
            popup.place_configure(y=base_y - round(8 * (1 - eased)))
            if i < steps:
                self.after(12, lambda: slide(i + 1))

        slide(0)

    # ---- 界面语言弹层 ----

    def _refresh_lang_button(self) -> None:
        self.lang_btn.set_text(ui_i18n.language_name(self._ui_lang))

    def _toggle_lang_popup(self) -> None:
        if self._popup is not None and self._popup.winfo_ismapped():
            self._close_popup()
            return
        body = self._open_popup(self.lang_btn)
        for lang in ui_i18n.UI_LANGUAGES:
            lid = lang["id"]
            row = tk.Frame(body, bg=COLOR_BG, cursor="hand2")
            row.pack(fill=tk.X, pady=1)
            selected = lid == self._ui_lang
            dot = tk.Canvas(row, width=14, height=14, bg=COLOR_BG, highlightthickness=0)
            dot.pack(side=tk.LEFT, padx=(4, 10))
            if selected:
                dot.create_oval(1, 1, 13, 13, fill=COLOR_PRIMARY, outline=COLOR_PRIMARY)
            else:
                dot.create_oval(1, 1, 13, 13, fill=COLOR_BG, outline=COLOR_SUB)
            label = tk.Label(row, text=lang["native"], bg=COLOR_BG,
                             fg=COLOR_INK if selected else COLOR_SUB,
                             font=(FONT_FAMILY, 10, "bold" if selected else "normal"),
                             cursor="hand2")
            label.pack(side=tk.LEFT, anchor=tk.W)

            def _pick(_event, b=lid) -> str:
                self._set_ui_lang(b)
                return "break"

            for widget in (row, dot, label):
                widget.bind("<Button-1>", _pick)
        self._layout_popup()

    def _set_ui_lang(self, lang_id: str) -> None:
        self._ui_lang = ui_i18n.normalize(lang_id)
        self._save_ui_lang()
        self._close_popup()
        self._refresh_texts()

    # ---- 语言包弹层 ----

    def _refresh_lang_button_bundle(self) -> None:
        native = next(
            (lang["native"] for lang in ui_i18n.TARGET_LANGUAGES
             if lang["id"] == self.selected_bundle_id),
            self.t("open_language"),
        )
        self.lang_select_btn.set_text(native)

    def _toggle_bundle_popup(self) -> None:
        if self._popup is not None and self._popup.winfo_ismapped():
            self._close_popup()
            return
        body = self._open_popup(self.lang_select_btn, align="left", kind="bundle")
        self.lang_meta_label.pack_forget()
        for lang in ui_i18n.TARGET_LANGUAGES:
            lid = lang["id"]
            bundle = self.bundles.get(lid)
            count = bundle.size if bundle else 0
            row = tk.Frame(body, bg=COLOR_BG, cursor="hand2")
            row.pack(fill=tk.X, pady=1)
            selected = lid == self.selected_bundle_id
            dot = tk.Canvas(row, width=14, height=14, bg=COLOR_BG, highlightthickness=0)
            dot.pack(side=tk.LEFT, padx=(4, 10))
            if selected:
                dot.create_oval(1, 1, 13, 13, fill=COLOR_PRIMARY, outline=COLOR_PRIMARY)
            else:
                dot.create_oval(1, 1, 13, 13, fill=COLOR_BG, outline=COLOR_SUB)
            label = tk.Label(row, text=lang["native"], bg=COLOR_BG,
                             fg=COLOR_INK if selected else COLOR_SUB,
                             font=(FONT_FAMILY, 10, "bold" if selected else "normal"),
                             cursor="hand2")
            label.pack(side=tk.LEFT, anchor=tk.W)
            meta = tk.Label(row, text=f"{count}", bg=COLOR_BG, fg=COLOR_SUB,
                            font=(FONT_FAMILY, 9))
            meta.pack(side=tk.RIGHT, anchor=tk.E)

            def _pick(_event, b=lid) -> str:
                self._select_bundle(b)
                self._close_popup()
                return "break"

            for widget in (row, dot, label, meta):
                widget.bind("<Button-1>", _pick)
        self._layout_popup()

    # ---- 目标探测 ----

    def _compat_message(self, status: compat.CompatStatus) -> str:
        """按兼容等级生成本地化提示文案。"""
        if status.level == compat.CompatLevel.MATCHED:
            return self.t("compat_matched", v=status.detected_version)
        if status.level == compat.CompatLevel.VERSION_MISMATCH:
            return self.t(
                "compat_version_mismatch",
                v=status.detected_version, list=status.target_version,
            )
        if status.level == compat.CompatLevel.HASH_MISMATCH:
            return self.t("compat_hash_mismatch")
        return self.t("compat_unknown")

    def _refresh_target(self) -> None:
        self.target = find_first()
        if self.target is None:
            self.target_path_var.set("")
            self.compat_var.set("")
            self._refresh_status_label()
            return

        self.target_path_var.set(str(self.target.exe_path))
        status = compat.check_target(self.target)
        color = COLOR_WARN if status.level in (
            compat.CompatLevel.VERSION_MISMATCH, compat.CompatLevel.HASH_MISMATCH
        ) else COLOR_SUB
        self.compat_var.set(self.t("compat_line", v=status.detected_version, m=self._compat_message(status)))
        self.compat_label.configure(foreground=color)
        self._sync_summary()
        self._refresh_status_label()

    def _refresh_status_label(self) -> None:
        if self.target is None:
            self.status_var.set("")
            self.plain_btn.set_enabled(False)
            return
        self.status_var.set(self.t("status_original"))
        self.status_label.configure(fg=COLOR_SUB)
        self.plain_btn.set_enabled(True)

    def _browse_target(self) -> None:
        path = filedialog.askopenfilename(
            title="GitHub Copilot",
            filetypes=[(self.t("filter_exe"), "*.exe"), (self.t("filter_all"), "*.*")],
        )
        if not path:
            return
        candidate = Path(path)
        if not candidate.is_file():
            messagebox.showerror(self.t("invalid_path_title"), self.t("invalid_path_msg"))
            return
        self.target = TargetApp(
            exe_path=candidate,
            install_dir=candidate.parent,
            display_name="GitHub Copilot",
            version="",
            size_bytes=candidate.stat().st_size,
            sha256=sha256_file(candidate),
            source="manual",
        )
        self._refresh_target()
        self._refresh_nav()

    # ---- 语言包 ----

    def _refresh_lang_options(self) -> None:
        self.lang_dots: List[Tuple[tk.Canvas, str]] = []
        self._refresh_lang_button_bundle()
        self._on_lang_change()

    def _select_bundle(self, bid: str) -> None:
        self._lang_var().set(bid)
        self._on_lang_change()

    def _lang_var(self) -> tk.StringVar:
        if not hasattr(self, "_selected_var"):
            self._selected_var = tk.StringVar(value=self.selected_bundle_id or "")
        return self._selected_var

    def _status_label(self, status: str) -> str:
        mapped = {"draft": "status_draft", "stable": "status_stable"}.get(status.lower())
        return self.t(mapped) if mapped else status

    def _on_lang_change(self) -> None:
        self.selected_bundle_id = self._lang_var().get() or self.selected_bundle_id
        bundle = self._current_bundle()
        native = next(
            (lang["native"] for lang in ui_i18n.TARGET_LANGUAGES
             if lang["id"] == self.selected_bundle_id),
            self.selected_bundle_id,
        )
        count = bundle.size if bundle else 0
        self.lang_meta_var.set(self.t("summary_bundle", n=native, size=count))
        self._refresh_lang_button_bundle()
        self._sync_summary()

    def _current_bundle(self) -> Optional[LanguageBundle]:
        if not self.selected_bundle_id:
            return None
        return self.bundles.get(self.selected_bundle_id)

    # ---- 摘要 ----

    def _sync_summary(self) -> None:
        target = self.target
        bundle = self._current_bundle()
        if target is None or bundle is None:
            self.summary_var.set("")
            return
        status = compat.check_target(target)
        native = next(
            (lang["native"] for lang in ui_i18n.TARGET_LANGUAGES
             if lang["id"] == self.selected_bundle_id),
            self.selected_bundle_id,
        )
        count = bundle.size if bundle else 0
        lines = [
            self.t("summary_target", p=target.exe_path),
            self.t("summary_version", v=status.detected_version, m=self._compat_message(status)),
            self.t("summary_bundle", n=native, size=count),
        ]
        self.summary_var.set("\n".join(lines))

    # ---- 日志与进度（线程安全） ----

    def _log(self, text: str) -> None:
        self._ui_queue.put(f"LOG|{text}")

    def _progress(self, percent: float) -> None:
        self._ui_queue.put(f"PROGRESS|{percent:.1f}")

    def _drain_queue(self) -> None:
        try:
            while True:
                item = self._ui_queue.get_nowait()
                kind, _, payload = item.partition("|")
                if kind == "LOG":
                    self._append_log(payload)
                elif kind == "PROGRESS":
                    self.progress["value"] = float(payload)
                elif kind == "ASK":
                    title, _, question = payload.partition("|")
                    answer = messagebox.askyesno(title, question)
                    self._result_queue.put(bool(answer))
                elif kind == "MSG":
                    msg_kind, _, body = payload.partition("|")
                    title = self.t("msg_title")
                    if msg_kind == "error":
                        messagebox.showerror(title, body)
                    elif msg_kind == "warning":
                        messagebox.showwarning(title, body)
                    else:
                        messagebox.showinfo(title, body)
                elif kind == "RESULT":
                    self.result_var.set(payload)
                elif kind == "DONE":
                    self._set_busy(False)
                    self._refresh_nav()
        except queue.Empty:
            pass
        self.after(120, self._drain_queue)

    def _ask_yesno(self, title: str, question: str) -> bool:
        self._ui_queue.put(f"ASK|{title}|{question}")
        return self._result_queue.get()

    def _post_msg(self, kind: str, body: str) -> None:
        self._ui_queue.put(f"MSG|{kind}|{body}")

    def _append_log(self, text: str) -> None:
        self.log_box.configure(state=tk.NORMAL)
        self.log_box.insert(tk.END, text + "\n")
        self.log_box.see(tk.END)
        self.log_box.configure(state=tk.DISABLED)

    def _set_busy(self, busy: bool) -> None:
        self._busy = busy
        state = tk.DISABLED if busy else tk.NORMAL
        self.next_btn.set_enabled(not busy)
        self.back_btn.set_enabled(not busy)

    # ---- 执行补丁 ----

    def _start_patch(self) -> None:
        target = self.target
        bundle = self._current_bundle()
        if target is None or bundle is None:
            return

        status = compat.check_target(target)
        if status.level == compat.CompatLevel.VERSION_MISMATCH:
            if not messagebox.askyesno(
                self.t("version_mismatch_title"),
                self.t("version_mismatch_msg", msg=self._compat_message(status)),
            ):
                return
        elif status.level == compat.CompatLevel.UNKNOWN:
            if not messagebox.askyesno(
                self.t("unknown_title"),
                self.t("unknown_msg", msg=self._compat_message(status)),
            ):
                return

        if is_running(target.exe_path):
            messagebox.showerror(self.t("running"), self.t("running_msg"))
            return

        self._show_step(3)
        self._set_busy(True)
        self._clear_log()
        self._log(self.t("launch_wait"))
        threading.Thread(
            target=self._run_launch, args=(target, bundle), daemon=True,
        ).start()

    def _run_launch(self, target: TargetApp, bundle: LanguageBundle) -> None:
        try:
            translator = TranslatorService(self.selected_bundle_id)
            result = launcher.launch(target, bundle, translator, inject=True)
            self.session = result
            self._progress(100 if result.injected else 0)
            self._report_result(result)
        except Exception as exc:  # noqa: BLE001 - 界面层兜底展示
            self._log(self.t("error_log", e=exc))
            self._log(traceback.format_exc())
            self._post_msg("error", self.t("patch_failed", e=exc))
        finally:
            self._ui_queue.put("DONE|")

    def _report_result(self, result: launcher.LaunchSession) -> None:
        if result.injected:
            self._log(self.t(
                "launch_done", strings=result.strings,
                sec=f"{result.elapsed_seconds:.1f}",
            ))
            if result.translator is not None:
                stats = result.translator.stats()
                self._log(self.t("cache_stats", cached=stats["cached"], online=stats["online"]))
            self._ui_queue.put("RESULT|" + self.t(
                "result_injected", strings=result.strings,
                sec=f"{result.elapsed_seconds:.1f}",
            ))
        else:
            detail = result.error or result.message
            self._log(self.t("launch_failed", e=detail))
            self._ui_queue.put("RESULT|" + self.t("result_failed"))

    # ---- 原版启动与目录 ----

    def _on_launch_plain(self) -> None:
        if self._busy or self.target is None:
            return
        target = self.target

        def worker() -> None:
            result = launcher.launch(target, None, None, inject=False)
            self._log(self.t("result_plain", pid=result.pid))
            if result.error:
                self._post_msg("error", self.t("launch_failed", e=result.error))

        threading.Thread(target=worker, daemon=True).start()

    def _open_data_dir(self) -> None:
        data_dir().mkdir(parents=True, exist_ok=True)
        os.startfile(data_dir())  # type: ignore[attr-defined]

    def _clear_log(self) -> None:
        self.log_box.configure(state=tk.NORMAL)
        self.log_box.delete("1.0", tk.END)
        self.log_box.configure(state=tk.DISABLED)
        self.progress["value"] = 0
        self.result_var.set("")


def run() -> None:
    """启动图形界面；重复启动时唤醒已有窗口并退出。"""
    from ..core import process_lock

    exe_name = Path(sys.executable).name if getattr(sys, "frozen", False) else Path(sys.argv[0]).name
    if not process_lock.acquire_single_instance("CopilotL10n-SingleInstance") \
            or process_lock.another_instance_running(exe_name):
        process_lock.bring_window_to_front("CopilotL10n")
        return
    app = L10nApp()
    app.mainloop()


if __name__ == "__main__":
    run()
