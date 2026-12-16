# -*- coding: utf-8 -*-
"""运行时注入启动器（词典 + 在线翻译兜底）。

本模块不改动原程序、不生成整包副本：以附加 WebView2 调试参数启动目标
程序，通过 Chrome DevTools Protocol 连接页面，先注入静态语言包词典；
未收录的界面文本由页面侧收集到待译队列，后台监听线程取出后交在线
翻译服务回写译文，并跟随动态渲染持续生效。

注入仅在经本启动器拉起的实例中生效；直接双击原程序图标打开的实例不会
经过本通道，因此不含注入译文。
"""

from __future__ import annotations

import json
import os
import socket
import subprocess
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .app_detect import TargetApp
from .locale_bundle import LanguageBundle
from .translator import TranslatorService

#: CDP 监听地址。
CDP_HOST = "127.0.0.1"
#: 起始调试端口，被占用时依次向后递增。
BASE_PORT = 9222
#: 端口探测上限。
MAX_PORT_ATTEMPTS = 10
#: 等待页面调试目标出现的超时（秒）。
WAIT_PAGE_TIMEOUT = 20.0
#: CDP 目标轮询间隔（秒）。
POLL_INTERVAL = 0.4
#: 监听线程轮询待译队列的间隔（秒）。
WATCH_INTERVAL = 0.6
#: 单轮送翻的最大条数，避免大批量阻塞导致首批译文迟迟无法回写。
ONLINE_BATCH_SIZE = 10
#: 单条待译文本的长度上限，过长段落交在线接口意义不大且易超时。
MAX_PENDING_LENGTH = 400
#: 参与静态词典查找的长度上限；设置页说明句可达数百字符，不能因入队上限被跳过。
MAX_LOOKUP_LENGTH = 2000
#: 待译队列上限，超出后不再收集，避免无限堆积。
MAX_PENDING_ITEMS = 1200
#: 单次重扫耗时超过该毫秒数记为一次「慢扫描」。
SLOW_APPLY_MS = 800.0
#: 连续慢扫描次数达到该值即停止观察，优先保住界面可操作。
MAX_SLOW_RUNS = 5

#: 各目标语言「已是译文」的字符范围，命中即不再送翻，防止把译文再当原文翻译。
#: 拉丁字母语言（法/德/西）与原文同形，无法靠字符区分，沿用默认兜底规则。
_TARGET_CHAR_RANGES = {
    "zh-CN": r"\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff",
    "zh-TW": r"\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff",
    "ja-JP": r"\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff",
    "ko-KR": r"\u1100-\u11ff\u3130-\u318f\uac00-\ud7af",
    "ru-RU": r"\u0400-\u04ff\u0500-\u052f",
}

#: 拖拽排序的无障碍提示是一整段文本，按目标语言整体替换。
_DRAG_HINTS = {
    "zh-CN": "要拖动项目，请按空格键。拖动过程中用方向键移动，再按一次空格放置，按 Esc 取消。",
    "zh-TW": "要拖曳項目，請按空格鍵。拖曳過程中使用方向鍵移動，再按一次空格放置，按 Esc 取消。",
    "ja-JP": "項目をドラッグするにはスペースキーを押します。移動は方向キー、配置はもう一度スペースキー、取り消しは Esc です。",
    "ko-KR": "항목을 드래그하려면 스페이스 바를 누르세요. 이동은 방향키, 배치는 스페이스 바를 한 번 더, 취소는 Esc입니다.",
    "ru-RU": "Чтобы перетащить элемент, нажмите пробел. Перемещайте его стрелками, повторное нажатие пробела закрепляет, Esc — отмена.",
    "fr-FR": "Pour déplacer un élément, appuyez sur la barre d'espace. Déplacez-le avec les flèches, confirmez avec la barre d'espace, Esc pour annuler.",
    "de-DE": "Zum Ziehen eines Elements die Leertaste drücken. Mit den Pfeiltasten verschieben, erneut Leertaste zum Platzieren, Esc zum Abbrechen.",
    "es-ES": "Para arrastrar un elemento, pulsa la barra espaciadora. Muévelo con las flechas, confirma con la barra espaciadora y Esc para cancelar.",
}


@dataclass
class LaunchSession:
    """一次启动注入的会话，持有后台监听线程与翻译服务。"""

    pid: Optional[int]
    port: int
    injected: bool
    strings: int
    elapsed_seconds: float
    message: str
    translator: Optional[TranslatorService] = None
    error: Optional[str] = None
    stop_flag: threading.Event = field(default_factory=threading.Event)
    thread: Optional[threading.Thread] = None

    def stop(self) -> None:
        """通知监听线程退出；不主动终止目标程序。"""
        self.stop_flag.set()


def _find_free_port(start: int) -> int:
    """从 ``start`` 起寻找一个本机可绑定的 TCP 端口。"""
    for port in range(start, start + MAX_PORT_ATTEMPTS):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind((CDP_HOST, port))
                return port
            except OSError:
                continue
    return start


def _cdp_targets(port: int) -> List[dict]:
    """读取 CDP 目标列表。"""
    url = f"http://{CDP_HOST}:{port}/json"
    with urllib.request.urlopen(url, timeout=3) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _running_pids(exe_name: str) -> List[int]:
    """返回同名进程的 PID 列表；查询失败按「未运行」处理。

    目标程序是单实例应用，已有实例在跑时再次启动只会把旧窗口调到前台，
    不会新建调试端口，因此必须提前拦下并明确提示，而不是空等超时。
    """
    if not exe_name:
        return []
    try:
        completed = subprocess.run(
            ["tasklist", "/FI", f"IMAGENAME eq {exe_name}", "/FO", "CSV", "/NH"],
            capture_output=True,
            timeout=10,
            creationflags=0x08000000,  # CREATE_NO_WINDOW，避免闪出控制台
        )
    except (OSError, subprocess.SubprocessError):
        return []

    # tasklist 按系统 ANSI 代码页（中文 Windows 为 936）输出，不能按 UTF-8 解码。
    raw = completed.stdout or b""
    try:
        output = raw.decode("mbcs", errors="replace")
    except (LookupError, UnicodeDecodeError):
        output = raw.decode("utf-8", errors="replace")

    pids: List[int] = []
    for line in output.splitlines():
        parts = [part.strip().strip('"') for part in line.split('","')]
        if len(parts) < 2:
            continue
        if parts[0].lower() != exe_name.lower():
            continue
        try:
            pids.append(int(parts[1]))
        except ValueError:
            continue
    return pids


def _build_inject_script(dictionary: Dict[str, str], lang: str = "zh-CN") -> str:
    """构造注入页面的脚本：词典 + 待译队列 + 动态监听。

    写回规则有三条硬约束，缺一即会把页面主线程拖死：

    * 译文与原文完全相同（同文映射）时绝不写回——给文本节点赋值本身就会
      触发变更回调，无变化的写入会形成「回调 → 重扫 → 再写」的死循环；
    * 重扫期间先断开观察器，结束后再重新挂上，切断自身写入触发的回调链；
    * 变更回调做帧级合并，避免一次渲染抖动引发多次全树遍历。
    """
    dict_json = json.dumps(dictionary, ensure_ascii=False)
    target_re = _TARGET_CHAR_RANGES.get(lang, _TARGET_CHAR_RANGES["zh-CN"])
    drag_hint = json.dumps(_DRAG_HINTS.get(lang, _DRAG_HINTS["zh-CN"]), ensure_ascii=False)
    return r"""
(function () {
  if (window.__l10nInjected) return;
  window.__l10nInjected = true;

  var DICT = __DICT__;
  var TARGET_RE = new RegExp("[__TARGET_RE__]");
  var L = (window.__l10n = window.__l10n || {});
  L.pending = L.pending || [];
  L.translated = L.translated || {};
  L.seen = L.seen || {};

  // 大小写不敏感回退映射：页面标签大小写不一时仍命中静态译文。
  var DICT_LOWER = {};
  Object.keys(DICT).forEach(function (k) { DICT_LOWER[k.toLowerCase()] = DICT[k]; });

  var SKIP_TAGS = { SCRIPT: 1, STYLE: 1, TEXTAREA: 1, INPUT: 1, NOSCRIPT: 1 };
  // 纯空白 / 纯标点符号 / 纯数字：既没有翻译价值，也不会是词典键。
  var TRIVIAL = /^[\s\p{P}\p{S}\p{N}]+$/u;
  var URLISH = /^(?:https?:\/\/|www\.)\S+$/i;
  // 路径、仓库坐标、用户名、代码片段、纯域名一律原样保留。
  var CODEISH = /^(?:[A-Za-z]:[\\/]|\/[\w.|/-]+$|%[^%\s]+%$|@[\w.-]+$|[\w.-]+\/[\w.-]+$|[a-z0-9-]+(?:\.[a-z0-9-]+)+$)/i;
  // 纯数值段（100%、17 天里的数字）：控件标签里原样保留。
  var NUMERIC = /^[\d.,%+\-\s]+$/;

  // 无障碍标签与提示常以「动作 + 对象」组合出现，产品名保留原文，只译动作部分。
  var ATTRS = ["aria-label", "placeholder", "title", "alt"];
  // 纯快捷键值（Ctrl + B、Shift + Tab）没有可译内容，但要放过「Ctrl + K, edit shortcut for X」这类带说明的组合。
  var KEY_NAMES = /^(?:Ctrl|Control|Alt|Shift|Command|Meta|Option|Cmd|⌘|Tab|Enter|Return|Esc|Escape|Space|Spacebar|Backspace|Delete|Del|Insert|Home|End|Page\s?Up|Page\s?Down|PrtSc|F\d{1,2}|Arrow\s?(?:Up|Down|Left|Right)|Up|Down|Left|Right|Comma|Period|Slash|Backslash|Backtick|Apostrophe|Quote|Semicolon|Dash|Minus|Plus|Equal|Bracket(?:Left|Right)|Left Bracket|Right Bracket|Left Arrow|Right Arrow|Up Arrow|Down Arrow)$/i;
  var MODIFIER_RE = /(?:Ctrl|Control|Alt|Shift|Command|Meta|Option|Cmd|⌘)/i;
  function isControlOnly(value) {
    if (!MODIFIER_RE.test(value)) return false;
    var parts = value.split(/\s*\+\s*/);
    for (var i = 0; i < parts.length; i++) {
      if (!KEY_NAMES.test(parts[i].trim())) return false;
    }
    return true;
  }
  var SHORTCUT = /^(.+?),\s*((?:Ctrl|Control|Alt|Shift|Command|Meta|Option|Cmd|⌘)\b[\s\S]*)$/;

  // 词典没有的组合文案：先译其中的活动对象，再套用固定句式。
  function tr(word) {
    var hit = DICT[word];
    if (hit !== undefined) return hit;
    hit = DICT_LOWER[String(word).toLowerCase()];
    return hit === undefined ? word : hit;
  }

  // 「December 14, 2026, at 9:30 PM」本机时间戳按中文习惯重排。
  var MONTHS = {
    January: "1月", February: "2月", March: "3月", April: "4月", May: "5月", June: "6月",
    July: "7月", August: "8月", September: "9月", October: "10月", November: "11月", December: "12月"
  };
  function localizeDate(text) {
    var m = /^([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})(?:,?\s*at\s*(\d{1,2}):(\d{2})\s*([AaPp][Mm]))?\.?$/.exec(text.trim());
    if (!m || !MONTHS[m[1]]) return null;
    var out = m[3] + "年" + MONTHS[m[1]] + m[2] + "日";
    if (m[4]) {
      var hour = parseInt(m[4], 10);
      var ap = m[6].toUpperCase();
      if (ap === "PM" && hour < 12) hour += 12;
      if (ap === "AM" && hour === 12) hour = 0;
      out += " " + (hour < 10 ? "0" + hour : hour) + ":" + m[5];
    }
    return out;
  }

  var PATTERNS = [
    [/^(.+), view details$/i, "$1，查看详情"],
    [/^(.+), view skill$/i, "$1，查看技能"],
    [/^(.+), open user menu$/i, "$1，打开用户菜单"],
    [/^Connect (.+)$/i, "连接 $1"],
    [/^Add canvas: (.+)$/i, "添加画布：$1"],
    [/^Add server: (.+)$/i, "添加服务器：$1"],
    [/^Add skill: (.+)$/i, "添加技能：$1"],
    [/^Add plugin: (.+)$/i, "添加插件：$1"],
    [/^Enable: (.+)$/i, "启用：$1"],
    [/^New session for (.+)$/i, "为 $1 新建会话"],
    [/^(.+), new session$/i, "$1，新建会话"],
    [/^Actions for (.+)$/i, "$1 的操作"],
    [/^New automation, (.+)$/i, "新建自动化，$1"],
    [/^(.+) skill$/i, function (all, name) { return tr(name) + " 技能"; }],
    [/^(.+?), edit shortcut for (.+)$/i, function (all, keys, name) { return tr(name) + "（快捷键 " + keys + "）"; }],
    [/^Edit (.+?) shortcut$/i, function (all, name) { return "编辑「" + tr(name) + "」的快捷键"; }],
    [/^Edit shortcut for (.+)$/i, function (all, name) { return "编辑「" + tr(name) + "」的快捷键"; }],
    [/^Assign shortcut for (.+)$/i, function (all, name) { return "为「" + tr(name) + "」分配快捷键"; }],
    [/^Configure (.+)$/i, function (all, name) { return "配置" + tr(name); }],
    [/^Download (.+?) \((.+)\)$/i,
      function (all, name, lang) { return "下载 " + name + "（" + tr(lang) + "）"; }],
    [/^Learn more about (.+?)\.? Opens in a new browser tab\.?$/i,
      function (all, topic) { return "了解" + tr(topic.replace(/\.$/, "")) + "；将在浏览器新标签页中打开。"; }],
    [/^(.+?)\. Opens in a new browser tab\.?$/i,
      function (all, label) { return tr(label) + "；将在浏览器新标签页中打开。"; }],
    [/^Account actions, (.+)$/i, function (all, who) { return "账户操作：" + who; }],
    [/^Connected, (.+)$/i, function (all, who) { return "已连接，" + tr(who); }],
    [/^Provided by the GitHub account (.+?) on (.+)$/i,
      function (all, who, where) { return "由 " + where + " 上的 GitHub 账户 " + who + " 提供"; }],
    [/^resets in (.+)$/i, function (all, span) { return span + "后重置"; }],
    [/^(\d+) plugins?(?: · (.+))?$/i,
      function (all, count, host) { return count + " 个插件" + (host ? " · " + host : ""); }],
    [/^(\d+) skills?(?: · (.+))?$/i,
      function (all, count, host) { return count + " 个技能" + (host ? " · " + host : ""); }],
    [/^Chat messages quota: (.+?) used$/i, "聊天消息额度：已用 $1"],
    [/^(\d+)% quota used$/i, "已用 $1% 额度"],
    [/^Search (\d+) skills…?$/i, "搜索 $1 个技能"],
    [/^Search (\d+) palettes…?$/i, "搜索 $1 套配色"],
    [/^Search (\d+) (?:results|items|matches)$/i, "搜索到 $1 项"],
    [/^Up to date\. Last checked on (.+?)\.?$/i,
      function (all, when) {
        var d = localizeDate(when.replace(/\.$/, ""));
        return "已是最新版本，上次检查于 " + (d || when.replace(/\.$/, ""));
      }],
    [/^Last checked on (.+?)\.?$/i,
      function (all, when) {
        var d = localizeDate(when.replace(/\.$/, ""));
        return "上次检查于 " + (d || when.replace(/\.$/, ""));
      }],
    [/^Not installed · (.+)$/i, "未安装 · $1"],
    [/^(.+), open$/i, "$1，打开"],
    [/^(\d+) sessions?$/i, "$1 个会话"]
  ];

  // 集成目录描述的固定子句：整段无法整句匹配时，按子句逐条替换，
  // 产品名与 URL 原样保留，只译出接入方式、登录与了解更多等固定措辞。
  var CLAUSE_RULES = [
    [/Uses ([\w .'\-]+)'s? MCP server at (\S+?)\.?(?=\s|$)/, "通过 $1 的 MCP 服务器（$2）接入；"],
    [/Uses ([\w'.\-]+(?: [\w'.\-]+)*?) (Remote MCP server|connector) through Connector Gateway\.?/, "通过连接器网关接入 $1。"],
    [/GitHub handles sign-in\.?/, "GitHub 负责登录。"],
    [/Learn more: (\S+?)\.?(?=\s|$)/, "了解更多：$1"]
  ];

  function applyClauses(text) {
    var out = text;
    for (var ci = 0; ci < CLAUSE_RULES.length; ci++) {
      out = out.replace(CLAUSE_RULES[ci][0], CLAUSE_RULES[ci][1]);
    }
    // 模板子句替换后，剩余英文句子逐句查静态词典，命中即替换为译文。
    out = out.split(/(?<=\.)\s+/).map(function (sent) {
      var hit = lookup(sent.trim());
      return hit !== undefined ? hit : sent;
    }).join(" ");
    return out;
  }

  // 多行无障碍提示是整段渲染的单个文本节点，按前缀整体替换。
  var TEXT_PATTERNS = [[/^To pick up a draggable item[\s\S]*$/, __DRAG_HINT__]];

  var observer = null;
  var applying = false;
  var scheduled = false;
  var halted = false;
  var slowRuns = 0;

  function inSkipped(node) {
    var el = node.parentElement;
    while (el) {
      if (SKIP_TAGS[el.tagName]) return true;
      el = el.parentElement;
    }
    return false;
  }

  function lookup(key) {
    var hit = DICT[key];
    if (hit !== undefined) return hit;
    return DICT_LOWER[key.toLowerCase()];
  }

  // 静态词典 → 组合规则 → 页面已获译文，三级回退。
  // 规则排在在线译文之前：早期被接口原样返回的条目会挡住更准确的结构化译文。
  function translatePlain(value) {
    var hit = lookup(value);
    if (hit !== undefined) return hit;
    // 菜单项常以省略号收尾，原文有…与...两种写法，按主体词查表后补回省略号。
    var ell = /^(.+?)(…|\.\.\.)$/.exec(value);
    if (ell) {
      var body = lookup(ell[1]);
      if (body !== undefined && body !== ell[1]) return body + "…";
    }
    for (var i = 0; i < PATTERNS.length; i++) {
      if (PATTERNS[i][0].test(value)) {
        return value.replace(PATTERNS[i][0], PATTERNS[i][1]);
      }
    }
    var claused = applyClauses(value);
    if (claused !== value) return claused;
    return L.translated[value];
  }

  // 属性值在三级回退之后再拆「标题, 快捷键」与「标题, 取值」两段。
  function translateAttr(value, depth) {
    var hit = translatePlain(value);
    if (hit !== undefined) return hit;
    if ((depth || 0) >= 2) return undefined;
    var m = SHORTCUT.exec(value);
    if (m) {
      var head = translateAttr(m[1], (depth || 0) + 1);
      if (head !== undefined && head !== m[1]) return head + "，" + m[2];
    }
    // 「标题, 取值」的控件标签：两段都有译文（纯快捷键原样保留）才拼接。
    var parts = value.split(", ");
    if (parts.length > 1) {
      var outs = [], allOk = true;
      for (var pi = 0; pi < parts.length; pi++) {
        var seg = parts[pi];
        var segTr = translateAttr(seg, (depth || 0) + 1);
        if (segTr === undefined && (isControlOnly(seg) || NUMERIC.test(seg))) segTr = seg;
        if (segTr === undefined) { allOk = false; break; }
        outs.push(segTr);
      }
      if (allOk && outs.length === parts.length) return outs.join("，");
    }
    return undefined;
  }

  function enqueue(key) {
    if (!L.seen[key] && L.pending.length < __MAX_ITEMS__) {
      L.seen[key] = 1;
      L.pending.push(key);
    }
  }

  function applyAttrs() {
    var nodes = document.body.querySelectorAll("[aria-label],[placeholder],[title],[alt]");
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      for (var j = 0; j < ATTRS.length; j++) {
        var name = ATTRS[j];
        var raw = el.getAttribute(name);
        if (!raw) continue;
        var key = raw.trim();
        if (!key || key.length > __MAX_LEN__) continue;
        if (TRIVIAL.test(key) || URLISH.test(key) || CODEISH.test(key) || TARGET_RE.test(key)) continue;
        if (isControlOnly(key)) continue;
        var fixed = translateAttr(key, 0);
        if (fixed === undefined) {
          enqueue(key);
          continue;
        }
        if (fixed === raw || fixed === key) continue;
        el.setAttribute(name, fixed);
      }
    }
  }

  function apply() {
    if (halted || applying || !document.body) return;
    applying = true;
    if (observer) observer.disconnect();
    var started = (window.performance || Date).now();
    try {
      var walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
      var node;
      while ((node = walker.nextNode())) {
        if (inSkipped(node)) continue;
        var raw = node.nodeValue || "";
        var key = raw.trim();
        if (!key) continue;
        if (key.length > __MAX_LOOKUP__) continue;
        if (key.length < 2 && !lookup(key)) continue;
        if (TRIVIAL.test(key)) continue;
        if (URLISH.test(key)) continue;
        if (CODEISH.test(key)) continue;
        if (isControlOnly(key)) continue;
        if (TARGET_RE.test(key)) continue;

        var fixed = translatePlain(key);
        if (fixed === undefined) {
          for (var ti = 0; ti < TEXT_PATTERNS.length; ti++) {
            if (TEXT_PATTERNS[ti][0].test(key)) {
              fixed = key.replace(TEXT_PATTERNS[ti][0], TEXT_PATTERNS[ti][1]);
              break;
            }
          }
        }
        if (fixed === undefined) {
          if (key.length <= __MAX_LEN__) enqueue(key);
          continue;
        }
        // 值没变就不写：无变化的赋值同样会触发 characterData 回调。
        if (fixed === raw || fixed === key) continue;
        node.nodeValue = raw.split(key).join(fixed);
      }
      applyAttrs();
    } catch (err) {
      // 单次遍历异常不中断后续监听。
    } finally {
      var cost = ((window.performance || Date).now()) - started;
      // 看门狗：连续多次重扫耗时异常，说明页面文本量超出预期，主动停手。
      slowRuns = cost > __SLOW_MS__ ? slowRuns + 1 : 0;
      if (slowRuns >= __MAX_SLOW__) {
        halted = true;
        if (observer) observer.disconnect();
      } else if (observer) {
        observe();
      }
      applying = false;
    }
  }

  function schedule() {
    if (scheduled || halted) return;
    scheduled = true;
    var raf = window.requestAnimationFrame || function (fn) { return setTimeout(fn, 16); };
    raf(function () {
      scheduled = false;
      apply();
    });
  }

  function observe() {
    if (!document.body || halted) return;
    observer.observe(document.body, {
      childList: true, subtree: true, characterData: true,
      attributes: true, attributeFilter: ATTRS,
    });
  }

  function mount() {
    apply();
    observe();
  }

  observer = new MutationObserver(schedule);

  if (document.body) {
    mount();
  } else {
    document.addEventListener("DOMContentLoaded", mount);
    window.addEventListener("load", mount);
  }

  window.__l10nApply = apply;
})();
""".replace("__DICT__", dict_json).replace("__TARGET_RE__", target_re).replace(
        "__MAX_LEN__", str(MAX_PENDING_LENGTH)
    ).replace("__MAX_LOOKUP__", str(MAX_LOOKUP_LENGTH)).replace(
        "__MAX_ITEMS__", str(MAX_PENDING_ITEMS)).replace(
        "__SLOW_MS__", str(SLOW_APPLY_MS)
    ).replace("__MAX_SLOW__", str(MAX_SLOW_RUNS)).replace("__DRAG_HINT__", drag_hint)


class _CdpChannel:
    """保持一条 CDP WebSocket 连接，提供求值与脚本注入。"""

    def __init__(self, ws) -> None:
        import websocket  # websocket-client

        self._ws = ws
        self._id = 0

    def _next_id(self) -> int:
        self._id += 1
        return self._id

    def send(self, method: str, params: Optional[dict] = None) -> dict:
        self._ws.send(json.dumps({"id": self._next_id(), "method": method, "params": params or {}}))
        while True:
            msg = json.loads(self._ws.recv())
            if msg.get("id") == self._id:
                return msg

    def eval_expr(self, expression: str) -> Optional[object]:
        """在当前页面执行表达式并返回结果值；异常返回 ``None``。"""
        self._ws.send(json.dumps({
            "id": self._next_id(), "method": "Runtime.evaluate",
            "params": {"expression": expression, "returnByValue": True},
        }))
        while True:
            msg = json.loads(self._ws.recv())
            if msg.get("id") == self._id:
                result = msg.get("result", {})
                if "exceptionDetails" in result:
                    return None
                return result.get("result", {}).get("value")

    def close(self) -> None:
        try:
            self._ws.close()
        except Exception:  # noqa: BLE001 - 关闭忽略异常
            pass


def _connect_channel(port: int) -> _CdpChannel:
    """等待页面就绪并建立持久 CDP 连接。"""
    import websocket  # websocket-client

    deadline = time.monotonic() + WAIT_PAGE_TIMEOUT
    page: Optional[dict] = None
    while time.monotonic() < deadline:
        try:
            targets = _cdp_targets(port)
            page = next((t for t in targets if t.get("type") == "page"), None)
            if page is not None:
                break
        except (urllib.error.URLError, TimeoutError, OSError):
            page = None
        time.sleep(POLL_INTERVAL)

    if page is None:
        raise RuntimeError("等待页面调试目标超时，未能建立注入通道。")

    ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=10)
    channel = _CdpChannel(ws)

    # 等待主文档上下文就绪：body 已挂载且解析进入 interactive/complete。
    ready_deadline = time.monotonic() + WAIT_PAGE_TIMEOUT
    while time.monotonic() < ready_deadline:
        state = channel.eval_expr("JSON.stringify({r: document.readyState, b: !!document.body})")
        if state:
            try:
                parsed = json.loads(state)
            except (TypeError, ValueError):
                parsed = {}
            if parsed.get("b") and parsed.get("r") in ("interactive", "complete"):
                break
        time.sleep(POLL_INTERVAL)

    return channel


def _inject(channel: _CdpChannel, dictionary: Dict[str, str], lang: str = "zh-CN") -> bool:
    """注入脚本并复查防重复标记，返回是否生效。"""
    source = _build_inject_script(dictionary, lang)
    channel.send("Page.addScriptToEvaluateOnNewDocument", {"source": source})

    injected = False
    for _ in range(3):
        channel.send("Runtime.evaluate", {"expression": source, "returnByValue": True})
        if channel.eval_expr("window.__l10nInjected === true") is True:
            injected = True
            break
        time.sleep(POLL_INTERVAL)
    return injected


def _watch_session(session: LaunchSession, channel: _CdpChannel) -> None:
    """后台线程：分批取待译队列，翻译后回写页面并跟随动态渲染。"""
    translator = session.translator
    while not session.stop_flag.is_set():
        try:
            pending_raw = channel.eval_expr("JSON.stringify(window.__l10n.pending || [])")
            pending: List[str] = json.loads(pending_raw) if pending_raw else []
            pending = [p for p in pending if isinstance(p, str) and p.strip()]
            if pending and translator is not None:
                batch = pending[:ONLINE_BATCH_SIZE]
                mapping = translator.translate_many(batch)
                batch_json = json.dumps(batch, ensure_ascii=False)
                mapping_json = json.dumps(mapping, ensure_ascii=False)
                channel.eval_expr(
                    "var BATCH = " + batch_json + ";"
                    "var M = " + mapping_json + ";"
                    "Object.assign(window.__l10n.translated, M);"
                    "var done = {};"
                    "BATCH.forEach(function (k) { done[k] = 1; });"
                    "window.__l10n.pending = window.__l10n.pending.filter(function (k) { return !done[k]; });"
                    "window.__l10nApply();"
                )
            else:
                session.stop_flag.wait(WATCH_INTERVAL)
        except Exception:  # noqa: BLE001 - 连接断开即退出监听
            break
    channel.close()


def launch(
    target: TargetApp,
    bundle: Optional[LanguageBundle] = None,
    translator: Optional[TranslatorService] = None,
    *,
    inject: bool = True,
) -> LaunchSession:
    """启动目标程序并按需注入词典与在线翻译兜底。

    :param target: 探测到的目标应用。
    :param bundle: 已加载静态语言包；用于提供固定译文。
    :param translator: 在线翻译服务；为空时仅注入静态词典。
    :param inject: 是否注入；为假时仅以原版方式启动。
    """
    started = time.monotonic()

    # 单实例应用：已有实例在跑时直接给出可执行提示，避免空等调试端口超时。
    running = _running_pids(target.exe_path.name)
    if running:
        pid_text = "、".join(str(pid) for pid in running[:3])
        return LaunchSession(
            pid=running[0],
            port=0,
            injected=False,
            strings=0,
            elapsed_seconds=time.monotonic() - started,
            message="目标程序已在运行，未重复启动。",
            error=(
                f"GitHub Copilot 已有实例在运行（PID {pid_text}）。"
                "请先关闭它的窗口（必要时在任务管理器结束该进程）后再启动，译文才能注入。"
            ),
        )

    port = _find_free_port(BASE_PORT)

    env = os.environ.copy()
    if inject:
        env["WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"] = f"--remote-debugging-port={port}"

    proc = subprocess.Popen(
        [str(target.exe_path)],
        cwd=str(target.install_dir),
        env=env,
        close_fds=True,
    )

    if not inject:
        elapsed = time.monotonic() - started
        return LaunchSession(
            pid=proc.pid,
            port=0,
            injected=False,
            strings=0,
            elapsed_seconds=elapsed,
            message="已以原版方式启动。",
        )

    dictionary = dict(bundle.strings) if bundle is not None else {}
    lang = bundle.bundle_id if bundle is not None else "zh-CN"
    try:
        channel = _connect_channel(port)
        injected = _inject(channel, dictionary, lang)
        if not injected:
            channel.close()
            raise RuntimeError("词典脚本未能在主页面上下文生效，请重试。")

        elapsed = time.monotonic() - started
        session = LaunchSession(
            pid=proc.pid,
            port=port,
            injected=True,
            strings=len(dictionary),
            elapsed_seconds=elapsed,
            message=f"词典注入成功，已加载 {len(dictionary)} 条译文。",
            translator=translator,
        )
        session.thread = threading.Thread(
            target=_watch_session, args=(session, channel), daemon=True,
        )
        session.thread.start()
        return session
    except Exception as exc:  # noqa: BLE001 - 结果统一封装返回
        elapsed = time.monotonic() - started
        return LaunchSession(
            pid=proc.pid,
            port=port,
            injected=False,
            strings=0,
            elapsed_seconds=elapsed,
            message="词典注入失败，目标程序已启动但未应用译文。",
            error=str(exc),
        )
