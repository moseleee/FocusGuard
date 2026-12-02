# -*- coding: utf-8 -*-
"""固定字符宽度控件「文字被截断」检测（开发用）。

Tk 里 Label/Button/Radiobutton 的 width 以「平均字符宽」为单位，英文单词
比中文长时会超出框宽把字裁掉（或顶到后面的控件上）。本脚本遍历主窗口与
各个子窗口，把每个带 width 且带 text 的控件按实际字体量一遍，报告超宽项。

用法：python tools/ui_clip_test.py
"""
import os
import sys
import tempfile
import tkinter as tk
from tkinter import font as tkfont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

tk.Tk.mainloop = lambda self, *a, **k: None

import i18n
import focus_guard as fg

tmp = tempfile.mkdtemp(prefix="fg_clip_")
for name in ("CONFIG_FILE", "SESSION_FILE", "LOG_FILE", "APP_LOG", "ERROR_LOG"):
    setattr(fg, name, os.path.join(tmp, name.lower()))

app = fg.FocusGuard()
r = app.root


def walk(w, out):
    out.append(w)
    for c in w.winfo_children():
        walk(c, out)


def scan(host, tag):
    r.update()
    r.update_idletasks()
    widgets = []
    walk(host, widgets)
    bad = []
    for w in widgets:
        if w.winfo_class() not in ("Label", "Button", "Radiobutton", "Checkbutton"):
            continue
        keys = w.keys()
        if "width" not in keys or "text" not in keys:
            continue
        try:
            text = w.cget("text")
            if not text:
                continue
            cw = int(w.cget("width"))
            if cw <= 0:
                continue
            fnt = tkfont.Font(root=r, font=w.cget("font"))
            need = fnt.measure(text) + 4
            avail = cw * fnt.measure("0")     # Tk 的 width 单位 ≈ "0" 的宽度
            if need > avail:
                bad.append((w.winfo_class(), text, cw, need, avail))
        except Exception as e:
            bad.append(("ERR", repr(w), 0, 0, str(e)))
    print("[%s] 固定宽度控件文字超宽：%d 处" % (tag, len(bad)))
    for cls, text, cw, need, avail in bad:
        print("   %-11s width=%s 需要%3dpx 只有%3dpx  %r" % (cls, cw, need, avail, text))
    return bad


def scan_overflow(host, tag):
    """控件右边缘是否越出窗口可视区（固定尺寸窗口装不下英文版式）。"""
    try:
        host.update_idletasks()
    except Exception:
        return []
    right = host.winfo_rootx() + max(host.winfo_width(),
                                     host.winfo_reqwidth())
    widgets = []
    walk(host, widgets)
    bad = []
    for w in widgets:
        try:
            if not w.winfo_ismapped():
                continue
            over = w.winfo_rootx() + w.winfo_width() - right
            if over > 1:
                text = ""
                try:
                    text = str(w.cget("text"))[:26]
                except Exception:
                    pass
                bad.append((w.winfo_class(), over, text))
        except Exception:
            continue
    print("[%s] 越出窗口右边缘：%d 处" % (tag, len(bad)))
    for cls, over, text in bad:
        print("   %-11s 越界%3dpx  %r" % (cls, over, text))
    return bad


def try_open(name, fn):
    try:
        fn()
        r.update()
        r.update_idletasks()
        return True
    except Exception as e:
        print("   跳过 %s（%s）" % (name, e))
        return False


def close(name):
    if not name:
        return
    w = getattr(app, name, None)
    try:
        if w is not None and w.winfo_exists():
            w.destroy()
    except Exception:
        pass


total = []


def scan_tops(tag, name):
    """扫掉当前所有可见 Toplevel，然后销毁（避免影响下一个窗口）。"""
    tops = [w for w in r.winfo_children() if w.winfo_class() == "Toplevel"]
    for t in tops:
        try:
            if t is not None and t.winfo_exists() and t.state() != "withdrawn":
                total.extend(scan(t, "%s/%s" % (tag, name)))
                total.extend(scan_overflow(t, "%s/%s" % (tag, name)))
                t.destroy()
        except Exception:
            pass


def run_lang(tag):
    print("== %s ==" % tag)
    total.extend(scan(r, tag + "/主窗口"))
    app.last_external = {"hwnd": 1, "title": "Thesis 第三章.docx 修订稿",
                         "proc": "WINWORD.EXE", "exe": r"C:\Program Files\Word\WINWORD.EXE"}
    # 「我的数据」要开着，编辑记录框才有父窗口
    if try_open("我的数据", app.open_stats):
        scan_tops(tag, "我的数据")
        app._stats_win = tk.Toplevel(r)     # 顶替已销毁的窗口做父容器
        app._stats_win.geometry("980x680+0+0")
        r.update()
        if try_open("编辑记录", lambda: app._session_dialog(None, fg.tr("新增记录"))):
            scan_tops(tag, "编辑记录")
        try:
            app._stats_win.destroy()
        except Exception:
            pass
        app._stats_win = None
    for name, opener in (("规则管理", app.open_rules),
                         ("学习窗口", app.open_learn_dialog),
                         ("选择窗口", app.open_picker),
                         ("标签管理", app.open_tag_manager),
                         ("新建标签", app.add_tag_dialog),
                         ("使用说明", app.open_manual),
                         ("设置窗", app.open_settings),
                         ("番茄提示", lambda: app._pomo_notice(
                             fg.tr("专注结束"), fg.tr("起来活动一下，休息 5 分钟")))):
        if try_open(name, opener):
            scan_tops(tag, name)


run_lang("zh")
app._apply_language("en")
r.update()
run_lang("en")

try:
    r.destroy()
except Exception:
    pass

print("\n合计超宽：%d 处" % len(total))
sys.exit(1 if total else 0)
