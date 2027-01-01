#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""V16: gameplay screen pass for FCX_Manager.html.

NOTE: this patch has already been applied to FCX_Manager.html. It documents the
change set; running it again fails on purpose because every anchor is consumed.

Implements the design brief:
  * the team-logo scoreboard is exactly as wide as the stadium frame
  * the right hand column holds two exact panels: MATCH INTELLIGENCE on top,
    THE DUGOUT below
  * the zoom and the cinematic view buttons are gone
  * the stadium name and the half label are gone
  * the player-names button joins the broadcast bar next to the sound toggle
  * a goal is shouted in Persian: گلللل!
"""
import io
import os

HTML = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'FCX_Manager.html')

with io.open(HTML, encoding='utf-8') as fh:
    html = fh.read()

orig_len = len(html)
changes = []


def sub(old, new, label, count=1):
    """Replace `old` exactly `count` times, asserting the anchor is unique."""
    global html
    n = html.count(old)
    if n != count:
        raise SystemExit('ANCHOR FAIL [%s]: expected %d occurrence(s), found %d' % (label, count, n))
    html = html.replace(old, new)
    changes.append(label)

sub(u"""    <div class="scoreboard" aria-label="نتیجه مسابقه">
      <div class="sbTeam"><div id="sbHomeCrest"></div><div><span class="teamVenue">میزبان</span><div class="nm" id="sbHomeName"></div></div></div>
      <div class="scoreCenter">
        <div class="sbScore" id="sbScore" aria-label="نتیجه میزبان و میهمان"><b id="sbHomeGoals">۰</b><span class="scoreSeparator">:</span><b id="sbAwayGoals">۰</b></div>
        <div class="scoreMeta"><span class="sbMin" id="sbMinute">۰:۰۰</span><span id="sbStatus">در حال برگزاری</span></div>
      </div>
      <div class="sbTeam"><div id="sbAwayCrest"></div><div><span class="teamVenue">میهمان</span><div class="nm" id="sbAwayName"></div></div></div>
    </div>
    <div class="matchStage">
    <div class="stageMain">
""",
    u"""    <div class="matchStage">
    <div class="stageMain">
    <div class="scoreboard" aria-label="نتیجه مسابقه">
      <div class="sbTeam"><div id="sbHomeCrest"></div><div><span class="teamVenue">میزبان</span><div class="nm" id="sbHomeName"></div></div></div>
      <div class="scoreCenter">
        <div class="sbScore" id="sbScore" aria-label="نتیجه میزبان و میهمان"><b id="sbHomeGoals">۰</b><span class="scoreSeparator">:</span><b id="sbAwayGoals">۰</b></div>
        <div class="scoreMeta"><span class="sbMin" id="sbMinute">۰:۰۰</span><span id="sbStatus">در حال برگزاری</span></div>
      </div>
      <div class="sbTeam"><div id="sbAwayCrest"></div><div><span class="teamVenue">میهمان</span><div class="nm" id="sbAwayName"></div></div></div>
    </div>
""",
    u"""move the scoreboard into the stadium column""")

sub(u"""    <div class="stadiumToolbar"><div><span class="liveDot"></span><b id="liveStadiumName">ورزشگاه</b><span class="stadiumMeta" id="liveMatchHalf">نیمه اول</span></div><div class="viewControls"><button class="viewBtn" id="namesBtn" onclick="togglePlayerNames(this)" aria-pressed="false">نام بازیکن‌ها</button><button class="viewBtn" id="pitchZoomBtn" onclick="togglePitchZoom()" aria-pressed="false">⊕ بزرگ‌نمایی</button><button class="viewBtn" id="stadiumFocusBtn" onclick="toggleStadiumFocus()" aria-pressed="false">⛶ نمای سینمایی</button></div></div>
""",
    u"""""",
    u"""drop the stadium toolbar (name, half label, zoom, cinematic)""")

sub(u"""<button class="viewBtn" id="soundBtn" onclick="toggleSound(this)">🔊 صدا روشن</button>""",
    u"""<button class="viewBtn" id="soundBtn" onclick="toggleSound(this)">🔊 صدا روشن</button><button class="viewBtn" id="namesBtn" onclick="togglePlayerNames(this)" aria-pressed="false">👤 نام بازیکن‌ها</button>""",
    u"""move the player-names button into the sound bar""")

sub(u"""<div class="goalBig hidden" id="goalBig" aria-hidden="true">GOAL!</div>""",
    u"""<div class="goalBig hidden" id="goalBig" aria-hidden="true">گلللل!</div>""",
    u"""persian goal shout""")

sub(u"""<span class="goalEyebrow">GOAL / گل</span>""",
    u"""<span class="goalEyebrow">گل</span>""",
    u"""persian goal eyebrow""")

sub(u"""      <aside class="managerConsole compactDugout">
        <div class="consoleHeading"><div><span class="eyebrow">THE DUGOUT</span><h3>نیمکت فرماندهی</h3><p>تصمیم تو، جریان مسابقه را عوض می‌کند.</p></div></div>
        <div class="dugBlock">
          <div class="dugLabel">رویکرد تیم</div>
          <div class="mentalBtns" id="mentalRow">
            <button class="mentalBtn mental5" data-mental="-8" onclick="setMental5(-8)" aria-pressed="false"><span>🛡</span><b>دفاعی</b><small>حفظ ساختار</small></button>
            <button class="mentalBtn mental5 on" data-mental="0" onclick="setMental5(0)" aria-pressed="true"><span>⚖</span><b>متعادل</b><small>کنترل جریان بازی</small></button>
            <button class="mentalBtn mental5" data-mental="9" onclick="setMental5(9)" aria-pressed="false"><span>⚡</span><b>هجومی</b><small>فشار برای گل</small></button>
          </div>
        </div>
        <div class="dugBlock">
          <div class="dugLabel">تنظیمات تاکتیک</div>
          <div class="tacControls">
            <label>سیستم بازی<select class="inp tacSel" id="liveFormationSel" onchange="setLiveFormation(this.value)"></select></label>
            <label>شدت پرس<select class="inp tacSel" id="enginePress" onchange="setTac('press',this.value)"><option value="1">پرس عادی</option><option value="3">پرس شدید</option></select></label>
            <label>سبک حمله<select class="inp tacSel" id="engineStyle" onchange="setTac('style',this.value)"><option value="0">پاس کوتاه</option><option value="1">بازی مستقیم</option></select></label>
          </div>
          <div class="tacticalFeedback" id="tacticalFeedback" role="status">⚖ تیم با رویکرد متعادل وارد زمین می‌شود.</div>
        </div>
        <div class="dugBlock">
          <div class="dugLabel">تعویض هوشمند <span id="subCount"></span></div>
          <div class="subCols"><div><h4>↗ خروج از زمین</h4><div id="subOutList" class="subList"></div></div><div><h4>↙ ورود به زمین</h4><div id="subInList" class="subList"></div></div></div>
          <button class="btn btnGreen" id="applySubBtn" onclick="applySub()" disabled>بازیکن خروجی و ورودی را انتخاب کن</button>
        </div>
      </aside>
    </div>
    <div class="matchGrid">
      <div class="matchInsights">
        <div class="insightHeading"><span class="eyebrow">MATCH INTELLIGENCE</span><h3>نبض مسابقه</h3></div>
        <div class="matchStatsBar card" style="padding:13px 16px;margin-bottom:12px">
      <div class="msRow"><span class="msLbl" style="width:150px">🎛️ مالکیت توپ: من ـ حریف</span><span class="msVal" id="msPossMe">۵۰٪</span><div class="barTrack"><div class="barFill" id="msPossFill" style="width:50%"></div></div><span class="msVal" id="msPossOpp">۵۰٪</span></div>
      <div class="msRow"><span class="msLbl" style="width:150px">🎯 شوت‌ها (من ـ حریف)</span><span class="msVal" id="msShots">۰ - ۰</span><span class="muted" style="font-size:12.5px">در چارچوب: <b id="msOn" style="color:#fff">۰ - ۰</b></span></div>
      <div class="msRow"><span class="msLbl" style="width:150px">🏳️ کرنر (من ـ حریف)</span><span class="msVal" id="msCorners">۰ - ۰</span><span class="muted" style="font-size:12.5px">خطا: <b id="msFouls" style="color:#fff">۰ - ۰</b></span></div>
      <div class="msRow"><span class="msLbl" style="width:150px">🎯 دقت پاس (من ـ حریف)</span><span class="msVal" id="msPass">۰٪ ـ ۰٪</span><span class="muted" style="font-size:12.5px">امید گلزنی: <b id="msXg" style="color:#fff">۰ - ۰</b></span></div>
      <div class="msRow"><span class="msLbl" style="width:150px">🟨 کارت (من ـ حریف)</span><span class="msVal" id="msCards">۰ - ۰</span><span class="muted" style="font-size:12.5px">سیو دروازه‌بان: <b id="msSaves" style="color:#fff">۰ - ۰</b></span></div>
      <div class="msRow"><span class="msLbl" style="width:150px">🚩 آفساید (من ـ حریف)</span><span class="msVal" id="msOffsides">۰ - ۰</span><span class="muted" style="font-size:12.5px">پاس: <b id="msPassCount" style="color:#fff">۰ - ۰</b></span></div>
      <div class="msRow" style="margin-bottom:0"><span class="msLbl" style="width:150px">⚔️ برتری بازی</span><div class="momTrack"><div id="momFill"></div></div><span class="muted" style="font-size:12px">حریف ↔ تو</span></div>
    </div>
        <div class="commHead"><span class="liveDot"></span> گزارش لحظه‌به‌لحظه</div><div class="commentary" id="commentary" role="log" aria-label="رویدادهای مسابقه"></div>
      </div>
    </div>
""",
    u"""    <div class="sideColumn">
      <section class="matchInsights" aria-label="MATCH INTELLIGENCE">
        <div class="insightHeading"><span class="eyebrow">MATCH INTELLIGENCE</span><h3>نبض مسابقه</h3></div>
        <div class="matchStatsBar card" style="padding:13px 16px;margin-bottom:12px">
      <div class="msRow"><span class="msLbl" style="width:150px">🎛️ مالکیت توپ: من ـ حریف</span><span class="msVal" id="msPossMe">۵۰٪</span><div class="barTrack"><div class="barFill" id="msPossFill" style="width:50%"></div></div><span class="msVal" id="msPossOpp">۵۰٪</span></div>
      <div class="msRow"><span class="msLbl" style="width:150px">🎯 شوت‌ها (من ـ حریف)</span><span class="msVal" id="msShots">۰ - ۰</span><span class="muted" style="font-size:12.5px">در چارچوب: <b id="msOn" style="color:#fff">۰ - ۰</b></span></div>
      <div class="msRow"><span class="msLbl" style="width:150px">🏳️ کرنر (من ـ حریف)</span><span class="msVal" id="msCorners">۰ - ۰</span><span class="muted" style="font-size:12.5px">خطا: <b id="msFouls" style="color:#fff">۰ - ۰</b></span></div>
      <div class="msRow"><span class="msLbl" style="width:150px">🎯 دقت پاس (من ـ حریف)</span><span class="msVal" id="msPass">۰٪ ـ ۰٪</span><span class="muted" style="font-size:12.5px">امید گلزنی: <b id="msXg" style="color:#fff">۰ - ۰</b></span></div>
      <div class="msRow"><span class="msLbl" style="width:150px">🟨 کارت (من ـ حریف)</span><span class="msVal" id="msCards">۰ - ۰</span><span class="muted" style="font-size:12.5px">سیو دروازه‌بان: <b id="msSaves" style="color:#fff">۰ - ۰</b></span></div>
      <div class="msRow"><span class="msLbl" style="width:150px">🚩 آفساید (من ـ حریف)</span><span class="msVal" id="msOffsides">۰ - ۰</span><span class="muted" style="font-size:12.5px">پاس: <b id="msPassCount" style="color:#fff">۰ - ۰</b></span></div>
      <div class="msRow" style="margin-bottom:0"><span class="msLbl" style="width:150px">⚔️ برتری بازی</span><div class="momTrack"><div id="momFill"></div></div><span class="muted" style="font-size:12px">حریف ↔ تو</span></div>
    </div>
        <div class="commHead"><span class="liveDot"></span> گزارش لحظه‌به‌لحظه</div><div class="commentary" id="commentary" role="log" aria-label="رویدادهای مسابقه"></div>
      </section>
      <aside class="managerConsole compactDugout">
        <div class="consoleHeading"><div><span class="eyebrow">THE DUGOUT</span><h3>نیمکت فرماندهی</h3><p>تصمیم تو، جریان مسابقه را عوض می‌کند.</p></div></div>
        <div class="dugBlock">
          <div class="dugLabel">رویکرد تیم</div>
          <div class="mentalBtns" id="mentalRow">
            <button class="mentalBtn mental5" data-mental="-8" onclick="setMental5(-8)" aria-pressed="false"><span>🛡</span><b>دفاعی</b><small>حفظ ساختار</small></button>
            <button class="mentalBtn mental5 on" data-mental="0" onclick="setMental5(0)" aria-pressed="true"><span>⚖</span><b>متعادل</b><small>کنترل جریان بازی</small></button>
            <button class="mentalBtn mental5" data-mental="9" onclick="setMental5(9)" aria-pressed="false"><span>⚡</span><b>هجومی</b><small>فشار برای گل</small></button>
          </div>
        </div>
        <div class="dugBlock">
          <div class="dugLabel">تنظیمات تاکتیک</div>
          <div class="tacControls">
            <label>سیستم بازی<select class="inp tacSel" id="liveFormationSel" onchange="setLiveFormation(this.value)"></select></label>
            <label>شدت پرس<select class="inp tacSel" id="enginePress" onchange="setTac('press',this.value)"><option value="1">پرس عادی</option><option value="3">پرس شدید</option></select></label>
            <label>سبک حمله<select class="inp tacSel" id="engineStyle" onchange="setTac('style',this.value)"><option value="0">پاس کوتاه</option><option value="1">بازی مستقیم</option></select></label>
          </div>
          <div class="tacticalFeedback" id="tacticalFeedback" role="status">⚖ تیم با رویکرد متعادل وارد زمین می‌شود.</div>
        </div>
        <div class="dugBlock">
          <div class="dugLabel">تعویض هوشمند <span id="subCount"></span></div>
          <div class="subCols"><div><h4>↗ خروج از زمین</h4><div id="subOutList" class="subList"></div></div><div><h4>↙ ورود به زمین</h4><div id="subInList" class="subList"></div></div></div>
          <button class="btn btnGreen" id="applySubBtn" onclick="applySub()" disabled>بازیکن خروجی و ورودی را انتخاب کن</button>
        </div>
      </aside>
    </div>
    </div>
""",
    u"""intelligence panel on top of the dugout, both in the right column""")

sub(u""" $('liveMatchHalf').textContent=e.done?'پایان مسابقه':e.half===1?'نیمهٔ اول':'نیمهٔ دوم';
""",
    u"""""",
    u"""drop the half label update""")

sub(u""" $('liveStadiumName').textContent=stadiumNameOf(teamById(fx.home));
""",
    u"""""",
    u"""drop the stadium name update""")

sub(u"""// Broadcast-only controls never reset or alter the match simulation.
function toggleStadiumFocus(){
 if(!M||M.finished)return;
 const overlay=$('matchOverlay'),on=overlay.classList.toggle('focusMode');
 $('stadiumFocusBtn').setAttribute('aria-pressed',String(on));
 $('stadiumFocusBtn').textContent=on?'⛶ بازگشت به مدیریت':'⛶ نمای سینمایی';
 overlay.scrollTo({top:0,behavior:'smooth'});
}
function togglePitchZoom(){
 if(!M||M.finished)return;
 const viewport=$('stadiumViewport'),on=viewport.classList.toggle('zoomed');
 $('pitchZoomBtn').setAttribute('aria-pressed',String(on));
 $('pitchZoomBtn').textContent=on?'⊖ نمای کامل':'⊕ بزرگ‌نمایی';
 requestAnimationFrame(()=>{viewport.scrollLeft=(viewport.scrollWidth-viewport.clientWidth)/2;if(M?.engine)M.engine.draw()});
}
function togglePlayerNames(btn){""",
    u"""// Broadcast-only controls never reset or alter the match simulation.
function togglePlayerNames(btn){""",
    u"""remove the zoom and cinematic toggles""")

sub(u"""function resetBroadcastView(){
 $('goalCelebration').classList.add('hidden');$('stadiumViewport').classList.remove('zoomed');$('matchOverlay').classList.remove('focusMode');
 for(const id of ['pitchZoomBtn','stadiumFocusBtn','namesBtn'])$(id).setAttribute('aria-pressed','false');
 $('pitchZoomBtn').textContent='⊕ بزرگ‌نمایی';$('stadiumFocusBtn').textContent='⛶ نمای سینمایی';
 $('tacticalFeedback').textContent='⚖ تیم با رویکرد متعادل وارد زمین می‌شود.';
}
""",
    u"""function resetBroadcastView(){
 $('goalCelebration').classList.add('hidden');
 $('namesBtn').setAttribute('aria-pressed','false');
 $('tacticalFeedback').textContent='⚖ تیم با رویکرد متعادل وارد زمین می‌شود.';
}
""",
    u"""clean the broadcast reset""")

sub(u""".stadiumViewport.zoomed #matchCanvas{width:145%}
""",
    u"""""",
    u"""drop the zoom css""")

sub(u"""#matchOverlay.focusMode .matchGrid,#matchOverlay.focusMode .matchTopline,#matchOverlay.focusMode .stadiumHint{display:none}#matchOverlay.focusMode .matchInner{max-width:1120px}#matchOverlay.focusMode .scoreboard{padding:10px 24px}#matchOverlay.focusMode .stadiumToolbar{margin-top:8px}#matchOverlay.focusMode #matchCanvas{max-height:76vh;object-fit:contain}#matchOverlay.focusMode .broadcastControls{margin-bottom:0}
""",
    u"""""",
    u"""drop the cinematic css""")

sub(u"""#matchOverlay.focusMode .matchStage{grid-template-columns:1fr}
#matchOverlay.focusMode .compactDugout{display:none}
""",
    u"""""",
    u"""drop the cinematic layout css""")

sub(u"""#matchOverlay .matchGrid{grid-template-columns:1fr!important}
""",
    u"""""",
    u"""drop the unused overlay grid css""")

sub(u""".stadiumToolbar{width:min(100%,940px,calc((100svh - 250px)*1.6));margin-inline:auto!important;display:flex;align-items:center;justify-content:space-between;gap:12px;margin:16px 2px 10px;font-size:12px;color:#d2dfe9}
""",
    u"""""",
    u"""drop the toolbar css""")

sub(u""".stadiumToolbar>div{display:flex;align-items:center;gap:10px;min-width:0}.stadiumMeta{color:#7e97aa;font-size:11px;border-right:1px solid #fff2;padding-right:12px}
""",
    u"""""",
    u"""drop the toolbar label css""")

sub(u"""/* ---------- 7) Live match: dugout on the right, shorter and tidier ---------- */
.matchStage{grid-template-columns:248px minmax(0,1fr)}
.matchStage>.stageMain{grid-column:2;grid-row:1}
.matchStage>.compactDugout{grid-column:1;grid-row:1}
@media(max-width:960px){
  .matchStage{grid-template-columns:minmax(0,1fr)}
  .matchStage>.stageMain,.matchStage>.compactDugout{grid-column:1;grid-row:auto}
}
#matchOverlay .compactDugout{padding:12px!important;border-radius:14px!important;max-height:calc(100vh - 24px);overflow-y:auto;top:12px}""",
    u"""/* ---------- 7) Live match: right column = intelligence on top, dugout below ---------- */
.matchStage{grid-template-columns:340px minmax(0,1fr);align-items:stretch}
.matchStage>.stageMain{grid-column:2;grid-row:1}
.matchStage>.sideColumn{grid-column:1;grid-row:1;display:grid;grid-template-rows:minmax(0,1fr) minmax(0,1fr);gap:14px;min-width:0;align-content:stretch}
.matchStage>.sideColumn>.matchInsights,.matchStage>.sideColumn>.compactDugout{min-height:0;overflow-y:auto;overscroll-behavior:contain}
/* The scoreboard lines up exactly with the stadium frame below it. */
#matchOverlay .scoreboard{width:min(100%,940px,calc((100svh - 250px)*1.6));margin-inline:auto}
#matchOverlay .sideColumn .matchInsights{padding:14px 16px!important;max-width:none;margin:0;border-radius:14px!important;display:flex;flex-direction:column}
#matchOverlay .sideColumn .matchInsights .commentary{height:auto;flex:1 1 auto;min-height:110px}
#matchOverlay .sideColumn .matchInsights .insightHeading h3{font-size:17px}
@media(max-width:960px){
  .matchStage{grid-template-columns:minmax(0,1fr)}
  .matchStage>.stageMain,.matchStage>.sideColumn{grid-column:1;grid-row:auto}
  .matchStage>.sideColumn{grid-template-rows:auto auto}
  .matchStage>.sideColumn>.matchInsights,.matchStage>.sideColumn>.compactDugout{overflow:visible}
}
#matchOverlay .compactDugout{padding:12px!important;border-radius:14px!important;max-height:none;overflow-y:auto}""",
    u"""right column layout css""")

sub(u"""direction:ltr;font-size:clamp(64px,11vw,150px);font-weight:900;letter-spacing:6px;color:#ffe08a;""",
    u"""direction:rtl;font-family:Tahoma,Arial,sans-serif;font-size:clamp(46px,7vw,104px);font-weight:900;letter-spacing:0;color:#ffe08a;""",
    u"""persian goal css""")

with io.open(HTML, 'w', encoding='utf-8') as fh:
    fh.write(html)

print('applied %d change groups (%d -> %d bytes)' % (len(changes), orig_len, len(html)))
for c in changes:
    print('  -', c)
