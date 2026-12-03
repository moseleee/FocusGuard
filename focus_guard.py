# -*- coding: utf-8 -*-
"""
专注守卫 — 本地专注守卫器
================================================================

一个只看「窗口标题 / 进程名」的专注提醒工具：切到别的软件超过 5 秒，
屏幕中央弹出置顶提醒，把你拉回学习窗口。

核心能力：
  1. 纯本地运行：不截屏、不 OCR、不联网、不上传，没有任何遥测。
  2. 四层判定：自身豁免 -> 聚焦模式 -> 精确白名单 -> 标题/站点内容规则。
  3. 聚焦模式：锁定某一个窗口，离开它就计分心；目标关闭时暂停并提示。
  4. 「这一刻算学习」：误判时一键把当前窗口写进 config.json，越用越准。
  5. 番茄钟（默认关闭）、临时放行、会话标签、我的数据统计、六套主题。
  6. 日志默认脱敏：只记进程名，窗口标题写成 [标题已隐藏]，适合处理敏感材料。

隐私与能力边界（重要）：
  只看窗口标题 / 进程名 / 进程完整路径。无法区分同一网站里的「看网课」
  和「看番剧」——这类误判请用「这一刻算学习」按钮纠正，程序会把规则记住。

运行：
  图形界面：python focus_guard.py        （Windows 建议 pythonw.exe，无黑框）
  自检：    python focus_guard.py --selftest
  限时调试：python focus_guard.py --seconds 30

数据文件（自动生成，均在程序同目录；打包成 EXE 后是 EXE 同目录）：
  config.json      设置、主题、标签、学到的规则（可手改）
  focus_log.csv    分心 / 回归事件流水（Excel 可开）
  sessions.json    「我的数据」里的专注会话记录（可查看 / 编辑 / 删除 / 补录）
  app.log          运行轨迹（pythonw 无控制台，用文件代替 print）
  error.log        未捕获异常（启动崩溃看这里）
"""

import os
import sys
import csv
import json
import time
import re
import copy
import ctypes
import ctypes.wintypes as wt
import datetime
import shutil
import traceback

import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox
from tkinter import ttk
import tempfile
import webbrowser
from html.parser import HTMLParser
import winsound

try:
    from manual import MANUAL_HTML, MANUAL_TITLE
except Exception:            # 说明书模块缺失时软件照常跑，只是说明窗口为空
    MANUAL_HTML, MANUAL_TITLE = "", tr("使用说明")

try:                         # 英文说明书（由 tools/sync_manual.py 一并生成）
    from manual_en import MANUAL_HTML_EN, MANUAL_TITLE_EN
except Exception:
    MANUAL_HTML_EN, MANUAL_TITLE_EN = "", "Focus Guard · Guide"

try:                         # 中英文文案表；缺失时退化为纯中文，界面不受影响
    from i18n import (TAGS as TAGS_BY_LANG, LANG_NAMES, get_lang, is_en,
                      set_lang, theme_label, tr, weekday_label,
                      APP_NAME_ZH, APP_NAME_EN)
except Exception:
    TAGS_BY_LANG = {"zh": ["论文", "复习", "阅读", "尽调"],
                    "en": ["Thesis", "Review", "Reading", "Diligence"]}
    LANG_NAMES = {"zh": "中文", "en": "English"}
    APP_NAME_ZH, APP_NAME_EN = "专注守卫", "Focus Guard"

    def set_lang(code):
        return "zh"

    def get_lang():
        return "zh"

    def is_en():
        return False

    def tr(zh, **kw):
        return zh.format(**kw) if kw else zh

    def theme_label(key, fallback=""):
        return fallback or key

    def weekday_label(i):
        return "一二三四五六日"[i]

# ==================== 配置区（按需修改） ====================

POLL_INTERVAL = 2            # 轮询间隔（秒）
DISTRACT_THRESHOLD = 5       # 连续分心多少秒后弹窗
POMO_FOCUS_MIN = 25          # 番茄钟专注时长（分钟）
POMO_BREAK_MIN = 5           # 番茄钟休息时长（分钟）

# 学习软件白名单（进程名，小写，带 .exe）
# 注意：v2 会额外校验「进程完整路径位于可信目录」，防止随便放个同名 exe 蒙混过关。
WHITELIST_PROCESS = {
    "winword.exe", "excel.exe", "powerpnt.exe",           # Office
    "wps.exe", "wpp.exe", "et.exe",                        # WPS
    "acrobat.exe", "acrord32.exe",                         # Adobe Acrobat / Reader
    "sumatrapdf.exe",                                      # SumatraPDF
    "foxitreader.exe", "foxitpdfreader.exe", "foxitedu.exe",  # 福昕
    "cajviewer.exe",                                       # CAJ / 知网阅读器
    "zotero.exe", "endnote.exe", "noteexpress.exe",        # 文献管理
    "obsidian.exe", "typora.exe", "notepad++.exe", "onenote.exe", "yuque.exe",
    "weread.exe", "kindle.exe", "calibre.exe",             # 微信读书 / Kindle / Calibre
    "ebook-viewer.exe", "ireader.exe", "notepad.exe",
}

# 浏览器进程：标题/站点规则只对它们生效（修 v1「任意软件标题写关键词就放行」）
BROWSER_PROCESS = {
    "chrome.exe", "msedge.exe", "firefox.exe", "iexplore.exe",
    "360se.exe", "360chrome.exe", "qqbrowser.exe", "sogouexplorer.exe",
    "opera.exe", "brave.exe", "vivaldi.exe", "waterfox.exe", "librewolf.exe",
    "maxthon.exe", "ucbrowser.exe", "quark.exe", "baidubrowser.exe",
}

# 强学习信号：任意软件标题命中即算学习（看课 / 看书 / 查文献）
STRONG_LEARN_KEYWORDS = (
    "知网", "cnki", "万方", "维普", "北大法宝", "pkulaw", "法信", "裁判文书",
    "westlaw", "lexis", "heinonline", "jstor", "ssrn", "caj",
    "中国大学mooc", "icourse163", "慕课", "mooc", "学堂在线", "xuetangx",
    "coursera", "edx", "khan academy", "网易公开课", "公开课",
    "课件", "讲义", "教材", "参考文献", "电子书", "论文", "法条", "真题",
)

# 内容信号：命中即算学习（看课看书的泛化判断）
CONTENT_KEYWORDS = (
    ".pdf", ".epub", ".mobi", ".caj", ".azw3",
    "阅读", "读书", "课程", "讲座", "章节", "习题", "笔记", "目录",
)

# 娱乐信号：仅对浏览器生效，命中且没有强学习信号时优先判分心
FUN_KEYWORDS = (
    "推荐", "热播", "番剧", "直播", "首页", "热门", "动态", "首页推荐",
    "游戏", "娱乐", "八卦", "短视频", " - 哔哩哔哩", "bilibili 首页",
)

# 章节标题：第X章 / 第X节 / 第X讲
CHAPTER_RE = re.compile(r"第\s*[0-9一二三四五六七八九十百零〇两]+\s*[章节讲篇回]")

# 内容识别只对这些进程生效：浏览器 + 已知文档/阅读器软件。
# 其他未知进程不能仅凭窗口标题（外部可控）判「在学习」。
CONTENT_PROCESS = BROWSER_PROCESS | WHITELIST_PROCESS

# 自身 / 工具窗口豁免：自身界面按 PID 判定（不可伪造）；
# 控制台/启动器要求「已知进程 + 可信安装路径」，不再按进程名 basename 放行。
EXEMPT_PROCESS = {
    "cmd.exe", "conhost.exe", "openconsole.exe", "windowsterminal.exe",
    "powershell.exe", "pwsh.exe", "wscript.exe", "cscript.exe",
}

# 可随意放置可执行文件的目录：即便落在可信前缀内也拒绝授信
UNTRUSTED_HINTS = (
    "\\temp\\", "\\tmp\\", "\\downloads\\", "\\desktop\\",
    "\\appdata\\local\\temp\\", "\\$recycle.bin\\",
)

# 可信安装目录：白名单进程必须来自这些目录。
# 不含 %APPDATA%\Roaming（用户可写、易被伪造）；路径取不到时不再放行。
def _default_trusted():
    home = os.path.expanduser("~").lower()
    paths = (
        "c:\\windows\\", "c:\\program files\\", "c:\\program files (x86)\\",
        "c:\\programdata\\", home + "\\appdata\\local\\programs\\",
        home + "\\appdata\\local\\microsoft\\",
        "d:\\program files\\", "d:\\program files (x86)\\",
    )
    return tuple(p.lower().replace("/", "\\") for p in paths)

TRUSTED_PREFIXES = _default_trusted()

# ==================== 以下为实现，一般不用动 ====================

# ---- 路径层：区分「只读随包资源」与「可写用户数据」 ----
# PyInstaller --onefile 会把脚本解压到 sys._MEIPASS 临时目录（进程退出即清空）。
# 若仍按 __file__ 定位，配置 / 历史记录 / 日志会全部丢失，插画也读不到。
FROZEN = bool(getattr(sys, "frozen", False))
if FROZEN:
    BUNDLE_DIR = getattr(sys, "_MEIPASS",
                         os.path.dirname(os.path.abspath(sys.executable)))
    APP_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    BUNDLE_DIR = APP_DIR = os.path.dirname(os.path.abspath(__file__))


def _dir_writable(path):
    try:
        os.makedirs(path, exist_ok=True)
        probe = os.path.join(path, ".fg_write_test")
        with open(probe, "w", encoding="utf-8") as f:
            f.write("ok")
        os.remove(probe)
        return True
    except OSError:
        return False


# EXE 被放进 Program Files 之类只读目录时回退到用户目录，避免静默丢数据。
if FROZEN and not _dir_writable(APP_DIR):
    APP_DIR = os.path.join(
        os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "FocusGuard")
    _dir_writable(APP_DIR)

ASSET_DIR = os.path.join(BUNDLE_DIR, "assets")
if not os.path.isdir(ASSET_DIR):      # 兼容「EXE 旁边直接放 assets」的绿色用法
    ASSET_DIR = os.path.join(APP_DIR, "assets")

APP_NAME = APP_NAME_ZH      # 中文名由 i18n.APP_NAME_ZH 决定，改名只改那一处
APP_VERSION = "1.2.0"

LOG_FILE = os.path.join(APP_DIR, "focus_log.csv")
CONFIG_FILE = os.path.join(APP_DIR, "config.json")

SESSION_FILE = os.path.join(APP_DIR, "sessions.json")
APP_LOG = os.path.join(APP_DIR, "app.log")
ERROR_LOG = os.path.join(APP_DIR, "error.log")
BANNER_PNG = os.path.join(ASSET_DIR, "banner.png")
BADGE_PNG = os.path.join(ASSET_DIR, "tomato_badge.png")

# ---------- 底部「书桌带」插画（每套主题一张，1320×880 JPEG，合计约 0.66 MB）----------
BG_ART_DIR = os.path.join(ASSET_DIR, "backgrounds")
BG_ART_FILES = {
    "warm": "bg_warm.jpg", "amber": "bg_amber.jpg", "parchment": "bg_parchment.jpg",
    "mint": "bg_mint.jpg", "blue": "bg_mist.jpg", "dark": "bg_dark.jpg",
}
# 竖向取景焦点：按每张插画里「书桌 / 主体」所在位置标定（0=顶端，1=底端）
BG_ART_FOCUS = {"warm": 0.74, "amber": 0.70, "parchment": 1.00,
                "mint": 0.70, "blue": 0.78, "dark": 0.80}
ART_BOTTOM_GAP = 220        # 内容底部给底图留的透气高度（px），滚到底能露出插画下半部
ART_FADE_H = 96             # 清晰图层顶部向氛围层过渡的渐隐高度（px）
ART_VEIL = 0.20             # 氛围层（整页模糊底）与主题底色的混合比例
SELF_PID = os.getpid()

# ==================== 外观主题（语义色板） ====================
# 设计原则：不用纯白/纯黑；背景-卡片-边框分层；文字对比度 >= 4.5:1；
# 主色 60/30/10 克制使用；深色主题把主色调亮 10~20% 保证可读。
# 每套主题提供同一组语义 token，切换主题时按旧值反查 token 全量重配色。
_THEME_BASE = {
    "bg": "#faf6f0", "card": "#ffffff", "card_alt": "#fdf8f1",
    "border": "#e9ded1", "ink": "#3d3730", "muted": "#8a8075",
    "faint": "#a99887", "primary": "#e0604a", "primary_hover": "#cf5340",
    "primary_active": "#b84735", "on_primary": "#ffffff",
    "success": "#4f9d69", "success_hover": "#43895b", "danger": "#d0483b",
    "warn": "#e8963e", "teal": "#5aa39a", "track": "#eee2d5",
    "neutral": "#f0e6da", "neutral_hover": "#e6d8c8", "neutral_fg": "#4a423a",
    "input_bg": "#ffffff", "input_fg": "#3d3730", "list_sel": "#2468d8",
    "chart_dim": "#eec3b6", "banner_ink": "#7a3b2e", "banner_sub": "#a2705f",
    "popup_bg": "#d0483b", "popup_fg": "#ffffff", "popup_sub": "#ffe9c9",
    "popup_btn_bg": "#ffffff", "popup_btn_fg": "#b23c30",
    "popup_alt_bg": "#f3cfc9", "popup_alt_fg": "#7b241c",
    "tag_palette": ["#e0604a", "#4f9d69", "#5aa39a", "#e8963e", "#7c6bb0", "#4a86b8"],
}


def mix(c1, c2, k):
    """按比例混合两个 #rrggbb：k=0 取 c1，k=1 取 c2。

    Tk 没有 alpha，状态胶囊的「12% 状态色浅底」只能先算成实色。
    """
    try:
        a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
        b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
        return "#%02x%02x%02x" % tuple(
            max(0, min(255, int(round(a[i] + (b[i] - a[i]) * k))))
            for i in range(3))
    except Exception:
        return c2


def _luma(c):
    """粗算颜色亮度（0-255），用来判断当前是浅色还是深色主题。"""
    try:
        return (int(c[1:3], 16) * 299 + int(c[3:5], 16) * 587
                + int(c[5:7], 16) * 114) // 1000
    except Exception:
        return 220


def soft_accent(base, card, light=0.80, dark=0.55):
    """主色的浅色底：浅色主题往白里混，深色主题少混一点，否则选中态发黑看不见。"""
    return mix(base, card, dark if _luma(card) < 120 else light)


def _mk_theme(name, label, **over):
    d = dict(_THEME_BASE)
    d.update(over)
    # 换肤按旧色值反查 token，故同一主题内色值必须唯一。
    # 对重复项做极小亮度扰动（肉眼无差别），避免 #ffffff 一组串色。
    seen = set()
    for k, v in list(d.items()):
        if not (isinstance(v, str) and v.startswith("#") and len(v) == 7):
            continue
        low = v.lower()
        if low not in seen:
            seen.add(low)
            continue
        rgb = [int(v[i:i + 2], 16) for i in (1, 3, 5)]
        for step in range(1, 64):
            cand = tuple(max(0, min(255, c + (step if c < 200 else -step)))
                         for c in rgb)
            nv = "#%02x%02x%02x" % cand
            if nv.lower() not in seen:
                d[k] = nv
                seen.add(nv.lower())
                break
    d["name"], d["label"] = name, label
    return d


THEMES = {
    "warm": _mk_theme("warm", "暖米白 · 番茄"),
    "dark": _mk_theme("dark", "夜读 · 深色", **{
        "bg": "#14161b", "card": "#1e2128", "card_alt": "#23272f",
        "border": "#333844", "ink": "#e8eaf0", "muted": "#9aa3b2",
        "faint": "#77808f", "primary": "#ff7a63", "primary_hover": "#ff8f7b",
        "primary_active": "#e86650", "on_primary": "#20161a",
        "success": "#5fbf85", "success_hover": "#74c996", "danger": "#ff6b5c",
        "warn": "#f0ad55", "teal": "#5fc2b6", "track": "#2c313a",
        "neutral": "#2a2f38", "neutral_hover": "#353b46", "neutral_fg": "#d7dce6",
        "input_bg": "#191c22", "input_fg": "#e8eaf0", "list_sel": "#3b6fd4",
        "chart_dim": "#6a4a45", "banner_ink": "#ffd9c9", "banner_sub": "#c99a89",
        "popup_bg": "#9e352c", "popup_fg": "#fff3ee", "popup_sub": "#ffd9a8",
        "popup_btn_bg": "#f5efe9", "popup_btn_fg": "#7a241d",
        "popup_alt_bg": "#5c2b27", "popup_alt_fg": "#ffd9d3",
        "tag_palette": ["#ff7a63", "#5fbf85", "#5fc2b6", "#f0ad55", "#a58be0", "#5f9fe0"],
    }),
    "mint": _mk_theme("mint", "薄荷 · 清爽", **{
        "bg": "#f2f7f4", "card": "#ffffff", "card_alt": "#f7fbf8",
        "border": "#dce9e1", "ink": "#2f4038", "muted": "#7b9085",
        "faint": "#9db1a5", "primary": "#3f9d78", "primary_hover": "#358969",
        "primary_active": "#2c755a", "on_primary": "#ffffff",
        "success": "#4aa887", "success_hover": "#3c9678", "danger": "#d95f52",
        "warn": "#e2a13c", "teal": "#4aa9a0", "track": "#e2efe7",
        "neutral": "#e6f0e9", "neutral_hover": "#d8e8dd", "neutral_fg": "#375046",
        "input_bg": "#ffffff", "input_fg": "#2f4038", "list_sel": "#237a5c",
        "chart_dim": "#a9d7c0", "banner_ink": "#256049", "banner_sub": "#5c8e76",
        "popup_bg": "#d95f52", "popup_fg": "#ffffff", "popup_sub": "#fff0d4",
        "popup_btn_bg": "#ffffff", "popup_btn_fg": "#a53f34",
        "popup_alt_bg": "#f6d9d4", "popup_alt_fg": "#7c2f27",
        "tag_palette": ["#3f9d78", "#4aa887", "#4aa9a0", "#e2a13c", "#7c6bb0", "#4a86b8"],
    }),
    "blue": _mk_theme("blue", "雾蓝 · 静谧", **{
        "bg": "#f2f5fa", "card": "#ffffff", "card_alt": "#f7f9fd",
        "border": "#dde5f0", "ink": "#2c3648", "muted": "#7a8699",
        "faint": "#9ca8ba", "primary": "#4a72c4", "primary_hover": "#3d61ad",
        "primary_active": "#335293", "on_primary": "#ffffff",
        "success": "#4b9d7e", "success_hover": "#3f8b6f", "danger": "#d1584c",
        "warn": "#dc9a3c", "teal": "#4f9aa8", "track": "#e3eaf5",
        "neutral": "#e7edf7", "neutral_hover": "#dae4f2", "neutral_fg": "#36435a",
        "input_bg": "#ffffff", "input_fg": "#2c3648", "list_sel": "#3f6fbf",
        "chart_dim": "#b9c9e8", "banner_ink": "#2f4a7d", "banner_sub": "#6b81a6",
        "popup_bg": "#c94c41", "popup_fg": "#ffffff", "popup_sub": "#ffe9c4",
        "popup_btn_bg": "#ffffff", "popup_btn_fg": "#9d3b32",
        "popup_alt_bg": "#f2d6d2", "popup_alt_fg": "#782a23",
        "tag_palette": ["#4a72c4", "#4b9d7e", "#4f9aa8", "#dc9a3c", "#7c6bb0", "#d1584c"],
    }),
    "amber": _mk_theme("amber", "纸灯 · 暖黄", **{
        "bg": "#f3e9cd", "card": "#fcf6e4", "card_alt": "#f8efd8",
        "border": "#e0cfac", "ink": "#3a3226", "muted": "#7f7458",
        "faint": "#8f8467", "primary": "#a45b20", "primary_hover": "#91501c",
        "primary_active": "#7d4417", "on_primary": "#fff8ea",
        "success": "#577a3b", "success_hover": "#496632", "danger": "#b04b34",
        "warn": "#a47311", "teal": "#437a6b", "track": "#e9dab6",
        "neutral": "#eddfbd", "neutral_hover": "#e2d1a9", "neutral_fg": "#483f2f",
        "input_bg": "#fffdf3", "input_fg": "#3b3327", "list_sel": "#8a5814",
        "chart_dim": "#e4cba0", "banner_ink": "#6a4718", "banner_sub": "#8d7040",
        "popup_bg": "#a8471f", "popup_fg": "#fdf3e2", "popup_sub": "#ffdca6",
        "popup_btn_bg": "#fbf1dd", "popup_btn_fg": "#8f3717",
        "popup_alt_bg": "#eed3b8", "popup_alt_fg": "#6c2d12",
        "tag_palette": ["#a45b20", "#577a3b", "#437a6b", "#b04b34", "#8a6a2c", "#a3576a"],
    }),
    "parchment": _mk_theme("parchment", "旧页 · 羊皮纸", **{
        "bg": "#ecdcbe", "card": "#f9f0da", "card_alt": "#f3e6ca",
        "border": "#d3ba90", "ink": "#3d3227", "muted": "#7f6a47",
        "faint": "#947858", "primary": "#83531f", "primary_hover": "#73471a",
        "primary_active": "#623c16", "on_primary": "#faf1de",
        "success": "#546d33", "success_hover": "#475d2b", "danger": "#a4452f",
        "warn": "#a5741d", "teal": "#4d6f63", "track": "#e0cda2",
        "neutral": "#e6d5ae", "neutral_hover": "#d8c199", "neutral_fg": "#473a28",
        "input_bg": "#fbf3e2", "input_fg": "#3e3328", "list_sel": "#6b4217",
        "chart_dim": "#d4ba8e", "banner_ink": "#5a3c1b", "banner_sub": "#876a43",
        "popup_bg": "#9a4429", "popup_fg": "#fdf5e6", "popup_sub": "#ffdcb2",
        "popup_btn_bg": "#f9efda", "popup_btn_fg": "#84351b",
        "popup_alt_bg": "#e6c9ae", "popup_alt_fg": "#632912",
        "tag_palette": ["#83531f", "#546d33", "#4d6f63", "#a4452f", "#9a7030", "#8a5560"],
    }),
}
THEME_ORDER = ("warm", "amber", "parchment", "mint", "blue", "dark")
DEFAULT_TAGS = TAGS_BY_LANG["zh"]

DEFAULT_CONFIG = {
    "version": 1,
    "threshold": DISTRACT_THRESHOLD,
    "poll": POLL_INTERVAL,
    "pomo_enabled": False,       # 番茄钟周期默认关闭，沿用纯守护模式
    "pomo_focus_min": POMO_FOCUS_MIN,
    "pomo_break_min": POMO_BREAK_MIN,
    "win_w": 0,                 # 0 = 未设置，使用内容自适应尺寸
    "win_h": 0,
    "stats_period": "week",  # 我的数据汇总范围：week / month / all
    "theme": "warm",                 # 外观主题：warm / amber / parchment / mint / blue / dark
    "lang": "zh",                    # 界面语言：zh / en（切换后整窗重建）
    "privacy_process_only": True,   # 日志只记进程名，隐藏窗口标题（律所场景默认开）
    "log_max_kb": 512,              # 单个日志超过该大小自动归档轮转（KB）
    "tags": [],                     # 会话标签（空 = 按当前语言给默认值）
    "active_tag": "",               # 本次会话使用的标签
    "learned": [],   # [{"kind": "path|process|title", "value": "...", "label": "...", "added": "..."}]
    "alert_cooldown": False,        # 提醒冷却总开关（默认关：每次分心都弹）
    "alert_cooldown_min": 5,        # 开启冷却后，同一窗口多少分钟内不再弹
    "pomo_goal": 4,                 # 今日番茄目标，0 = 不设
    "sound_enabled": True,          # 分心提醒 / 番茄到点响一声
    "start_minimized": False,       # 开始专注后最小化到任务栏（不是启动时）
    "ui_scale": "normal",           # compact / normal / large，仅作用主窗
    "clock_mode": "elapsed",        # elapsed / remaining
    "settings_open": ["judge"],     # 设置窗展开的组
    "bg_art": True,                 # 主窗整窗底图插画（跟随主题换图）
    "card_alpha": 0.70,             # 卡片不透明度：越低越透出底图
}

# 设置窗七个可折叠分组（顺序即界面顺序）；settings_open 只认这些 key
SETTINGS_GROUPS = ("judge", "pomo", "alert", "startup", "ui", "theme", "privacy")
UI_SCALES = ("compact", "normal", "large")
CLOCK_MODES = ("elapsed", "remaining")

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
_HWND = ctypes.c_void_p

# Win32 函数签名：64 位系统必须显式声明，否则句柄被截成 32 位
user32.GetForegroundWindow.restype = _HWND
user32.GetForegroundWindow.argtypes = []
user32.GetWindowTextLengthW.restype = ctypes.c_int
user32.GetWindowTextLengthW.argtypes = [_HWND]
user32.GetWindowTextW.restype = ctypes.c_int
user32.GetWindowTextW.argtypes = [_HWND, ctypes.c_wchar_p, ctypes.c_int]
user32.GetWindowThreadProcessId.restype = wt.DWORD
user32.GetWindowThreadProcessId.argtypes = [_HWND, ctypes.POINTER(wt.DWORD)]
user32.SetForegroundWindow.restype = wt.BOOL
user32.SetForegroundWindow.argtypes = [_HWND]
user32.IsWindow.restype = wt.BOOL
user32.IsWindow.argtypes = [_HWND]
user32.IsWindowVisible.restype = wt.BOOL
user32.IsWindowVisible.argtypes = [_HWND]
WNDENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, _HWND, wt.LPARAM)
user32.EnumWindows.restype = wt.BOOL
user32.EnumWindows.argtypes = [WNDENUMPROC, wt.LPARAM]

kernel32.OpenProcess.restype = ctypes.c_void_p
kernel32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
kernel32.QueryFullProcessImageNameW.restype = wt.BOOL
kernel32.QueryFullProcessImageNameW.argtypes = [
    ctypes.c_void_p, wt.DWORD, ctypes.c_wchar_p, ctypes.POINTER(wt.DWORD),
]
kernel32.CloseHandle.restype = wt.BOOL
kernel32.CloseHandle.argtypes = [ctypes.c_void_p]


# ---------------- 基础工具 ----------------

# ---------------- 日志隐私 / 轮转 ----------------
LOG_SETTINGS = {"process_only": True, "max_bytes": 512 * 1024, "keep": 3}


def configure_logging(cfg):
    """把配置里的隐私开关 / 轮转上限同步到日志层。"""
    LOG_SETTINGS["process_only"] = bool(cfg.get("privacy_process_only", True))
    LOG_SETTINGS["max_bytes"] = _cfg_int(cfg, "log_max_kb", 512, 64, 8192) * 1024


def sanitize_detail(text):
    """隐私模式：把窗口标题 / 完整路径收敛成进程名，避免泄露论文题目、当事人姓名。"""
    s = str(text or "").strip()
    if not LOG_SETTINGS["process_only"] or not s:
        return s
    s = s.replace("/", "\\")
    if "\\" in s:
        s = os.path.basename(s)
    low = s.lower()
    if low.endswith(".exe") or (len(s) <= 40 and " " not in s
                                and re.fullmatch(r"[A-Za-z0-9_.\-]+", s)):
        return s
    return tr("[标题已隐藏]")


def rotate_log(path):
    """超限时归档为 .1/.2/.3（最老一份丢弃），不再直接删除，也不丢当天数据。"""
    try:
        if not os.path.exists(path) or os.path.getsize(path) < LOG_SETTINGS["max_bytes"]:
            return
        keep = LOG_SETTINGS["keep"]
        oldest = "%s.%d" % (path, keep)
        if os.path.exists(oldest):
            os.remove(oldest)
        for i in range(keep - 1, 0, -1):
            src, dst = "%s.%d" % (path, i), "%s.%d" % (path, i + 1)
            if os.path.exists(src):
                os.replace(src, dst)
        os.replace(path, "%s.1" % path)
    except OSError:
        pass


def append_file(path, text):
    try:
        rotate_log(path)
        with open(path, "a", encoding="utf-8") as f:
            f.write(text)
    except OSError:
        pass


def csv_safe(value):
    """防 CSV 公式注入：Excel 会把以这些字符开头的单元格当公式执行。"""
    s = str(value)
    return "'" + s if s.lstrip()[:1] in ("=", "+", "-", "@", "\t", "\r") else s


def log_event(event, detail, duration_s=0):
    rotate_log(LOG_FILE)
    new_file = not os.path.exists(LOG_FILE)
    try:
        with open(LOG_FILE, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            if new_file:
                w.writerow(["time", "event", "detail", "duration_s"])
            w.writerow([
                datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                event, csv_safe(sanitize_detail(detail)), round(duration_s, 1),
            ])
    except OSError:
        pass


def beep(on_fail=None):
    """响一声提示音：优先系统提示音，失败再回落窗口 bell()。

    全程 try/except：无声卡、系统静音、远程桌面下都可能失败，
    但「没声音」绝不能变成「判定链崩掉」。on_fail 传入 self.root.bell。
    """
    try:
        played = False
        try:
            played = bool(winsound.MessageBeep(winsound.MB_ICONASTERISK))
        except Exception:
            played = False
        if not played and callable(on_fail):
            try:
                on_fail()
            except Exception:
                pass
    except Exception:
        pass


def fmt_dur(sec):
    sec = max(0, int(sec))
    if sec < 60:
        return tr("%d 秒") % sec
    m, s = divmod(sec, 60)
    return tr("%d 分 %d 秒") % (m, s)


def fmt_clock(sec):
    """进度环里的 MM:SS 计时显示。"""
    sec = max(0, int(sec))
    return "%02d:%02d" % (sec // 60, sec % 60)


# ---------------- 内置使用说明：HTML -> 可渲染块 ----------------
_CJK = "\u4e00-\u9fff\u3000-\u303f\uff00-\uffef"


def _tidy_runs(runs):
    """压缩空白、去掉中文两侧多余空格，并合并同格式相邻片段。"""
    out = []
    for text, bold in runs:
        text = re.sub(r"[ \t\r\n]+", " ", text)
        # 只合并「中文 空格 中文」这种由源码换行产生的空白，
        # 数字 / 英文两侧的空格是排版需要，保留（「超过 5 秒」不能变「超过5秒」）
        text = re.sub(r"(?<=[%s]) (?=[%s])" % (_CJK, _CJK), "", text)
        if not text:
            continue
        if out and out[-1][1] == bold:
            out[-1] = (out[-1][0] + text, bold)
        else:
            out.append((text, bold))
    if out:
        out[0] = (out[0][0].lstrip(), out[0][1])
        out[-1] = (out[-1][0].rstrip(), out[-1][1])
    return [r for r in out if r[0]]


class _ManualParser(HTMLParser):
    """只取正文：h2 / h3 / p / li / 表格行。

    左侧目录（aside）、CSS 画的界面示意图（div.mock）交给浏览器完整版，
    这里跳过，免得在纯文本窗口里出现一堆错位方块。
    """

    SKIP = {"head", "style", "script", "aside", "nav", "title", "button"}
    BLOCK = {"h2", "h3", "h4", "p", "li", "tr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []
        self._skip = 0
        self._mock = 0
        self._legend = 0
        self._cur = None
        self._bold = 0

    def _open(self, tag, legend=False):
        if self._cur is not None:
            self._close()
        self._cur = {"kind": tag, "runs": [], "cells": [], "legend": legend}

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self._skip += 1
            return
        if self._skip:
            return
        if tag == "div":
            if self._mock:
                self._mock += 1
            elif "mock" in ((dict(attrs).get("class") or "").split()):
                self._mock = 1
            elif "legend" in ((dict(attrs).get("class") or "").split()):
                self._legend = 1
            return
        if self._mock:
            return
        if tag == "span" and self._legend:
            self._open("li", legend=True)     # 图例：① 插画横幅 …
            return
        if tag in ("b", "strong", "kbd", "em"):
            self._bold += 1
            return
        if tag in self.BLOCK:
            self._open(tag)
            return
        if tag in ("td", "th") and self._cur is not None:
            self._cur["cells"].append([])
            return
        if tag == "br" and self._cur is not None:
            self._push("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self._skip = max(0, self._skip - 1)
            return
        if self._skip:
            return
        if tag == "div":
            if self._mock:
                self._mock -= 1
            else:
                self._legend = 0
            return
        if self._mock:
            return
        if tag == "span" and self._legend:
            self._close()
            return
        if tag in ("b", "strong", "kbd", "em"):
            self._bold = max(0, self._bold - 1)
            return
        if tag in self.BLOCK:
            self._close()

    def handle_data(self, data):
        if self._skip or self._mock or self._cur is None:
            return
        self._push(data)

    def _push(self, text):
        cur = self._cur
        if cur is None:
            return
        if cur["kind"] == "tr":
            if not cur["cells"]:
                cur["cells"].append([])
            cur["cells"][-1].append((text, self._bold > 0))
        else:
            cur["runs"].append((text, self._bold > 0))

    def _close(self):
        b, self._cur = self._cur, None
        if b is None:
            return
        if b["kind"] == "tr":
            cells = []
            for cell in b["cells"]:
                c = "".join(t for t, _ in _tidy_runs(cell))
                if c:
                    cells.append(c)
            if cells:
                # 英文用半角竖线：全角「｜」在英文正文里显眼又占宽
                sep = " | " if is_en() else " ｜ "
                self.blocks.append({"kind": "row", "runs": [(sep.join(cells), False)]})
            return
        runs = _tidy_runs(b["runs"])
        if not runs:
            return
        item = {"kind": b["kind"], "runs": runs}
        if b.get("legend") and runs:
            m = re.match(r"^(\d{1,2})\s*(.*)$", runs[0][0])
            if m and 1 <= int(m.group(1)) <= 10:
                head = "①②③④⑤⑥⑦⑧⑨⑩"[int(m.group(1)) - 1]
                runs[0] = (head + " " + m.group(2), runs[0][1])
                item["runs"] = runs
        if b["kind"] == "h2":
            text = "".join(t for t, _ in runs)
            m = re.match(r"^(\d{1,2})\s*(.+)$", text)
            if m:
                item["num"] = m.group(1).zfill(2)
                item["title"] = m.group(2).strip()
                item["runs"] = [(item["title"], True)]
            else:
                item["num"] = ""
                item["title"] = text
        self.blocks.append(item)


def manual_html():
    """当前语言的内置说明书 HTML：英文缺省时回退中文版。"""
    if is_en() and MANUAL_HTML_EN:
        return MANUAL_HTML_EN
    return MANUAL_HTML


def manual_title():
    if is_en() and MANUAL_HTML_EN:
        return MANUAL_TITLE_EN
    return MANUAL_TITLE or tr("使用说明")


def parse_manual():
    """解析内置 HTML 为块列表；失败时返回空列表，界面不至于打不开。"""
    try:
        p = _ManualParser()
        p.feed(manual_html() or "")
        p.close()
        return p.blocks
    except Exception:
        return []


def ensure_manual_file():
    """把内置说明书落成文件，供「用浏览器打开完整版」（含图示与表格排版）。"""
    html = manual_html()
    if not html:
        return ""
    en = is_en() and MANUAL_HTML_EN
    name = "FocusGuard-guide.html" if en else "使用说明.html"
    target = os.path.join(APP_DIR, name)
    try:
        if os.path.isfile(target):
            with open(target, "r", encoding="utf-8") as f:
                if f.read() == html:
                    return target
    except Exception:
        pass
    for p in (target, os.path.join(tempfile.gettempdir(), name)):
        try:
            tmp = p + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(html)
            os.replace(tmp, p)
            return p
        except Exception:
            continue
    return ""


def load_config():
    cfg = copy.deepcopy(DEFAULT_CONFIG)
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            cfg.update({k: v for k, v in d.items() if k in cfg})
            if not isinstance(cfg.get("learned"), list):
                cfg["learned"] = []
            # 手改 config 可能混入脏数据，只保留合法规则项
            cfg["learned"] = [
                r for r in cfg["learned"]
                if isinstance(r, dict) and isinstance(r.get("kind"), str)
                and isinstance(r.get("value"), str)
            ]
            # 手改 config 混入非法档位时回退到本周，不让界面崩
            if cfg.get("stats_period") not in ("week", "month", "all"):
                cfg["stats_period"] = "week"
            # 数值字段统一清洗：非法值回退默认，保证写回 config 的也是干净值
            for key, default, lo, hi in (
                ("threshold", DISTRACT_THRESHOLD, 1, 3600),
                ("poll", POLL_INTERVAL, 1, 60),
                ("pomo_focus_min", POMO_FOCUS_MIN, 1, 120),
                ("pomo_break_min", POMO_BREAK_MIN, 1, 60),
                ("win_w", 0, 0, 4000),
                ("win_h", 0, 0, 4000),
                ("log_max_kb", 512, 64, 8192),
                ("alert_cooldown_min", 5, 1, 30),
                ("pomo_goal", 4, 0, 20),
            ):
                cfg[key] = _cfg_int(cfg, key, default, lo, hi)
    except (OSError, ValueError):
        pass
    # 新增配置项的脏值清洗：主题 / 语言 / 隐私 / 轮转 / 标签，非法值一律回退，不让界面崩
    if cfg.get("theme") not in THEMES:
        cfg["theme"] = "warm"
    if cfg.get("lang") not in LANG_NAMES:
        cfg["lang"] = "zh"
    cfg["privacy_process_only"] = bool(cfg.get("privacy_process_only", True))
    cfg["log_max_kb"] = _cfg_int(cfg, "log_max_kb", 512, 64, 8192)
    # 设置窗 v2 新增项：枚举 / 布尔 / 数组单独清洗，脏值一律回落默认，不让界面崩
    if cfg.get("ui_scale") not in UI_SCALES:
        cfg["ui_scale"] = "normal"
    if cfg.get("clock_mode") not in CLOCK_MODES:
        cfg["clock_mode"] = "elapsed"
    cfg["sound_enabled"] = _cfg_bool(cfg, "sound_enabled", True)
    cfg["start_minimized"] = _cfg_bool(cfg, "start_minimized", False)
    cfg["alert_cooldown"] = _cfg_bool(cfg, "alert_cooldown", False)
    cfg["bg_art"] = _cfg_bool(cfg, "bg_art", True)
    cfg["card_alpha"] = round(_cfg_float(cfg, "card_alpha", 0.70, 0.50, 1.0), 2)
    raw_open = cfg.get("settings_open")
    opened = []
    if isinstance(raw_open, list):
        for k in raw_open:
            if isinstance(k, str) and k in SETTINGS_GROUPS and k not in opened:
                opened.append(k)
    cfg["settings_open"] = opened or ["judge"]
    raw_tags = cfg.get("tags")
    tags = []
    if isinstance(raw_tags, list):
        for x in raw_tags:
            if isinstance(x, str):
                t = x.strip()[:16]
                if t and t not in tags:
                    tags.append(t)
    # 没有任何可用标签时按当前语言给默认值：英文版不该出现一屏中文标签
    cfg["tags"] = tags[:30] if tags else list(TAGS_BY_LANG[cfg["lang"]])
    active = cfg.get("active_tag")
    cfg["active_tag"] = active if isinstance(active, str) and active in cfg["tags"] else ""
    return cfg


def save_config(cfg):
    """原子写：临时文件 + os.replace，避免中途崩溃留下截断的 config。"""
    tmp = CONFIG_FILE + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, CONFIG_FILE)
        return True
    except OSError:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass
        return False



# ---------------- 会话记录数据层（我的数据） ----------------
def new_session_id():
    return datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")


def valid_date(s):
    try:
        datetime.datetime.strptime(s, "%Y-%m-%d")
        return True
    except (ValueError, TypeError):
        return False


def parse_iso_date(s):
    """'YYYY-MM-DD' -> datetime.date；脏值返回 None（不抛异常）。"""
    try:
        return datetime.datetime.strptime(s, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def valid_hm(s):
    try:
        datetime.datetime.strptime(s, "%H:%M")
        return True
    except (ValueError, TypeError):
        return False


def fmt_hm(sec):
    """秒 -> 紧凑时长（表格 / 汇总卡用）。"""
    sec = int(max(0, sec))
    if sec < 60:
        return tr("%d 秒") % sec
    m = sec // 60
    if m < 60:
        return tr("%d 分") % m
    return tr("%d 时 %d 分") % (m // 60, m % 60)


def hm_to_min(s):
    """'HH:MM' -> 当天分钟数；格式不对返回 None。"""
    try:
        h, m = str(s).split(":")
        h, m = int(h), int(m)
        if 0 <= h <= 23 and 0 <= m <= 59:
            return h * 60 + m
    except (ValueError, TypeError):
        pass
    return None


def span_text(start, end):
    """时段展示：跨午夜的结束时间标「次日」，避免看起来时间倒流。"""
    if not end:
        return start or ""
    em, sm = hm_to_min(end), hm_to_min(start)
    if em is not None and sm is not None and em < sm:
        return tr("%s-次日%s") % (start, end)
    return "%s-%s" % (start, end)


def load_sessions():
    """读取 sessions.json；手改文件混入脏数据时逐条过滤，不让界面崩。"""
    try:
        with open(SESSION_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return []
    rows = data.get("sessions") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        return []
    out = []
    for r in rows:
        if not isinstance(r, dict):
            continue

        def num(key):
            try:
                v = float(r.get(key, 0))
                return v if v >= 0 else 0.0
            except (TypeError, ValueError):
                return 0.0

        out.append({
            "id": str(r.get("id") or new_session_id()),
            "date": str(r.get("date") or ""),
            "start": str(r.get("start") or ""),
            "end": str(r.get("end") or ""),
            "study_sec": num("study_sec"),
            "watch_sec": num("watch_sec"),
            "distract_sec": num("distract_sec"),
            "popups": int(num("popups")),
            "silent": int(num("silent")),
            "tomatoes": int(num("tomatoes")),
            "note": str(r.get("note") or ""),
            "source": str(r.get("source") or "auto"),
            "tag": str(r.get("tag") or "")[:16],
        })
    return out


def save_sessions(rows):
    """原子写 sessions.json（临时文件 + os.replace，避免中途崩溃留截断 JSON）。"""
    tmp = SESSION_FILE + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"version": 1, "sessions": rows}, f,
                      ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, SESSION_FILE)
        return True
    except OSError:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass
        return False


def build_session_record(vals, old_rec=None):
    """从编辑框输入构造一条记录；返回 (rec, error)。纯函数，便于校验。"""
    d = str(vals.get("date", "")).strip()
    st = str(vals.get("start", "")).strip()
    en = str(vals.get("end", "")).strip()
    if not valid_date(d):
        return None, tr("日期请填 YYYY-MM-DD，例如 2026-11-27")
    if not valid_hm(st) or (en and not valid_hm(en)):
        return None, tr("时间请填 HH:MM，例如 09:30")
    try:
        nums = [float(str(vals.get(k, "0")).strip() or "0")
                for k in ("study_min", "watch_min", "distract_min")]
        tom = int(float(str(vals.get("tomatoes", "0")).strip() or "0"))
    except (ValueError, TypeError):
        return None, tr("时长和番茄数请填数字")
    if any(x < 0 for x in nums) or tom < 0:
        return None, tr("数值不能为负数")
    rec = {
        "id": old_rec["id"] if old_rec else new_session_id(),
        "date": d, "start": st, "end": en,
        "study_sec": round(nums[0] * 60, 1),
        "watch_sec": round(nums[1] * 60, 1),
        "distract_sec": round(nums[2] * 60, 1),
        "popups": old_rec["popups"] if old_rec else 0,
        "silent": old_rec["silent"] if old_rec else 0,
        "tomatoes": tom,
        "note": str(vals.get("note", "")).strip(),
        "source": old_rec["source"] if old_rec else "manual",
        "tag": str(vals.get("tag", "") or "").strip()[:16],
    }
    return rec, None

_SINGLETON_HANDLE = None


def acquire_single_instance():
    """命名 Mutex：已有实例时返回 False，避免弹窗叠发 / 日志交错 / 规则被覆盖。"""
    global _SINGLETON_HANDLE
    k = ctypes.windll.kernel32
    k.CreateMutexW.restype = ctypes.c_void_p
    k.CreateMutexW.argtypes = [ctypes.c_void_p, wt.BOOL, ctypes.c_wchar_p]
    k.GetLastError.restype = wt.DWORD
    h = k.CreateMutexW(None, False, "Local\\FocusGuard_Singleton")
    if not h:
        return True          # 加固失败时放行，不影响正常启动
    if k.GetLastError() == 183:   # ERROR_ALREADY_EXISTS
        return False
    _SINGLETON_HANDLE = h    # 持有句柄直到进程退出
    return True


def _cfg_int(cfg, key, default, lo, hi):
    """手改 config 混入字符串 / null / 数组时安全回退，避免启动崩溃。"""
    try:
        v = cfg.get(key, default)
        if isinstance(v, bool):
            return default
        n = int(v)
        return n if lo <= n <= hi else default
    except (TypeError, ValueError):
        return default


def _cfg_bool(cfg, key, default):
    """布尔项清洗：只认真正的布尔 / 0-1 / 常见字符串，其余回退默认。"""
    v = cfg.get(key, default)
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return bool(v)
    if isinstance(v, str):
        s = v.strip().lower()
        if s in ("1", "true", "yes", "on"):
            return True
        if s in ("0", "false", "no", "off", ""):
            return False
    return default


def _cfg_float(cfg, key, default, lo, hi):
    """浮点项清洗：0.70 这类比例值，手改成 "0.7"/"70%" 也不会崩。"""
    try:
        v = cfg.get(key, default)
        if isinstance(v, bool):
            return default
        if isinstance(v, str) and v.strip().endswith("%"):
            n = float(v.strip().rstrip("%")) / 100.0
        else:
            n = float(v)
        return n if lo <= n <= hi else default
    except (TypeError, ValueError):
        return default


def guess_keyword(title):
    """从窗口标题自动猜一个可用于规则的关键词。"""
    head = re.split(r"\s+[-–—|]\s+", title)[0]
    parts = re.findall(r"[\u4e00-\u9fff]{2,}|[A-Za-z0-9]{3,}", head)
    if not parts:
        return head.strip()[:16]
    return max(parts, key=len)[:20]


# ---------------- 窗口信息 ----------------

def proc_from_hwnd(hwnd):
    """返回 (进程名小写, 完整路径, pid)。"""
    pid = wt.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if not pid.value:
        return "", "", 0
    h = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
    if not h:
        return "", "", pid.value
    try:
        pbuf = ctypes.create_unicode_buffer(1024)
        psize = wt.DWORD(1024)
        if kernel32.QueryFullProcessImageNameW(h, 0, pbuf, ctypes.byref(psize)):
            return os.path.basename(pbuf.value).lower(), pbuf.value, pid.value
    finally:
        kernel32.CloseHandle(h)
    return "", "", pid.value


def get_foreground_info():
    """前台窗口信息 dict：hwnd / title / proc / exe / pid。"""
    hwnd = user32.GetForegroundWindow()
    info = {"hwnd": hwnd, "title": "", "proc": "", "exe": "", "pid": 0}
    if not hwnd:
        return info
    length = user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buf, length + 1)
    info["title"] = buf.value
    info["proc"], info["exe"], info["pid"] = proc_from_hwnd(hwnd)
    return info


def list_visible_windows():
    """枚举所有可见、有标题的窗口，返回 [(hwnd, title, proc), ...]。"""
    found = []

    def cb(hwnd, _lparam):
        try:
            if not user32.IsWindowVisible(hwnd):
                return True
            n = user32.GetWindowTextLengthW(hwnd)
            if n <= 0:
                return True
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, buf, n + 1)
            title = buf.value.strip()
            if not title:
                return True
            proc, _exe, pid = proc_from_hwnd(hwnd)
            if pid == SELF_PID:
                return True
            found.append((hwnd, title, proc))
        except Exception:
            pass
        return True

    try:
        user32.EnumWindows(WNDENUMPROC(cb), 0)
    except Exception:
        pass
    return found


def trusted_path(exe):
    if not exe:
        return False         # 取不到路径不授信：同名 exe 可伪造
    e = exe.lower().replace("/", "\\")
    if any(h in e for h in UNTRUSTED_HINTS):
        return False
    return any(e.startswith(p) for p in TRUSTED_PREFIXES)


def classify(info, cfg, focus):
    """四层判定。返回 (state, reason)。
    state: study / distract / exempt / ignore / focus_lost
    """
    hwnd, title, proc = info["hwnd"], info["title"], info["proc"]
    exe, pid = info["exe"], info["pid"]

    # 层 0：无效窗口（锁屏、切换中、桌面）→ 忽略，不计时不弹窗
    if not hwnd:
        return "ignore", tr("无前台窗口（锁屏 / 切换中）")
    if not title and proc in (
        "", "explorer.exe", "progman", "workerw",
        "shellexperiencehost.exe", "searchhost.exe", "startmenuexperiencehost.exe",
    ):
        return "ignore", tr("桌面 / 系统界面")

    # 层 1：自身界面按 PID（不可伪造）；控制台需「已知进程 + 可信路径」
    if pid == SELF_PID:
        return "exempt", tr("自身界面 / 启动器窗口")
    if proc in EXEMPT_PROCESS and trusted_path(exe):
        return "exempt", tr("控制台 / 启动器窗口")

    # 层 2：聚焦模式
    if focus["enabled"]:
        if not focus["hwnd"] or not user32.IsWindow(focus["hwnd"]):
            return "focus_lost", tr("聚焦目标窗口已关闭")
        if hwnd == focus["hwnd"]:
            return "study", tr("聚焦目标窗口")
        return "distract", tr("离开了聚焦目标")

    # 层 3：用户「这一刻算学习」记住的规则
    learned = [r for r in cfg.get("learned", [])
               if isinstance(r, dict) and isinstance(r.get("kind"), str)
               and isinstance(r.get("value"), str)]
    if exe and any(r["kind"] == "path" and r["value"].lower() == exe.lower() for r in learned):
        return "study", tr("已记住的程序")
    if proc and any(r["kind"] == "process" and r["value"].lower() == proc for r in learned):
        return "study", tr("已记住的程序")
    t = title.lower()
    if any(r["kind"] == "title" and r["value"].lower() in t for r in learned):
        return "study", tr("已记住的标题关键词")

    # 层 4a：内置白名单（完整路径必须可信）
    if proc in WHITELIST_PROCESS and trusted_path(exe):
        return "study", tr("学习软件白名单")

    # 层 4b：内容识别只对浏览器 / 已知文档阅读器生效，堵住「任意程序改标题」绕过
    if proc in CONTENT_PROCESS:
        strong = any(k in t for k in STRONG_LEARN_KEYWORDS)
        if strong or any(k in t for k in CONTENT_KEYWORDS) or CHAPTER_RE.search(title):
            return "study", tr("看课 / 看书内容")
    if proc in BROWSER_PROCESS and any(k in t for k in FUN_KEYWORDS):
        return "distract", tr("浏览器娱乐内容")

    return "distract", tr("非学习窗口")


# ==================== 主程序 ====================

class FocusGuard:
    # 语义色板：所有旧的颜色引用实时取自当前主题，切换主题即时换肤。
    _COLOR_ALIASES = {
        "BG": "bg", "CARD": "card", "CARD_ALT": "card_alt", "BORDER": "border",
        "INK": "ink", "GRAY": "muted", "FAINT": "faint",
        "CORAL": "primary", "PRIMARY": "primary",
        "PRIMARY_HOVER": "primary_hover",
        "PRIMARY_ACTIVE": "primary_active", "ON_PRIMARY": "on_primary",
        "GREEN": "success", "SUCCESS_HOVER": "success_hover",
        "RED": "danger", "ORANGE": "warn", "TEAL": "teal", "TRACK": "track",
        "NEUTRAL": "neutral", "NEUTRAL_HOVER": "neutral_hover",
        "NEUTRAL_FG": "neutral_fg", "INPUT_BG": "input_bg",
        "INPUT_FG": "input_fg", "BLUE": "list_sel", "LIST_SEL": "list_sel",
        "CHART_DIM": "chart_dim", "BANNER_INK": "banner_ink",
        "BANNER_SUB": "banner_sub", "POPUP_BG": "popup_bg",
        "POPUP_FG": "popup_fg", "POPUP_SUB": "popup_sub",
        "POPUP_BTN_BG": "popup_btn_bg", "POPUP_BTN_FG": "popup_btn_fg",
        "POPUP_ALT_BG": "popup_alt_bg", "POPUP_ALT_FG": "popup_alt_fg",
    }

    def __getattr__(self, item):
        key = FocusGuard._COLOR_ALIASES.get(item)
        if key is not None:
            theme = self.__dict__.get("theme") or THEMES["warm"]
            return theme[key]
        raise AttributeError(item)

    def __init__(self, auto_stop=None):
        self.cfg = load_config()
        # 语言必须先于界面构建：所有文案都经 tr() 取当前语言
        set_lang(self.cfg.get("lang", "zh"))
        # theme 必须先于任何颜色引用（__getattr__ 从这里取色板）
        # 取副本：卡片色要按 card_alpha 与插画平均色混合，绝不能改到全局 THEMES
        self._art_avg_cache = {}
        self._alpha_job = None
        self._alpha_lbl = None
        self.theme = self._glass_theme(
            THEMES.get(self.cfg.get("theme", "warm"), THEMES["warm"]))
        configure_logging(self.cfg)
        self.current_tag = self.cfg.get("active_tag") or ""
        self.quick_until = None          # 临时放行到期时刻（monotonic）
        self.quick_prev_paused = True
        self.quick_total = 0.0
        self._theme_var = None
        self._lang_var = None
        self._lang_menu = None
        self._settings_win = None
        self._settings_pos = None
        self._stats_tag_var = None
        self._stats_tag_cb = None
        self._dlg_tag_var = None
        self.threshold = _cfg_int(self.cfg, "threshold", DISTRACT_THRESHOLD, 1, 3600)
        self.poll = _cfg_int(self.cfg, "poll", POLL_INTERVAL, 1, 60)
        self.alert_cooldown_min = _cfg_int(self.cfg, "alert_cooldown_min", 5, 1, 30)
        self._alert_last = {}            # 提醒冷却：窗口键 -> 上次弹窗时刻（monotonic）
        self.auto_stop = auto_stop

        # 运行态：启动即暂停，点「开始专注」后才计时 / 判定
        self.paused = True
        self._started = False      # 是否已经按下过「开始专注」
        self._stopped = False      # request_quit 后置 True，停止轮询链
        self.focus = {"enabled": False, "hwnd": None, "title": "", "proc": ""}
        self.last_external = None       # 最近一次非豁免的外部窗口
        self.distract_start = None      # monotonic 计时起点
        self.distract_accum = 0.0       # 冻结前累计
        self.distract_app = ""
        self.distract_info = None
        self.popup = None
        self.study_since = None         # 连续专注起点（monotonic）
        self.streak_frozen = None       # 暂停时冻结的连续专注秒数（None=未暂停）
        self.stat_popups = 0
        self.stat_silent = 0
        self.stat_distracted_sec = 0.0
        self.session_start = time.monotonic()   # 兼容保留；显示一律用 watch_elapsed
        self.watch_elapsed = 0.0        # 实际运行秒数（排除暂停），暂停即冻结
        self.session_start_wall = None  # 首次「开始专注」才记录，用于会话开始时间
        self._stats_win = None          # 「我的数据」窗口（防重复打开）
        self._dlg_open = False          # 编辑对话框（防重复打开）
        self._stats_rows = []
        self._stats_period_var = None   # 本周 / 本月 / 全部
        self._stats_bins_cache = []     # 当前图表分箱
        self._stats_by_date = {}        # 日期 -> 专注秒数（图表预聚合）
        self.last_state = ""
        self.last_reason = ""

        # 专注计时 / 番茄钟
        self.last_tick = time.monotonic()
        self.last_pomo_tick = time.monotonic()  # 番茄钟 / UI 计时独立基准
        self.study_total = 0.0          # 本次真正学习累计秒数
        self.streak_tomato_mark = 0     # 连续专注已折算的番茄数
        self.stat_tomatoes = 0
        self.pomo_enabled = bool(self.cfg.get("pomo_enabled", False))
        self.pomo_focus_sec = 60 * _cfg_int(self.cfg, "pomo_focus_min", POMO_FOCUS_MIN, 1, 120)
        self.pomo_break_sec = 60 * _cfg_int(self.cfg, "pomo_break_min", POMO_BREAK_MIN, 1, 60)
        self.pomo_phase = "focus"
        self.pomo_elapsed = 0.0

        self._build_ui()
        self.trace(tr("%s %s 启动（已暂停，点「开始专注」开始）")
                   % (tr(APP_NAME), APP_VERSION))

        # 轮询链照常跑，但 _check_once 的 paused 分支不判定、不计时、不弹窗；
        # 这样「开始 / 暂停」无需重启调度链，也不会漏掉恢复后的第一帧。
        self.root.after(self.poll * 1000, self.check)
        self.root.after(1000, self._tick)   # 1 秒刷新计时显示，与判定轮询解耦
        if auto_stop and auto_stop > 0:
            # 限时结束静默退出，不弹报告框卡住（便于无人值守 / 自检）
            self.root.after(auto_stop * 1000, lambda: self.request_quit(silent=True))
        self.root.mainloop()

    # ---------------- 字号缩放（只作用于主窗） ----------------
    _SCALE_K = {"compact": 0.9, "normal": 1.0, "large": 1.15}

    def _scale_k(self):
        try:
            return self._SCALE_K.get(str(self.cfg.get("ui_scale", "normal")), 1.0)
        except Exception:
            return 1.0

    def _fs(self, base, weight=None):
        """主窗正文字体：按 ui_scale 缩放（紧凑 0.9 / 标准 1.0 / 大 1.15）。

        设置窗、「我的数据」、「使用说明」固定基准字号——420px 宽的设置窗
        经不起放大（英文 + 大档必然截断），表格列也不能错位。
        """
        size = max(6, int(round(base * self._scale_k())))
        if weight:
            return ("Microsoft YaHei", size, weight)
        return ("Microsoft YaHei", size)

    def _fm(self, base, weight=None):
        """主窗等宽数字字体（大时钟 / 统计格 / 连续专注）。"""
        size = max(5, int(round(base * self._scale_k())))
        if weight:
            return ("Consolas", size, weight)
        return ("Consolas", size)

    def _beep(self, force=False):
        """提示音开关的唯一出口：关掉后分心弹窗与番茄到点都不响。"""
        try:
            if not force and not bool(self.cfg.get("sound_enabled", True)):
                return
        except Exception:
            pass
        try:
            beep(lambda: self.root.bell())
        except Exception:
            pass

    def _clock_span(self, sec):
        """时钟文案：不足 1 小时 MM:SS，超过按 H:MM:SS（番茄最长 120 分钟）。"""
        sec = max(0, int(sec))
        if sec >= 3600:
            return "%d:%02d:%02d" % (sec // 3600, (sec % 3600) // 60, sec % 60)
        return "%02d:%02d" % (sec // 60, sec % 60)

    def _refresh_threshold_hint(self):
        try:
            self.lbl_hint.configure(text=tr("阈值 %d 秒 · 每 %d 秒检测") % (
                self.threshold, self.poll))
        except Exception:
            pass

    # ---------------- 主题 / 换肤 ----------------
    _BTN_ROLE_TOKENS = {
        "neutral": ("neutral", "neutral_hover"),
        "primary": ("primary", "primary_hover"),
        "success": ("success", "success_hover"),
        "teal": ("teal", "primary_hover"),
        "danger": ("danger", "primary_hover"),
    }

    def _hover(self, btn, role="neutral"):
        """扁平按钮补 hover / 离开反馈（tkinter 原生只有按下态）。"""
        btn._fg_role = role

        def enter(_e):
            try:
                btn.configure(bg=self.theme[self._BTN_ROLE_TOKENS[role][1]])
            except Exception:
                pass

        def leave(_e):
            try:
                btn.configure(bg=self.theme[self._BTN_ROLE_TOKENS[role][0]])
            except Exception:
                pass

        btn.bind("<Enter>", enter)
        btn.bind("<Leave>", leave)

    def _setup_styles(self):
        """ttk 控件随主题重配；clam 让 Treeview / Combobox 可完全上色。"""
        try:
            st = ttk.Style()
            try:
                st.theme_use("clam")
            except Exception:
                pass
            t = self.theme
            st.configure("Treeview", background=t["card"],
                         fieldbackground=t["card"], foreground=t["ink"],
                         rowheight=28, borderwidth=0,
                         font=("Microsoft YaHei", 9))
            st.configure("Treeview.Heading", background=t["neutral"],
                         foreground=t["ink"], relief="flat", borderwidth=0,
                         font=("Microsoft YaHei", 9, "bold"))
            st.map("Treeview", background=[("selected", t["list_sel"])],
                   foreground=[("selected", "#ffffff")])
            st.map("Treeview.Heading",
                   background=[("active", t["neutral_hover"])])
            st.configure("TCombobox", fieldbackground=t["input_bg"],
                         background=t["neutral"], foreground=t["ink"],
                         arrowcolor=t["ink"], bordercolor=t["border"],
                         lightcolor=t["border"], darkcolor=t["border"])
            st.map("TCombobox",
                   fieldbackground=[("readonly", t["input_bg"])],
                   foreground=[("readonly", t["ink"])])
            st.configure("TScrollbar", background=t["neutral"],
                         troughcolor=t["bg"], bordercolor=t["border"],
                         arrowcolor=t["muted"])
            st.configure("TSpinbox", fieldbackground=t["input_bg"],
                         foreground=t["ink"], bordercolor=t["border"],
                         arrowcolor=t["ink"])
            tree = getattr(self, "tree", None)
            if tree is not None:
                try:
                    tree.tag_configure("odd", background=t["card_alt"])
                    tree.tag_configure("manual", foreground=t["list_sel"])
                except Exception:
                    pass
        except Exception:
            pass
        self._style_pomo_spin()      # 番茄时长框：具名 ttk 样式，换肤时一起重算

    def _style_pomo_spin(self):
        """番茄时长框（Pomo.TSpinbox）的具名样式。

        经典 tk.Spinbox 的箭头区边框是 Tk 画死的黑色，任何选项都改不了；
        ttk + clam 才能把边框、箭头、底色全部纳入主题。clam 主题在
        _setup_styles 里已经切过，这里只配置样式，不动全局主题。
        """
        try:
            st = ttk.Style(self.root)
            t = self.theme
            st.configure("Pomo.TSpinbox",
                         fieldbackground=t["input_bg"],
                         foreground=t["input_fg"],
                         background=t["card_alt"],
                         arrowcolor=t["muted"],
                         bordercolor=t["border"],
                         lightcolor=t["input_bg"],
                         darkcolor=t["input_bg"],
                         insertcolor=t["ink"],
                         relief="flat", borderwidth=0,
                         arrowsize=11, padding=(2, 1),
                         font=("Microsoft YaHei", 9))
            # 焦点态：白底不动，只让边框变主色，作为"这个框可以打字"的提示
            st.map("Pomo.TSpinbox",
                   fieldbackground=[("focus", t["input_bg"])],
                   bordercolor=[("focus", t["primary"])],
                   lightcolor=[("focus", t["primary"])],
                   darkcolor=[("focus", t["primary"])])
        except Exception:
            pass

    # ---------- 卡片「玻璃」色：卡片色 × alpha + 插画平均色 × (1-alpha) ----------
    def _art_avg_color(self, name, fallback="#ffffff"):
        """取插画下半部的平均色并缓存；插画关掉或读不到就退回主题底色。"""
        cache = getattr(self, "_art_avg_cache", None)
        if cache is None:
            cache = self._art_avg_cache = {}
        if name in cache:
            return cache[name]
        col = fallback
        fn = BG_ART_FILES.get(name)
        path = os.path.join(BG_ART_DIR, fn) if fn else ""
        if self.cfg.get("bg_art", True) and path and os.path.isfile(path):
            try:
                from PIL import Image
                with Image.open(path) as im:
                    im = im.convert("RGB")
                    w, h = im.size
                    # 只看下半部：书桌和番茄在那儿，上半部大片留白会把颜色带淡
                    im = im.crop((0, int(h * 0.45), w, h)).resize((1, 1), Image.LANCZOS)
                    r, g, b = im.getpixel((0, 0))
                col = "#%02x%02x%02x" % (r, g, b)
            except Exception:
                col = fallback
        cache[name] = col
        return col

    def _glass_theme(self, base):
        """把卡片色按 card_alpha 与插画平均色混成实色（Tk 没有真透明）。

        alpha=1.0 就是纯卡片色；0.70 = 70% 卡片色 + 30% 底图平均色。
        换肤靠「旧色值反查 token」，所以混出来的色不能和主题里别的色撞。
        """
        th = dict(base)
        a = self.cfg.get("card_alpha", 0.70)
        try:
            a = max(0.50, min(1.0, float(a)))
        except (TypeError, ValueError):
            a = 0.70
        if not self.cfg.get("bg_art", True):
            return th          # 没有底图可透，卡片就用纯主题色
        if a >= 0.999:
            # 100% 就是纯主题色。不能走下面的「撞色偏移」：warm 的 card 是纯白，
            # 会被 #fefefe/#fdfdfd 一串近白色挤到 #fafafa，卡片整体发灰。
            return th
        avg = self._art_avg_color(th.get("name", "warm"), th.get("bg", "#ffffff"))
        used = set()
        for v in th.values():
            if isinstance(v, str) and v.startswith("#") and len(v) == 7:
                used.add(v.lower())
        for key in ("card", "card_alt"):
            src = th.get(key)
            if not (isinstance(src, str) and src.startswith("#")):
                continue
            col = mix(avg, src, a)
            if col.lower() in used:
                rgb = [int(col[i:i + 2], 16) for i in (1, 3, 5)]
                for step in range(1, 40):
                    cand = "#%02x%02x%02x" % tuple(
                        max(0, min(255, c + (step if c < 200 else -step))) for c in rgb)
                    if cand.lower() not in used:
                        col = cand
                        break
            used.add(col.lower())
            th[key] = col
        return th

    def _apply_theme(self, name, persist=True, redraw_art=True,
                     redraw_chart=True, refresh_settings=True, light=False):
        """按旧色值反查语义 token，全量重配所有窗口控件 + 重绘画布。

        redraw_art / redraw_chart / refresh_settings 三个开关给「只换卡片色」用：
        调不透明度时底图、图表、设置窗都不需要动，重画只会白闪一下。
        """
        if name not in THEMES:
            name = "warm"
        old = self.theme
        self.theme = self._glass_theme(THEMES[name])
        if persist:
            self.cfg["theme"] = name
            save_config(self.cfg)
        rev = {}
        for k, v in old.items():
            if isinstance(v, str) and v.startswith("#"):
                rev.setdefault(v.lower(), k)
        opts = ("bg", "background", "fg", "foreground", "activebackground",
                "activeforeground", "selectcolor", "selectbackground",
                "selectforeground", "highlightbackground", "highlightcolor",
                "disabledforeground", "insertbackground", "troughcolor",
                "readonlybackground")

        def walk(w):
            for opt in opts:
                try:
                    cur = w.cget(opt)
                except Exception:
                    continue
                if not isinstance(cur, str):
                    continue
                key = rev.get(cur.strip().lower())
                if key and key in self.theme:
                    try:
                        w.configure(**{opt: self.theme[key]})
                    except Exception:
                        pass
            try:
                children = w.winfo_children()
            except Exception:
                return
            for ch in children:
                walk(ch)

        try:
            walk(self.root)
        except Exception:
            pass
        self._setup_styles()
        if light:
            # 只换卡片色：计时环 / 番茄点阵的颜色跟不透明度无关，
            # 重画它们（delete 再 create）只会让画面闪一下，跳过。
            try:
                self._paint_banner(max(320, self.banner.winfo_width()))
            except Exception:
                pass
        else:
            try:
                self._draw_timer()
                self._draw_tomatoes(self.stat_tomatoes, True)
                self._paint_banner(max(320, self.banner.winfo_width()))
            except Exception:
                pass
        if redraw_chart:
            try:
                self._draw_chart()
            except Exception:
                pass
        if redraw_art:
            try:
                self._draw_art_bg()
            except Exception:
                pass
        try:
            self._sb_paint()
        except Exception:
            pass
        if not light:
            # 标签 chip 是「全销毁再重建」；调不透明度时重建会闪一行，
            # 而 chip 的颜色差异肉眼几乎看不出来，跳过即可
            try:
                self._render_tag_chips()
            except Exception:
                pass
        self._manual_retag()
        self._apply_state_style()
        self._sync_pause_button()
        self._draw_lang_button()
        try:
            for _rd in getattr(self, "_mode_radios", []):
                _rd.configure(bg=self.CARD_ALT, fg=self.INK,
                              activebackground=self.NEUTRAL_HOVER,
                              selectcolor=soft_accent(self.CORAL, self.CARD))
        except Exception:
            pass
        if refresh_settings:
            self._refresh_settings_window()
            self.trace(tr("已切换主题：") + theme_label(name, THEMES[name]["label"]))

    def on_theme_change(self, key=None):
        if not key:
            var = getattr(self, "_theme_var", None)
            key = var.get() if var is not None else self.theme["name"]
        if key in THEMES and key != self.theme["name"]:
            self._apply_theme(key)

    # ---------------- 语言 ----------------
    def on_language_change(self, code=None):
        if not code:
            var = getattr(self, "_lang_var", None)
            code = var.get() if var is not None else get_lang()
        # 延迟一拍再重建：当前点击的控件就是即将被销毁的那个，回调里直接销毁会报错
        try:
            self.root.after(10, lambda: self._apply_language(code))
        except Exception:
            pass

    def _apply_language(self, code):
        """切换界面语言：写配置 -> 关掉旧窗口 -> 整窗重建 -> 重算一次状态。

        运行态（计时、判定、统计、标签、临时放行）全部保留，只是文案换一套。
        """
        code = "en" if str(code).lower().startswith("en") else "zh"
        old = get_lang()
        if code == old:
            return
        set_lang(code)
        self.cfg["lang"] = code
        # 用户没改过默认标签时，跟着语言一起换一套默认标签，免得中英混排
        try:
            if self.cfg.get("tags") == TAGS_BY_LANG.get(old):
                self.cfg["tags"] = list(TAGS_BY_LANG[code])
                if self.current_tag and self.current_tag not in self.cfg["tags"]:
                    self.current_tag = ""
                    self.cfg["active_tag"] = ""
        except Exception:
            pass
        save_config(self.cfg)

        # 依赖旧语言的窗口先关掉：说明窗口、我的数据、编辑框、分心弹窗
        for attr in ("_manual_win", "_stats_win", "_dlg"):
            w = getattr(self, attr, None)
            if w is not None:
                try:
                    if w.winfo_exists():
                        w.destroy()
                except Exception:
                    pass
                setattr(self, attr, None)
        self._dlg_open = False
        self._close_popup()
        self._theme_var = None
        self._stats_tag_var = None
        self._stats_tag_cb = None
        self._manual_txt = None

        reopen = False
        try:
            w = getattr(self, "_settings_win", None)
            if w is not None and w.winfo_exists():
                reopen = True
                self._settings_pos = (w.winfo_x(), w.winfo_y())
                w.destroy()
        except Exception:
            reopen = False
        self._settings_win = None
        self._build_ui(rebuild=True)
        if reopen:
            try:
                self.root.after(10, self.open_settings)
            except Exception:
                pass
        self._sync_pause_button()
        self._update_quick_label()
        self._refresh_rules()
        self.trace(tr("已切换语言：") + LANG_NAMES.get(code, code))
        # 立刻重算一次状态卡文案，不用等下一轮 2 秒轮询
        try:
            self._check_once()
        except Exception:
            pass

    def on_privacy_change(self):
        self.cfg["privacy_process_only"] = bool(self.privacy_var.get())
        configure_logging(self.cfg)
        save_config(self.cfg)
        self._s_refresh_summaries()
        self.trace(tr("日志脱敏：") + (tr("只记进程名（隐藏窗口标题）")
                                  if self.cfg["privacy_process_only"]
                                  else tr("记录完整标题")))

    def on_log_kb_change(self):
        try:
            v = max(64, min(8192, int(self.log_kb_var.get())))
        except (ValueError, tk.TclError):
            return
        self.log_kb_var.set(str(v))
        self.cfg["log_max_kb"] = v
        configure_logging(self.cfg)
        save_config(self.cfg)
        self._s_refresh_summaries()

    def safe(self, text):
        """日志/痕迹里的敏感文本统一收敛（隐私模式下隐藏窗口标题）。"""
        raw = str(text or "")
        return sanitize_detail(raw) if LOG_SETTINGS["process_only"] else raw

    # ---------------- 会话标签 ----------------
    def _render_tag_chips(self):
        """标签 chip 自动换行，避免标签多了横向溢出窗口被裁掉。"""
        row = getattr(self, "tag_row", None)
        if row is None:
            return
        try:
            for w in row.winfo_children():
                w.destroy()
        except Exception:
            return
        f_small = self._fs(9)
        items = []
        soft = soft_accent(self.CORAL, self.CARD, light=0.86, dark=0.70)
        for name in self.cfg["tags"]:
            sel = (name == self.current_tag)
            items.append((name,
                          soft if sel else self.NEUTRAL,
                          self.CORAL if sel else self.NEUTRAL_FG,
                          "primary" if sel else "neutral",
                          lambda n=name: self.select_tag(n)))
        items.append((tr("＋ 新建标签"), self.NEUTRAL, self.NEUTRAL_FG,
                      "neutral", self.add_tag_dialog))
        items.append((tr("管理标签"), self.NEUTRAL, self.NEUTRAL_FG,
                      "neutral", self.open_tag_manager))
        per_row = 6
        line = None
        for idx, (text, bg, fg, role, cmd) in enumerate(items):
            if idx % per_row == 0:
                line = tk.Frame(row, bg=self.CARD)
                line.pack(fill="x", pady=1)
            sel = (bg != self.NEUTRAL and bg != self.CARD)
            b = tk.Button(line, text=text, font=f_small, padx=10, pady=3,
                          bg=bg, fg=fg, relief="flat",
                          activebackground=(bg if sel else self.PRIMARY_HOVER),
                          cursor="hand2", command=cmd)
            b.pack(side="left", padx=(0, 6))
            if not sel:
                self._hover(b, role)

    def select_tag(self, name):
        self.current_tag = "" if self.current_tag == name else name
        self.cfg["active_tag"] = self.current_tag
        save_config(self.cfg)
        self._render_tag_chips()
        self.trace(tr("本次标签：") + (self.current_tag or tr("（无）")))

    def _add_tag(self, name):
        name = (name or "").strip()[:16]
        if not name:
            messagebox.showwarning(tr("新建标签"), tr("标签名不能为空。"), parent=self.root)
            return False
        if name in self.cfg["tags"]:
            messagebox.showinfo(tr("新建标签"), tr("这个标签已经存在了。"), parent=self.root)
            return False
        if len(self.cfg["tags"]) >= 30:
            messagebox.showwarning(tr("新建标签"), tr("最多 30 个标签。"), parent=self.root)
            return False
        self.cfg["tags"].append(name)
        self.current_tag = name
        self.cfg["active_tag"] = name
        save_config(self.cfg)
        self._render_tag_chips()
        self._sync_tag_combo()
        self.trace(tr("新建标签：") + name)
        return True

    def add_tag_dialog(self):
        dlg = tk.Toplevel(self.root)
        dlg.title(tr("新建标签"))
        dlg.configure(bg=self.BG)
        dlg.resizable(False, False)
        dlg.transient(self.root)
        tk.Label(dlg, text=tr("输入标签名（最多 16 字）："),
                 font=("Microsoft YaHei", 10), bg=self.BG, fg=self.INK,
                 anchor="w").pack(fill="x", padx=18, pady=(16, 6))
        var = tk.StringVar()
        ent = tk.Entry(dlg, textvariable=var, font=("Microsoft YaHei", 11),
                       width=22, bg=self.INPUT_BG, fg=self.INPUT_FG,
                       relief="solid", bd=1, insertbackground=self.INK)
        ent.pack(padx=18, fill="x")
        ent.focus_set()

        def ok(_e=None):
            if self._add_tag(var.get()):
                dlg.destroy()

        ent.bind("<Return>", ok)
        brow = tk.Frame(dlg, bg=self.BG)
        brow.pack(fill="x", padx=18, pady=(12, 16))
        b = tk.Button(brow, text=tr("添加"), font=("Microsoft YaHei", 10, "bold"),
                      width=10, bg=self.GREEN, fg=self.ON_PRIMARY, relief="flat",
                      cursor="hand2", command=ok)
        b.pack(side="right")
        self._hover(b, "success")
        tk.Button(brow, text=tr("取消"), font=("Microsoft YaHei", 10), width=8,
                  bg=self.NEUTRAL, fg=self.NEUTRAL_FG, relief="flat",
                  cursor="hand2", command=dlg.destroy).pack(side="right", padx=6)
        dlg.protocol("WM_DELETE_WINDOW", dlg.destroy)
        try:
            dlg.geometry("+%d+%d" % (self.root.winfo_rootx() + 140,
                                     self.root.winfo_rooty() + 160))
        except Exception:
            pass

    def open_tag_manager(self):
        dlg = tk.Toplevel(self.root)
        dlg.title(tr("管理标签"))
        dlg.configure(bg=self.BG)
        dlg.geometry("480x360+%d+%d" % (self.root.winfo_rootx() + 30,
                                        self.root.winfo_rooty() + 60))
        dlg.transient(self.root)
        tk.Label(dlg, text=tr("可添加、改名、删除；删除只影响可选列表，历史记录里的标签会保留。"),
                 font=("Microsoft YaHei", 9), bg=self.BG, fg=self.GRAY,
                 anchor="w", wraplength=420, justify="left").pack(
                     fill="x", padx=16, pady=(12, 6))
        frame = tk.Frame(dlg, bg=self.BG)
        frame.pack(fill="both", expand=True, padx=16)
        sb = tk.Scrollbar(frame, troughcolor=self.BG)
        sb.pack(side="right", fill="y")
        lb = tk.Listbox(frame, font=("Microsoft YaHei", 10),
                        yscrollcommand=sb.set, bg=self.INPUT_BG,
                        fg=self.INPUT_FG, selectbackground=self.LIST_SEL,
                        relief="solid", bd=1, highlightthickness=0)
        lb.pack(side="left", fill="both", expand=True)
        sb.configure(command=lb.yview)

        def refresh():
            lb.delete(0, "end")
            for t in self.cfg["tags"]:
                lb.insert("end", ("★ " if t == self.current_tag else "   ") + t)

        def add():
            if self._add_tag(var.get()):
                var.set("")
                refresh()

        def delete_sel():
            sel = lb.curselection()
            if not sel or sel[0] >= len(self.cfg["tags"]):
                messagebox.showinfo(tr("管理标签"), tr("请先在列表里选中要删除的标签。"),
                                    parent=dlg)
                return
            name = self.cfg["tags"][sel[0]]
            if not messagebox.askyesno(
                    tr("删除标签"), tr("删除标签「%s」？\n已保存记录里的这个标签不会改动。") % name,
                    parent=dlg):
                return
            self.cfg["tags"].pop(sel[0])
            if self.current_tag == name:
                self.current_tag = ""
            self.cfg["active_tag"] = self.current_tag
            save_config(self.cfg)
            self._render_tag_chips()
            self._sync_tag_combo()
            self._stats_refresh_safe()
            refresh()

        def rename_sel():
            sel = lb.curselection()
            if not sel or sel[0] >= len(self.cfg["tags"]):
                return
            old = self.cfg["tags"][sel[0]]
            new = var.get().strip()[:16]
            if not new:
                messagebox.showinfo(tr("管理标签"),
                                    tr("请先在上方输入框填写新名称，再点「改名选中」。"),
                                    parent=dlg)
                return
            if new == old:
                return
            if new in self.cfg["tags"]:
                messagebox.showinfo(tr("管理标签"), tr("已存在同名标签。"), parent=dlg)
                return
            self.cfg["tags"][sel[0]] = new
            if self.current_tag == old:
                self.current_tag = new
            self.cfg["active_tag"] = self.current_tag
            rows = load_sessions()
            changed = False
            for r in rows:
                if r.get("tag") == old:
                    r["tag"] = new
                    changed = True
            if changed:
                save_sessions(rows)
            save_config(self.cfg)
            self._render_tag_chips()
            self._sync_tag_combo()
            self._stats_refresh_safe()
            var.set("")
            refresh()

        erow = tk.Frame(dlg, bg=self.BG)
        erow.pack(fill="x", padx=16, pady=(8, 4))
        var = tk.StringVar()
        ent = tk.Entry(erow, textvariable=var, font=("Microsoft YaHei", 10),
                       bg=self.INPUT_BG, fg=self.INPUT_FG, relief="solid", bd=1,
                       insertbackground=self.INK)
        ent.pack(side="left", fill="x", expand=True)
        ent.bind("<Return>", lambda e: add())
        brow = tk.Frame(dlg, bg=self.BG)
        brow.pack(fill="x", padx=16, pady=(0, 12))
        for text, cmd in ((tr("添加"), add), (tr("改名选中"), rename_sel),
                          (tr("删除选中"), delete_sel)):
            b = tk.Button(brow, text=text, font=("Microsoft YaHei", 9),
                          bg=self.NEUTRAL, fg=self.NEUTRAL_FG, relief="flat",
                          cursor="hand2", command=cmd)
            b.pack(side="left", padx=(0, 6))
            self._hover(b, "neutral")
        tk.Button(brow, text=tr("关闭"), font=("Microsoft YaHei", 9),
                  bg=self.NEUTRAL, fg=self.NEUTRAL_FG, relief="flat",
                  cursor="hand2", command=dlg.destroy).pack(side="right")
        refresh()

    def _stats_refresh_safe(self):
        win = getattr(self, "_stats_win", None)
        if win is None:
            return
        try:
            if win.winfo_exists():
                self._stats_refresh()
        except Exception:
            pass

    def _sync_tag_combo(self):
        cb = getattr(self, "_stats_tag_cb", None)
        var = getattr(self, "_stats_tag_var", None)
        if cb is None or var is None:
            return
        try:
            if not cb.winfo_exists():
                return
            vals = [tr("全部")] + list(self.cfg["tags"])
            try:
                for r in load_sessions():
                    tg = r.get("tag", "")
                    if tg and tg not in vals:
                        vals.append(tg)
            except Exception:
                pass
            cb.configure(values=vals)
            if var.get() not in vals:
                var.set(tr("全部"))
        except Exception:
            pass

    # ---------------- 临时放行（快捷暂停） ----------------
    def start_quick_pause(self, minutes):
        try:
            minutes = int(minutes)
        except (ValueError, TypeError):
            minutes = 0
        if minutes < 1 or minutes > 180:
            messagebox.showwarning(tr("临时放行"), tr("请输入 1 - 180 之间的分钟数。"),
                                   parent=self.root)
            return
        if self.quick_until is not None:
            messagebox.showinfo(tr("临时放行"), tr("已经在临时放行中了，可点「立即恢复」提前结束。"),
                                parent=self.root)
            return
        self.quick_prev_paused = self.paused
        self.quick_total = minutes * 60.0
        self.quick_until = time.monotonic() + self.quick_total
        self.paused = True
        self._freeze_streak()
        self._freeze_distract()
        self._close_popup()
        log_event("quick_pause", "", self.quick_total)
        self.trace(tr("临时放行 %d 分钟，到点自动恢复（期间不判定分心）") % minutes)
        self._sync_pause_button()
        self._update_quick_label()

    def start_quick_pause_custom(self):
        try:
            self.start_quick_pause(self.quick_min_var.get().strip())
        except Exception:
            self.start_quick_pause("")

    def end_quick_pause(self, manual=False):
        if self.quick_until is None:
            return
        used = max(0.0, self.quick_total
                   - max(0.0, self.quick_until - time.monotonic()))
        self.quick_until = None
        self.paused = self.quick_prev_paused
        if not self.paused:
            self._resume_streak()
        log_event("quick_pause_end", "", used)
        self.trace(tr("临时放行结束（%s），已%s") % (
            fmt_dur(used), tr("手动恢复") if manual else tr("自动恢复守护")))
        try:
            winsound.MessageBeep(winsound.MB_OK)
        except Exception:
            pass
        self._sync_pause_button()
        self._update_quick_label()

    def _update_quick_label(self):
        try:
            active = self.quick_until is not None
            if not active:
                self.lbl_quick.configure(
                    text=tr("接电话 / 倒水时一键放行，到点自动恢复"), fg=self.GRAY)
            else:
                left = max(0.0, self.quick_until - time.monotonic())
                self.lbl_quick.configure(
                    text=tr("临时放行中 · 剩余 %s（不判定分心）") % fmt_clock(left),
                    fg=self.TEAL)
            # 「立即恢复」只在放行期间可用，否则点了毫无反应，容易被当成坏了
            self.btn_quick_resume.configure(
                state=("normal" if active else "disabled"),
                cursor=("hand2" if active else "arrow"))
        except Exception:
            pass

    def _sync_pause_button(self):
        try:
            if self.quick_until is not None:
                self.btn_pause.configure(
                    text=tr("临时放行中"), bg=self.NEUTRAL, fg=self.NEUTRAL_FG,
                    state="disabled", activebackground=self.NEUTRAL_HOVER)
            elif self.paused:
                self.btn_pause.configure(
                    text=(tr("继续专注") if self._started else tr("开始专注")),
                    bg=self.CORAL, fg=self.ON_PRIMARY, state="normal",
                    activebackground=self.PRIMARY_ACTIVE)
            else:
                self.btn_pause.configure(
                    text=tr("暂停守护"), bg=self.NEUTRAL, fg=self.NEUTRAL_FG,
                    state="normal", activebackground=self.NEUTRAL_HOVER)
        except Exception:
            pass

    # ---------------- 界面 ----------------
    def _build_ui(self, rebuild=False):
        """建界面；rebuild=True 时只清空并重建内容，不新建 Tk 根窗口。

        切换语言靠整窗重建实现（Tkinter 没法给已有控件批量换文案），
        重建时保留窗口尺寸与全部运行态（计时、判定、统计都不受影响）。
        """
        if not rebuild:
            self.root = tk.Tk()
            self.root.report_callback_exception = self._tk_error
        else:
            try:
                if self._banner_job is not None:
                    self.banner.after_cancel(self._banner_job)
                    self._banner_job = None
            except Exception:
                pass
            for w in list(self.root.winfo_children()):
                try:
                    w.destroy()
                except Exception:
                    pass
        self._settings_win = None
        self.root.title(tr(APP_NAME))
        self.root.configure(bg=self.BG)
        self.root.resizable(True, True)       # 允许自由放大 / 缩小
        self.root.minsize(640, 540)           # 再小则靠滚动查看全部内容
        self._setup_styles()

        # 整窗底图：不再单占一条带子，而是垫在内容区最底层（见 _build_ui 末尾）
        self.art_canvas = None
        self._art_photo = None
        self._art_key = None
        self._art_src = None
        self._art_src_name = None
        self._art_job = None
        self._art_item = None
        self._art_gap = None

        # 可滚动内容区：窗口缩小时仍能滚动查看所有卡片
        shell = tk.Frame(master=self.root, bg=self.BG)
        shell.pack(fill="both", expand=True)
        shell.columnconfigure(0, weight=1)
        shell.rowconfigure(0, weight=1)
        self.scroll_canvas = tk.Canvas(shell, bg=self.BG,
                                       highlightthickness=0, bd=0)
        self.scroll_canvas.grid(row=0, column=0, sticky="nsew")
        # 自绘细滚动条：系统原生 Scrollbar 在 Windows 上不上色，跟主题打架
        self.scrollbar = tk.Canvas(shell, width=10, bg=self.BG,
                                   highlightthickness=0, bd=0)
        self.scrollbar.bind("<Button-1>", self._sb_press)
        self.scrollbar.bind("<B1-Motion>", self._sb_drag)
        self.scrollbar.bind("<ButtonRelease-1>", self._sb_release)
        self.scrollbar.bind("<Enter>", lambda e: self._sb_paint(hover=True))
        self.scrollbar.bind("<Leave>", lambda e: self._sb_paint(hover=False))
        self.scrollbar.bind("<Configure>", lambda e: self._sb_paint())
        self._sb_first, self._sb_last = 0.0, 1.0
        self._sb_grab = None
        self._sb_hover = False
        # 内容装得下时自动收起滚动条，界面更干净；装不下才露出来
        self.scroll_canvas.configure(yscrollcommand=self._on_scroll_set)
        self.content = tk.Frame(self.scroll_canvas, bg=self.BG)
        self._content_win = self.scroll_canvas.create_window(
            (0, 0), window=self.content, anchor="nw")
        # 底图必须最先创建：后来 pack 的卡片才会压在它上面
        if self.cfg.get("bg_art", True):
            # 先占住内容底部一段透气区：滚到底时插画能整块露出来，不然被卡片压满
            self._art_gap = tk.Frame(self.content, bg=self.BG, height=ART_BOTTOM_GAP)
            self._art_gap.pack(side="bottom", fill="x")
            self._build_art_bg(self.content)

        def _on_content_configure(_e=None):
            self.scroll_canvas.configure(scrollregion=self.scroll_canvas.bbox("all"))
            self._on_art_configure()

        self.content.bind("<Configure>", _on_content_configure)
        self.scroll_canvas.bind("<Configure>", lambda e: self.scroll_canvas.itemconfig(
            self._content_win, width=e.width))
        # 拉伸窗口时 <Configure> 每帧都来，直接重绘会卡；交给防抖（先对齐、后画）
        self.scroll_canvas.bind("<Configure>", self._on_art_configure, add="+")
        self.scroll_canvas.bind_all("<MouseWheel>", self._on_wheel)

        self._load_images()
        if self.badge_img:
            try:
                self.root.iconphoto(True, self.badge_img)
            except Exception:
                pass

        # 主窗字体一律走 _fs / _fm：用户选「大」时整窗等比放大（设置窗不缩放）
        f_title = self._fs(11, "bold")
        f_body = self._fs(10)
        f_small = self._fs(9)
        f_tiny = self._fs(8)

        # ============ 品牌条 96px：标题 + 隐私说明 + 右上工具 ============
        self.banner = tk.Frame(self.content, bg=self.CARD, height=96)
        self.banner.pack(fill="x")
        self.banner.pack_propagate(False)
        self._banner_job = None
        self._banner_scaled = None
        self.banner.bind("<Configure>", self._on_banner_resize)

        # 顶栏右上角现在是一排工具，装饰弧线会和按钮叠在一起，这里不再画
        self.banner_decor = None

        _bl = tk.Frame(self.banner, bg=self.CARD)
        _bl.place(x=18, y=13)
        self.lbl_app_name = tk.Label(_bl, text=tr(APP_NAME),
                                     font=self._fs(18, "bold"),
                                     bg=self.CARD, fg=self.BANNER_INK, anchor="w")
        self.lbl_app_name.pack(anchor="w")
        _bs = tk.Frame(_bl, bg=self.CARD)
        _bs.pack(anchor="w", pady=(3, 0))
        tk.Label(_bs, text="\u25cf", font=self._fs(6), bg=self.CARD,
                 fg=self.GREEN).pack(side="left", padx=(0, 5))
        tk.Label(_bs, text=tr("纯本地 · 不截屏 · 不联网"), font=f_tiny,
                 bg=self.CARD, fg=self.BANNER_SUB).pack(side="left")

        # 右上工具组：语言按钮 ｜ 设置 · 我的数据 · 使用说明
        # 「退出」不在这里：标题栏右上角已有 ✕，同一个动作放两个入口只剩误触风险
        _bt = tk.Frame(self.banner, bg=self.CARD)
        _bt.place(relx=1.0, x=-12, y=10, anchor="ne")

        # 从右往左摆（先摆的最靠右）
        for _txt, _cmd in ((tr("使用说明"), self.open_manual),
                           (tr("我的数据"), self.open_stats),
                           (tr("设置"), self.open_settings)):
            _b = tk.Button(_bt, text=_txt, font=f_tiny, bg=self.CARD,
                           fg=self.GRAY, relief="flat", bd=0, padx=7, pady=4,
                           cursor="hand2", activebackground=self.NEUTRAL,
                           activeforeground=self.INK, command=_cmd)
            _b.pack(side="right", padx=(2, 0))
        tk.Frame(_bt, bg=self.TRACK, width=1, height=16).pack(
            side="right", padx=(9, 9))

        # 语言按钮：地球图标 + 当前语言 + 折角。不懂中文的人也能靠地球猜到这里换语言
        _lbg = soft_accent(self.PRIMARY, self.CARD, light=0.86, dark=0.66)
        _lb = tk.Frame(_bt, bg=_lbg, cursor="hand2")
        _lb.pack(side="right")
        self.lang_btn = _lb
        _gl = tk.Canvas(_lb, width=15, height=15, bg=_lbg,
                        highlightthickness=0, bd=0, cursor="hand2")
        _gl.pack(side="left", padx=(9, 0), pady=8)
        self.lang_icon = _gl
        self.lbl_lang = tk.Label(_lb, text=("中文" if not is_en() else "EN"),
                                 font=self._fs(9, "bold"),
                                 bg=_lbg, fg=self.INK, cursor="hand2")
        self.lbl_lang.pack(side="left", padx=(5, 0), pady=5)
        _ar = tk.Label(_lb, text="\u25be", font=self._fs(7),
                       bg=_lbg, fg=self.PRIMARY, cursor="hand2")
        _ar.pack(side="left", padx=(3, 8), pady=5)
        self.lbl_lang_arrow = _ar
        self._draw_lang_button()
        for _w in (_lb, _gl, self.lbl_lang, _ar):
            _w.bind("<Button-1>", lambda e: self.open_lang_menu())

        # ============ Hero：状态 + 时钟 + 主操作 ============
        hero = tk.Frame(self.content, bg=self.CARD,
                        highlightbackground=self.BORDER, highlightthickness=1)
        hero.pack(fill="x", padx=14, pady=(14, 8))
        # 状态色只给胶囊圆点用（曾经在卡片左缘画 4px 色条，用户反馈像"黑竖条"，已移除）
        self._state_color = self.GRAY

        htop = tk.Frame(hero, bg=self.CARD)
        htop.pack(fill="x", padx=(18, 14), pady=(13, 0))
        _pill_bg = soft_accent(self.GRAY, self.CARD, light=0.86, dark=0.74)
        self.state_pill = tk.Frame(htop, bg=_pill_bg)
        self.state_pill.pack(side="left")
        self.state_dot = tk.Canvas(self.state_pill, width=9, height=9,
                                   bg=_pill_bg, highlightthickness=0, bd=0)
        self.state_dot.pack(side="left", padx=(9, 0))
        self.state_dot.create_oval(1, 1, 8, 8, fill=self._state_color,
                                   outline="", tags=("dot",))
        self.lbl_state = tk.Label(self.state_pill, text=tr("已暂停"),
                                  font=self._fs(9, "bold"),
                                  bg=_pill_bg, fg=self.INK)
        self.lbl_state.pack(side="left", padx=(6, 10), pady=3)

        self.lbl_streak = tk.Label(htop, text=tr("0 秒"),
                                   font=self._fm(11, "bold"),
                                   bg=self.CARD, fg=self.INK)
        self.lbl_streak.pack(side="right")
        tk.Label(htop, text=tr("连续专注"), font=f_tiny, bg=self.CARD,
                 fg=self.GRAY).pack(side="right", padx=(0, 6))
        hmid = tk.Frame(hero, bg=self.CARD)
        hmid.pack(fill="x", padx=(18, 14), pady=(6, 0))
        _cb = tk.Frame(hmid, bg=self.CARD)
        _cb.pack(side="left", anchor="w")
        self.lbl_clock = tk.Label(_cb, text="00:00", font=self._fm(38, "bold"),
                                  bg=self.CARD, fg=self.CORAL, anchor="w")
        self.lbl_clock.pack(anchor="w")
        _sub = tk.Frame(_cb, bg=self.CARD)
        _sub.pack(anchor="w", pady=(1, 0))
        self.lbl_clock_sub = tk.Label(_sub, text=tr("未开始"), font=f_tiny,
                                      bg=self.CARD, fg=self.GRAY, anchor="w")
        self.lbl_clock_sub.pack(side="left")
        self.lbl_ring_state = tk.Label(_sub, text="", font=f_tiny, bg=self.CARD,
                                       fg=self.FAINT, anchor="w")
        self.lbl_ring_state.pack(side="left", padx=(8, 0))

        _stats = tk.Frame(hmid, bg=self.CARD)
        _stats.pack(side="right", anchor="s", pady=(0, 4))
        for _i, (_key, _attr) in enumerate((("专注(分)", "lbl_stat_focus"),
                                            ("分心(分)", "lbl_stat_distract"),
                                            ("弹窗(次)", "lbl_stat_popup"))):
            if _i:
                tk.Frame(_stats, bg=self.TRACK, width=1, height=30).grid(
                    row=0, column=_i * 2 - 1, padx=(10, 0))
            _cell = tk.Frame(_stats, bg=self.CARD)
            _cell.grid(row=0, column=_i * 2, padx=(10, 0) if _i else 0, sticky="e")
            _v = tk.Label(_cell, text="0", font=self._fm(15, "bold"),
                          bg=self.CARD, fg=self.INK)
            _v.pack(anchor="e")
            tk.Label(_cell, text=tr(_key), font=f_tiny, bg=self.CARD,
                     fg=self.GRAY).pack(anchor="e")
            setattr(self, _attr, _v)

        hact = tk.Frame(hero, bg=self.CARD)
        hact.pack(fill="x", padx=(18, 14), pady=(12, 0))
        self.btn_pause = tk.Button(hact, text=tr("开始专注"),
                                   font=self._fs(10, "bold"),
                                   bg=self.CORAL, fg=self.ON_PRIMARY, relief="flat",
                                   bd=0, padx=20, pady=7, cursor="hand2",
                                   activebackground=self.PRIMARY_ACTIVE,
                                   command=self.toggle_pause)
        self.btn_pause.pack(side="left")

        _learn = tk.Button(hact, text=tr("这一刻算学习"), font=f_small,
                           bg=self.CARD_ALT, fg=self.INK, relief="flat", bd=0,
                           padx=10, pady=6, cursor="hand2",
                           activebackground=self.NEUTRAL_HOVER,
                           command=self.open_learn_dialog)
        _learn.pack(side="left", padx=(10, 0))

        _pomo = tk.Frame(hact, bg=self.CARD)
        _pomo.pack(side="right")
        self.tomato_c = tk.Canvas(_pomo, width=116, height=14, bg=self.CARD,
                                  highlightthickness=0, bd=0)
        self.tomato_c.pack(side="left")
        self.lbl_tomato_n = tk.Label(_pomo, text=tr("0 个"), font=f_tiny,
                                     bg=self.CARD, fg=self.GRAY)
        self.lbl_tomato_n.pack(side="left", padx=(4, 0))

        # ===== 计时设置带：番茄钟紧跟时钟（浅底 + 顶部细线，不另开卡片）=====
        # 与上方按钮组留 16px：按钮是"动作"，下面是"设置"，防止鼠标下滑误触勾选框
        self.pomo_band = tk.Frame(hero, bg=self.CARD_ALT)
        self.pomo_band.pack(fill="x", pady=(16, 0))
        tk.Frame(self.pomo_band, bg=self.TRACK, height=1).pack(fill="x")
        _band = tk.Frame(self.pomo_band, bg=self.CARD_ALT)
        _band.pack(fill="x", padx=(18, 14), pady=(6, 8))
        _band.columnconfigure(1, weight=1)
        tk.Label(_band, text=tr("番茄钟"), font=f_tiny, bg=self.CARD_ALT,
                 fg=self.GRAY, anchor="w").grid(
                     row=0, column=0, sticky="w", padx=(0, 12))
        _bb = tk.Frame(_band, bg=self.CARD_ALT)
        _bb.grid(row=0, column=1, sticky="ew")
        self._pomo_row = _bb

        self.focus_min_var = tk.StringVar(value=str(self.pomo_focus_sec // 60))
        self.break_min_var = tk.StringVar(value=str(self.pomo_break_sec // 60))

        # 数值组从右往左摆：窄窗时先压提示文字，不挤掉数字框
        tk.Label(_bb, text=tr("分"), font=f_tiny, bg=self.CARD_ALT,
                 fg=self.INK).pack(side="right", padx=(3, 0))
        self.spin_break = ttk.Spinbox(_bb, from_=1, to=60, width=3, font=f_small,
                                      textvariable=self.break_min_var,
                                      command=self.on_pomo_change,
                                      style="Pomo.TSpinbox",
                                      justify="center")
        self.spin_break.pack(side="right")
        self.spin_break.bind("<FocusOut>", lambda e: self.on_pomo_change())
        tk.Label(_bb, text=tr("休息"), font=f_tiny, bg=self.CARD_ALT,
                 fg=self.INK).pack(side="right", padx=(0, 4))
        tk.Frame(_bb, bg=self.TRACK, width=1, height=14).pack(
            side="right", padx=(11, 11))
        tk.Label(_bb, text=tr("分"), font=f_tiny, bg=self.CARD_ALT,
                 fg=self.INK).pack(side="right", padx=(3, 0))
        self.spin_focus = ttk.Spinbox(_bb, from_=1, to=120, width=3, font=f_small,
                                      textvariable=self.focus_min_var,
                                      command=self.on_pomo_change,
                                      style="Pomo.TSpinbox",
                                      justify="center")
        self.spin_focus.pack(side="right")
        self.spin_focus.bind("<FocusOut>", lambda e: self.on_pomo_change())
        # 回车即提交；不打字过程绑定（<Key>）——否则夹紧回写会把光标顶走
        for _w in (self.spin_focus, self.spin_break):
            _w.bind("<Return>", self._on_pomo_enter)
            _w.bind("<KP_Enter>", self._on_pomo_enter)
        tk.Label(_bb, text=tr("专注"), font=f_tiny, bg=self.CARD_ALT,
                 fg=self.INK).pack(side="right", padx=(0, 4))

        self.pomo_var = tk.BooleanVar(value=self.pomo_enabled)
        self.chk_pomo = tk.Checkbutton(
            _bb, text=tr("番茄钟周期"), variable=self.pomo_var,
            font=f_small, bg=self.CARD_ALT, fg=self.INK,
            activebackground=self.CARD_ALT, selectcolor=self.INPUT_BG,
            command=self.on_pomo_toggle)
        self.chk_pomo.pack(side="left")
        self.lbl_pomo_hint = tk.Label(
            _bb, text=self._pomo_hint_text(False),
            font=f_tiny, bg=self.CARD_ALT, fg=self.GRAY)
        self.lbl_pomo_hint.pack(side="left", padx=(8, 10))
        self._band_job = None
        self.pomo_band.bind("<Configure>", self._on_pomo_band_resize)

        # 当前窗口 / 判定说明：两行极轻的小字。原来靠纯色底当「无卡提示」，
        # 现在底下是插画，裸字会花，给一条与卡片同色的浅条兜住。
        _inf = tk.Frame(self.content, bg=self.CARD)
        _inf.pack(fill="x", padx=14, pady=(0, 8))
        _in2 = tk.Frame(_inf, bg=self.CARD)
        _in2.pack(fill="x", padx=12, pady=(5, 6))
        self.lbl_window = tk.Label(_in2, text=tr("当前窗口：—"), font=f_tiny,
                                   bg=self.CARD, fg=self.GRAY, anchor="w",
                                   justify="left", wraplength=560)
        self.lbl_window.pack(fill="x")
        self.lbl_reason = tk.Label(_in2, text=tr("点「开始专注」启动"), font=f_tiny,
                                   bg=self.CARD, fg=self.FAINT, anchor="w",
                                   justify="left", wraplength=560)
        self.lbl_reason.pack(fill="x")

        # ============ 临时放行：一行 ============
        qc = tk.Frame(self.content, bg=self.CARD,
                      highlightbackground=self.BORDER, highlightthickness=1)
        qc.pack(fill="x", padx=14, pady=(0, 8))
        qrow = tk.Frame(qc, bg=self.CARD)
        qrow.pack(fill="x", padx=14, pady=(10, 0))
        tk.Label(qrow, text=tr("临时放行"), font=f_title, bg=self.CARD,
                 fg=self.INK).pack(side="left")

        _seg = tk.Frame(qrow, bg=self.CARD_ALT)
        _seg.pack(side="left", padx=(12, 6))
        for _m in (5, 10, 15, 30):
            _b = tk.Button(_seg, text=str(_m), font=f_small, bg=self.CARD_ALT,
                           fg=self.NEUTRAL_FG, relief="flat", bd=0, padx=7, pady=2,
                           activebackground=self.NEUTRAL_HOVER, cursor="hand2",
                           command=lambda mm=_m: self.start_quick_pause(mm))
            _b.pack(side="left", padx=1, pady=2)
        tk.Label(qrow, text=tr("分钟"), font=f_tiny, bg=self.CARD,
                 fg=self.GRAY).pack(side="left")

        # 右侧从右往左摆：立即恢复 / 开始放行 / 分钟 / 输入框 / 自定义
        self.btn_quick_resume = tk.Button(
            qrow, text=tr("立即恢复"), font=f_small, bg=self.CARD_ALT,
            fg=self.NEUTRAL_FG, relief="flat", bd=0, padx=9, pady=3,
            activebackground=self.NEUTRAL_HOVER, cursor="hand2",
            command=lambda: self.end_quick_pause(True))
        self.btn_quick_resume.pack(side="right")

        _go = tk.Button(qrow, text=tr("开始放行"), font=f_small, bg=self.TEAL,
                        fg=self.ON_PRIMARY, relief="flat", bd=0, padx=9, pady=3,
                        activebackground=self.PRIMARY_HOVER, cursor="hand2",
                        command=self.start_quick_pause_custom)
        _go.pack(side="right", padx=(0, 6))

        self.quick_min_var = tk.StringVar(value="20")
        _e = tk.Entry(qrow, textvariable=self.quick_min_var, font=f_small, width=4,
                      bg=self.INPUT_BG, fg=self.INPUT_FG, relief="solid", bd=1,
                      justify="center", insertbackground=self.INK)
        _e.pack(side="right", padx=(4, 4), ipady=2)
        tk.Label(qrow, text=tr("自定义"), font=f_tiny, bg=self.CARD,
                 fg=self.GRAY).pack(side="right", padx=(8, 0))

        self.lbl_quick = tk.Label(qc, text=tr("接电话 / 倒水时一键放行，到点自动恢复"),
                                  font=f_tiny, bg=self.CARD, fg=self.GRAY,
                                  anchor="w")
        self.lbl_quick.pack(fill="x", padx=14, pady=(3, 9))

        # ============ 本次标签：一行 ============
        gc = tk.Frame(self.content, bg=self.CARD,
                      highlightbackground=self.BORDER, highlightthickness=1)
        gc.pack(fill="x", padx=14, pady=(0, 8))
        gh = tk.Frame(gc, bg=self.CARD)
        gh.pack(fill="x", padx=14, pady=(10, 5))
        tk.Label(gh, text=tr("本次标签"), font=f_title, bg=self.CARD,
                 fg=self.INK).pack(side="left")
        tk.Label(gh, text=tr("记录会带上标签，可在「我的数据」按标签查看"),
                 font=f_tiny, bg=self.CARD, fg=self.GRAY).pack(side="right")
        self.tag_row = tk.Frame(gc, bg=self.CARD)
        self.tag_row.pack(fill="x", padx=14, pady=(0, 8))
        self._render_tag_chips()

        # ============ 判定方式：两行 ============
        mc = tk.Frame(self.content, bg=self.CARD,
                      highlightbackground=self.BORDER, highlightthickness=1)
        mc.pack(fill="x", padx=14, pady=(0, 8))
        mrow = tk.Frame(mc, bg=self.CARD)
        mrow.pack(fill="x", padx=14, pady=(10, 0))
        tk.Label(mrow, text=tr("判定方式"), font=f_title, bg=self.CARD,
                 fg=self.INK).pack(side="left")

        self.mode_var = tk.IntVar(value=0)
        _seg_on = soft_accent(self.CORAL, self.CARD)
        _mseg = tk.Frame(mrow, bg=self.CARD_ALT)
        _mseg.pack(side="left", padx=(12, 0))
        self._mode_radios = []
        for _v, _t in ((0, tr("智能判定")), (1, tr("聚焦模式"))):
            _rd = tk.Radiobutton(_mseg, text=_t, variable=self.mode_var, value=_v,
                                 indicatoron=0, font=f_small, padx=8, pady=2,
                                 bg=self.CARD_ALT, fg=self.INK,
                                 selectcolor=_seg_on,
                                 activebackground=self.NEUTRAL_HOVER,
                                 relief="flat", bd=0, cursor="hand2",
                                 command=self.on_mode_change)
            _rd.pack(side="left", padx=1, pady=2)
            self._mode_radios.append(_rd)

        _rules_btn = tk.Button(mrow, text=tr("管理规则"), font=f_small,
                               bg=self.CARD_ALT, fg=self.NEUTRAL_FG, relief="flat",
                               bd=0, padx=9, pady=3, cursor="hand2",
                               activebackground=self.NEUTRAL_HOVER,
                               command=self.open_rules)
        _rules_btn.pack(side="right")
        self.lbl_rules = tk.Label(mrow, text="", font=f_tiny, bg=self.CARD,
                                  fg=self.GRAY)
        self.lbl_rules.pack(side="right", padx=(0, 8))

        mline = tk.Frame(mc, bg=self.CARD)
        mline.pack(fill="x", padx=14, pady=(7, 0))
        self.lbl_target = tk.Label(mline, text=tr("聚焦目标：未锁定"), font=f_small,
                                   bg=self.CARD_ALT, fg=self.GRAY, anchor="w",
                                   padx=8, pady=3, wraplength=490)
        self.lbl_target.pack(side="left")
        for _t, _c in ((tr("锁定刚才的窗口"), self.lock_last),
                       (tr("更换目标..."), self.open_picker),
                       (tr("清除聚焦"), self.clear_focus)):
            _b = tk.Button(mline, text=_t, font=f_small, bg=self.CARD,
                           fg=self.INK, relief="flat", bd=0, padx=8, pady=3,
                           cursor="hand2", activebackground=self.CARD_ALT,
                           command=_c)
            _b.pack(side="left", padx=(8, 0))

        self.lbl_judge = tk.Label(mc, text=tr("判定：—"), font=f_tiny, bg=self.CARD,
                                  fg=self.FAINT, anchor="w", justify="left",
                                  wraplength=560)
        self.lbl_judge.pack(fill="x", padx=14, pady=(6, 9))

        # ============ 底部状态条 ============
        # 固定在窗口最底（不进滚动区）：底图铺满后，这条原来用 CARD_ALT 的浅条
        # 和插画底色几乎同色，文字像直接贴在画上；改成卡片白底 + 1 px 分隔线，
        # 并让它始终压在窗口底边，插画在它之上结束，不会被横切一刀。
        bar = tk.Frame(shell, bg=self.CARD)
        self.footer_bar = bar
        bar.grid(row=1, column=0, columnspan=2, sticky="ew")
        tk.Frame(bar, bg=self.BORDER, height=1).pack(side="top", fill="x")
        # 右侧先摆：窗口被拖窄时优先保住阈值与版本，压缩左侧那行滚动痕迹
        tk.Label(bar, text="v" + APP_VERSION, font=self._fm(8),
                 bg=self.CARD, fg=self.FAINT).pack(side="right", padx=(0, 14))
        self.lbl_hint = tk.Label(bar, text=tr("阈值 %d 秒 · 每 %d 秒检测") % (
            self.threshold, self.poll), font=f_tiny, bg=self.CARD, fg=self.GRAY)
        self.lbl_hint.pack(side="right", padx=(0, 12))
        self.lbl_footer = tk.Label(bar, text=tr("日志：focus_log.csv"), font=f_tiny,
                                   bg=self.CARD, fg=self.INK, anchor="w")
        self.lbl_footer.pack(side="left", fill="x", expand=True, padx=(14, 8), pady=6)

        # 按实际内容高度定初始窗口；用户上次调整过则恢复其尺寸
        self._fit_text_widths()          # 先按当前语言的实际字宽补齐写死的宽度
        self.root.update_idletasks()
        if rebuild:
            # 重建时保持当前窗口尺寸，只补足内容所需的最小宽度（英文文案普遍更长）
            cur_w = max(1, self.root.winfo_width())
            cur_h = max(1, self.root.winfo_height())
            need_w = self.content.winfo_reqwidth() + 8
            avail = max(520, self._screen_avail_h() - 24)
            self.root.geometry("%dx%d" % (max(cur_w, need_w), min(cur_h, avail)))
            self._refresh_rules()
            self._draw_timer()
            self.root.after(40, self._draw_art_bg)
            return
        req_h = self.content.winfo_reqheight() + 24
        req_w = self.content.winfo_reqwidth() + 8      # 内容宽度，避免按钮被右边缘裁掉
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        # 高度上限取「屏幕可用高 − 24」（扣任务栏），窗口绝不越出屏幕，放不下就滚动
        avail = max(520, self._screen_avail_h() - 24)
        w, h = max(660, min(req_w, sw - 80)), min(req_h, avail)
        cw, ch = self.cfg.get("win_w"), self.cfg.get("win_h")
        if (isinstance(cw, int) and isinstance(ch, int)
                and 640 <= cw <= min(1600, sw)
                and 480 <= ch <= min(1400, avail)):
            w, h = cw, ch
        h = min(h, avail)
        self.root.geometry("%dx%d+%d+%d" % (
            w, h, (sw - w) // 2, max(0, (sh - h) // 2 - 20)))

        self.root.protocol("WM_DELETE_WINDOW", self.request_quit)
        self._refresh_rules()
        self._sync_pause_button()
        self._draw_timer()
        self.root.update_idletasks()
        self._draw_art_bg()

    def _refit_main_window(self):
        """字号切换后按新内容重排主窗尺寸：宽够用、高装得下（屏幕放不下才滚动）。"""
        try:
            self.root.update_idletasks()
            sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
            x, y = self.root.winfo_x(), self.root.winfo_y()
            need_w = self.content.winfo_reqwidth() + 8
            need_h = self.content.winfo_reqheight() + 24
            w = max(self.root.winfo_width(), 660, need_w)
            w = min(w, max(660, sw - 80))
            avail = max(520, self._screen_avail_h() - 24)
            h = min(max(need_h, 480), avail)
            x = max(0, min(x, sw - w))
            y = max(0, min(y, sh - h))
            self.root.geometry("%dx%d+%d+%d" % (w, h, x, y))
            self.root.after(40, self._draw_art_bg)
        except Exception:
            pass

    def _pomo_hint_text(self, short=False):
        if self.pomo_enabled:
            return tr("到点提醒") if short else tr("到点提醒 · 休息免打扰")
        return tr("只计时") if short else tr("关闭时只计时，不打断")

    def _on_pomo_band_resize(self, event=None):
        """防抖：等布局稳定后再决定提示用长句、短句还是收起。"""
        if getattr(self, "_band_job", None) is not None:
            try:
                self.root.after_cancel(self._band_job)
            except Exception:
                pass
        try:
            self._band_job = self.root.after(60, self._fit_pomo_band)
        except Exception:
            self._band_job = None

    def _fit_pomo_band(self, event=None):
        """窄窗自动换短提示 / 收起提示，避免被挤成半截字母。"""
        try:
            row_w = self._pomo_row.winfo_width()
            if row_w < 160:
                return
            hint = self.lbl_pomo_hint
            fnt = tkfont.Font(root=self.root, font=hint.cget("font"))
            base = self.chk_pomo.winfo_reqwidth() + 18
            base += sum(c.winfo_reqwidth() for c in self._pomo_row.winfo_children()
                        if c not in (hint, self.chk_pomo))
            full, short = self._pomo_hint_text(False), self._pomo_hint_text(True)
            if row_w >= base + fnt.measure(full):
                text, show = full, True
            elif row_w >= base + fnt.measure(short):
                text, show = short, True
            else:
                text, show = "", False
            if not show:
                if hint.winfo_ismapped():
                    hint.pack_forget()
                return
            if hint.cget("text") != text:
                hint.configure(text=text)
            if not hint.winfo_ismapped():
                hint.pack(side="left", padx=(8, 10))
        except Exception:
            pass

    def _draw_lang_button(self):
        """语言按钮配色随主题重算：混色生成的底色不在色板反查表里。"""
        try:
            bg = soft_accent(self.PRIMARY, self.CARD, light=0.86, dark=0.66)
            self.lang_btn.configure(bg=bg)
            self.lbl_lang.configure(bg=bg, fg=self.INK)
            self.lbl_lang_arrow.configure(bg=bg, fg=self.PRIMARY)
            c = self.lang_icon
            c.configure(bg=bg)
            # 同理复用图元：只换描边色，不删了重画
            ids = getattr(self, "_lang_ids", None)
            if ids and getattr(self, "_lang_cv", None) is c:
                try:
                    c.itemconfigure(ids[0], outline=self.PRIMARY)
                    c.itemconfigure(ids[1], fill=self.PRIMARY)
                    c.itemconfigure(ids[2], outline=self.PRIMARY)
                except Exception:
                    ids = None
            if not ids or getattr(self, "_lang_cv", None) is not c:
                c.delete("all")
                self._lang_ids = [
                    c.create_oval(1.5, 1.5, 13.5, 13.5, outline=self.PRIMARY, width=1.4),
                    c.create_line(1.5, 7.5, 13.5, 7.5, fill=self.PRIMARY, width=1.1),
                    c.create_oval(5.0, 1.6, 10.0, 13.4, outline=self.PRIMARY, width=1.1),
                ]
                self._lang_cv = c
        except Exception:
            pass

    def open_lang_menu(self):
        """顶栏语言按钮 -> 自绘下拉：两项各用母语，当前项打勾。"""
        old = getattr(self, "_lang_menu", None)
        if old is not None:
            try:
                if old.winfo_exists():
                    old.destroy()
                    self._lang_menu = None
                    return
            except Exception:
                pass
            self._lang_menu = None
        try:
            bx = self.lang_btn.winfo_rootx()
            by = self.lang_btn.winfo_rooty() + self.lang_btn.winfo_height() + 4
            bw = self.lang_btn.winfo_width()
        except Exception:
            return

        f_small = ("Microsoft YaHei", 9)
        menu = tk.Toplevel(self.root)
        self._lang_menu = menu
        menu.overrideredirect(True)
        menu.configure(bg=self.BORDER)
        try:
            menu.attributes("-topmost", True)
        except Exception:
            pass
        box = tk.Frame(menu, bg=self.CARD)
        box.pack(fill="both", expand=True, padx=1, pady=1)
        cur = get_lang()

        def close(_e=None):
            try:
                menu.destroy()
            except Exception:
                pass
            if getattr(self, "_lang_menu", None) is menu:
                self._lang_menu = None

        for code in ("zh", "en"):
            sel = (code == cur)
            row = tk.Frame(box, bg=self.CARD, cursor="hand2")
            row.pack(fill="x")
            tick = tk.Canvas(row, width=13, height=13, bg=self.CARD,
                             highlightthickness=0, bd=0, cursor="hand2")
            tick.pack(side="left", padx=(6, 0), pady=6)
            if sel:
                tick.create_line(2.0, 6.8, 5.2, 10.2, 11.0, 2.8,
                                 fill=self.CORAL, width=1.8,
                                 capstyle="round", joinstyle="round")
            lb = tk.Label(row, text=LANG_NAMES.get(code, code), font=f_small,
                          bg=self.CARD, fg=self.INK, anchor="w", cursor="hand2")
            lb.pack(side="left", fill="x", expand=True, padx=(5, 26), pady=5)

            def pick(_e=None, c=code):
                close()
                self.on_language_change(c)

            tiles = (row, tick, lb)

            def enter(_e=None, ws=tiles):
                for x in ws:
                    try:
                        x.configure(bg=self.NEUTRAL)
                    except Exception:
                        pass

            def leave(_e=None, ws=tiles):
                for x in ws:
                    try:
                        x.configure(bg=self.CARD)
                    except Exception:
                        pass

            for x in tiles:
                x.bind("<Button-1>", pick)
                x.bind("<Enter>", enter)
                x.bind("<Leave>", leave)

        menu.update_idletasks()
        mw = max(112, menu.winfo_reqwidth())
        mh = menu.winfo_reqheight()
        sw, sh = menu.winfo_screenwidth(), menu.winfo_screenheight()
        x = max(0, min(bx + bw - mw, sw - mw))
        y = max(0, min(by, sh - mh))
        menu.geometry("%dx%d+%d+%d" % (mw, mh, x, y))
        try:
            menu.focus_force()
            menu.bind("<Escape>", close)
            menu.bind("<FocusOut>", close)
        except Exception:
            pass

    def open_settings(self):
        """设置窗：七组可折叠（判定 / 番茄 / 提醒 / 启动 / 界面 / 外观 / 隐私）。

        窗口带系统标题栏，可自由拖动，也可最小化；位置只在首次打开时算一次，
        之后完全交给用户，不再每次刷新时强行归位。展开状态保存在 settings_open。
        """
        old = getattr(self, "_settings_win", None)
        if old is not None:
            try:
                if old.winfo_exists():
                    old.deiconify()
                    old.lift()
                    old.focus_force()
                    return
            except Exception:
                pass
        self._build_settings_win()

    # ==================== 设置窗 v2：分组 + 折叠 + 摘要行 ====================
    # 尺寸全部写死：窗宽 420（中英同宽，英文版不截断全靠这一条硬约束），
    # 组标题行 30px（展开竖条与它严格等高，多组展开时首尾相接）。
    S_WIN_W = 420
    S_HEAD_H = 30
    S_LEFT = 14          # 标题行左右内边距
    S_BODY_L = 30        # 内容区左缩进（与标题行文字左缘对齐）
    S_BODY_R = 14
    S_LABEL_W = 108      # 行首标签列宽（「提醒冷却」「今日目标」「字号」等）
    S_GROUP_TITLES = {
        "judge": "判定", "pomo": "番茄", "alert": "提醒", "startup": "启动",
        "ui": "界面", "theme": "外观", "privacy": "隐私",
    }
    S_SCALE_LABELS = {"compact": "紧凑", "normal": "标准", "large": "大"}
    S_THRESHOLD_PRESETS = (3, 5, 8, 10)
    _RESET_KEEP = ("lang", "win_w", "win_h", "tags", "learned", "active_tag")

    def _s_open_keys(self):
        """读 settings_open：只认合法组 key、去重、空则回落 ["judge"]。"""
        raw = self.cfg.get("settings_open")
        out = []
        if isinstance(raw, list):
            for k in raw:
                if isinstance(k, str) and k in SETTINGS_GROUPS and k not in out:
                    out.append(k)
        return out or ["judge"]

    def _build_settings_win(self):
        """设置窗 v2：七组可折叠，默认只展开「判定」。

        窗口 420 宽、不可缩放、带系统标题栏；窗内不再有「设置」大标题
        （系统标题栏已写明），第一组直接顶上来，上内边距 12。
        """
        win = tk.Toplevel(self.root)
        self._settings_win = win
        win.title(tr("设置"))
        win.configure(bg=self.BG)
        win.transient(self.root)
        win.resizable(False, False)     # 不可缩放，但标题栏可拖动 / 可最小化
        if self.badge_img:
            try:
                win.iconphoto(True, self.badge_img)
            except Exception:
                pass

        self._s_open = self._s_open_keys()
        self._s_groups = {}
        self._s_foot_state = "normal"
        self._s_preview_btn = None

        # 变量先建好：窗口关掉后残留的 after 回调也不会 AttributeError
        self._thr_custom_var = tk.StringVar(
            value=str(max(2, min(60, int(self.threshold)))))
        self._cool_var = tk.StringVar(value=str(self.alert_cooldown_min))
        self.cool_on_var = tk.BooleanVar(
            value=bool(self.cfg.get("alert_cooldown", False)))
        self._goal_var = tk.StringVar(
            value=str(_cfg_int(self.cfg, "pomo_goal", 4, 0, 20)))
        self.sound_var = tk.BooleanVar(value=bool(self.cfg.get("sound_enabled", True)))
        self.start_min_var = tk.BooleanVar(
            value=bool(self.cfg.get("start_minimized", False)))
        self.privacy_var = tk.BooleanVar(
            value=bool(self.cfg["privacy_process_only"]))
        self.log_kb_var = tk.StringVar(value=str(self.cfg["log_max_kb"]))
        self.bg_art_var = tk.BooleanVar(value=bool(self.cfg.get("bg_art", True)))
        self.card_alpha_var = tk.DoubleVar(
            value=round(_cfg_float(self.cfg, "card_alpha", 0.70, 0.50, 1.0), 2))
        self._alpha_lbl = None
        self._alpha_hint = None
        self._theme_var = tk.StringVar(value=self.theme["name"])

        body = tk.Frame(win, bg=self.BG)
        body.pack(fill="x", pady=(12, 4))       # 第一组直接顶到标题栏下
        self._s_body = body
        for idx, key in enumerate(SETTINGS_GROUPS):
            self._s_add_group(body, idx, key)

        tk.Frame(win, bg=self.BORDER, height=1).pack(fill="x", side="bottom")
        foot = tk.Frame(win, bg=self.CARD_ALT, height=29)
        foot.pack(fill="x", side="bottom")
        foot.pack_propagate(False)
        self._s_foot = foot

        self._s_apply_open(resize=False)
        self._s_render_foot()
        self._s_refresh_summaries()

        h = self._s_target_height(win)
        pos = getattr(self, "_settings_pos", None)
        if isinstance(pos, tuple) and len(pos) == 2:
            x, y = pos
        else:
            x = self.root.winfo_rootx() + self.root.winfo_width() - self.S_WIN_W - 14
            y = self.root.winfo_rooty() + self.root.winfo_height() - h - 58
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        x = max(0, min(x, sw - self.S_WIN_W))
        y = max(0, min(y, sh - h))
        win.geometry("%dx%d+%d+%d" % (self.S_WIN_W, h, x, y))
        win.protocol("WM_DELETE_WINDOW", win.destroy)
        win.lift()

    # ---------- 窗口尺寸 ----------
    def _screen_avail_h(self, win=None):
        """屏幕可用高度（扣掉任务栏）。优先 Win32 工作区，失败退回屏高。

        用工作区而不是整屏，是为了让「全展开 726px + 标题栏」在 1366×768
        这种常见笔记本屏上不钻到任务栏底下。
        """
        try:
            rect = wt.RECT()
            if user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):
                h = rect.bottom - rect.top
                if h > 200:
                    return h
        except Exception:
            pass
        try:
            return (win or self.root).winfo_screenheight()
        except Exception:
            return 900

    def _s_target_height(self, win):
        """按内容算窗高：全展开超屏时就地收起最早展开的组，不加滚动条。"""
        try:
            win.update_idletasks()
        except Exception:
            return 371
        avail = max(240, self._screen_avail_h(win) - 40)
        changed = False
        while win.winfo_reqheight() > avail and len(self._s_open) > 1:
            self._s_open.pop(0)          # 最早展开的那组先收起
            changed = True
            self._s_apply_open(resize=False)
            try:
                win.update_idletasks()
            except Exception:
                break
        if changed:
            self.cfg["settings_open"] = list(self._s_open)
            save_config(self.cfg)
        try:
            return min(max(1, win.winfo_reqheight()), avail)
        except Exception:
            return 371

    def _s_relayout(self, resize=True):
        """展开 / 折叠后重排窗口高度（宽固定 420，位置原地不动）。"""
        win = self._settings_win
        try:
            if win is None or not win.winfo_exists():
                return
        except Exception:
            return
        if not resize:
            return
        h = self._s_target_height(win)
        try:
            x, y = win.winfo_x(), win.winfo_y()
        except Exception:
            return
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        x = max(0, min(x, sw - self.S_WIN_W))
        y = max(0, min(y, sh - h))
        try:
            win.geometry("%dx%d+%d+%d" % (self.S_WIN_W, h, x, y))
        except Exception:
            pass

    # ---------- 组 ----------
    def _s_add_group(self, parent, idx, key):
        f_small = ("Microsoft YaHei", 9)        # 设置窗固定字号：不跟 ui_scale 放大
        f_tiny = ("Microsoft YaHei", 8)
        grp = tk.Frame(parent, bg=self.BG)
        grp.pack(fill="x")
        gh = tk.Frame(grp, bg=self.BG, height=self.S_HEAD_H)
        gh.pack(fill="x")
        gh.pack_propagate(False)
        car = tk.Label(gh, text="\u25b6", font=f_small, bg=self.BG, fg=self.GRAY)
        car.pack(side="left", padx=(self.S_LEFT, 0))
        title = tk.Label(gh, text=tr(self.S_GROUP_TITLES[key]),
                         font=("Microsoft YaHei", 9, "bold"), bg=self.BG, fg=self.INK)
        title.pack(side="left", padx=(2, 0))
        sumlab = tk.Label(gh, text="", font=f_tiny, bg=self.BG, fg=self.GRAY)
        sumlab.pack(side="right", padx=(12, self.S_LEFT))
        bar = tk.Frame(gh, bg=self.PRIMARY, width=2)     # 展开才 place 出来
        gb = tk.Frame(grp, bg=self.BG)
        if idx:          # 组间 1px 分隔线绝对定位，不占布局（标题行仍是纯净 30px）
            tk.Frame(grp, bg=self.TRACK, height=1).place(x=0, y=0, relwidth=1)
        self._s_groups[key] = {"grp": grp, "gh": gh, "gb": gb, "bar": bar,
                               "car": car, "title": title, "sum": sumlab}

        def paint(bg, car_fg=None):
            for w in (gh, car, title, sumlab):
                try:
                    w.configure(bg=bg)
                except Exception:
                    pass
            if car_fg is not None:
                try:
                    car.configure(fg=car_fg)
                except Exception:
                    pass

        def enter(_e):
            paint(self.NEUTRAL, self.INK)

        def leave(_e):
            paint(self.BG, self.GRAY)

        def click(_e=None):
            self._s_toggle(key)

        for w in (gh, car, title, sumlab):
            try:
                w.configure(cursor="hand2")
                w.bind("<Button-1>", click)
                w.bind("<Enter>", enter)
                w.bind("<Leave>", leave)
            except Exception:
                pass

        builder = getattr(self, "_s_body_" + key, None)
        if builder is not None:
            builder(gb)

    def _s_toggle(self, key):
        if key in self._s_open:
            self._s_open.remove(key)
        else:
            self._s_open.append(key)
        self.cfg["settings_open"] = list(self._s_open)
        save_config(self.cfg)
        self._s_apply_open()

    def _s_apply_open(self, resize=True):
        """按展开状态 pack / forget 各组内容，并刷新箭头、竖条与摘要。"""
        for key in SETTINGS_GROUPS:
            info = self._s_groups.get(key)
            if not info:
                continue
            gb, bar, car = info["gb"], info["bar"], info["car"]
            try:
                if key in self._s_open:
                    if not gb.winfo_manager():
                        gb.pack(fill="x", padx=(self.S_BODY_L, self.S_BODY_R),
                                pady=(0, 6))
                    bar.place(x=0, y=0, relheight=1)
                    car.configure(text="\u25bc")
                else:
                    if gb.winfo_manager():
                        gb.pack_forget()
                    bar.place_forget()
                    car.configure(text="\u25b6")
            except Exception:
                pass
        self._s_refresh_summaries()
        self._s_sync_preview()
        if resize:
            self._s_relayout()

    # ---------- 摘要行 ----------
    def _s_summary_text(self, key):
        """折叠行右侧的「值1 · 值2」摘要；展开时隐藏，避免与正文重复。"""
        if key == "judge":
            thr = _cfg_int(self.cfg, "threshold", DISTRACT_THRESHOLD, 1, 3600)
            cool = _cfg_int(self.cfg, "alert_cooldown_min", 5, 1, 30)
            if not self.cfg.get("alert_cooldown", False):
                return tr("%d 秒 · 冷却关") % thr
            return tr("%d 秒 · 冷却 %d 分") % (thr, cool)
        if key == "pomo":
            goal = _cfg_int(self.cfg, "pomo_goal", 4, 0, 20)
            if goal == 0:
                return tr("不设目标")
            # 中文摘要按设计稿写成「4 个」；英文补上单位，光一个 4 读不出含义
            return ("%d pomodoros" % goal) if is_en() else (tr("%d 个") % goal)
        if key == "alert":
            on = bool(self.cfg.get("sound_enabled", True))
            return tr("提示音 · 开") if on else tr("提示音 · 关")
        if key == "startup":
            return tr("开") if self.cfg.get("start_minimized") else tr("关")
        if key == "ui":
            scale = self.cfg.get("ui_scale", "normal")
            scale = scale if scale in UI_SCALES else "normal"
            mode = self.cfg.get("clock_mode", "elapsed")
            mode = mode if mode in CLOCK_MODES else "elapsed"
            return "%s · %s" % (tr(self.S_SCALE_LABELS[scale]),
                                tr("已用时间" if mode == "elapsed" else "剩余时间"))
        if key == "theme":
            name = self.theme["name"]
            txt = theme_label(name, THEMES[name]["label"])
            if not self.cfg.get("bg_art", True):
                txt += " · " + tr("插画关")
            return txt
        if key == "privacy":
            kb = _cfg_int(self.cfg, "log_max_kb", 512, 64, 8192)
            only = bool(self.cfg.get("privacy_process_only", True))
            return "%s · %d KB" % (tr("仅进程名") if only else tr("完整标题"), kb)
        return ""

    def _s_refresh_summaries(self):
        """刷折叠行摘要；设置窗没开过时静默跳过（不抛 AttributeError）。"""
        groups = getattr(self, "_s_groups", None)
        if not groups:
            return
        opened = getattr(self, "_s_open", None) or []
        for key, info in groups.items():
            try:
                info["sum"].configure(
                    text=("" if key in opened else self._s_summary_text(key)))
            except Exception:
                pass

    # ---------- 基础控件 ----------
    def _s_lab(self, parent, text):
        """行首标签列：固定 108px，保证七组左缘严格对齐。"""
        holder = tk.Frame(parent, bg=self.BG, width=self.S_LABEL_W, height=22)
        holder.pack(side="left")
        holder.pack_propagate(False)
        tk.Label(holder, text=text, font=("Microsoft YaHei", 9), bg=self.BG,
                 fg=self.INK, anchor="w").pack(fill="both", expand=True)
        return holder

    def _s_spin(self, parent, var, lo, hi, width=3, cmd=None, step=1):
        sp = ttk.Spinbox(parent, from_=lo, to=hi, increment=step, width=width,
                         textvariable=var, font=("Microsoft YaHei", 9),
                         style="Pomo.TSpinbox", justify="center", command=cmd)
        if cmd is not None:
            sp.bind("<FocusOut>", lambda e: cmd())

            def _commit(_e=None):
                cmd()
                return "break"

            sp.bind("<Return>", _commit)
            sp.bind("<KP_Enter>", _commit)
        return sp

    def _s_int(self, var, lo, hi, default):
        """读 Spinbox 的值并夹紧回写；空串 / 非数字回退 default。"""
        try:
            raw = str(var.get()).strip()
        except Exception:
            raw = ""
        try:
            v = int(raw)
        except (TypeError, ValueError):
            v = default
        v = max(lo, min(hi, v))
        try:
            if raw != str(v):
                var.set(str(v))
        except Exception:
            pass
        return v

    def _s_seg(self, parent, items, cur, cb):
        """分段按钮：外框 1px BORDER，内部按钮之间 1px BORDER 分隔。

        选中 = chipsel 底 + INK 字 + 粗体；未选 = input_bg + GRAY 字，hover 转 NEUTRAL。
        """
        on_soft = soft_accent(self.CORAL, self.CARD, light=0.70, dark=0.52)
        f_small = ("Microsoft YaHei", 9)
        f_bold = ("Microsoft YaHei", 9, "bold")
        state = {"cur": cur}
        outer = tk.Frame(parent, bg=self.BORDER)
        row = tk.Frame(outer, bg=self.INPUT_BG)
        row.pack(fill="both", expand=True, padx=1, pady=1)
        btns = []
        for i, text in enumerate(items):
            if i:
                tk.Frame(row, bg=self.BORDER, width=1).pack(side="left", fill="y")
            b = tk.Button(row, text=text, bd=0, highlightthickness=0, relief="flat",
                          cursor="hand2", padx=2, pady=4, font=f_small,
                          bg=self.INPUT_BG, fg=self.GRAY,
                          activebackground=self.NEUTRAL, activeforeground=self.INK,
                          command=lambda i=i: cb(i))
            b.pack(side="left", fill="both", expand=True)
            btns.append(b)

        def paint(idx):
            state["cur"] = idx
            for j, b in enumerate(btns):
                sel = (j == idx)
                try:
                    b.configure(font=(f_bold if sel else f_small),
                                bg=(on_soft if sel else self.INPUT_BG),
                                fg=(self.INK if sel else self.GRAY))
                except Exception:
                    pass

        def on_enter(j):
            if j != state["cur"]:
                try:
                    btns[j].configure(bg=self.NEUTRAL, fg=self.INK)
                except Exception:
                    pass

        def on_leave(j):
            if j != state["cur"]:
                try:
                    btns[j].configure(bg=self.INPUT_BG, fg=self.GRAY)
                except Exception:
                    pass

        for j, b in enumerate(btns):
            b.bind("<Enter>", lambda e, j=j: on_enter(j))
            b.bind("<Leave>", lambda e, j=j: on_leave(j))
        outer.set_idx = paint
        paint(cur)
        return outer

    def _s_mini(self, parent, text, cmd, danger=False):
        """页脚 / 行内小按钮：1px 描边，禁用态交给调用方置灰。"""
        return tk.Button(
            parent, text=text, font=("Microsoft YaHei", 8), bd=0, relief="flat",
            bg=self.NEUTRAL, fg=(self.PRIMARY if danger else self.NEUTRAL_FG),
            activebackground=self.NEUTRAL_HOVER,
            activeforeground=(self.PRIMARY if danger else self.INK),
            disabledforeground=self.FAINT, padx=8, pady=1, cursor="hand2",
            command=cmd, highlightthickness=1,
            highlightbackground=(self.PRIMARY if danger else self.BORDER),
            highlightcolor=(self.PRIMARY if danger else self.BORDER))

    def _s_chip(self, parent, text, sel, cmd):
        on_soft = soft_accent(self.CORAL, self.CARD, light=0.70, dark=0.52)
        return tk.Button(
            parent, text=text,
            font=("Microsoft YaHei", 9, "bold") if sel else ("Microsoft YaHei", 9),
            bg=(on_soft if sel else self.NEUTRAL),
            fg=(self.INK if sel else self.NEUTRAL_FG),
            relief="flat", bd=0, highlightthickness=0, padx=8, pady=3, anchor="w",
            cursor="hand2",
            activebackground=(on_soft if sel else self.NEUTRAL_HOVER),
            activeforeground=self.INK, command=cmd)

    def _s_check(self, parent, text, var, cmd):
        return tk.Checkbutton(parent, text=text, variable=var,
                              font=("Microsoft YaHei", 9), bg=self.BG, fg=self.INK,
                              activebackground=self.BG, activeforeground=self.INK,
                              selectcolor=self.CARD, bd=0, highlightthickness=0,
                              anchor="w", cursor="hand2", command=cmd)

    def _s_slider(self, parent, var, lo, hi, cmd, width=118):
        """自绘细滑块：ttk.Scale 在 clam 下槽和钮都上不了色，画一个更稳。"""
        holder = tk.Frame(parent, bg=self.BG, width=width, height=18)
        holder.pack_propagate(False)
        c = tk.Canvas(holder, width=width, height=18, bg=self.BG,
                      highlightthickness=0, bd=0, cursor="hand2")
        c.pack(fill="both", expand=True)
        pad = 7

        def _val():
            try:
                return float(var.get())
            except Exception:
                return lo

        def paint(_e=None):
            try:
                c.delete("all")
                v = _val()
                k = 0.0 if hi <= lo else max(0.0, min(1.0, (v - lo) / float(hi - lo)))
                x = pad + k * (width - pad * 2)
                c.create_line(pad, 9, width - pad, 9, fill=self.TRACK, width=4,
                              capstyle="round")
                if x - pad > 1:
                    c.create_line(pad, 9, x, 9, fill=self.PRIMARY, width=4,
                                  capstyle="round")
                c.create_oval(x - 6, 3, x + 6, 15, fill=self.CARD,
                              outline=self.PRIMARY, width=2)
            except Exception:
                pass

        def set_x(px):
            k = (px - pad) / float(max(1, width - pad * 2))
            v = lo + max(0.0, min(1.0, k)) * (hi - lo)
            v = round(v * 20) / 20.0          # 5% 一档，拖起来不抖
            if abs(v - _val()) < 1e-9:
                return
            var.set(v)
            paint()
            if cmd:
                cmd(v)

        c.bind("<Button-1>", lambda e: set_x(e.x))
        c.bind("<B1-Motion>", lambda e: set_x(e.x))
        try:
            var.trace_add("write", lambda *a: paint())
        except Exception:
            pass
        paint()
        return holder

    # ---------- 各组内容 ----------
    def _s_body_judge(self, gb):
        f_small = ("Microsoft YaHei", 9)
        f_tiny = ("Microsoft YaHei", 8)
        presets = self.S_THRESHOLD_PRESETS
        thr = _cfg_int(self.cfg, "threshold", DISTRACT_THRESHOLD, 1, 3600)
        cur = presets.index(thr) if thr in presets else 4
        tk.Label(gb, text=tr("连续离开多久算分心"), font=f_small, bg=self.BG,
                 fg=self.INK, anchor="w").pack(fill="x")
        items = [tr("%d 秒") % s for s in presets] + [tr("自定义")]
        seg = self._s_seg(gb, items, cur, self._s_on_threshold)
        seg.pack(fill="x", pady=(6, 0))
        self._s_groups["judge"]["seg"] = seg

        crow = tk.Frame(gb, bg=self.BG)
        tk.Label(crow, text=tr("自定义"), font=f_tiny, bg=self.BG,
                 fg=self.GRAY).pack(side="left")
        self._s_spin(crow, self._thr_custom_var, 2, 60, width=3,
                     cmd=self._s_on_custom_threshold).pack(side="left", padx=(6, 0))
        tk.Label(crow, text=tr("秒 · 范围 2–60"), font=f_tiny, bg=self.BG,
                 fg=self.GRAY).pack(side="left", padx=(6, 0))
        self._s_groups["judge"]["custom_row"] = crow
        if cur == 4:
            crow.pack(fill="x", pady=(6, 0))

        row = tk.Frame(gb, bg=self.BG)
        row.pack(fill="x", pady=(10, 0))
        self._s_lab(row, tr("提醒冷却"))
        self._s_check(row, tr("开启"), self.cool_on_var,
                      self._s_on_cool_on).pack(side="left")
        tk.Label(row, text=tr("关掉 = 每次分心都弹"), font=f_tiny, bg=self.BG,
                 fg=self.FAINT).pack(side="left", padx=(6, 0))

        # 只有开着冷却才显示「多少分钟内不再弹」，关着时整行收起来
        crow2 = tk.Frame(gb, bg=self.BG)
        tk.Label(crow2, text=tr("同一窗口"), font=f_small, bg=self.BG,
                 fg=self.INK).pack(side="left")
        self._s_spin(crow2, self._cool_var, 1, 30, width=3,
                     cmd=self._s_on_cooldown).pack(side="left", padx=(6, 0), pady=1)
        tk.Label(crow2, text=tr("分钟内不再弹"), font=f_small, bg=self.BG,
                 fg=self.INK).pack(side="left", padx=(6, 0))
        self._s_groups["judge"]["cool_row"] = crow2
        if self.cool_on_var.get():
            crow2.pack(fill="x", padx=(self.S_LABEL_W, 0), pady=(6, 0))

        tk.Label(gb, text=tr("检测间隔 2 秒 · 高级项，暂不开放"), font=f_tiny,
                 bg=self.BG, fg=self.FAINT, anchor="w").pack(fill="x", pady=(6, 0))

    def _s_body_pomo(self, gb):
        f_small = ("Microsoft YaHei", 9)
        f_tiny = ("Microsoft YaHei", 8)
        row = tk.Frame(gb, bg=self.BG)
        row.pack(fill="x")
        self._s_lab(row, tr("今日目标"))
        self._s_spin(row, self._goal_var, 0, 20, width=3,
                     cmd=self._s_on_goal).pack(side="left", pady=1)
        tk.Label(row, text=tr("个番茄"), font=f_small, bg=self.BG,
                 fg=self.INK).pack(side="left", padx=(6, 0))
        tk.Label(row, text=tr("0 = 不设目标"), font=f_tiny, bg=self.BG,
                 fg=self.FAINT).pack(side="left", padx=(8, 0))

    def _s_body_alert(self, gb):
        f_tiny = ("Microsoft YaHei", 8)
        row = tk.Frame(gb, bg=self.BG)
        row.pack(fill="x")
        self._s_check(row, tr("提示音"), self.sound_var,
                      self._s_on_sound).pack(side="left")
        btn = self._s_mini(row, tr("试听"), self._s_preview)
        btn.pack(side="right")
        self._s_preview_btn = btn
        tk.Label(row, text=tr("分心提醒与番茄到点都响一声"), font=f_tiny, bg=self.BG,
                 fg=self.GRAY, anchor="w").pack(side="left", padx=(6, 6),
                                                fill="x", expand=True)
        self._s_sync_preview()

    def _s_body_startup(self, gb):
        row = tk.Frame(gb, bg=self.BG)
        row.pack(fill="x")
        self._s_check(row, tr("开始专注后最小化"), self.start_min_var,
                      self._s_on_start_min).pack(side="left")

    def _s_body_ui(self, gb):
        scale = self.cfg.get("ui_scale", "normal")
        scale = scale if scale in UI_SCALES else "normal"
        mode = self.cfg.get("clock_mode", "elapsed")
        mode = mode if mode in CLOCK_MODES else "elapsed"
        row = tk.Frame(gb, bg=self.BG)
        row.pack(fill="x")
        self._s_lab(row, tr("字号"))
        ctl = tk.Frame(row, bg=self.BG)
        ctl.pack(side="left", fill="x", expand=True)
        self._s_seg(ctl, [tr("紧凑"), tr("标准"), tr("大")],
                    UI_SCALES.index(scale), self._s_on_scale).pack(fill="x")
        row2 = tk.Frame(gb, bg=self.BG)
        row2.pack(fill="x", pady=(8, 0))
        self._s_lab(row2, tr("时钟显示"))
        ctl2 = tk.Frame(row2, bg=self.BG)
        ctl2.pack(side="left", fill="x", expand=True)
        self._s_seg(ctl2, [tr("已用时间"), tr("剩余时间")],
                    CLOCK_MODES.index(mode), self._s_on_clock).pack(fill="x")

    def _s_body_theme(self, gb):
        grid = tk.Frame(gb, bg=self.BG)
        grid.pack(fill="x")
        grid.columnconfigure(0, weight=1, uniform="chip")
        grid.columnconfigure(1, weight=1, uniform="chip")
        for i, key in enumerate(THEME_ORDER):
            chip = self._s_chip(grid, theme_label(key, THEMES[key]["label"]),
                                key == self.theme["name"],
                                lambda k=key: self.on_theme_change(k))
            chip.grid(row=i // 2, column=i % 2, sticky="ew",
                      padx=(0, 5) if i % 2 == 0 else (0, 0), pady=(0, 5))
        row = tk.Frame(gb, bg=self.BG)
        row.pack(fill="x", pady=(3, 0))
        self._s_check(row, tr("背景插画（整窗底图）"), self.bg_art_var,
                      self.on_bg_art_change).pack(side="left")
        # 卡片不透明度：拖动即时变，停手 90ms 再落盘重绘（全窗走一遍颜色很贵）
        row_a = tk.Frame(gb, bg=self.BG)
        row_a.pack(fill="x", pady=(6, 0))
        self._s_lab(row_a, tr("卡片不透明度"))
        ctl_a = tk.Frame(row_a, bg=self.BG)
        ctl_a.pack(side="left", fill="x", expand=True)
        self._s_slider(ctl_a, self.card_alpha_var, 0.50, 1.00,
                       self.on_card_alpha_change).pack(side="left")
        self._alpha_lbl = tk.Label(
            ctl_a, text="%d%%" % round(self.card_alpha_var.get() * 100),
            font=("Microsoft YaHei", 9), bg=self.BG, fg=self.INK, width=5, anchor="w")
        self._alpha_lbl.pack(side="left", padx=(6, 0))
        self._alpha_hint = tk.Label(
            ctl_a, text=tr("越低越透出底图") if self.cfg.get("bg_art", True)
            else tr("插画关，不生效"),
            font=("Microsoft YaHei", 8), bg=self.BG, fg=self.FAINT)
        self._alpha_hint.pack(side="left", padx=(2, 0))

    def _s_body_privacy(self, gb):
        f_tiny = ("Microsoft YaHei", 8)
        row = tk.Frame(gb, bg=self.BG)
        row.pack(fill="x")
        self._s_check(row, tr("日志只记进程名（隐藏窗口标题）"),
                      self.privacy_var, self.on_privacy_change).pack(side="left")
        row2 = tk.Frame(gb, bg=self.BG)
        row2.pack(fill="x", pady=(8, 0))
        self._s_lab(row2, tr("轮转上限"))
        self._s_spin(row2, self.log_kb_var, 64, 8192, width=4, step=64,
                     cmd=self.on_log_kb_change).pack(side="left", pady=1)
        tk.Label(row2, text=tr("KB · 超限自动归档 .1/.2/.3"), font=f_tiny,
                 bg=self.BG, fg=self.GRAY).pack(side="left", padx=(6, 0))

    # ---------- 各组回调 ----------
    def _s_apply_threshold(self, value):
        value = max(1, min(3600, int(value)))
        self.threshold = value
        self.cfg["threshold"] = value
        save_config(self.cfg)
        self._refresh_threshold_hint()
        self._s_refresh_summaries()

    def _s_on_threshold(self, idx):
        """选档：3/5/8/10 秒直接落盘；「自定义」只展开右侧数字框。"""
        info = self._s_groups.get("judge") or {}
        seg = info.get("seg")
        if seg is not None:
            try:
                seg.set_idx(idx)
            except Exception:
                pass
        crow = info.get("custom_row")
        presets = self.S_THRESHOLD_PRESETS
        if idx < len(presets):
            if crow is not None and crow.winfo_manager():
                crow.pack_forget()
            self._s_apply_threshold(presets[idx])
        else:
            if crow is not None and not crow.winfo_manager():
                crow.pack(fill="x", pady=(6, 0))
        self._s_relayout()

    def _s_on_custom_threshold(self):
        v = self._s_int(self._thr_custom_var, 2, 60, 5)
        info = self._s_groups.get("judge") or {}
        seg = info.get("seg")
        if seg is not None:
            try:
                seg.set_idx(4)
            except Exception:
                pass
        crow = info.get("custom_row")
        if crow is not None and not crow.winfo_manager():
            crow.pack(fill="x", pady=(6, 0))
        self._s_apply_threshold(v)

    def _s_sync_alpha_hint(self):
        """插画关着时，不透明度这一项没有可透的东西，把说明改成实话。"""
        hint = getattr(self, "_alpha_hint", None)
        if hint is None:
            return
        try:
            on = bool(self.cfg.get("bg_art", True))
            hint.configure(text=tr("越低越透出底图") if on
                           else tr("插画关，不生效"))
        except Exception:
            pass

    def _s_on_cool_on(self):
        """冷却总开关：关掉后每次分心都弹；顺带收起 / 展开分钟数那一行。"""
        self.cfg["alert_cooldown"] = bool(self.cool_on_var.get())
        save_config(self.cfg)
        self._s_sync_cool_row()
        self._s_refresh_summaries()

    def _s_sync_cool_row(self):
        info = (getattr(self, "_s_groups", None) or {}).get("judge") or {}
        row = info.get("cool_row")
        if row is None:
            return
        try:
            if self.cool_on_var.get():
                if not row.winfo_manager():
                    row.pack(fill="x", padx=(self.S_LABEL_W, 0), pady=(6, 0))
            else:
                if row.winfo_manager():
                    row.pack_forget()
        except Exception:
            return
        self._s_relayout()       # 多一行 / 少一行，窗口高度跟着变

    def _s_on_cooldown(self):
        v = self._s_int(self._cool_var, 1, 30, 5)
        self.alert_cooldown_min = v
        self.cfg["alert_cooldown_min"] = v
        save_config(self.cfg)
        self._s_refresh_summaries()

    def _s_on_goal(self):
        v = self._s_int(self._goal_var, 0, 20, 4)
        self.cfg["pomo_goal"] = v
        save_config(self.cfg)
        try:
            self._draw_tomatoes(self.stat_tomatoes, True)
        except Exception:
            pass
        self._s_refresh_summaries()

    def _s_on_sound(self):
        self.cfg["sound_enabled"] = bool(self.sound_var.get())
        save_config(self.cfg)
        self._s_sync_preview()
        self._s_refresh_summaries()

    def _s_sync_preview(self):
        """提示音关闭时「试听」置灰（禁用态），避免点了没反应。"""
        btn = getattr(self, "_s_preview_btn", None)
        if btn is None:
            return
        on = bool(self.cfg.get("sound_enabled", True))
        try:
            btn.configure(state=("normal" if on else "disabled"),
                          bg=(self.NEUTRAL if on else self.CARD_ALT),
                          fg=(self.NEUTRAL_FG if on else self.FAINT),
                          disabledforeground=self.FAINT,
                          highlightbackground=(self.BORDER),
                          cursor=("hand2" if on else "arrow"))
        except Exception:
            pass

    def _s_preview(self):
        self._beep()

    def _s_on_start_min(self):
        self.cfg["start_minimized"] = bool(self.start_min_var.get())
        save_config(self.cfg)
        self._s_refresh_summaries()

    def on_card_alpha_change(self, value):
        """卡片不透明度：拖动只改内存 + 数字，停手 90ms 再统一重绘。"""
        try:
            v = max(0.50, min(1.00, round(float(value), 2)))
        except (TypeError, ValueError):
            return
        self.cfg["card_alpha"] = v
        if getattr(self, "_alpha_lbl", None) is not None:
            try:
                self._alpha_lbl.configure(text="%d%%" % round(v * 100))
            except Exception:
                pass
        if self._alpha_job:
            try:
                self.root.after_cancel(self._alpha_job)
            except Exception:
                pass
        try:
            self._alpha_job = self.root.after(90, self._commit_card_alpha)
        except Exception:
            self._alpha_job = None

    def _commit_card_alpha(self):
        """重算全窗颜色：只换卡片色，底图 / 图表 / 设置窗一律不动（动了就闪）。"""
        self._alpha_job = None
        save_config(self.cfg)
        try:
            self._apply_theme(self.theme["name"], persist=False,
                              redraw_art=False, redraw_chart=False,
                              refresh_settings=False, light=True)
        except Exception:
            pass
        self._s_refresh_summaries()

    def _s_on_scale(self, idx):
        value = UI_SCALES[idx] if 0 <= idx < len(UI_SCALES) else "normal"
        if value == self.cfg.get("ui_scale"):
            return
        self.cfg["ui_scale"] = value
        save_config(self.cfg)
        # 整窗重建会销毁当前设置窗：延后一拍，别在自家回调里拆自己
        try:
            self.root.after(10, self._s_apply_scale)
        except Exception:
            pass

    def _s_apply_scale(self):
        """字号切换：整窗重建主界面，计时 / 连续专注 / 统计 / 番茄数全部保留。"""
        value = self.cfg.get("ui_scale", "normal")
        reopen = self._s_remember_pos()
        self._build_ui(rebuild=True)
        self._refit_main_window()
        if reopen:                       # 重建会把设置窗一起销毁，这里按原位重开
            self._s_reopen_settings()
        self.trace(tr("字号：") + tr(self.S_SCALE_LABELS.get(value, "标准")))

    def on_bg_art_change(self):
        """整窗底图开关：就地挂 / 摘画布 + 重算卡片色，不重建界面（重建会白闪）。"""
        want = bool(self.bg_art_var.get())
        if want == bool(self.cfg.get("bg_art", True)):
            self._s_refresh_summaries()
            return
        self.cfg["bg_art"] = want
        save_config(self.cfg)
        self._s_apply_bg_art()

    def _s_apply_bg_art(self):
        """底图开关的实际动作：挂 / 摘画布，再只把卡片色换一遍。"""
        if self.cfg.get("bg_art", True):
            self._mount_art_bg()
        else:
            self._unmount_art_bg()
        self._apply_theme(self.theme["name"], persist=False,
                          redraw_art=False, redraw_chart=False,
                          refresh_settings=False)
        self._s_sync_alpha_hint()
        self._s_refresh_summaries()
        self.trace(tr("背景插画：") + (tr("开") if self.cfg.get("bg_art") else tr("关")))

    def _s_remember_pos(self):
        """记下设置窗位置并返回「它是否开着」，供整窗重建后原样重开。"""
        try:
            w = self._settings_win
            if w is not None and w.winfo_exists():
                self._settings_pos = (w.winfo_x(), w.winfo_y())
                return True
        except Exception:
            pass
        return False

    def _s_reopen_settings(self):
        try:
            self.root.after(10, self.open_settings)
        except Exception:
            pass

    def _s_on_clock(self, idx):
        mode = CLOCK_MODES[idx] if 0 <= idx < len(CLOCK_MODES) else "elapsed"
        if mode == self.cfg.get("clock_mode"):
            return
        self.cfg["clock_mode"] = mode
        save_config(self.cfg)
        try:
            self._draw_timer()
        except Exception:
            pass
        self._s_refresh_summaries()

    # ---------- 页脚 ----------
    def _s_render_foot(self):
        foot = getattr(self, "_s_foot", None)
        if foot is None:
            return
        for w in foot.winfo_children():
            try:
                w.destroy()
            except Exception:
                pass
        f_tiny = ("Microsoft YaHei", 8)
        if self._s_foot_state == "confirm":
            tk.Label(foot, text=tr("恢复默认？全部设置将回到初始值"), font=f_tiny,
                     bg=self.CARD_ALT, fg=self.RED, anchor="w").pack(
                         side="left", padx=(14, 8))
            self._s_mini(foot, tr("恢复"), self._s_do_reset, danger=True).pack(
                side="right", padx=(0, 14), pady=4)
            self._s_mini(foot, tr("取消"), self._s_cancel_reset).pack(
                side="right", padx=(6, 6), pady=4)
        else:
            link = tk.Button(foot, text=tr("恢复默认设置"), font=f_tiny,
                             bg=self.CARD_ALT, fg=self.GRAY, bd=0, relief="flat",
                             activebackground=self.CARD_ALT,
                             activeforeground=self.PRIMARY, cursor="hand2",
                             padx=0, pady=0, command=self._s_ask_reset)
            link.pack(side="left", padx=(14, 0))
            tk.Label(foot, text=tr("改动立即生效 · 自动保存"), font=f_tiny,
                     bg=self.CARD_ALT, fg=self.GRAY).pack(side="right",
                                                          padx=(0, 14))

    def _s_ask_reset(self):
        self._s_foot_state = "confirm"
        self._s_render_foot()

    def _s_cancel_reset(self):
        self._s_foot_state = "normal"
        self._s_render_foot()

    def _s_do_reset(self):
        self._s_foot_state = "normal"
        self._restore_defaults()

    def _restore_defaults(self):
        """恢复默认设置：语言 / 窗口尺寸 / 标签 / 已记住的规则保留，其余回初始值。"""
        old_theme = self.theme["name"]
        old_scale = self.cfg.get("ui_scale", "normal")
        old_art = bool(self.cfg.get("bg_art", True))
        try:
            old_alpha = float(self.cfg.get("card_alpha", 0.70))
        except (TypeError, ValueError):
            old_alpha = 0.70
        reopen = self._s_remember_pos()
        keep = {}
        for k in self._RESET_KEEP:
            if k in self.cfg:
                keep[k] = copy.deepcopy(self.cfg[k])
        self.cfg = copy.deepcopy(DEFAULT_CONFIG)
        self.cfg.update(keep)
        self.cfg["lang"] = get_lang()          # 语言不重置，界面文案无需重建
        self.cfg["tags"] = keep.get("tags") or list(TAGS_BY_LANG.get(get_lang(), []))
        # 运行态参数跟着回默认（阈值 / 轮询 / 番茄 / 日志 / 提醒冷却）
        self.threshold = _cfg_int(self.cfg, "threshold", DISTRACT_THRESHOLD, 1, 3600)
        self.poll = _cfg_int(self.cfg, "poll", POLL_INTERVAL, 1, 60)
        self.alert_cooldown_min = _cfg_int(self.cfg, "alert_cooldown_min", 5, 1, 30)
        self.pomo_enabled = bool(self.cfg.get("pomo_enabled", False))
        self.pomo_focus_sec = 60 * _cfg_int(
            self.cfg, "pomo_focus_min", POMO_FOCUS_MIN, 1, 120)
        self.pomo_break_sec = 60 * _cfg_int(
            self.cfg, "pomo_break_min", POMO_BREAK_MIN, 1, 60)
        configure_logging(self.cfg)
        save_config(self.cfg)

        # 底图 / 不透明度回到默认值：就地挂摘画布，再只换一遍卡片色
        art_changed = old_art != bool(self.cfg.get("bg_art", True))
        try:
            alpha_changed = abs(old_alpha - float(
                self.cfg.get("card_alpha", 0.70))) > 1e-6
        except (TypeError, ValueError):
            alpha_changed = True
        if art_changed:
            if self.cfg.get("bg_art", True):
                self._mount_art_bg()
            else:
                self._unmount_art_bg()
        if (art_changed or alpha_changed) and old_theme == self.cfg["theme"]:
            self._apply_theme(self.cfg["theme"], persist=False,
                              redraw_art=False, refresh_settings=False,
                              light=True)

        if old_theme != self.cfg["theme"]:
            self._apply_theme(self.cfg["theme"])     # 换肤 + 重开设置窗
        if old_scale != self.cfg.get("ui_scale", "normal"):
            self._build_ui(rebuild=True)
            self._refit_main_window()
        else:
            self._sync_reset_widgets()
        self._refresh_threshold_hint()
        try:
            self._draw_timer()
        except Exception:
            pass
        # 设置窗控件要跟着回默认值：整窗重建（位置与展开状态原样保留）
        if reopen:
            try:
                w = self._settings_win
                if w is not None and w.winfo_exists():
                    w.destroy()
            except Exception:
                pass
            self._settings_win = None
            self._s_reopen_settings()
        self.trace(tr("已恢复默认设置"))

    def _sync_reset_widgets(self):
        """不重建主窗时，把被恢复的番茄设置同步回界面控件。"""
        try:
            if getattr(self, "pomo_var", None) is not None:
                self.pomo_var.set(self.pomo_enabled)
            if getattr(self, "focus_min_var", None) is not None:
                self.focus_min_var.set(str(self.pomo_focus_sec // 60))
            if getattr(self, "break_min_var", None) is not None:
                self.break_min_var.set(str(self.pomo_break_sec // 60))
            if getattr(self, "lbl_pomo_hint", None) is not None:
                self.lbl_pomo_hint.configure(text=self._pomo_hint_text(False))
            self._fit_pomo_band()
            self._sync_pause_button()
            self._render_tag_chips()
        except Exception:
            pass


    def _refresh_settings_window(self):
        """主题变化后重建设置窗（Toplevel 不参与主窗的配色遍历），保留其位置。"""
        w = getattr(self, "_settings_win", None)
        if w is None:
            return
        try:
            if not w.winfo_exists():
                self._settings_win = None
                return
            self._settings_pos = (w.winfo_x(), w.winfo_y())
            w.destroy()
        except Exception:
            pass
        self._settings_win = None
        try:
            self.root.after(10, self.open_settings)
        except Exception:
            pass

    def _fit_text_widths(self, host=None):
        """按当前语言的实际字宽修正写死的字符宽度。

        Tk 的 width= 以「平均字符宽」为单位，同一句文案换成英文会变长：
        width=6 的「语言」列装不下 "Language"，字被裁掉后有按钮压上来。
        界面每次切语言都会整窗重建，所以在这里统一量一遍——不够就加宽，
        够了一律不动（避免把界面撑大）。

        同一组的还有两种要一起加宽，否则会一长一短：
        · 同一父容器里的分段单选（主题、本周/本月这类 indicatoron=0）；
        · 同一窗口里原本等宽的标签列（编辑框左侧文字，要保持竖直对齐）。
        """
        try:
            top = host if host is not None else self.root
            widgets = []

            def walk(w):
                widgets.append(w)
                for c in w.winfo_children():
                    walk(c)

            walk(top)
            radio_groups, label_groups = {}, {}
            for w in widgets:
                try:
                    cls = w.winfo_class()
                    if cls not in ("Label", "Button", "Radiobutton", "Checkbutton"):
                        continue
                    keys = w.keys()
                    if "width" not in keys or "text" not in keys:
                        continue
                    text = str(w.cget("text"))
                    if not text:
                        continue
                    cur = int(w.cget("width"))
                    if cur <= 0:
                        continue
                    fnt = tkfont.Font(root=top, font=w.cget("font"))
                    unit = max(1, fnt.measure("0"))
                    need = fnt.measure(text) + 12       # 左右各留一点内边距
                    want = max(cur, -(-need // unit))
                    if want > cur:
                        w.configure(width=want)
                    if cls == "Radiobutton" and str(w.cget("indicatoron")) == "0":
                        radio_groups.setdefault(id(w.master), []).append(w)
                    elif cls == "Label":
                        label_groups.setdefault((cur, str(w.cget("font"))),
                                                []).append(w)
                except Exception:
                    continue
            for sibs in radio_groups.values():
                if len(sibs) >= 2:
                    widest = max(int(x.cget("width")) for x in sibs)
                    for x in sibs:
                        if int(x.cget("width")) != widest:
                            x.configure(width=widest)
            for sibs in label_groups.values():
                if len(sibs) >= 2:      # 等宽标签列统一放宽，保持左对齐
                    widest = max(int(x.cget("width")) for x in sibs)
                    for x in sibs:
                        if int(x.cget("width")) != widest:
                            x.configure(width=widest)
        except Exception:
            pass

    # ---------------- 计时 / 番茄钟 ----------------
    def _load_images(self):
        """加载本地插画；Pillow 不可用时退回 tk 原生 PhotoImage。"""
        self.banner_img = None
        self.badge_img = None
        try:
            from PIL import Image, ImageTk
            if os.path.isfile(BANNER_PNG):
                self.banner_img = ImageTk.PhotoImage(Image.open(BANNER_PNG))
            if os.path.isfile(BADGE_PNG):
                self.badge_img = ImageTk.PhotoImage(
                    Image.open(BADGE_PNG).resize((46, 46), Image.LANCZOS))
            return
        except Exception:
            pass
        try:
            if os.path.isfile(BANNER_PNG):
                self.banner_img = tk.PhotoImage(file=BANNER_PNG)
            if os.path.isfile(BADGE_PNG):
                self.badge_img = tk.PhotoImage(file=BADGE_PNG).subsample(3, 3)
        except Exception:
            pass

    # ---------- 整窗底图（主题插画）：内容区最底层，视觉上钉在窗口、内容从图上滑过 ----------
    def _art_viewport(self):
        """返回 (视口宽, 视口高, 内容总高, 滚动偏移)。"""
        try:
            cw = max(1, int(self.scroll_canvas.winfo_width()))
            ch = max(1, int(self.scroll_canvas.winfo_height()))
            total = max(1, int(self.content.winfo_height()))
            off = int(round(float(self._sb_first) * total))
        except Exception:
            return 676, 835, 900, 0
        # 内容装得下时以内容高为准（画布贴内容底，别拖到窗口外面去）
        return cw, min(ch, total), total, max(0, min(off, total - ch))

    def _build_art_bg(self, parent):
        """在内容区垫一块画布：必须先于所有卡片创建，才能压在最下面。"""
        # 字段先全部归零：底图画不出来时，_on_art_configure / _draw_art_bg 也要能安全跑
        self._art_item = None
        self._art_photo = None
        self._art_key = None
        self._art_job = None
        self._art_cache_key = None
        self._art_cache_im = None
        self._art_src = None
        self._art_src_name = None
        try:
            c = tk.Canvas(parent, bg=self.BG, highlightthickness=0, bd=0)
            c.place(x=0, y=0, relwidth=1, height=1)
            self.art_canvas = c
        except Exception:
            self.art_canvas = None

    def _mount_art_bg(self):
        """就地挂上底图（不重建界面）：补底部透气区、垫画布并压到最底层。"""
        self._art_avg_cache = {}
        c = getattr(self, "art_canvas", None)
        try:
            alive = c is not None and c.winfo_exists()
        except Exception:
            alive = False
        if alive:
            return
        try:
            self._art_gap = tk.Frame(self.content, bg=self.BG,
                                     height=ART_BOTTOM_GAP)
            self._art_gap.pack(side="bottom", fill="x")
        except Exception:
            self._art_gap = None
        self._build_art_bg(self.content)
        self._art_key = None
        self._art_cache_key = None
        self._art_cache_im = None
        try:
            # Canvas.lower() 是「降低画布里的图元」，这里要降的是控件本身
            tk.Misc.lower(self.art_canvas)
        except Exception:
            pass
        self._draw_art_bg(force=True)


    def _unmount_art_bg(self):
        """就地摘掉底图：销毁画布与透气区，卡片回到纯主题色。"""
        self._art_avg_cache = {}
        for name in ("art_canvas", "_art_gap"):
            w = getattr(self, name, None)
            try:
                if w is not None and w.winfo_exists():
                    w.destroy()
            except Exception:
                pass
        self.art_canvas = None
        self._art_gap = None
        self._art_item = None
        self._art_photo = None
        self._art_key = None
        self._art_job = None
        # 原图解码占十几 MB，底图关掉就释放；再开时重新解码（几十毫秒）
        self._art_src = None
        self._art_src_name = None
        self._art_cache_key = None
        self._art_cache_im = None


    def _art_source(self):
        """按当前主题取插画原图；同一主题只解码一次，切主题才换。"""
        name = self.theme["name"]
        fn = BG_ART_FILES.get(name)
        if not fn:
            return None
        path = os.path.join(BG_ART_DIR, fn)
        if not os.path.isfile(path):
            return None
        if getattr(self, "_art_src_name", None) == name and self._art_src is not None:
            return self._art_src
        try:
            from PIL import Image
            im = Image.open(path).convert("RGB")
        except Exception:
            return None
        self._art_src = im
        self._art_src_name = name
        return im

    def _sync_art_bg(self):
        """画布跟着滚动偏移反向走，看起来钉在窗口上，卡片从图上滑过。"""
        c = getattr(self, "art_canvas", None)
        if c is None:
            return
        try:
            if not c.winfo_exists():
                return
            cw, ch, _total, off = self._art_viewport()
            c.place_configure(x=0, y=off, relwidth=0, width=cw, height=ch)
        except Exception:
            pass

    def _on_art_configure(self, _event=None):
        """视口尺寸变了：先把画布对齐到新视口，重绘留到尺寸稳定后（防抖）。"""
        c = getattr(self, "art_canvas", None)
        if c is not None:
            try:
                if c.winfo_exists():
                    self._sync_art_bg()
            except Exception:
                pass
        if getattr(self, "_art_key", None) is None:
            self._draw_art_bg()
            return
        if getattr(self, "_art_job", None):
            try:
                self.root.after_cancel(self._art_job)
            except Exception:
                pass
        try:
            self._art_job = self.root.after(120, self._draw_art_bg)
        except Exception:
            self._art_job = None

    def _art_compose(self, cw, ch):
        """合成底图（氛围层 + 清晰层）；同一「主题 + 尺寸」只算一次。"""
        key = (self.theme["name"], cw, ch, self.BG)
        if (key == getattr(self, "_art_cache_key", None)
                and getattr(self, "_art_cache_im", None) is not None):
            return self._art_cache_im
        src = self._art_source()
        if src is None:
            return None
        try:
            from PIL import Image, ImageFilter
            base = tuple(int(self.BG[i:i + 2], 16) for i in (1, 3, 5))
            # 氛围层：同一张图 cover 到整块画布、重模糊后淡压进底色，
            # 卡片缝隙里就是纸感而不是死白（竖窗只装得下原图一半高度）。
            sc = max(cw / float(src.width), ch / float(src.height))
            aw = max(cw, int(round(src.width * sc)))
            ah = max(ch, int(round(src.height * sc)))
            amb = src.resize((aw, ah), Image.LANCZOS)
            ax = max(0, (aw - cw) // 2)
            amb = amb.crop((ax, max(0, ah - ch), ax + cw, max(0, ah - ch) + ch))
            amb = amb.filter(ImageFilter.GaussianBlur(26))
            canvas_im = Image.blend(Image.new("RGB", (cw, ch), base), amb, ART_VEIL)

            # 清晰层：按宽度铺满、贴底；上沿渐隐进氛围层，不出现硬切线
            nh = max(1, int(round(src.height * cw / float(src.width))))
            im = src.resize((cw, nh), Image.LANCZOS)
            if nh >= ch:
                im = im.crop((0, nh - ch, cw, nh))   # 图比视口高：裁掉上方
                y0 = 0
            else:
                y0 = ch - nh                          # 图比视口矮：贴底，上方留氛围
            fade = min(ART_FADE_H, max(1, im.height - 1))
            grad = Image.new("L", (1, fade))
            grad.putdata([max(0, min(255, int(255 * (y / float(fade)))))
                          for y in range(fade)])
            mask = Image.new("L", (cw, im.height), 255)
            mask.paste(grad.resize((cw, fade)), (0, 0))
            im = im.convert("RGB")
            canvas_im.paste(im, (0, y0), mask)
            # 只缓存最后一张：换主题 / 拉伸窗口时旧图直接丢掉，不留内存
            self._art_cache_key = key
            self._art_cache_im = canvas_im
            return canvas_im
        except Exception:
            return None

    def _clear_art(self):
        """清空底图画布（关掉插画 / 画不出来时）。"""
        c = getattr(self, "art_canvas", None)
        if c is not None:
            try:
                if c.winfo_exists():
                    c.delete("all")
                    c.configure(bg=self.BG)
            except Exception:
                pass
        self._art_item = None
        self._art_photo = None
        self._art_key = None

    def _draw_art_bg(self, force=False):
        """按宽度铺满、底边对齐视口，上沿渐隐到主题底色（不能出现硬切线）。

        换图时只在原有画布 item 上换 image，不 delete 再 create，
        否则中间会有一帧空白，看起来就是「一闪」。
        """
        self._art_job = None
        c = getattr(self, "art_canvas", None)
        if c is None:
            return
        try:
            if not c.winfo_exists():
                return
        except Exception:
            return
        cw, ch, _total, off = self._art_viewport()
        # 底部透气区随视口高度伸缩：窗口拉得比内容还高时补足，让插画铺满整窗；
        # 窗口缩回来时再收到基准 220。_art_viewport 的 ch 已被夹到内容高，
        # 所以这里必须用 scroll_canvas 的真实高度来算。
        gap = getattr(self, "_art_gap", None)
        try:
            vp_h = max(1, int(self.scroll_canvas.winfo_height()))
        except Exception:
            vp_h = ch
        if gap is not None:
            try:
                if not gap.winfo_manager():          # 意外被摘掉时补回来
                    gap.pack(side="bottom", fill="x")
                    self.content.update_idletasks()
                    _total = self.content.winfo_height()
                other = max(0, _total - int(gap.winfo_height()))
                want = max(ART_BOTTOM_GAP, int(vp_h - other))
                if int(gap.cget("height")) != want:
                    gap.configure(height=want)
                    self.scroll_canvas.update_idletasks()
                    cw, ch, _total, off = self._art_viewport()
            except Exception:
                pass
        try:
            c.place_configure(x=0, y=off, relwidth=0, width=cw, height=ch)
        except Exception:
            pass
        if (not self.cfg.get("bg_art", True)) or ch < 60 or cw < 80:
            self._clear_art()
            return
        key = (self.theme["name"], cw, ch, self.BG)
        if not force and key == self._art_key and self._art_item is not None:
            return
        im = self._art_compose(cw, ch)
        if im is None:
            self._clear_art()
            return
        try:
            from PIL import ImageTk
            photo = ImageTk.PhotoImage(im)      # 先备好新图，再一次性换上去
            self._art_photo = photo
            try:
                c.configure(bg=self.BG)
                if self._art_item is None:
                    self._art_item = c.create_image(0, 0, anchor="nw", image=photo)
                else:
                    c.itemconfigure(self._art_item, image=photo)
            except Exception:
                self._art_item = c.create_image(0, 0, anchor="nw", image=photo)
            self._art_key = key
        except Exception:
            self._clear_art()

    def _on_scroll_set(self, first, last):
        """内容装得下就收起滚动条（界面干净），装不下才露出来并重绘滑块。"""
        try:
            self._sb_first, self._sb_last = float(first), float(last)
            self._sync_art_bg()          # 底图钉在窗口上，跟着滚动偏移反向补偿
            need = not (self._sb_first <= 0.0 and self._sb_last >= 1.0)
            shown = bool(self.scrollbar.winfo_manager())
            if need and not shown:
                self.scrollbar.grid(row=0, column=1, sticky="ns")
            elif not need and shown:
                self.scrollbar.grid_remove()
            if need:
                self._sb_paint()
        except Exception:
            pass

    def _sb_paint(self, hover=None):
        """画滑块：默认一档浅色，鼠标移上去加深，宽度贴着右侧 3px 内缩。"""
        c = getattr(self, "scrollbar", None)
        if c is None:
            return
        if hover is not None:
            self._sb_hover = hover
        try:
            c.delete("all")
            h = int(c.winfo_height())
            if h < 20:
                return
            first, last = self._sb_first, self._sb_last
            span = max(0.02, last - first)
            y0 = int(round(first * h))
            y1 = int(round(last * h))
            if y1 - y0 < 28:
                y1 = min(h, y0 + 28)
                y0 = max(0, y1 - 28)
            col = self.CORAL if self._sb_hover else self.FAINT
            c.create_rectangle(3, y0 + 1, 8, y1 - 1, fill=col, outline="")
        except Exception:
            pass

    def _sb_press(self, e):
        """按在滑块上开始拖；按在空白处直接把视图跳过去。"""
        try:
            h = max(1, int(self.scrollbar.winfo_height()))
            y0 = int(round(self._sb_first * h))
            y1 = int(round(self._sb_last * h))
            if y1 - y0 < 28:
                y1 = min(h, y0 + 28)
                y0 = max(0, y1 - 28)
            if y0 <= e.y <= y1:
                self._sb_grab = (e.y, self._sb_first)
            else:
                span = max(0.02, self._sb_last - self._sb_first)
                frac = max(0.0, min(1.0 - span, (e.y - (y1 - y0) / 2.0) / h))
                self.scroll_canvas.yview_moveto(frac)
                self._sb_grab = (e.y, self._sb_first)
        except Exception:
            self._sb_grab = None

    def _sb_drag(self, e):
        if not self._sb_grab:
            return
        try:
            h = max(1, int(self.scrollbar.winfo_height()))
            y0, f0 = self._sb_grab
            span = max(0.02, self._sb_last - self._sb_first)
            frac = f0 + (e.y - y0) / float(h)
            self.scroll_canvas.yview_moveto(max(0.0, min(1.0 - span, frac)))
        except Exception:
            pass

    def _sb_release(self, _e=None):
        self._sb_grab = None

    def _draw_ring(self, frac, color, main, sub):
        """进度环已移除，只保留裸时钟（Tk 的 arc 在极小 extent 会画成整圈）。"""
        try:
            if self.lbl_clock.cget("text") != main:
                self.lbl_clock.configure(text=main)
            if self.lbl_clock.cget("fg") != color:
                self.lbl_clock.configure(fg=color)
            if self.lbl_clock_sub.cget("text") != sub:
                self.lbl_clock_sub.configure(text=sub)
        except Exception:
            pass

    def _draw_tomatoes(self, n, force=False):
        """番茄点阵 + 今日目标进度。

        有目标时点阵按目标画（超出 9 个封顶），没目标时沿用旧的 9 点阵；
        已达的点实心主色、未达的空心 TRACK。文案在有目标时显示「2 / 4」。
        """
        goal = _cfg_int(self.cfg, "pomo_goal", 4, 0, 20)
        key = (n, goal)
        if not force and key == getattr(self, "_last_tomato_n", None):
            return
        self._last_tomato_n = key
        c = self.tomato_c
        c.delete("all")
        slots = min(goal if goal > 0 else 9, 9)
        slots = max(1, slots)
        shown = min(n, slots)
        left, dot, width = 2.0, 8.0, 116.0
        step = 0.0 if slots <= 1 else (width - 2 * left - dot) / (slots - 1)
        for i in range(slots):
            x = left + i * step
            c.create_oval(x, 3, x + dot, 11,
                          fill=(self.CORAL if i < shown else self.TRACK), outline="")
        if goal > 0:
            self.lbl_tomato_n.configure(text="%d / %d" % (n, goal))
        else:
            self.lbl_tomato_n.configure(
                text=(tr("%d 个") % n) if n <= 8 else (tr("8 + %d 个") % (n - 8)))

    def _draw_timer(self):
        now = time.monotonic()
        streak = (self.streak_frozen if self.streak_frozen is not None
                  else ((now - self.study_since)
                        if self.study_since is not None else 0.0))
        has_streak = ((self.streak_frozen is not None and self.streak_frozen > 0)
                      or self.study_since is not None)
        span = self.pomo_focus_sec or 1500
        # 时钟显示：elapsed / remaining。番茄未启用时 remaining 静默回落已用时间，
        # 不给灰选项、不给空状态（用户切回番茄后仍按原选择显示）。
        clock_mode = str(self.cfg.get("clock_mode", "elapsed"))
        if clock_mode not in CLOCK_MODES:
            clock_mode = "elapsed"
        if self.pomo_enabled and self.pomo_phase == "break":
            frac = self.pomo_elapsed / self.pomo_break_sec
            if clock_mode == "remaining":
                left = max(0, self.pomo_break_sec - self.pomo_elapsed)
                main, sub = self._clock_span(left), tr("休息 · 剩余")
            else:
                main, sub = self._clock_span(self.pomo_elapsed), tr("休息 · 已用")
            color = self.TEAL
            phase = tr("番茄钟 · 休息中")
        elif self.pomo_enabled:
            frac = self.pomo_elapsed / self.pomo_focus_sec
            if clock_mode == "remaining":
                left = max(0, self.pomo_focus_sec - self.pomo_elapsed)
                main, sub = self._clock_span(left), tr("专注 · 剩余")
            else:
                main, sub = self._clock_span(self.pomo_elapsed), tr("专注 · 已用")
            color = self.CORAL
            phase = tr("番茄钟 · 专注中")
        else:
            # 未进入专注时显示「本次守护」有效运行时长（排除暂停）
            shown = streak if has_streak else self.watch_elapsed
            sub = tr("连续专注") if has_streak else tr("本次守护")
            phase = ""
            frac = (shown % span) / span
            main, color = fmt_clock(shown), self.INK   # 正计时用正文色，红色只留给番茄
        if self.paused:
            # 暂停时一切冻结：数字停住、环变灰、明确标注状态
            color, sub, phase = self.GRAY, tr("已暂停"), ""
        self._draw_ring(frac, color, main, sub)
        self.lbl_ring_state.configure(text=phase)
        self.lbl_streak.configure(text=fmt_dur(streak))
        try:
            self.lbl_stat_focus.configure(text="%d" % int(self.study_total // 60))
            self.lbl_stat_distract.configure(
                text="%d" % int(self.stat_distracted_sec // 60))
            self.lbl_stat_popup.configure(text="%d" % self.stat_popups)
        except Exception:
            pass
        self._draw_tomatoes(self.stat_tomatoes)

    # ---------------- 1 秒 UI 计时 / 自适应 ----------------
    def _tick(self):
        """每秒刷新计时显示并推进番茄钟；与 2 秒判定轮询解耦。"""
        if self._stopped:
            return
        try:
            now = time.monotonic()
            delta = max(0.0, min(now - self.last_pomo_tick, 5.0))
            self.last_pomo_tick = now
            if self.quick_until is not None:
                if now >= self.quick_until:
                    self.end_quick_pause(False)
                else:
                    self._update_quick_label()
            if not self.paused:
                # 只在运行时累计：暂停期间不计时，进度环 / 已运行 / 守护时长全部冻结
                self.watch_elapsed += delta
                if self.pomo_enabled:
                    # 番茄钟按墙上时间走：当前看的是哪个窗口都照常倒计时
                    self._advance_pomo(delta, True, True)
            self._draw_timer()
            self._update_footer()
        except Exception:
            append_file(ERROR_LOG, "\n[%s] tick error\n%s" % (
                datetime.datetime.now(), traceback.format_exc()))
        finally:
            if not self._stopped:
                try:
                    self.root.after(1000, self._tick)
                except Exception:
                    pass

    def _on_wheel(self, event):
        """窗口缩小时用鼠标滚轮滚动内容区；子窗口滚轮不串到主界面。"""
        try:
            if not self.root.winfo_exists():
                return
            # bind_all 会收到所有 Toplevel 的滚轮事件。只放行主内容区
            # （content / canvas / scrollbar）的控件链，避免「我的数据」
            # 表格或编辑框滚动时把主界面一起滚了。
            w = event.widget
            allowed = (self.content, self.scroll_canvas, self.scrollbar)
            while w is not None and w not in allowed:
                w = getattr(w, "master", None)
            if w is None:
                return
            self.scroll_canvas.yview_scroll(
                -1 if event.delta > 0 else 1, "units")
        except Exception:
            pass

    def _paint_banner(self, w):
        """重绘品牌条右下角的装饰弧线（纯装饰，不承载信息）。

        弧线颜色跟着卡片色走，拖不透明度时要重算；但只改图元颜色，
        不 delete 再 create——那样每 90ms 会闪一帧空白。
        """
        c = getattr(self, "banner_decor", None)
        if c is None:
            return
        try:
            soft = soft_accent(self.CORAL, self.CARD, light=0.76, dark=0.42)
            mid = soft_accent(self.CORAL, self.CARD, light=0.88, dark=0.58)
            dot1 = mix(self.CORAL, self.CARD, 0.55)
            dot2 = mix(self.CORAL, self.CARD, 0.75)
            ids = getattr(self, "_banner_ids", None)
            if ids and getattr(self, "_banner_cv", None) is c:
                try:
                    c.itemconfigure(ids[0], outline=soft)
                    c.itemconfigure(ids[1], outline=mid)
                    c.itemconfigure(ids[2], fill=dot1)
                    c.itemconfigure(ids[3], fill=dot2)
                    return
                except Exception:
                    pass
            c.delete("all")
            self._banner_ids = [
                c.create_arc(-40, -20, 150, 170, start=200, extent=100,
                             style="arc", outline=soft, width=18),
                c.create_arc(10, 10, 130, 130, start=200, extent=90,
                             style="arc", outline=mid, width=6),
                c.create_oval(150, 4, 158, 12, fill=dot1, outline=""),
                c.create_oval(168, 20, 173, 25, fill=dot2, outline=""),
            ]
            self._banner_cv = c
        except Exception:
            self._banner_ids = None
            self._banner_cv = None

    def _on_banner_resize(self, event):
        """拖动窗口时防抖重绘横幅，并让长文本随宽度换行。"""
        if event.width < 2:
            return
        w = int(event.width)
        if self._banner_job is not None:
            try:
                self.banner.after_cancel(self._banner_job)
            except Exception:
                pass

        def repaint():
            self._banner_job = None
            try:
                self._paint_banner(w)
            except Exception:
                pass

        self._banner_job = self.banner.after(70, repaint)
        try:
            self.lbl_window.configure(wraplength=max(300, w - 60))
            self.lbl_target.configure(wraplength=max(280, w - 130))
            self.lbl_judge.configure(wraplength=max(300, w - 60))
        except Exception:
            pass

    def on_pomo_toggle(self):
        self.pomo_enabled = bool(self.pomo_var.get())
        self.cfg["pomo_enabled"] = self.pomo_enabled
        save_config(self.cfg)
        self.pomo_phase = "focus"
        self.pomo_elapsed = 0.0
        try:
            self.lbl_pomo_hint.configure(text=self._pomo_hint_text(False))
        except Exception:
            pass
        self._fit_pomo_band()
        self.trace(tr("番茄钟周期：") + (tr("开启") if self.pomo_enabled else tr("停用")))
        self._draw_timer()

    def _pomo_commit(self, var, lo, hi, cur_sec):
        """把输入框内容落成分钟数：空串 / 非数字 / 越界一律夹紧并回填。

        只在这里（回车、失焦、点箭头）校验并回写；打字过程中不绑定任何按键，
        否则夹紧会把光标顶走。
        """
        try:
            raw = str(var.get()).strip()
        except tk.TclError:
            raw = ""
        try:
            v = int(raw)
        except (TypeError, ValueError):
            v = None
        v = max(lo, min(hi, v if v is not None else cur_sec // 60))
        if raw != str(v):
            try:
                var.set(str(v))
            except tk.TclError:
                pass
        return v

    def _on_pomo_enter(self, _event=None):
        """回车 / 小键盘回车：提交并吃掉事件（避免触发默认行为）。"""
        self.on_pomo_change()
        return "break"

    def on_pomo_change(self):
        f = self._pomo_commit(self.focus_min_var, 1, 120, self.pomo_focus_sec)
        b = self._pomo_commit(self.break_min_var, 1, 60, self.pomo_break_sec)
        self.pomo_focus_sec, self.pomo_break_sec = f * 60, b * 60
        self.cfg["pomo_focus_min"], self.cfg["pomo_break_min"] = f, b
        save_config(self.cfg)
        self._draw_timer()

    def _advance_pomo(self, delta, study_tick, wall_tick):
        if not self.pomo_enabled:
            return
        if self.pomo_phase == "focus":
            if study_tick:
                self.pomo_elapsed += delta
            if self.pomo_elapsed >= self.pomo_focus_sec:
                self._pomo_finish_focus()
        else:
            if wall_tick:
                self.pomo_elapsed += delta
            if self.pomo_elapsed >= self.pomo_break_sec:
                self._pomo_finish_break()

    def _pomo_notice(self, title, msg):
        """非阻塞阶段提示：不 grab_set、不 wait_window，主循环照常轮询。"""
        try:
            t = self.theme
            win = tk.Toplevel(self.root)
            win.title(title)
            win.attributes("-topmost", True)
            win.configure(bg=t["card"])
            win.resizable(False, False)
            tk.Label(win, text=title, font=("Microsoft YaHei", 14, "bold"),
                     bg=t["card"], fg=t["primary"]).pack(pady=(22, 6))
            tk.Label(win, text=msg, font=("Microsoft YaHei", 10),
                     bg=t["card"], fg=t["ink"], wraplength=300,
                     justify="center").pack(padx=24, pady=(0, 12))
            tk.Button(win, text=tr("知道了"), font=("Microsoft YaHei", 9),
                      bg=t["primary"], fg=t["on_primary"], relief="flat",
                      padx=18, pady=5, cursor="hand2",
                      command=win.destroy).pack(pady=(0, 18))
            # 文案长度随语言变，窗口按实际内容撑开（英文常比中文多一行）
            win.update_idletasks()
            w = max(360, win.winfo_reqwidth())
            h = max(176, win.winfo_reqheight())
            win.geometry("%dx%d+%d+%d" % (
                w, h, win.winfo_screenwidth() // 2 - w // 2,
                win.winfo_screenheight() // 2 - h // 2))

            def auto_close():
                try:
                    if win.winfo_exists():
                        win.destroy()
                except Exception:
                    pass

            win.after(8000, auto_close)
        except Exception:
            pass

    def _pomo_finish_focus(self):
        self.stat_tomatoes += 1
        self.pomo_phase = "break"
        self.pomo_elapsed = 0.0
        log_event("pomo_break_start", "", self.pomo_focus_sec)
        self.trace(tr("完成 1 个番茄，进入 %d 分钟休息") % (self.pomo_break_sec // 60))
        self._beep()
        self._pomo_notice(tr("专注完成"), tr("完成 1 个番茄。\n休息 %d 分钟，期间不判定分心。")
                          % (self.pomo_break_sec // 60))

    def _pomo_finish_break(self):
        self.pomo_phase = "focus"
        self.pomo_elapsed = 0.0
        log_event("pomo_focus_start", "", 0)
        self.trace(tr("休息结束，开始下一个番茄"))
        self._beep()
        self._pomo_notice(tr("休息结束"), tr("开始下一个专注时段吧。"))

    def _tk_error(self, exc, val, tb):
        append_file(ERROR_LOG, "\n[%s] Tk callback error\n%s" % (
            datetime.datetime.now(), "".join(traceback.format_exception(exc, val, tb))))

    def trace(self, msg):
        line = "[%s] %s\n" % (datetime.datetime.now().strftime("%H:%M:%S"), msg)
        append_file(APP_LOG, line)
        self._last_trace = msg[:60]
        self._update_footer()

    def _update_footer(self):
        """底部状态统一由计时链刷新，避免 trace 与计时互相覆盖。"""
        try:
            msg = getattr(self, "_last_trace", "") or tr("日志：focus_log.csv")
            # 原来截到 24 字，中文启动提示会在「点「开始专注」」中间断掉、括号还开着。
            # 放宽到 34 字，常见提示能完整说完；再长才省略。
            if len(msg) > 34:
                msg = msg[:34] + "…"
            self.lbl_footer.configure(
                text=tr("%s   ·   已运行 %s") % (msg, fmt_clock(self.watch_elapsed)))
        except Exception:
            pass

    # ---------------- 主循环 ----------------
    def _freeze_streak(self, now=None):
        """非学习状态（豁免 / 待机 / 休息 / 暂停）冻结连续专注，
        避免锁屏一夜后回来显示「连续专注 8 小时」。"""
        if self.streak_frozen is None and self.study_since is not None:
            self.streak_frozen = max(0.0, (now or time.monotonic()) - self.study_since)
            self.study_since = None

    def _resume_streak(self, now=None):
        """回到学习窗口时恢复冻结的连续专注（接着走，不清零）。"""
        if self.streak_frozen is not None:
            now = now or time.monotonic()
            self.study_since = ((now - self.streak_frozen)
                                if self.streak_frozen > 0 else None)
            self.streak_frozen = None

    def _freeze_distract(self):
        """豁免 / 忽略 / 暂停 / 目标丢失时冻结分心计时，不累计、不弹窗。"""
        if self.distract_start is not None:
            self.distract_accum += time.monotonic() - self.distract_start
            self.distract_start = None

    def _distract_elapsed(self):
        d = self.distract_accum
        if self.distract_start is not None:
            d += time.monotonic() - self.distract_start
        return d

    def _end_distract(self, as_study=False, corrected=False):
        """一轮分心结束（回到学习 / 被拉回 / 判定改判为学习）。

        corrected=True 表示用户明确说「这是在学」：本轮整段不计入分心，
        也不算「及时回归」，避免把学习时间记成分心。
        """
        d = self._distract_elapsed()
        if d > 0:
            if corrected:
                self.trace(tr("本轮已改判为学习（%s 不计入分心）") % fmt_dur(d))
            elif as_study and d < self.threshold and self.popup is None:
                self.stat_silent += 1
                log_event("silent_return", self.distract_app, d)
            else:
                self.stat_distracted_sec += d
        self.distract_start = None
        self.distract_accum = 0.0
        self.distract_app = ""
        self.distract_info = None

    def check(self):
        """轮询入口：任何异常都必须重新调度，否则守护进程静默停摆。"""
        try:
            self._check_once()
        except Exception:
            append_file(ERROR_LOG, "\n[%s] check error\n%s" % (
                datetime.datetime.now(), traceback.format_exc()))
            try:
                self.trace(tr("检测异常已恢复（详见 error.log）"))
            except Exception:
                pass
        finally:
            if not self._stopped:
                try:
                    self.root.after(self.poll * 1000, self.check)
                except Exception:
                    pass

    def _check_once(self):
        info = get_foreground_info()
        state, reason = classify(info, self.cfg, self.focus)
        now = time.monotonic()
        delta = max(0.0, min(now - self.last_tick, 15.0))  # 防休眠 / 弹窗阻塞后跳变
        self.last_tick = now

        # 弹窗被置顶拉到前台后，前台窗口就是它自己（自身 PID -> exempt）。
        # 若按普通豁免处理会冻结分心计时，弹窗上的「已分心 X 秒」就停住不动了。
        # 因此：弹窗开着且前台是自身窗口时跳过本次采样，让计时继续走；
        # 只有用户主动切回主界面才视为「回来学习」，自动收掉弹窗。
        if self.popup is not None and state == "exempt":
            try:
                root_hwnd = int(self.root.winfo_id())
            except Exception:
                root_hwnd = None
            if root_hwnd is not None and info["hwnd"] == root_hwnd:
                self._end_distract(as_study=False)
                self._close_popup()
                self._set_state(tr("专注中"), tr("已回到%s界面，本轮分心结束") % APP_NAME,
                                self.GREEN, info, tr("已回到学习"))
            return

        if state in ("study", "distract") and info.get("title"):
            self.last_external = info

        pomo_break = self.pomo_enabled and self.pomo_phase == "break" and not self.paused
        study_tick = (state == "study") and not self.paused and not pomo_break

        # 番茄钟推进已移到 1 秒 UI tick（按墙上时间走，像真计时器）；
        # 此处只保留基于判定结果的专注时长累计，避免双重计时。

        if study_tick:
            self.study_total += delta
            # 关闭周期时：连续专注每满一个周期折算一个番茄（不打断）
            if not self.pomo_enabled and self.study_since is not None:
                n = int((now - self.study_since) // self.pomo_focus_sec)
                if n > self.streak_tomato_mark:
                    self.stat_tomatoes += n - self.streak_tomato_mark
                    self.streak_tomato_mark = n

        if pomo_break:
            self._freeze_distract()
            self._freeze_streak(now)
            left = max(0, self.pomo_break_sec - self.pomo_elapsed)
            self._set_state(tr("休息中"),
                            tr("番茄钟休息中 · 剩余 %s，不判定分心") % fmt_clock(left),
                            self.TEAL, info, tr("休息中（免打扰）"))
        elif self.paused:
            self._freeze_distract()
            self._freeze_streak(now)
            if self.quick_until is not None:
                left = max(0.0, self.quick_until - now)
                self._set_state(
                    tr("已放行"), tr("临时放行中 · 剩余 %s，到点自动恢复") % fmt_clock(left),
                    self.TEAL, info, tr("临时放行（免打扰）"))
            else:
                hint = (tr("点「继续专注」恢复，当前不判定分心、不计时") if self._started
                        else tr("点「开始专注」启动，当前不判定分心、不计时"))
                self._set_state(tr("已暂停"), hint, self.GRAY, info, tr("已暂停"))
        elif state == "exempt":
            self._freeze_distract()
            self._freeze_streak(now)
            self._set_state(tr("专注中"), tr("自身界面，已自动豁免（不会对自己弹窗）"),
                            self.GREEN, info, reason)
        elif state == "ignore":
            self._freeze_distract()
            self._freeze_streak(now)
            self._set_state(tr("待机"), reason, self.GRAY, info, reason)
        elif state == "focus_lost":
            self._freeze_distract()
            self._freeze_streak(now)
            self._set_state(tr("目标已丢失"), tr("聚焦窗口已关闭，守护已暂停，请重新锁定目标"),
                            self.ORANGE, info, reason)
        elif state == "study":
            if self.distract_start is not None or self.distract_accum > 0:
                self._end_distract(as_study=True)
                if self.popup is not None:
                    self._close_popup()
            self._resume_streak(now)
            if self.study_since is None:
                self.study_since = now
                self.streak_tomato_mark = 0
            self._set_state(tr("专注中"), reason, self.GREEN, info, reason)
        else:  # distract
            self.streak_frozen = None       # 真正分心：连续专注打断
            if self.study_since is not None:
                self.study_since = None
                self.streak_tomato_mark = 0
            if self.distract_start is None:
                self.distract_start = now
                self.distract_app = (info["proc"] or tr("未知程序")
                                     if LOG_SETTINGS["process_only"]
                                     else info["proc"] or info["title"] or tr("未知程序"))
                self.distract_info = info
                self.trace(tr("离开学习 -> %s") % self.safe(self.distract_app[:60]))
            d = self._distract_elapsed()
            self._set_state(tr("分心中"), tr("%s · 已 %s") % (reason, fmt_dur(d)),
                            self.RED, info, reason)
            if self.popup is None and d >= self.threshold:
                self.show_popup(d)

    def _apply_state_style(self):
        """状态胶囊：浅色底 + 同色圆点。"""
        try:
            color = getattr(self, "_state_color", self.GREEN)
            soft = soft_accent(color, self.CARD, light=0.86, dark=0.74)
            self.state_pill.configure(bg=soft)
            self.lbl_state.configure(bg=soft, fg=self.INK)
            self.state_dot.configure(bg=soft)
            self.state_dot.itemconfigure("dot", fill=color)
        except Exception:
            pass

    def _set_state(self, text, reason, color, info, judge_reason):
        self._state_color = color
        self.lbl_state.configure(text=text)
        self._apply_state_style()
        self.lbl_reason.configure(text=reason)
        ext = self.last_external
        if ext and ext.get("title"):
            t = ext["title"]
            if len(t) > 62:
                t = t[:62] + "…"
            self.lbl_window.configure(text=tr("当前窗口：%s  [%s]") % (t, ext.get("proc") or "?"))
        else:
            self.lbl_window.configure(text=tr("当前窗口：—"))
        self.lbl_judge.configure(text=tr("判定：%s") % judge_reason)
        try:
            self.lbl_stats.configure(
                text=tr("弹窗 %d 次 · 及时回归 %d 次 · 累计分心 %s · 运行 %s") % (
                    self.stat_popups, self.stat_silent,
                    fmt_dur(self.stat_distracted_sec),
                    fmt_dur(self.watch_elapsed)))
        except Exception:
            pass          # 旧布局的统计行已并入 Hero 三格
        self._draw_timer()
        self.last_state, self.last_reason = text, reason

    # ---------------- 弹窗 ----------------
    def _alert_key(self):
        """提醒冷却的分组键：优先进程名，拿不到时退回窗口标题。"""
        try:
            key = self.safe(self.distract_app).strip().lower()
        except Exception:
            key = ""
        if not key:
            info = self.distract_info or self.last_external or {}
            key = str(info.get("proc") or info.get("title") or "").strip().lower()
        return key or "?"

    def _alert_cooling(self):
        """同一窗口在冷却期内再次分心：直接不弹（不计数、不写日志、不响铃）。

        分心时长照常累计——冷却只是减少打扰，不是停止计时。
        """
        if not bool(self.cfg.get("alert_cooldown", False)):
            return False          # 总开关关掉：每次分心都弹，不做任何抑制
        key = self._alert_key()
        now = time.monotonic()
        cool = max(0, _cfg_int(self.cfg, "alert_cooldown_min", 5, 1, 30)) * 60.0
        if cool <= 0:
            return False
        last = self._alert_last.get(key)
        if last is not None and now - last < cool:
            return True
        # 顺手清理过期条目，长跑一天也不会把字典撑大
        if len(self._alert_last) > 64:
            for k, t in list(self._alert_last.items()):
                if now - t >= cool:
                    self._alert_last.pop(k, None)
        return False

    def show_popup(self, dur):
        if self._alert_cooling():
            return
        self._alert_last[self._alert_key()] = time.monotonic()
        self.stat_popups += 1
        log_event("popup", self.distract_app, dur)
        self.trace(tr("分心 %s，弹窗拉回") % fmt_dur(dur))
        self._beep()

        t = self.theme
        win = tk.Toplevel(self.root)
        win.title(tr("分心提醒"))
        win.attributes("-topmost", True)
        win.configure(bg=t["popup_bg"])
        if self.badge_img:
            try:
                win.iconphoto(True, self.badge_img)
            except Exception:
                pass
        win.resizable(False, False)
        win.geometry("520x286+%d+%d" % (
            win.winfo_screenwidth() // 2 - 260,
            win.winfo_screenheight() // 2 - 143))
        big = tkfont.Font(family="Microsoft YaHei", size=21, weight="bold")
        mid = tkfont.Font(family="Microsoft YaHei", size=11)

        tk.Label(win, text=tr("该回到学习了"), font=big, bg=t["popup_bg"],
                 fg=t["popup_fg"], anchor="w").pack(
                     fill="x", padx=28, pady=(26, 2))
        dur_label = tk.Label(
            win, text=tr("已分心 %s") % fmt_dur(dur),
            font=("Microsoft YaHei", 14, "bold"),
            bg=t["popup_bg"], fg=t["popup_sub"], anchor="w")
        dur_label.pack(fill="x", padx=28)
        tk.Label(win, text=tr("当前在用：%s") % self.safe(self.distract_app)[:40],
                 font=("Microsoft YaHei", 10), bg=t["popup_bg"],
                 fg=t["popup_fg"], anchor="w").pack(
                     fill="x", padx=28, pady=(12, 14))
        tk.Frame(win, bg=t["popup_sub"], height=1).pack(fill="x", padx=28)

        closed = [False]

        def back(corrected=False):
            if closed[0]:
                return
            closed[0] = True
            total = self._distract_elapsed()
            if total > 0:
                log_event("corrected" if corrected else "return",
                          self.distract_app, total)
                self.trace(tr("回到学习（本轮分心共 %s）") % fmt_dur(total))
            self._end_distract(as_study=False, corrected=corrected)
            self.popup = None
            try:
                win.destroy()
            except Exception:
                pass

        def remember():
            info = self.distract_info or self.last_external or {}
            val = info.get("exe") or info.get("proc") or ""
            if val:
                self._add_rule("path" if info.get("exe") else "process",
                               val, self.safe(
                                   (info.get("title") or self.distract_app)[:40]))
                self.trace(tr("已记住学习规则：%s") % self.safe(val[-50:]))
            back(corrected=True)

        brow = tk.Frame(win, bg=t["popup_bg"])
        brow.pack(fill="x", padx=28, pady=(16, 22))
        tk.Button(brow, text=tr("继续学习"), font=mid, bg=t["popup_btn_bg"],
                  fg=t["popup_btn_fg"], activebackground=t["popup_sub"],
                  relief="flat", padx=22, pady=8, cursor="hand2",
                  command=back).pack(side="left")
        tk.Button(brow, text=tr("这是在学，记住它"), font=mid,
                  bg=t["popup_alt_bg"], fg=t["popup_alt_fg"],
                  activebackground=t["popup_sub"], relief="flat",
                  padx=16, pady=8, cursor="hand2",
                  command=remember).pack(side="left", padx=8)

        win.bind("<Return>", lambda e: back())
        win.bind("<Escape>", lambda e: back())
        win.protocol("WM_DELETE_WINDOW", back)

        def tick():
            try:
                if win.winfo_exists() and closed[0] is False:
                    dur_label.configure(text=tr("已分心 %s") % fmt_dur(self._distract_elapsed()))
                    win.after(1000, tick)
            except Exception:
                pass
        win.after(1000, tick)
        try:
            user32.SetForegroundWindow(int(win.winfo_id()))
        except Exception:
            pass
        self.popup = win

    def _close_popup(self):
        win = self.popup
        self.popup = None
        if win is not None:
            try:
                win.destroy()
            except Exception:
                pass

    # ---------------- 模式 / 聚焦 ----------------
    def on_mode_change(self):
        if self.mode_var.get() == 1:
            if not self.focus["hwnd"]:
                self.mode_var.set(0)
                self.open_picker()
            else:
                self.focus["enabled"] = True
                self.trace(tr("切换到聚焦模式"))
        else:
            self.focus["enabled"] = False
            self.trace(tr("切换到智能判定模式"))

    def _set_focus(self, hwnd, title, proc):
        self.focus = {"enabled": True, "hwnd": hwnd, "title": title, "proc": proc}
        self.mode_var.set(1)
        self.lbl_target.configure(text=tr("聚焦目标：%s  [%s]") % (title[:52], proc or "?"),
                                  fg=self.INK)
        self.trace(tr("已锁定聚焦目标：%s") % self.safe(title[:50]))

    def lock_last(self):
        info = self.last_external
        if not info or not info.get("hwnd"):
            messagebox.showinfo(tr("锁定目标"), tr("还没有检测到外部窗口。\n请先在要锁定的窗口停留几秒，再点这个按钮。"))
            return
        self._set_focus(info["hwnd"], info["title"], info["proc"])

    def clear_focus(self):
        self.focus = {"enabled": False, "hwnd": None, "title": "", "proc": ""}
        self.mode_var.set(0)
        self.lbl_target.configure(text=tr("聚焦目标：未锁定"), fg=self.GRAY)
        self.trace(tr("已清除聚焦"))

    def open_picker(self):
        dlg = tk.Toplevel(self.root)
        dlg.title(tr("选择要聚焦的窗口"))
        dlg.configure(bg=self.BG)
        dlg.geometry("620x380+%d+%d" % (
            self.root.winfo_rootx() + 20, self.root.winfo_rooty() + 40))
        dlg.transient(self.root)
        dlg.grab_set()
        tk.Label(dlg, text=tr("双击某一行，或选中后点「锁定选中」："),
                 font=("Microsoft YaHei", 10), bg=self.BG, fg=self.INK,
                 anchor="w").pack(fill="x", padx=14, pady=(12, 6))
        frame = tk.Frame(dlg, bg=self.BG)
        frame.pack(fill="both", expand=True, padx=14)
        sb = tk.Scrollbar(frame)
        sb.pack(side="right", fill="y")
        lb = tk.Listbox(frame, font=("Microsoft YaHei", 9), yscrollcommand=sb.set,
                        bg=self.INPUT_BG, fg=self.INPUT_FG, selectbackground=self.LIST_SEL)
        lb.pack(side="left", fill="both", expand=True)
        sb.configure(command=lb.yview)

        items = []

        def refresh():
            items.clear()
            lb.delete(0, "end")
            wins = list_visible_windows()
            for hwnd, title, proc in wins:
                show = title if len(title) <= 62 else title[:62] + "…"
                lb.insert("end", "%s   |   %s" % (show, proc or "?"))
                items.append((hwnd, title, proc))
            if not items:
                lb.insert("end", tr("（没有找到可见窗口）"))

        def do_lock():
            sel = lb.curselection()
            if not sel or sel[0] >= len(items):
                messagebox.showinfo(tr("选择窗口"), tr("请先选中一行。"), parent=dlg)
                return
            hwnd, title, proc = items[sel[0]]
            self._set_focus(hwnd, title, proc)
            dlg.destroy()

        lb.bind("<Double-Button-1>", lambda e: do_lock())
        brow = tk.Frame(dlg, bg=self.BG)
        brow.pack(fill="x", padx=14, pady=10)
        tk.Button(brow, text=tr("刷新列表"), font=("Microsoft YaHei", 9), width=10,
                  command=refresh).pack(side="left")
        tk.Button(brow, text=tr("锁定选中"), font=("Microsoft YaHei", 9, "bold"), width=12,
                  bg=self.BLUE, fg=self.ON_PRIMARY, relief="flat", command=do_lock).pack(side="right")
        tk.Button(brow, text=tr("取消"), font=("Microsoft YaHei", 9), width=8,
                  command=dlg.destroy).pack(side="right", padx=8)
        self._fit_text_widths(dlg)      # 英文 "Lock selected" 比「锁定选中」长
        refresh()

    # ---------------- 「这一刻算学习」 / 规则管理 ----------------
    def _add_rule(self, kind, value, label):
        value = (value or "").strip()
        if not value:
            return False
        learned = self.cfg.setdefault("learned", [])
        if any(r["kind"] == kind and r["value"].lower() == value.lower() for r in learned):
            self._refresh_rules()
            return False
        learned.append({
            "kind": kind, "value": value, "label": label,
            "added": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        })
        save_config(self.cfg)
        self._refresh_rules()
        return True

    def _refresh_rules(self):
        n = len(self.cfg.get("learned", []))
        try:
            self.lbl_rules.configure(text=(tr("已记住 %d 条规则") % n) if n else "")
        except Exception:
            pass

    def open_learn_dialog(self, info=None):
        target = info or self.last_external
        if not target or not target.get("hwnd"):
            messagebox.showinfo(tr("这一刻算学习"), tr("还没有检测到外部窗口。\n请先在要放行的窗口停留几秒，再点这个按钮。"))
            return
        title = target.get("title") or ""
        proc = target.get("proc") or ""
        exe = target.get("exe") or ""

        dlg = tk.Toplevel(self.root)
        dlg.title(tr("这一刻算学习"))
        dlg.configure(bg=self.BG)
        dlg.geometry("520x340+%d+%d" % (
            self.root.winfo_rootx() + 20, self.root.winfo_rooty() + 60))
        dlg.transient(self.root)
        dlg.grab_set()
        f_body = ("Microsoft YaHei", 10)
        f_small = ("Microsoft YaHei", 9)

        tk.Label(dlg, text=tr("把刚才那个窗口记成「学习」，下次自动放行："),
                 font=("Microsoft YaHei", 11, "bold"), bg=self.BG, fg=self.INK,
                 anchor="w").pack(fill="x", padx=16, pady=(14, 8))
        box = tk.Frame(dlg, bg=self.INPUT_BG, highlightbackground=self.BORDER, highlightthickness=1)
        box.pack(fill="x", padx=16)
        tk.Label(box, text=tr("标题：") + (title[:64] or "—"), font=f_small, bg=self.INPUT_BG,
                 fg=self.INK, anchor="w", wraplength=470, justify="left").pack(fill="x", padx=10, pady=(8, 2))
        tk.Label(box, text=tr("程序：") + (proc or "?") + ("   " + exe[-52:] if exe else ""),
                 font=f_small, bg=self.INPUT_BG, fg=self.GRAY, anchor="w",
                 wraplength=470, justify="left").pack(fill="x", padx=10, pady=(0, 8))

        kind = tk.StringVar(value="path" if exe else "process")
        tk.Radiobutton(dlg, text=tr("按这个程序放行（推荐，最稳）"), variable=kind,
                       value="path" if exe else "process", font=f_body, bg=self.BG,
                       fg=self.INK, activebackground=self.BG).pack(anchor="w", padx=18, pady=(10, 0))
        tk.Radiobutton(dlg, text=tr("按标题关键词放行（可改下面的词）"), variable=kind,
                       value="title", font=f_body, bg=self.BG, fg=self.INK,
                       activebackground=self.BG).pack(anchor="w", padx=18)
        ent = tk.Entry(dlg, font=f_body, width=40)
        ent.insert(0, guess_keyword(title))
        ent.pack(anchor="w", padx=38, pady=(2, 4))
        tk.Radiobutton(dlg, text=tr("只放行这一次，不记规则"), variable=kind,
                       value="once", font=f_body, bg=self.BG, fg=self.INK,
                       activebackground=self.BG).pack(anchor="w", padx=18)

        def confirm():
            k = kind.get()
            if k == "title":
                v = ent.get().strip() or guess_keyword(title)
                self._add_rule("title", v, self.safe(title[:40]))
            elif k in ("path", "process"):
                v = exe if k == "path" and exe else proc
                if not v:
                    v = proc
                self._add_rule("path" if (k == "path" and exe) else "process",
                               v, self.safe(title[:40]))
            # once：不写规则
            self._correct_once()
            dlg.destroy()

        brow = tk.Frame(dlg, bg=self.BG)
        brow.pack(fill="x", padx=16, pady=(10, 12))
        tk.Button(brow, text=tr("确定"), font=("Microsoft YaHei", 10, "bold"), width=12,
                  bg=self.GREEN, fg=self.ON_PRIMARY, relief="flat", command=confirm).pack(side="right")
        tk.Button(brow, text=tr("取消"), font=f_body, width=8,
                  command=dlg.destroy).pack(side="right", padx=8)

    def _correct_once(self):
        """把当前这一轮分心改判为学习，并关掉可能开着的弹窗。"""
        self._end_distract(corrected=True)
        self._close_popup()
        self.streak_frozen = None
        self.study_since = time.monotonic()
        self.trace(tr("误判已纠正，本轮按学习处理（不计入分心）"))

    def open_rules(self):
        dlg = tk.Toplevel(self.root)
        dlg.title(tr("管理已记住的规则"))
        dlg.configure(bg=self.BG)
        dlg.geometry("560x330+%d+%d" % (
            self.root.winfo_rootx() + 20, self.root.winfo_rooty() + 60))
        dlg.transient(self.root)
        dlg.grab_set()
        frame = tk.Frame(dlg, bg=self.BG)
        frame.pack(fill="both", expand=True, padx=14, pady=12)
        sb = tk.Scrollbar(frame)
        sb.pack(side="right", fill="y")
        lb = tk.Listbox(frame, font=("Microsoft YaHei", 9), yscrollcommand=sb.set,
                        bg=self.INPUT_BG, fg=self.INPUT_FG, selectbackground=self.LIST_SEL)
        lb.pack(side="left", fill="both", expand=True)
        sb.configure(command=lb.yview)

        def refresh():
            lb.delete(0, "end")
            kinds = {"path": tr("程序路径"), "process": tr("程序名"), "title": tr("标题关键词")}
            for r in self.cfg.get("learned", []):
                lb.insert("end", "[%s] %s    (%s)" % (
                    kinds.get(r.get("kind"), "?"), r.get("value", "")[:60],
                    r.get("label", "")[:22]))
            if not self.cfg.get("learned"):
                lb.insert("end", tr("（暂无规则，点主界面的「这一刻算学习」添加）"))

        def delete_sel():
            sel = lb.curselection()
            if not sel:
                return
            learned = self.cfg.get("learned", [])
            if sel[0] < len(learned):
                learned.pop(sel[0])
                save_config(self.cfg)
                self._refresh_rules()
                refresh()

        brow = tk.Frame(dlg, bg=self.BG)
        brow.pack(fill="x", padx=14, pady=(0, 12))
        tk.Button(brow, text=tr("删除选中"), font=("Microsoft YaHei", 9), width=11,
                  command=delete_sel).pack(side="left")
        tk.Button(brow, text=tr("关闭"), font=("Microsoft YaHei", 9), width=8,
                  command=dlg.destroy).pack(side="right")
        refresh()

    # ---------------- 我的数据 ----------------
    def _save_session(self, total):
        """退出时把本次会话写入 sessions.json；极短的自检会话不入库。"""
        if total < 15:
            return
        try:
            end = datetime.datetime.now()
            start = getattr(self, "session_start_wall", None) or end
            rec = {
                "id": new_session_id(),
                "date": start.strftime("%Y-%m-%d"),
                "start": start.strftime("%H:%M"),
                "end": end.strftime("%H:%M"),
                "study_sec": round(self.study_total, 1),
                "watch_sec": round(total, 1),
                "distract_sec": round(self.stat_distracted_sec, 1),
                "popups": self.stat_popups,
                "silent": self.stat_silent,
                "tomatoes": self.stat_tomatoes,
                "note": "",
                "source": "auto",
                "tag": self.current_tag,
            }
            rows = load_sessions()
            rows.append(rec)
            save_sessions(rows)
        except Exception:
            append_file(ERROR_LOG, "\n[%s] save session error\n%s" % (
                datetime.datetime.now(), traceback.format_exc()))

    # ---------------- 内置使用说明窗口 ----------------
    def _manual_tags(self, txt):
        """说明正文的 Text 样式，颜色全部取当前主题。"""
        try:
            txt.tag_configure("h2", font=("Microsoft YaHei", 13, "bold"),
                              foreground=self.INK, spacing1=18, spacing3=8)
            txt.tag_configure("h3", font=("Microsoft YaHei", 11, "bold"),
                              foreground=self.INK, spacing1=12, spacing3=4)
            txt.tag_configure("h4", font=("Microsoft YaHei", 10, "bold"),
                              foreground=self.INK, spacing1=10, spacing3=2)
            txt.tag_configure("body", font=("Microsoft YaHei", 10),
                              foreground=self.INK, spacing3=6,
                              lmargin1=4, lmargin2=4)
            txt.tag_configure("li", font=("Microsoft YaHei", 10),
                              foreground=self.INK, spacing3=3,
                              lmargin1=22, lmargin2=38)
            txt.tag_configure("row", font=("Microsoft YaHei", 9),
                              foreground=self.GRAY, spacing3=3,
                              lmargin1=26, lmargin2=42)
            txt.tag_configure("bold", font=("Microsoft YaHei", 10, "bold"),
                              foreground=self.INK)
            txt.tag_raise("bold")      # 行内加粗要压过正文的字体设置
        except Exception:
            pass

    def _manual_retag(self):
        """切主题后重配说明窗口的配色与标签。"""
        txt = getattr(self, "_manual_txt", None)
        if txt is None:
            return
        try:
            if not txt.winfo_exists():
                return
            txt.configure(bg=self.CARD, fg=self.INK,
                          selectbackground=self.LIST_SEL)
            self._manual_tags(txt)
        except Exception:
            pass

    def _open_manual_browser(self, parent=None):
        """浏览器完整版：带图示、表格排版与打印样式。"""
        p = ensure_manual_file()
        if not p:
            messagebox.showinfo(tr("使用说明"), tr("内置说明书不可用。"),
                                parent=parent or self.root)
            return
        try:
            from pathlib import Path
            uri = Path(p).as_uri()
        except Exception:
            uri = "file:///" + p.replace("\\", "/")
        try:
            webbrowser.open(uri)
            self.trace(tr("已用浏览器打开完整版说明书"))
        except Exception as e:
            messagebox.showinfo(tr("使用说明"), tr("打开浏览器失败：%s") % e,
                                parent=parent or self.root)

    def open_manual(self):
        """软件内使用说明：左目录 + 右正文，跟随主题。"""
        win = getattr(self, "_manual_win", None)
        if win is not None:
            try:
                if win.winfo_exists():
                    win.deiconify()
                    win.lift()
                    win.focus_set()
                    return
            except Exception:
                pass
        blocks = parse_manual()
        win = tk.Toplevel(self.root)
        self._manual_win = win
        win.title(manual_title())
        win.configure(bg=self.BG)
        win.geometry("1020x720")
        win.minsize(720, 440)
        try:
            if self.badge_img:
                win.iconphoto(True, self.badge_img)
        except Exception:
            pass
        f_small = ("Microsoft YaHei", 9)
        chapters = [b for b in blocks if b["kind"] == "h2"]

        top = tk.Frame(win, bg=self.BG)
        top.pack(fill="x", padx=16, pady=(12, 8))
        tk.Label(top, text=tr("使用说明"), font=("Microsoft YaHei", 15, "bold"),
                 bg=self.BG, fg=self.INK).pack(side="left")
        tk.Label(top, text=tr("%d 章 · 点左侧章节跳转") % len(chapters),
                 font=f_small, bg=self.BG, fg=self.GRAY).pack(side="left", padx=(10, 0))
        _b = tk.Button(top, text=tr("浏览器完整版"), font=f_small, width=13,
                       bg=self.NEUTRAL, fg=self.NEUTRAL_FG, relief="flat",
                       activebackground=self.NEUTRAL_HOVER, cursor="hand2",
                       command=lambda: self._open_manual_browser(win))
        _b.pack(side="right")
        self._hover(_b, "neutral")
        _c = tk.Button(top, text=tr("关闭"), font=f_small, width=6, bg=self.NEUTRAL,
                       fg=self.NEUTRAL_FG, relief="flat",
                       activebackground=self.NEUTRAL_HOVER, cursor="hand2",
                       command=win.destroy)
        _c.pack(side="right", padx=(0, 8))
        self._hover(_c, "neutral")
        self._fit_text_widths(win)      # "Full guide in browser" 比「浏览器完整版」长

        body = tk.Frame(win, bg=self.BG)
        body.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        side = tk.Frame(body, bg=self.CARD, highlightbackground=self.BORDER,
                        highlightthickness=1)
        side.pack(side="left", fill="y")
        lb = tk.Listbox(side, width=20, font=("Microsoft YaHei", 10),
                        bg=self.CARD, fg=self.INK, relief="flat", bd=0,
                        highlightthickness=0, activestyle="none",
                        selectbackground=self.LIST_SEL, selectforeground="#ffffff",
                        exportselection=False)
        lsb = ttk.Scrollbar(side, orient="vertical", command=lb.yview)
        lb.configure(yscrollcommand=lsb.set)
        lsb.pack(side="right", fill="y")
        lb.pack(side="left", fill="both", expand=True, pady=6)

        wrap = tk.Frame(body, bg=self.CARD, highlightbackground=self.BORDER,
                        highlightthickness=1)
        wrap.pack(side="left", fill="both", expand=True, padx=(10, 0))
        txt = tk.Text(wrap, wrap="word", bg=self.CARD, fg=self.INK,
                      relief="flat", bd=0, highlightthickness=0,
                      font=("Microsoft YaHei", 10), padx=16, pady=12,
                      cursor="arrow", spacing1=1, spacing3=1)
        tsb = ttk.Scrollbar(wrap, orient="vertical", command=txt.yview)
        txt.configure(yscrollcommand=tsb.set)
        tsb.pack(side="right", fill="y")
        txt.pack(side="left", fill="both", expand=True)
        self._manual_txt = txt
        self._manual_tags(txt)

        marks = []
        for b in blocks:
            kind = b["kind"]
            if kind == "h2":
                mk = "msec%d" % len(marks)
                txt.mark_set(mk, "end-1c")
                txt.mark_gravity(mk, "left")
                marks.append(mk)
                num = b.get("num") or ""
                head = ("%s  %s" % (num, b["title"])) if num else b["title"]
                txt.insert("end", head + "\n", ("h2",))
            elif kind == "h3":
                for t, _ in b["runs"]:
                    txt.insert("end", t, ("h3",))
                txt.insert("end", "\n", ("h3",))
            elif kind == "h4":
                for t, _ in b["runs"]:
                    txt.insert("end", t, ("h4",))
                txt.insert("end", "\n", ("h4",))
            elif kind == "li":
                txt.insert("end", "· ", ("li",))
                for t, bold in b["runs"]:
                    txt.insert("end", t, ("li", "bold") if bold else ("li",))
                txt.insert("end", "\n", ("li",))
            else:
                tag = "row" if kind == "row" else "body"
                for t, bold in b["runs"]:
                    txt.insert("end", t, (tag, "bold") if bold else (tag,))
                txt.insert("end", "\n", (tag,))
        txt.configure(state="disabled")

        for b in chapters:
            num = b.get("num") or ""
            lb.insert("end", ("%s  %s" % (num, b["title"])) if num else b["title"])

        def goto(i):
            if not marks:
                return
            i = max(0, min(i, len(marks) - 1))
            try:
                txt.yview(marks[i])
                txt.see(marks[i])
            except Exception:
                pass

        def on_pick(_e=None):
            sel = lb.curselection()
            if sel:
                goto(sel[0])

        lb.bind("<<ListboxSelect>>", on_pick)
        if chapters:
            lb.selection_set(0)
            goto(0)

    def open_stats(self):
        """打开「我的数据」窗口（单实例，重复点击只置顶）。"""
        win = getattr(self, "_stats_win", None)
        if win is not None:
            try:
                if win.winfo_exists():
                    win.lift()
                    win.focus_set()
                    return
            except Exception:
                pass
        win = tk.Toplevel(self.root)
        self._stats_win = win
        self._dlg_open = False      # 旧窗口的编辑框可能已随窗口销毁，锁必须复位
        self._dlg = None
        win.title(tr("我的数据 · 专注记录"))
        win.configure(bg=self.BG)
        win.minsize(910, 580)
        try:
            if self.badge_img:
                win.iconphoto(True, self.badge_img)
        except Exception:
            pass
        f_body = ("Microsoft YaHei", 10)
        f_small = ("Microsoft YaHei", 9)
        f_big = ("Microsoft YaHei", 15, "bold")

        toolbar = tk.Frame(win, bg=self.BG)
        toolbar.pack(fill="x", padx=16, pady=(12, 0))
        tk.Label(toolbar, text=tr("统计范围"), font=("Microsoft YaHei", 9, "bold"),
                 bg=self.BG, fg=self.INK).pack(side="left", padx=(0, 8))
        saved = self.cfg.get("stats_period", "week")
        if saved not in ("week", "month", "all"):
            saved = "week"
        self._stats_period_var = tk.StringVar(value=saved)
        for txt, val in ((tr("本周"), "week"), (tr("本月"), "month"), (tr("全部"), "all")):
            tk.Radiobutton(toolbar, text=txt, variable=self._stats_period_var,
                           value=val, indicatoron=0, width=6,
                           font=("Microsoft YaHei", 9), bg=self.NEUTRAL,
                           fg=self.NEUTRAL_FG,
                           activebackground=self.NEUTRAL_HOVER,
                           selectcolor=self.CORAL, relief="flat", bd=0,
                           cursor="hand2",
                           command=self._stats_on_period_change
                           ).pack(side="left", padx=(0, 6))
        tk.Label(toolbar, text=tr("标签"), font=("Microsoft YaHei", 9, "bold"),
                 bg=self.BG, fg=self.INK).pack(side="left", padx=(14, 6))
        self._stats_tag_var = tk.StringVar(value=tr("全部"))
        self._stats_tag_cb = ttk.Combobox(
            toolbar, textvariable=self._stats_tag_var,
            values=[tr("全部")] + list(self.cfg["tags"]), width=10,
            state="readonly", font=("Microsoft YaHei", 9))
        self._stats_tag_cb.pack(side="left")
        self._stats_tag_cb.bind("<<ComboboxSelected>>",
                                lambda e: self._stats_refresh())
        self._stats_range_lbl = tk.Label(toolbar, text="", font=f_small,
                                         bg=self.BG, fg=self.GRAY)
        self._stats_range_lbl.pack(side="right")

        sumf = tk.Frame(win, bg=self.BG)
        sumf.pack(fill="x", padx=16, pady=(14, 8))
        self._stat_cards = {}
        self._stat_card_labels = {}
        for key, label in (("today", tr("今日专注")), ("total", tr("累计专注")),
                           ("days", tr("专注天数")), ("tomato", tr("完成番茄")),
                           ("distract", tr("累计分心"))):
            card = tk.Frame(sumf, bg=self.CARD,
                            highlightbackground=self.BORDER, highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=(0, 8))
            cap = tk.Label(card, text=label, font=f_small, bg=self.CARD,
                           fg=self.GRAY)
            cap.pack(anchor="w", padx=12, pady=(9, 0))
            v = tk.Label(card, text="—", font=f_big, bg=self.CARD,
                         fg=self.CORAL)
            v.pack(anchor="w", padx=12, pady=(0, 9))
            self._stat_cards[key] = v
            self._stat_card_labels[key] = cap

        chartf = tk.LabelFrame(win, text=tr(" 本周专注 "),
                               font=("Microsoft YaHei", 10, "bold"),
                               bg=self.BG, fg=self.INK, padx=8, pady=4)
        self._chart_frame = chartf
        chartf.pack(fill="x", padx=16, pady=(0, 8))
        self.week_chart = tk.Canvas(chartf, height=132, bg=self.CARD,
                                    highlightthickness=0, bd=0)
        self.week_chart.pack(fill="x")
        self.week_chart.bind("<Configure>", lambda e: self._draw_chart())

        tablef = tk.Frame(win, bg=self.BG)
        tablef.pack(fill="both", expand=True, padx=16, pady=(0, 6))
        cols = ("date", "span", "tag", "study", "watch", "distract",
                "tomato", "note", "source")
        heads = (tr("日期"), tr("时段"), tr("标签"), tr("专注"), tr("守护"), tr("分心"),
                 tr("番茄"), tr("备注"), tr("来源"))
        # 宽度按英文表头留足，且设 minwidth：窗口变窄时不再把表头挤成省略号
        widths = (100, 106, 84, 82, 84, 88, 78, 168, 62)
        self.tree = ttk.Treeview(tablef, columns=cols, show="headings",
                                 selectmode="browse", height=6)
        for c, h, w in zip(cols, heads, widths):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, minwidth=w, stretch=(c == "note"),
                             anchor="w" if c in ("note", "tag") else "center")
        sb = ttk.Scrollbar(tablef, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self._setup_styles()
        self.tree.bind("<Double-1>", lambda e: self._stats_edit())

        brow = tk.Frame(win, bg=self.BG)
        brow.pack(fill="x", padx=16, pady=(2, 10))
        b = tk.Button(brow, text=tr("＋ 新增记录"), font=f_body, bg=self.GREEN,
                      fg=self.ON_PRIMARY, relief="flat", cursor="hand2",
                      command=self._stats_add)
        b.pack(side="left")
        self._hover(b, "success")
        for txt, cmd in ((tr("编辑选中"), self._stats_edit),
                         (tr("删除选中"), self._stats_delete),
                         (tr("导出 CSV"), self._stats_export),
                         (tr("刷新"), self._stats_refresh)):
            b = tk.Button(brow, text=txt, font=f_small, bg=self.NEUTRAL,
                          fg=self.NEUTRAL_FG, relief="flat", cursor="hand2",
                          command=cmd)
            b.pack(side="left", padx=6)
            self._hover(b, "neutral")
        b = tk.Button(brow, text=tr("关闭"), font=f_small, bg=self.NEUTRAL,
                      fg=self.NEUTRAL_FG, relief="flat", cursor="hand2",
                      command=win.destroy)
        b.pack(side="right")
        self._hover(b, "neutral")
        self._stats_hint = tk.Label(
            win, text=tr("记录保存在 sessions.json"), font=("Microsoft YaHei", 8),
            bg=self.BG, fg=self.GRAY)
        self._stats_hint.pack(fill="x", padx=18, pady=(0, 6))
        win.protocol("WM_DELETE_WINDOW", win.destroy)
        self._fit_text_widths(win)       # 「本周/本月」这类按钮英文更长，先补宽
        self._stats_refresh()
        # 尺寸按内容实测决定：外文更长的文案不会把底部按钮挤出窗口
        try:
            win.update_idletasks()
            sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
            need_w = max(980, win.winfo_reqwidth() + 10)
            need_h = max(680, win.winfo_reqheight() + 10)
            w = min(need_w, sw - 80)
            h = min(need_h, sh - 110)
            win.geometry("%dx%d+%d+%d" % (w, h, (sw - w) // 2, max(0, (sh - h) // 2 - 30)))
        except Exception:
            win.geometry("980x680")

    def _stats_refresh(self):
        rows = load_sessions()
        rows.sort(key=lambda r: (r["date"], r["start"]), reverse=True)
        self._stats_rows = rows
        mode = self._stats_mode()
        p0, p1, bins, range_text, chart_title = self._stats_bins(
            mode, rows, datetime.date.today())
        self._stats_bins_cache = bins
        tag_filter = ""
        var = getattr(self, "_stats_tag_var", None)
        if var is not None:
            try:
                tag_filter = var.get()
            except Exception:
                pass
        # 取「全部」的当前语言写法做哨兵：切换语言会重建窗口，值不会跨语言残留
        if tag_filter == tr("全部"):
            tag_filter = ""
        self._stats_tag_filter = tag_filter

        def tag_ok(r):
            return (not tag_filter) or (r.get("tag", "") == tag_filter)

        by_date_tag = {}
        for r in rows:
            if tag_ok(r) and valid_date(r["date"]):
                d = r["date"]
                by_date_tag.setdefault(d, {})
                tg = r.get("tag", "") or ""
                by_date_tag[d][tg] = by_date_tag[d].get(tg, 0.0) + r["study_sec"]
        self._stats_by_date_tag = by_date_tag
        self._stats_by_date = {d: sum(vv.values())
                               for d, vv in by_date_tag.items()}
        try:
            self._chart_frame.configure(text=chart_title)
        except Exception:
            pass
        try:
            self._stats_range_lbl.configure(text=range_text)
        except Exception:
            pass

        def in_range(r):
            if p0 is None:
                return True
            d = parse_iso_date(r["date"])
            return d is not None and p0 <= d <= p1

        t = self.tree
        t.delete(*t.get_children())
        last_date = None
        for i, r in enumerate(rows):
            if not in_range(r) or not tag_ok(r):
                continue
            shown_date = r["date"] if r["date"] != last_date else ""
            last_date = r["date"]
            span = span_text(r["start"], r["end"])
            src = tr("手动") if r["source"] == "manual" else tr("自动")
            tag = "manual" if r["source"] == "manual" else ("odd" if i % 2 else "")
            t.insert("", "end", iid=str(i), values=(
                shown_date, span, r.get("tag", ""), fmt_hm(r["study_sec"]),
                fmt_hm(r["watch_sec"]), fmt_hm(r["distract_sec"]),
                str(r["tomatoes"]), r["note"], src),
                tags=(tag,) if tag else ())
        self._stats_summary(rows, p0, p1, mode, tag_filter)
        self._draw_chart()

    _CARD_KEYS = ("today", "total", "days", "tomato", "distract")
    # 只存中文原件：类属性在模块导入时求值，那时还没读配置，直接 tr() 会永远拿到中文
    _CARD_LABELS = {
        "week":  ("今日专注", "本周专注", "本周天数", "本周番茄", "本周分心"),
        "month": ("今日专注", "本月专注", "本月天数", "本月番茄", "本月分心"),
        "all":   ("今日专注", "累计专注", "专注天数", "完成番茄", "累计分心"),
    }

    def _stats_mode(self):
        """当前汇总范围；窗口未打开时回退到 config 里的持久化值。"""
        var = getattr(self, "_stats_period_var", None)
        mode = (var.get() if var is not None
                else self.cfg.get("stats_period", "week"))
        return mode if mode in ("week", "month", "all") else "week"

    @staticmethod
    def _month_end(y, m):
        return (datetime.date(y, 12, 31) if m == 12
                else datetime.date(y, m + 1, 1) - datetime.timedelta(days=1))

    def _stats_bins(self, mode, rows, today):
        """返回 (p0, p1, bins, range_text, chart_title)。

        bins = [(label, d0, d1)]，d0/d1 是闭区间 datetime.date；
        p0/p1 为表格筛选边界，None 表示不过滤（「全部」档）。
        """
        valid_dates = [d for d in (parse_iso_date(r["date"]) for r in rows) if d]
        if mode == "week":
            start = today - datetime.timedelta(days=today.weekday())  # 周一
            bins = []
            for i in range(7):
                d = start + datetime.timedelta(days=i)
                bins.append((tr("%s 周%s") % (d.strftime("%m/%d"), weekday_label(i)),
                             d, d))
            p0 = start
            p1 = start + datetime.timedelta(days=6)
            range_text = tr("本周 %s - %s") % (p0.strftime("%m/%d"),
                                          p1.strftime("%m/%d"))
            chart_title = tr(" 本周专注（周一 - 周日） ")
        elif mode == "month":
            start = today.replace(day=1)
            end = self._month_end(today.year, today.month)
            bins = []
            for i in range((end - start).days + 1):
                d = start + datetime.timedelta(days=i)
                bins.append((d.strftime("%m/%d"), d, d))
            p0, p1 = start, end
            range_text = tr("%d 年 %d 月") % (today.year, today.month)
            chart_title = tr(" 本月每日专注 ")
        else:
            # 全部：按月聚合，最多展示最近 12 个月；表格仍显示全部记录
            anchor = min(valid_dates) if valid_dates else today
            months = []
            y, m = anchor.year, anchor.month
            for _ in range(240):          # 上限保护，脏数据不会造成死循环
                months.append((y, m))
                if (y, m) >= (today.year, today.month):
                    break
                m += 1
                if m > 12:
                    m, y = 1, y + 1
            months = months[-12:]
            bins = []
            for (y, m) in months:
                d0 = datetime.date(y, m, 1)
                bins.append(("%d/%02d" % (y, m), d0, self._month_end(y, m)))
            p0, p1 = None, None
            range_text = tr("全部记录")
            chart_title = tr(" 每月专注（近 12 个月） ")
        return p0, p1, bins, range_text, chart_title

    def _stats_on_period_change(self):
        """切换档位：持久化到 config.json，并刷新汇总 / 图表 / 表格。"""
        mode = self._stats_mode()
        self.cfg["stats_period"] = mode
        try:
            save_config(self.cfg)
        except Exception:
            pass
        self._stats_refresh()

    def _stats_summary(self, rows, p0, p1, mode, tag_filter=""):
        today_str = datetime.date.today().strftime("%Y-%m-%d")

        def in_range(r):
            if p0 is None:
                return True
            d = parse_iso_date(r["date"])
            return d is not None and p0 <= d <= p1

        def tag_ok(r):
            return (not tag_filter) or (r.get("tag", "") == tag_filter)

        sub = [r for r in rows if in_range(r) and tag_ok(r)]
        today_sec = sum(r["study_sec"] for r in rows
                        if r["date"] == today_str and tag_ok(r))
        total_sec = sum(r["study_sec"] for r in sub)
        days = len({r["date"] for r in sub if valid_date(r["date"])})
        tomatoes = sum(r["tomatoes"] for r in sub)
        distract = sum(r["distract_sec"] for r in sub)
        if is_en():
            days_txt = ("%d day" if days == 1 else "%d days") % days
        else:
            days_txt = tr("%d 天") % days
        vals = {
            "today": fmt_hm(today_sec), "total": fmt_hm(total_sec),
            "days": days_txt, "tomato": tr("%d 个") % tomatoes,
            "distract": fmt_hm(distract),
        }
        labels = [tr(x) for x in self._CARD_LABELS.get(
            mode, self._CARD_LABELS["all"])]
        for key, lab in zip(self._CARD_KEYS, labels):
            self._stat_cards[key].configure(text=vals[key])
            cap = getattr(self, "_stat_card_labels", {}).get(key)
            if cap is not None:
                cap.configure(text=lab)
        cnt = len(sub)
        tail = "" if cnt else tr("（完成一次专注后自动生成，或点「＋ 新增记录」手动补录）")
        extra = "" if p0 is None else tr(" · 当前范围 %d 条") % cnt
        tagtxt = (tr(" · 标签「%s」") % tag_filter) if tag_filter else ""
        if is_en():
            # 英文单个记录要用单数，直译会变成 "1 records"
            head = ("%d record" if len(rows) == 1 else "%d records") % len(rows)
            if p0 is not None:
                head += " · %d in range" % cnt
            if tag_filter:
                head += ' · tag "%s"' % tag_filter
            text = head + tr(" · 双击一行可编辑 · sessions.json") + tail
        else:
            text = tr("共 %d 条记录%s%s · 双击一行可编辑 · sessions.json%s") % (
                len(rows), extra, tagtxt, tail)
        self._stats_hint.configure(text=text)

    def _draw_chart(self):
        """按当前分箱画「按标签堆叠」柱状图，顶部带图例。"""
        c = getattr(self, "week_chart", None)
        if c is None:
            return
        try:
            if not c.winfo_exists():
                return
        except Exception:
            return
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height() or 132
        bins = getattr(self, "_stats_bins_cache", [])
        if not bins:
            bins = self._stats_bins("week", [], datetime.date.today())[2]
        if w < 60:
            return
        by_tag = getattr(self, "_stats_by_date_tag", None)
        if by_tag is None:
            by_tag = {d: {"": v} for d, v in
                      getattr(self, "_stats_by_date", {}).items()}
        palette = self.theme["tag_palette"]
        freq = {}
        for dd in by_tag.values():
            for tg, v in dd.items():
                freq[tg] = freq.get(tg, 0.0) + v
        tags = sorted(freq, key=lambda x: -freq[x])
        color = {tg: palette[i % len(palette)] for i, tg in enumerate(tags)}
        pad_l, pad_r, pad_t, pad_b = 16, 16, 30, 22
        base = h - pad_b
        lx = pad_l
        for tg in tags[:6]:
            label = tg or tr("未分类")
            c.create_rectangle(lx, 6, lx + 10, 15, fill=color[tg], outline="")
            c.create_text(lx + 14, 10, text=label, anchor="w",
                          font=("Microsoft YaHei", 8), fill=self.GRAY)
            lx += 16 + len(label) * 9 + 12
        vals, stacks = [], []
        for _lab, d0, d1 in bins:
            acc = {}
            cur = d0
            while cur <= d1:
                for tg, v in by_tag.get(cur.strftime("%Y-%m-%d"), {}).items():
                    acc[tg] = acc.get(tg, 0.0) + v
                cur += datetime.timedelta(days=1)
            stacks.append([(tg, v / 60.0) for tg, v in acc.items() if v > 0])
            vals.append(sum(acc.values()) / 60.0)
        mx = max(vals) or 1.0
        n = len(bins)
        bw = (w - pad_l - pad_r) / float(n)
        step = 1
        while bw * step < 34 and step < n:
            step += 1
        today = datetime.date.today()
        for i, ((lab, d0, d1), v, stk) in enumerate(zip(bins, vals, stacks)):
            x0 = pad_l + i * bw + bw * 0.18
            x1 = pad_l + (i + 1) * bw - bw * 0.18
            y = base
            for tg, mv in sorted(stk, key=lambda x: x[0]):
                hh = (mv / mx) * (base - pad_t)
                c.create_rectangle(x0, y - hh, x1, y, fill=color[tg], outline="")
                y -= hh
            if d0 <= today <= d1:
                c.create_rectangle(x0, y, x1, base, outline=self.CORAL, width=1)
            if v > 0 and bw >= 26:
                c.create_text((x0 + x1) / 2, y - 9, text="%dm" % int(v),
                              font=("Microsoft YaHei", 8), fill=self.GRAY)
            if i % step == 0 or i == n - 1:
                c.create_text((x0 + x1) / 2, base + 10, text=lab,
                              font=("Microsoft YaHei", 8), fill=self.GRAY)
        c.create_line(pad_l, base, w - pad_r, base, fill=self.BORDER)

    def _stats_selected(self):
        sel = self.tree.selection()
        if not sel:
            return None
        try:
            return int(sel[0])
        except (ValueError, TypeError):
            return None

    def _stats_apply(self, edit_id, new_rec):
        """新增 / 编辑落盘并刷新；edit_id 为 None 表示新增。"""
        rows = load_sessions()
        if edit_id and any(r.get("id") == edit_id for r in rows):
            rows = [new_rec if r.get("id") == edit_id else r for r in rows]
        else:
            rows.append(new_rec)
        save_sessions(rows)
        self._stats_refresh()

    def _stats_add(self):
        self._session_dialog(None, tr("新增记录"))

    def _stats_edit(self):
        i = self._stats_selected()
        if i is None or not (0 <= i < len(self._stats_rows)):
            messagebox.showinfo(tr("我的数据"), tr("请先选中一条记录"), parent=self._stats_win)
            return
        self._session_dialog(self._stats_rows[i], tr("编辑记录"))

    def _stats_delete(self):
        i = self._stats_selected()
        if i is None or not (0 <= i < len(self._stats_rows)):
            messagebox.showinfo(tr("我的数据"), tr("请先选中一条记录"), parent=self._stats_win)
            return
        r = self._stats_rows[i]
        if not messagebox.askyesno(
                tr("删除记录"), tr("确定删除 %s %s 这条记录吗？\n删除后无法恢复。")
                % (r["date"], r["start"]), parent=self._stats_win):
            return
        rows = load_sessions()
        rows = [x for x in rows if x.get("id") != r["id"]]
        save_sessions(rows)
        self._stats_refresh()

    def _stats_export(self):
        rows = load_sessions()
        name = tr("我的数据_%s.csv") % datetime.datetime.now().strftime("%Y%m%d")
        path = os.path.join(APP_DIR, name)
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow([tr("日期"), tr("开始"), tr("结束"), tr("专注(秒)"), tr("守护(秒)"),
                            tr("分心(秒)"), tr("弹窗"), tr("及时回归"), tr("番茄"), tr("标签"),
                            tr("备注"), tr("来源")])
                for r in rows:
                    w.writerow([csv_safe(x) for x in (
                        r["date"], r["start"], span_text(r["start"], r["end"]),
                        r["study_sec"],
                        r["watch_sec"], r["distract_sec"], r["popups"],
                        r["silent"], r["tomatoes"], r.get("tag", ""), r["note"],
                        tr("手动") if r["source"] == "manual" else tr("自动"))])
            self.trace(tr("导出记录 -> %s") % name)
            messagebox.showinfo(tr("导出完成"),
                                tr("已导出 %d 条记录到：\n%s") % (len(rows), path),
                                parent=self._stats_win)
        except OSError:
            messagebox.showerror(tr("导出失败"), tr("无法写入 CSV"), parent=self._stats_win)

    def _session_dialog(self, rec, title):
        """非阻塞编辑对话框：不 wait_window / 不 grab 主循环，守护与计时照常跑。"""
        # 上一轮对话框可能随「我的数据」窗口一起被销毁，此时布尔锁不会自己复位，
        # 继续用它挡新对话框就会表现为「点了没反应」。以窗口是否真实存在为准。
        old = getattr(self, "_dlg", None)
        if old is not None:
            try:
                if old.winfo_exists():
                    old.lift()
                    old.focus_set()
                    return
            except Exception:
                pass
        self._dlg_open = False
        dlg = tk.Toplevel(self._stats_win)
        self._dlg = dlg
        dlg.title(title)
        dlg.configure(bg=self.BG)
        dlg.resizable(False, False)
        try:
            dlg.transient(self._stats_win)
        except Exception:
            pass
        f = ("Microsoft YaHei", 10)
        fs = ("Microsoft YaHei", 9)
        now = datetime.datetime.now()
        defaults = {
            "date": now.strftime("%Y-%m-%d"),
            "start": now.strftime("%H:%M"), "end": now.strftime("%H:%M"),
            "study_min": "25", "watch_min": "25", "distract_min": "0",
            "tomatoes": "0", "note": "",
        }
        if rec:
            defaults.update({
                "date": rec["date"], "start": rec["start"], "end": rec["end"],
                "study_min": "%.1f" % (rec["study_sec"] / 60.0),
                "watch_min": "%.1f" % (rec["watch_sec"] / 60.0),
                "distract_min": "%.1f" % (rec["distract_sec"] / 60.0),
                "tomatoes": str(rec["tomatoes"]), "note": rec["note"],
            })
        v = {k: tk.StringVar(value=x) for k, x in defaults.items()}
        fields = [
            (tr("日期 (YYYY-MM-DD)"), "date"), (tr("开始 (HH:MM)"), "start"),
            (tr("结束 (HH:MM)"), "end"), (tr("专注时长（分钟）"), "study_min"),
            (tr("守护时长（分钟）"), "watch_min"), (tr("分心时长（分钟）"), "distract_min"),
            (tr("完成番茄（个）"), "tomatoes"), (tr("备注"), "note"),
        ]
        for i, (label, key) in enumerate(fields):
            line = tk.Frame(dlg, bg=self.BG)
            line.pack(fill="x", padx=18, pady=(8 if i == 0 else 3))
            tk.Label(line, text=label, font=fs, bg=self.BG, fg=self.INK,
                     width=17, anchor="w").pack(side="left")
            tk.Entry(line, textvariable=v[key], font=f, width=30,
                     relief="solid", bd=1, bg=self.INPUT_BG,
                     fg=self.INPUT_FG, insertbackground=self.INK
                     ).pack(side="left", fill="x", expand=True)
        tagline = tk.Frame(dlg, bg=self.BG)
        tagline.pack(fill="x", padx=18, pady=3)
        tk.Label(tagline, text=tr("标签"), font=fs, bg=self.BG, fg=self.INK,
                 width=17, anchor="w").pack(side="left")
        self._dlg_tag_var = tk.StringVar(
            value=(rec.get("tag", "") if rec else self.current_tag))
        cb = ttk.Combobox(tagline, textvariable=self._dlg_tag_var,
                          values=list(self.cfg["tags"]), font=f, width=27)
        cb.pack(side="left", fill="x", expand=True)

        def finish():
            self._dlg_open = False
            if getattr(self, "_dlg", None) is dlg:
                self._dlg = None
            try:
                dlg.destroy()
            except Exception:
                pass

        def confirm():
            vals = {k: var.get() for k, var in v.items()}
            tag = self._dlg_tag_var.get().strip()[:16]
            vals["tag"] = tag
            if tag and tag not in self.cfg["tags"]:
                self.cfg["tags"].append(tag)
                save_config(self.cfg)
                self._render_tag_chips()
                self._sync_tag_combo()
            new_rec, err = build_session_record(vals, rec)
            if err:
                messagebox.showerror(tr("格式错误"), err, parent=dlg)
                return
            self._stats_apply(rec["id"] if rec else None, new_rec)
            finish()

        brow = tk.Frame(dlg, bg=self.BG)
        brow.pack(fill="x", padx=18, pady=(12, 16))
        b = tk.Button(brow, text=tr("取消"), font=f, width=9, bg=self.NEUTRAL,
                      fg=self.NEUTRAL_FG, relief="flat", command=finish)
        b.pack(side="right", padx=6)
        self._hover(b, "neutral")
        b = tk.Button(brow, text=tr("保存"), font=("Microsoft YaHei", 10, "bold"),
                      width=10, bg=self.GREEN, fg=self.ON_PRIMARY,
                      relief="flat", command=confirm)
        b.pack(side="right")
        self._hover(b, "success")
        dlg.protocol("WM_DELETE_WINDOW", finish)
        self._fit_text_widths(dlg)      # 左侧标签列按英文长度统一放宽

        def on_destroy(event):
            # 父窗口被关掉时子对话框随之销毁，不会走 finish()，这里补上锁复位
            if event.widget is dlg:
                self._dlg_open = False
                if getattr(self, "_dlg", None) is dlg:
                    self._dlg = None

        dlg.bind("<Destroy>", on_destroy)
        try:
            dlg.geometry("+%d+%d" % (self._stats_win.winfo_rootx() + 200,
                                     self._stats_win.winfo_rooty() + 130))
        except Exception:
            pass

    def toggle_pause(self):
        """开始 / 暂停 / 继续：启动默认暂停，首次按下才真正开始计时与判定。"""
        if self.quick_until is not None:
            return
        self.paused = not self.paused
        now = time.monotonic()
        if self.paused:
            if self.streak_frozen is None:
                self.streak_frozen = ((now - self.study_since)
                                      if self.study_since is not None else 0.0)
            self.trace(tr("守护已暂停（计时冻结）"))
        else:
            if not self._started:
                self._started = True
                self.session_start_wall = datetime.datetime.now()
                self.trace(tr("开始专注，守护已启动"))
            else:
                self.trace(tr("守护已继续"))
            if self.streak_frozen is not None:
                self.study_since = ((now - self.streak_frozen)
                                    if self.streak_frozen > 0 else None)
                self.streak_frozen = None
            # 「开始专注后最小化」：让人真的离开界面去干活，命令行调试模式不生效
            if self.cfg.get("start_minimized") and not self.auto_stop:
                try:
                    self.root.after(220, self.root.iconify)
                except Exception:
                    pass
        try:
            self.lbl_state.configure(
                text=(tr("已暂停") if self.paused else tr("守护中")),
                fg=(self.GRAY if self.paused else self.GREEN))
            self.lbl_reason.configure(
                text=(tr("点「继续专注」恢复") if self.paused else ""))
        except Exception:
            pass
        self._sync_pause_button()
        self._draw_timer()

    def request_quit(self, silent=False):
        self._stopped = True
        # 关窗瞬间可能还有 70ms 防抖的横幅重绘在排队；先撤掉，避免销毁后回调报错
        try:
            if self._banner_job is not None:
                self.banner.after_cancel(self._banner_job)
                self._banner_job = None
        except Exception:
            pass
        if getattr(self, "quick_until", None) is not None:
            self.quick_until = None
            log_event("quick_pause_end", "", 0)
        if not silent:
            try:
                w, h = self.root.winfo_width(), self.root.winfo_height()
                if 560 <= w <= 1600 and 420 <= h <= 1400:
                    self.cfg["win_w"], self.cfg["win_h"] = w, h
                    save_config(self.cfg)
            except Exception:
                pass
        if self.popup is not None:
            self._close_popup()
        total = self.watch_elapsed       # 排除暂停时段，未开始过则为 0
        # 静默退出：不弹「本次专注报告」，只把数据落盘（日志 + sessions.json）
        log_event("session_end", "", total)
        self._save_session(total)
        self.trace(tr("退出，守护时长 %s，累计专注 %s，番茄 %d 个，已静默入库") % (
            fmt_dur(total), fmt_dur(self.study_total), self.stat_tomatoes))
        try:
            self.root.destroy()
        except Exception:
            pass



def _missing_en_keys():
    """扫描源码里所有 tr("...") 的 key，返回英文表缺的条目（无源码时返回 []）。

    只对源码运行有意义：打包成 EXE 后没有 .py，本条自动跳过，
    由开发机上的 --selftest 与 CI 负责守住覆盖率。
    """
    try:
        import ast
        import io as _io
        from i18n import EN
    except Exception:
        return []
    if FROZEN or not os.path.isfile(__file__) or not __file__.endswith(".py"):
        return []
    try:
        src = _io.open(__file__, encoding="utf-8").read()
        tree = ast.parse(src)
        keys = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "tr":
                for a in node.args:
                    if isinstance(a, ast.Constant) and isinstance(a.value, str):
                        keys.add(a.value)
        return sorted(k for k in keys if k not in EN)
    except Exception:
        return []


def run_selftest():
    """无界面自检：全部在临时目录里跑，绝不写用户数据。返回是否全部通过。"""
    global CONFIG_FILE, SESSION_FILE, LOG_FILE, APP_LOG, ERROR_LOG
    tmp = tempfile.mkdtemp(prefix="focusguard_selftest_")
    CONFIG_FILE = os.path.join(tmp, "config.json")
    SESSION_FILE = os.path.join(tmp, "sessions.json")
    LOG_FILE = os.path.join(tmp, "focus_log.csv")
    APP_LOG = os.path.join(tmp, "app.log")
    ERROR_LOG = os.path.join(tmp, "error.log")
    configure_logging(DEFAULT_CONFIG)

    passed, failed = 0, []

    def check(name, cond, extra=""):
        nonlocal passed
        if cond:
            passed += 1
            print("  ok   %s" % name)
        else:
            failed.append(name)
            print("  FAIL %s %s" % (name, extra))

    print("%s %s 自检（临时目录：%s）" % (APP_NAME, APP_VERSION, tmp))

    # 主题：四套齐全、token 一致、同主题色值唯一
    check("主题数量 >= 4", len(THEME_ORDER) >= 4, len(THEME_ORDER))
    base_keys = set(THEMES["warm"])
    for name in THEME_ORDER:
        t = THEMES[name]
        check("主题 %s token 完整" % name, set(t) == base_keys)
        seen, dup = {}, []
        for k, v in t.items():
            if isinstance(v, str) and v.startswith("#"):
                v = v.lower()
                if v in seen:
                    dup.append((v, seen[v], k))
                seen[v] = k
        check("主题 %s 色值唯一" % name, not dup, dup)

    # 配置：脏值清洗
    open(CONFIG_FILE, "w", encoding="utf-8").write(
        '{"threshold": "abc", "theme": "nope", "tags": ["论文", 3, "", "论文"], "poll": -5}')
    cfg = load_config()
    check("阈值脏值回退", cfg["threshold"] == DISTRACT_THRESHOLD, cfg["threshold"])
    check("主题脏值回退", cfg["theme"] == "warm", cfg["theme"])
    check("标签清洗去重", cfg["tags"] == ["论文"], cfg["tags"])
    check("轮询脏值回退", cfg["poll"] == POLL_INTERVAL, cfg["poll"])

    # 会话读写往返
    rec = {"id": "T1", "date": "2026-01-01", "start": "09:00", "end": "10:00",
           "study_sec": 3000.0, "watch_sec": 3600.0, "distract_sec": 60.0,
           "popups": 2, "silent": 1, "tomatoes": 1, "note": "", "source": "manual",
           "tag": "论文"}
    save_sessions([rec])
    rows = load_sessions()
    check("会话写入/读回", len(rows) == 1 and rows[0]["tag"] == "论文", len(rows))

    # 跨午夜显示
    check("跨午夜时段", span_text("23:50", "00:10") == "23:50-次日00:10",
          span_text("23:50", "00:10"))
    check("常规时段", span_text("09:00", "10:30") == "09:00-10:30")

    # CSV 公式注入
    check("CSV 注入转义", csv_safe("=cmd|calc").startswith("'"), csv_safe("=cmd|calc"))

    # 日志脱敏
    LOG_SETTINGS["process_only"] = True
    sample = "某份合同草稿.docx - WPS Office"
    check("标题脱敏", "标题已隐藏" in sanitize_detail(sample), sanitize_detail(sample))
    check("进程名保留", sanitize_detail("WINWORD.EXE") == "WINWORD.EXE")

    # 判定：假窗口信息
    fake = {"pid": 999999, "proc": "notepad.exe", "title": "记事本", "hwnd": 4242, "exe": ""}
    check("自身界面豁免", classify(dict(fake, pid=SELF_PID), cfg, {"enabled": False})[0] == "exempt")
    check("未知进程判分心", classify(fake, cfg, {"enabled": False})[0] == "distract")

    # 内置说明书
    blocks = parse_manual()
    check("说明书可解析", len(blocks) > 100, len(blocks))
    check("说明书章节数", sum(1 for b in blocks if b["kind"] == "h2") >= 14)

    # 中英文切换：英文表覆盖、切换后文案真的变了、切回来一致
    zh_blocks = len(blocks)
    try:
        set_lang("en")
        check("英文说明书章节数",
              sum(1 for b in parse_manual() if b["kind"] == "h2") >= 14,
              sum(1 for b in parse_manual() if b["kind"] == "h2"))
        check("英文标题可用", "Focus" in manual_title() or "Guide" in manual_title(),
              manual_title())
        check("英文文案生效", tr("开始专注") == "Start focus", tr("开始专注"))
        check("时长格式英文", fmt_dur(65) == "1 min 5 s", fmt_dur(65))
        check("阈值文案可格式化",
              tr("阈值 %d 秒 · 每 %d 秒检测") % (5, 2) == "Threshold 5s · checks every 2s",
              tr("阈值 %d 秒 · 每 %d 秒检测") % (5, 2))
        missing = _missing_en_keys()
        check("英文表覆盖全部文案", not missing, missing[:5])
        set_lang("zh")
        check("切回中文文案", tr("开始专注") == "开始专注", tr("开始专注"))
        check("切回中文时长", fmt_dur(65) == "1 分 5 秒", fmt_dur(65))
        check("中文说明书不受影响", len(parse_manual()) == zh_blocks,
              len(parse_manual()))
    except Exception as e:
        check("语言切换自检", False, repr(e))
        set_lang("zh")

    # 底部插画：六套主题的图都要在、且能被 PIL 解开（打包后最容易漏的就是这批）
    try:
        from PIL import Image as _Img
        missing, broken = [], []
        for _k in THEME_ORDER:
            _fn = BG_ART_FILES.get(_k)
            _p = os.path.join(BG_ART_DIR, _fn) if _fn else ""
            if not _p or not os.path.isfile(_p):
                missing.append(_k)
                continue
            try:
                with _Img.open(_p) as _im:
                    _im.verify()
            except Exception:
                broken.append(_k)
        check("六套主题插画齐全", not missing, missing)
        check("插画文件可解码", not broken, broken)
    except Exception as e:
        check("插画资源自检", False, repr(e))

    # 路径可写
    check("程序目录可写", _dir_writable(APP_DIR))

    shutil.rmtree(tmp, ignore_errors=True)
    print("\n结果：%d 项通过，%d 项失败" % (passed, len(failed)))
    for f in failed:
        print("  失败：%s" % f)
    return not failed


def main():
    # PyInstaller --windowed 下 sys.stdout/stderr 可能是 None，
    # 任何库内部的 print() 都会抛 AttributeError；给一个落盘的安全出口。
    if FROZEN:
        class _SafeWriter:
            def write(self, s):
                try:
                    append_file(ERROR_LOG, str(s))
                except Exception:
                    pass

            def flush(self):
                pass

        for _stream in ("stdout", "stderr"):
            if getattr(sys, _stream, None) is None:
                setattr(sys, _stream, _SafeWriter())

    if "--selftest" in sys.argv:
        # 无控制台（EXE / pythonw）时把结果写成 selftest.txt，否则直接打印
        import io as _io
        buf = _io.StringIO()
        old_out = sys.stdout
        sys.stdout = buf
        try:
            ok = run_selftest()
        finally:
            sys.stdout = old_out
        text = buf.getvalue()
        if FROZEN:
            try:
                with open(os.path.join(APP_DIR, "selftest.txt"), "w",
                          encoding="utf-8") as f:
                    f.write(text)
            except OSError:
                pass
        else:
            # 英文版 Windows / CI runner 的 stdout 可能是 cp1252 之类单字节编码，
            # 直接写中文会抛 UnicodeEncodeError 把退出码变成 1。逐级降级兜底。
            try:
                sys.stdout.write(text)
            except UnicodeEncodeError:
                try:
                    sys.stdout.buffer.write(text.encode("utf-8", "replace"))
                    sys.stdout.buffer.flush()
                except Exception:
                    pass
            except Exception:
                pass
        sys.exit(0 if ok else 1)

    # 日志轮转由 append_file / log_event 统一处理（超限归档，不再直接删除）
    configure_logging(load_config())

    def hook(exc_type, exc, tb):
        append_file(ERROR_LOG, "\n[%s] uncaught\n%s" % (
            datetime.datetime.now(), "".join(traceback.format_exception(exc_type, exc, tb))))
    sys.excepthook = hook

    try:                     # 单实例提示也要用用户的界面语言
        set_lang(load_config().get("lang", "zh"))
    except Exception:
        pass

    if not acquire_single_instance():
        try:
            r = tk.Tk()
            r.withdraw()
            messagebox.showwarning(tr(APP_NAME),
                                   tr("已经有一个%s在运行了。\n"
                                      "请查看任务栏或已打开的窗口。") % APP_NAME)
            r.destroy()
        except Exception:
            pass
        return

    auto_stop = 0
    if "--seconds" in sys.argv:
        try:
            auto_stop = int(sys.argv[sys.argv.index("--seconds") + 1])
        except (ValueError, IndexError):
            pass

    try:
        FocusGuard(auto_stop=auto_stop)
    except Exception:
        tb = traceback.format_exc()
        append_file(ERROR_LOG, "\n[%s] startup failure\n%s" % (datetime.datetime.now(), tb))
        try:
            r = tk.Tk()
            r.withdraw()
            messagebox.showerror(tr("%s启动失败") % APP_NAME, tb[-1200:])
            r.destroy()
        except Exception:
            pass


if __name__ == "__main__":
    main()
