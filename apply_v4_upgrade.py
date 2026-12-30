#!/usr/bin/env python3
"""V4: precise live match (ball into goal, stadium top view, sounds, clock+added time),
card-based substitutions, full-time stats, personal stadium, no quick-match button,
results based on attributes/overall, accurate in-game news."""
HTML = '/home/user/football-manager-iran.html'
html = open(HTML, encoding='utf-8').read()
orig = len(html)

def rep(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        print(f'!! {label}: {n} occurrences')
    html = html.replace(old, new, 1)

def slice_replace(start_marker, end_marker, new_text, label):
    global html
    s = html.index(start_marker)
    e = html.index(end_marker, s)
    html = html[:s] + new_text + html[e:]
    print(f'slice: {label}')

# ================= CSS =================
CSS = """
/* --- v4 stadium + live --- */
.stadiumFrame{position:relative;border-radius:24px;padding:34px 16px 16px;border:3px solid rgba(255,255,255,.20);
 background:
  radial-gradient(circle,rgba(255,255,255,.13) 1px,transparent 1.6px),
  radial-gradient(circle,rgba(245,197,66,.10) 1px,transparent 1.6px),
  linear-gradient(180deg,#233044,#131c2b 60%,#0d1420);
 background-size:7px 7px,11px 11px,100% 100%;background-position:0 0,3px 5px,0 0;
 box-shadow:inset 0 0 70px rgba(0,0,0,.75),0 18px 44px rgba(0,0,0,.55);overflow:hidden}
.stadiumFrame::before{content:'';position:absolute;inset:9px;border:2px solid rgba(255,255,255,.10);border-radius:18px;pointer-events:none;transition:.4s;z-index:1}
.stadiumFrame.hasRoof::before{border:12px solid rgba(255,255,255,.20);box-shadow:inset 0 0 0 2px rgba(0,0,0,.35)}
.stadiumFrame .flood{position:absolute;width:120px;height:120px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,240,.55),transparent 68%);display:none;z-index:3;pointer-events:none;filter:blur(2px)}
.stadiumFrame.hasLED .flood{display:block;animation:floodPulse 3s ease-in-out infinite alternate}
@keyframes floodPulse{from{opacity:.75}to{opacity:1}}
.flood.f1{top:-30px;left:-24px}.flood.f2{top:-30px;right:-24px}.flood.f3{bottom:-34px;left:-24px}.flood.f4{bottom:-34px;right:-24px}
.bigScreen{position:absolute;top:7px;left:50%;transform:translateX(-50%);background:#050505;border:2px solid var(--gold);border-radius:9px;color:#ffe08a;font-weight:bold;padding:3px 16px;font-size:13px;z-index:7;direction:ltr;box-shadow:0 0 20px rgba(245,197,66,.4);white-space:nowrap}
#matchPitch{margin:2px auto 0;width:94%;aspect-ratio:16/10;box-shadow:0 0 0 5px rgba(255,255,255,.10),0 10px 26px rgba(0,0,0,.5);background:repeating-linear-gradient(90deg,#177245 0 52px,#13663d 52px 104px)}
.stadiumFrame.themeNight #matchPitch{background:repeating-linear-gradient(90deg,#0e5f45 0 52px,#0a4a36 52px 104px)}
.stadiumFrame.themeGold #matchPitch{background:repeating-linear-gradient(90deg,#1d8a4f 0 52px,#14703f 52px 104px);box-shadow:0 0 0 5px rgba(245,197,66,.35),0 10px 26px rgba(0,0,0,.5),inset 0 0 60px rgba(245,197,66,.18)}
.stadiumFrame.themeRoyal #matchPitch{background:repeating-linear-gradient(90deg,#17694a 0 52px,#11523a 52px 104px);box-shadow:0 0 0 5px rgba(220,38,38,.30),0 10px 26px rgba(0,0,0,.5)}
.stadiumFrame.hybrid #matchPitch{background:repeating-linear-gradient(90deg,#23a05c 0 40px,#177a44 40px 80px,#1d8a4f 80px 120px,#13663d 120px 160px)}
.goalPost{position:absolute;top:50%;transform:translateY(-50%);width:12px;height:19%;background:repeating-linear-gradient(0deg,rgba(255,255,255,.85) 0 2px,rgba(255,255,255,.15) 2px 7px);border:3px solid #fff;border-radius:3px;z-index:4;box-shadow:0 0 10px rgba(0,0,0,.4)}
.goalPost.gl{left:9px}.goalPost.gr{right:9px}
#ball{width:19px;height:19px;z-index:8;transition:left .42s cubic-bezier(.3,.7,.4,1),top .42s cubic-bezier(.3,.7,.4,1);box-shadow:0 0 0 2px rgba(0,0,0,.25),0 4px 10px rgba(0,0,0,.6)}
.subCols{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:10px}
.subCols h4{font-size:13px;color:var(--muted);margin-bottom:8px;font-weight:bold}
.subList{max-height:300px;overflow-y:auto;padding-left:2px}
.subCard{display:flex;align-items:center;gap:9px;background:rgba(0,0,0,.28);border:2px solid rgba(255,255,255,.10);border-radius:13px;padding:7px 9px;margin-bottom:7px;cursor:pointer;transition:.15s}
.subCard:hover{border-color:rgba(255,255,255,.4);transform:translateX(-2px)}
.subCard.sel{border-color:var(--gold);background:rgba(245,197,66,.18);box-shadow:0 0 14px rgba(245,197,66,.25)}
.subCard .mFace{width:40px;height:40px;flex-shrink:0}
.subCard .sn{font-size:13px;font-weight:bold;line-height:1.5}
.subCard .sm{font-size:11.5px;color:var(--muted)}
.subCard .sFit{width:52px;height:7px;background:rgba(0,0,0,.5);border-radius:99px;overflow:hidden;flex-shrink:0}
.subCard .sFit i{display:block;height:100%;background:linear-gradient(90deg,#e03131,#f5c542,#2ee57a)}
.ftGrid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.ftStat{background:rgba(0,0,0,.25);border:1px solid var(--line);border-radius:13px;padding:11px 13px}
.ftStat .v{font-size:21px;font-weight:bold;color:var(--gold2)}
.themeBtn.on{background:var(--gold)!important;color:#231a02!important;border-color:var(--gold)!important}
@media(max-width:960px){.subCols,.ftGrid{grid-template-columns:1fr}.bigScreen{font-size:11px;padding:2px 10px}#matchPitch{width:100%}}
"""
rep('@media(max-width:960px){', CSS + '\n@media(max-width:960px){', 'CSS v4')

# ================= HTML =================
PITCH_OLD = """        <div class="pitch" id="matchPitch">
          <div class="boxT"></div><div class="boxB"></div><div class="midLine"></div><div class="centerCircle"></div>
          <div id="ball" style="left:50%;top:50%"></div>
          <div id="goalFlash" class="hidden">⚽ گل!</div>
        </div>"""
PITCH_NEW = """        <div class="stadiumFrame" id="stadiumFrame">
          <div class="bigScreen" id="bigScreen" style="display:none">0 - 0</div>
          <span class="flood f1"></span><span class="flood f2"></span><span class="flood f3"></span><span class="flood f4"></span>
          <div class="pitch" id="matchPitch">
            <div class="boxT"></div><div class="boxB"></div><div class="midLine"></div><div class="centerCircle"></div>
            <div class="goalPost gl"></div><div class="goalPost gr"></div>
            <div id="ball" style="left:50%;top:50%"></div>
            <div id="goalFlash" class="hidden">⚽ گل!</div>
          </div>
        </div>"""
rep(PITCH_OLD, PITCH_NEW, 'stadium frame html')

rep('<span class="muted" style="font-size:12.5px">سرعت پخش زنده</span>',
    '<button class="speedBtn" id="soundBtn" onclick="toggleSound(this)" style="direction:rtl">🔊 صدا روشن</button><span class="muted" style="font-size:12.5px">سرعت پخش زنده</span>', 'sound btn')

# sub panel -> cards
s0 = html.index('        <div class="subPanel">')
s1 = html.index('\n        <div class="mentalBtns">\n          <button class="btn btnGhost" id="skipBtn"', s0)
SUB_NEW = """        <div class="subPanel">
          <b>🔄 تعویض بازیکن</b> <span class="muted" id="subCount" style="font-size:12.5px"></span>
          <div class="subCols">
            <div><h4>👥 داخل زمین ـ خروجی رو انتخاب کن</h4><div id="subOutList" class="subList"></div></div>
            <div><h4>🪑 نیمکت ـ ورودی رو انتخاب کن</h4><div id="subInList" class="subList"></div></div>
          </div>
          <button class="btn btnGreen" id="applySubBtn" onclick="applySub()" disabled style="width:100%;margin-top:6px">ابتدا خروجی و ورودی را از کارت‌ها انتخاب کن</button>
        </div>"""
html = html[:s0] + SUB_NEW + html[s1:]
print('sub panel -> cards')

rep('\n    </div>\n  </div>\n</div>\n\n<!-- SEASON END MODAL -->',
    '\n    </div>\n    <div id="fullTimeBox" class="card hidden" style="margin-top:14px"></div>\n  </div>\n</div>\n\n<!-- SEASON END MODAL -->', 'fulltime box')

rep('🎮 بازی زنده', '▶️ شروع بازی', 'start btn text')
rep('\n       <button class="btn" onclick="openMatch(true)">⏩ شبیه‌سازی سریع</button>', '', 'remove quick btn')

STADIUM_CARD = """      <div class="card" style="margin-top:16px">
        <h3>🏟️ ورزشگاه شخصی من</h3>
        <p class="muted" style="font-size:13.5px;line-height:1.9">ورزشگاهت رو اسم‌گذاری کن، تم زمینش رو عوض کن و با آیتم‌های استادیوم ظرفیت و درآمد بازی رو ببر بالا! اینا توی پخش زندهٔ بازی هم دیده می‌شن.</p>
        <div class="rowFlex" style="margin:13px 0">
          <input id="stadiumNameInput" class="inp" type="text" placeholder="اسم ورزشگاه تو... مثلاً: آرنا آزادی" maxlength="40" style="flex:1;min-width:200px">
          <button class="btn btnGreen" onclick="saveStadiumName()">💾 ذخیره اسم ورزشگاه</button>
          <span id="stadiumCurrentInfo" class="muted" style="font-size:13px"></span>
        </div>
        <div class="tacticBtns" id="themeBtns">
          <button class="themeBtn tacticBtn on" data-theme="classic" onclick="setStadiumTheme('classic')">🌿 سبز کلاسیک</button>
          <button class="themeBtn tacticBtn" data-theme="night" onclick="setStadiumTheme('night')">🌌 شبانه</button>
          <button class="themeBtn tacticBtn" data-theme="gold" onclick="setStadiumTheme('gold')">✨ طلایی</button>
          <button class="themeBtn tacticBtn" data-theme="royal" onclick="setStadiumTheme('royal')">👑 سلطنتی</button>
        </div>
        <div class="shopGrid" id="stadiumShopGrid" style="margin-top:6px"></div>
      </div>
    </section>"""
rep('        <div class="card"><h3>🏗️ امکانات باشگاه</h3><div id="facilityList"></div></div>\n      </div>\n    </section>',
    '        <div class="card"><h3>🏗️ امکانات باشگاه</h3><div id="facilityList"></div></div>\n      </div>\n' + STADIUM_CARD, 'stadium card')

# ================= JS small patches =================
rep('if(S.totalWages==null)S.totalWages=0;',
    "if(S.totalWages==null)S.totalWages=0;\n S.stadiumCustom=Object.assign({name:'',theme:'classic',upgrades:{}},S.stadiumCustom||{});", 'ensure stadiumCustom')
rep('fans:55, inventory:{}, facilities:{training:1,stadium:1,medical:1,academy:1}, trainingsThisWeek:0, totalWages:0',
    "fans:55, inventory:{}, facilities:{training:1,stadium:1,medical:1,academy:1}, trainingsThisWeek:0, totalWages:0, stadiumCustom:{name:'',theme:'classic',upgrades:{}}", 'newgame stadiumCustom')
rep("<div><span>🏟️ ورزشگاه</span><b>${me.stadium||'—'} (${fa(me.capacity||0)} نفر)</b></div>",
    "<div><span>🏟️ ورزشگاه من</span><b>${stadiumNameOf(me)||'—'} (${fa(stadiumCapacityOf(me))} نفر)</b></div>", 'finance stadium custom')
rep('ورزشگاه ${isHome?me.stadium:opp.stadium}', 'ورزشگاه ${isHome?stadiumNameOf(me):opp.stadium}', 'nextmatch stadium')
rep('ورزشگاه ${h.stadium}', 'ورزشگاه ${stadiumNameOf(h)}', 'prematch stadium')
rep('در ورزشگاه ${hTeam.stadium}', 'در ورزشگاه ${stadiumNameOf(hTeam)}', 'commentary stadium')

# stadium helpers before renderShop
STADIUM_JS = """
const STADIUM_ITEMS=[
 {id:'led',icon:'💡',name:'نورافکن LED',desc:'نورپردازی حرفه‌ای چهارگوشه ورزشگاه در پخش زنده',price:18,cap:2000},
 {id:'screen',icon:'📺',name:'اسکوربرد بزرگ',desc:'نمایش زندهٔ نتیجه و دقیقه روی اسکوربرد بالای زمین',price:12,cap:0},
 {id:'hybrid',icon:'🌱',name:'چمن هیبریدی',desc:'زمین سریع‌تر و پاس بهتر: شانس حملهٔ تیم تو +۳٪',price:25,cap:0},
 {id:'museum',icon:'🏆',name:'موزه افتخارات',desc:'هواداران +۵ محبوبیت دائمی و روحیهٔ تیم +۳',price:15,cap:0},
 {id:'roof',icon:'🏟️',name:'سقف ورزشگاه',desc:'ظرفیت +۱۰٬۰۰۰ نفر و درآمد بلیط بیشتر',price:35,cap:10000},
 {id:'vip',icon:'👑',name:'جایگاه VIP',desc:'ظرفیت +۸٬۰۰۰ نفر و درآمد هر بازی +۳ میلیارد تومان',price:40,cap:8000}
];
function stadiumNameOf(team){return (team&&S&&team.id===S.myTeamId&&S.stadiumCustom&&S.stadiumCustom.name)?S.stadiumCustom.name:(team?team.stadium:'')}
function stadiumCapacityOf(team){
 if(!team)return 0;let cap=team.capacity||0;
 if(S&&team.id===S.myTeamId){const up=(S.stadiumCustom&&S.stadiumCustom.upgrades)||{};STADIUM_ITEMS.forEach(it=>{if(up[it.id])cap+=it.cap||0})}
 return cap;
}
function renderStadiumCard(){
 const inp=$('stadiumNameInput');if(!inp||!S)return;
 const me=myTeam();
 if(document.activeElement!==inp)inp.value=(S.stadiumCustom&&S.stadiumCustom.name)||me.stadium||'';
 const info=$('stadiumCurrentInfo');if(info)info.textContent=`🏟️ ${stadiumNameOf(me)} ـ ظرفیت: ${fa(stadiumCapacityOf(me))} نفر`;
 document.querySelectorAll('.themeBtn').forEach(b=>b.classList.toggle('on',b.dataset.theme===((S.stadiumCustom&&S.stadiumCustom.theme)||'classic')));
 const grid=$('stadiumShopGrid');if(!grid)return;
 const up=(S.stadiumCustom&&S.stadiumCustom.upgrades)||{};
 grid.innerHTML=STADIUM_ITEMS.map(it=>{
   const owned=!!up[it.id];const cant=!owned&&S.budget<it.price;
   return `<div class="shopCard"><div class="shopIcon">${it.icon}</div><div class="shopName">${it.name}</div><div class="shopDesc">${it.desc}</div><div class="shopPrice">💰 ${fa(it.price)} میلیارد</div><button class="btn ${owned?'btnGreen':cant?'btnGhost':''}" ${owned||cant?'disabled':''} onclick="buyStadiumItem('${it.id}')" style="width:100%;margin-top:10px">${owned?'✅ نصب شده است':'خرید و نصب'}</button></div>`;
 }).join('');
}
function saveStadiumName(){
 const v=($('stadiumNameInput').value||'').trim();
 if(!v){toast('⚠️ یه اسم برای ورزشگاه بنویس!');return}
 S.stadiumCustom.name=v;
 addNews(`🏟️ ورزشگاه باشگاه به «${v}» تغییر نام داد!`);
 renderAll();toast(`🏟️ ورزشگاه تو شد: ${v}`);confettiBurst(40);
}
function setStadiumTheme(t){S.stadiumCustom.theme=t;renderAll();toast('🎨 تم زمین ورزشگاه عوض شد!')}
function buyStadiumItem(id){
 const it=STADIUM_ITEMS.find(x=>x.id===id);if(!it)return;
 if(S.stadiumCustom.upgrades[id])return;
 if(S.budget<it.price){toast('💰 بودجه کافی نیست!');return}
 S.budget-=it.price;S.stadiumCustom.upgrades[id]=true;
 if(id==='museum'){S.fans=clamp((S.fans||55)+5,0,100);myTeam().players.forEach(p=>p.morale=clamp(p.morale+3,0,100))}
 addNews(`🏟️ ${it.name} به ورزشگاه اضافه شد!`);
 renderAll();toast(`${it.icon} ${it.name} نصب شد!`);sndCoin();confettiBurst(60);
}
function applyStadiumVisuals(){
 const f=$('stadiumFrame');if(!f||!S)return;
 const sc=S.stadiumCustom||{theme:'classic',upgrades:{}};
 const up=sc.upgrades||{};
 f.className='stadiumFrame theme-'+(sc.theme||'classic')+(up.led?' hasLED':'')+(up.roof?' hasRoof':'')+(up.hybrid?' hybrid':'');
 const bs=$('bigScreen');if(bs)bs.style.display=up.screen?'block':'none';
}
"""
rep('function renderShop(){', STADIUM_JS + '\nfunction renderShop(){', 'stadium helpers')
rep("}).join('');\n}\nfunction buyItem(id){", "}).join('');\n renderStadiumCard();\n}\nfunction buyItem(id){", 'renderShop calls stadium card')
rep("renderAll();toast(`${it.icon} ${it.name} به کوله اضافه شد!`);",
    "renderAll();toast(`${it.icon} ${it.name} به کوله اضافه شد!`);sndCoin();", 'buy sound')
rep("toast(`⬆️ ${f.name} سطح ${fa(lv+1)} شد!`);confettiBurst(50);",
    "toast(`⬆️ ${f.name} سطح ${fa(lv+1)} شد!`);confettiBurst(50);sndCoin();", 'upgrade sound')
rep('addNews(msg);renderAll();toast(msg);', 'addNews(msg);renderAll();sndClick();toast(msg);', 'use sound')

# sounds before confettiBurst
SOUND_JS = """
let soundOn=true;
let audioCtx=null;
function actx(){try{return audioCtx||(audioCtx=new (window.AudioContext||window.webkitAudioContext)())}catch(e){return null}}
function toggleSound(btn){soundOn=!soundOn;btn.textContent=soundOn?'🔊 صدا روشن':'🔇 بی‌صدا';if(soundOn)sndClick()}
function beep(freq,dur,type,vol,when){
 if(!soundOn)return;const ac=actx();if(!ac)return;
 try{
  const t=ac.currentTime+(when||0);const o=ac.createOscillator(),g=ac.createGain();
  o.type=type||'sine';o.frequency.value=freq;
  g.gain.setValueAtTime(vol||0.12,t);g.gain.exponentialRampToValueAtTime(0.001,t+dur);
  o.connect(g);g.connect(ac.destination);o.start(t);o.stop(t+dur);
 }catch(e){}
}
function crowdNoise(dur,vol){
 if(!soundOn)return;const ac=actx();if(!ac)return;
 try{
  const len=Math.floor(ac.sampleRate*dur);const buf=ac.createBuffer(1,len,ac.sampleRate);const d=buf.getChannelData(0);
  for(let i=0;i<len;i++)d[i]=Math.random()*2-1;
  const src=ac.createBufferSource();src.buffer=buf;
  const f=ac.createBiquadFilter();f.type='bandpass';f.frequency.value=900;f.Q.value=0.6;
  const g=ac.createGain();const t=ac.currentTime;
  g.gain.setValueAtTime(0.0001,t);g.gain.exponentialRampToValueAtTime(vol||0.15,t+0.15);g.gain.exponentialRampToValueAtTime(0.001,t+dur);
  src.connect(f);f.connect(g);g.connect(ac.destination);src.start();
 }catch(e){}
}
function sndWhistle(n){for(let i=0;i<(n||1);i++)beep(2350,0.16,'square',0.07,i*0.28)}
function sndGoalSnd(){crowdNoise(1.9,0.22);[523,659,784,1046].forEach((f,i)=>beep(f,0.4,'triangle',0.13,i*0.1))}
function sndBad(){crowdNoise(0.9,0.10);[392,330,262].forEach((f,i)=>beep(f,0.35,'triangle',0.10,i*0.14))}
function sndCoin(){beep(1180,0.09,'square',0.07,0);beep(1560,0.16,'square',0.07,0.09)}
function sndClick(){beep(900,0.06,'sine',0.05,0)}
"""
rep('function confettiBurst(n){', SOUND_JS + '\nfunction confettiBurst(n){', 'sound engine')

# setBall stores position
rep("function setBall(x,y){const b=$('ball');if(b){b.style.left=x+'%';b.style.top=y+'%'}}",
    "function setBall(x,y){if(M){M.ballX=x;M.ballY=y}const b=$('ball');if(b){b.style.left=x+'%';b.style.top=y+'%'}}", 'setBall store')

# addComm minute format for added time
rep("<span class=\"cm\">${fa(minute)}'</span>", "<span class=\"cm\">${minute>90?('90+'+(minute-90)):fa(minute)}'</span>", 'comm added time')

# prematch completion: stadium visuals + whistle
rep("""       placeMatchTokens();setBall(50,50);animateTokens(50,50,null);
       document.body.style.overflow='hidden';
       startLiveTimer();
       addComm('⚽ سوت آغاز بازی زده شد!',null,0);""",
    """       placeMatchTokens();setBall(50,50);animateTokens(50,50,null);applyStadiumVisuals();
       document.body.style.overflow='hidden';
       startLiveTimer();sndWhistle(1);
       addComm('⚽ سوت آغاز بازی زده شد!',null,0);""", 'prematch whistle')

# ================= openMatch v4 =================
NEW_OPEN = """function openMatch(quick){
 const fx=currentFixture();
 if(!fx||fx.played){toast('⚠️ مسابقه‌ای برای این هفته نیست');return}
 const me=myTeam();const oppId=fx.home===S.myTeamId?fx.away:fx.home;const opp=teamById(oppId);
 const myStr=teamStrengths(me,S.tactic,true),opStr=teamStrengths(opp,'4-3-3',false);
 M={fx,minute:0,myGoals:0,opGoals:0,timer:null,uiTimer:null,finished:false,mental:'bal',quick:false,
    myStr,opStr,myXI:myStr.xi,opXI:opStr.xi,events:[],momentum:rnd(-2,2),homeIsMe:fx.home===S.myTeamId,
    stats:{possMe:0,possOpp:0,shotsMe:0,shotsOpp:0,onMe:0,onOp:0},mom:0,paused:false,halfPause:false,speed:1,subsUsed:0,matchCards:{},
    clockSec:0,lastUi:Date.now(),added:rnd(2,4),matchEnd:94,ballX:50,ballY:50,
    suspMe:me.players.filter(p=>p.suspended).map(p=>p.id),suspOpp:opp.players.filter(p=>p.suspended).map(p=>p.id),tokMe:null,tokOp:null};
 M.matchEnd=90+M.added;
 try{subSel={out:null,in:null}}catch(e){}
 const hTeam=teamById(fx.home),aTeam=teamById(fx.away);
 $('sbHomeCrest').innerHTML=crestSVG(hTeam,52);$('sbHomeName').textContent=hTeam.name;
 $('sbAwayCrest').innerHTML=crestSVG(aTeam,52);$('sbAwayName').textContent=aTeam.name;
 $('sbScore').textContent='0 - 0';$('sbMinute').textContent='0:00';$('sbStatus').textContent='در حال برگزاری...';
 $('commentary').innerHTML='';
 const ftb=$('fullTimeBox');if(ftb)ftb.classList.add('hidden');
 $('endMatchBtn').classList.add('hidden');$('skipBtn').classList.remove('hidden');
 const pb=$('pauseBtn');if(pb)pb.textContent='⏸️ مکث';
 document.querySelectorAll('.speedBtn').forEach(b=>b.classList.toggle('on',+b.dataset.speed===1));
 setMentalUI('bal');
 $('matchOverlay').classList.remove('hidden');
 placeMatchTokens();setBall(50,50);animateTokens(50,50,null);applyStadiumVisuals();
 populateSubSelects();
 addComm(`🏟️ بازی هفتهٔ ${fa(S.week)} بین ${hTeam.name} و ${aTeam.name} در ورزشگاه ${stadiumNameOf(hTeam)} آغاز شد!`,null,0);
 addComm(`📋 ترکیب تو با سیستم <b dir="ltr">${S.tactic}</b>: حمله ${fa(myStr.att)} | میانه ${fa(myStr.mid)} | دفاع ${fa(myStr.def)}`,null,0);
 updateScoreboard();
 $('matchOverlay').classList.add('hidden');
 startPreMatch();
 document.body.style.overflow='hidden';
}
"""
slice_replace('function openMatch(quick){', '\nfunction startPreMatch', NEW_OPEN, 'openMatch v4')

# ================= clock/timer v4 =================
NEW_TIMER = """function fmtClock(){
 if(!M)return '0:00';
 const min=M.minute;
 if(min>90)return `90+${min-90}'`;
 if(min>=90)return "90'";
 const sec=Math.floor((M.clockSec||0)%60);
 return `${min}:${String(sec).padStart(2,'0')}`;
}
function updateClockDisplay(){const e=$('sbMinute');if(e)e.textContent=fmtClock()}
function startLiveTimer(){
 if(!M)return;
 clearInterval(M.timer);clearInterval(M.uiTimer);
 M.lastUi=Date.now();
 M.uiTimer=setInterval(()=>{
   if(!M||M.finished)return;
   if(M.paused||M.halfPause){M.lastUi=Date.now();return}
   const now=Date.now();const dt=Math.min(250,now-(M.lastUi||now));M.lastUi=now;
   M.clockSec=(M.clockSec||0)+dt/7.5*M.speed;
   updateClockDisplay();
   const should=Math.floor(M.clockSec/60)+1;
   while(should>M.minute&&M.minute<M.matchEnd&&!M.finished&&!M.halfPause)stepMinute(false);
 },100);
}
"""
slice_replace('function startLiveTimer(){', '\nfunction setSpeed', NEW_TIMER, 'clock timer')

# ================= substitutions with cards =================
NEW_SUB_LIST = """let subSel={out:null,in:null};
function populateSubSelects(){renderSubCards()}
function subCardHTML(p,side){
 const sel=subSel[side]===p.id;
 const metric=side==='out'?`🔋 ${fa(Math.round(p.fitness))}`:`⭐ ${fa(p.rating)}`;
 const fitPct=clamp(Math.round(p.fitness),0,100);
 return `<div class="subCard ${sel?'sel':''}" onclick="selectSub('${side}',${p.id})">
   <div class="mFace">${faceHTML(p,myTeam())}</div>
   <div style="flex:1;min-width:0"><div class="sn">${p.name}</div><div class="sm">${POS_FA[p.pos]} ـ ${metric} ـ ⚽ ${fa(p.goals)} گل</div></div>
   <div class="sFit"><i style="width:${fitPct}%"></i></div>
 </div>`;
}
function selectSub(side,id){
 subSel[side]=id;sndClick();renderSubCards();
}
function renderSubCards(){
 const outL=$('subOutList'),inL=$('subInList');if(!outL||!inL||!M)return;
 outL.innerHTML=M.myXI.map(p=>subCardHTML(p,'out')).join('');
 const xiIds=new Set(M.myXI.map(p=>p.id));
 const bench=myTeam().players.filter(p=>!xiIds.has(p.id)&&!p.suspended&&!p.subbedOut).sort((a,b)=>b.rating-a.rating).slice(0,12);
 inL.innerHTML=bench.length?bench.map(p=>subCardHTML(p,'in')).join(''):'<p class="muted" style="font-size:13px">نیمکت خالیه!</p>';
 const btn=$('applySubBtn');
 if(btn){
   const ok=subSel.out&&subSel.in;
   btn.disabled=!ok;
   if(ok){const o=M.myXI.find(p=>p.id===subSel.out);const i2=myTeam().players.find(p=>p.id===subSel.in);btn.textContent=`🔄 انجام تعویض: ${i2?i2.name:''} ← ${o?o.name:''}`}
   else btn.textContent='ابتدا خروجی و ورودی را از کارت‌ها انتخاب کن';
 }
 updateSubUI();
}
"""
slice_replace('function populateSubSelects(){', '\nfunction updateSubUI', NEW_SUB_LIST, 'sub cards list')

NEW_APPLY_SUB = """function applySub(){
 if(!M||M.finished)return;
 if((M.subsUsed||0)>=3){toast('⚠️ هر سه تعویض انجام شده!');return}
 const out=M.myXI.find(p=>p.id===subSel.out);const inn=myTeam().players.find(p=>p.id===subSel.in);
 if(!out||!inn||out===inn){toast('⚠️ اول کارت بازیکن خروجی و ورودی را انتخاب کن');return}
 out.countedApp=true;out.apps++;out.minutes=(out.minutes||0)+M.minute;out.subbedOut=true;
 inn.subMinute=M.minute;
 M.myXI=M.myXI.map(p=>p.id===out.id?inn:p);
 M.myStr=teamStrengths(myTeam(),S.tactic,true,M.myXI);
 M.subsUsed=(M.subsUsed||0)+1;
 subSel={out:null,in:null};
 addComm(`🔄 تعویض برای ${myTeam().name}: <b>${inn.name}</b> به جای <b>${out.name}</b> وارد زمین شد.`,'chance',M.minute);
 sndClick();
 placeMatchTokens();animateTokens(50,50,null);renderSubCards();
 toast(`🔄 ${inn.name} وارد بازی شد`);
}
"""
slice_replace('function applySub(){', '\nfunction confettiBurst', NEW_APPLY_SUB, 'applySub cards')

# ================= step minute v4 =================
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
 const _hyb=(S.stadiumCustom&&S.stadiumCustom.upgrades)||{};
 if(_hyb.hybrid)pMe*=1.03;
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
   const tx=possSide==='me'?(Math.random()<0.3?rnd(58,74):rnd(28,58)):(Math.random()<0.3?rnd(26,42):rnd(42,72));
   const ty=rnd(20,80);
   const bx=Math.round((M.ballX||50)+(tx-(M.ballX||50))*0.5);
   const by=Math.round((M.ballY||50)+(ty-(M.ballY||50))*0.5);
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
   updateClockDisplay();
   M.mom*=0.92;
   updateScoreboard();
 }
 if(min===45&&!silent){
   addComm('🔔 سوت پایان نیمهٔ اول! بازیکنان به رختکن میرن.',null,min);
   sndWhistle(2);M.halfPause=true;
   setTimeout(()=>{if(M)M.halfPause=false},1900);
 }
 if(min===46&&!silent)addComm('▶️ نیمهٔ دوم آغاز شد!',null,min);
 if(min===90&&!silent)addComm(`⏱️ وقت اضافه اعلام شد: ${fa(M.added)} دقیقه!`,'chance',min);
 if(min>=M.matchEnd)finishMatch();
}
"""
slice_replace('function stepMinute(silent){', '\nfunction doChance', NEW_STEP, 'step v4')

# ================= doChance v4 staged ball =================
NEW_CHANCE = """function doChance(side,silent){
 const res=processChance(side,M.fx,M.myStr,M.opStr,M.myXI,M.opXI,M.mental);
 const min=M.minute;
 if(side==='me')M.stats.shotsMe++;else M.stats.shotsOpp++;
 M.mom=clamp(M.mom+(side==='me'?7:-7),-100,100);
 const myTeamName=myTeam().name;
 const oppName=teamById(M.fx.home===S.myTeamId?M.fx.away:M.fx.home).name;
 const gx=side==='me'?97.2:2.8;
 if(!silent){
   const bx=side==='me'?rnd(76,86):rnd(14,24);const by=rnd(30,70);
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
     const gy=rnd(44,56);
     setTimeout(()=>{if(!M||M.finished)return;setBall(gx,gy);animateTokens(gx,gy,side)},230);
     setTimeout(()=>{
       if(!M||M.finished)return;
       const gf=$('goalFlash');gf.textContent=side==='me'?'⚽ گل!':'⚽ گل حریف';gf.classList.remove('hidden');
       gf.style.animation='none';void gf.offsetWidth;gf.style.animation='';
       setTimeout(()=>gf.classList.add('hidden'),1500);
       if(side==='me'){confettiBurst(90);sndGoalSnd()}else sndBad();
       updateScoreboard();
     },520);
     setTimeout(()=>{if(M&&!M.finished){setBall(50,50);animateTokens(50,50,null)}},1650);
   }
 }else{
   const r=Math.random();
   let txt,onT=false,outcome='miss';
   if(side==='me')txt=pick(COMM.chanceMine).replace('{s}',`<b>${res.scorer.name}</b>`);
   else txt=pick(COMM.chanceOpp).replace('{s}',`<b>${res.scorer.name}</b>`);
   if(r<0.18){txt+=' '+pick(COMM.post);onT=true;outcome='post'}
   else if(r<0.5){txt+=' '+pick(COMM.save);onT=true;outcome='save'}
   else txt+=' '+pick(COMM.miss);
   if(onT){if(side==='me')M.stats.onMe++;else M.stats.onOp++}
   if(!silent){
     addComm(txt,'chance',min);
     const gy2=rnd(40,60);
     setTimeout(()=>{
       if(!M||M.finished)return;
       if(outcome==='post'){
         const py=Math.random()<0.5?41.5:58.5;setBall(gx,py);animateTokens(gx,py,side);
         setTimeout(()=>{if(M&&!M.finished){setBall(side==='me'?68:32,rnd(35,65));animateTokens(50,50,null)}},650);
       }else if(outcome==='save'){
         const sx=side==='me'?90.5:9.5;setBall(sx,gy2);animateTokens(sx,gy2,side);
         setTimeout(()=>{if(M&&!M.finished){setBall(side==='me'?72:28,gy2<50?rnd(10,24):rnd(76,90));animateTokens(50,50,null)}},650);
       }else{
         const wy=Math.random()<0.5?rnd(20,32):rnd(68,80);setBall(gx,wy);animateTokens(gx,wy,side);
         setTimeout(()=>{if(M&&!M.finished){setBall(50,50);animateTokens(50,50,null)}},650);
       }
     },230);
   }
 }
}
"""
slice_replace('function doChance(side,silent){', '\nfunction updateScoreboard', NEW_CHANCE, 'chance v4')

# ================= scoreboard v4 (+big screen) =================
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
 const bs=e('bigScreen');
 if(bs&&bs.style.display!=='none')bs.textContent=`${h} - ${a}   ${fmtClock()}`;
}
"""
slice_replace('function updateScoreboard(){', '\nfunction skipMatch', NEW_SCORE, 'scoreboard v4')

# ================= skip match v4 =================
NEW_SKIP = """function skipMatch(){
 if(!M||M.finished)return;
 clearInterval(M.timer);clearInterval(M.uiTimer);
 const pm=$('preMatch');if(pm)pm.classList.add('hidden');
 $('matchOverlay').classList.remove('hidden');
 while(M.minute<M.matchEnd)stepMinute(true);
 M.clockSec=M.matchEnd*60;
 finishMatch();
}
"""
slice_replace('function skipMatch(){', '\nfunction finishMatch', NEW_SKIP, 'skip v4')

# ================= full-time stats + round news (before finishMatch) =================
FT_JS = """function fmtMin(min){return min>90?('90+'+(min-90)):min}
function showFullTimeStats(fx,gate,wages,myRes,fansBefore){
 const box=$('fullTimeBox');if(!box||!M)return;
 const h=teamById(fx.home),a=teamById(fx.away);
 const oppId=fx.home===S.myTeamId?fx.away:fx.home;const opp=teamById(oppId);
 const st=M.stats;const tot=(st.possMe+st.possOpp)||1;const pm=Math.round(st.possMe/tot*100);
 const pts={};
 M.events.forEach(ev=>{pts[ev.scorer]=(pts[ev.scorer]||0)+3;if(ev.assist)pts[ev.assist]=(pts[ev.assist]||0)+2});
 const allXI=[...M.myXI,...M.opXI];
 const motm=allXI.map(p=>({p,score:(pts[p.name]||0)+(p.rating-70)*0.15})).sort((x,y)=>y.score-x.score)[0];
 const evList=M.events.length?M.events.map(ev=>`<div style="display:flex;justify-content:space-between;gap:10px;padding:6px 2px;border-bottom:1px solid rgba(255,255,255,.06)"><span>⚽ <b>${ev.scorer}</b> <span class="muted">(${ev.side==='me'?myTeam().name:opp.name})</span>${ev.assist?` ـ پاس گل: ${ev.assist}`:''}</span><span class="gold" dir="ltr">${fmtMin(ev.minute)}'</span></div>`).join(''):'<p class="muted" style="padding:8px 2px">در این بازی گلی رد و بدل نشد.</p>';
 const net=gate-wages;
 const fansDelta=Math.round((S.fans||55)-(fansBefore||55));
 const resTxt=myRes==='win'?'🏆 برد':myRes==='loss'?'😔 باخت':'🤝 مساوی';
 box.innerHTML=`
  <h3 style="margin-bottom:6px">📊 آمار پایان بازی ـ ${resTxt}</h3>
  <p class="muted" style="font-size:13px;line-height:1.9;margin-bottom:12px">${h.name} <b style="color:#fff">${fa(fx.hg)} ـ ${fa(fx.ag)}</b> ${a.name} | ${motm?`⭐ بهترین بازیکن زمین: <b class="gold">${motm.p.name}</b> (${M.myXI.includes(motm.p)?myTeam().name:opp.name})`:''}</p>
  <div class="ftGrid">
    <div class="ftStat"><span class="muted" style="font-size:12px;display:block">🎛️ مالکیت توپ (تو ـ حریف)</span><span class="v">${fa(pm)}٪ ـ ${fa(100-pm)}٪</span></div>
    <div class="ftStat"><span class="muted" style="font-size:12px;display:block">🎯 شوت‌ها (تو ـ حریف)</span><span class="v">${fa(st.shotsMe)} ـ ${fa(st.shotsOpp)}</span></div>
    <div class="ftStat"><span class="muted" style="font-size:12px;display:block">🥅 شوت در چارچوب (تو ـ حریف)</span><span class="v">${fa(st.onMe)} ـ ${fa(st.onOp)}</span></div>
    <div class="ftStat"><span class="muted" style="font-size:12px;display:block">💰 پاداش بازی (درآمد ـ حقوق)</span><span class="v" style="color:${net>=0?'#7dffb0':'#ff9a9a'}">${net>=0?'+':''}${fa(net)} میلیارد</span><div class="muted" style="font-size:12px;margin-top:3px">درآمد بازی: ${fa(gate)} | حقوق هفتگی: ${fa(wages)}</div></div>
    <div class="ftStat"><span class="muted" style="font-size:12px;display:block">📣 تغییر محبوبیت هواداران</span><span class="v">${fansDelta>0?'+':''}${fa(fansDelta)}</span><div class="muted" style="font-size:12px;margin-top:3px">عدد فعلی: ${fa(Math.round(S.fans||55))} از ۱۰۰</div></div>
    <div class="ftStat"><span class="muted" style="font-size:12px;display:block">🔄 تعویض‌های این بازی</span><span class="v">${fa(M.subsUsed||0)} تعویض</span><div class="muted" style="font-size:12px;margin-top:3px">سیستم نهایی: <span dir="ltr">${S.tactic}</span></div></div>
  </div>
  <h4 style="margin:14px 0 8px">⚽ گلزنان بازی</h4>
  ${evList}`;
 box.classList.remove('hidden');
 setTimeout(()=>{try{box.scrollIntoView({behavior:'smooth',block:'center'})}catch(e){}},250);
}
function generateRoundNews(round){
 const list=S.fixtures.filter(f=>f.round===round&&f.played);
 if(!list.length)return;
 const bw=[...list].sort((x,y)=>Math.abs(y.hg-y.ag)-Math.abs(x.hg-x.ag))[0];
 if(bw&&Math.abs(bw.hg-bw.ag)>=3){
   const w=teamById(bw.hg>bw.ag?bw.home:bw.away),l=teamById(bw.hg>bw.ag?bw.away:bw.home);
   addNews(`📰 سنگین‌ترین برد هفتهٔ ${fa(round)}: ${w.name} ${fa(Math.max(bw.hg,bw.ag))} ـ ${fa(Math.min(bw.hg,bw.ag))} ${l.name} را شکست داد.`);
 }
 const upset=list.find(f=>{
   if(f.hg===f.ag)return false;
   const h=teamById(f.home),a=teamById(f.away);
   const w=f.hg>f.ag?h:a,lo=f.hg>f.ag?a:h;
   return lo.rating-w.rating>=6;
 });
 if(upset){
   const h=teamById(upset.home),a=teamById(upset.away);
   const w=upset.hg>upset.ag?h:a,lo=upset.hg>upset.ag?a:h;
   addNews(`😲 شگفتی هفتهٔ ${fa(round)}! ${w.name} با وجود قدرت کمتر، ${lo.name} را ${fa(Math.max(upset.hg,upset.ag))} ـ ${fa(Math.min(upset.hg,upset.ag))} برد.`);
 }
 const tbl=sortedTable();const lead=tbl[0];
 addNews(`🏆 بعد از هفتهٔ ${fa(round)}، ${lead.name} با ${fa(lead.pts)} امتیاز صدرنشین لیگ برتر است.`);
 const sc=allScorers()[0];
 if(sc)addNews(`⚽ ${sc.p.name} از ${sc.t.name} با ${fa(sc.p.goals)} گل فعلاً آقای گل لیگ (داخل بازی) است.`);
}
"""
rep('function finishMatch(){', FT_JS + '\nfunction finishMatch(){', 'fulltime+news fns')

# finishMatch integrations
rep("if(myRes==='win')S.streak=(S.streak||0)+1;else S.streak=0;",
    "if(myRes==='win')S.streak=(S.streak||0)+1;else S.streak=0;\n const fansBefore=S.fans||55;", 'fansBefore capture')
rep('+Math.round((S.fans||55)/25);',
    "+Math.round((S.fans||55)/25)+((((S.stadiumCustom||{}).upgrades||{}).vip)?3:0);", 'VIP gate bonus')
rep('simulateOtherFixtures(fx.round);', 'simulateOtherFixtures(fx.round);\n generateRoundNews(fx.round);', 'call round news')
rep('M.finished=true;clearInterval(M.timer);', 'M.finished=true;clearInterval(M.timer);clearInterval(M.uiTimer);', 'clear ui timer')
rep(" save();\n}\nfunction applyResult", " sndWhistle(3);\n showFullTimeStats(fx,gate,wages,myRes,fansBefore);\n save();\n}\nfunction applyResult", 'finish stats call')

c = html.count("$('sbMinute').textContent=\"90'\";")
print('sbMinute 90 occurrences:', c)
html = html.replace("$('sbMinute').textContent=\"90'\";", 'updateClockDisplay();')

# applyResult morale for AI teams
rep('else{h.drawn++;a.drawn++;h.pts++;a.pts++}',
    "else{h.drawn++;a.drawn++;h.pts++;a.pts++}\n [h,a].forEach((tm,idx)=>{if(tm.id===S.myTeamId)return;const xi=bestXI(tm,'4-3-3');const gf=idx===0?fx.hg:fx.ag,ga=idx===0?fx.ag:fx.hg;xi.forEach(p=>p.morale=clamp(p.morale+(gf>ga?4:gf<ga?-3:1),0,100))});", 'ai morale')

# AI fixtures expected goals from attributes/overall
rep('const expH=clamp(1.35+diff,0.2,3.2),expA=clamp(1.1-diff,0.2,3.0);',
    "const hStr=teamStrengths(h,'4-3-3',false),aStr=teamStrengths(a,'4-3-3',false);\n   const expH=clamp(1.15+(hStr.effAtt-aStr.effDef)*0.05+(hStr.effMid-aStr.effMid)*0.015,0.25,3.4),expA=clamp(0.95+(aStr.effAtt-hStr.effDef)*0.05+(aStr.effMid-hStr.effMid)*0.015,0.25,3.2);", 'ai xg from attributes')

open(HTML, 'w', encoding='utf-8').write(html)
print(f'done {orig//1024}KB -> {len(html)//1024}KB')
