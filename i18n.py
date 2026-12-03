# -*- coding: utf-8 -*-
"""专注守卫 · 中英文文案与语言切换。

设计取舍：以「中文原文」作为 key，英文表负责映射。
- 好处：原有界面代码只需在字面量外面套一层 tr()，不引入几百个抽象 key，
  改错的风险小；英文缺条目时自动回退中文，界面永远不会空白。
- 代价：中文字面量不能随便改写（改了就要同步 EN 表的 key）。
  自检里有一条会扫描源码里所有 tr("...") 的 key，缺翻译直接报错。

语言是全局状态，切换后主程序会整窗重建（Tkinter 没有运行时换文案的机制）。
"""

LANG = "zh"
LANG_NAMES = {"zh": "中文", "en": "English"}

# ---------------- 应用名 ----------------
# 改名只改这两行：界面标题、横幅、提示框、说明书标题、README 里的名字都从这里取。
# 文案里凡是带品牌名的句子都用 %s 占位，不写死中文名。
APP_NAME_ZH = "专注守卫"
APP_NAME_EN = "Focus Guard"

# 默认标签按语言区分：新装英文版不该出现一屏中文标签。
TAGS = {
    "zh": ["论文", "复习", "阅读", "尽调"],
    "en": ["Thesis", "Review", "Reading", "Diligence"],
}


def set_lang(code):
    global LANG
    LANG = "en" if str(code).lower().startswith("en") else "zh"
    return LANG


def get_lang():
    return LANG


def is_en():
    return LANG == "en"


def tr(zh, **kw):
    """取当前语言的文案；英文缺条目时回退中文。"""
    text = EN.get(zh, zh) if LANG == "en" else zh
    return text.format(**kw) if kw else text


EN = {
    # ---------- 应用 / 主题 ----------
    "暖米白 · 番茄": "Warm · Tomato",
    "纸灯 · 暖黄": "Amber · Lantern",
    "旧页 · 羊皮纸": "Sepia · Parchment",
    "夜读 · 深色": "Night · Dark",
    "薄荷 · 清爽": "Mint · Fresh",
    "雾蓝 · 静谧": "Blue · Calm",
    "FOCUS GUARD  ·  专注计时": "FOCUS GUARD  ·  FOCUS TIMER",
    "纯本地 · 不截屏 · 不联网": "Local only · no screenshots · offline",

    # ---------- 时长 / 时间格式 ----------
    "%d 秒": "%d s",
    "%d 分": "%d min",
    "%d 时 %d 分": "%d h %d min",
    "%d 分 %d 秒": "%d min %d s",
    "%s-次日%s": "%s→next day %s",
    "[标题已隐藏]": "[title hidden]",

    # ---------- 判定原因（分类器输出，会显示在「判定」一行） ----------
    "无前台窗口（锁屏 / 切换中）": "No foreground window (locked / switching)",
    "桌面 / 系统界面": "Desktop / system shell",
    "自身界面 / 启动器窗口": "Own window / launcher",
    "控制台 / 启动器窗口": "Console / launcher",
    "聚焦目标窗口已关闭": "Focus target closed",
    "聚焦目标窗口": "Focus target window",
    "离开了聚焦目标": "Left the focus target",
    "已记住的程序": "Remembered app",
    "已记住的标题关键词": "Remembered title keyword",
    "学习软件白名单": "Study app whitelist",
    "看课 / 看书内容": "Course / reading content",
    "浏览器娱乐内容": "Browser entertainment",
    "非学习窗口": "Non-study window",

    # ---------- 主界面：计时卡 ----------
    "未开始": "Not started",
    "连续专注": "Focus streak",
    "0 秒": "0 s",
    "本次累计专注  0 秒": "Session total  0 s",
    "本次累计专注  %s": "Session total  %s",
    "完成番茄": "Tomatoes",
    "0 个": "0",
    "%d 个": "%d",
    "8 + %d 个": "8 + %d",
    "番茄钟周期": "Pomodoro cycles",
    "到点提醒 · 休息免打扰": "Alerts at the end · quiet breaks",
    "关闭时只计时，不打断": "Off: timer only, no interruptions",
    "到点提醒": "Remind when done",
    "只计时": "Timer only",
    "专注": "Focus",
    "分": "min",
    "休息": "Break",
    "休息 · 剩余": "Break · left",
    "专注 · 剩余": "Focus · left",
    "番茄钟 · 休息中": "Pomodoro · break",
    "番茄钟 · 专注中": "Pomodoro · focus",
    "本次守护": "Session watch",
    "守护中": "Watching",
    "已暂停（计时已冻结）": "Paused (timer frozen)",

    # ---------- 主界面：状态卡 ----------
    " 本次统计 ": " This session ",
    "休息中": "On break",
    "阈值 %d 秒 · 每 %d 秒检测": "Threshold %ds · checks every %ds",
    "已暂停": "Paused",
    "点「开始专注」启动": "Press Start focus to begin",
    "当前窗口：—": "Window: —",
    "当前窗口：%s  [%s]": "Window: %s  [%s]",
    "判定：—": "Verdict: —",
    "判定：%s": "Verdict: %s",
    "专注中": "Focused",
    "分心中": "Distracted",
    "待机": "Idle",
    "已放行": "Paused",
    "目标已丢失": "Target lost",
    "已回到%s界面，本轮分心结束": "Back in %s — distraction ended",
    "已回到学习": "Back to study",
    "番茄钟休息中 · 剩余 %s，不判定分心": "Pomodoro break · %s left, no checks",
    "休息中（免打扰）": "Break (quiet)",
    "临时放行中 · 剩余 %s，到点自动恢复": "On break · %s left, auto-resume",
    "临时放行（免打扰）": "Quick pause (quiet)",
    "点「继续专注」恢复，当前不判定分心、不计时": "Press Resume — no checks or timing right now",
    "点「开始专注」启动，当前不判定分心、不计时": "Press Start focus — no checks or timing right now",
    "自身界面，已自动豁免（不会对自己弹窗）": "Own window — exempt (never alerts on itself)",
    "聚焦窗口已关闭，守护已暂停，请重新锁定目标": "The focus window closed. Watching paused — lock a target again.",
    "未知程序": "Unknown app",
    "%s · 已 %s": "%s · %s",
    "弹窗 %d 次 · 及时回归 %d 次 · 累计分心 %s · 运行 %s":
        "Popups %d · Quick returns %d · Distracted %s · Running %s",
    "弹窗 0 次 · 及时回归 0 次 · 累计分心 0 秒":
        "Popups 0 · Quick returns 0 · Distracted 0 s",
    "日志：focus_log.csv": "Log: focus_log.csv",
    "%s   ·   已运行 %s": "%s   ·   running %s",

    # ---------- 主界面：按钮行 ----------
    "开始专注": "Start focus",
    "继续专注": "Resume",
    "暂停守护": "Pause",
    "退出": "Exit",
    "我的数据": "My data",
    "使用说明": "Guide",
    "点「继续专注」恢复": "Press Resume to continue",

    # ---------- 临时放行 ----------
    "临时放行": "Quick pause",
    "接电话 / 倒水时一键放行，到点自动恢复":
        "One click for a call or a break; resumes by itself",
    "%d 分钟": "%d min",
    "自定义": "Custom",
    "分钟": "min",
    "开始放行": "Pause now",
    "立即恢复": "Resume now",
    "临时放行中": "On break",
    "临时放行中 · 剩余 %s（不判定分心）": "On break · %s left (no checks)",
    "请输入 1 - 180 之间的分钟数。": "Enter a number between 1 and 180.",
    "已经在临时放行中了，可点「立即恢复」提前结束。":
        "Already paused. Click Resume now to end it early.",
    "临时放行 %d 分钟，到点自动恢复（期间不判定分心）":
        "Quick pause %d min — auto-resumes (no checks meanwhile)",
    "临时放行结束（%s），已%s": "Quick pause ended (%s) — %s",
    "手动恢复": "resumed manually",
    "自动恢复守护": "watching resumed automatically",

    # ---------- 标签 ----------
    "＋ 新建标签": "+ New tag",
    "管理标签": "Manage tags",
    "本次标签": "Session tag",
    "本次标签：": "Session tag: ",
    "（无）": "(none)",
    "新建标签": "New tag",
    "标签名不能为空。": "The tag name cannot be empty.",
    "这个标签已经存在了。": "That tag already exists.",
    "最多 30 个标签。": "You can have up to 30 tags.",
    "新建标签：": "New tag: ",
    "输入标签名（最多 16 字）：": "Tag name (up to 16 characters):",
    "添加": "Add",
    "改名选中": "Rename",
    "删除选中": "Delete",
    "可添加、改名、删除；删除只影响可选列表，历史记录里的标签会保留。":
        "Add, rename or delete. Deleting only removes it from the picker;"
        " saved records keep their tag.",
    "请先在列表里选中要删除的标签。": "Select a tag in the list first.",
    "删除标签": "Delete tag",
    "删除标签「%s」？\n已保存记录里的这个标签不会改动。":
        'Delete the tag "%s"?\nTags on saved records are left untouched.',
    "请先在上方输入框填写新名称，再点「改名选中」。":
        "Type the new name above, then click Rename.",
    "已存在同名标签。": "A tag with that name already exists.",
    "记录会带上标签，可在「我的数据」按标签查看":
        "Records carry the tag; filter by it in My data",

    # ---------- 外观与隐私 ----------
    "外观与隐私": "Appearance & privacy",
    "切换即时生效 · 本地保存": "Applies instantly · saved locally",
    "主题": "Theme",
    "语言": "Language",
    "日志只记进程名（隐藏窗口标题）": "Log process name only (hide window titles)",
    "轮转上限": "Rotate at",
    "KB · 超限自动归档 .1/.2/.3": "KB · older logs archived as .1/.2/.3",
    "日志脱敏：": "Log privacy: ",
    "只记进程名（隐藏窗口标题）": "process name only (title hidden)",
    "记录完整标题": "full titles recorded",
    "已切换主题：": "Theme switched: ",
    "已切换语言：": "Language switched to ",

    # ---------- 设置窗 ----------
    "设置": "Settings",
    "完成": "Done",
    "外观": "Appearance",
    "改动立即生效 · 自动保存": "Applies instantly · auto-saved",
    "时长": "Duration",
    "番茄钟": "Pomodoro",
    "隐私": "Privacy",
    "判定方式": "Detection",
    "智能判定": "Smart",
    "聚焦模式": "Focus mode",
    "专注(分)": "Focus (min)",
    "分心(分)": "Distracted",
    "弹窗(次)": "Reminders",

    # ---------- 设置窗 v2：折叠分组 / 摘要行 / 七项设置 ----------
    "判定": "Detection",
    "连续离开多久算分心": "Distraction after",
    "提醒冷却": "Cooldown",
    "开启": "On",
    "关掉 = 每次分心都弹": "off = alert every time",
    "同一窗口": "No re-alert for",
    "同一窗口提醒后": "No re-alert for",
    "冷却关": "cooldown off",
    "%d 秒 · 冷却关": "%d s · cooldown off",
    "分钟内不再弹": "min",
    "检测间隔 2 秒 · 高级项，暂不开放":
        "Checks every 2 s · advanced, hidden for now",
    "秒": "s",
    "秒 · 范围 2–60": "s · range 2–60",
    "今日目标": "Daily goal",
    "个番茄": "pomodoros",
    "0 = 不设目标": "0 = no goal",
    "提醒": "Alerts",
    "提示音": "Sound",
    "分心提醒与番茄到点都响一声": "on nudges and at pomodoro end",
    "试听": "Preview",
    "启动": "Startup",
    "开始专注后最小化": "Minimize after start",
    "卡片不透明度": "Card opacity",
    "越低越透出底图": "more see-through",
    "插画关，不生效": "art off, no effect",
    "界面": "Interface",
    "字号": "Font size",
    "紧凑": "Compact",
    "标准": "Standard",
    "大": "Large",
    "时钟显示": "Clock",
    "已用时间": "Elapsed",
    "剩余时间": "Remaining",
    "已用": "used",
    "剩余": "left",
    "专注 · 已用": "Focus · used",
    "休息 · 已用": "Break · used",
    "恢复默认设置": "Restore defaults",
    "恢复": "Restore",
    "恢复默认？全部设置将回到初始值": "Reset all settings to defaults?",
    "已恢复默认设置": "Defaults restored",
    "字号：": "Font size: ",
    "开": "On",
    "关": "Off",
    "背景插画（整窗底图）": "Backdrop art (full window)",
    "插画关": "art off",
    "背景插画：": "Backdrop art: ",
    "仅进程名": "Process only",
    "完整标题": "Full titles",
    "不设目标": "No goal",
    "%d 秒 · 冷却 %d 分": "%d s · cooldown %d min",
    "提示音 · 开": "Sound · on",
    "提示音 · 关": "Sound · off",

    # ---------- 模式 / 聚焦 ----------
    " 模式 ": " Mode ",
    "智能判定（按软件 / 内容识别）": "Smart (by app / content)",
    "聚焦模式（只认锁定的那个窗口）": "Focus mode (only the locked window)",
    "聚焦目标：未锁定": "Target: not locked",
    "聚焦目标：%s  [%s]": "Target: %s  [%s]",
    "锁定刚才的窗口": "Lock last window",
    "更换目标...": "Change...",
    "清除聚焦": "Clear",
    "切换到聚焦模式": "Switched to focus mode",
    "切换到智能判定模式": "Switched to smart mode",
    "已锁定聚焦目标：%s": "Target locked: %s",
    "已清除聚焦": "Focus target cleared",
    "锁定目标": "Lock target",
    "还没有检测到外部窗口。\n请先在要锁定的窗口停留几秒，再点这个按钮。":
        "No external window detected yet.\nOpen the window you want to lock,"
        " stay a few seconds, then try again.",
    "选择要聚焦的窗口": "Choose a window to focus",
    "双击某一行，或选中后点「锁定选中」：":
        "Double-click a row, or select one and click Lock selected:",
    "（没有找到可见窗口）": "(no visible windows found)",
    "请先选中一行。": "Select a row first.",
    "选择窗口": "Choose window",
    "刷新列表": "Refresh",
    "锁定选中": "Lock selected",

    # ---------- 误判纠正 ----------
    " 误判纠正 ": " Fix misjudgment ",
    "这一刻算学习": "This counts as study",
    "管理规则": "Rules",
    "已记住 %d 条规则": "%d rules saved",
    "还没有检测到外部窗口。\n请先在要放行的窗口停留几秒，再点这个按钮。":
        "No external window detected yet.\nOpen the window you want to allow,"
        " stay a few seconds, then try again.",
    "把刚才那个窗口记成「学习」，下次自动放行：":
        "Mark the last window as study so it is allowed from now on:",
    "标题：": "Title: ",
    "程序：": "App: ",
    "按这个程序放行（推荐，最稳）": "Allow this app (recommended, most reliable)",
    "按标题关键词放行（可改下面的词）": "Allow by title keyword (edit below)",
    "只放行这一次，不记规则": "Allow this once, no rule",
    "确定": "OK",
    "取消": "Cancel",
    "误判已纠正，本轮按学习处理（不计入分心）":
        "Corrected — this round counts as study",
    "管理已记住的规则": "Saved rules",
    "程序路径": "app path",
    "程序名": "app name",
    "标题关键词": "title keyword",
    "（暂无规则，点主界面的「这一刻算学习」添加）":
        "(no rules yet — use This counts as study on the main window)",
    "关闭": "Close",
    "已记住学习规则：%s": "Study rule saved: %s",

    # ---------- 番茄钟提示 ----------
    "知道了": "Got it",
    "专注完成": "Focus session done",
    "完成 1 个番茄。\n休息 %d 分钟，期间不判定分心。":
        "One tomato complete.\nTake a %d min break — no checks during it.",
    "休息结束": "Break over",
    "开始下一个专注时段吧。": "Ready for the next focus session.",
    "完成 1 个番茄，进入 %d 分钟休息": "Tomato complete — %d min break",
    "休息结束，开始下一个番茄": "Break over — next tomato",
    "番茄钟周期：": "Pomodoro: ",
    "开启": "on",
    "停用": "off",

    # ---------- 分心弹窗 ----------
    "分心提醒": "Distraction alert",
    "该回到学习了": "Time to get back to studying",
    "已分心 %s": "Distracted for %s",
    "当前在用：%s": "In use: %s",
    "继续学习": "Back to study",
    "这是在学，记住它": "This is study — remember it",
    "分心 %s，弹窗拉回": "Distracted %s — popup shown",
    "回到学习（本轮分心共 %s）": "Back to study (%s distracted)",
    "离开学习 -> %s": "Left study -> %s",
    "本轮已改判为学习（%s 不计入分心）":
        "Recounted as study (%s not counted as distraction)",
    "检测异常已恢复（详见 error.log）": "Check recovered (see error.log)",
    "%s %s 启动（已暂停，点「开始专注」开始）":
        "%s %s started (paused — press Start focus)",

    # ---------- 使用说明 ----------
    "内置说明书不可用。": "The built-in guide is unavailable.",
    "已用浏览器打开完整版说明书": "Opened the full guide in your browser",
    "打开浏览器失败：%s": "Could not open the browser: %s",
    "%d 章 · 点左侧章节跳转": "%d chapters · click one to jump",
    "浏览器完整版": "Full guide in browser",

    # ---------- 我的数据 ----------
    "我的数据 · 专注记录": "My data · focus records",
    "统计范围": "Range",
    "本周": "This week",
    "本月": "This month",
    "全部": "All",
    "标签": "Tag",
    "今日专注": "Today",
    "累计专注": "Total",
    "专注天数": "Days",
    "累计分心": "Distracted",
    " 本周专注 ": " This week ",
    "日期": "Date",
    "时段": "Time",
    "守护": "Watch",
    "分心": "Distracted",
    "番茄": "Tomatoes",
    "备注": "Note",
    "来源": "Source",
    "＋ 新增记录": "+ New record",
    "编辑选中": "Edit",
    "导出 CSV": "Export CSV",
    "刷新": "Refresh",
    "记录保存在 sessions.json": "Records are stored in sessions.json",
    "手动": "Manual",
    "自动": "Auto",
    "本周专注": "This week",
    "本周天数": "Days",
    "本周番茄": "Tomatoes",
    "本周分心": "Distracted",
    "本月专注": "This month",
    "本月天数": "Days",
    "本月番茄": "Tomatoes",
    "本月分心": "Distracted",
    "%s 周%s": "%s %s",
    "本周 %s - %s": "This week %s - %s",
    " 本周专注（周一 - 周日） ": " This week (Mon - Sun) ",
    "%d 年 %d 月": "%d/%02d",
    " 本月每日专注 ": " Daily focus this month ",
    "全部记录": "All records",
    " 每月专注（近 12 个月） ": " Monthly focus (last 12 months) ",
    "%d 天": "%d d",
    "（完成一次专注后自动生成，或点「＋ 新增记录」手动补录）":
        "(created automatically after a session, or add one by hand)",
    " · 当前范围 %d 条": " · %d in range",
    " · 标签「%s」": ' · tag "%s"',
    "共 %d 条记录%s%s · 双击一行可编辑 · sessions.json%s":
        "%d records%s%s · double-click to edit · sessions.json%s",
    " · 双击一行可编辑 · sessions.json":
        " · double-click a row to edit · sessions.json",
    "未分类": "Untagged",
    "新增记录": "New record",
    "编辑记录": "Edit record",
    "请先选中一条记录": "Select a record first",
    "删除记录": "Delete record",
    "确定删除 %s %s 这条记录吗？\n删除后无法恢复。":
        "Delete the record %s %s?\nThis cannot be undone.",
    "我的数据_%s.csv": "focus_data_%s.csv",
    "开始": "Start",
    "结束": "End",
    "专注(秒)": "Focus(s)",
    "守护(秒)": "Watch(s)",
    "分心(秒)": "Distracted(s)",
    "弹窗": "Popups",
    "及时回归": "Quick returns",
    "导出记录 -> %s": "Exported records -> %s",
    "导出完成": "Export complete",
    "已导出 %d 条记录到：\n%s": "Exported %d records to:\n%s",
    "导出失败": "Export failed",
    "无法写入 CSV": "Could not write the CSV file",
    "日期 (YYYY-MM-DD)": "Date (YYYY-MM-DD)",
    "开始 (HH:MM)": "Start (HH:MM)",
    "结束 (HH:MM)": "End (HH:MM)",
    "专注时长（分钟）": "Focus (min)",
    "守护时长（分钟）": "Watch (min)",
    "分心时长（分钟）": "Distracted (min)",
    "完成番茄（个）": "Tomatoes",
    "格式错误": "Invalid input",
    "保存": "Save",
    "日期请填 YYYY-MM-DD，例如 2026-11-27":
        "Date must be YYYY-MM-DD, e.g. 2026-11-27",
    "时间请填 HH:MM，例如 09:30": "Time must be HH:MM, e.g. 09:30",
    "时长和番茄数请填数字": "Durations and tomato count must be numbers",
    "数值不能为负数": "Values cannot be negative",

    # ---------- 退出 / 启动 ----------
    "守护已暂停（计时冻结）": "Watching paused (timer frozen)",
    "开始专注，守护已启动": "Focus started — watching",
    "守护已继续": "Watching resumed",
    "退出，守护时长 %s，累计专注 %s，番茄 %d 个，已静默入库":
        "Exit — watched %s, focused %s, %d tomatoes, saved silently",
    "已经有一个%s在运行了。\n请查看任务栏或已打开的窗口。":
        "%s is already running.\nCheck the taskbar or the open window.",
    "%s启动失败": "%s failed to start",
}

# 品牌名相关的两条由常量拼出来，改 APP_NAME_ZH / APP_NAME_EN 即全局生效
EN[APP_NAME_ZH] = APP_NAME_EN
EN[APP_NAME_ZH + " · 使用说明"] = APP_NAME_EN + " · Guide"

# 主题按钮文案：theme 名 -> (中文, English)
THEME_LABELS = {
    "warm": ("暖米白 · 番茄", "Warm · Tomato"),
    "amber": ("纸灯 · 暖黄", "Amber · Lantern"),
    "parchment": ("旧页 · 羊皮纸", "Sepia · Parchment"),
    "dark": ("夜读 · 深色", "Night · Dark"),
    "mint": ("薄荷 · 清爽", "Mint · Fresh"),
    "blue": ("雾蓝 · 静谧", "Blue · Calm"),
}

WEEKDAYS = {
    "zh": "一二三四五六日",
    "en": ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"),
}


def theme_label(key, fallback=""):
    pair = THEME_LABELS.get(key)
    if not pair:
        return fallback or key
    return pair[1] if LANG == "en" else pair[0]


def weekday_label(i):
    return WEEKDAYS["en"][i] if LANG == "en" else WEEKDAYS["zh"][i]
