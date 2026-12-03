# -*- coding: utf-8 -*-
"""内置中文说明书（由 tools/sync_manual.py 从 使用说明.html 生成，勿手改）。

打包进 EXE 后由 manual.py / manual_en.py 提供，不依赖外部文件是否存在。
"""

MANUAL_TITLE = "专注守卫 · 使用说明"

MANUAL_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>专注守卫 1.2.0 · 使用说明</title>
<style>
:root{
  --bg:#15161a; --panel:#1b1d22; --card:#22252b; --card2:#272b32;
  --border:#33373f; --border2:#41464f;
  --ink:#e9e7e3; --muted:#9b9ca2; --faint:#71737a;
  --accent:#e2684f; --accent-soft:#3a2622; --teal:#4aa79c; --teal-soft:#1f3331;
  --green:#5aa96b; --warn:#d9a441; --warn-soft:#3a2f1c;
  --code:#1a1c20; --shadow:0 10px 30px rgba(0,0,0,.35);
}
html[data-theme="light"]{
  --bg:#faf6f0; --panel:#fffdfa; --card:#ffffff; --card2:#f7f2ea;
  --border:#e9ded1; --border2:#dccdb9;
  --ink:#3b352e; --muted:#7d7468; --faint:#9a8f80;
  --accent:#d8573f; --accent-soft:#fdeae4; --teal:#2f8b80; --teal-soft:#e3f2ef;
  --green:#3f8f52; --warn:#a97517; --warn-soft:#fbf0d8;
  --code:#f4efe7; --shadow:0 8px 24px rgba(90,70,50,.10);
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  margin:0; background:var(--bg); color:var(--ink);
  font:15px/1.75 -apple-system,BlinkMacSystemFont,"Segoe UI","Microsoft YaHei","PingFang SC",sans-serif;
  -webkit-font-smoothing:antialiased;
}
a{color:inherit;text-decoration:none}
code,.mono{font-family:Consolas,"SFMono-Regular",Menlo,monospace;font-size:.88em}
code{background:var(--code);border:1px solid var(--border);border-radius:5px;padding:1px 5px}
h1,h2,h3,h4{line-height:1.35;margin:0}
p{margin:.55em 0}

/* ---------- 侧栏 ---------- */
.side{
  position:fixed;inset:0 auto 0 0;width:246px;z-index:40;
  background:var(--panel);border-right:1px solid var(--border);
  display:flex;flex-direction:column;padding:22px 0 14px;
}
.brand{padding:0 20px 16px;border-bottom:1px solid var(--border)}
.brand .t{font-size:16px;font-weight:700;letter-spacing:.02em}
.brand .s{font-size:11.5px;color:var(--faint);margin-top:3px;letter-spacing:.06em}
nav{flex:1;overflow-y:auto;padding:12px 10px}
nav .grp{font-size:10.5px;color:var(--faint);letter-spacing:.12em;padding:12px 10px 5px}
nav a{
  display:flex;gap:9px;align-items:baseline;
  padding:6px 10px;border-radius:7px;font-size:13.2px;color:var(--muted);
  border-left:2px solid transparent;
}
nav a .n{font-size:10.5px;color:var(--faint);font-family:Consolas,monospace;min-width:15px}
nav a:hover{background:var(--card);color:var(--ink)}
nav a.on{background:var(--accent-soft);color:var(--ink);border-left-color:var(--accent)}
nav a.on .n{color:var(--accent)}
.side-foot{padding:10px 18px 0;border-top:1px solid var(--border);display:flex;gap:8px;align-items:center}
.theme-btn{
  flex:1;background:var(--card);border:1px solid var(--border);color:var(--muted);
  border-radius:7px;padding:7px 9px;font-size:12px;cursor:pointer;font-family:inherit;
}
.theme-btn:hover{color:var(--ink);border-color:var(--border2)}

/* ---------- 主区 ---------- */
main{margin-left:246px;padding:0 0 80px;max-width:1000px}
.wrap{padding:0 34px}
.hero{padding:52px 34px 34px;border-bottom:1px solid var(--border);margin-bottom:8px}
.hero .eyebrow{font-size:11.5px;letter-spacing:.18em;color:var(--accent);font-weight:700}
.hero h1{font-size:31px;margin:10px 0 12px;letter-spacing:-.01em}
.hero p{color:var(--muted);max-width:640px;font-size:15px}
.meta{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
.chip{
  font-size:11.5px;color:var(--muted);border:1px solid var(--border);
  background:var(--card);border-radius:99px;padding:4px 11px;
}
section{padding:34px 0 6px;scroll-margin-top:18px}
section + section{border-top:1px solid var(--border)}
h2{font-size:21px;display:flex;align-items:center;gap:11px;margin-bottom:6px}
h2 .num{
  font:600 12px/1 Consolas,monospace;color:var(--accent);
  background:var(--accent-soft);border-radius:6px;padding:6px 7px;
}
h3{font-size:15.5px;margin:22px 0 6px;color:var(--ink)}
h3:first-of-type{margin-top:14px}
.lead{color:var(--muted);margin:2px 0 12px;font-size:14.2px}

.card{
  background:var(--card);border:1px solid var(--border);border-radius:11px;
  padding:16px 18px;margin:12px 0;
}
.card > h4{font-size:13.5px;margin-bottom:4px}
.card p:last-child{margin-bottom:0}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.grid2 .card{margin:0}

ul,ol{margin:.4em 0 .7em;padding-left:1.35em}
li{margin:.28em 0}
li::marker{color:var(--faint)}
ol.steps{counter-reset:s;list-style:none;padding-left:0}
ol.steps li{counter-increment:s;position:relative;padding-left:34px;margin:.6em 0}
ol.steps li::before{
  content:counter(s);position:absolute;left:0;top:.15em;
  width:22px;height:22px;border-radius:50%;background:var(--accent);color:#fff;
  font:700 11.5px/22px Consolas,monospace;text-align:center;
}
.kbd{
  display:inline-block;min-width:19px;text-align:center;font:600 11.5px/1 Consolas,monospace;
  background:var(--card2);border:1px solid var(--border2);border-bottom-width:2px;
  border-radius:5px;padding:3px 5px;color:var(--ink);
}
.tip,.warn{
  border-radius:9px;padding:11px 14px;margin:12px 0;font-size:13.6px;
  border:1px solid var(--border);background:var(--card2);
}
.tip{border-left:3px solid var(--teal);background:var(--teal-soft)}
.warn{border-left:3px solid var(--warn);background:var(--warn-soft)}
.tip b,.warn b{font-weight:700}

table{width:100%;border-collapse:collapse;margin:12px 0;font-size:13.4px}
th,td{text-align:left;padding:9px 11px;border-bottom:1px solid var(--border);vertical-align:top}
th{color:var(--faint);font-size:11.5px;letter-spacing:.06em;font-weight:600;background:var(--card2)}
tr:last-child td{border-bottom:0}
td code{white-space:nowrap}

/* ---------- 界面示意图 ---------- */
.mock{
  background:var(--panel);border:1px solid var(--border);border-radius:13px;
  padding:12px;margin:16px 0 8px;box-shadow:var(--shadow);
}
.mock-bar{display:flex;gap:5px;padding:2px 4px 10px}
.mock-bar i{width:8px;height:8px;border-radius:50%;background:var(--border2);display:block}
.mock-body{display:flex;flex-direction:column;gap:7px}
.mk{border-radius:7px;border:1px dashed var(--border2);padding:9px 11px;font-size:11.5px;color:var(--muted);position:relative}
.mk.banner{height:52px;border-style:solid;background:linear-gradient(100deg,var(--accent-soft),var(--card));display:flex;align-items:center;padding-left:12px;color:var(--ink);font-weight:600}
.mk.row{display:flex;gap:7px;padding:0;border:0}
.mk.row > .mk{flex:1}
.mk.solid{border-style:solid;background:var(--card)}
.mk .pin{
  position:absolute;top:-7px;right:-7px;width:19px;height:19px;border-radius:50%;
  background:var(--accent);color:#fff;font:700 10.5px/19px Consolas,monospace;text-align:center;
  box-shadow:0 0 0 3px var(--panel);
}
.legend{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px;font-size:12.8px;color:var(--muted);margin:10px 0 4px}
.legend span{display:flex;gap:7px}
.legend em{
  font-style:normal;color:var(--accent);font-weight:700;font-family:Consolas,monospace;
  min-width:14px;
}

.q{border-left:2px solid var(--border2);padding:0 0 0 14px;margin:16px 0}
.q .a{margin:14px 0 14px}
.q h4{font-size:14px;margin-bottom:4px}
.q h4::before{content:"Q ";color:var(--accent);font-family:Consolas,monospace;font-size:12px}

.totop{
  position:fixed;right:20px;bottom:20px;width:38px;height:38px;border-radius:50%;
  border:1px solid var(--border2);background:var(--card);color:var(--muted);
  cursor:pointer;font-size:15px;display:none;z-index:50;
}
.totop.show{display:block}
.menu-btn{
  display:none;position:fixed;top:12px;left:12px;z-index:60;
  background:var(--card);border:1px solid var(--border2);color:var(--ink);
  border-radius:8px;padding:8px 11px;font-size:13px;cursor:pointer;font-family:inherit;
}
hr{border:0;border-top:1px solid var(--border);margin:22px 0}

@media (max-width:880px){
  .side{transform:translateX(-100%);transition:transform .22s ease;width:270px;box-shadow:var(--shadow)}
  .side.open{transform:none}
  main{margin-left:0}
  .menu-btn{display:block}
  .hero{padding:64px 20px 26px}
  .wrap{padding:0 20px}
  .grid2{grid-template-columns:1fr}
  .legend{grid-template-columns:1fr}
  .hero h1{font-size:25px}
  table{font-size:12.6px}
  th,td{padding:7px 8px}
}
@media print{
  :root{
    --bg:#fff;--panel:#fff;--card:#fff;--card2:#f6f4f0;--border:#ccc;--border2:#b8b3ab;
    --ink:#111;--muted:#444;--faint:#666;--accent:#a3402c;--accent-soft:#f7e9e4;
    --teal:#2b7a70;--teal-soft:#eef6f4;--warn:#7d5400;--warn-soft:#fdf5e2;
    --code:#f4f2ee;--shadow:none;
  }
  .side,.menu-btn,.totop{display:none!important}
  main{margin:0;max-width:none}
  body{background:#fff;color:#111}
  .card,.mock,table{break-inside:avoid}
  section{break-inside:auto}
}
</style>
</head>
<body>

<button class="menu-btn" id="menuBtn">目录</button>

<aside class="side" id="side">
  <div class="brand">
    <div class="t">专注守卫</div>
    <div class="s">使用说明 · FOCUS GUARD</div>
  </div>
  <nav id="toc">
    <div class="grp">入门</div>
    <a href="#s1"><span class="n">01</span>一分钟上手</a>
    <a href="#s2"><span class="n">02</span>它怎么判断分心</a>
    <a href="#s3"><span class="n">03</span>主界面导览</a>
    <a href="#s4"><span class="n">04</span>开始 / 暂停 / 继续</a>
    <div class="grp">核心功能</div>
    <a href="#s5"><span class="n">05</span>计时与本次统计</a>
    <a href="#s6"><span class="n">06</span>番茄钟</a>
    <a href="#s7"><span class="n">07</span>临时放行</a>
    <a href="#s8"><span class="n">08</span>本次标签</a>
    <a href="#s9"><span class="n">09</span>两种判定模式</a>
    <a href="#s10"><span class="n">10</span>误判纠正</a>
    <a href="#s11"><span class="n">11</span>分心弹窗</a>
    <div class="grp">记录与设置</div>
    <a href="#s12"><span class="n">12</span>我的数据</a>
    <a href="#s13"><span class="n">13</span>设置、主题与语言</a>
    <a href="#s14"><span class="n">14</span>数据文件与备份</a>
    <div class="grp">其他</div>
    <a href="#s15"><span class="n">15</span>常见问题</a>
    <a href="#s16"><span class="n">16</span>版本与重新打包</a>
  </nav>
  <div class="side-foot">
    <button class="theme-btn" id="themeBtn">切换亮色</button>
  </div>
</aside>

<main>
  <header class="hero">
    <div class="eyebrow">本地专注监督工具</div>
    <h1>专注守卫 使用说明</h1>
    <p>它只做一件事：当你在学习时切到别的地方超过 5 秒，就把你拉回来。全程本地运行，不截屏、不联网、不上传。</p>
    <div class="meta">
      <span class="chip">Windows 独立 EXE</span>
      <span class="chip">默认暂停，需要手动开始</span>
      <span class="chip">判定阈值 5 秒</span>
      <span class="chip">中英双语界面</span>
      <span class="chip">v1.2.0 · 2026-12-03</span>
    </div>
  </header>

  <div class="wrap">

  <!-- 01 -->
  <section id="s1">
    <h2><span class="num">01</span>一分钟上手</h2>
    <p class="lead">第一次用只需要三步，之后每次只要点一下。</p>
    <ol class="steps">
      <li>双击桌面上的「专注守卫」，或直接运行程序目录里的 <code>FocusGuard.exe</code>。</li>
      <li>打开你要学的东西（论文、课件、法条、网课），然后回到主界面点绿色的<b>「开始专注」</b>。</li>
      <li>去学。切到别的软件超过 5 秒，屏幕中央会弹出提醒，点「继续学习」或直接切回学习窗口即可。</li>
    </ol>
    <div class="tip">
      <b>它默认是暂停的。</b>打开后界面显示「已暂停」是正常的——你不点开始，它不会计时、不会判定、不会弹窗。这是刻意设计，避免一开机就被打扰。
    </div>
    <div class="warn">
      <b>单文件版首次启动需要 2–3 秒。</b>这段时间是程序在解压自身，屏幕上暂时没有窗口，属正常现象。如果杀毒软件拦截，选择「允许 / 信任」后重试。
    </div>
  </section>

  <!-- 02 -->
  <section id="s2">
    <h2><span class="num">02</span>它怎么判断你分心</h2>
    <p class="lead">它不看你的屏幕内容，只看「当前最前面那个窗口是谁」。</p>
    <p>程序每 <b>2 秒</b>读取一次前台窗口的进程名和标题，据此判断这个窗口算不算学习：</p>
    <div class="grid2">
      <div class="card">
        <h4>算学习</h4>
        <ul>
          <li>文档与阅读器：Word、WPS、PDF、记事本、Obsidian 等</li>
          <li>浏览器里标题含学习关键词的页面（如「论文」「课件」「法条」「案例」「PDF」）</li>
          <li>你手动「记住」过的程序或窗口</li>
          <li>聚焦模式下，你锁定的那个窗口</li>
        </ul>
      </div>
      <div class="card">
        <h4>不算学习（会开始计时）</h4>
        <ul>
          <li>视频网站、社交、购物、游戏等娱乐程序</li>
          <li>与学习无关的浏览器页面</li>
          <li>聚焦模式下，锁定的窗口之外的任何窗口</li>
        </ul>
      </div>
    </div>
    <p>一旦切走，开始累计「分心时长」。<b>连续分心达到 5 秒</b>，才弹窗提醒——短暂切一下、马上切回来，不会被记一次分心。</p>
    <div class="tip">
      <b>为什么不做截屏识别？</b>截屏会把你正在看的论文、当事人的材料、聊天内容都读进程序，风险和收益不成比例。只看窗口标题已经够用，而且所有数据都留在本机。
    </div>
  </section>

  <!-- 03 -->
  <section id="s3">
    <h2><span class="num">03</span>主界面导览</h2>
    <p class="lead">打开后从上到下依次是这些区域。窗口可以自由放大缩小，内容多了可以用滚轮。</p>

    <div class="mock">
      <div class="mock-bar"><i></i><i></i><i></i></div>
      <div class="mock-body">
        <div class="mk banner">专注守卫 · 纯本地 · 不截屏 · 不联网　｜　右上：中文 ▾ ｜ 设置 我的数据 使用说明<span class="pin">1</span></div>
        <div class="mk solid">状态胶囊（已暂停 / 守护中 / 放行中）· 连续专注 · 大时钟<span class="pin">2</span></div>
        <div class="mk solid">右侧三格：专注(分) · 分心(分) · 弹窗(次)　｜　主按钮 + 这一刻算学习 + 番茄进度<span class="pin">3</span></div>
        <div class="mk solid">番茄钟（浅色设置带）：☐ 番茄钟周期 · 专注 25 分 · 休息 5 分<span class="pin">4</span></div>
        <div class="mk solid">当前窗口 · 判定理由（两行小字，不占卡片）<span class="pin">5</span></div>
        <div class="mk solid">临时放行：5 / 10 / 15 / 30 分钟 · 自定义 · 开始放行 · 立即恢复<span class="pin">6</span></div>
        <div class="mk solid">本次标签：论文 · 复习 · 阅读 · 尽调 · 新建标签 · 管理标签<span class="pin">7</span></div>
        <div class="mk solid">判定方式：智能 / 聚焦模式 · 管理规则 · 聚焦目标：锁定 / 更换 / 清除<span class="pin">8</span></div>
        <div class="mk solid">底部：运行痕迹 · 阈值与检测间隔 · 版本号<span class="pin">9</span></div>
      </div>
    </div>
    <div class="legend">
      <span><em>1</em>品牌条：名称、语言、设置与两个入口</span>
      <span><em>2</em>状态与时钟：一眼看进度</span>
      <span><em>3</em>主操作与三个数字</span>
      <span><em>4</em>番茄钟：计时的工作 / 休息长度</span>
      <span><em>5</em>当前窗口与判定理由</span>
      <span><em>6</em>临时放行：接电话、倒水</span>
      <span><em>7</em>标签：给本次记录打标</span>
      <span><em>8</em>判定模式与聚焦目标</span>
      <span><em>9</em>状态条：阈值与版本</span>
    </div>

    <p>整屏按「先看什么、再做什么」排：上面一眼看清<b>状态、时长、三个数字</b>，中间是<b>一个主按钮</b>，计时相关的<b>番茄钟与专注/休息时长</b>就贴在时钟下面，改起来不用翻页；低频配置（主题、日志脱敏）收进右上角的<b>设置</b>小窗，页面上不占卡片。</p>
    <p>右上角那组入口：<b>语言按钮</b>（地球图标 + 当前语言，点开选中文 / English）、<b>设置</b>（外观与隐私）、<b>我的数据</b>（记录与统计）、<b>使用说明</b>（就是这份说明的软件内版本，左侧点章节跳转）。<b>没有单独的「退出」</b>——标题栏右上角的 ✕ 就是退出，避免误点。说明窗口右上角还有<b>「浏览器完整版」</b>，看带示意图和表格排版的版本。</p>
  </section>

  <!-- 04 -->
  <section id="s4">
    <h2><span class="num">04</span>开始 / 暂停 / 继续</h2>
    <p class="lead">状态卡里那个大按钮，是唯一控制全局的开关。</p>
    <table>
      <thead><tr><th>按钮显示</th><th>含义</th><th>点下去会怎样</th></tr></thead>
      <tbody>
        <tr><td><b>开始专注</b>（主色实心）</td><td>还没开始过</td><td>开始计时与判定，状态变为「守护中」</td></tr>
        <tr><td><b>暂停守护</b>（灰）</td><td>正在守护</td><td>冻结所有计时，不再判定分心，也不再弹窗</td></tr>
        <tr><td><b>继续专注</b>（主色实心）</td><td>暂停中但本场已开始</td><td>接着之前的时长继续，不清零</td></tr>
        <tr><td><b>临时放行中</b>（灰、不可点）</td><td>正在放行</td><td>到点自动恢复，或点「立即恢复」提前结束</td></tr>
      </tbody>
    </table>
    <div class="tip">
      <b>暂停是彻底冻结。</b>暂停期间时钟、连续专注、本次累计、守护时长都不动，也不会因为你在看视频而弹窗。适合临时离开座位。
    </div>
    <div class="tip">
      守护中时主按钮会<b>降级成灰色</b>——它仍然可点，只是不再抢眼。这是刻意的：暂停只该在你真的要走开时按，不该成为随手一点的习惯。
    </div>
  </section>

  <!-- 05 -->
  <section id="s5">
    <h2><span class="num">05</span>计时与本次统计</h2>
    <p class="lead">三个数字，含义不一样，别混着看。</p>
    <div class="grid2">
      <div class="card">
        <h4>连续专注（时钟旁边的数字）</h4>
        <p>从进入学习状态起连续累积。真正分心（切走超阈值）会<b>从 0 重新开始</b>；暂停、放行、锁屏只是<b>冻结</b>，回来接着走。</p>
      </div>
      <div class="card">
        <h4>本次累计专注</h4>
        <p>这一场里所有「在学习窗口」的时间总和，分心被打断也不会清零。它是这场学习的真实有效时长。</p>
      </div>
    </div>
    <div class="card">
      <h4>本次统计（底部那张卡）</h4>
      <p><b>弹窗 N 次</b>：累计弹出过多少次提醒。　<b>及时回归 N 次</b>：分心但没到 5 秒就自己切回来的次数。　<b>累计分心</b>：所有分心时长之和。　<b>运行</b>：本场守护时长（不含暂停）。</p>
    </div>
    <p>大时钟显示什么：<b>开番茄钟时</b>显示当前阶段的剩余时间（专注倒数 / 休息倒数）；<b>没开番茄钟时</b>显示连续专注的时长（还没进入学习时显示本次守护时长）。暂停时数字冻结并变灰；番茄钟专注与休息用不同颜色区分。</p>
  </section>

  <!-- 06 -->
  <section id="s6">
    <h2><span class="num">06</span>番茄钟</h2>
    <p class="lead">默认关闭。它只负责「到点提醒」，是否判定分心与它无关。</p>
    <h3>怎么开</h3>
    <p>勾选计时卡里的<b>「番茄钟周期」</b>，右侧提示会变成「到点提醒 · 休息免打扰」。两个输入框分别是<b>专注</b>分钟（1–120）和<b>休息</b>分钟（1–60），默认 25 / 5。</p>
    <h3>它会做什么</h3>
    <ul>
      <li>专注阶段倒计时结束：弹一个提示，自动进入休息阶段，<b>完成番茄 +1</b>（右侧番茄图标会亮一个）。</li>
      <li>休息阶段：不判定分心、不弹分心窗，让你真的去休息。</li>
      <li>休息结束：提示回到专注，开始下一轮。</li>
    </ul>
    <div class="tip">
      <b>番茄钟跟着墙上时间走。</b>只要没暂停，它就一直倒计时，不会因为你切窗口而停。但点「暂停守护」或「临时放行」时，它会跟着停——因为整场都冻结了。
    </div>
  </section>

  <!-- 07 -->
  <section id="s7">
    <h2><span class="num">07</span>临时放行</h2>
    <p class="lead">接电话、倒水、拿快递时用，不要用「暂停守护」——放行是临时的，到点自己回来。</p>
    <ul>
      <li>四个快捷按钮：<b>5 / 10 / 15 / 30 分钟</b>。</li>
      <li>自定义：输入 <b>1–180</b> 分钟，点「开始放行」。</li>
      <li>放行期间：判定完全停止，计时冻结，不会弹窗；标题右侧显示<b>「临时放行中 · 剩余 04:59」</b>并每秒刷新。</li>
      <li>提前结束：点<b>「立即恢复」</b>（只有放行期间才能点，其余时间它是灰的）。</li>
      <li>到点：自动恢复守护，并响一声提示。</li>
    </ul>
    <div class="warn">
      <b>放行结束后会回到放行前的状态。</b>如果放行前是「暂停」，结束后仍是暂停；如果放行前正在守护，结束后自动继续守护。
    </div>
  </section>

  <!-- 08 -->
  <section id="s8">
    <h2><span class="num">08</span>本次标签</h2>
    <p class="lead">给这一场学习打个标，方便以后在「我的数据」里分开看。</p>
    <ul>
      <li>默认四个：<b>论文 / 复习 / 阅读 / 尽调</b>。点一下选中，再点一下取消。</li>
      <li><b>+ 新标签</b>：直接输入名字，最多 16 个字。</li>
      <li><b>管理标签</b>：可以添加、改名、删除。改名会<b>同步修改已保存记录</b>里的标签；删除只是把它从可选列表移除，<b>历史记录里的标签仍在</b>，筛选也还能选到。</li>
      <li>标签多了会自动换行，不会被窗口裁掉。</li>
    </ul>
    <p>标签只在「退出程序、保存这场记录」时写进记录。中途换标签，以退出时选中的那个为准。</p>
  </section>

  <!-- 09 -->
  <section id="s9">
    <h2><span class="num">09</span>两种判定模式</h2>
    <p class="lead">看书、看论文时用「聚焦模式」最准；日常混着用各种软件，用「智能判定」。</p>
    <div class="grid2">
      <div class="card">
        <h4>智能判定（默认）</h4>
        <p>按程序类型 + 浏览器标题关键词判断。Word、PDF、学习类网页都算学习；娱乐程序算分心。适合日常混合使用。</p>
      </div>
      <div class="card">
        <h4>聚焦模式</h4>
        <p>只认你锁定的<b>那一个窗口</b>。切到任何别的窗口（哪怕也是 Word）都算分心。适合「这一小时只读这一本书」。</p>
      </div>
    </div>
    <h3>怎么锁定</h3>
    <ul>
      <li><b>锁定刚才的窗口</b>：先在目标窗口点一下，再回主界面点这个按钮，最快。</li>
      <li><b>更换目标...</b>：弹出当前所有可见窗口列表，双击一行，或选中后点「锁定选中」。列表可「刷新列表」。</li>
      <li><b>清除聚焦</b>：取消锁定，回到不限制窗口的状态。</li>
    </ul>
    <div class="tip">
      <b>锁定的窗口关了怎么办？</b>状态会显示「目标已丢失」，守护暂停、不判定分心，也不会弹窗——它不会误以为你在玩。重新打开目标窗口，再点一次「锁定刚才的窗口」即可。
    </div>
  </section>

  <!-- 10 -->
  <section id="s10">
    <h2><span class="num">10</span>误判纠正</h2>
    <p class="lead">它认错了，你就当场教它一次，之后它自己记住。</p>
    <h3>这一刻算学习</h3>
    <p>发现它把某个正在看的东西判成分心时，点这个按钮，会弹出对话框，显示当前窗口的<b>标题</b>和<b>程序</b>，然后三选一：</p>
    <ul>
      <li><b>按这个程序放行（推荐，最稳）</b>：以后这个程序（如 Zotero、MarginNote）一律算学习。</li>
      <li><b>按标题关键词放行</b>：只放行标题里含某个词的窗口，适合浏览器里的特定页面。</li>
      <li><b>只放行这一次，不记规则</b>：本次不判分心，但不改变以后的判断。</li>
    </ul>
    <h3>管理规则</h3>
    <p>点「管理规则」可以看到已记住的所有规则（按钮左侧会显示「已记住 N 条规则」），选中后可删除。规则保存在配置文件里，重启后仍然有效。</p>
    <div class="tip">
      <b>弹窗上的「这是在学，记住它」是同一个功能。</b>被误弹时直接点它，等价于「按这个程序放行」并结束本次分心。
    </div>
  </section>

  <!-- 11 -->
  <section id="s11">
    <h2><span class="num">11</span>分心弹窗</h2>
    <p class="lead">屏幕中央、永远置顶、带提示音，只用两种方式消失。</p>
    <ul>
      <li>标题：<b>该回到学习了</b>；下面实时刷新「已分心 X 分 X 秒」和「当前在用：程序名」。</li>
      <li><b>继续学习</b>：结束本次分心，记录一次「拉回」。</li>
      <li><b>这是在学，记住它</b>：把它记成学习规则，并撤销本次分心计时。</li>
      <li>也可以直接<b>切回学习窗口</b>，弹窗会自动关闭。</li>
      <li>键盘：<span class="kbd">Enter</span> 或 <span class="kbd">Esc</span> 等同于「继续学习」。</li>
    </ul>
    <div class="warn">
      <b>弹窗存在期间，分心时长仍在累计。</b>它就是要让你看到这个数字在涨。切回学习窗口后计时立刻停止。
    </div>
  </section>

  <!-- 12 -->
  <section id="s12">
    <h2><span class="num">12</span>我的数据</h2>
    <p class="lead">底部点「我的数据」打开。这是所有历史记录的入口，也是唯一能改记录的地方。</p>

    <h3>顶部：统计范围与标签筛选</h3>
    <ul>
      <li><b>本周 / 本月 / 全部</b>：切换后，下面的汇总卡、图表、表格一起变，右上角显示当前日期范围。</li>
      <li><b>标签</b>下拉框：只看某个标签的记录，选「全部」取消筛选。它会同时作用于五张汇总卡、图表和表格。</li>
    </ul>

    <h3>五张汇总卡</h3>
    <table>
      <thead><tr><th>卡片</th><th>统计内容</th></tr></thead>
      <tbody>
        <tr><td>今日专注</td><td>今天所有记录的专注时长（始终是今天，不随范围切换；但受标签筛选影响）</td></tr>
        <tr><td>本周 / 本月 / 累计专注</td><td>当前范围内专注时长合计，随范围切换改名</td></tr>
        <tr><td>本周 / 本月 / 专注天数</td><td>当前范围内有记录的不同日期数</td></tr>
        <tr><td>本周 / 本月 / 完成番茄</td><td>当前范围内番茄个数合计</td></tr>
        <tr><td>本周 / 本月 / 累计分心</td><td>当前范围内分心时长合计</td></tr>
      </tbody>
    </table>

    <h3>图表</h3>
    <p>三档范围各有对应的横轴：<b>本周</b>是周一到周日七根柱；<b>本月</b>是每天一根；<b>全部</b>按月聚合，只画最近 12 个月。柱子<b>按标签堆叠</b>、用不同颜色区分，下方有图例。</p>

    <h3>表格</h3>
    <p>九列：日期、时段、标签、专注、守护、分心、番茄、备注、来源。跨过午夜的时间段会写成 <code>23:50-次日00:10</code>，不会看起来像倒着走。</p>
    <ul>
      <li><b>双击一行</b> → 编辑这条记录。</li>
      <li><b>＋ 新增记录</b> → 手动补录（日期、开始、结束、专注/守护/分心分钟数、番茄、备注、标签）。</li>
      <li><b>删除选中</b> → 二次确认后删除，不可恢复。</li>
      <li><b>导出</b> → 生成 <code>我的数据_YYYYMMDD.csv</code>，用 Excel 可以直接打开（已做公式注入防护）。</li>
    </ul>
    <div class="tip">
      <b>只有超过 15 秒的场次才会自动入库。</b>用 <code>--seconds</code> 自测产生的几秒会话不会污染你的历史记录。
    </div>
  </section>

  <!-- 13 -->
  <section id="s13">
    <h2><span class="num">13</span>设置、主题与语言</h2>
    <h3>设置小窗：七组，按需展开</h3>
    <p>点右上角 <b>设置</b>，弹出一个小窗，分七组：<b>判定</b>、<b>番茄</b>、<b>提醒</b>、<b>启动</b>、<b>界面</b>、<b>外观</b>（六套主题）、<b>隐私</b>（日志脱敏、轮转上限）。窗口带自己的标题栏，<b>可以拖到屏幕任意位置</b>，也能最小化，不会被钉死在某处。</p>
    <p>点组名展开 / 收起，收起时右侧会显示这组的当前值（例如「标准 · 已用时间」），不用逐个点开也知道现在是什么设置。<b>默认只展开「判定」</b>——它是「为什么会弹窗」的唯一解释入口；其余六组默认收起，可以同时展开多组，展开状态会记住。</p>
    <p>改了就生效并记住，没有「保存 / 完成」按钮。左下角「恢复默认设置」把所有设置还原成初始值，<b>不会清掉</b>界面语言、窗口尺寸、标签和你已经教给它的规则。</p>

    <h3>九项可以自己调的东西</h3>
    <table>
      <thead><tr><th>组</th><th>设置</th><th>作用</th><th>范围 · 默认</th></tr></thead>
      <tbody>
        <tr><td>判定</td><td>连续离开多久算分心</td><td>离开学习窗口持续多久才开始计分心</td><td>3 / 5 / 8 / 10 秒，或自定义 2–60 · 默认 5 秒</td></tr>
        <tr><td>判定</td><td>提醒冷却</td><td>可选：同一个窗口提醒过一次后，这段时间内不再弹窗</td><td>开 / 关 · 默认关（关 = 每次分心都弹）</td></tr>
        <tr><td>番茄</td><td>今日目标</td><td>今天想完成几个番茄，计时卡右侧显示 <code>2 / 4</code></td><td>0–20 · 默认 4，<code>0</code> = 不设目标</td></tr>
        <tr><td>提醒</td><td>提示音</td><td>分心提醒与番茄到点各响一声，可点「试听」</td><td>开 / 关 · 默认开</td></tr>
        <tr><td>启动</td><td>开始专注后最小化</td><td>点「开始专注」后自动收进任务栏，逼自己离开这个界面</td><td>开 / 关 · 默认关</td></tr>
        <tr><td>界面</td><td>字号</td><td>主窗文字三档；设置窗、我的数据、说明书不跟着放大</td><td>紧凑 / 标准 / 大 · 默认标准</td></tr>
        <tr><td>界面</td><td>时钟显示</td><td>大时钟显示本阶段已用时间，还是剩余时间</td><td>已用 / 剩余 · 默认已用</td></tr>
        <tr><td>外观</td><td>背景插画</td><td>内容区底下的主题插画，关掉回到纯色背景</td><td>开 / 关 · 默认开</td></tr>
        <tr><td>外观</td><td>卡片不透明度</td><td>卡片透出底图的多少，越低越融进插画</td><td>50%–100% · 默认 70%</td></tr>
      </tbody>
    </table>
    <div class="tip">
      <b>关于判定精度：</b>程序每 <b>2 秒</b>看一次前台窗口，这个间隔暂时没开放。所以选「3 秒」实际大约 <b>4 秒</b>才触发（第 2 秒还没到、第 4 秒才越过），选「5 秒」最准。想更灵敏得缩短检测间隔，代价是更费电，这一版先不做成选项。
    </div>
    <p><b>提醒冷却</b>是可选开关，默认<b>关</b>——默认每次分心都弹，不漏、不吞。打开后：同一个窗口提醒过一次，接下来的 N 分钟（默认 5 分钟，可 1–30）里不再弹窗。</p>
    <p>冷却只减少打扰，不改变事实：冷却期内在同一个窗口再分心，<b>不弹窗、不计数、不响铃</b>，但分心时长<b>照常累计</b>。「我的数据」里看到的分心分钟数不会因为冷却而少算。</p>
    <p><b>今日目标</b>只影响显示，不参与判定：计时卡右侧的番茄点会按目标画槽位，已达的用主色实心、未达的留空心，旁边显示 <code>2 / 4</code>。设成 0 就退回只显示「共 N 个」。</p>
    <h3>六套主题</h3>
    <p>在 <b>设置 → 外观</b> 里点一下就换，<b>立即生效并记住</b>，下次打开还是这套。深色主题下横幅会自动压暗，文字对比度按 WCAG 4.5:1 校准过。</p>
    <ul>
      <li><b>暖米白 · 番茄</b>：默认，偏纸感，白天看舒服</li>
      <li><b>纸灯 · 暖黄</b>：暖黄纸面、琥珀主色，压低蓝光，长时间读文献眼睛不干</li>
      <li><b>旧页 · 羊皮纸</b>：米黄偏棕、棕褐主色，像旧书页，夜里整理笔记更沉</li>
      <li><b>薄荷 · 清爽</b>：冷色、低饱和</li>
      <li><b>雾蓝 · 静谧</b>：更灰的蓝调</li>
      <li><b>夜读 · 深色</b>：晚上用，避免刺眼</li>
    </ul>
    <h3>整窗底图（主题插画）</h3>
    <p>每套主题配一张插画，画在内容区最底层，跟着主题换：暖米白是番茄在书桌上读书、暖黄是灯下堆着的书、羊皮纸是墨水瓶与羽毛笔、薄荷是窗台绿植、雾蓝是雨天捧咖啡、深色是月夜台灯。图按窗口宽度缩放、贴在下半部，<b>上沿慢慢淡进纸面</b>，看不出「一条带子」是从哪开始的。</p>
    <p>它<b>不占布局高度</b>：以前底部有一条 190 px 的书桌带，会把内容区压矮、逼你滚动；现在图是底图，<b>卡片浮在它上面</b>，卡片之间的缝隙里透出纸感和插画颜色。<b>滚到最下面</b>时，会露出完整的书桌那一角（番茄、台灯、植物）。</p>
    <p>卡片想更透还是更实，在 <b>设置 → 外观 → 卡片不透明度</b> 里拖：50%–100%，默认 <b>70%</b>。调低，卡片更融进插画；调高，文字更稳。拖的时候主窗立刻跟着变，松手记下。</p>
    <p>不想要插画，在 <b>设置 → 外观 → 背景插画</b> 里关掉，回到纯色背景。背景图打包在程序里，<b>不联网、不读外部文件</b>。</p>
    <p>窗口高度按<b>屏幕可用高度</b>（扣掉任务栏）封顶，<b>永远不会超出屏幕</b>；内容装不下时右侧出现一根<b>细滚动条</b>，鼠标滚轮也能滚，装得下时自动收起。</p>
    <h3>日志只记进程名（默认开启）</h3>
    <p>开启时，日志里的窗口标题统一写成 <code>[标题已隐藏]</code>，只保留程序名。你在处理尽调材料、论文时，文件名和当事人姓名不会以明文落盘。需要完整标题排查问题时，可以关掉它。</p>
    <h3>轮转上限</h3>
    <p>默认 <b>512 KB</b>，可调 64–8192 KB。任一日志超过上限就归档为 <code>.1</code>、<code>.2</code>、<code>.3</code>，保留最近三份，最老的一份丢弃——不会因为日志越来越大把磁盘塞满。</p>
    <h3>番茄钟和时长不在设置里</h3>
    <p>它们属于<b>计时</b>，所以放在计时卡下半部的浅色设置带：勾选「番茄钟周期」，右侧填专注 / 休息分钟。首屏就能改，不用开窗。两个框始终可以填、也可以点右侧箭头调，<b>回车或点走就生效并记住</b>（专注 1–120 分、休息 1–60 分，输超了会自动拉回边界）；番茄钟没勾选时改的值也会存下来，勾上就按新值倒数。</p>
    <h3>界面语言：顶栏那个地球图标</h3>
    <p>窗口右上角、设置左边那个带<b>地球图标</b>的按钮，显示当前语言（中文 / EN）。点开是两项「中文 / English」，都用各自母语写，当前项打勾。选完整个界面立即换成对应语言。</p>
    <p>即使界面是中文，不懂中文的人也能靠<b>地球图标 + EN</b> 猜到这里换语言——这是它放在最外层、不藏进设置的原因。</p>
    <ul>
      <li>切换是<b>整窗重建</b>：正在计的时、连续专注、番茄数、统计、标签全部保留，不会清零。</li>
      <li>「我的数据」「使用说明」这些子窗口会先关掉，切完重开即可看到新语言的版本。</li>
      <li>内置说明书有两份：中文 16 章全量版，英文为同样章节的完整英文版。</li>
      <li>新装英文版时，默认标签会给英文的 Thesis / Review / Reading / Diligence；你手动改过的标签不会被替换。</li>
    </ul>
  </section>

  <!-- 14 -->
  <section id="s14">
    <h2><span class="num">14</span>数据文件与备份</h2>
    <p class="lead">所有文件都在 <b>EXE 所在的那个文件夹</b>里，没有云端、没有隐藏目录。</p>
    <table>
      <thead><tr><th>文件</th><th>内容</th><th>要不要备份</th></tr></thead>
      <tbody>
        <tr><td><code>config.json</code></td><td>主题、标签、规则、窗口尺寸、隐私与日志设置</td><td>建议</td></tr>
        <tr><td><code>sessions.json</code></td><td>全部专注记录（我的数据界面读的就是它）</td><td><b>必须</b></td></tr>
        <tr><td><code>focus_log.csv</code></td><td>事件流水：开始/分心/弹窗/回归/放行</td><td>可选</td></tr>
        <tr><td><code>app.log</code></td><td>运行日志，状态栏那行提示的来源</td><td>不必</td></tr>
        <tr><td><code>error.log</code></td><td>只有出错时才生成，排查问题用</td><td>不必</td></tr>
      </tbody>
    </table>
    <h3>备份</h3>
    <p>把 <code>config.json</code>、<code>sessions.json</code>、<code>focus_log.csv</code> 三个文件复制到别处即可。恢复时放回原目录、覆盖同名文件，重启程序。</p>
    <div class="warn">
      <b>不要把 EXE 单独拷到桌面或 U 盘。</b>数据跟着 EXE 所在目录走，单独拷走 EXE 会变成一套空记录。要换位置，连上面几个文件一起搬；或者继续用桌面入口启动。
    </div>
    <h3>换电脑</h3>
    <p>把整个文件夹拷过去即可，不需要装 Python。程序是 64 位 Windows 可执行文件，Windows 8 及以上都能跑。</p>
  </section>

  <!-- 15 -->
  <section id="s15">
    <h2><span class="num">15</span>常见问题</h2>

    <div class="q">
      <h4>双击后好几秒才有窗口，是不是坏了？</h4>
      <p class="a">不是。单文件 EXE 每次启动都要把自己解压到临时目录，约 2–3 秒。期间没有任何界面是正常的。如果超过 10 秒还没反应，看同目录的 <code>error.log</code> 有没有新内容。</p>
    </div>

    <div class="q">
      <h4>刚点开始就一直说我分心？</h4>
      <p class="a">多半是它不认识你正在用的程序。点「这一刻算学习」→「按这个程序放行」；或者在分心弹窗上点「这是在学，记住它」。一次就够，以后都放行。看书场景建议直接切「聚焦模式」，锁定那一个窗口。</p>
    </div>

    <div class="q">
      <h4>看网课被判成玩？</h4>
      <p class="a">网课通常在浏览器里，标题不含「论文/课件/法条」这类词。把该网课页面记一次「按标题关键词放行」，或用「按这个程序放行」把整个浏览器放行——后者更省事，但浏览器里的娱乐内容也不再拦。</p>
    </div>

    <div class="q">
      <h4>为什么只切走一下没弹窗？</h4>
      <p class="a">阈值是连续 5 秒。不到 5 秒就切回来，只记一次「及时回归」，不弹窗。这是为了不打断「查个词就回来」的正常动作。</p>
    </div>

    <div class="q">
      <h4>番茄钟不走 / 看不到倒计时？</h4>
      <p class="a">先确认勾选了「番茄钟周期」，并且点过「开始专注」。暂停、临时放行期间，番茄钟和其它计时一起冻结，这是设计如此。</p>
    </div>

    <div class="q">
      <h4>时间怎么显示「次日」？</h4>
      <p class="a">这条记录跨过了午夜，比如 23:50 开始、00:10 结束。标「次日」是为了避免显示成 <code>23:50-00:10</code> 看起来像时间倒流。时长统计按实际秒数算，不受影响。</p>
    </div>

    <div class="q">
      <h4>能不能同时开两个？</h4>
      <p class="a">不能。程序有单实例保护，第二个会提示「已经有一个在运行」。这样可以避免两个进程同时弹窗、互相覆盖日志和规则。</p>
    </div>

    <div class="q">
      <h4>杀毒软件报毒？</h4>
      <p class="a">PyInstaller 打包的单文件程序常被误报（自解压行为像打包器）。加入信任即可。程序不联网、不截屏、不写注册表启动项，可以自行核对。</p>
    </div>

    <div class="q">
      <h4>想改 5 秒阈值？</h4>
      <p class="a">界面上没有入口。关闭程序后，用记事本打开 <code>config.json</code>，把 <code>"threshold": 5</code> 改成你想要的秒数，保存后重新打开。改坏了就删掉这个文件，程序会用默认值重建。</p>
    </div>

    <div class="q">
      <h4>关窗口时会弹「本次专注报告」吗？</h4>
      <p class="a">不会。点标题栏右上角的 ✕ 就是<b>静默退出</b>：本次的守护时长、累计专注、番茄数、分心次数直接写进 <code>sessions.json</code> 和日志，不弹任何提示。想回看就下次打开「我的数据」。不足 15 秒的会话不入库，避免误开误关把记录弄脏。</p>
    </div>
  </section>

  <!-- 16 -->
  <section id="s16">
    <h2><span class="num">16</span>版本与重新打包</h2>
    <p class="lead">当前版本 <b>1.2.0</b>，单文件 EXE，约 18.5 MB。这一版把插画从底部那条「书桌带」挪进窗口背景，卡片浮在图上、透出多少可以自己调（设置 → 外观）；「提醒冷却」改成开关、默认关；界面也重做了一轮，状态、时钟和主操作一屏放得下。</p>
    <h3>日常启动</h3>
    <p>双击桌面「专注守卫」；或直接运行程序目录里的 <code>FocusGuard.exe</code>。源码版入口 <code>start_focus_guard.bat</code> 仍然保留，作为备用（需要本机有 Python 3.10+，会自动跳过微软商店的假 python）。</p>
    <h3>自检</h3>
    <p>怀疑环境有问题时，在命令行跑 <code>python focus_guard.py --selftest</code>。它会在临时目录里检查主题色板、配置清洗、会话读写、跨午夜显示、CSV 转义、日志脱敏、判定逻辑和说明书解析，<b>不会碰你的真实数据</b>，最后打印「N 项通过」。</p>
    <h3>改了代码之后</h3>
    <p>双击程序目录里的 <code>build_exe.bat</code>。它会自动挑选可用的 Python 环境（优先项目内的 <code>.venv-build</code>），重新生成 <code>FocusGuard.exe</code> 并覆盖旧文件；构建失败时旧 EXE 保持不变。</p>
    <p>打包脚本会先调用 <code>tools/sync_manual.py</code>，把 <code>使用说明.html</code> 同步进 <code>manual.py</code>，所以改了说明也不怕忘记这一步。</p>
    <div class="tip">
      <b>说明书也打包进了 EXE。</b>正文存在 <code>manual.py</code> 里，和主程序一起编译；换电脑时只拷 <code>FocusGuard.exe</code> 也能在软件内查看。
    </div>
    <div class="tip">
      <b>打包环境与运行环境是分开的。</b>EXE 运行时完全不需要 Python；只有打包才需要 PyInstaller + Pillow，建议单独建一个虚拟环境。
    </div>
    <h3>开源仓库</h3>
    <p>源码以 MIT 许可证发布。仓库里<b>不含任何个人数据</b>：<code>config.json</code>、<code>sessions.json</code>、<code>focus_log.csv</code>、<code>app.log</code>、<code>error.log</code> 全部写进了 <code>.gitignore</code>，EXE 二进制走 Release 单独上传。</p>
    <hr>
    <p style="color:var(--faint);font-size:12.5px">专注守卫 1.2.0 · 本地运行 · 不截屏 · 不联网 · 数据全部保存在程序所在目录</p>
  </section>

  </div>
</main>

<button class="totop" id="toTop" aria-label="回到顶部">↑</button>

<script>
(function(){
  var root = document.documentElement;
  var btn = document.getElementById('themeBtn');
  var KEY = 'fg-doc-theme';
  function apply(t){
    root.setAttribute('data-theme', t);
    btn.textContent = t === 'dark' ? '切换亮色' : '切换暗色';
    try { localStorage.setItem(KEY, t); } catch(e){}
  }
  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch(e){}
  if (!saved){
    saved = window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
  }
  apply(saved);
  btn.addEventListener('click', function(){
    apply(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark');
  });

  var links = Array.prototype.slice.call(document.querySelectorAll('#toc a'));
  var map = {};
  links.forEach(function(a){ map[a.getAttribute('href').slice(1)] = a; });
  var secs = Array.prototype.slice.call(document.querySelectorAll('main section'));
  if ('IntersectionObserver' in window){
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        if (en.isIntersecting){
          links.forEach(function(a){ a.classList.remove('on'); });
          var a = map[en.target.id];
          if (a) a.classList.add('on');
        }
      });
    }, { rootMargin: '-15% 0px -70% 0px', threshold: 0 });
    secs.forEach(function(s){ io.observe(s); });
  }

  var side = document.getElementById('side');
  var menu = document.getElementById('menuBtn');
  menu.addEventListener('click', function(){ side.classList.toggle('open'); });
  links.forEach(function(a){
    a.addEventListener('click', function(){ side.classList.remove('open'); });
  });

  var top = document.getElementById('toTop');
  window.addEventListener('scroll', function(){
    if (window.scrollY > 600) top.classList.add('show');
    else top.classList.remove('show');
  }, { passive: true });
  top.addEventListener('click', function(){ window.scrollTo({ top: 0, behavior: 'smooth' }); });
})();
</script>
</body>
</html>
"""
