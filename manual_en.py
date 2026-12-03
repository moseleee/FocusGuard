# -*- coding: utf-8 -*-
"""English in-app guide (generated from guide_en.html by tools/sync_manual.py).

打包进 EXE 后由 manual.py / manual_en.py 提供，不依赖外部文件是否存在。
"""

MANUAL_TITLE_EN = "Focus Guard · Guide"

MANUAL_HTML_EN = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Focus Guard 1.2.0 · Guide</title>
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

<button class="menu-btn" id="menuBtn">Contents</button>

<aside class="side" id="side">
  <div class="brand">
    <div class="t">Focus Guard</div>
    <div class="s">GUIDE · ENGLISH</div>
  </div>
  <nav id="toc">
    <div class="grp">Getting started</div>
    <a href="#s1"><span class="n">01</span>Quick start</a>
    <a href="#s2"><span class="n">02</span>How it decides</a>
    <a href="#s3"><span class="n">03</span>The main window</a>
    <a href="#s4"><span class="n">04</span>Start, pause, resume</a>
    <div class="grp">Core features</div>
    <a href="#s5"><span class="n">05</span>Timer and session stats</a>
    <a href="#s6"><span class="n">06</span>Pomodoro cycles</a>
    <a href="#s7"><span class="n">07</span>Quick pause</a>
    <a href="#s8"><span class="n">08</span>Session tags</a>
    <a href="#s9"><span class="n">09</span>Smart vs focus mode</a>
    <a href="#s10"><span class="n">10</span>Fixing misjudgments</a>
    <a href="#s11"><span class="n">11</span>The popup</a>
    <div class="grp">Records and settings</div>
    <a href="#s12"><span class="n">12</span>My data</a>
    <a href="#s13"><span class="n">13</span>Settings, appearance, privacy</a>
    <a href="#s14"><span class="n">14</span>Data files and backups</a>
    <div class="grp">Other</div>
    <a href="#s15"><span class="n">15</span>FAQ</a>
    <a href="#s16"><span class="n">16</span>Version and building</a>
  </nav>
  <div class="side-foot">
    <button class="theme-btn" id="themeBtn">Light theme</button>
  </div>
</aside>

<main>
  <header class="hero">
    <div class="eyebrow">A local focus watchdog for Windows</div>
    <h1>Focus Guard — Guide</h1>
    <p>It does one thing: when you leave your study window for more than five seconds, it pulls you back. Everything runs on your machine — no screenshots, no OCR, no network, no upload.</p>
    <div class="meta">
      <span class="chip">Single-file Windows EXE</span>
      <span class="chip">Starts paused on purpose</span>
      <span class="chip">5-second threshold</span>
      <span class="chip">UI in Chinese and English</span>
      <span class="chip">v1.2.0 · 2026-12-03</span>
    </div>
  </header>

  <div class="wrap">

  <section id="s1">
    <h2><span class="num">01</span>Quick start</h2>
    <p class="lead">Three steps the first time; one click after that.</p>
    <ol class="steps">
      <li>Run <code>FocusGuard.exe</code> (or the desktop shortcut, if you made one).</li>
      <li>Open whatever you are studying — a paper, slides, a statute, a lecture — then come back and press the green <b>Start focus</b> button.</li>
      <li>Go and study. If you switch to another app for more than 5 seconds, a reminder appears in the centre of the screen. Press <b>Back to study</b> or just switch back to your study window.</li>
    </ol>
    <div class="tip">
      <b>The app starts paused.</b> Seeing “Paused” right after launch is normal — until you press Start, it does not time, judge or interrupt anything. This is deliberate so that starting your PC never triggers a popup.
    </div>
    <div class="warn">
      <b>First launch of the single-file EXE takes 2–3 seconds.</b> The program is unpacking itself; no window appears for a moment. If your antivirus flags it, choose “allow / trust” and run it again.
    </div>
  </section>

  <section id="s2">
    <h2><span class="num">02</span>How it decides</h2>
    <p class="lead">It never looks at your screen. It only asks “which window is in front right now?”</p>
    <p>Every 2 seconds it reads the process name and window title of the foreground window, then runs four layers of rules:</p>
    <table>
      <thead><tr><th>Layer</th><th>What it checks</th><th>Result</th></tr></thead>
      <tbody>
        <tr><td>0 · Validity</td><td>No window, lock screen, desktop, shell</td><td>Ignored — no timing, no popup</td></tr>
        <tr><td>1 · Itself</td><td>The app's own window (matched by process ID, which cannot be faked)</td><td>Exempt — it never scolds itself</td></tr>
        <tr><td>2 · Focus mode</td><td>Is this the window you locked?</td><td>Match = study, anything else = distraction</td></tr>
        <tr><td>3 · Your rules</td><td>Apps, paths or title keywords you saved via “This counts as study”</td><td>Match = study</td></tr>
        <tr><td>4 · Built-ins</td><td>Known study apps; for browsers and document readers only, course/reading keywords in the title</td><td>Match = study, otherwise distraction</td></tr>
      </tbody>
    </table>
    <p>Layer 4 deliberately applies content matching to browsers and readers only. Otherwise any program could rename its window to “lecture 3” and be treated as studying.</p>
  </section>

  <section id="s3">
    <h2><span class="num">03</span>The main window</h2>
    <p class="lead">Everything you need at a glance sits in the first screen — status, clock, the three numbers and one main button. The pomodoro timer sits right under the clock, because it <em>is</em> the timer's unit. Only low-frequency settings (theme, log privacy) live in the <b>Settings</b> popup.</p>
    <table>
      <thead><tr><th>Area</th><th>What it shows</th></tr></thead>
      <tbody>
        <tr><td>Header</td><td>App name and tagline; in the top-right corner a <b>language button</b> (globe icon + current language), then <b>Settings</b>, <b>My data</b> and <b>Guide</b>. There is no separate Exit button — the window's ✕ does that</td></tr>
        <tr><td>Hero card</td><td>Status pill (Paused / Watching / On break / Distracted), the focus streak, the big clock, and three numbers on the right: focus minutes, distracted minutes, reminders</td></tr>
        <tr><td>Action row</td><td>The one main button, “This counts as study”, and the tomato dots</td></tr>
        <tr><td>Timer band</td><td>Inside the same card, under the actions: the pomodoro switch plus the focus / break lengths. Cancelled when the pomodoro is off</td></tr>
        <tr><td>Info lines</td><td>The window being watched and the verdict — two small lines, no card around them</td></tr>
        <tr><td>Quick pause</td><td>5 / 10 / 15 / 30 minutes, a custom value, Start break and Resume now</td></tr>
        <tr><td>Session tag</td><td>The tag attached to this session's record; add, rename or delete tags</td></tr>
        <tr><td>Detection</td><td>Smart or focus mode, rule management, and the lock / change / clear buttons for the focus target</td></tr>
        <tr><td>Status bar</td><td>What just happened, how long the app has been running, the threshold and the version</td></tr>
      </tbody>
    </table>
  </section>

  <section id="s4">
    <h2><span class="num">04</span>Start, pause, resume</h2>
    <p class="lead">One button changes label depending on the state — it never starts a new session by accident.</p>
    <table>
      <thead><tr><th>Button says</th><th>Meaning</th><th>What pressing it does</th></tr></thead>
      <tbody>
        <tr><td><b>Start focus</b> (solid accent)</td><td>Never started</td><td>Starts timing and judging; state becomes “Watching”</td></tr>
        <tr><td><b>Pause</b> (grey)</td><td>Currently watching</td><td>Freezes every timer, stops judging and stops popups</td></tr>
        <tr><td><b>Resume</b> (solid accent)</td><td>Paused, session already started</td><td>Continues where it stopped — nothing is reset</td></tr>
        <tr><td><b>On break</b> (grey, disabled)</td><td>Quick pause is running</td><td>Ends by itself, or press “Resume now” to end early</td></tr>
      </tbody>
    </table>
    <p>Pausing freezes the clock, the streak and the distracted timer. Time spent paused is never counted as study time and never counted as distraction.</p>
    <div class="tip">While watching, the main button drops to <b>grey</b>. It still works — it just stops competing for attention. Pausing should be a decision, not a reflex.</div>
    <div class="tip">Closing the window writes the session to <code>sessions.json</code> silently — there is no “here is your report” dialog. Sessions shorter than 15 seconds are not saved at all.</div>
  </section>

  <section id="s5">
    <h2><span class="num">05</span>Timer and session stats</h2>
    <p class="lead">The big number is the one thing to glance at.</p>
    <table>
      <thead><tr><th>Item</th><th>Meaning</th></tr></thead>
      <tbody>
        <tr><td>Big clock</td><td>With pomodoro off: how long you have been continuously focused. Paused, it freezes and turns grey.</td></tr>
        <tr><td>Focus streak</td><td>Length of the current uninterrupted study stretch. Leaving to another app resets it.</td></tr>
        <tr><td>Session total</td><td>All study time in this run, summed across interruptions.</td></tr>
        <tr><td>Tomatoes</td><td>Completed pomodoro units. With cycles off, every full 25-minute streak still counts as one.</td></tr>
        <tr><td>This session</td><td>Popups shown, times you came back before the threshold, total distracted time, running time.</td></tr>
      </tbody>
    </table>
  </section>

  <section id="s6">
    <h2><span class="num">06</span>Pomodoro cycles</h2>
    <p class="lead">Off by default. Turn it on when you want the app to tell you when to rest.</p>
    <p>Tick <b>Pomodoro cycles</b>, then set the focus and break lengths (defaults 25 and 5 minutes).</p>
    <ul>
      <li>When a focus block ends: a beep, a small notice, one tomato is added, and the break starts.</li>
      <li>During the break nothing is judged as distraction — you are allowed to wander.</li>
      <li>When the break ends, another beep and the next focus block starts automatically.</li>
      <li>The countdown follows wall-clock time, so it keeps ticking even if you are reading in another window.</li>
    </ul>
    <div class="warn">The pomodoro only advances while the watchdog is running. Pressing Pause freezes it too.</div>
  </section>

  <section id="s7">
    <h2><span class="num">07</span>Quick pause</h2>
    <p class="lead">For a phone call, a glass of water, or a delivery at the door.</p>
    <p>Press 5 / 10 / 15 / 30 minutes, or type any number between 1 and 180 and press <b>Pause now</b>. While it runs:</p>
    <ul>
      <li>Nothing is judged and no popup appears.</li>
      <li>The status card shows the remaining time.</li>
      <li>It resumes by itself when the time is up, or press <b>Resume now</b> to end it early.</li>
    </ul>
    <div class="tip">Quick pause does not reset your session. Your streak and totals continue from where they were.</div>
  </section>

  <section id="s8">
    <h2><span class="num">08</span>Session tags</h2>
    <p class="lead">Tag what you are working on so that “My data” can be filtered later.</p>
    <p>Click a tag chip to select it (a dot marks the selected one). <b>+ New tag</b> adds one, <b>Manage tags</b> opens a list where you can add, rename or delete.</p>
    <ul>
      <li>Up to 30 tags, each up to 16 characters.</li>
      <li>Deleting a tag only removes it from the picker — records that already carry it keep it.</li>
      <li>Renaming a tag also renames it on existing records.</li>
      <li>A fresh English install starts with Thesis / Review / Reading / Diligence.</li>
    </ul>
  </section>

  <section id="s9">
    <h2><span class="num">09</span>Smart vs focus mode</h2>
    <p class="lead">Smart mode guesses; focus mode obeys.</p>
    <div class="grid2">
      <div class="card">
        <h3>Smart (default)</h3>
        <p>Judges by app and, for browsers and readers, by title content. Convenient, but it can be wrong — that is what “This counts as study” is for.</p>
      </div>
      <div class="card">
        <h3>Focus mode</h3>
        <p>You lock one window. Anything else counts as distraction. If that window closes, the watchdog pauses and tells you instead of spamming you.</p>
      </div>
    </div>
    <p>To lock a target: stay on the window for a few seconds, then press <b>Lock last window</b>; or press <b>Change…</b> and pick from the list of visible windows. <b>Clear</b> returns to smart mode.</p>
  </section>

  <section id="s10">
    <h2><span class="num">10</span>Fixing misjudgments</h2>
    <p class="lead">When it is wrong, teach it — once.</p>
    <p>Open the window you are actually studying from, then press <b>This counts as study</b>. Choose one of:</p>
    <table>
      <thead><tr><th>Option</th><th>When to use it</th></tr></thead>
      <tbody>
        <tr><td>Allow this app</td><td>Recommended. Any window of this program is treated as study from now on.</td></tr>
        <tr><td>Allow by title keyword</td><td>For one specific site or document inside a browser. You can edit the keyword.</td></tr>
        <tr><td>Allow this once</td><td>No rule is saved; only the current round is reclassified.</td></tr>
      </tbody>
    </table>
    <p><b>Rules</b> lists everything you have saved and lets you delete entries one by one. The rule count is shown next to the button.</p>
    <div class="tip">A rule made from the popup itself (“This is study — remember it”) does both things at once: saves the rule and closes the popup.</div>
  </section>

  <section id="s11">
    <h2><span class="num">11</span>The popup</h2>
    <p class="lead">After 5 seconds away from studying, a red card appears on top of everything.</p>
    <p>It shows how long you have been away and which app you are in. Three ways out:</p>
    <ul>
      <li><b>Back to study</b> — ends this round of distraction and records it.</li>
      <li><b>This is study — remember it</b> — reclassifies the round and saves a rule for that app.</li>
      <li>Simply switching back to your study window — the popup closes itself.</li>
    </ul>
    <p>Enter and Esc both mean “back to study”. The elapsed counter on the popup keeps running while it is open.</p>
  </section>

  <section id="s12">
    <h2><span class="num">12</span>My data</h2>
    <p class="lead">Every session, plus a chart, plus editing.</p>
    <p>The toolbar switches the range (<b>This week / This month / All</b>) and filters by tag. Five cards summarise the range; the chart stacks study time by tag; the table lists every record.</p>
    <table>
      <thead><tr><th>Column</th><th>Meaning</th></tr></thead>
      <tbody>
        <tr><td>Date / Time</td><td>When the session started and ended. Cross-midnight sessions are shown as “23:50→next day 00:10”.</td></tr>
        <tr><td>Tag</td><td>The session tag, if one was selected.</td></tr>
        <tr><td>Focus / Watch</td><td>Study time versus total time with the watchdog running.</td></tr>
        <tr><td>Distracted</td><td>Total time judged as distraction in that session.</td></tr>
        <tr><td>Tomatoes / Note / Source</td><td>Pomodoro count, your note, and whether the record was automatic or added by hand.</td></tr>
      </tbody>
    </table>
    <ul>
      <li><b>+ New record</b> and <b>Edit</b> open the same form; double-clicking a row also edits it.</li>
      <li><b>Delete</b> asks first and cannot be undone.</li>
      <li><b>Export CSV</b> writes <code>focus_data_YYYYMMDD.csv</code> next to the program, with a BOM so Excel opens it correctly.</li>
    </ul>
  </section>

  <section id="s13">
    <h2><span class="num">13</span>Settings, appearance, privacy</h2>
    <p class="lead">Settings come in two places that match what they affect: the <b>pomodoro lengths</b> (a timer unit) live in the timer card; everything else — <b>detection</b>, <b>alerts</b>, <b>startup</b>, <b>interface</b>, <b>appearance</b> and <b>log privacy</b> — lives in the small <b>Settings</b> window in the top-right corner.</p>
    <p><b>Settings window</b> — click <b>Settings</b> and a small window opens with seven groups: <b>Detection</b>, <b>Pomodoro</b>, <b>Alerts</b>, <b>Startup</b>, <b>Interface</b>, <b>Appearance</b> (the six themes) and <b>Privacy</b> (log titles, rotation limit). It has its own title bar and <b>can be dragged anywhere on screen</b>, including over the main window; it is not pinned to a corner. Click a group name to expand or collapse it; a collapsed group shows its current value on the right (e.g. “Standard · Elapsed”), so you do not have to open it to know where things stand. Only <b>Detection</b> starts expanded — it is the one place that explains why a popup appeared. Several groups can be open at once, and that state is remembered. Everything applies immediately — there is no Save or Done button. <b>Restore defaults</b> (bottom left) resets these settings without touching your language, window size, tags or the rules you have taught it.</p>

    <table>
      <thead><tr><th>Group</th><th>Setting</th><th>What it does</th><th>Range · default</th></tr></thead>
      <tbody>
        <tr><td>Detection</td><td>Distraction after</td><td>How long you must be away from the study window before it counts as distraction</td><td>3 / 5 / 8 / 10 s, or custom 2–60 · default 5 s</td></tr>
        <tr><td>Detection</td><td>Cooldown</td><td>Optional: after one popup, the same window stays quiet for this long</td><td>on / off · default off (off = alert every time)</td></tr>
        <tr><td>Pomodoro</td><td>Daily goal</td><td>How many pomodoros you aim for today; the timer card shows <code>2 / 4</code></td><td>0–20 · default 4, <code>0</code> = no goal</td></tr>
        <tr><td>Alerts</td><td>Sound</td><td>One beep on a distraction nudge and one at the end of a pomodoro; “Preview” plays it</td><td>on / off · default on</td></tr>
        <tr><td>Startup</td><td>Minimize after start</td><td>Hitting Start focus sends the window to the taskbar, so you leave it and get to work</td><td>on / off · default off</td></tr>
        <tr><td>Interface</td><td>Font size</td><td>Three sizes for the main window only; the settings window, My data and the guide keep their own size</td><td>Compact / Standard / Large · default Standard</td></tr>
        <tr><td>Interface</td><td>Clock</td><td>Whether the big clock counts up (elapsed) or down (remaining) within a pomodoro phase</td><td>Elapsed / Remaining · default Elapsed</td></tr>
        <tr><td>Appearance</td><td>Backdrop art</td><td>Theme illustration behind the content, off returns to a plain background</td><td>on / off · default on</td></tr>
        <tr><td>Appearance</td><td>Card opacity</td><td>How much of the backdrop shows through the cards; lower = more see-through</td><td>50%–100% · default 70%</td></tr>
      </tbody>
    </table>

    <p><b>How precise is detection?</b> The app reads the foreground window every <b>2 seconds</b>; that interval is not configurable yet. So a 3-second setting actually fires at about <b>4 seconds</b> (the 2-second check has not crossed it, the 4-second one has), while 5 seconds is exact. A shorter interval would be more responsive but cost more battery.</p>
    <p><b>Cooldown</b> is optional and <b>off</b> by default, so every distraction raises a popup. Switch it on and the same window goes quiet for the next N minutes (5 by default, 1–30) after one popup.</p>
    <p>Cooldown only reduces interruptions; it never changes the record. Within the cooldown, another distraction in the same window raises no popup, no count and no sound, but the distracted time still accrues — the minutes in My data stay honest.</p>
    <p><b>Theme</b> — six palettes: Warm, Amber, Parchment, Mint, Blue, Night. <b>Amber</b> is a low-blue warm paper with an amber accent, easier on the eyes for long reading sessions; <b>Parchment</b> is older and deeper, sepia on aged paper. Switching never touches your data.</p>
    <p><b>Backdrop art</b> — each theme carries one illustration, drawn underneath the content: a tomato reading at a desk on Warm, a lamp over stacked books on Amber, an inkwell and quill on Parchment, a plant on the windowsill on Mint, a rainy window with coffee on Blue, a moonlit desk on Night. It is scaled to the window width and sits in the lower half, its top edge fading into the paper, so there is no hard strip line. It <b>takes no layout height</b> (the old 190 px desk strip used to squeeze the content and force scrolling): the cards float above it and its paper texture shows through the gaps. Scroll to the bottom and the whole desk corner appears — tomato, lamp, plant.</p>
    <p>The cards themselves can be dialled in under <b>Settings → Appearance → Card opacity</b>: 50%–100%, default <b>70%</b>. Lower blends the cards into the illustration; higher keeps the text crisp. The main window follows while you drag. Turn the illustration off under <b>Backdrop art</b> to return to a plain background; the images ship inside the program and nothing is read from disk.</p>
    <p>When the content does not fit at once, a <b>slim scrollbar</b> appears on the right and the mouse wheel works too; it hides itself when everything fits. Window height is capped at the <b>available screen height</b> (minus the taskbar), so the window <b>never runs off screen</b>.</p>
    <p><b>Language</b> — the globe button in the header. It shows the current language (中文 / EN) and opens a two-item menu written in each language's own words, with a tick on the active one. The window rebuilds itself in place; timers, verdicts, tags and statistics survive the switch. Settings reopens in the new language if it was open.</p>
    <p><b>Pomodoro</b> — not in Settings. Tick “Pomodoro cycles” in the timer band, then set the focus / break minutes. Both boxes stay editable whether or not the pomodoro is on: type a number, use the arrows, or press Enter — it applies and is remembered right away (focus 1–120 min, break 1–60 min; out-of-range input snaps back to the limit). Values set while the pomodoro is off are kept and used once you tick it. With it off the hint reads “Timer only”.</p>
    <p><b>Log privacy</b> — when “Log process name only” is ticked (the default), window titles are written to the log as <code>[title hidden]</code>. Only the process name is kept. Turn it off only if you do not mind document names landing in <code>focus_log.csv</code>.</p>
    <p><b>Rotation</b> — when a log passes the size limit (512 KB by default), it is archived as <code>.1</code>, <code>.2</code>, <code>.3</code> instead of being deleted, so today's data is never lost.</p>
  </section>

  <section id="s14">
    <h2><span class="num">14</span>Data files and backups</h2>
    <p class="lead">Everything lives next to the EXE. Copying that folder copies your history.</p>
    <table>
      <thead><tr><th>File</th><th>Contents</th><th>Back up?</th></tr></thead>
      <tbody>
        <tr><td><code>config.json</code></td><td>Theme, language, tags, rules, window size, privacy and log settings</td><td>Recommended</td></tr>
        <tr><td><code>sessions.json</code></td><td>All focus records — this is what “My data” reads</td><td><b>Yes</b></td></tr>
        <tr><td><code>focus_log.csv</code></td><td>Event stream: start / distraction / popup / return / pause</td><td>Optional</td></tr>
        <tr><td><code>app.log</code></td><td>Run log, the source of the status line</td><td>Not needed</td></tr>
        <tr><td><code>error.log</code></td><td>Uncaught exceptions; look here if it crashes on start</td><td>Not needed</td></tr>
      </tbody>
    </table>
    <div class="warn">If the program folder is read-only (for example under <code>Program Files</code>), data is written to <code>%LOCALAPPDATA%/FocusGuard</code> instead. Put the EXE in a writable folder to keep everything together.</div>
  </section>

  <section id="s15">
    <h2><span class="num">15</span>FAQ</h2>

    <div class="q">
      <h4>It says “Paused” and nothing happens.</h4>
      <div class="a">That is the default state. Press <b>Start focus</b>. The app never starts judging on its own.</div>
    </div>
    <div class="q">
      <h4>I watched a lecture on a website and it called it a distraction.</h4>
      <div class="a">Content matching only recognises known keywords. Press <b>This counts as study</b> while on that page and choose “allow by title keyword”.</div>
    </div>
    <div class="q">
      <h4>Can it tell whether I am watching a course or a drama on the same site?</h4>
      <div class="a">Not reliably — it only sees the window title. That is a deliberate limit of a tool that never looks at your screen. Use the correction button; it remembers.</div>
    </div>
    <div class="q">
      <h4>Does it send anything over the network?</h4>
      <div class="a">No. There is no network code at all: no telemetry, no update check, no account.</div>
    </div>
    <div class="q">
      <h4>Where did my records go after I moved the EXE?</h4>
      <div class="a">They stayed in the old folder. Copy <code>config.json</code> and <code>sessions.json</code> next to the new EXE.</div>
    </div>
    <div class="q">
      <h4>Two copies are running and the second one closes immediately.</h4>
      <div class="a">By design: a named mutex allows one instance. Check the taskbar for the window already open.</div>
    </div>
    <div class="q">
      <h4>My antivirus complains about the single-file EXE.</h4>
      <div class="a">PyInstaller one-file builds are often flagged heuristically. Build it yourself from source (next section) if you prefer.</div>
    </div>
  </section>

  <section id="s16">
    <h2><span class="num">16</span>Version and building</h2>
    <p class="lead">1.2.0 — the illustration now sits behind the whole window instead of in a strip at the bottom: cards float on it and you can choose how much it shows through (<b>Settings → Appearance</b>). Alert cooldown became a switch and is <b>off by default</b>. The layout was also rebuilt so status, clock and the main action fit on one screen. Your config, records and tags are read as before — nothing to re-set.</p>
    <p>Run from source:</p>
    <ul>
      <li><code>python focus_guard.py</code> — GUI (use <code>pythonw.exe</code> on Windows for no console)</li>
      <li><code>python focus_guard.py --selftest</code> — self-checks in a temporary folder; your data is never touched</li>
      <li><code>python focus_guard.py --seconds 30</code> — run for 30 seconds then exit quietly</li>
    </ul>
    <p>Build the EXE with <code>build_exe.bat</code>, or manually:</p>
    <ul>
      <li><code>pip install pyinstaller pillow</code></li>
      <li><code>pyinstaller --onefile --windowed --name FocusGuard --icon focus_guard.ico --add-data "assets;assets" --hidden-import manual --hidden-import manual_en --hidden-import i18n focus_guard.py</code></li>
    </ul>
    <div class="tip">The in-app guide and this HTML file are generated from the same source by <code>tools/sync_manual.py</code>. Edit the HTML, run the script, then rebuild — otherwise the two drift apart.</div>
  </section>

  </div>
</main>

<button class="totop" id="toTop" aria-label="Back to top">↑</button>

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
