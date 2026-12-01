# -*- coding: utf-8 -*-
"""把 docs/guide_body_en.html 拼成完整的英文说明书 guide_en.html。

骨架（head / CSS / 尾部脚本）直接复用中文版，只替换标题与语言标记，
这样两个版本的排版、亮暗主题、侧栏交互完全一致，不用维护两份 CSS。

用法：python tools/build_guide_en.py
      python tools/sync_manual.py      # 再把 HTML 内嵌成 manual_en.py
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZH = os.path.join(ROOT, "使用说明.html")
BODY = os.path.join(ROOT, "docs", "guide_body_en.html")
OUT = os.path.join(ROOT, "guide_en.html")

sys.path.insert(0, ROOT)
try:                      # 应用名与版本都从主源码取，改名 / 升版不用动本脚本
    from i18n import APP_NAME_EN
except Exception:
    APP_NAME_EN = "Focus Guard"


def main():
    for p in (ZH, BODY):
        if not os.path.isfile(p):
            print("[ERROR] 找不到 %s" % p)
            return 1
    zh = io.open(ZH, encoding="utf-8").read()
    body = io.open(BODY, encoding="utf-8").read()

    head = zh[:zh.index("<body>")]
    head = head.replace('<html lang="zh-CN" data-theme="dark">',
                        '<html lang="en" data-theme="dark">')
    # 标题里的版本号从中文版直接取，免得每次发版都要改这里
    m = re.search(r"<title>.*?(\d+\.\d+\.\d+).*?</title>", zh)
    ver = (" " + m.group(1)) if m else ""
    head = re.sub(r"<title>.*?</title>",
                  "<title>%s%s · Guide</title>" % (APP_NAME_EN, ver),
                  head, count=1)
    tail = zh[zh.index('<button class="totop"'):]
    tail = tail.replace('aria-label="回到顶部"', 'aria-label="Back to top"')

    out = head + "<body>\n\n" + body.rstrip() + "\n\n" + tail
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(out)
    print("[OK] guide_en.html 已生成：%d 字符" % len(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
