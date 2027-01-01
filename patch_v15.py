#!/usr/bin/env python3
"""V15: UI refinement pass for FCX_Manager.html.

NOTE: this patch has already been applied to FCX_Manager.html. It is kept as the
documented record of the v15 change set; running it again fails on purpose,
because every anchor it replaces has been consumed.

Implements the design brief:
  * dashboard  : compact team-status card, roomy club/league news panel
  * squad/transfers : drop the AI-made photo backdrops
  * player cards: 90+ players get a purple card, the "?" placeholder is gone
  * formation  : suggested systems in one single, larger row above the pitch
  * transfers  : new high-quality artwork instead of the big low-quality photo
  * stadium    : smaller preview, tidy customisation panels, no dropdowns
  * career     : compact, organised and better looking manager record
  * gameplay   : real home/away kits for every club, prettier kits, dugout on the right
"""
import io
import os
import sys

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


def slice_replace(start, end, new, label):
    """Replace everything between the `start` and `end` markers with `new`."""
    global html
    s = html.find(start)
    if s < 0:
        raise SystemExit('SLICE FAIL [%s]: start marker not found' % label)
    e = html.find(end, s)
    if e < 0:
        raise SystemExit('SLICE FAIL [%s]: end marker not found' % label)
    html = html[:s] + new + html[e:]
    changes.append(label)


# ------------------------------------------------------------------
# 1) CSS — new refinement block appended at the end of the stylesheet
# ------------------------------------------------------------------
V15_CSS = u"""
/* ================================================================
   v15 — refinement pass: compact dashboard, real kits, tidy panels
   ================================================================ */

/* ---------- 1) Dashboard: short team status, roomy club/league news ---------- */
#sec-dashboard .dashSide{gap:12px}
#sec-dashboard .statusCard{flex:0 0 auto;padding:11px 16px}
#sec-dashboard .statusCard h3{margin-bottom:6px;font-size:15px}
#sec-dashboard .ringRow{gap:6px;margin:0}
#sec-dashboard .ring{max-width:42px}
#sec-dashboard .ringItem{font-size:10px;gap:2px;line-height:1.25}
#sec-dashboard .ring b{font-size:11.5px}
#sec-dashboard .statusFoot{margin-top:8px;padding-top:7px;font-size:11px;line-height:1.6}
#sec-dashboard .newsCard{flex:0 1 auto;display:flex;flex-direction:column;min-height:0;padding:11px 16px}
#sec-dashboard .newsCard h3{margin-bottom:7px;font-size:14px}
#sec-dashboard .newsScroll{flex:1 1 auto;min-height:88px;max-height:158px;overflow-y:auto;overflow-x:hidden;display:flex;flex-direction:column;gap:6px;padding-left:4px}
#sec-dashboard .newsScroll::-webkit-scrollbar{width:6px;height:6px}
#sec-dashboard .newsScroll::-webkit-scrollbar-thumb{background:#2c4a37;border-radius:99px}
#sec-dashboard .newsRow{display:flex;gap:8px;align-items:flex-start;font-size:12.5px;line-height:1.6;color:#dbe9e0;background:rgba(0,0,0,.24);border-right:3px solid var(--gold);border-radius:9px;padding:6px 10px}
#sec-dashboard .newsRow .nw{flex:0 0 auto;color:var(--gold2);font-weight:bold;font-size:10.5px;padding-top:1px;white-space:nowrap}
#sec-dashboard .newsRow .nx{min-width:0}

/* ---------- 2) No AI-made photo backdrops ---------- */
.sectionVisual.noPhoto{min-height:156px;background:
  radial-gradient(620px 240px at 8% 118%,rgba(46,229,122,.22),transparent 66%),
  radial-gradient(540px 220px at 94% -18%,rgba(77,163,255,.22),transparent 62%),
  repeating-linear-gradient(118deg,rgba(255,255,255,.035) 0 2px,transparent 2px 18px),
  linear-gradient(140deg,#0a1e29,#0e2b3a 55%,#08151d)}
.sectionVisual.noPhoto::after{background:linear-gradient(270deg,#06141cf2 0%,#0a1b23d6 38%,#0b172588 82%)}
#sec-transfers.marketPage{background:
  linear-gradient(180deg,rgba(6,18,27,.78) 0%,rgba(8,25,36,.86) 45%,rgba(5,14,21,.94) 100%),
  radial-gradient(760px 320px at 92% -10%,rgba(245,197,66,.13),transparent 62%),
  url('assets/images/transfer-market-bg-v2.jpg') center/cover no-repeat;
  background-color:#0a1c27}
#sec-transfers.marketPage .card{background:rgba(6,16,24,.88)}

/* ---------- 3) Player cards: 98+ = legendary red, 90+ = purple, readable text everywhere ---------- */
.plainFace{background:transparent!important;box-shadow:none!important}
.plainFace>svg{background:transparent}
/* A player with a real photo shows only the photo – no generated viewbox behind it. */
.photoFace{background:transparent!important}
.photoFace .fallbackFace{display:none;width:100%;height:100%}
.photoFace .fallbackFace>svg{height:100%;width:auto;display:block}
.photoFace.noPhoto .fallbackFace{display:block}
.pcard .fcName{color:#fff;text-shadow:0 2px 8px rgba(0,0,0,.5)}
.pcard .fcTier{color:rgba(255,255,255,.82)}
.pcard .pcStats{color:rgba(255,255,255,.94)}
.pcard.tierLegend{background:linear-gradient(160deg,#ffe9e9 0%,#ffb0b0 14%,#f43f5e 42%,#b91c1c 72%,#4a0409 100%);color:#fff}
.pcard.tierLegend .fcRating{color:#3d0207}
.pcard.tierLegend .fcPos{background:rgba(61,2,7,.84);color:#ffe4e6}
.pcard.tierLegend .fcCrest{filter:drop-shadow(0 2px 5px rgba(0,0,0,.5))}
.pcard.tierIcon{background:linear-gradient(160deg,#f3eaff 0%,#cbaaff 16%,#8b5cf6 44%,#5b21b6 76%,#2b0f52 100%);color:#fff}
.pcard.tierIcon .fcRating{color:#2b0f52}
.pcard.tierIcon .fcPos{background:rgba(43,15,82,.86);color:#f3eaff}
.pcard.tierIcon .fcCrest{filter:drop-shadow(0 2px 5px rgba(0,0,0,.55))}
.pcard.tierElite{background:linear-gradient(160deg,#e6faff 0%,#a5e8fb 18%,#38bdf8 45%,#0369a1 78%,#08304a 100%);color:#fff}
.pcard.tierElite .fcRating{color:#06283c}
.pcard.tierElite .fcPos{background:rgba(6,40,60,.86);color:#e6faff}
.pcard.tierElite .fcCrest{filter:drop-shadow(0 2px 5px rgba(0,0,0,.5))}
.pcard.tierGold .fcRating{color:#3a2704}
.pcard.tierGold .fcPos{background:rgba(58,39,4,.8);color:#ffe9a8}
.pcard.tierSilver .fcRating{color:#1a2030}
.pcard.tierSilver .fcPos{background:rgba(26,32,48,.8);color:#e8eef8}
.pcard.tierBronze .fcRating{color:#3d1c05}
.pcard.tierBronze .fcPos{background:rgba(61,28,5,.8);color:#ffd9b0}

/* ---------- 4) Formation: every suggested system in one compact row ---------- */
#tacticBtns{display:flex;flex-wrap:nowrap;gap:7px;overflow-x:auto;scrollbar-width:thin;padding:3px 2px 8px;margin-bottom:12px}
#tacticBtns::-webkit-scrollbar{height:6px}
#tacticBtns::-webkit-scrollbar-thumb{background:#2c4a37;border-radius:99px}
#tacticBtns .tacCard{flex:0 0 92px;width:92px;padding:5px 4px 6px;border-radius:11px;gap:3px}
#tacticBtns .tacCard b{font-size:13px;letter-spacing:.2px}
#tacticBtns .tacCard small{font-size:9px;line-height:1.2}
#tacticBtns .miniPitch{aspect-ratio:5/4;border-radius:6px}
#tacticBtns .miniPitch::before{inset:3px}
#tacticBtns .miniPitch i{width:5px;height:5px;margin:-2.5px 0 0 -2.5px;box-shadow:0 0 0 1px #0007}

/* ---------- 5) Stadium page: smaller preview, tidy panels, no dropdowns ---------- */
#stadiumPreview.stadiumFrame{width:100%!important;max-width:680px;padding:0!important;margin-inline:auto;border-radius:14px}
.stadiumCust{display:grid;grid-template-columns:repeat(auto-fit,minmax(236px,1fr));gap:12px;margin-top:14px}
.custPanel{background:rgba(0,0,0,.24);border:1px solid var(--line);border-radius:15px;padding:11px 13px;min-width:0}
.custPanel h4{font-size:12.5px;color:var(--gold2);margin:0 0 9px;font-weight:bold;display:flex;align-items:center;gap:6px}
.stadiumCust .tacticBtns{display:flex;flex-wrap:wrap;gap:6px;margin:0}
.stadiumCust .tacticBtn{padding:7px 11px;font-size:12.5px;border-radius:10px;direction:rtl}
.choiceBtn{display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.08);border:1px solid var(--line);color:#e6efe9;border-radius:10px;padding:7px 11px;font-size:12.5px;cursor:pointer;transition:.16s;direction:rtl;font-family:inherit}
.choiceBtn i{width:12px;height:12px;border-radius:4px;border:1px solid rgba(255,255,255,.45);flex-shrink:0}
.choiceBtn:hover{background:rgba(255,255,255,.15)}
.choiceBtn.on{background:var(--green2);border-color:var(--green);color:#fff;font-weight:bold;box-shadow:0 4px 12px rgba(18,183,106,.32)}
.choiceBtn.on i{border-color:rgba(255,255,255,.85)}

/* ---------- 6) Career: compact and well organised ---------- */
.careerGrid{display:grid;grid-template-columns:minmax(0,1.12fr) minmax(0,1fr);gap:16px;align-items:start}
.mgrCard{display:flex;flex-direction:column;gap:11px}
.mgrHead{display:flex;align-items:center;gap:12px;padding:11px 13px;border-radius:14px;background:linear-gradient(135deg,rgba(245,197,66,.16),rgba(255,255,255,.05));border:1px solid rgba(245,197,66,.28)}
.mgrAvatar{width:50px;height:50px;border-radius:15px;display:flex;align-items:center;justify-content:center;font-size:25px;background:linear-gradient(160deg,#21402f,#0d1f18);border:1px solid rgba(255,255,255,.14);flex-shrink:0}
.mgrId{min-width:0;flex:1}
.mgrId b{display:block;font-size:17px;line-height:1.4}
.mgrId span{display:block;color:var(--muted);font-size:12.5px;margin-top:2px}
.mgrBadge{flex-shrink:0;background:rgba(0,0,0,.35);border:1px solid rgba(245,197,66,.4);color:var(--gold2);border-radius:12px;padding:8px 12px;font-weight:bold;font-size:14px;white-space:nowrap}
.mgrTiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(108px,1fr));gap:8px}
.mgrTile{background:rgba(0,0,0,.26);border:1px solid var(--line);border-radius:12px;padding:9px 11px;min-width:0}
.mgrTile span{display:block;color:var(--muted);font-size:11.5px;margin-bottom:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mgrTile b{font-size:18px;line-height:1.2}
.mgrTile b.gold{color:var(--gold2)}
.mgrRecord{background:rgba(0,0,0,.26);border:1px solid var(--line);border-radius:13px;padding:11px 13px}
.mgrRecHead{display:flex;justify-content:space-between;align-items:center;gap:10px;font-size:12.5px;color:var(--muted);margin-bottom:8px}
.mgrRecHead b{color:#fff;font-size:13px}
.recBar{display:flex;height:11px;border-radius:99px;overflow:hidden;background:rgba(0,0,0,.4);border:1px solid rgba(255,255,255,.08)}
.recBar i{display:block;height:100%}
.recBar .w{background:linear-gradient(90deg,#12b76a,#5cff9d)}
.recBar .d{background:linear-gradient(90deg,#c99a12,#ffe08a)}
.recBar .l{background:linear-gradient(90deg,#a52222,#ff8a8a)}
.recLegend{display:flex;gap:14px;flex-wrap:wrap;margin-top:8px;font-size:11.5px;color:var(--muted)}
.recLegend span{display:inline-flex;align-items:center;gap:6px}
.recLegend u{width:9px;height:9px;border-radius:3px;display:inline-block;text-decoration:none}
#sec-career .careerList{display:grid;grid-template-columns:repeat(auto-fit,minmax(226px,1fr));gap:8px}
#sec-career .achRow{padding:9px 12px;gap:10px}
#sec-career .achRow .ai{font-size:19px}
#sec-career .achRow .an{font-size:13.5px}
#sec-career .achRow .ad{font-size:11.5px}
#sec-career .histList{display:grid;grid-template-columns:repeat(auto-fit,minmax(248px,1fr));gap:8px}
#sec-career .histList .newsItem{margin-bottom:0;font-size:12.5px;padding:8px 12px}
@media(max-width:980px){.careerGrid{grid-template-columns:minmax(0,1fr)}}

/* ---------- 7) Live match: dugout on the right, shorter and tidier ---------- */
.matchStage{grid-template-columns:248px minmax(0,1fr)}
.matchStage>.stageMain{grid-column:2;grid-row:1}
.matchStage>.compactDugout{grid-column:1;grid-row:1}
@media(max-width:960px){
  .matchStage{grid-template-columns:minmax(0,1fr)}
  .matchStage>.stageMain,.matchStage>.compactDugout{grid-column:1;grid-row:auto}
}
#matchOverlay .compactDugout{padding:12px!important;border-radius:14px!important;max-height:calc(100vh - 24px);overflow-y:auto;top:12px}
#matchOverlay .compactDugout .consoleHeading{margin-bottom:9px}
#matchOverlay .compactDugout .consoleHeading h3{font-size:15px}
#matchOverlay .compactDugout .dugBlock{margin-bottom:9px}
#matchOverlay .compactDugout .dugLabel{font-size:10.5px;color:#8fa9bb;margin-bottom:5px;display:flex;align-items:center;gap:7px}
#matchOverlay .compactDugout .dugLabel::after{content:'';flex:1;height:1px;background:linear-gradient(90deg,#2b4256,transparent)}
#matchOverlay .compactDugout #mentalRow{display:grid;grid-template-columns:repeat(3,1fr);gap:5px;margin:0}
#matchOverlay .compactDugout .mentalBtn.mental5{padding:6px 2px!important;gap:1px;border-radius:9px}
#matchOverlay .compactDugout .mentalBtn>span{font-size:13px}
#matchOverlay .compactDugout .mentalBtn>b{font-size:10px}
#matchOverlay .compactDugout .tacControls{display:grid;grid-template-columns:1fr;gap:4px;margin-top:0}
#matchOverlay .compactDugout .tacControls label{font-size:10px;gap:6px;min-width:0!important;flex-basis:auto!important}
#matchOverlay .compactDugout .tacSel{width:100%;min-height:0;padding:4px 7px;font-size:10.5px}
#matchOverlay .compactDugout .tacticalFeedback{margin-top:8px;padding:6px 9px;font-size:10px;line-height:1.55}
#matchOverlay .compactDugout .subPanel{padding:9px 0 0;margin-top:9px}
#matchOverlay .compactDugout .subHeading h3{font-size:12px}
#matchOverlay .compactDugout .subCols{grid-template-columns:1fr 1fr;gap:6px}
#matchOverlay .compactDugout .subCols h4{font-size:9.5px;margin-bottom:3px}
#matchOverlay .compactDugout .subList{max-height:104px}
#matchOverlay .compactDugout .subCard{padding:3px 5px;margin-bottom:3px;gap:5px;border-width:1px;border-radius:8px}
#matchOverlay .compactDugout .subCard .mFace{width:26px;height:26px}
#matchOverlay .compactDugout .subCard .sn{font-size:10px}
#matchOverlay .compactDugout #applySubBtn{padding:6px 8px;font-size:10.5px;margin-top:7px;width:100%}
"""

sub(u'</style>', V15_CSS + u'</style>', 'css v15 block')

# ------------------------------------------------------------------
# 2) Dashboard: news panel becomes a roomy, scrollable feed
# ------------------------------------------------------------------
sub(u'<div class="tickerWrap"><div id="newsList" class="tickerTrack"></div></div>',
    u'<div class="newsScroll" id="newsList"></div>',
    'dashboard news markup')

sub(u"""{const items=S.news.slice(0,10).map(n=>`<span class="tItem">${n.txt}</span>`).join('');$('newsList').innerHTML=items?`<span class="tGroup">${items}</span><span class="tGroup" aria-hidden="true">${items}</span>`:'<span class="muted">خبری نیست.</span>';}""",
    u"""{const items=S.news.slice(0,12);$('newsList').innerHTML=items.length?items.map(n=>`<div class="newsRow"><span class="nw">هفتهٔ ${fa(n.week||1)}</span><span class="nx">${n.txt}</span></div>`).join(''):'<p class="muted" style="font-size:12.5px;margin:0">هنوز خبری ثبت نشده است.</p>';}""",
    'dashboard news render')

# ------------------------------------------------------------------
# 3) Squad + transfers: remove the AI-made photo backdrops
# ------------------------------------------------------------------
sub(u'<div class="sectionVisual "><img src="assets/images/training-ground.jpg" alt="زمین تمرین فوتبال با بازیکنان و تجهیزات تمرینی" loading="lazy" width="1440" height="900"><div><span class="eyebrow">THE FIRST TEAM</span>',
    u'<div class="sectionVisual noPhoto"><div><span class="eyebrow">THE FIRST TEAM</span>',
    'squad banner photo removed')

# ------------------------------------------------------------------
# 4) Player placeholder: transparent avatar instead of the "?" box
# ------------------------------------------------------------------
sub(u""" if(!p.photo) return `<span class="faceWrap mysteryFace"><svg viewBox="0 0 100 100" aria-hidden="true"><rect width="100" height="100" fill="#1d2a37"/><circle cx="50" cy="38" r="17" fill="#2e4054"/><path d="M16 100 C18 70 33 60 50 60 C67 60 82 70 84 100 Z" fill="#2e4054"/><text x="50" y="66" text-anchor="middle" font-size="54" font-weight="900" font-family="Tahoma,Arial,sans-serif" fill="rgba(255,255,255,.9)">?</text></svg></span>`;""",
    u""" if(!p.photo) return `<span class="faceWrap plainFace">${faceSVG(p,team)}</span>`;""",
    'transparent player avatar')

# A player with a real photo shows only the photo: no generated viewbox behind it.
sub(u""" return `<span class="faceWrap">${faceSVG(p,team)}<img class="realPhoto" src="${p.photo}" alt="${p.name}" loading="lazy" onerror="this.remove()"></span>`;""",
    u""" return `<span class="faceWrap photoFace"><span class="fallbackFace">${faceSVG(p,team)}</span><img class="realPhoto" src="${p.photo}" alt="${p.name}" loading="lazy" onerror="this.remove();this.parentNode.classList.add('noPhoto')"></span>`;""",
    'photo players drop the generated viewbox')

# 98 and above becomes the legendary red tier.
sub(u"function tierClass(r){return r>=90?'tierIcon':r>=85?'tierElite':r>=80?'tierGold':r>=72?'tierSilver':'tierBronze'}",
    u"function tierClass(r){return r>=98?'tierLegend':r>=90?'tierIcon':r>=85?'tierElite':r>=80?'tierGold':r>=72?'tierSilver':'tierBronze'}",
    'legendary tier for 98+')

sub(u"const TIER_NAME={tierIcon:'ICON',tierElite:'ELITE',tierGold:'GOLD',tierSilver:'SILVER',tierBronze:'BRONZE'};",
    u"const TIER_NAME={tierLegend:'LEGENDARY',tierIcon:'ICON',tierElite:'ELITE',tierGold:'GOLD',tierSilver:'SILVER',tierBronze:'BRONZE'};",
    'legendary tier label')

# ------------------------------------------------------------------
# 5) Stadium page: tidy customisation panels, no dropdowns
# ------------------------------------------------------------------
STADIUM_NEW = u"""        <div class="stadiumCust">
          <div class="custPanel">
            <h4>🎨 تم ورزشگاه</h4>
            <div class="tacticBtns" id="themeBtns">
              <button class="themeBtn tacticBtn on" data-theme="classic" onclick="setStadiumTheme('classic')">🌿 کلاسیک</button>
              <button class="themeBtn tacticBtn" data-theme="night" onclick="setStadiumTheme('night')">🌌 شبانه</button>
              <button class="themeBtn tacticBtn" data-theme="gold" onclick="setStadiumTheme('gold')">✨ طلایی</button>
              <button class="themeBtn tacticBtn" data-theme="royal" onclick="setStadiumTheme('royal')">👑 سلطنتی</button>
            </div>
          </div>
          <div class="custPanel">
            <h4>🌿 طرح چمن زمین</h4>
            <div class="tacticBtns" id="patternBtns">
              <button class="patBtn tacticBtn on" data-pat="patV" onclick="setStadiumPattern('patV')">↕️ عمودی</button>
              <button class="patBtn tacticBtn" data-pat="patH" onclick="setStadiumPattern('patH')">↔️ افقی</button>
              <button class="patBtn tacticBtn" data-pat="patCheck" onclick="setStadiumPattern('patCheck')">🔲 شطرنجی</button>
              <button class="patBtn tacticBtn" data-pat="patPlain" onclick="setStadiumPattern('patPlain')">🟩 ساده</button>
            </div>
          </div>
          <div class="custPanel">
            <h4>🥅 رنگ تیر دروازه</h4>
            <div class="tacticBtns" id="postBtns">
              <button class="colorDot postDot on" data-post="#ffffff" style="background:#ffffff" onclick="setPostColor('#ffffff')" title="سفید"></button>
              <button class="colorDot postDot" data-post="#f5c542" style="background:#f5c542" onclick="setPostColor('#f5c542')" title="طلایی"></button>
              <button class="colorDot postDot" data-post="#e03131" style="background:#e03131" onclick="setPostColor('#e03131')" title="قرمز"></button>
              <button class="colorDot postDot" data-post="#4da3ff" style="background:#4da3ff" onclick="setPostColor('#4da3ff')" title="آبی"></button>
            </div>
          </div>
          <div class="custPanel">
            <h4>💺 رنگ صندلی‌ها</h4>
            <div class="tacticBtns" id="seatBtns">
              <button class="seatBtn choiceBtn on" data-seat="rgba(255,255,255,.13)" onclick="setSeatColor('rgba(255,255,255,.13)')"><i style="background:rgba(255,255,255,.55)"></i>کلاسیک</button>
              <button class="seatBtn choiceBtn" data-seat="rgba(230,57,70,.55)" onclick="setSeatColor('rgba(230,57,70,.55)')"><i style="background:rgba(230,57,70,.9)"></i>پرشور</button>
              <button class="seatBtn choiceBtn" data-seat="rgba(245,197,66,.5)" onclick="setSeatColor('rgba(245,197,66,.5)')"><i style="background:rgba(245,197,66,.95)"></i>طلایی</button>
              <button class="seatBtn choiceBtn" data-seat="rgba(46,229,122,.45)" onclick="setSeatColor('rgba(46,229,122,.45)')"><i style="background:rgba(46,229,122,.95)"></i>سبز</button>
              <button class="seatBtn choiceBtn" data-seat="rgba(20,20,20,.7)" onclick="setSeatColor('rgba(20,20,20,.7)')"><i style="background:rgba(20,20,20,.95)"></i>مشکی</button>
            </div>
          </div>
          <div class="custPanel">
            <h4>🌱 وضعیت چمن زمین</h4>
            <div class="tacticBtns" id="pitchCondBtns">
              <button class="condBtn choiceBtn" data-cond="great" onclick="setPitchCond('great')">عالی</button>
              <button class="condBtn choiceBtn on" data-cond="ok" onclick="setPitchCond('ok')">خوب</button>
              <button class="condBtn choiceBtn" data-cond="bad" onclick="setPitchCond('bad')">نامناسب و گِلی</button>
            </div>
          </div>
          <div class="custPanel">
            <h4>👥 تراکم تماشاگران</h4>
            <div class="tacticBtns" id="crowdBtns">
              <button class="crowdBtn choiceBtn" data-crowd="crowdLow" onclick="setCrowd('crowdLow')">کم</button>
              <button class="crowdBtn choiceBtn" data-crowd="crowdMed" onclick="setCrowd('crowdMed')">متوسط</button>
              <button class="crowdBtn choiceBtn on" data-crowd="crowdHigh" onclick="setCrowd('crowdHigh')">زیاد</button>
              <button class="crowdBtn choiceBtn" data-crowd="crowdFull" onclick="setCrowd('crowdFull')">استادیوم پر</button>
            </div>
          </div>
          <div class="custPanel">
            <h4>🕸️ سبک تور دروازه</h4>
            <div class="tacticBtns" id="netBtns">
              <button class="netBtn tacticBtn on" data-net="netFine" onclick="setNetStyle('netFine')">تور ظریف</button>
              <button class="netBtn tacticBtn" data-net="netCoarse" onclick="setNetStyle('netCoarse')">تور درشت</button>
              <button class="netBtn tacticBtn" data-net="netNone" onclick="setNetStyle('netNone')">بدون تور (کلاسیک)</button>
            </div>
          </div>
          <div class="custPanel">
            <h4>🪧 متن تابلوهای تبلیغاتی</h4>
            <div class="rowFlex" style="gap:8px">
              <input id="boardTextInput" class="inp" type="text" placeholder="مثلاً: آرنا من ـ خانهٔ قهرمانی" maxlength="60" style="flex:1;min-width:150px">
              <button class="btn btnGreen" onclick="saveBoardText()" style="padding:9px 14px;font-size:13px">ثبت روی تابلوها</button>
            </div>
          </div>
        </div>
        <h4 style="font-size:14px;color:var(--muted);margin:18px 0 10px">🛒 ارتقاهای استادیوم</h4>
        """

slice_replace(u'        <div class="tacticBtns" id="themeBtns">',
               u'        <div class="shopGrid" id="stadiumShopGrid"',
               STADIUM_NEW,
               'stadium customisation panels')

# stadium JS: dropdown state -> button state
sub(u""" const _seatSel=$('seatSel');if(_seatSel&&S.stadiumCustom){const _cur=S.stadiumCustom.seat||'';for(let _i=0;_i<_seatSel.options.length;_i++){if(_seatSel.options[_i].value.indexOf(_cur)===0){_seatSel.selectedIndex=_i;break}}}""",
    u""" document.querySelectorAll('.seatBtn').forEach(b=>b.classList.toggle('on',(S.stadiumCustom.seat||'')===b.dataset.seat));""",
    'stadium seat button state')

sub(u""" const _pc=$('pitchCondSel');if(_pc)_pc.value=(S.stadiumCustom&&S.stadiumCustom.pitchCond)||'ok';
 const _cr=$('crowdSel');if(_cr)_cr.value=(S.stadiumCustom&&S.stadiumCustom.crowd)||'crowdHigh';""",
    u""" document.querySelectorAll('.condBtn').forEach(b=>b.classList.toggle('on',(S.stadiumCustom.pitchCond||'ok')===b.dataset.cond));
 document.querySelectorAll('.crowdBtn').forEach(b=>b.classList.toggle('on',(S.stadiumCustom.crowd||'crowdHigh')===b.dataset.crowd));""",
    'stadium pitch/crowd button state')

# ------------------------------------------------------------------
# 6) Career page: new layout + compact manager record
# ------------------------------------------------------------------
CAREER_NEW = u"""      <div class="careerGrid">
        <div class="card"><h3>👤 کارنامهٔ مربیگری</h3><div id="careerInfo"></div></div>
        <div class="card"><h3>🏅 افتخارات و دستاوردها</h3><div id="achieveList"></div></div>
      </div>
      <div class="card" style="margin-top:16px"><h3>🗂️ تاریخچهٔ جام‌ها و فصل‌ها</h3><div id="careerHistory"></div></div>
"""

slice_replace(u'      <div class="card"><h3>👤 کارنامهٔ مربیگری</h3>',
               u'    </section>\n\n    <!-- TRANSFERS -->',
               CAREER_NEW,
               'career page layout')

CAREER_INFO_OLD = u""" el.innerHTML=`<div class="infoGrid">
   <div><span>👤 مدیر باشگاه</span><b>${S.manager}</b></div>
   <div><span>🛡️ تیم فعلی</span><b>${me.name}</b></div>
   <div><span>📅 فصل جاری</span><b>${fa(S.season||1)}</b></div>
   <div><span>🏆 قهرمانی لیگ</span><b>${fa(S.leagueTitles||0)}</b></div>
   <div><span>🏆 قهرمانی جام حذفی</span><b>${fa(S.cupTitles||0)}</b></div>
   <div><span>🏟️ مجموع جام‌ها</span><b>${fa(S.trophies||0)}</b></div>
   <div><span>⚽ بازی‌های لیگ</span><b>${fa(cs.played)}</b></div>
   <div><span>✅ برد / 🤝 مساوی / ❌ باخت</span><b>${fa(cs.w)} / ${fa(cs.d)} / ${fa(cs.l)}</b></div>
   <div><span>🥅 گل زده / خورده</span><b>${fa(cs.gf)} / ${fa(cs.ga)}</b></div>
   <div><span>🔥 بهترین رکورد برد پیاپی</span><b>${fa(S.bestStreak||0)}</b></div>
 </div>`;"""

CAREER_INFO_NEW = u""" const rec=(cs.w+cs.d+cs.l)||1;
 el.innerHTML=`<div class="mgrCard">
   <div class="mgrHead">
     <div class="mgrAvatar">👔</div>
     <div class="mgrId"><b>${S.manager}</b><span>مدیر فنی ${me.name} · فصل ${fa(S.season||1)}</span></div>
     <div class="mgrBadge">🏆 ${fa(S.trophies||0)} جام</div>
   </div>
   <div class="mgrTiles">
     <div class="mgrTile"><span>🏆 قهرمانی لیگ</span><b class="gold">${fa(S.leagueTitles||0)}</b></div>
     <div class="mgrTile"><span>🥇 قهرمانی جام حذفی</span><b class="gold">${fa(S.cupTitles||0)}</b></div>
     <div class="mgrTile"><span>⚽ بازی‌های لیگ</span><b>${fa(cs.played)}</b></div>
     <div class="mgrTile"><span>🔥 بهترین رکورد</span><b>${fa(S.bestStreak||0)}</b></div>
     <div class="mgrTile"><span>⚽ گل زده</span><b>${fa(cs.gf)}</b></div>
     <div class="mgrTile"><span>🥅 گل خورده</span><b>${fa(cs.ga)}</b></div>
   </div>
   <div class="mgrRecord">
     <div class="mgrRecHead"><span>📊 رکورد لیگ</span><b>${fa(cs.w)} برد ・ ${fa(cs.d)} مساوی ・ ${fa(cs.l)} باخت</b></div>
     <div class="recBar"><i class="w" style="width:${(cs.w/rec*100).toFixed(1)}%"></i><i class="d" style="width:${(cs.d/rec*100).toFixed(1)}%"></i><i class="l" style="width:${(cs.l/rec*100).toFixed(1)}%"></i></div>
     <div class="recLegend"><span><u class="w" style="background:linear-gradient(90deg,#12b76a,#5cff9d)"></u>${fa(cs.w)} برد</span><span><u class="d" style="background:linear-gradient(90deg,#c99a12,#ffe08a)"></u>${fa(cs.d)} مساوی</span><span><u class="l" style="background:linear-gradient(90deg,#a52222,#ff8a8a)"></u>${fa(cs.l)} باخت</span></div>
   </div>
 </div>`;"""

sub(CAREER_INFO_OLD, CAREER_INFO_NEW, 'career record redesign')

# ------------------------------------------------------------------
# 7) Kits: real home / away colours for every league club
# ------------------------------------------------------------------
KIT_BLOCK = u"""
/* Real kits: home strip, away strip and keeper strip for every league club. */
const KIT_DATA={
 PER:{home:['#d00000','#ffffff'],away:['#ffffff','#d00000']},
 EST:{home:['#0033a0','#ffffff'],away:['#ffffff','#0033a0']},
 SEP:{home:['#f5c542','#111111'],away:['#1b2340','#f5c542']},
 TIR:{home:['#c1121f','#ffffff'],away:['#ffffff','#c1121f']},
 FUL:{home:['#e03131','#f5c542'],away:['#ffffff','#e03131']},
 KHE:{home:['#2b8a3e','#ffffff'],away:['#ffffff','#2b8a3e']},
 ALU:{home:['#2f9e44','#ffffff'],away:['#ffffff','#2f9e44']},
 GOH:{home:['#1971c2','#ffffff'],away:['#ffffff','#1971c2']},
 FAJ:{home:['#f5c542','#2563eb'],away:['#1d4ed8','#ffffff']},
 CHA:{home:['#1e40af','#ffffff'],away:['#ffffff','#1e40af']},
 PAY:{home:['#4361ee','#ffffff'],away:['#0b2e6b','#ffffff']},
 ZOB:{home:['#12b76a','#ffffff'],away:['#ffffff','#12b76a']},
 NAS:{home:['#e03131','#1971c2'],away:['#ffffff','#e03131']},
 KHU:{home:['#1c7ed6','#ffffff'],away:['#ffffff','#1c7ed6']},
 SAN:{home:['#f5c542','#111111'],away:['#1a1a2e','#f5c542']},
 SHA:{home:['#0ca678','#ffffff'],away:['#ffffff','#0ca678']},
 MAL:{home:['#e7f5ff','#1864ab'],away:['#1864ab','#e7f5ff']},
 MSH:{home:['#f76707','#111111'],away:['#2b2118','#f76707']}
};
const GK_STRIPS=[['#46dbdf','#0c6d78'],['#9b74e8','#4a2a8a']];
function kitShade(hex,amount){
 const c=String(hex||'#222222').replace('#','');
 if(c.length<6)return hex;
 const n=parseInt(c.slice(0,6),16);
 const mix=v=>Math.max(0,Math.min(255,Math.round(amount>=0?v+(255-v)*amount:v*(1+amount))));
 return '#'+[mix((n>>16)&255),mix((n>>8)&255),mix(n&255)].map(v=>v.toString(16).padStart(2,'0')).join('');
}
function kitFor(team,isHome,index){
 const raw=(team&&KIT_DATA[team.short])||null;
 const set=(raw&&(isHome?raw.home:raw.away))||[(team&&team.color)||'#2ee57a',(team&&team.color2)||'#ffffff'];
 const shirt=set[0],trim=set[1];
 const gk=GK_STRIPS[(index||0)%GK_STRIPS.length];
 const gkShirt=hexLum(shirt)>.45?gk[1]:gk[0];
 return {shirt,trim,shorts:kitShade(shirt,-.45),socks:kitShade(trim,-.08),
  gk:gkShirt,light:hexLum(shirt)>.52,gkLight:hexLum(gkShirt)>.52,sash:hexLum(shirt)<.6};
}
"""

sub(u"const POS_FA={GK:'دروازه‌بان',DF:'مدافع',MF:'هافبک',FW:'مهاجم'};",
    u"const POS_FA={GK:'دروازه‌بان',DF:'مدافع',MF:'هافبک',FW:'مهاجم'};",
    'pos fa anchor')

sub(u"const FORM_LINES={'4-3-3':",
    KIT_BLOCK.strip() + u"\nconst FORM_LINES={'4-3-3':",
    'kit data block')

# ------------------------------------------------------------------
# 8) Colour helpers live next to the stadium drawing code so the
#    match engine can use them in isolation as well.
# ------------------------------------------------------------------
sub(u"const GOAL_HALF_WIDTH=4.25,GOAL_HEIGHT=2.65;",
    u"""const GOAL_HALF_WIDTH=4.25,GOAL_HEIGHT=2.65;
/* Perceived brightness of a hex colour (used for kit contrast decisions). */
function hexLum(hex){
 const c=String(hex||'#888888').replace('#','');
 if(c.length<6)return .5;
 const n=parseInt(c.slice(0,6),16);
 const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};
 return .2126*f((n>>16)&255)+.7152*f((n>>8)&255)+.0722*f(n&255);
}""",
    'hex luminance helper')

# ------------------------------------------------------------------
# 9) Match engine: use the real kits and draw prettier shirts
# ------------------------------------------------------------------
sub(u"const NAME=options.names,COL=options.colors;",
    u"const NAME=options.names,COL=options.colors,KITS=options.kits||null;",
    'engine kit option')

DRAW_PLAYER_OLD = u"""function drawPlayer(p,scale){
 if(p.off)return;
 const r=1.85*scale;
 if(p.down>0){g.fillStyle=COL[p.t];g.beginPath();g.ellipse(p.x,p.y,r*1.4,r*.5,.5,0,7);g.fill();return}
 const s=r*.92,cx=p.x,cy=p.y-.12*r;
 g.fillStyle='#00101b6b';g.beginPath();g.ellipse(p.x+.35,p.y+r*.95,s*1.0,s*.34,0,0,7);g.fill();
 const shirt=p.gk?(p.t?'#9b74e8':'#46dbdf'):COL[p.t];
 shirtPath(cx,cy,s);g.lineWidth=.32;g.lineJoin='round';g.strokeStyle=p===B.owner?'#fff6a8':'#f4f8ffe6';g.stroke();
 shirtPath(cx,cy,s);g.fillStyle=shirt;g.fill();
 g.strokeStyle=p.t?'#af282d':'#b9921b';g.lineWidth=.3;g.beginPath();g.moveTo(cx-.42*s,cy-1.05*s);g.quadraticCurveTo(cx,cy-.55*s,cx+.42*s,cy-1.05*s);g.stroke();
 g.direction='ltr';g.textAlign='center';g.textBaseline='middle';
 g.font=`900 ${(p.n<10?1.45:1.2)*s}px Tahoma`;
 g.lineWidth=.16;g.strokeStyle=p.t?'#492025':'#fff5bb';g.strokeText(fa(p.n),cx,cy+.2*s);
 g.fillStyle=p.t?'#fff':'#17250e';g.fillText(fa(p.n),cx,cy+.2*s);
 if(p.yc){g.fillStyle='#ffdf37';g.fillRect(cx+.62*s,cy-.9*s,.65*scale,.92*scale)}
 if(p===B.owner||options.showNames?.()){
  const name=p.record.name;
  g.font=`bold ${1.12*scale}px Tahoma`;g.direction='rtl';
  const width=Math.min(17,g.measureText(name).width+.9);
  g.fillStyle='#04111be6';g.fillRect(p.x-width/2,p.y+r+.65,width,1.8*scale);
  g.fillStyle='#f3f9ff';g.fillText(name,p.x,p.y+r+.65+.9*scale,width-.5);
 }
}"""

DRAW_PLAYER_NEW = u"""function drawPlayer(p,scale){
 if(p.off)return;
 const r=1.85*scale;
 if(p.down>0){g.fillStyle=COL[p.t];g.beginPath();g.ellipse(p.x,p.y,r*1.4,r*.5,.5,0,7);g.fill();return}
 const s=r*.92,cx=p.x,cy=p.y-.12*r;
 const kit=(KITS&&KITS[p.t])||{shirt:COL[p.t],trim:'#e9f0f7',shorts:'#16212e',socks:'#e9f0f7',
  gk:p.t?'#9b74e8':'#46dbdf',light:hexLum(COL[p.t])>.5,gkLight:false,sash:false};
 // ground shadow
 g.fillStyle='#00101b6b';g.beginPath();g.ellipse(p.x+.35,p.y+r*.95,s*1.0,s*.34,0,0,7);g.fill();
 // socks
 g.fillStyle=kit.socks;
 g.fillRect(cx-.5*s,cy+.92*s,.4*s,.6*s);
 g.fillRect(cx+.1*s,cy+.92*s,.4*s,.6*s);
 // shorts
 g.fillStyle=kit.shorts;
 g.beginPath();
 g.moveTo(cx-.68*s,cy+.36*s);g.lineTo(cx+.68*s,cy+.36*s);
 g.lineTo(cx+.6*s,cy+1.0*s);g.lineTo(cx-.6*s,cy+1.0*s);g.closePath();g.fill();
 // shirt
 const shirt=p.gk?kit.gk:kit.shirt;
 shirtPath(cx,cy,s);g.lineWidth=.3;g.lineJoin='round';
 g.strokeStyle=p===B.owner?'#fff6a8':'#0a121cb8';g.stroke();
 g.fillStyle=shirt;g.fill();
 // kit design, clipped to the shirt shape
 g.save();
 shirtPath(cx,cy,s);g.clip();
 if(kit.sash){
  g.globalAlpha=.55;g.fillStyle=kit.trim;
  g.beginPath();
  g.moveTo(cx-1.7*s,cy-.4*s);g.lineTo(cx-.6*s,cy-.4*s);
  g.lineTo(cx+1.7*s,cy+1.35*s);g.lineTo(cx+.6*s,cy+1.35*s);g.closePath();g.fill();
  g.globalAlpha=1;
 }
 g.strokeStyle=kit.trim;g.lineWidth=.24;g.lineCap='round';
 g.beginPath();
 g.moveTo(cx-1.34*s,cy-.28*s);g.lineTo(cx-1.04*s,cy-.03*s);
 g.moveTo(cx+1.34*s,cy-.28*s);g.lineTo(cx+1.04*s,cy-.03*s);
 g.stroke();
 g.restore();
 // collar
 g.strokeStyle=kit.trim;g.lineWidth=.36;g.lineCap='round';
 g.beginPath();g.moveTo(cx-.4*s,cy-1.02*s);g.quadraticCurveTo(cx,cy-.5*s,cx+.4*s,cy-1.02*s);g.stroke();
 g.lineCap='butt';
 // shirt number
 g.direction='ltr';g.textAlign='center';g.textBaseline='middle';
 g.font=`900 ${(p.n<10?1.5:1.25)*s}px Tahoma`;
 const onLight=p.gk?kit.gkLight:kit.light;
 g.lineWidth=.18;g.strokeStyle=onLight?'rgba(8,18,28,.6)':'rgba(255,255,255,.8)';
 g.strokeText(fa(p.n),cx,cy+.22*s);
 g.fillStyle=onLight?'#16212e':'#ffffff';g.fillText(fa(p.n),cx,cy+.22*s);
 if(p.yc){g.fillStyle='#ffdf37';g.fillRect(cx+.62*s,cy-.9*s,.65*scale,.92*scale)}
 if(p===B.owner||options.showNames?.()){
  const name=p.record.name;
  g.font=`bold ${1.12*scale}px Tahoma`;g.direction='rtl';
  const width=Math.min(17,g.measureText(name).width+.9);
  g.fillStyle='#04111be6';g.fillRect(p.x-width/2,p.y+r+.65,width,1.8*scale);
  g.fillStyle='#f3f9ff';g.fillText(name,p.x,p.y+r+.65+.9*scale,width-.5);
 }
}"""

sub(DRAW_PLAYER_OLD, DRAW_PLAYER_NEW, 'prettier in-game kit')

# ------------------------------------------------------------------
# 10) openMatch: hand the engine the real home / away kits
# ------------------------------------------------------------------
sub(u""" M.engine=createMatchEngine({canvas:$('matchCanvas'),lineups:[M.myXI,M.opXI],names:[me.name,opp.name],
  colors:['#ffd23f','#e8453c'],stadiumImage:stadiumArtwork,""",
    u""" const iAmHome=M.homeIsMe;
 const myKit=kitFor(me,iAmHome,0),oppKit=kitFor(opp,!iAmHome,1);
 M.myKit=myKit;M.oppKit=oppKit;
 M.engine=createMatchEngine({canvas:$('matchCanvas'),lineups:[M.myXI,M.opXI],names:[me.name,opp.name],
  colors:[myKit.shirt,oppKit.shirt],kits:[myKit,oppKit],stadiumImage:stadiumArtwork,""",
    'match engine kits')

sub(u""" $('engineMyTeamName').textContent=me.name;$('engineOppTeamName').textContent=opp.name;""",
    u""" $('engineMyTeamName').textContent=me.name;$('engineOppTeamName').textContent=opp.name;
 const _mk=document.querySelector('.kitDot.myKit'),_ok=document.querySelector('.kitDot.oppKit');
 if(_mk)_mk.style.background=kitFor(me,M.homeIsMe,0).shirt;
 if(_ok)_ok.style.background=kitFor(opp,!M.homeIsMe,1).shirt;""",
    'kit legend dots')

# ------------------------------------------------------------------
# 11) Dugout: right hand column, labelled blocks, AI photo removed
# ------------------------------------------------------------------
DUGOUT_NEW = u"""      <aside class="managerConsole compactDugout">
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
"""

slice_replace(u'      <aside class="managerConsole compactDugout">',
               u'    </div>\n    <div class="matchGrid">',
               DUGOUT_NEW,
               'dugout markup')

# ------------------------------------------------------------------
# Follow-up edits that were applied after the first run of this patch.
# They are kept here so the whole v15 change set stays reproducible.

# The oversized market photo is dropped; the v15 rule below uses the new artwork.
sub(u"background:linear-gradient(180deg,rgba(7,21,32,.55),rgba(10,28,39,.9)),url('assets/images/transfer-market-bg.jpg') center/cover no-repeat;background-color:#0a1c27}",
    u"background:linear-gradient(180deg,rgba(7,21,32,.55),rgba(10,28,39,.9));background-color:#0a1c27}",
    'drop the oversized transfer-market photo')

# The suggested systems get the full page width so they can sit in one larger row.
sub(u'      <div class="pitchWrap">\n        <div>\n          <div class="tacticBtns" id="tacticBtns"></div>\n',
    u'      <div class="tacticBtns" id="tacticBtns"></div>\n      <div class="pitchWrap">\n        <div>\n',
    'move the suggested formations above the pitch')

# The question-mark placeholder markup is gone, so its css goes as well.
sub(u'.mysteryFace{position:relative;display:block;width:100%;height:100%;overflow:hidden;border-radius:inherit}\n'
    u'.mysteryFace svg{width:100%;height:100%;display:block}\n',
    u'',
    'remove the dead question-mark placeholder css')

# ------------------------------------------------------------------
with io.open(HTML, 'w', encoding='utf-8') as fh:
    fh.write(html)

print('applied %d change groups (%d -> %d bytes)' % (len(changes), orig_len, len(html)))
for c in changes:
    print('  -', c)
