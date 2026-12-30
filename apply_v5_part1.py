#!/usr/bin/env python3
"""V5 part 1: CSS/HTML, full Persian audit, Jalali dates, new formations, stadium v5, editor helpers."""
HTML = '/home/user/football-manager-iran.html'
html = open(HTML, encoding='utf-8').read()
orig = len(html)

def rep(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        print(f'!! {label}: {n} occurrences')
    html = html.replace(old, new, 1)

def repall(old, new, label):
    global html
    n = html.count(old)
    print(f'all {label}: {n}')
    html = html.replace(old, new)

# ---------- CSS: theme vars + patterns ----------
rep("#matchPitch{margin:2px auto 0;width:94%;aspect-ratio:16/10;box-shadow:0 0 0 5px rgba(255,255,255,.10),0 10px 26px rgba(0,0,0,.5);background:repeating-linear-gradient(90deg,#177245 0 52px,#13663d 52px 104px)}",
    "#matchPitch{margin:2px auto 0;width:94%;aspect-ratio:16/10;box-shadow:0 0 0 5px rgba(255,255,255,.10),0 10px 26px rgba(0,0,0,.5);background:repeating-linear-gradient(90deg,var(--g1,#177245) 0 52px,var(--g2,#13663d) 52px 104px)}", 'pitch base vars')
rep(".stadiumFrame.themeNight #matchPitch{background:repeating-linear-gradient(90deg,#0e5f45 0 52px,#0a4a36 52px 104px)}",
    ".stadiumFrame.themeNight{--g1:#0e5f45;--g2:#0a4a36}", 'night vars')
rep(".stadiumFrame.themeGold #matchPitch{background:repeating-linear-gradient(90deg,#1d8a4f 0 52px,#14703f 52px 104px);box-shadow:0 0 0 5px rgba(245,197,66,.35),0 10px 26px rgba(0,0,0,.5),inset 0 0 60px rgba(245,197,66,.18)}",
    ".stadiumFrame.themeGold{--g1:#1d8a4f;--g2:#14703f}\n.stadiumFrame.themeGold #matchPitch{box-shadow:0 0 0 5px rgba(245,197,66,.35),0 10px 26px rgba(0,0,0,.5),inset 0 0 60px rgba(245,197,66,.18)}", 'gold vars')
rep(".stadiumFrame.themeRoyal #matchPitch{background:repeating-linear-gradient(90deg,#17694a 0 52px,#11523a 52px 104px);box-shadow:0 0 0 5px rgba(220,38,38,.30),0 10px 26px rgba(0,0,0,.5)}",
    ".stadiumFrame.themeRoyal{--g1:#17694a;--g2:#11523a}\n.stadiumFrame.themeRoyal #matchPitch{box-shadow:0 0 0 5px rgba(220,38,38,.30),0 10px 26px rgba(0,0,0,.5)}", 'royal vars')
rep(".stadiumFrame.hybrid #matchPitch{background:repeating-linear-gradient(90deg,#23a05c 0 40px,#177a44 40px 80px,#1d8a4f 80px 120px,#13663d 120px 160px)}",
    ".stadiumFrame.hybrid{--g1:#23a05c;--g2:#177a44}", 'hybrid vars')
rep("radial-gradient(circle,rgba(255,255,255,.13) 1px,transparent 1.6px),",
    "radial-gradient(circle,var(--seat,rgba(255,255,255,.13)) 1px,transparent 1.6px),", 'seat var')

CSS5 = """
/* --- v5 engine/stadium/editor --- */
.stadiumFrame.patH #matchPitch{background:repeating-linear-gradient(0deg,var(--g1) 0 52px,var(--g2) 52px 104px)}
.stadiumFrame.patCheck #matchPitch{background:repeating-linear-gradient(0deg,var(--g1) 0 42px,var(--g2) 42px 84px),repeating-linear-gradient(90deg,rgba(0,0,0,0) 0 42px,rgba(0,0,0,.22) 42px 84px)}
.stadiumFrame.patPlain #matchPitch{background:linear-gradient(180deg,var(--g1),var(--g2))}
.stadiumFrame.patV #matchPitch{background:repeating-linear-gradient(90deg,var(--g1) 0 52px,var(--g2) 52px 104px)}
.adBoard{position:relative;z-index:6;margin:5px auto 0;width:94%;background:linear-gradient(90deg,#0b1220,#1b2f4d 50%,#0b1220);border:1px solid rgba(245,197,66,.4);color:#ffe08a;border-radius:8px;padding:4px 12px;font-weight:bold;font-size:13px;text-align:center;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-shadow:0 0 8px rgba(245,197,66,.35)}
.refTok{background:repeating-linear-gradient(45deg,#151515 0 5px,#f5c542 5px 10px)!important;border-color:#fff!important;z-index:6}
.gkTok{box-shadow:0 0 0 2px #2ee57a,0 3px 9px rgba(0,0,0,.6)}
.mToken.sentOff{filter:grayscale(1);opacity:.4}
.mToken.celebrate{animation:celeJump .45s ease-in-out infinite alternate}
@keyframes celeJump{from{margin-top:0}to{margin-top:-9px}}
.replaying .mToken,.replaying #ball{transition:none!important}
.tacControls{display:flex;flex-wrap:wrap;gap:9px;margin-top:10px;align-items:flex-end}
.tacControls label{font-size:12.5px;color:var(--muted);display:flex;flex-direction:column;gap:4px;flex:1;min-width:118px;font-weight:bold}
.tacSel{padding:8px 10px;font-size:13px}
.commHead{font-weight:bold;margin-bottom:8px;color:var(--gold2);font-size:15px}
#replayBtn{border-color:#4da3ff!important;color:#bcd9ff!important}
.token{cursor:grab;touch-action:none}
.token:active{cursor:grabbing}
.capBadge{position:absolute;bottom:-15px;left:50%;transform:translateX(-50%);background:var(--gold);color:#231a02;font-size:10px;font-weight:bold;padding:1px 9px;border-radius:99px;white-space:nowrap;z-index:6;box-shadow:0 2px 6px rgba(0,0,0,.4)}
.colorDot{width:28px;height:28px;border-radius:50%;border:2.5px solid #fff;cursor:pointer;padding:0;flex-shrink:0}
.colorDot.on{box-shadow:0 0 0 3px var(--gold)}
.patBtn.on,.postBtn.on{background:var(--gold)!important;color:#231a02!important;border-color:var(--gold)!important}
"""
rep('@media(max-width:960px){', CSS5 + '\n@media(max-width:960px){', 'CSS v5')

# ---------- HTML: stats rows ----------
rep("""<div class="msRow"><span class="msLbl" style="width:150px">🎯 شوت‌ها (من ـ حریف)</span><span class="msVal" id="msShots">۰ - ۰</span><span class="muted" style="font-size:12.5px">در چارچوب: <b id="msOn" style="color:#fff">۰ - ۰</b></span></div>""",
    """<div class="msRow"><span class="msLbl" style="width:150px">🎯 شوت‌ها (من ـ حریف)</span><span class="msVal" id="msShots">۰ - ۰</span><span class="muted" style="font-size:12.5px">در چارچوب: <b id="msOn" style="color:#fff">۰ - ۰</b></span></div>
      <div class="msRow"><span class="msLbl" style="width:150px">🏳️ کرنر (من ـ حریف)</span><span class="msVal" id="msCorners">۰ - ۰</span><span class="muted" style="font-size:12.5px">خطا: <b id="msFouls" style="color:#fff">۰ - ۰</b></span></div>
      <div class="msRow"><span class="msLbl" style="width:150px">🎯 دقت پاس (من ـ حریف)</span><span class="msVal" id="msPass">۰٪ ـ ۰٪</span><span class="muted" style="font-size:12.5px">امید گلزنی: <b id="msXg" style="color:#fff">۰ - ۰</b></span></div>
      <div class="msRow"><span class="msLbl" style="width:150px">🟨 کارت (من ـ حریف)</span><span class="msVal" id="msCards">۰ - ۰</span><span class="muted" style="font-size:12.5px">سیو دروازه‌بان: <b id="msSaves" style="color:#fff">۰ - ۰</b></span></div>""", 'stats rows')

# boards
rep('<span class="flood f4"></span>', '<span class="flood f4"></span>\n          <div class="adBoard" id="adTop"></div>', 'board top')
rep('<div id="goalFlash" class="hidden">⚽ گل!</div>\n          </div>\n        </div>',
    '<div id="goalFlash" class="hidden">⚽ گل!</div>\n          </div>\n          <div class="adBoard" id="adBot"></div>\n        </div>', 'board bot')

# speed buttons Persian
rep('<button class="speedBtn on" data-speed="1" onclick="setSpeed(1)">1x</button>', '<button class="speedBtn on" data-speed="1" onclick="setSpeed(1)">۱×</button>', 'sp1')
rep('<button class="speedBtn" data-speed="2" onclick="setSpeed(2)">2x</button>', '<button class="speedBtn" data-speed="2" onclick="setSpeed(2)">۲×</button>', 'sp2')
rep('<button class="speedBtn" data-speed="4" onclick="setSpeed(4)">4x</button>', '<button class="speedBtn" data-speed="4" onclick="setSpeed(4)">۴×</button>', 'sp4')

# mentality 5 + tac controls + replay
old_mental = """        <div class="mentalBtns">
          <button class="mentalBtn" id="btnMentalDef" onclick="setMental('def')">🛡️ دفاعی</button>
          <button class="mentalBtn on" id="btnMentalBal" onclick="setMental('bal')">⚖️ متعادل</button>
          <button class="mentalBtn" id="btnMentalAtt" onclick="setMental('att')">🔥 حمله‌ای</button>
        </div>"""
new_mental = """        <div class="mentalBtns" id="mentalRow">
          <button class="mentalBtn mental5" data-mental="-2" onclick="setMental5(-2)">🚌 فوق تدافعی</button>
          <button class="mentalBtn mental5" data-mental="-1" onclick="setMental5(-1)">🛡️ تدافعی</button>
          <button class="mentalBtn mental5 on" data-mental="0" onclick="setMental5(0)">⚖️ متعادل</button>
          <button class="mentalBtn mental5" data-mental="1" onclick="setMental5(1)">🔥 هجومی</button>
          <button class="mentalBtn mental5" data-mental="2" onclick="setMental5(2)">🚀 فوق هجومی</button>
        </div>
        <div class="tacControls">
          <label>🎛️ سیستم بازی<select class="inp tacSel" id="liveFormationSel" onchange="setLiveFormation(this.value)"></select></label>
          <label>🏃 پرسینگ<select class="inp tacSel" onchange="setTac('press',this.value)"><option value="0">عقب‌نشسته</option><option value="1" selected>متوسط</option><option value="2">فشار بالا</option></select></label>
          <label>🥁 ریتم بازی<select class="inp tacSel" onchange="setTac('tempo',this.value)"><option value="0">آرام</option><option value="1" selected>عادی</option><option value="2">سریع</option></select></label>
          <label>📏 خط دفاعی<select class="inp tacSel" onchange="setTac('line',this.value)"><option value="0">خط عقب</option><option value="1" selected>میانی</option><option value="2">خط جلو</option></select></label>
          <label> ↔️ عرض زمین<select class="inp tacSel" onchange="setTac('width',this.value)"><option value="0">باریک</option><option value="1" selected>عادی</option><option value="2">عریض</option></select></label>
          <button class="btn btnGhost hidden" id="replayBtn" onclick="playReplay()" style="flex:1;min-width:130px">🎬 بازپخش صحنه</button>
        </div>"""
rep(old_mental, new_mental, 'mental5 controls')

rep('<div class="commentary" id="commentary"></div>', '<div><div class="commHead">📡 رویدادهای زندهٔ مسابقه</div><div class="commentary" id="commentary"></div></div>', 'comm head')

# stadium card extra controls
STADIUM_EXTRA = """        <h4 style="font-size:13.5px;color:var(--muted);margin:14px 0 8px">🌿 طرح چمن زمین</h4>
        <div class="tacticBtns" id="patternBtns">
          <button class="patBtn tacticBtn on" data-pat="patV" onclick="setStadiumPattern('patV')">↕️ راه‌راه عمودی</button>
          <button class="patBtn tacticBtn" data-pat="patH" onclick="setStadiumPattern('patH')">↔️ راه‌راه افقی</button>
          <button class="patBtn tacticBtn" data-pat="patCheck" onclick="setStadiumPattern('patCheck')">🔲 شطرنجی</button>
          <button class="patBtn tacticBtn" data-pat="patPlain" onclick="setStadiumPattern('patPlain')">🟩 ساده</button>
        </div>
        <div class="rowFlex" style="margin:10px 0;align-items:center">
          <span class="muted" style="font-size:13px;font-weight:bold">🥅 رنگ تیر دروازه:</span>
          <button class="colorDot postDot on" data-post="#ffffff" style="background:#ffffff" onclick="setPostColor('#ffffff')" title="سفید"></button>
          <button class="colorDot postDot" data-post="#f5c542" style="background:#f5c542" onclick="setPostColor('#f5c542')" title="طلایی"></button>
          <button class="colorDot postDot" data-post="#e03131" style="background:#e03131" onclick="setPostColor('#e03131')" title="قرمز"></button>
          <button class="colorDot postDot" data-post="#4da3ff" style="background:#4da3ff" onclick="setPostColor('#4da3ff')" title="آبی"></button>
          <span class="muted" style="font-size:13px;font-weight:bold;margin-right:8px">💺 رنگ صندلی‌ها:</span>
          <select class="inp tacSel" id="seatSel" onchange="setSeatColor(this.value)" style="min-width:120px">
            <option value="rgba(255,255,255,.13)|stadium" selected>آبی کلاسیک</option>
            <option value="rgba(230,57,70,.55)|stadium">قرمز پرشور</option>
            <option value="rgba(245,197,66,.5)|stadium">طلایی</option>
            <option value="rgba(46,229,122,.45)|stadium">سبز</option>
            <option value="rgba(20,20,20,.7)|stadium">مشکی</option>
          </select>
        </div>
        <div class="rowFlex" style="margin-bottom:14px">
          <input id="boardTextInput" class="inp" type="text" placeholder="متن تبلیغات دور زمین... مثلاً: آرنا من ـ خانهٔ قهرمانی" maxlength="60" style="flex:1;min-width:200px">
          <button class="btn btnGreen" onclick="saveBoardText()">🪧 ثبت روی تابلوها</button>
        </div>
        <div class="shopGrid" id="stadiumShopGrid" style="margin-top:6px"></div>"""
rep('<div class="shopGrid" id="stadiumShopGrid" style="margin-top:6px"></div>', STADIUM_EXTRA, 'stadium extra')

# ---------- JS: formations ----------
rep(" '5-3-2':{def:5,mid:3,fwd:2,label:'دفاع مستحکم'}\n};",
    " '5-3-2':{def:5,mid:3,fwd:2,label:'دفاع مستحکم'},\n '3-4-3':{def:3,mid:4,fwd:3,label:'هجومی و پهن'},\n '4-1-4-1':{def:4,mid:5,fwd:1,label:'کنترل و ضدحمله'},\n '5-4-1':{def:5,mid:4,fwd:1,label:'فوق دفاعی'}\n};", 'formations add')
rep(" '5-3-2':[[50,90],[10,68],[30,75],[50,78],[70,75],[90,68],[30,52],[50,57],[70,52],[32,20],[68,20]]\n};",
    """ '5-3-2':[[50,90],[10,68],[30,75],[50,78],[70,75],[90,68],[30,52],[50,57],[70,52],[32,20],[68,20]],
 '3-4-3':[[50,90],[25,74],[50,79],[75,74],[15,50],[38,56],[62,56],[85,50],[20,26],[50,17],[80,26]],
 '4-1-4-1':[[50,90],[16,72],[38,76],[62,76],[84,72],[50,62],[15,44],[38,40],[62,40],[85,44],[50,16]],
 '5-4-1':[[50,90],[10,68],[30,75],[50,78],[70,75],[90,68],[14,48],[38,54],[62,54],[86,48],[50,16]]
};""", 'coords add')

# ---------- JS: save migration ----------
rep("const SAVE_KEY='fm_iran_2026_v3';", "const SAVE_KEY='fm_iran_2026_v5';", 'save key')
rep("function loadSave(){try{const d=localStorage.getItem(SAVE_KEY);if(!d)return null;const s=JSON.parse(d);return (s&&s.teams&&s.teams.length===16)?s:null}catch(e){return null}}",
    "function loadSave(){try{let d=localStorage.getItem(SAVE_KEY)||localStorage.getItem('fm_iran_2026_v3');if(!d)return null;const s=JSON.parse(d);return (s&&s.teams&&s.teams.length>=16)?s:null}catch(e){return null}}", 'loadSave fix')

# ensureDefaults + newGameState fields
rep(" S.stadiumCustom=Object.assign({name:'',theme:'classic',upgrades:{}},S.stadiumCustom||{});",
    """ S.stadiumCustom=Object.assign({name:'',theme:'classic',pattern:'patV',postColor:'#ffffff',seat:'rgba(255,255,255,.13)',boardText:'',upgrades:{}},S.stadiumCustom||{});
 if(!S.customCoords)S.customCoords={};
 if(S.captainId===undefined)S.captainId=null;
 if(!S.reports)S.reports=[];
 if(!S.cup)S.cup={stage:0,out:false};""", 'ensure v5 fields')
rep("stadiumCustom:{name:'',theme:'classic',upgrades:{}}",
    "stadiumCustom:{name:'',theme:'classic',pattern:'patV',postColor:'#ffffff',seat:'rgba(255,255,255,.13)',boardText:'',upgrades:{}}, customCoords:{}, captainId:null, reports:[], cup:{stage:0,out:false}", 'newgame v5 fields')

# Jalali helpers + duty (insert before renderAll)
rep("function renderAll(){",
    """function jalaliRoundDate(r,short){
 const base=new Date(2026,6,23);base.setDate(base.getDate()+(r-1)*7);
 try{
  if(short)return new Intl.DateTimeFormat('fa-IR',{day:'numeric',month:'short'}).format(base);
  return new Intl.DateTimeFormat('fa-IR',{weekday:'long',day:'numeric',month:'long',year:'numeric'}).format(base);
 }catch(e){return ''}
}
function setDuty(pid,d){
 const p=myTeam().players.find(x=>x.id===pid);if(!p)return;
 p.duty=d;sndClick();
 const lbl=d==='att'?'تهاجمی':d==='def'?'دفاعی':'متعادل';
 toast(`🎯 وظیفهٔ ${p.name} شد: ${lbl}`);openPlayer(S.myTeamId,pid);
}
function renderAll(){""", 'jalali+duty helpers')

# ---------- Persian audit ----------
rep("{id:'led',icon:'💡',name:'نورافکن LED',desc:'نورپردازی حرفه‌ای چهارگوشه ورزشگاه در پخش زنده',price:18,cap:2000}",
    "{id:'led',icon:'💡',name:'نورافکن مدرن',desc:'نورپردازی حرفه‌ای چهارگوشه ورزشگاه در پخش زنده',price:18,cap:2000}", 'led rename')
rep("{id:'vip',icon:'👑',name:'جایگاه VIP',desc:'ظرفیت +۸٬۰۰۰ نفر و درآمد هر بازی +۳ میلیارد تومان',price:40,cap:8000}",
    "{id:'vip',icon:'👑',name:'جایگاه ویژهٔ مهمانان',desc:'ظرفیت +۸٬۰۰۰ نفر و درآمد هر بازی +۳ میلیارد تومان',price:40,cap:8000}", 'vip rename')
rep('<div class="vsBadge">VS</div>', '<div class="vsBadge">⚔️</div>', 'vs badge')
rep("$('topTactic').textContent=S.tactic;", "$('topTactic').textContent=fa(S.tactic);", 'topTactic fa')
repall('<span dir="ltr">${S.tactic}</span>', '<span>${fa(S.tactic)}</span>', 'tactic span fa')
repall('<b class="gold" dir="ltr">${S.tactic}</b>', '<b class="gold">${fa(S.tactic)}</b>', 'tactic b fa')
repall('class="posDot" dir="ltr">${p.pos}', 'class="posDot">${POS_FA[p.pos]}', 'posDot persian')
# fixtures VS -> date
rep("${f.played?`${fa(f.hg)} - ${fa(f.ag)}`:'VS'}", "${f.played?`${fa(f.hg)} - ${fa(f.ag)}`:jalaliRoundDate(r,true)}", 'fixtures date')
# dashboard match date line
rep("<div style=\"font-size:13px;color:var(--gold2);font-weight:bold\">📅 هفتهٔ ${fa(S.week)} | لیگ برتر ایران | 🏟️ ورزشگاه ${isHome?stadiumNameOf(me):opp.stadium}</div>",
    "<div style=\"font-size:13px;color:var(--gold2);font-weight:bold\">📅 هفتهٔ ${fa(S.week)} ـ ${jalaliRoundDate(S.week)} | لیگ برتر ایران | 🏟️ ورزشگاه ${isHome?stadiumNameOf(me):opp.stadium}</div>", 'dashboard date')

# duty block in player modal
rep("""<div><span>🟨 کارت زرد / 🟥 قرمز</span><b>${fa(p.yellows||0)} / ${fa(p.reds||0)}</b></div>
      </div>""",
    """<div><span>🟨 کارت زرد / 🟥 قرمز</span><b>${fa(p.yellows||0)} / ${fa(p.reds||0)}</b></div>
      </div>
      ${mine?`<div style="margin-top:14px"><span class="muted" style="font-size:12.5px;display:block;margin-bottom:7px;font-weight:bold">🎯 وظیفهٔ تاکتیکی این بازیکن در زمین</span><div class="tacticBtns" style="margin:0">${[['att','تهاجمی'],['bal','متعادل'],['def','دفاعی']].map(([d,l])=>`<button class="tacticBtn ${(p.duty||'bal')===d?'on':''}" onclick="setDuty(${p.id},'${d}')">${l}</button>`).join('')}</div></div>`:''}""", 'duty modal')

open(HTML, 'w', encoding='utf-8').write(html)
print(f'done {orig//1024}KB -> {len(html)//1024}KB')
