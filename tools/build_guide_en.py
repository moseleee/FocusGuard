# -*- coding: utf-8 -*-
"""把 docs/guide_body_en.html 拼成完整的英文说明书 guide_en.html。

骨架（head / CSS / 尾部脚本）直接复用中文版，只替换标题与语言标记，
这样两个版本的排版、亮暗主题、侧栏交互完全一致，不用维护两份 CSS。

用法：python tools/build_guide_en.py
      python tools/sync_manual.py      # 再把 HTML 内嵌成 manual_en.py
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZH = os.path.join(ROOT, "使用说明.html")
BODY = os.path.join(ROOT, "docs", "guide_body_en.html")
OUT = os.path.join(ROOT, "guide_en.html")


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
    head = head.replace("<title>专注看门狗 1.0.2 · 使用说明</title>",
                        "<title>Focus Guard 1.0.2 · Guide</title>")
    tail = zh[zh.index('<button class="totop"'):]
    tail = tail.replace('aria-label="回到顶部"', 'aria-label="Back to top"')

    out = head + "<body>\n\n" + body.rstrip() + "\n\n" + tail
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(out)
    print("[OK] guide_en.html 已生成：%d 字符" % len(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
