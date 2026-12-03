# -*- coding: utf-8 -*-
"""生成 README / Release 用的界面截图（中文 + 英文各一套）。

只抓程序**自己的窗口**（PrintWindow），再按 DWM 可见边界裁掉窗口阴影、
四角做 8 px 圆角透明——图里不会出现桌面、任务栏或其他程序。

用法：
    python tools/shoot_screenshots.py [输出目录]

默认输出到 docs/screenshots/。数据全部写在临时目录，不读也不改真实记录。
"""
import ctypes
import json
import os
import sys
import tempfile
import time
from ctypes import wintypes

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import tkinter as tk
from datetime import date, timedelta

from PIL import Image, ImageDraw

import i18n
import focus_guard as fg
from _winshot import grab, root_hwnd

dwm = ctypes.windll.dwmapi
user32 = ctypes.windll.user32


# ---------------------------------------------------------------- 截图与裁剪
def crop_visible(path, hwnd):
    """按 DWM 可见边界裁掉窗口阴影（左右下各 7 px 左右）。"""
    r = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    e = wintypes.RECT()
    dwm.DwmGetWindowAttribute(wintypes.HWND(hwnd), ctypes.c_uint(9),
                              ctypes.byref(e), ctypes.sizeof(e))
    im = Image.open(path)
    W, H = im.size
    if e.right <= e.left or e.bottom <= e.top:
        return im
    # DWM 返回物理像素，PrintWindow 的图是逻辑像素，先推断缩放比
    scale = round((e.right - e.left) / max(1, W) * 4) / 4
    if scale < 1:
        scale = 1.0
    sl = (e.left - r.left * scale) / scale
    st = (e.top - r.top * scale) / scale
    sr = (r.right * scale - e.right) / scale
    # Toplevel 底部固定有约 13 px 是 PrintWindow 画不出来的纯黑（阴影 7 + 未绘制 6），
    # 多切 6 px，否则截图最下方会留一条黑带压住设置窗的底部按钮
    sb = (r.bottom * scale - e.bottom) / scale + 6
    box = (int(round(sl)), int(round(st)), W - int(round(sr)), H - int(round(sb)))
    box = (max(0, box[0]), max(0, box[1]), min(W, box[2]), min(H, box[3]))
    if box[2] - box[0] < 40 or box[3] - box[1] < 40:
        return im
    return im.crop(box)


def trim_black_edges(im, max_rows=8):
    """PrintWindow 偶尔在窗口下缘留几行没画出来的纯黑；从边上削掉。"""
    for _ in range(max_rows):
        W, H = im.size
        if H < 40 or W < 40:
            break
        px = im.convert("RGB").load()
        cut = False
        for y in (H - 1, 0):
            dark = 0
            for x in range(0, W, 2):
                r, g, b = px[x, y]
                if max(r, g, b) < 12:
                    dark += 1
            if dark >= (W // 2) * 0.95:
                if y == H - 1:
                    im = im.crop((0, 0, W, H - 1))
                else:
                    im = im.crop((0, 1, W, H))
                cut = True
                break
        if not cut:
            break
    return im


def round_corners(im, radius=8):
    """四角做圆角透明：PrintWindow 抓方图时圆角处是黑的。"""
    im = im.convert("RGBA")
    W, H = im.size
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, W - 1, H - 1), radius=radius, fill=255)
    im.putalpha(mask)
    return im


RDW_INVALIDATE = 0x0001
RDW_UPDATENOW = 0x0100
RDW_ALLCHILDREN = 0x0080


def force_redraw(hwnd):
    """Toplevel 静止时，PrintWindow 可能只画到一半，剩下是纯黑。
    先把整个窗口标记为脏并立刻重绘，再抓。"""
    try:
        user32.RedrawWindow(wintypes.HWND(hwnd), None, None,
                            RDW_INVALIDATE | RDW_UPDATENOW | RDW_ALLCHILDREN)
    except Exception:
        pass


def shoot(hwnd, out_path, radius=8):
    force_redraw(hwnd)
    time.sleep(0.08)
    raw = out_path + ".raw.png"
    ok, size = grab(hwnd, raw)
    if not ok:
        print("  ! PrintWindow 失败:", out_path)
    im = round_corners(trim_black_edges(crop_visible(raw, hwnd)), radius)
    im.save(out_path, optimize=True)
    try:
        os.remove(raw)
    except OSError:
        pass
    print("  %-22s %dx%d  %.0f KB" % (
        os.path.basename(out_path), im.size[0], im.size[1],
        os.path.getsize(out_path) / 1024))
    return im


# ---------------------------------------------------------------- 示例数据
def seed_sessions():
    """造几条看得过去的会话记录，数据窗和主窗才有内容。"""
    today = date.today()
    plan = [
        (0, "09:12", "10:38", 86 * 60, 92 * 60, 6 * 60, 0, 3, "论文"),
        (0, "14:05", "15:20", 75 * 60, 80 * 60, 5 * 60, 1, 3, "论文"),
        (1, "20:10", "21:45", 95 * 60, 100 * 60, 5 * 60, 0, 4, "阅读"),
        (2, "10:00", "11:30", 90 * 60, 96 * 60, 6 * 60, 2, 3, "复习"),
        (3, "19:40", "20:55", 75 * 60, 78 * 60, 3 * 60, 0, 3, "论文"),
        (5, "08:50", "10:20", 90 * 60, 95 * 60, 5 * 60, 1, 4, "尽调"),
        (1, "10:15", "11:40", 82 * 60, 85 * 60, 3 * 60, 0, 3, "论文"),
        (2, "15:30", "16:50", 78 * 60, 80 * 60, 2 * 60, 0, 3, "阅读"),
        (4, "09:05", "10:35", 88 * 60, 90 * 60, 2 * 60, 0, 4, "尽调"),
    ]
    rows = []
    for i, (ago, st, en, study, watch, dis, pops, tom, tag) in enumerate(plan):
        d = today - timedelta(days=ago)
        rows.append({
            "id": "shot%02d" % i,
            "date": d.isoformat(),
            "start": st,
            "end": en,
            "study_sec": study,
            "watch_sec": watch,
            "distract_sec": dis,
            "popups": pops,
            "silent": 0,
            "tomatoes": tom,
            "note": "",
            "source": "auto",
            "tag": tag,
        })
    return rows


def set_running_state(app, lang):
    """把界面调成「专注中」的样子：状态、时钟、连续专注、三格统计、番茄点。"""
    tr = fg.tr
    app.paused = False
    app._started = True
    app.watch_elapsed = 5400.0
    app.study_total = 4350.0
    app.stat_popups = 2
    app.stat_silent = 1
    app.stat_distracted_sec = 6 * 60.0
    app.stat_tomatoes = 2
    app.streak_frozen = None
    app.study_since = time.monotonic() - 4350.0   # 连续专注与累计一致，数字不打架
    # 番茄钟关掉，大时钟显示「已用时间」；开着会走番茄倒数，截出来是 00:00
    app.pomo_enabled = False
    app.cfg["pomo_enabled"] = False
    app.current_tag = "论文" if lang == "zh" else "Thesis"
    app.cfg["active_tag"] = app.current_tag

    info = {
        "proc": "WINWORD.EXE",
        "title": ("公司资本制度 第 3 章.docx" if lang == "zh"
                  else "Company Capital - Chapter 3.docx"),
        "path": r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
    }
    app.last_external = info
    reason = tr("学习软件白名单")   # i18n 里有英文对应，别硬写中文
    app._set_state(tr("专注中"), reason, app.GREEN, info, reason)
    app.lbl_streak.configure(text=fg.fmt_dur(4350.0))
    app._last_trace = tr("开始专注，守护已启动")
    app._update_footer()
    app._sync_pause_button()
    try:
        app._render_tag_chips()
    except Exception:
        pass
    app._draw_timer()


def settle(root, n=8):
    for _ in range(n):
        root.update()
        time.sleep(0.03)


# ---------------------------------------------------------------- 主流程
def main():
    out_dir = (sys.argv[1] if len(sys.argv) > 1
               else os.path.join(ROOT, "docs", "screenshots"))
    os.makedirs(out_dir, exist_ok=True)

    tmp = tempfile.mkdtemp(prefix="fg_shots_")
    fg.CONFIG_FILE = os.path.join(tmp, "config.json")
    fg.SESSION_FILE = os.path.join(tmp, "sessions.json")
    fg.LOG_FILE = os.path.join(tmp, "focus_log.csv")
    fg.APP_LOG = os.path.join(tmp, "app.log")
    fg.ERROR_LOG = os.path.join(tmp, "error.log")
    fg.save_sessions(seed_sessions())

    tk.Tk.mainloop = lambda self, *a, **k: None
    app = fg.FocusGuard()
    root = app.root
    root.geometry("660x828")
    settle(root)

    for lang in ("zh", "en"):
        suffix = "" if lang == "zh" else "-en"
        print("[%s]" % lang)
        if i18n.get_lang() != lang:
            app._apply_language(lang)
            settle(root, 10)

        # --- 主窗：暖米白 ---
        app._apply_theme("warm")
        set_running_state(app, lang)
        settle(root, 10)
        shoot(root_hwnd(root), os.path.join(out_dir, "main-warm%s.png" % suffix))

        # --- 主窗：夜读深色 ---
        app._apply_theme("dark")
        set_running_state(app, lang)
        settle(root, 10)
        shoot(root_hwnd(root), os.path.join(out_dir, "main-dark%s.png" % suffix))

        # --- 设置窗：判定（冷却开关）+ 外观（六主题 / 不透明度） ---
        app._apply_theme("warm")
        settle(root, 6)
        app.open_settings()
        settle(root, 8)
        win = app._settings_win
        if win is not None:
            app._s_open = ["judge", "theme"]
            app._s_apply_open()
            settle(root, 8)
            # Toplevel 底缘有约 13 px 是 PrintWindow 画不出来的盲区，而底部那条
            # 「恢复默认设置」是 side="bottom" 永远贴底，正好落进去、背景变纯黑。
            # 截设置窗时把这一行收起来，让「隐私」行收尾。
            try:
                app._s_foot.pack_forget()
                settle(root, 6)
                ww, hh = win.winfo_width(), win.winfo_height()
                win.geometry("%dx%d" % (ww, hh - 29))
            except Exception:
                pass
            settle(root, 10)
            shoot(root_hwnd(win), os.path.join(out_dir, "settings%s.png" % suffix))
            try:
                win.destroy()
            except Exception:
                pass
            app._settings_win = None
        settle(root, 4)

        # --- 我的数据 ---
        app.open_stats()
        settle(root, 12)
        swin = getattr(app, "_stats_win", None)
        if swin is not None:
            shoot(root_hwnd(swin), os.path.join(out_dir, "data%s.png" % suffix))
            try:
                swin.destroy()
            except Exception:
                pass
            app._stats_win = None
        settle(root, 4)

        # --- 分心提醒弹窗 ---
        app.cfg["alert_cooldown"] = False
        app.distract_app = "BILIBILI.EXE" if lang == "zh" else "chrome.exe"
        app.show_popup(12)
        settle(root, 10)
        if app.popup is not None:
            shoot(root_hwnd(app.popup),
                  os.path.join(out_dir, "alert%s.png" % suffix))
            app._close_popup()
        settle(root, 4)

    try:
        root.destroy()
    except Exception:
        pass
    print("完成 →", out_dir)


if __name__ == "__main__":
    main()
