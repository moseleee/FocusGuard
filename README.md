# 专注守卫 · Focus Guard

[![Release](https://img.shields.io/github/v/release/moseleee/FocusGuard.svg)](https://github.com/moseleee/FocusGuard/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D6.svg)](#)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](#)
[![No Network](https://img.shields.io/badge/network-none-brightgreen.svg)](#)

**中文** · [English](README.en.md)

> 只看「窗口标题 / 进程名」的本地专注提醒工具。切到别的软件超过 5 秒，屏幕中央弹出置顶提醒，把你拉回学习窗口。

**不截屏 · 不 OCR · 不联网 · 不上传 · 没有任何遥测**

Windows 10 / 11 · Python 3.10+（仅源码运行时需要）· MIT License

---

## 为什么值得用

大多数专注工具要么靠你手动打卡（容易自欺），要么截图做 OCR 识别内容（隐私代价大、还容易误判）。这个工具走了第三条路：

**只读 Windows 前台窗口的三样元数据** —— 进程名、窗口标题、进程完整路径。信息量足够判断「你在看 Word 还是在刷视频」，但不涉及任何屏幕内容。

代价是它分不清同一个网站里的「看网课」和「看番剧」。所以设计了一个 `这一刻算学习` 按钮：误判时点一下，当前窗口就被记成「学习」，规则写到 `config.json`，越用越准。

---

## 功能

| 功能 | 说明 |
| --- | --- |
| 四层判定 | 自身豁免 → 聚焦模式 → 精确白名单 → 标题/站点内容规则 |
| 分心提醒 | 超过阈值（默认 5 秒）弹置顶红色提示 + 提示音，点「继续学习」或切回窗口即消失 |
| 聚焦模式 | 锁定某一个窗口，离开它就计分心；目标窗口关闭时暂停判定并提示 |
| 误判纠正 | 「这一刻算学习」把当前窗口写进规则；「管理规则」可查看、删除 |
| 番茄钟 | 默认关闭，可开；专注/休息自动轮转，完成数计入统计 |
| 临时放行 | 5 / 10 / 15 / 30 分钟快捷放行，也可自定义分钟数（1–180），到点自动恢复 |
| 会话标签 | 内置「论文 / 复习 / 阅读 / 尽调」，可自定义增删改；「我的数据」可按标签筛选与堆叠统计 |
| 我的数据 | 会话列表（可编辑 / 删除 / 补录）、按周/月/全部汇总、近 30 天柱状图、导出 CSV |
| 六套主题 | 暖米白 / 纸灯暖黄 / 旧页羊皮纸 / 薄荷 / 雾蓝 / 夜读深色，切换即时生效并记住 |
| 整窗底图 | 每套主题一张插画铺在内容区最底层，卡片浮在图上、**不占布局高度**；滚动到底露出书桌一角，可在设置里关掉 |
| 卡片透明度 | 卡片透出底图的多少，50%–100% 可调（默认 70%），拖动即时生效 |
| 可调设置 | 设置窗分七组、可折叠：分心秒数（3/5/8/10 或自定义）、提醒冷却（可选，默认关）、今日番茄目标、提示音、开始专注后最小化、字号三档、时钟已用/剩余、卡片不透明度 |
| 中英双语 | 界面语言可切中文 / English，切换时计时与统计原样保留；说明书中英各一份 |
| 日志脱敏 | 默认只记进程名，窗口标题写成 `[标题已隐藏]`，适合处理敏感材料 |
| 日志轮转 | 单个日志超限自动归档 `.1/.2/.3`，保留 3 份 |
| 内置说明书 | 16 章说明编进 EXE，换电脑只拷一个 exe 也能看 |

<img src="docs/screenshots/main-warm.png" width="440" alt="专注守卫主界面">

*暖米白主题 · 卡片不透明度 70% · 背景插画铺在整窗最底层*

界面结构（文字示意，完整带标注的版本见 `使用说明.html` 第 3 章）：

```
┌──────────────────────────────────────────────────┐
│ 专注守卫 · 纯本地 · 不截屏 · 不联网              │
│                    [🌐 中文 ▾] │ 设置 我的数据 说明│
├──────────────────────────────────────────────────┤
│ ●守护中   连续专注 12:30      24:31  24 │ 0 │ 0  │
│ 连续专注  [暂停守护] [这一刻算学习]  ●●○○    │
│ ─────────────────────────────────────────────    │
│ 番茄钟  ☑周期  专注[25]分 休息[5]分               │
│ 当前窗口 / 判定理由（两行小字）                   │
├──────────────────────────────────────────────────┤
│ 临时放行  5 10 15 30 分钟  自定义[20] 开始 恢复  │
├──────────────────────────────────────────────────┤
│ 本次标签  论文 复习 阅读 尽调 ＋新建 管理        │
├──────────────────────────────────────────────────┤
│ 判定方式  智能判定 聚焦模式        管理规则       │
│ 聚焦目标：未锁定  锁定 更换 清除                  │
├──────────────────────────────────────────────────┤
│ 已运行 00:12 · 阈值 5 秒 · 每 2 秒检测    v1.2.0 │
└──────────────────────────────────────────────────┘
```

**语言**是右上角那个地球按钮（不用进设置）；**番茄钟与时长**贴在时钟下面，属于计时的一部分；**主题与日志隐私**收在「设置」弹出小窗里（该窗可自由拖动）。没有单独的「退出」按钮——标题栏的 ✕ 就是退出。

---

## 界面

**主界面**：左侧暖米白，右侧夜读深色。插画铺在整窗最底层、卡片浮在图上，透出多少由「卡片不透明度」决定。

<img src="docs/screenshots/main-warm.png" width="300" alt="暖米白主题"> <img src="docs/screenshots/main-dark.png" width="300" alt="夜读深色主题">

**设置**：判定（分心秒数 / 提醒冷却）、外观（六套主题 / 背景插画 / 卡片不透明度）等七组，可折叠。

<img src="docs/screenshots/settings.png" width="300" alt="设置窗口">

**我的数据**：今日与本周汇总、每日堆叠柱状图、会话明细（可编辑 / 补录 / 导出 CSV）。

<img src="docs/screenshots/data.png" width="600" alt="我的数据">

**分心提醒**：切走超过阈值后屏幕中央弹出置顶提醒，点「继续学习」或切回窗口即消失。

<img src="docs/screenshots/alert.png" width="400" alt="分心提醒">

---

## 快速开始

### 方式一：直接跑 EXE

1. 从 [Releases](https://github.com/moseleee/FocusGuard/releases/latest) 下载 `FocusGuard.exe`（或自己构建，见下）
2. 把它放进一个**可写**的文件夹（不要放 `Program Files`）
3. 双击运行

数据默认写在 EXE 同目录；若目录只读，会自动回退到 `%LOCALAPPDATA%\FocusGuard`。

> 单文件 EXE 首次启动需要自解压，约 2–3 秒，期间没有界面。杀毒软件偶尔会误报 PyInstaller 打包的程序，加信任即可。

### 方式二：从源码运行

```bash
git clone https://github.com/moseleee/FocusGuard.git
cd FocusGuard
pip install pillow          # 可选，没有也能跑，插画会退化
python focus_guard.py
```

想要无黑框窗口，用 `pythonw.exe focus_guard.py`；或双击 `start_focus_guard.bat`（自动跳过微软商店的假 python）。

### 自检

```bash
python focus_guard.py --selftest
```

在临时目录里检查主题色板、配置清洗、会话读写、跨午夜显示、CSV 转义、日志脱敏、判定逻辑、说明书解析。**不碰任何真实数据**，最后打印「N 项通过」。

EXE 没有控制台，同样加 `--selftest` 运行，结果会写到同目录的 `selftest.txt`。

---

## 判定是怎么做的

`classify()` 从上到下四层，命中即返回：

| 层 | 规则 | 结果 |
| --- | --- | --- |
| 0 | 无前台窗口（锁屏 / 切换中）、桌面或系统界面 | 忽略，不计时不弹窗 |
| 1 | 前台窗口 PID 等于本程序 PID；或控制台/启动器进程 + 路径可信 | 豁免 |
| 2 | 聚焦模式下：等于锁定窗口 → 学习；离开 → 分心；目标已关闭 → 暂停并提示 |
| 3 | 命中「这一刻算学习」记住的路径 / 进程 / 标题关键词 | 学习 |
| 4a | 命中内置白名单（Word、PDF 阅读器、IDE、Anki 等）且路径可信 | 学习 |
| 4b | 浏览器 / 文档阅读器，且标题命中课程或文档关键词、或匹配「第 X 章」 | 学习 |
| 5 | 其余 | 分心，连续超过阈值即弹窗 |

几个设计细节：

- **路径可信校验**：白名单只认完整路径，同名 `winword.exe` 放在 `%TEMP%` 里不算数，避免冒名绕过。
- **内容关键词只对浏览器和已知阅读器生效**：防止任意程序改个标题就装成「学习」。
- **自身界面按 PID 豁免**：PID 不可伪造，绝不会对自己弹窗。
- **暂停即冻结**：暂停期间不判定、不计时、不弹窗，时钟也停。

---

## 隐私

| 会不会 | 说明 |
| --- | --- |
| 截屏 | ❌ 不截屏、不录屏 |
| OCR / 内容识别 | ❌ 只读窗口标题字符串 |
| 联网 | ❌ 无任何网络请求 |
| 上传 / 遥测 | ❌ 无账号、无统计上报 |
| 记录窗口标题 | ⚠️ 默认脱敏，只记进程名；可在「设置 → 隐私」里关闭脱敏 |

之所以默认脱敏，是因为窗口标题常带论文题目、当事人姓名、文件名。日志默认只留 `WINWORD.EXE` 这样的进程名。

---

## 数据文件

全部在程序同目录（EXE 模式下是 EXE 同目录），纯本地 JSON / CSV，可手改、可直接备份拷贝。

| 文件 | 内容 | 建议 |
| --- | --- | --- |
| `config.json` | 阈值、主题、标签、规则、窗口尺寸、隐私与轮转设置 | 建议备份 |
| `sessions.json` | 专注会话记录（时间、时长、分心、番茄、标签、备注） | 建议备份 |
| `focus_log.csv` | 分心 / 回归事件流水，Excel 可开 | 可选 |
| `app.log` | 运行轨迹（pythonw 无控制台，用文件代替 print） | 可删 |
| `error.log` | 未捕获异常堆栈 | 崩溃时看 |

---

## 配置项

界面上能改的都在右上角（语言按钮 / 设置小窗 / 计时卡里的番茄钟）。想改阈值这类没有入口的项，关闭程序后用文本编辑器改 `config.json`：

| 键 | 默认 | 含义 |
| --- | --- | --- |
| `threshold` | `5` | 连续离开学习窗口多少秒后弹窗 |
| `poll` | `2` | 前台窗口轮询间隔（秒） |
| `pomo_enabled` | `false` | 是否启用番茄钟周期 |
| `pomo_focus_min` | `25` | 番茄专注分钟数 |
| `pomo_break_min` | `5` | 番茄休息分钟数 |
| `privacy_process_only` | `true` | 日志是否只记进程名（隐藏窗口标题） |
| `log_max_kb` | `512` | 单个日志超过多少 KB 自动归档 |
| `theme` | `"warm"` | `warm` / `dark` / `mint` / `blue` |
| `lang` | `"zh"` | `zh` / `en`（界面语言） |
| `tags` | 4 个默认标签 | 会话标签列表（最多 30 个，每个 ≤16 字） |

改坏了就删掉这个文件，程序会用默认值重建。

---

## 构建 EXE

```bash
python -m venv .venv-build
.venv-build\Scripts\python -m pip install pyinstaller pillow
```

然后双击 `build_exe.bat`（或手动执行）：

```bash
.venv-build\Scripts\python -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name FocusGuard --icon focus_guard.ico ^
  --add-data "assets/banner.png;assets" --add-data "assets/tomato_badge.png;assets" ^
  --hidden-import manual --hidden-import PIL.Image --hidden-import PIL.ImageTk ^
  --hidden-import PIL._tkinter_finder focus_guard.py
```

产物在 `dist/FocusGuard.exe`（约 18.5 MB）。构建脚本会自动先把 `使用说明.html` 同步进 `manual.py`。

---

## 项目结构

```
FocusGuard/
├── focus_guard.py        主程序（单文件，约 6300 行）
├── i18n.py               中英文文案表与语言切换
├── manual.py             内置中文说明书（由 tools/sync_manual.py 生成，勿手改）
├── manual_en.py          内置英文说明书（同一脚本生成，勿手改）
├── 使用说明.html          完整说明书（16 章，带界面示意图，可打印）
├── guide_en.html         英文说明书（由 tools/build_guide_en.py 拼接生成）
├── docs/guide_body_en.html  英文说明书的正文源文件
├── README.en.md          English README
├── tools/
│   ├── sync_manual.py    HTML → manual.py / manual_en.py 同步脚本
│   ├── build_guide_en.py 复用中文版样式，生成 guide_en.html
│   ├── shoot_screenshots.py  重新生成 docs/screenshots/ 里的截图
│   └── ui_clip_test.py / ui_lang_test.py  文字截断与中英切换回归测试
├── assets/
│   ├── banner.png        顶部插画
│   ├── tomato_badge.png  番茄徽标
│   └── backgrounds/      六套主题的背景插画（运行必需）
├── docs/
│   └── screenshots/      README 与 Release 用的中英界面截图
├── .github/workflows/    CI：每次推送跑自检与编译检查
├── focus_guard.ico       程序图标
├── start_focus_guard.bat 源码版启动器（无黑框，跳过商店假 python）
├── build_exe.bat         一键构建 EXE
├── requirements.txt      运行依赖（仅 Pillow 可选）
└── CHANGELOG.md
```

运行时才会生成：`config.json`、`sessions.json`、`focus_log.csv`、`app.log`、`error.log`（已在 `.gitignore` 中排除）。

---

## 常见问题

**为什么不做截屏 + AI 识别？**
隐私代价与误判成本都太高，而且处理涉密或客户材料时不可能允许截屏。元数据方案虽然粗，但可解释、可纠正、零上传。

**能区分看网课和看番剧吗？**
同一个网站上不能。用「这一刻算学习」教它一次，规则会写到 `config.json`。

**点开始没反应？**
程序启动后默认是**暂停**状态，需要点「开始专注」。这是刻意的设计——打开就自动计时容易攒出假数据。

**关窗口会弹报告吗？**
不会。点标题栏的 X 就是静默退出，本次数据直接写进 `sessions.json` 和日志。不足 15 秒的会话不入库。

**跨平台吗？**
不。判定层用 `ctypes` 调 Win32 API（`GetForegroundWindow` 等），目前只支持 Windows。

**杀毒软件报毒？**
PyInstaller 单文件程序的常见误报，加信任即可。也可以直接从源码跑。

---

## 许可证

[MIT](LICENSE)
