# -*- coding: utf-8 -*-
"""开发用：只抓程序自己的窗口（PrintWindow），不截桌面。

用法：
    python tools/_shot_self.py out.png [theme] [lang] [set]
"""
import ctypes
import os
import sys
import tempfile
from ctypes import wintypes

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk

import i18n
import focus_guard as fg

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _winshot import grab, root_hwnd  # noqa: E402

print("build", flush=True)
out = sys.argv[1] if len(sys.argv) > 1 else "shot.png"
theme = sys.argv[2] if len(sys.argv) > 2 else ""
lang = sys.argv[3] if len(sys.argv) > 3 else ""
want_set = (len(sys.argv) > 4 and sys.argv[4] == "1")

tmp = tempfile.mkdtemp(prefix="fg_shot_")
for name in ("CONFIG_FILE", "SESSION_FILE", "LOG_FILE", "APP_LOG", "ERROR_LOG"):
    setattr(fg, name, os.path.join(tmp, name.lower()))

tk.Tk.mainloop = lambda self, *a, **k: None

app = fg.FocusGuard()
r = app.root
if theme:
    app._apply_theme(theme)
if lang and lang != i18n.get_lang():
    app._apply_language(lang)
r.update()
if want_set:
    app.open_settings()
    r.update()
    r.after(120, lambda: None)
    r.update()

app.study_total = 72 * 60 + 40.0
app.watch_elapsed = 5400.0
app.stat_popups = 3
app.stat_distracted_sec = 12 * 60.0
app.stat_tomatoes = 2
app._draw_timer()
r.update()

for _ in range(6):
    r.update()

ok, size = grab(root_hwnd(r), out)
print("main", ok, size)
if want_set and app._settings_win is not None:
    w = app._settings_win
    for _ in range(6):
        r.update()
    print("settings", grab(root_hwnd(w), out.replace(".png", "_set.png")))

try:
    r.destroy()
except Exception:
    pass
