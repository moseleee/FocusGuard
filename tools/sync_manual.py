# -*- coding: utf-8 -*-
"""把 HTML 说明书同步为内置模块（中文 manual.py / 英文 manual_en.py）。

软件内「使用说明」窗口与「用浏览器打开完整版」都读这两个模块，
所以改完 HTML 必须跑一次本脚本，否则软件里看到的还是旧版。

用法：python tools/sync_manual.py
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
try:                      # 应用名跟 i18n 常量走，改名不用动本脚本
    from i18n import APP_NAME_ZH, APP_NAME_EN
except Exception:
    APP_NAME_ZH, APP_NAME_EN = "专注守卫", "Focus Guard"

# (源 HTML, 目标 py, 标题常量名, 内容常量名, 标题文案, 说明)
PAIRS = [
    ("使用说明.html", "manual.py", "MANUAL_TITLE", "MANUAL_HTML",
     APP_NAME_ZH + " · 使用说明",
     "内置中文说明书（由 tools/sync_manual.py 从 使用说明.html 生成，勿手改）。"),
    ("guide_en.html", "manual_en.py", "MANUAL_TITLE_EN", "MANUAL_HTML_EN",
     APP_NAME_EN + " · Guide",
     "English in-app guide (generated from guide_en.html by tools/sync_manual.py)."),
]


def build(src_name, dst_name, title_name, html_name, title, note):
    src = os.path.join(ROOT, src_name)
    dst = os.path.join(ROOT, dst_name)
    if not os.path.isfile(src):
        print("[ERROR] 找不到 %s" % src)
        return 1
    html = io.open(src, encoding="utf-8").read()
    if not html.strip():
        print("[ERROR] %s 是空的" % src_name)
        return 1
    if '"""' in html:
        print('[ERROR] %s 含三引号 """，无法安全内嵌为 raw 字符串' % src_name)
        return 1
    if "\\" in html:
        print("[ERROR] %s 含反斜杠，raw 字符串会失真（请改用正斜杠或转义）" % src_name)
        return 1

    header = (
        '# -*- coding: utf-8 -*-\n'
        '"""%s\n'
        '\n'
        '打包进 EXE 后由 manual.py / manual_en.py 提供，不依赖外部文件是否存在。\n'
        '"""\n'
        '\n'
        '%s = "%s"\n'
        '\n'
        '%s = r"""' % (note, title_name, title, html_name)
    )
    body = html if html.endswith("\n") else html + "\n"
    out = header + body + '"""\n'
    with io.open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(out)

    # 立刻回读校验，避免生成出语法坏的文件
    import importlib.util
    spec = importlib.util.spec_from_file_location("_manual_check", dst)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if getattr(mod, html_name) != html:
        print("[ERROR] %s 回读内容与源文件不一致" % dst_name)
        return 1

    print("[OK] %s 已生成：%d 字符 → %s" % (dst_name, len(html), dst))
    return 0


def main():
    rc = 0
    for args in PAIRS:
        rc = build(*args) or rc
    return rc


if __name__ == "__main__":
    sys.exit(main())
