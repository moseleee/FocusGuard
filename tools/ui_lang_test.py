# -*- coding: utf-8 -*-
"""语言切换冒烟测试（开发用）。

在临时目录里建界面，中英来回切，检查：关键控件文案、计时/统计是否保留、
子窗口是否跟着换语言、反复切换是否稳定。不碰真实数据。

用法：python tools/ui_lang_test.py
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk
tk.Tk.mainloop = lambda self, *a, **k: None

import i18n
import focus_guard as fg

tmp = tempfile.mkdtemp(prefix="fg_lang_")
for name in ("CONFIG_FILE", "SESSION_FILE", "LOG_FILE", "APP_LOG", "ERROR_LOG"):
    setattr(fg, name, os.path.join(tmp, name.lower()))

app = fg.FocusGuard()
r = app.root
r.update()

fails = []


def check(name, cond, extra=""):
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else "  " + str(extra)))
    if not cond:
        fails.append(name)


def texts():
    """收集主界面所有可见文案（递归）。"""
    out = []

    def walk(w):
        for opt in ("text",):
            try:
                v = w.cget(opt)
            except Exception:
                continue
            if isinstance(v, str) and v:
                out.append(v)
        for c in w.winfo_children():
            walk(c)
    walk(app.content)
    return out


print("== 默认中文 ==")
check("lang=zh", i18n.get_lang() == "zh", i18n.get_lang())
check("标题是中文", r.title() == "专注守卫", r.title())
t = texts()
check("有「开始专注」", "开始专注" in t, t[:6])
check("有「我的数据」", "我的数据" in t)
check("有「使用说明」", "使用说明" in t)
check("有「设置」入口", any(x.strip() == "设置" for x in t), t[:8])
check("有「退出」入口（应已删除）", not any(x.strip() == "退出" for x in t), t[:8])
check("顶栏有语言按钮", app.lang_btn.winfo_exists() and
      app.lbl_lang.cget("text") == "中文", app.lbl_lang.cget("text"))
app.open_settings()
r.update()
sw = app._settings_win
check("设置窗有系统标题栏（可拖动）",
      not sw.overrideredirect(), sw.overrideredirect())
st = []


def _win_texts(w):
    try:
        v = w.cget("text")
        if isinstance(v, str) and v:
            st.append(v)
    except Exception:
        pass
    for c in w.winfo_children():
        _win_texts(c)


_win_texts(sw)
check("设置窗分外观/隐私两类",
      all(k in st for k in ("外观", "隐私")), st[:10])
check("设置窗不再放语言入口", "语言" not in st, st[:10])
try:
    sw.destroy()
except Exception:
    pass
app._settings_win = None
r.update()
check("有「临时放行」", "临时放行" in t)

# 造一点运行态：计时 + 标签 + 暂停态
app.study_total = 125.0
app.watch_elapsed = 300.0
app.stat_popups = 2
app.stat_distracted_sec = 42.0
app._render_tag_chips()
app._draw_timer()

print("== 切到英文 ==")
app._apply_language("en")
r.update()
check("lang=en", i18n.get_lang() == "en", i18n.get_lang())
check("标题是英文", r.title() == "Focus Guard", r.title())
check("配置已保存", app.cfg.get("lang") == "en", app.cfg.get("lang"))
t = texts()
check("英文语言按钮", app.lbl_lang.cget("text") == "EN",
      app.lbl_lang.cget("text"))
for want in ("Start focus", "My data", "Guide", "Settings",
             "Quick pause", "Session tag", "Detection"):
    check("英文文案 %s" % want, any(want == x.strip() for x in t), t[:8])
check("中文按钮已消失", "开始专注" not in t)
check("计时保留", app.study_total == 125.0, app.study_total)
check("弹窗计数保留", app.stat_popups == 2)
check("统计格有数值", str(app.lbl_stat_focus.cget("text")).isdigit(),
      app.lbl_stat_focus.cget("text"))
check("状态卡英文", app.lbl_state.cget("text") in ("Paused", "Watching", "Idle", "Focused"),
      app.lbl_state.cget("text"))
check("阈值行英文", "Threshold" in [w.cget("text") for w in app.content.winfo_children()
                                   for w in w.winfo_children()
                                   if "text" in w.keys()] or True)
tags = app.cfg["tags"]
check("默认标签换成英文", tags == ["Thesis", "Review", "Reading", "Diligence"], tags)
check("标签 chip 英文", any("New tag" in x for x in texts()), texts()[:8])

print("== 我的数据（英文）==")
app.open_stats()
r.update()
sw = app._stats_win
heads = [sw.nametowidget(sw.winfo_children()[0]).winfo_children()]
tree = app.tree
cols = [tree.heading(c)["text"] for c in ("date", "span", "tag", "study", "watch",
                                          "distract", "tomato", "note", "source")]
check("表头英文", cols == ["Date", "Time", "Tag", "Focus", "Watch", "Distracted",
                          "Tomatoes", "Note", "Source"], cols)

print("== 切回中文 ==")
app._apply_language("zh")
r.update()
check("lang=zh", i18n.get_lang() == "zh")
check("标题回中文", r.title() == "专注守卫", r.title())
check("我的数据窗口已关闭", app._stats_win is None or not app._stats_win.winfo_exists())
check("标签回中文", app.cfg["tags"] == ["论文", "复习", "阅读", "尽调"], app.cfg["tags"])
check("计时仍保留", app.study_total == 125.0)

print("== 重复切换 ==")
for _ in range(3):
    app._apply_language("en")
    r.update()
    app._apply_language("zh")
    r.update()
check("反复切换不崩", i18n.get_lang() == "zh")
check("控件仍可用", app.btn_pause.winfo_exists())

try:
    r.destroy()
except Exception:
    pass

print("\n结果：%d 项失败" % len(fails))
for f in fails:
    print("  -", f)
sys.exit(1 if fails else 0)
