#!/usr/bin/env python3
"""V3 upgrade: pure in-game stats, live match overhaul, shop/facilities, training costs, discipline."""
import re
HTML = '/home/user/football-manager-iran.html'
html = open(HTML, encoding='utf-8').read()
orig = len(html)

def rep(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        print(f'!! {label}: {n} occurrences')
    html = html.replace(old, new, 1)

def replace_func(start_marker, end_marker, new_text, label):
    global html
    s = html.index(start_marker)
    e = html.index(end_marker, s)
    html = html[:s] + new_text + html[e:]
    print(f'func replaced: {label}')

# ============ CSS ============
CSS = """
/* --- v3 effects --- */
body::before{content:'';position:fixed;inset:0;background:radial-gradient(600px 300px at 15% 10%,rgba(245,197,66,.10),transparent 60%),radial-gradient(700px 400px at 90% 90%,rgba(46,229,122,.12),transparent 60%);pointer-events:none;z-index:0}
.bg-orbs{position:fixed;inset:0;overflow:hidden;pointer-events:none;z-index:0}
.bg-orbs i{position:absolute;border-radius:50%;filter:blur(70px);opacity:.5;animation:orbFloat 14s ease-in-out infinite alternate}
.bg-orbs i:nth-child(1){width:340px;height:340px;background:rgba(18,183,106,.35);top:-80px;left:-60px}
.bg-orbs i:nth-child(2){width:280px;height:280px;background:rgba(245,197,66,.28);bottom:-70px;right:8%;animation-delay:-5s}
.bg-orbs i:nth-child(3){width:220px;height:220px;background:rgba(77,163,255,.22);top:42%;left:62%;animation-delay:-9s}
@keyframes orbFloat{from{transform:translate(0,0) scale(1)}to{transform:translate(50px,40px) scale(1.15)}}
#startScreen,#gameApp{position:relative;z-index:1}
.card{transition:transform .25s ease,border-color .25s ease}
.card:hover{border-color:rgba(255,255,255,.22)}
.btn{position:relative;overflow:hidden}
.btn::after{content:'';position:absolute;top:0;left:-80%;width:50%;height:100%;background:linear-gradient(100deg,transparent,rgba(255,255,255,.45),transparent);transform:skewX(-20deg);transition:left .5s ease}
.btn:hover::after{left:130%}
.navBadge{display:none;background:#c92a2a;color:#fff;border-radius:99px;padding:1px 8px;font-size:11.5px;font-weight:bold;margin-right:auto}
.pcard{transform-style:preserve-3d;transition:transform .18s ease}
@keyframes fadeIn{from{opacity:0;transform:translateY(14px) scale(.995)}to{opacity:1;transform:none}}
.shopGrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(215px,1fr));gap:15px}
.shopCard{background:linear-gradient(170deg,rgba(255,255,255,.10),rgba(255,255,255,.03));border:1px solid var(--line);border-radius:17px;padding:18px 15px;text-align:center;transition:.22s}
.shopCard:hover{transform:translateY(-6px);border-color:var(--gold);box-shadow:0 16px 34px rgba(0,0,0,.45)}
.shopIcon{font-size:44px;line-height:1.2;filter:drop-shadow(0 6px 12px rgba(0,0,0,.4))}
.shopName{font-weight:bold;font-size:16px;margin:8px 0 5px}
.shopDesc{color:var(--muted);font-size:12.5px;line-height:1.8;min-height:44px}
.shopPrice{color:var(--gold2);font-weight:bold;margin-top:8px}
.invRow,.facRow{display:flex;align-items:center;gap:12px;background:rgba(0,0,0,.22);border:1px solid var(--line);border-radius:14px;padding:12px 14px;margin-bottom:10px}
.facPips{color:var(--gold);letter-spacing:3px;font-size:13px;margin-top:3px}
#matchPitch .boxT{left:0;top:50%;width:15%;height:54%;transform:translateY(-50%);border:2px solid rgba(255,255,255,.5);border-left:none}
#matchPitch .boxB{left:auto;right:0;top:50%;width:15%;height:54%;transform:translateY(-50%);border:2px solid rgba(255,255,255,.5);border-right:none;bottom:auto}
#matchPitch .midLine{left:50%;top:12px;bottom:12px;right:auto;width:2px;height:auto}
.mToken{transition:left .38s linear,top .38s linear;width:15px;height:15px;border-width:2.5px}
.matchStatsBar .msRow{display:flex;align-items:center;gap:10px;font-size:13px;margin-bottom:8px}
.matchStatsBar .msLbl{color:var(--muted);white-space:nowrap}
.matchStatsBar .msVal{min-width:58px;font-weight:bold}
.matchStatsBar .barTrack{flex:1}
.momTrack{position:relative;flex:1;height:12px;background:rgba(0,0,0,.45);border:1px solid rgba(255,255,255,.15);border-radius:99px;overflow:hidden}
.momTrack::after{content:'';position:absolute;left:50%;top:0;width:2px;height:100%;background:rgba(255,255,255,.5)}
#momFill{height:100%;width:0;transition:all .4s ease}
.speedRow{display:flex;gap:8px;align-items:center;margin-top:12px;flex-wrap:wrap}
.speedBtn{background:rgba(255,255,255,.08);border:1px solid var(--line);color:#fff;border-radius:10px;padding:8px 15px;font-weight:bold;direction:ltr}
.speedBtn.on{background:var(--gold);color:#231a02;border-color:var(--gold)}
.subPanel{background:rgba(0,0,0,.35);border:1px solid var(--line);border-radius:14px;padding:12px 14px;margin-top:12px}
.subPanel select option{color:#000}
#preMatch{position:fixed;inset:0;z-index:95;display:flex;align-items:center;justify-content:center;padding:16px;background:radial-gradient(700px 400px at 50% 0%,rgba(46,229,122,.25),transparent 60%),rgba(2,10,5,.94);backdrop-filter:blur(4px)}
.preInner{width:min(760px,100%);text-align:center;padding:34px 22px}
.preLeague{color:var(--gold2);font-weight:bold;font-size:15px;margin-bottom:22px}
.preTeams{display:flex;align-items:center;justify-content:center;gap:26px;flex-wrap:wrap}
.preTeam{text-align:center;min-width:160px}
.preName{font-size:21px;font-weight:bold;margin-top:10px}
.preVS{font-size:44px;font-weight:bold;color:var(--gold);background:rgba(0,0,0,.5);border:3px solid var(--gold);border-radius:50%;width:92px;height:92px;display:flex;align-items:center;justify-content:center;animation:vsPulse 1s ease-in-out infinite alternate;direction:ltr;flex-shrink:0}
@keyframes vsPulse{from{transform:scale(1)}to{transform:scale(1.09);box-shadow:0 0 34px rgba(245,197,66,.45)}}
.fromRight{animation:slideInR .8s cubic-bezier(.2,.9,.3,1.2) both}
.fromLeft{animation:slideInL .8s cubic-bezier(.2,.9,.3,1.2) both}
@keyframes slideInR{from{opacity:0;transform:translateX(70px)}to{opacity:1;transform:none}}
@keyframes slideInL{from{opacity:0;transform:translateX(-70px)}to{opacity:1;transform:none}}
.preBar{height:10px;background:rgba(255,255,255,.12);border-radius:99px;overflow:hidden;margin-top:24px}
#preBarFill{height:100%;width:0;background:linear-gradient(90deg,#12b76a,#ffe08a);transition:width .6s ease}
#confettiCanvas{position:fixed;inset:0;pointer-events:none;z-index:150;display:none}
"""
rep('@media(max-width:960px){', CSS + '\n@media(max-width:960px){', 'CSS v3')

# ============ HTML insertions ============
rep('<body>', '<body>\n<div class="bg-orbs"><i></i><i></i><i></i></div>', 'bg orbs')
rep('<button class="navBtn" data-sec="transfers" onclick="showSection(\'transfers\',this)">🔄 بازار نقل‌وانتقالات</button>',
    '<button class="navBtn" data-sec="transfers" onclick="showSection(\'transfers\',this)">🔄 بازار نقل‌وانتقالات</button>\n    <button class="navBtn" data-sec="shop" onclick="showSection(\'shop\',this)">🛒 فروشگاه و امکانات <span class="navBadge" id="shopBadge"></span></button>', 'nav shop')

SHOP_HTML = """
    <!-- SHOP -->
    <section id="sec-shop" class="page">
      <div class="card" style="margin-bottom:16px">
        <h3>🛒 فروشگاه باشگاه و امکانات</h3>
        <p class="muted" style="font-size:13.5px;line-height:1.9">آیتم بخر، کارت‌های خفن بگیر و امکانات باشگاه رو ارتقا بده تا توی بازی اثرشو ببینی! بودجهٔ فعلی: <b class="gold" id="shopBudget">—</b></p>
      </div>
      <div class="shopGrid" id="shopGrid"></div>
      <div class="grid2" style="margin-top:16px">
        <div class="card"><h3>🎒 کوله و آیتم‌های من</h3><div id="inventoryList"></div></div>
        <div class="card"><h3>🏗️ امکانات باشگاه</h3><div id="facilityList"></div></div>
      </div>
    </section>

    <!-- LEAGUE -->"""
rep('    <!-- LEAGUE -->', SHOP_HTML, 'shop section')

rep('<div id="packArea" style="margin-top:14px"></div>',
    '<div id="trainInfo" class="muted" style="font-size:13px;line-height:1.9;margin-top:10px"></div>\n          <div id="packArea" style="margin-top:10px"></div>', 'train info div')

for old, new in [
    ('شوت مهاجم‌ها بهتر می‌شه', 'هزینه ۲ میلیارد ـ شوت مهاجم‌ها بهتر می‌شه'),
    ('دفاع و دروازه‌بان قوی‌تر', 'هزینه ۲ میلیارد ـ دفاع قوی‌تر'),
    ('روحیهٔ تیم بالا می‌ره', 'هزینه ۱ میلیارد ـ روحیه بالا'),
    ('آمادگی جسمی برمی‌گرده', 'هزینه ۱ میلیارد ـ ریکاوری کامل'),
]:
    c = html.count(old); print('train btn text', c, old[:20]); html = html.replace(old, new)

PREMATCH = """<div id="preMatch" class="hidden">
  <div class="preInner card">
    <div class="preLeague" id="preLeagueTxt">🏆 لیگ برتر ایران</div>
    <div class="preTeams">
      <div class="preTeam fromRight" id="preHome"></div>
      <div class="preVS" id="preCount">3</div>
      <div class="preTeam fromLeft" id="preAway"></div>
    </div>
    <div id="preMeta" class="muted" style="margin-top:20px;line-height:2;font-size:14px"></div>
    <div class="preBar"><div id="preBarFill"></div></div>
    <p class="muted" style="margin-top:14px;font-size:13px">🎮 مسابقه به‌صورت زنده برگزار می‌شه...</p>
  </div>
</div>

"""
rep('<div id="matchOverlay" class="hidden">', PREMATCH + '<div id="matchOverlay" class="hidden">', 'prematch html')

STATS_BAR = """    <div class="matchStatsBar card" style="padding:13px 16px;margin-bottom:12px">
      <div class="msRow"><span class="msLbl" style="width:150px">🎛️ مالکیت توپ: من ـ حریف</span><span class="msVal" id="msPossMe">۵۰٪</span><div class="barTrack"><div class="barFill" id="msPossFill" style="width:50%"></div></div><span class="msVal" id="msPossOpp">۵۰٪</span></div>
      <div class="msRow"><span class="msLbl" style="width:150px">🎯 شوت‌ها (من ـ حریف)</span><span class="msVal" id="msShots">۰ - ۰</span><span class="muted" style="font-size:12.5px">در چارچوب: <b id="msOn" style="color:#fff">۰ - ۰</b></span></div>
      <div class="msRow" style="margin-bottom:0"><span class="msLbl" style="width:150px">⚔️ برتری بازی</span><div class="momTrack"><div id="momFill"></div></div><span class="muted" style="font-size:12px">حریف ↔ تو</span></div>
    </div>
    <div class="matchGrid">"""
rep('    <div class="matchGrid">', STATS_BAR, 'match stats bar')

SPEED_ROW = """        <div class="speedRow">
          <button class="btn btnGhost" id="pauseBtn" onclick="togglePause()" style="padding:9px 18px">⏸️ مکث</button>
          <button class="speedBtn on" data-speed="1" onclick="setSpeed(1)">1x</button>
          <button class="speedBtn" data-speed="2" onclick="setSpeed(2)">2x</button>
          <button class="speedBtn" data-speed="4" onclick="setSpeed(4)">4x</button>
          <span class="muted" style="font-size:12.5px">سرعت پخش زنده</span>
        </div>
        <div class="mentalBtns">"""
rep('        <div class="mentalBtns">', SPEED_ROW, 'speed row')

SUB_PANEL = """        <div class="subPanel">
          <b>🔄 تعویض بازیکن</b> <span class="muted" id="subCount" style="font-size:12.5px"></span>
          <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:9px">
            <select id="subOut" class="inp" style="flex:1;min-width:150px;padding:9px 11px;font-size:13px"></select>
            <select id="subIn" class="inp" style="flex:1;min-width:150px;padding:9px 11px;font-size:13px"></select>
            <button class="btn btnGreen" onclick="applySub()" style="padding:9px 18px">انجام تعویض</button>
          </div>
          <p class="muted" style="font-size:12px;margin-top:7px">بازیکن خروجی و ورودی از نیمکت رو انتخاب کن. حداکثر ۳ تعویض در هر بازی.</p>
        </div>
        <div class="mentalBtns">
          <button class="btn btnGhost" id="skipBtn\""""
rep('        <div class="mentalBtns">\n          <button class="btn btnGhost" id="skipBtn"', SUB_PANEL, 'sub panel')

rep('<div id="toast"></div>', '<canvas id="confettiCanvas"></canvas>\n<div id="toast"></div>', 'confetti canvas')

# ============ JS: state purity (game stats start at 0, real stats = reference only) ============
rep("const SAVE_KEY='fm_iran_2026_v2';", "const SAVE_KEY='fm_iran_2026_v3';", 'save key v3')
rep('     goals, assists, apps, minutes, yellows:yellow, reds:red,',
    '     goals:0, assists:0, apps:0, minutes:0, yellows:0, reds:0,\n     refApps:apps, refMinutes:minutes, refGoals:goals, refAssists:assists, refYellow:yellow, refRed:red,', 'pure game stats')
rep('morale:Math.round(clamp(66+R()*24+(apps>=10?6:0),50,98)),',
    'morale:Math.round(clamp(66+R()*24,50,98)),', 'morale pure')
rep('buff:{att:0,def:0,team:0}, packWeek:0, streak:0, trophies:0, season:1',
    'buff:{att:0,def:0,team:0}, packWeek:0, streak:0, trophies:0, season:1,\n   fans:55, inventory:{}, facilities:{training:1,stadium:1,medical:1,academy:1}, trainingsThisWeek:0, totalWages:0', 'new state fields')
rep("'📊 اطلاعات تیم‌ها و بازیکنان (لوگو، عکس، سن، قد، پای تخصصی و آمار واقعی فصل) از فوتبال ۱۱ ـ فصل ۲۰۲۶/۲۷ به‌روز شده است.'",
    "'📊 عکس، سن، قد و مشخصات واقعی بازیکنان از فوتبال ۱۱ به‌روز شده؛ اما آمار گل، بازی و آقای گل داخل این بازی فقط از مسابقه‌هایی حساب می‌شه که خودت اینجا بازی می‌کنی!'", 'news purity')
rep('و آمار فصل لیگ برتر', 'و آمار مرجع فصل لیگ برتر (آمار داخل بازی فقط از بازی‌های خودت حساب می‌شه)', 'footer purity')

# ensureDefaults + renderAll wiring
rep("function renderAll(){\n if(!S)return;",
    "function ensureDefaults(){\n if(!S)return;\n if(S.fans==null)S.fans=55;\n S.inventory=S.inventory||{};\n S.facilities=Object.assign({training:1,stadium:1,medical:1,academy:1},S.facilities||{});\n if(S.trainingsThisWeek==null)S.trainingsThisWeek=0;\n if(S.totalWages==null)S.totalWages=0;\n}\nfunction renderAll(){\n if(!S)return;\n ensureDefaults();", 'ensureDefaults')
rep('renderDashboard();renderSquad();renderFormation();renderMarket();renderLeague();renderFixtures();',
    "renderDashboard();renderSquad();renderFormation();renderMarket();renderLeague();renderFixtures();if($('shopGrid'))renderShop();", 'renderAll shop')

# nav titles / section switching
rep("transfers:'🔄 بازار نقل‌وانتقالات',league:", "transfers:'🔄 بازار نقل‌وانتقالات',shop:'🛒 فروشگاه و امکانات',league:", 'page title shop')
rep("if(sec==='transfers')renderMarket();", "if(sec==='transfers')renderMarket();\n if(sec==='shop')renderShop();", 'showSection shop')

# suspensions in bestXI + teamStrengths override
rep('const pool=[...team.players].sort((a,b)=>effRating(b)-effRating(a));',
    'const pool=[...team.players].filter(p=>!p.suspended).sort((a,b)=>effRating(b)-effRating(a));', 'bestXI suspended')
rep("function teamStrengths(team,tactic,isMine){\n const xi=bestXI(team,tactic||'4-3-3');",
    "function teamStrengths(team,tactic,isMine,xiOverride){\n const xi=xiOverride||bestXI(team,tactic||'4-3-3');", 'strengths override')

# trainInfo in dashboard
rep("$('packArea').innerHTML=",
    "const trEl=$('trainInfo');if(trEl)trEl.innerHTML=`🏋️ سهمیه تمرین این هفته: <b class=\"gold\">${fa(2-(S.trainingsThisWeek||0))} جلسه</b> باقی مونده | سطح کمپ تمرینی: <b>${fa((S.facilities&&S.facilities.training)||1)}</b> | 🚫 بازیکن محروم: <b>${fa(me.players.filter(p=>p.suspended).length)}</b>`;\n $('packArea').innerHTML=", 'trainInfo render')
# finance extras
rep("<div><span>🏟️ ورزشگاه</span><b>${me.stadium||'—'} (${fa(me.capacity||0)} نفر)</b></div>",
    """<div><span>🏟️ ورزشگاه</span><b>${me.stadium||'—'} (${fa(me.capacity||0)} نفر)</b></div>
   <div><span>📣 محبوبیت هواداران</span><b>${fa(Math.round(S.fans||55))} از ۱۰۰</b></div>
   <div><span>🏟️ سطح ورزشگاه / تمرین</span><b>سطح ${fa((S.facilities&&S.facilities.stadium)||1)} / ${fa((S.facilities&&S.facilities.training)||1)}</b></div>
   <div><span>💸 مجموع حقوق پرداختی</span><b>${fa(S.totalWages||0)} میلیارد</b></div>
   <div><span>🎒 آیتم‌های کوله</span><b>${fa(Object.values(S.inventory||{}).reduce((a,b)=>a+b,0))} عدد</b></div>""", 'finance extras')

# squad card suspension badge
rep('<div class="pcMorale">روحیه ❤️ ${fa(Math.round(p.morale))} | ⚽ ${fa(p.goals)} گل</div>',
    "<div class=\"pcMorale\">روحیه ❤️ ${fa(Math.round(p.morale))} | ⚽ ${fa(p.goals)} گل${p.suspended?' | 🚫 محروم':''}</div>", 'card suspended')

# modal: suspended badge + reference stats box
rep('<span class="muted" style="font-size:13px">${POS_FA[p.pos]} ـ ${team.name} ـ پیراهن ${fa(p.num)}</span>',
    "<span class=\"muted\" style=\"font-size:13px\">${POS_FA[p.pos]} ـ ${team.name} ـ پیراهن ${fa(p.num)}</span>${p.suspended?'<span style=\"background:#c92a2a;color:#fff;border-radius:8px;padding:2px 9px;font-size:12px;font-weight:bold\">🚫 محروم از بازی بعد</span>':''}", 'modal suspended')
REF_BOX = """      <div style="background:rgba(77,163,255,.10);border:1px dashed rgba(77,163,255,.45);border-radius:12px;padding:11px 13px;margin:4px 0 12px;font-size:13px;line-height:1.9">
        <b>📚 آمار واقعی فصل (مرجع فوتبال ۱۱ ـ خارج از بازی شما)</b><br>
        بازی: <b>${p.refApps!=null?fa(p.refApps):'—'}</b> | دقیقه: <b>${p.refMinutes!=null?fa(p.refMinutes):'—'}</b> | گل: <b>${p.refGoals!=null?fa(p.refGoals):'—'}</b> | پاس گل: <b>${p.refAssists!=null?fa(p.refAssists):'—'}</b> | زرد/قرمز: <b>${p.refYellow!=null?fa(p.refYellow):'—'}/${p.refRed!=null?fa(p.refRed):'—'}</b><br>
        <span class="muted" style="font-size:12px">⚠️ آمار داخل بازی (گل، بازی، پاس گل و آقای گل) فقط از مسابقه‌هایی که اینجا بازی می‌کنی حساب می‌شه.</span>
      </div>
      ${mine?`"""
rep('      ${mine?`', REF_BOX, 'modal ref box')

# ============ TRAIN (costs, weekly limit, facility scaling) ============
NEW_TRAIN = """function train(type){
 const me=myTeam();const xi=bestXI(me,S.tactic);
 const costs={att:2,def:2,team:1,rest:1};const cost=costs[type]||1;
 if(type!=='rest'&&(S.trainingsThisWeek||0)>=2){toast('⚠️ سهمیه تمرین این هفته پر شده (۲ جلسه)! بعد از بازی بعدی دوباره تمرین کن.');return}
 if(S.budget<cost){toast('💰 بودجه کافی نیست! امروز خرج نکن، از فروشگاه هم نمی‌تونی بخری.');return}
 S.budget-=cost;
 const L=(S.facilities&&S.facilities.training)||1;
 const gain=2+(L>=3?1:0)+(L>=5?1:0);
 const nP=Math.min(6,2+L);
 if(type==='rest'){
   me.players.forEach(p=>p.fitness=clamp(p.fitness+20,0,100));
   me.players.forEach(p=>p.morale=clamp(p.morale+2,0,100));
   addNews('😴 بازیکنان استراحت و ریکاوری کردن و آمادگی جسمی برگشت.');
   toast('😴 تیم ریکاوری کرد — آمادگی جسمی بالا رفت');
 }else{
   S.trainingsThisWeek=(S.trainingsThisWeek||0)+1;
   if(type==='att'){
     const fw=me.players.filter(p=>p.pos==='FW'||p.pos==='MF');
     for(let i=0;i<nP;i++){const p=pick(fw);if(p.st.sho<97){p.st.sho++;if(Math.random()<0.35)p.rating=Math.min(97,p.rating+1);p.value=playerValue(p.rating,p.age,p.pos)}}
     xi.forEach(p=>{p.fitness=clamp(p.fitness-6,0,100);p.morale=clamp(p.morale+3,0,100)});
     S.buff.att=clamp(S.buff.att+gain,0,9);
     addNews(`🎯 تمرین حمله برگزار شد (اثر +${fa(gain)} برای بازی بعدی).`);
     toast('🎯 تمرین حمله انجام شد!');
   }else if(type==='def'){
     const df=me.players.filter(p=>p.pos==='DF'||p.pos==='GK');
     for(let i=0;i<nP;i++){const p=pick(df);if(p.st.def<97){p.st.def++;if(Math.random()<0.35)p.rating=Math.min(97,p.rating+1);p.value=playerValue(p.rating,p.age,p.pos)}}
     xi.forEach(p=>{p.fitness=clamp(p.fitness-5,0,100);p.morale=clamp(p.morale+2,0,100)});
     S.buff.def=clamp(S.buff.def+gain,0,9);
     addNews(`🛡️ تمرین دفاع برگزار شد (اثر +${fa(gain)} برای بازی بعدی).`);
     toast('🛡️ تمرین دفاع انجام شد!');
   }else{
     xi.forEach(p=>{p.morale=clamp(p.morale+6,0,100);p.fitness=clamp(p.fitness-3,0,100)});
     S.buff.team=clamp(S.buff.team+gain,0,9);
     addNews(`🤝 تمرین تیمی برگزار شد (اثر هماهنگی +${fa(gain)}).`);
     toast('🤝 روحیه و هماهنگی تیم بالا رفت!');
   }
   const med=(S.facilities&&S.facilities.medical)||1;
   const ic=Math.max(0.03,0.09-med*0.012);
   if(Math.random()<ic){
     const p=pick(xi);p.fitness=clamp(p.fitness-32,5,100);p.morale=clamp(p.morale-8,0,100);
     addNews(`🚑 ${p.name} در تمرین مصدوم شد و مدتی از ترکیب دور می‌مونه!`);
     toast(`🚑 ${p.name} در تمرین مصدوم شد!`);
   }
 }
 renderAll();
}
"""
replace_func('function train(type){', '\nfunction openPack', NEW_TRAIN, 'train')

# pack confetti
rep("toast(`🃏 ${p.name} رو گرفتی!`);", "confettiBurst(70);toast(`🃏 ${p.name} رو گرفتی!`);", 'pack confetti')

# ============ SHOP ============
SHOP_JS = """
/* ---------------- SHOP & FACILITIES ---------------- */
const SHOP_ITEMS=[
 {id:'energy',icon:'⚡',name:'نوشیدنی انرژی‌زا',desc:'آمادگی جسمی همه بازیکنان +۲۵',price:3},
 {id:'morale',icon:'❤️',name:'کارت روحیه تیم',desc:'روحیه تیم +۱۵ و محبوبیت هواداران +۵',price:4},
 {id:'training',icon:'🏋️',name:'کارت تمرین ویژه مربی',desc:'حمله، دفاع و هماهنگی تیمی برای بازی بعدی هرکدام +۳',price:6},
 {id:'medical',icon:'🚑',name:'کارت پزشکی پیشرفته',desc:'همه بازیکنان خسته (زیر ۶۵ آمادگی) تا ۹۰ ترمیم می‌شن',price:5},
 {id:'boots',icon:'👟',name:'کفش طلایی مهاجم',desc:'شوت ۳ مهاجم برتر تیم +۲ (دائمی)',price:12},
 {id:'gloves',icon:'🧤',name:'دستکش طلایی دروازه‌بان',desc:'واکنش و شیرجه ۲ دروازه‌بان برتر +۳ (دائمی)',price:10},
 {id:'fans',icon:'📣',name:'کمپین هواداری',desc:'محبوبیت هواداران +۱۵ و جذب اسپانسر +۸ میلیارد تومان',price:7},
 {id:'packSilver',icon:'🃏',name:'بسته کارت نقره‌ای',desc:'یک بازیکن جوان تصادفی با امتیاز ۷۴ تا ۸۳ به تیم اضافه می‌شه',price:8},
 {id:'packGold',icon:'🌟',name:'بسته کارت طلایی',desc:'یک ستاره آماده با امتیاز ۸۱ تا ۸۸ به تیم اضافه می‌شه',price:22},
 {id:'packLegend',icon:'👑',name:'بسته کارت افسانه‌ای',desc:'یک سوپراستار با امتیاز ۸۶ تا ۹۱! شانس کم، قدرت زیاد',price:55}
];
const FACILITY_DEFS=[
 {id:'training',icon:'🏋️',name:'کمپ تمرینی',desc:'هر سطح: تمرین‌ها قوی‌تر، بازیکنان بیشتری در هر جلسه پیشرفت می‌کنن'},
 {id:'stadium',icon:'🏟️',name:'ورزشگاه',desc:'هر سطح: درآمد هر بازی خانگی +۲ میلیارد تومان'},
 {id:'medical',icon:'🏥',name:'مرکز پزشکی',desc:'هر سطح: ریکاوری هفتگی بهتر و ریسک مصدومیت در تمرین کمتر'},
 {id:'academy',icon:'🎓',name:'آکادمی جوانان',desc:'هر سطح: بازیکن‌های بسته‌ها جوان‌تر و قوی‌تر می‌شن'}
];
function invCount(){return Object.values(S.inventory||{}).reduce((a,b)=>a+b,0)}
function renderShop(){
 if(!S||!$('shopGrid'))return;
 const badge=$('shopBadge');if(badge){const c=invCount();badge.textContent=c?fa(c):'';badge.style.display=c?'inline-block':'none'}
 if($('shopBudget'))$('shopBudget').textContent=fa(S.budget)+' میلیارد تومان';
 $('shopGrid').innerHTML=SHOP_ITEMS.map(it=>{
   const cant=S.budget<it.price;
   return `<div class="shopCard"><div class="shopIcon">${it.icon}</div><div class="shopName">${it.name}</div><div class="shopDesc">${it.desc}</div><div class="shopPrice">💰 ${fa(it.price)} میلیارد</div><button class="btn ${cant?'btnGhost':''}" ${cant?'disabled':''} onclick="buyItem('${it.id}')" style="width:100%;margin-top:10px">خرید و افزودن به کوله</button></div>`;
 }).join('');
 const rows=SHOP_ITEMS.filter(it=>(S.inventory[it.id]||0)>0);
 $('inventoryList').innerHTML=rows.length?rows.map(it=>`<div class="invRow"><span style="font-size:26px">${it.icon}</span><div style="flex:1;min-width:0"><b>${it.name}</b> <span class="gold">× ${fa(S.inventory[it.id])}</span><div class="muted" style="font-size:12.5px">${it.desc}</div></div><button class="btn btnGreen" style="padding:9px 18px;flex-shrink:0" onclick="useItem('${it.id}')">استفاده کن</button></div>`).join(''):'<p class="muted" style="line-height:2">کوله‌ات خالیه! از فروشگاه آیتم بخر تا اینجا نمایش داده بشه و هر وقت خواستی استفاده کنی.</p>';
 $('facilityList').innerHTML=FACILITY_DEFS.map(f=>{
   const lv=(S.facilities&&S.facilities[f.id])||1;const maxed=lv>=5;const cost=lv*15;const cant=S.budget<cost;
   return `<div class="facRow"><span style="font-size:28px">${f.icon}</span><div style="flex:1;min-width:0"><b>${f.name}</b> <span class="gold">سطح ${fa(lv)}</span><div class="muted" style="font-size:12.5px">${f.desc}</div><div class="facPips">${'●'.repeat(lv)}<span style="opacity:.3">${'●'.repeat(5-lv)}</span></div></div>${maxed?'<span class="gold" style="font-weight:bold">MAX ✓</span>':`<button class="btn ${cant?'btnGhost':''}" ${cant?'disabled':''} onclick="upgradeFacility('${f.id}')" style="padding:9px 15px;flex-shrink:0">ارتقا ـ ${fa(cost)} میلیارد</button>`}</div>`;
 }).join('');
}
function buyItem(id){
 const it=SHOP_ITEMS.find(x=>x.id===id);if(!it)return;
 if(S.budget<it.price){toast('💰 بودجه کافی نیست!');return}
 S.budget-=it.price;S.inventory[id]=(S.inventory[id]||0)+1;
 addNews(`🛒 ${it.name} خریداری شد و به کوله اضافه شد.`);
 renderAll();toast(`${it.icon} ${it.name} به کوله اضافه شد!`);
}
function upgradeFacility(id){
 const f=FACILITY_DEFS.find(x=>x.id===id);if(!f)return;
 const lv=(S.facilities&&S.facilities[id])||1;if(lv>=5)return;
 const cost=lv*15;
 if(S.budget<cost){toast('💰 بودجه کافی نیست!');return}
 S.budget-=cost;S.facilities[id]=lv+1;
 addNews(`${f.icon} ${f.name} به سطح ${fa(lv+1)} ارتقا پیدا کرد!`);
 renderAll();toast(`⬆️ ${f.name} سطح ${fa(lv+1)} شد!`);confettiBurst(50);
}
function addPackPlayer(minR,maxR){
 const me=myTeam();if(me.players.length>=40)return null;
 const p=makeYouthPlayer(S.myTeamId);
 const acad=(S.facilities&&S.facilities.academy)||1;
 p.rating=clamp(rnd(minR,maxR)+(acad>=3?1:0)+(acad>=5?1:0),60,94);
 p.st=makeStats(p.pos,p.rating,Math.random);
 p.value=playerValue(p.rating,p.age,p.pos);
 p.pot=clamp(p.rating+rnd(4,12),p.rating,97);
 p.photo='';p.height=rnd(172,194);p.foot=pick(['راست','راست','چپ']);p.posFa=POS_FA[p.pos];
 while(me.players.some(x=>x.id===p.id))p.id++;
 me.players.push(p);return p;
}
function useItem(id){
 const me=myTeam();let msg='';
 if(id==='energy'){me.players.forEach(p=>p.fitness=clamp((p.fitness||0)+25,0,100));msg='⚡ آمادگی جسمی همه بازیکنان بالا رفت!'}
 else if(id==='morale'){me.players.forEach(p=>p.morale=clamp(p.morale+15,0,100));S.fans=clamp((S.fans||55)+5,0,100);msg='❤️ روحیه تیم و هواداران بالا رفت!'}
 else if(id==='training'){S.buff.att=clamp(S.buff.att+3,0,9);S.buff.def=clamp(S.buff.def+3,0,9);S.buff.team=clamp(S.buff.team+3,0,9);msg='🏋️ اثر تمرین ویژه برای بازی بعدی فعال شد!'}
 else if(id==='medical'){me.players.forEach(p=>{if(p.fitness<65)p.fitness=90});msg='🚑 بازیکنان خسته درمان شدن!'}
 else if(id==='boots'){const fw=[...me.players].filter(p=>p.pos==='FW').sort((a,b)=>b.st.sho-a.st.sho).slice(0,3);fw.forEach(p=>{p.st.sho=clamp(p.st.sho+2,0,99)});msg='👟 شوت مهاجم‌های برتر +۲ شد!'}
 else if(id==='gloves'){const gks=[...me.players].filter(p=>p.pos==='GK').sort((a,b)=>b.rating-a.rating).slice(0,2);gks.forEach(p=>{p.st.pac=clamp(p.st.pac+3,0,99);p.st.sho=clamp(p.st.sho+3,0,99)});msg='🧤 واکنش دروازه‌بان‌ها بهتر شد!'}
 else if(id==='fans'){S.fans=clamp((S.fans||55)+15,0,100);S.budget+=8;msg='📣 کمپین هواداری موفق بود! +۸ میلیارد اسپانسر گرفتی.'}
 else if(id==='packSilver'||id==='packGold'||id==='packLegend'){
   const ranges={packSilver:[74,83],packGold:[81,88],packLegend:[86,91]};const rg=ranges[id];
   const p=addPackPlayer(rg[0],rg[1]);
   if(p){msg=`🃏 ${p.name} (${POS_FA[p.pos]}، امتیاز ${fa(p.rating)}) به تیم پیوست!`;S.inventory[id]--;addNews(msg);renderAll();openPlayer(S.myTeamId,p.id,true);confettiBurst(90);return}
   else{S.budget+=10;msg='🎁 تیم پر بود! ۱۰ میلیارد تومان جایزه گرفتی.'}
 }
 if(!msg)return;
 S.inventory[id]=(S.inventory[id]||1)-1;
 addNews(msg);renderAll();toast(msg);
}

"""
rep('/* ---------------- MATCH SIMULATION ---------------- */', SHOP_JS + '/* ---------------- MATCH SIMULATION ---------------- */', 'shop js')

# ============ MATCH: tokens, open, step, chance, scoreboard ============
NEW_TOKENS = """function placeMatchTokens(){
 const pitch=$('matchPitch');pitch.querySelectorAll('.mToken').forEach(t=>t.remove());
 if(!M)return;
 const spotsMe=landscapeSpots(M.myXI,S.tactic,false);
 const spotsOp=landscapeSpots(M.opXI,'4-3-3',true);
 M.tokMe=M.myXI.map((p,i)=>makeToken(pitch,p,spotsMe[i],'#f5c542'));
 M.tokOp=M.opXI.map((p,i)=>makeToken(pitch,p,spotsOp[i],'#ff5a5a'));
}
function landscapeSpots(xi,tactic,mirror){
 const c=COORDS[tactic]||COORDS['4-3-3'];
 return xi.map((p,i)=>{
   const v=c[i]||[50,50];
   let x=clamp(7+(90-v[1])*1.02,5,93);let y=v[0];
   if(mirror){x=100-x;y=100-y}
   return {x,y};
 });
}
function makeToken(pitch,p,spot,color){
 const d=document.createElement('div');d.className='mToken';d.style.background=color;
 d.style.left=spot.x+'%';d.style.top=spot.y+'%';d.title=p.name+' ('+POS_FA[p.pos]+')';
 pitch.appendChild(d);
 return {el:d,bx:spot.x,by:spot.y,p};
}
function animateTokens(ballX,ballY,side){
 if(!M||!M.tokMe)return;
 const shiftMe=side==='me'?7:side==='opp'?-5:0;
 const shiftOp=side==='opp'?-7:side==='me'?5:0;
 M.tokMe.forEach(t=>{t.el.style.left=clamp(t.bx+shiftMe+(ballX-t.bx)*0.10+rnd(-3,3),4,96)+'%';t.el.style.top=clamp(t.by+(ballY-t.by)*0.08+rnd(-3,3),6,94)+'%'});
 M.tokOp.forEach(t=>{t.el.style.left=clamp(t.bx+shiftOp+(ballX-t.bx)*0.10+rnd(-3,3),4,96)+'%';t.el.style.top=clamp(t.by+(ballY-t.by)*0.08+rnd(-3,3),6,94)+'%'});
}
"""
replace_func('function placeMatchTokens(){', '\nfunction openMatch', NEW_TOKENS, 'tokens')

NEW_OPEN = """function openMatch(quick){
 const fx=currentFixture();
 if(!fx||fx.played){toast('⚠️ مسابقه‌ای برای این هفته نیست');return}
 const me=myTeam();const oppId=fx.home===S.myTeamId?fx.away:fx.home;const opp=teamById(oppId);
 const myStr=teamStrengths(me,S.tactic,true),opStr=teamStrengths(opp,'4-3-3',false);
 M={fx,minute:0,myGoals:0,opGoals:0,timer:null,finished:false,mental:'bal',quick:!!quick,
    myStr,opStr,myXI:myStr.xi,opXI:opStr.xi,events:[],momentum:rnd(-2,2),homeIsMe:fx.home===S.myTeamId,
    stats:{possMe:0,possOpp:0,shotsMe:0,shotsOpp:0,onMe:0,onOp:0},mom:0,paused:false,speed:1,subsUsed:0,matchCards:{},
    suspMe:me.players.filter(p=>p.suspended).map(p=>p.id),suspOpp:opp.players.filter(p=>p.suspended).map(p=>p.id),tokMe:null,tokOp:null};
 const hTeam=teamById(fx.home),aTeam=teamById(fx.away);
 $('sbHomeCrest').innerHTML=crestSVG(hTeam,52);$('sbHomeName').textContent=hTeam.name;
 $('sbAwayCrest').innerHTML=crestSVG(aTeam,52);$('sbAwayName').textContent=aTeam.name;
 $('sbScore').textContent='0 - 0';$('sbMinute').textContent="0'";$('sbStatus').textContent=quick?'شبیه‌سازی سریع...':'در حال برگزاری...';
 $('commentary').innerHTML='';
 $('endMatchBtn').classList.add('hidden');$('skipBtn').classList.remove('hidden');
 const pb=$('pauseBtn');if(pb)pb.textContent='⏸️ مکث';
 document.querySelectorAll('.speedBtn').forEach(b=>b.classList.toggle('on',+b.dataset.speed===1));
 setMentalUI('bal');
 $('matchOverlay').classList.remove('hidden');
 placeMatchTokens();setBall(50,50);animateTokens(50,50,null);
 populateSubSelects();
 addComm(`🏟️ بازی هفتهٔ ${fa(S.week)} بین ${hTeam.name} و ${aTeam.name} در ورزشگاه ${hTeam.stadium} آغاز شد!`,null,0);
 addComm(`📋 ترکیب تو با سیستم <b dir="ltr">${S.tactic}</b>: حمله ${fa(myStr.att)} | میانه ${fa(myStr.mid)} | دفاع ${fa(myStr.def)}`,null,0);
 updateScoreboard();
 if(quick){
   for(let m=1;m<=90;m++)stepMinute(true);
   finishMatch();
 }else{
   $('matchOverlay').classList.add('hidden');
   startPreMatch();
 }
 document.body.style.overflow='hidden';
}
function startPreMatch(){
 const h=teamById(M.fx.home),a=teamById(M.fx.away);
 $('preHome').innerHTML=crestSVG(h,118)+`<div class="preName">${h.name}</div>`;
 $('preAway').innerHTML=crestSVG(a,118)+`<div class="preName">${a.name}</div>`;
 $('preLeagueTxt').textContent=`🏆 هفتهٔ ${fa(S.week)} لیگ برتر ایران ـ ورزشگاه ${h.stadium}`;
 $('preMeta').innerHTML=`🎯 حملهٔ تو <b style="color:#fff">${fa(M.myStr.att)}</b> | 🛡️ دفاع تو <b style="color:#fff">${fa(M.myStr.def)}</b><br>حریف: حمله <b style="color:#fff">${fa(M.opStr.att)}</b> | دفاع <b style="color:#fff">${fa(M.opStr.def)}</b>`;
 $('preMatch').classList.remove('hidden');
 let c=3;const cnt=$('preCount'),bar=$('preBarFill');
 cnt.textContent='3';bar.style.width='0%';
 const iv=setInterval(()=>{
   c--;bar.style.width=((3-c)/3*100)+'%';
   if(c>0){cnt.textContent=String(c)}
   else{
     clearInterval(iv);cnt.textContent='⚽';bar.style.width='100%';
     setTimeout(()=>{
       $('preMatch').classList.add('hidden');
       $('matchOverlay').classList.remove('hidden');
       placeMatchTokens();setBall(50,50);animateTokens(50,50,null);
       document.body.style.overflow='hidden';
       startLiveTimer();
       addComm('⚽ سوت آغاز بازی زده شد!',null,0);
     },650);
   }
 },720);
}
function startLiveTimer(){
 if(!M)return;clearInterval(M.timer);
 if(M.paused||M.finished)return;
 M.timer=setInterval(()=>stepMinute(false),300/M.speed);
}
function setSpeed(s){
 if(!M||M.finished)return;M.speed=s;
 document.querySelectorAll('.speedBtn').forEach(b=>b.classList.toggle('on',+b.dataset.speed===s));
 startLiveTimer();
}
function togglePause(){
 if(!M||M.finished)return;M.paused=!M.paused;
 const pb=$('pauseBtn');if(pb)pb.textContent=M.paused?'▶️ ادامه':'⏸️ مکث';
 addComm(M.paused?'⏸️ بازی متوقف شد. مربی داره فکر می‌کنه...':'▶️ بازی ادامه پیدا می‌کنه.',null,M.minute);
 startLiveTimer();
}
function populateSubSelects(){
 const out=$('subOut'),inn=$('subIn');if(!out||!M)return;
 out.innerHTML=M.myXI.map(p=>`<option value="${p.id}">${p.name} (${POS_FA[p.pos]}) ـ 🔋 ${fa(Math.round(p.fitness))}</option>`).join('');
 const xiIds=new Set(M.myXI.map(p=>p.id));
 const bench=myTeam().players.filter(p=>!xiIds.has(p.id)&&!p.suspended&&!p.subbedOut).sort((a,b)=>b.rating-a.rating).slice(0,10);
 inn.innerHTML=bench.length?bench.map(p=>`<option value="${p.id}">${p.name} (${POS_FA[p.pos]}) ـ ⭐ ${fa(p.rating)}</option>`).join(''):'<option value="">نیمکت خالیه</option>';
 updateSubUI();
}
function updateSubUI(){const e=$('subCount');if(e&&M)e.textContent=`(${fa(3-(M.subsUsed||0))} تعویض باقی مونده)`}
function applySub(){
 if(!M||M.finished)return;
 if((M.subsUsed||0)>=3){toast('⚠️ هر سه تعویض انجام شده!');return}
 const outId=+$('subOut').value,inId=+$('subIn').value;
 const out=M.myXI.find(p=>p.id===outId);const inn=myTeam().players.find(p=>p.id===inId);
 if(!out||!inn||out===inn){toast('تعویض نامعتبره');return}
 out.countedApp=true;out.apps++;out.minutes=(out.minutes||0)+M.minute;out.subbedOut=true;
 inn.subMinute=M.minute;
 M.myXI=M.myXI.map(p=>p.id===outId?inn:p);
 M.myStr=teamStrengths(myTeam(),S.tactic,true,M.myXI);
 M.subsUsed=(M.subsUsed||0)+1;
 addComm(`🔄 تعویض برای ${myTeam().name}: <b>${inn.name}</b> به جای <b>${out.name}</b> وارد زمین شد.`,'chance',M.minute);
 placeMatchTokens();animateTokens(50,50,null);populateSubSelects();
 toast(`🔄 ${inn.name} وارد بازی شد`);
}
function confettiBurst(n){
 const c=$('confettiCanvas');if(!c)return;
 c.width=window.innerWidth;c.height=window.innerHeight;c.style.display='block';
 const x=c.getContext('2d');
 const cols=['#f5c542','#2ee57a','#ffffff','#4da3ff','#ff5a8a'];
 const ps=[];
 for(let i=0;i<(n||80);i++)ps.push({x:window.innerWidth/2+(Math.random()-0.5)*340,y:window.innerHeight*0.35,vx:(Math.random()-0.5)*11,vy:-Math.random()*9-3,s:Math.random()*8+4,col:pick(cols),r:Math.random()*Math.PI,vr:(Math.random()-0.5)*0.3});
 let frames=0;
 (function anim(){
   x.clearRect(0,0,c.width,c.height);
   ps.forEach(p=>{p.x+=p.vx;p.y+=p.vy;p.vy+=0.22;p.r+=p.vr;x.save();x.translate(p.x,p.y);x.rotate(p.r);x.fillStyle=p.col;x.fillRect(-p.s/2,-p.s/2,p.s,p.s*0.62);x.restore()});
   frames++;
   if(frames<115)requestAnimationFrame(anim);
   else{x.clearRect(0,0,c.width,c.height);c.style.display='none'}
 })();
}
"""
replace_func('function openMatch(quick){', '\nfunction positionTokensSide', NEW_OPEN, 'openMatch+helpers')

NEW_STEP = """function stepMinute(silent){
 if(!M||M.finished)return;
 M.minute++;
 const min=M.minute;
 if(min%10===0)M.momentum=rnd(-2,2);
 let myAtt=M.myStr.effAtt+M.momentum,myDef=M.myStr.effDef-M.momentum;
 let opAtt=M.opStr.effAtt-M.momentum,opDef=M.opStr.effDef+M.momentum;
 if(M.mental==='att'){myAtt+=3.5;myDef-=3.5}
 if(M.mental==='def'){myAtt-=3.5;myDef+=3.5}
 const homeBonusMine=M.homeIsMe?0.0035:-0.0015;
 let pMe=clamp(0.032+(myAtt-opDef)*0.0013+(myAtt-opAtt)*0.0004+homeBonusMine,0.014,0.062);
 let pOp=clamp(0.032+(opAtt-myDef)*0.0013+(opAtt-myAtt)*0.0004-homeBonusMine,0.014,0.062);
 if(M.mental==='att')pMe*=1.22;
 if(M.mental==='def')pOp*=0.8;
 const roll=Math.random();
 let happened=false,possSide=null;
 if(roll<pMe){possSide='me';doChance('me',silent);happened=true}
 else if(roll<pMe+pOp){possSide='opp';doChance('opp',silent);happened=true}
 if(!possSide){
   const pp=clamp(0.5+(M.myStr.effMid-M.opStr.effMid)*0.012,0.32,0.68);
   possSide=Math.random()<pp?'me':'opp';
 }
 if(possSide==='me')M.stats.possMe++;else M.stats.possOpp++;
 if(!happened&&!silent){
   const bx=possSide==='me'?(Math.random()<0.3?rnd(58,74):rnd(28,58)):(Math.random()<0.3?rnd(26,42):rnd(42,72));
   const by=rnd(20,80);
   setBall(bx,by);animateTokens(bx,by,possSide);
   if(min%7===0)addComm(pick(COMM.buildup),null,min);
   if(Math.random()<0.016){
     const cSide=Math.random()<0.5?'me':'opp';
     const xi=cSide==='me'?M.myXI:M.opXI;const p=pick(xi);
     p.yellows=(p.yellows||0)+1;M.matchCards[p.id]=(M.matchCards[p.id]||0)+1;
     const oppNameCd=teamById(M.fx.home===S.myTeamId?M.fx.away:M.fx.home).name;
     if(M.matchCards[p.id]>=2){p.reds=(p.reds||0)+1;p.suspended=true;addComm(`🟥 کارت قرمز دوم برای ${p.name} (${cSide==='me'?myTeam().name:oppNameCd})! او از بازی بعدی محرومه.`,'chance',min)}
     else addComm(`🟨 کارت زرد برای ${p.name} (${cSide==='me'?myTeam().name:oppNameCd}).`,null,min);
   }
 }
 if(!silent&&M){
   $('sbMinute').textContent=min+"'";
   M.mom*=0.92;
   updateScoreboard();
 }
 if(min===45&&!silent)addComm('🔔 سوت پایان نیمهٔ اول! بازیکنان به رختکن میرن.',null,min);
 if(min>=90)finishMatch();
}
"""
replace_func('function stepMinute(silent){', '\nfunction doChance', NEW_STEP, 'stepMinute')

NEW_CHANCE = """function doChance(side,silent){
 const res=processChance(side,M.fx,M.myStr,M.opStr,M.myXI,M.opXI,M.mental);
 const min=M.minute;
 if(side==='me')M.stats.shotsMe++;else M.stats.shotsOpp++;
 M.mom=clamp(M.mom+(side==='me'?7:-7),-100,100);
 const myTeamName=myTeam().name;
 const oppName=teamById(M.fx.home===S.myTeamId?M.fx.away:M.fx.home).name;
 if(!silent){
   const bx=side==='me'?rnd(80,93):rnd(7,20);const by=rnd(28,72);
   setBall(bx,by);animateTokens(bx,by,side);
 }
 if(res.isGoal){
   if(side==='me'){M.myGoals++;M.stats.onMe++}else{M.opGoals++;M.stats.onOp++}
   M.mom=clamp(M.mom+(side==='me'?16:-16),-100,100);
   const scorerName=res.scorer.name;
   const tmpl=side==='me'?pick(COMM.goalMine):pick(COMM.goalOpp);
   const txt=tmpl.replace('{s}',`<b>${side==='me'?myTeamName:oppName}</b> ـ ${scorerName}`);
   M.events.push({minute:min,team:side==='me'?(M.homeIsMe?'home':'away'):(M.homeIsMe?'away':'home'),scorer:scorerName,assist:res.assist?res.assist.name:null,side});
   if(!silent){
     addComm(txt,'goal',min);
     const gf=$('goalFlash');gf.textContent=side==='me'?'⚽ گل!':'⚽ گل حریف';gf.classList.remove('hidden');
     gf.style.animation='none';void gf.offsetWidth;gf.style.animation='';
     setTimeout(()=>gf.classList.add('hidden'),1500);
     if(side==='me')confettiBurst(90);
     updateScoreboard();
     setTimeout(()=>{if(M&&!M.finished){setBall(50,50);animateTokens(50,50,null)}},1100);
   }
 }else{
   const r=Math.random();
   let txt,onT=false;
   if(side==='me')txt=pick(COMM.chanceMine).replace('{s}',`<b>${res.scorer.name}</b>`);
   else txt=pick(COMM.chanceOpp).replace('{s}',`<b>${res.scorer.name}</b>`);
   if(r<0.18){txt+=' '+pick(COMM.post);onT=true}
   else if(r<0.5){txt+=' '+pick(COMM.save);onT=true}
   else txt+=' '+pick(COMM.miss);
   if(onT){if(side==='me')M.stats.onMe++;else M.stats.onOp++}
   if(!silent)addComm(txt,'chance',min);
 }
}
"""
replace_func('function doChance(side,silent){', '\nfunction updateScoreboard', NEW_CHANCE, 'doChance')

NEW_SCORE = """function updateScoreboard(){
 if(!M)return;
 const h=M.homeIsMe?M.myGoals:M.opGoals, a=M.homeIsMe?M.opGoals:M.myGoals;
 $('sbScore').textContent=`${h} - ${a}`;
 const st=M.stats||{possMe:0,possOpp:0,shotsMe:0,shotsOpp:0,onMe:0,onOp:0};
 const tot=(st.possMe+st.possOpp)||1;
 const pm=Math.round(st.possMe/tot*100);
 const e=id=>document.getElementById(id);
 if(e('msPossMe'))e('msPossMe').textContent=fa(pm)+'٪';
 if(e('msPossOpp'))e('msPossOpp').textContent=fa(100-pm)+'٪';
 if(e('msPossFill'))e('msPossFill').style.width=pm+'%';
 if(e('msShots'))e('msShots').textContent=`${fa(st.shotsMe)} - ${fa(st.shotsOpp)}`;
 if(e('msOn'))e('msOn').textContent=`${fa(st.onMe)} - ${fa(st.onOp)}`;
 const mf=e('momFill');
 if(mf){
   const mom=clamp(M.mom||0,-100,100);
   mf.style.width=(Math.abs(mom)/2)+'%';
   mf.style.marginLeft=mom>=0?'50%':(50-Math.abs(mom)/2)+'%';
   mf.style.background=mom>=0?'linear-gradient(90deg,#f5c542,#2ee57a)':'linear-gradient(90deg,#ff5a5a,#f5c542)';
 }
}
"""
replace_func('function updateScoreboard(){', '\nfunction skipMatch', NEW_SCORE, 'scoreboard')

# ============ finishMatch / AI fixtures / weeks ============
rep('M.myXI.forEach(p=>{p.apps++;p.minutes=(p.minutes||0)+90;p.fitness=clamp(p.fitness-rnd(8,15),5,100)});',
    'M.myXI.forEach(p=>{if(!p.countedApp)p.apps++;p.countedApp=false;p.minutes=(p.minutes||0)+(p.subMinute?Math.max(5,90-p.subMinute):90);p.subMinute=0;p.fitness=clamp(p.fitness-rnd(8,15),5,100)});', 'finish counted apps')
rep('M.opXI.forEach(p=>{p.apps++;p.minutes=(p.minutes||0)+90;p.fitness=clamp(p.fitness-rnd(8,15),5,100)});',
    "M.opXI.forEach(p=>{p.apps++;p.minutes=(p.minutes||0)+90;p.fitness=clamp(p.fitness-rnd(8,15),5,100)});\n const suspSet=new Set([...(M.suspMe||[]),...(M.suspOpp||[])]);\n S.teams.forEach(t=>t.players.forEach(p=>{if(suspSet.has(p.id))p.suspended=false}));", 'finish suspension clear')
rep("if(myRes==='win')S.streak=(S.streak||0)+1;else S.streak=0;",
    "if(myRes==='win')S.streak=(S.streak||0)+1;else S.streak=0;\n S.fans=clamp((S.fans==null?55:S.fans)+(myRes==='win'?3:myRes==='loss'?-2:0)+(M.myGoals>=3?1:0),0,100);", 'fans update')
rep('const gate=rnd(2,5)+(myRes===\'win\'?2:0)+Math.round(myPosition()<=3?2:0);',
    "const gate=rnd(2,5)+(myRes==='win'?2:0)+Math.round(myPosition()<=3?2:0)+(((S.facilities||{}).stadium||1)-1)*2+Math.round((S.fans||55)/25);", 'gate facilities')
rep('S.budget+=gate;',
    "S.budget+=gate;\n const wages=Math.round(myTeam().players.reduce((a,p)=>a+p.rating,0)*0.0025);\n S.budget-=wages;S.totalWages=(S.totalWages||0)+wages;", 'wages deduct')
rep('ـ درآمد بازی: ${fa(gate)} میلیارد تومان', 'ـ درآمد بازی: ${fa(gate)} ـ حقوق هفتگی تیم: ${fa(wages)} میلیارد تومان', 'news wages')
rep('S.teams.forEach(t=>t.players.forEach(p=>p.fitness=clamp(p.fitness+12,0,100)));',
    'S.teams.forEach(t=>t.players.forEach(p=>p.fitness=clamp(p.fitness+12+(t.id===S.myTeamId?(((S.facilities||{}).medical||1)-1)*5:0),0,100)));', 'medical recovery')
rep("addComm(`🔔 سوت پایان! نتیجه: ${myTeam().name} ${fa(M.myGoals)} ـ ${fa(M.opGoals)} ${oppName}`,null,90);",
    "addComm(`🔔 سوت پایان! نتیجه: ${myTeam().name} ${fa(M.myGoals)} ـ ${fa(M.opGoals)} ${oppName}`,null,90);\n   if(myRes==='win')confettiBurst(110);", 'win confetti')

rep('const diff=(h.rating-a.rating)/10;',
    "const diff=(h.rating-a.rating)/10;\n   const suspIds=new Set([...h.players.filter(p=>p.suspended).map(p=>p.id),...a.players.filter(p=>p.suspended).map(p=>p.id)]);", 'ai susp capture')
rep("[h,a].forEach(tm=>bestXI(tm,'4-3-3').forEach(p=>{p.apps++;p.minutes=(p.minutes||0)+90}));",
    "[h,a].forEach(tm=>bestXI(tm,'4-3-3').forEach(p=>{p.apps++;p.minutes=(p.minutes||0)+90}));\n   [h,a].forEach(tm=>tm.players.forEach(p=>{if(Math.random()<0.14)p.yellows=(p.yellows||0)+1;if(Math.random()<0.01){p.reds=(p.reds||0)+1;p.suspended=true}}));\n   h.players.concat(a.players).forEach(p=>{if(suspIds.has(p.id))p.suspended=false});", 'ai cards')

rep('   S.week++;', '   S.week++;S.trainingsThisWeek=0;', 'week reset trainings')
rep('S.buff={att:0,def:0,team:0};',
    'S.buff={att:0,def:0,team:0};S.trainingsThisWeek=0;S.fans=clamp((S.fans||55)+5,0,100);', 'new season reset')
rep('t.players.forEach(p=>{p.goals=0;p.assists=0;p.apps=0;p.fitness=',
    't.players.forEach(p=>{p.goals=0;p.assists=0;p.apps=0;p.minutes=0;p.yellows=0;p.reds=0;p.suspended=false;p.subbedOut=false;p.countedApp=false;p.subMinute=0;p.fitness=', 'new season player reset')
rep("if(isChamp)S.trophies=(S.trophies||0)+1;",
    "if(isChamp)S.trophies=(S.trophies||0)+1;\n if(isChamp)setTimeout(()=>confettiBurst(170),350);", 'champ confetti')

# ============ card tilt effect ============
TILT = """
/* 3D tilt on player cards */
let tiltCard=null;
document.addEventListener('mousemove',e=>{
 const c=(e.target&&e.target.closest)?e.target.closest('.pcard'):null;
 if(tiltCard&&tiltCard!==c){tiltCard.style.transform='';tiltCard=null}
 if(c){
   const r=c.getBoundingClientRect();
   const px=(e.clientX-r.left)/r.width-0.5,py=(e.clientY-r.top)/r.height-0.5;
   c.style.transform=`perspective(750px) rotateX(${(-py*10).toFixed(1)}deg) rotateY(${(px*12).toFixed(1)}deg) translateY(-6px)`;
   tiltCard=c;
 }
});
"""
rep('/* ---------------- INIT ---------------- */', TILT + '\n/* ---------------- INIT ---------------- */', 'tilt')

open(HTML, 'w', encoding='utf-8').write(html)
print(f'done {orig//1024}KB -> {len(html)//1024}KB')
