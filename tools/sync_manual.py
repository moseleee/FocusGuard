# -*- coding: utf-8 -*-
"""把 使用说明.html 同步为内置模块 manual.py。

软件内「使用说明」窗口与「用浏览器打开完整版」都读 manual.py，
所以改完 HTML 必须跑一次本脚本，否则软件里看到的还是旧版。

用法：python tools/sync_manual.py
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "使用说明.html")
DST = os.path.join(ROOT, "manual.py")

HEADER = (
    '# -*- coding: utf-8 -*-\n'
    '"""内置使用说明书（由 tools/sync_manual.py 从 使用说明.html 生成，勿手改）。\n'
    '\n'
    '打包进 EXE 后，软件内「使用说明」窗口与「用浏览器打开完整版」都读这里，\n'
    '不依赖外部文件是否存在。改完 HTML 后需重新生成本文件。\n'
    '"""\n'
    '\n'
    'MANUAL_TITLE = "专注看门狗 · 使用说明"\n'
    '\n'
    'MANUAL_HTML = r"""'
)


def main():
    if not os.path.isfile(SRC):
        print("[ERROR] 找不到 %s" % SRC)
        return 1
    html = io.open(SRC, encoding="utf-8").read()
    if not html.strip():
        print("[ERROR] 使用说明.html 是空的")
        return 1
    if '"""' in html:
        print('[ERROR] HTML 含三引号 """，无法安全内嵌为 raw 字符串')
        return 1
    if "\\" in html:
        print("[ERROR] HTML 含反斜杠，raw 字符串会失真（请改用正斜杠或转义）")
        return 1

    body = html if html.endswith("\n") else html + "\n"
    out = HEADER + body + '"""\n'
    with io.open(DST, "w", encoding="utf-8", newline="\n") as f:
        f.write(out)

    # 立刻回读校验，避免生成出语法坏的文件
    import importlib.util
    spec = importlib.util.spec_from_file_location("_manual_check", DST)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if mod.MANUAL_HTML != html:
        print("[ERROR] 回读内容与源文件不一致")
        return 1

    print("[OK] manual.py 已生成：%d 字符 → %s" % (len(html), DST))
    return 0


if __name__ == "__main__":
    sys.exit(main())
