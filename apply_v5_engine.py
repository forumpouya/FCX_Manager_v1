#!/usr/bin/env python3
"""V5 part 2: live top-down 2D engine, set pieces, replay, 5 mentalities + tactics, editor drag&drop."""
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

# ============ stadium visuals v5 ============
NEW_VISUALS = """function applyStadiumVisuals(){
 const f=$('stadiumFrame');if(!f||!S)return;
 const sc=S.stadiumCustom||{theme:'classic',upgrades:{}};
 const up=sc.upgrades||{};
 f.className='stadiumFrame theme-'+(sc.theme||'classic')+' '+(sc.pattern||'patV')+(up.led?' hasLED':'')+(up.roof?' hasRoof':'')+(up.hybrid?' hybrid':'');
 if(sc.seat)f.style.setProperty('--seat',sc.seat);
 const bs=$('bigScreen');if(bs)bs.style.display=up.screen?'block':'none';
 const me=myTeam();const txt=sc.boardText||`${me?me.name:''} ـ خانهٔ ${stadiumNameOf(me)}`;
 const t1=$('adTop'),t2=$('adBot');if(t1)t1.textContent='🪧 '+txt;if(t2)t2.textContent='🪧 '+txt;
 document.querySelectorAll('.goalPost').forEach(g=>{g.style.borderColor=sc.postColor||'#fff'});
}
function setStadiumPattern(p){S.stadiumCustom.pattern=p;renderAll();toast('🌿 طرح چمن زمین عوض شد!')}
function setPostColor(c){S.stadiumCustom.postColor=c;renderAll();toast('🥅 رنگ تیر دروازه عوض شد!')}
function setSeatColor(v){S.stadiumCustom.seat=v.split('|')[0];renderAll();toast('💺 رنگ صندلی‌های ورزشگاه عوض شد!')}
function saveBoardText(){
 const v=($('boardTextInput').value||'').trim();
 S.stadiumCustom.boardText=v;
 renderAll();applyStadiumVisuals();
 toast(v?'🪧 متن تابلوهای تبلیغاتی ثبت شد!':'🪧 متن تابلوها به نام باشگاه برگشت');
}
"""
slice_replace('function applyStadiumVisuals(){', '\nfunction renderShop(){', NEW_VISUALS, 'stadium visuals')

rep("document.querySelectorAll('.themeBtn').forEach(b=>b.classList.toggle('on',b.dataset.theme===((S.stadiumCustom&&S.stadiumCustom.theme)||'classic')));",
    """document.querySelectorAll('.themeBtn').forEach(b=>b.classList.toggle('on',b.dataset.theme===((S.stadiumCustom&&S.stadiumCustom.theme)||'classic')));
 document.querySelectorAll('.patBtn').forEach(b=>b.classList.toggle('on',b.dataset.pat===((S.stadiumCustom&&S.stadiumCustom.pattern)||'patV')));
 document.querySelectorAll('.postDot').forEach(b=>b.classList.toggle('on',b.dataset.post===((S.stadiumCustom&&S.stadiumCustom.postColor)||'#ffffff')));
 const _seatSel=$('seatSel');if(_seatSel&&S.stadiumCustom){const _cur=S.stadiumCustom.seat||'';for(let _i=0;_i<_seatSel.options.length;_i++){if(_seatSel.options[_i].value.indexOf(_cur)===0){_seatSel.selectedIndex=_i;break}}}
 const _bi=$('boardTextInput');if(_bi&&document.activeElement!==_bi)_bi.value=(S.stadiumCustom&&S.stadiumCustom.boardText)||'';""", 'renderStadiumCard sync')

# ============ formation editor v5 ============
NEW_FORMATION = """function renderFormation(){
 if(!S)return;
 const me=myTeam();
 $('tacticBtns').innerHTML=Object.keys(FORMATIONS).map(f=>`<button class="tacticBtn ${S.tactic===f?'on':''}" onclick="setTactic('${f}')">${fa(f)}</button>`).join('')+
   `<span class="muted" style="font-size:13px;align-self:center">${FORMATIONS[S.tactic].label}</span>`;
 const xi=bestXI(me,S.tactic);
 const spots=(S.customCoords&&S.customCoords[S.tactic])||COORDS[S.tactic];
 const pitch=$('pitchEl');
 pitch.querySelectorAll('.token').forEach(t=>t.remove());
 xi.forEach((p,i)=>{
   const [x,y]=spots[i]||[50,50];
   const d=document.createElement('div');
   d.className='token';d.style.left=x+'%';d.style.top=y+'%';d.dataset.idx=i;
   d.innerHTML=`<div class="tRate">${fa(p.rating)}</div><div class="faceBox">${faceHTML(p,me)}</div><div class="tName">${p.name}</div>${S.captainId===p.id?'<div class="capBadge">کاپیتان</div>':''}`;
   d.onpointerdown=ev=>startTokenDrag(ev,d,i,pitch);
   pitch.appendChild(d);
 });
 if(xi.length<11){
   const warn=document.createElement('div');
   warn.style.cssText='position:absolute;top:10px;right:50%;transform:translateX(50%);background:#c92a2a;color:#fff;border-radius:10px;padding:6px 14px;font-size:13px;font-weight:bold;z-index:8';
   warn.textContent='⚠️ تیم کمتر از ۱۱ بازیکن دارد! از بازار خرید کن';
   pitch.appendChild(warn);
 }
 const st=teamStrengths(me,S.tactic,true);
 const penT=[...xi].sort((a,b)=>b.st.sho-a.st.sho)[0];
 const corT=[...xi].sort((a,b)=>b.st.pas-a.st.pas)[0];
 if(penT&&!S.penTakerId)S.penTakerId=penT.id;
 $('formationInfo').innerHTML=barRow('🎯 حمله',st.att)+barRow('⚙️ خط میانی',st.mid,'blueFill')+barRow('🛡️ دفاع',st.def,'goldFill')+barRow('❤️ روحیه',st.morale,'redFill')+barRow('🔋 آمادگی',st.fitness)+
  `<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:12px">
     <div><label class="muted" style="font-size:12.5px;font-weight:bold;display:block;margin-bottom:6px">© کاپیتان تیم</label>
     <select class="inp" onchange="setCaptain(this.value)" style="padding:8px 10px;width:100%"><option value="">انتخاب کن...</option>${xi.map(p=>`<option value="${p.id}" ${p.id===S.captainId?'selected':''}>${p.name} (${POS_FA[p.pos]})</option>`).join('')}</select></div>
     <div><label class="muted" style="font-size:12.5px;font-weight:bold;display:block;margin-bottom:6px">⚽ پنالتی‌زن</label>
     <select class="inp" onchange="setPenTaker(this.value)" style="padding:8px 10px;width:100%">${xi.map(p=>`<option value="${p.id}" ${p.id===S.penTakerId?'selected':''}>${p.name} ـ شوت ${fa(p.st.sho)}</option>`).join('')}</select></div>
   </div>
   <p class="muted" style="font-size:12.5px;line-height:1.9;margin-top:8px">🚩 کرنرزن پیشنهادی: <b class="gold">${corT?corT.name:'—'}</b></p>
   <p class="muted" style="font-size:12.5px;line-height:1.9">💡 بازیکن‌ها رو روی زمین <b>بکش و جابه‌جا کن</b> تا جایگیری دلخواهت ذخیره بشه و توی بازی زنده دقیقاً با همین چیدمان بازی کنن. بدون کشیدن روی بازیکن کلیک کن تا کارتش باز بشه.</p>
   <button class="btn btnGhost" onclick="resetSpots()" style="margin-top:6px">↩️ بازنشانی چیدمان این سیستم</button>
   ${S.buff.att||S.buff.def||S.buff.team?`<p style="font-size:13px;color:var(--green);line-height:1.9">🏋️ اثر تمرین فعال: حمله +${fa(S.buff.att)} | دفاع +${fa(S.buff.def)} | تیم +${fa(S.buff.team)}</p>`:''}`;
 const xiIds=new Set(xi.map(p=>p.id));
 const bench=me.players.filter(p=>!xiIds.has(p.id)).sort((a,b)=>b.rating-a.rating);
 $('benchList').innerHTML=bench.length?bench.map(p=>`
   <div class="benchRow" onclick="openPlayer(${me.id},${p.id})">
     <div class="mFace" style="width:38px;height:38px">${faceHTML(p,me)}</div>
     <span class="posDot">${POS_FA[p.pos]}</span>
     <span style="flex:1">${p.name}</span>
     <span class="muted" style="font-size:12px">❤️ ${fa(Math.round(p.morale))} 🔋 ${fa(Math.round(p.fitness))}</span>
     <b class="gold">${fa(p.rating)}</b>
   </div>`).join(''):'<p class="muted" style="font-size:13.5px">نیمکت خالیه!</p>';
}
function startTokenDrag(ev,d,i,pitch){
 ev.preventDefault();
 const rect=pitch.getBoundingClientRect();
 const sx=ev.clientX,sy=ev.clientY;
 const orig=[parseFloat(d.style.left)||50,parseFloat(d.style.top)||50];
 let moved=false;
 const mv=e=>{
   if(Math.abs(e.clientX-sx)+Math.abs(e.clientY-sy)>6)moved=true;
   const dx=(e.clientX-sx)/rect.width*100,dy=(e.clientY-sy)/rect.height*100;
   d.style.left=clamp(orig[0]+dx,4,96)+'%';d.style.top=clamp(orig[1]+dy,4,96)+'%';d.style.zIndex=9;
 };
 const up=()=>{
   window.removeEventListener('pointermove',mv);window.removeEventListener('pointerup',up);
   d.style.zIndex='';
   if(moved){
     if(!S.customCoords)S.customCoords={};
     if(!S.customCoords[S.tactic])S.customCoords[S.tactic]=COORDS[S.tactic].map(c=>[...c]);
     S.customCoords[S.tactic][i]=[Math.round(parseFloat(d.style.left)),Math.round(parseFloat(d.style.top))];
     save();sndClick();toast('💾 جایگیری بازیکن ذخیره شد');
   }else{
     const me=myTeam();const xi=bestXI(me,S.tactic);const p=xi[i];if(p)openPlayer(me.id,p.id);
   }
 };
 window.addEventListener('pointermove',mv);window.addEventListener('pointerup',up);
}
function setCaptain(v){
 S.captainId=v?+v:null;
 const p=myTeam().players.find(x=>x.id===S.captainId);
 if(p)addNews(`© ${p.name} به‌عنوان کاپیتان تیم انتخاب شد.`);
 renderAll();toast(p?`© کاپیتان جدید: ${p.name}`:'© کاپیتان انتخاب نشد');
}
function setPenTaker(v){S.penTakerId=v?+v:null;renderAll();toast('⚽ پنالتی‌زن ذخیره شد')}
function resetSpots(){if(S.customCoords)delete S.customCoords[S.tactic];renderAll();toast('↩️ چیدمان این سیستم بازنشانی شد')}
"""
slice_replace('function renderFormation(){', '\nfunction setTactic', NEW_FORMATION, 'renderFormation v5')
rep("function setTactic(f){S.tactic=f;addNews(`📋 سیستم تیم به <span dir=\"ltr\">${f}</span> تغییر کرد.`);renderAll();toast(`📋 سیستم ${f} انتخاب شد`)}",
    "function setTactic(f){S.tactic=f;addNews(`📋 سیستم تیم به ${fa(f)} تغییر کرد.`);renderAll();toast(`📋 سیستم ${fa(f)} انتخاب شد`)}", 'setTactic fa')

# addComm minute persian for added time
rep("${minute>90?('90+'+(minute-90)):fa(minute)}'", "${minute>90?('۹۰+'+fa(minute-90)):fa(minute)}'", 'comm 90+')

# ============ spots / buildEnts ============
NEW_SPOTS = """function spotsFor(xi,tactic,isMine){
 const c=(isMine&&S.customCoords&&S.customCoords[tactic])?S.customCoords[tactic]:(COORDS[tactic]||COORDS['4-3-3']);
 return xi.map((p,i)=>{
   const v=c[i]||[50,50];
   let x=clamp(6+(90-v[1])*1.03,3,97),y=clamp(v[0],4,96);
   if(isMine&&p.duty){if(p.duty==='att')x+=5;else if(p.duty==='def')x-=5}
   x=clamp(x,3,97);
   if(!isMine){x=100-x;y=100-y}
   return {x,y,hx:x,hy:y};
 });
}
function buildEnts(keepPos){
 const pitch=$('matchPitch');if(!pitch||!M)return;
 const old={};
 if(keepPos&&M.ents){M.ents.me.concat(M.ents.opp).forEach(e=>old[e.p.id]=e)}
 pitch.querySelectorAll('.mToken').forEach(t=>t.remove());
 const oppT=teamById(M.fx.home===S.myTeamId?M.fx.away:M.fx.home);
 const mk=(xi,tactic,isMine,color,team)=>{
   const spots=spotsFor(xi,tactic,isMine);
   return xi.map((p,i)=>{
     const o=old[p.id];
     const e={p,team:isMine?'me':'opp',x:o?o.x:spots[i].x,y:o?o.y:spots[i].y,hx:spots[i].hx,hy:spots[i].hy,tx:spots[i].x,ty:spots[i].y,seed:Math.random()*10,el:null,sentOff:!!o&&o.sentOff,sprint:false};
     const d=document.createElement('div');d.className='mToken'+(p.pos==='GK'?' gkTok':'')+(e.sentOff?' sentOff':'');d.style.borderColor=color;
     d.style.left=e.x+'%';d.style.top=e.y+'%';
     d.title=p.name+' ('+POS_FA[p.pos]+') ـ امتیاز '+fa(p.rating);
     d.innerHTML=`<span class="mFace">${faceHTML(p,team)}</span><span class="mNum">${fa(p.num)}</span>`;
     pitch.appendChild(d);e.el=d;return e;
   });
 };
 M.ents={me:mk(M.myXI,S.tactic,true,'#f5c542',myTeam()),opp:mk(M.opXI,M.oppTactic||'4-3-3',false,'#ff5a5a',oppT)};
 let r=$('refToken');
 if(!r){r=document.createElement('div');r.id='refToken';r.className='mToken refTok';r.title='داور مسابقه';pitch.appendChild(r)}
 M.ref={x:50,y:36,el:r};
 r.style.left='50%';r.style.top='36%';
}
function placeMatchTokens(keep){buildEnts(keep)}
function animateTokens(){/* موتور جدید موقعیت‌ها را مستقیم رندر می‌کند */}
"""
slice_replace('function placeMatchTokens(){', '\nfunction openMatch(quick){', NEW_SPOTS, 'spots/buildEnts')

# ============ openMatch v5 ============
NEW_OPEN = """function openMatch(quick){
 const fx=currentFixture();
 if(!fx||fx.played){toast('⚠️ مسابقه‌ای برای این هفته نیست');return}
 const me=myTeam();const oppId=fx.home===S.myTeamId?fx.away:fx.home;const opp=teamById(oppId);
 const oppTactic=pick(['4-3-3','4-3-3','4-4-2','4-2-3-1','3-5-2','5-3-2','3-4-3','4-1-4-1','5-4-1']);
 const myStr=teamStrengths(me,S.tactic,true),opStr=teamStrengths(opp,oppTactic,false);
 M={fx,minute:0,myGoals:0,opGoals:0,timer:null,uiTimer:null,finished:false,quick:false,tac:{mental:0,press:1,tempo:1,line:1,width:1},
  opTac:{mental:0,press:1,tempo:1,line:1,width:1},oppTactic,
  myStr,opStr,myXI:myStr.xi,opXI:opStr.xi,events:[],momentum:rnd(-2,2),homeIsMe:fx.home===S.myTeamId,
  stats:{possSecMe:0,possSecOpp:0,shotsMe:0,shotsOpp:0,onMe:0,onOp:0,cornersMe:0,cornersOpp:0,foulsMe:0,foulsOpp:0,passesMe:0,passesOkMe:0,passesOpp:0,passesOkOpp:0,xgMe:0,xgOpp:0,yMe:0,yOp:0,rMe:0,rOp:0,savesMe:0,savesOpp:0},
  mom:0,paused:false,halfPause:false,speed:1,subsUsed:0,matchCards:{},cardEvents:[],subsLog:[],injuries:0,matchPts:{},
  clockSec:0,lastUi:Date.now(),added:rnd(2,4),matchEnd:94,ballX:50,ballY:50,
  suspMe:me.players.filter(p=>p.suspended).map(p=>p.id),suspOpp:opp.players.filter(p=>p.suspended).map(p=>p.id),tokMe:null,tokOp:null,
  ents:null,ball:{x:50,y:50},ref:null,carrier:null,poss:null,ballMode:'dead',ballTarget:null,ballTargetEnt:null,lastPasser:null,pendingHeader:null,shotInfo:null,
  phase:'kickoff',phaseT:0,decT:0,snaps:[],clip:null,clipTail:0,clipLabel:'',replaying:false,replayIdx:0,rafRunning:false,skipMode:false,lastEventMin:-9,halfKickDone:false,nowMs:0};
 M.matchEnd=90+M.added;
 try{subSel={out:null,in:null}}catch(e){}
 const hTeam=teamById(fx.home),aTeam=teamById(fx.away);
 $('sbHomeCrest').innerHTML=crestSVG(hTeam,52);$('sbHomeName').textContent=hTeam.name;
 $('sbAwayCrest').innerHTML=crestSVG(aTeam,52);$('sbAwayName').textContent=aTeam.name;
 $('sbScore').textContent='۰ - ۰';$('sbMinute').textContent='۰:۰۰';$('sbStatus').textContent='در حال برگزاری...';
 $('commentary').innerHTML='';
 const ftb=$('fullTimeBox');if(ftb)ftb.classList.add('hidden');
 const rb=$('replayBtn');if(rb)rb.classList.add('hidden');
 $('endMatchBtn').classList.add('hidden');$('skipBtn').classList.remove('hidden');
 const pb=$('pauseBtn');if(pb)pb.textContent='⏸️ مکث';
 document.querySelectorAll('.speedBtn').forEach(b=>b.classList.toggle('on',+b.dataset.speed===1));
 const lf=$('liveFormationSel');if(lf){lf.innerHTML=Object.keys(FORMATIONS).map(f=>`<option value="${f}" ${f===S.tactic?'selected':''}>${fa(f)}</option>`).join('')}
 setMental5UI(0);
 $('matchOverlay').classList.remove('hidden');
 buildEnts(false);applyStadiumVisuals();
 populateSubSelects();
 resetKickoff(M.homeIsMe?'me':'opp');
 addComm(`🏟️ بازی هفتهٔ ${fa(S.week)} بین ${hTeam.name} و ${aTeam.name} در ورزشگاه ${stadiumNameOf(hTeam)} آغاز شد!`,null,0);
 addComm(`📋 ترکیب تو با سیستم <b>${fa(S.tactic)}</b> ـ حریف با سیستم <b>${fa(oppTactic)}</b> بازی می‌کند.`,null,0);
 updateScoreboard();
 $('matchOverlay').classList.add('hidden');
 startPreMatch();
 document.body.style.overflow='hidden';
}
"""
slice_replace('function openMatch(quick){', '\nfunction startPreMatch', NEW_OPEN, 'openMatch v5')

# prematch end -> engine start
rep("""       placeMatchTokens();setBall(50,50);animateTokens(50,50,null);applyStadiumVisuals();
       document.body.style.overflow='hidden';
       startLiveTimer();sndWhistle(1);""",
    """       buildEnts(false);resetKickoff(M.homeIsMe?'me':'opp');applyStadiumVisuals();
       document.body.style.overflow='hidden';
       startLiveTimer();sndWhistle(1);""", 'prematch engine start')
rep("$('preLeagueTxt').textContent=`🏆 هفتهٔ ${fa(S.week)} لیگ برتر ایران ـ ورزشگاه ${stadiumNameOf(h)}`;",
    "$('preLeagueTxt').textContent=`🏆 هفتهٔ ${fa(S.week)} لیگ برتر ایران ـ ${jalaliRoundDate(S.week)} ـ ورزشگاه ${stadiumNameOf(h)}`;", 'prematch date')

# fmtClock persian
slice_replace('function fmtClock(){', '\nfunction updateClockDisplay', """function fmtClock(){
 if(!M)return '۰:۰۰';
 const min=M.minute;
 if(min>90)return `۹۰+${fa(min-90)}`;
 if(min>=90)return '۹۰';
 const sec=Math.floor((M.clockSec||0)%60);
 return `${fa(min)}:${fa(sec).padStart(2,'۰')}`;
}
""", 'fmtClock fa')

# startLiveTimer -> rAF starter
slice_replace('function startLiveTimer(){', '\nfunction setSpeed', """function startLiveTimer(){
 if(!M||M.rafRunning)return;
 M.rafRunning=true;M.lastFrame=performance.now();
 M.rafId=requestAnimationFrame(engineLoop);
}
""", 'startLiveTimer raf')

slice_replace('function setSpeed(s){', '\nlet subSel=', """function setSpeed(s){
 if(!M||M.finished)return;M.speed=s;
 document.querySelectorAll('.speedBtn').forEach(b=>b.classList.toggle('on',+b.dataset.speed===s));
 sndClick();
}
function togglePause(){
 if(!M||M.finished)return;M.paused=!M.paused;
 const pb=$('pauseBtn');if(pb)pb.textContent=M.paused?'▶️ ادامه':'⏸️ مکث';
 if(!M.paused)sndClick();
}
""", 'speed/pause v5')

# sub cards: exclude sent-off
rep("outL.innerHTML=M.myXI.map(p=>subCardHTML(p,'out')).join('');",
    "outL.innerHTML=M.myXI.filter(p=>{if(!M.ents)return true;const e=M.ents.me.find(x=>x.p.id===p.id);return !e||!e.sentOff}).map(p=>subCardHTML(p,'out')).join('');", 'sub sentoff filter')

# applySub v5
NEW_APPLY_SUB = """function applySub(){
 if(!M||M.finished)return;
 if((M.subsUsed||0)>=3){toast('⚠️ هر سه تعویض انجام شده!');return}
 const out=M.myXI.find(p=>p.id===subSel.out);const inn=myTeam().players.find(p=>p.id===subSel.in);
 if(!out||!inn||out===inn){toast('⚠️ اول کارت بازیکن خروجی و ورودی را انتخاب کن');return}
 const outEnt=M.ents?M.ents.me.find(e=>e.p.id===out.id):null;
 const wasCarrier=M.carrier&&M.carrier.p.id===out.id;
 out.countedApp=true;out.apps++;out.minutes=(out.minutes||0)+M.minute;out.subbedOut=true;
 inn.subMinute=M.minute;
 M.myXI=M.myXI.map(p=>p.id===out.id?inn:p);
 M.myStr=teamStrengths(myTeam(),S.tactic,true,M.myXI);
 M.subsUsed=(M.subsUsed||0)+1;
 M.subsLog.push({minute:M.minute,out:out.name,inn:inn.name});
 subSel={out:null,in:null};
 addComm(`🔄 تعویض برای ${myTeam().name}: <b>${inn.name}</b> به جای <b>${out.name}</b> وارد زمین شد.`,'chance',M.minute);
 sndClick();
 buildEnts(true);
 if(outEnt){const ne=M.ents.me.find(e=>e.p.id===inn.id);if(ne){ne.x=outEnt.x;ne.y=outEnt.y;if(wasCarrier){M.carrier=ne;M.ballMode='carrier'}}}
 renderSubCards();
 toast(`🔄 ${inn.name} وارد بازی شد`);
}
"""
slice_replace('function applySub(){', '\nfunction confettiBurst', NEW_APPLY_SUB, 'applySub v5')

# ============ BIG SLICE: mentality/tactics + engine (replaces setMentalUI..doChance) ============
ENGINE = r"""function setMental5UI(v){
 document.querySelectorAll('.mental5').forEach(b=>b.classList.toggle('on',+b.dataset.mental===v));
}
function setMental5(v){
 if(!M||M.finished)return;
 M.tac.mental=v;setMental5UI(v);
 const lbl={'-2':'🚌 فوق تدافعی','-1':'🛡️ تدافعی','0':'⚖️ متعادل','1':'🔥 هجومی','2':'🚀 فوق هجومی'}[v];
 addComm(`🧠 مربی حالت ${lbl} را انتخاب کرد؛ بازیکنان آماده‌ان.`,'chance',M.minute);
 sndClick();
}
function setTac(kind,val){
 if(!M||M.finished)return;
 M.tac[kind]=+val;
 const names={press:['پرسینگ عقب‌نشسته','پرسینگ متوسط','پرسینگ با فشار بالا'],tempo:['ریتم آرام','ریتم عادی','ریتم سریع'],line:['خط دفاعی عقب','خط دفاعی میانی','خط دفاعی جلو'],width:['عرض باریک','عرض عادی','عرض عریض']};
 if(names[kind])addComm(`🎛️ ${names[kind][+val]} فعال شد.`,'chance',M.minute);
 sndClick();
}
function setLiveFormation(f){
 if(!M||M.finished)return;
 S.tactic=f;
 const spots=spotsFor(M.myXI,f,true);
 M.myXI.forEach((p,i)=>{const e=M.ents.me.find(x=>x.p.id===p.id);if(e){e.hx=spots[i].hx;e.hy=spots[i].hy}});
 M.myStr=teamStrengths(myTeam(),f,true,M.myXI);
 addComm(`📋 سیستم تیم به ${fa(f)} تغییر کرد.`,'chance',M.minute);
 sndClick();
}

/* ================= موتور زندهٔ دوبعدی از بالا ================= */
function entsOf(side){return side==='me'?M.ents.me:M.ents.opp}
function otherSide(s){return s==='me'?'opp':'me'}
function attDir(side){return side==='me'?1:-1}
function goalXAtt(side){return side==='me'?98:2}
function goalXOwn(side){return side==='me'?2:98}
function dist2(a,b){const dx=a.x-b.x,dy=a.y-b.y;return dx*dx+dy*dy}
function oppNameOf(){return teamById(M.fx.home===S.myTeamId?M.fx.away:M.fx.home).name}
function findEnt(pid){if(!M||!M.ents)return null;return M.ents.me.concat(M.ents.opp).find(e=>e.p.id===pid)||null}
function credit(p,pts){if(!p)return;M.matchPts[p.id]=(M.matchPts[p.id]||0)+pts}
function bestOf(side,key,excludeGK){return entsOf(side).filter(e=>!e.sentOff&&(!excludeGK||e.p.pos!=='GK')).sort((a,b)=>b.p.st[key]-a.p.st[key])[0]||null}
function stepMinute(silent){if(silent)fastSimMinute()}

function resetKickoff(kickSide){
 if(!M||!M.ents)return;
 M.phase='kickoff';M.phaseT=0;M.poss=kickSide;M.ballMode='dead';M.shotInfo=null;M.pendingHeader=null;M.ballTargetEnt=null;M.lastPasser=null;M.carrier=null;
 M.ents.me.forEach(e=>{e.tx=e.hx;e.ty=e.hy});
 M.ents.opp.forEach(e=>{e.tx=e.hx;e.ty=e.hy});
 M.ball.x=50;M.ball.y=50;
 const t=entsOf(kickSide).filter(e=>!e.sentOff);
 M.carrier=t.find(e=>e.p.pos==='MF')||t.find(e=>e.p.pos==='FW')||t[5]||t[0];
 if(M.carrier){M.carrier.tx=50-attDir(kickSide)*2.5;M.carrier.ty=50}
}
function gainPossession(ent,side){
 if(!ent)return;
 M.poss=side;M.carrier=ent;M.ballMode='carrier';M.ballTargetEnt=null;M.pendingHeader=null;M.lastPasser=null;M.phase='play';
}
function entSpeed(e,sprint){
 const f=0.7+(e.p.fitness||70)/100*0.5;
 return (7.5+e.p.st.pac*0.085)*f*(sprint?1.18:1);
}
function moveEnt(e,dt){
 if(e.sentOff)return;
 const tx=e.tx==null?e.hx:e.tx,ty=e.ty==null?e.hy:e.ty;
 const dx=tx-e.x,dy=ty-e.y,d=Math.hypot(dx,dy);
 if(d<0.05)return;
 const step=Math.min(d,entSpeed(e,e.sprint)*dt);
 e.x+=dx/d*step;e.y+=dy/d*step;
}
function computeTargets(){
 const ball=M.ball,inPoss=M.poss;
 ['me','opp'].forEach(side=>{
  const att=attDir(side),tac=side==='me'?M.tac:M.opTac;
  const progS=att>0?(ball.x-50)/50:(50-ball.x)/50;
  const widthF=[0.78,1,1.22][tac.width];
  const list=entsOf(side);
  const pressSet=new Set();
  if(inPoss&&inPoss!==side&&M.carrier&&tac.press>0){
    const defs=list.filter(e=>!e.sentOff&&e.p.pos!=='GK').slice().sort((a,b)=>dist2(a,M.carrier)-dist2(b,M.carrier));
    defs.slice(0,tac.press).forEach(e=>pressSet.add(e));
  }
  list.forEach(e=>{
    e.sprint=false;
    if(e.sentOff){e.tx=side==='me'?3:97;e.ty=6;return}
    if(e.p.pos==='GK'){e.tx=goalXOwn(side);e.ty=clamp(50+(ball.y-50)*0.55,26,74);return}
    if(M.carrier===e&&M.ballMode==='carrier'){
      let ty=e.y+(50-e.y)*0.16;
      const defs=entsOf(otherSide(side));
      let near=null,nd=1e9;defs.forEach(d=>{const dd=dist2(d,e);if(dd<nd){nd=dd;near=d}});
      if(near&&nd<80)ty+=(e.y<near.y?-7:7);
      e.tx=clamp(goalXAtt(side)-att*4,4,96);e.ty=clamp(ty,6,94);e.sprint=!!(near&&nd<130);
      return;
    }
    if(pressSet.has(e)){e.tx=M.carrier.x+(side==='me'?-1.5:1.5);e.ty=M.carrier.y;e.sprint=true;return}
    if(M.ballMode==='pass'&&M.ballTargetEnt===e&&M.ballTarget){e.tx=clamp(M.ballTarget.x,3,97);e.ty=clamp(M.ballTarget.y,4,96);e.sprint=true;return}
    if(M.ballMode==='loose'&&dist2(e,ball)<260){e.tx=ball.x;e.ty=ball.y;return}
    const has=inPoss===side;
    let shiftX=has?att*(4+progS*13):att*(-5+progS*5);
    if(!has&&(e.p.pos==='DF'||e.p.pos==='MF'))shiftX+=att*(tac.line-1)*5;
    if(has&&e.p.pos==='FW')shiftX+=att*7;
    if(e.p.duty==='att')shiftX+=att*5;else if(e.p.duty==='def')shiftX-=att*5;
    e.tx=clamp(e.hx+shiftX+Math.sin(M.nowMs/900+e.seed*7)*1.2,3,97);
    e.ty=clamp(50+(e.hy-50)*widthF+Math.cos(M.nowMs/1100+e.seed*5)*0.9,5,95);
  });
 });
}
function phaseTargets(){
 const ph=M.phase;
 if(ph==='kickoff'){
   M.ents.me.forEach(e=>{e.tx=e.hx;e.ty=e.hy});M.ents.opp.forEach(e=>{e.tx=e.hx;e.ty=e.hy});
   if(M.carrier){M.carrier.tx=50-attDir(M.carrier.team)*2.5;M.carrier.ty=50}
   return;
 }
 if(ph==='goal'){
   const sc=M.lastShooterEnt;
   ['me','opp'].forEach(side=>entsOf(side).forEach(e=>{
     if(e.p.pos==='GK'){e.tx=goalXOwn(side);e.ty=50;return}
     if(sc&&e.team===sc.team&&e!==sc){e.tx=sc.x;e.ty=sc.y}
     else if(sc&&e===sc){e.tx=sc.x;e.ty=sc.y}
     else{e.tx=e.hx;e.ty=e.hy}
   }));
   return;
 }
 if(ph==='corner'){
   const side=M.cornerSide,att=attDir(side),gx=goalXAtt(side);
   const atk=entsOf(side).filter(e=>e.p.pos!=='GK'&&e!==M.cornerTaker&&!e.sentOff);
   atk.forEach((e,i)=>{e.tx=clamp(gx-att*(7+(i%3)*4),4,96);e.ty=clamp(24+(i%6)*11,10,90);e.sprint=false});
   entsOf(otherSide(side)).forEach(e=>{
     if(e.p.pos==='GK'){e.tx=goalXOwn(otherSide(side));e.ty=50;return}
     let near=null,nd=1e9;atk.forEach(a=>{const d=dist2(a,e);if(d<nd){nd=d;near=a}});
     if(near){e.tx=clamp(near.tx-att*2.5,4,96);e.ty=near.ty}else{e.tx=e.hx;e.ty=e.hy}
   });
   if(M.cornerTaker){M.cornerTaker.tx=gx;M.cornerTaker.ty=M.ballTarget?M.ballTarget.y:50}
   return;
 }
 if(ph==='fk'){
   const spot=M.fkSpot,side=M.fkSide,att=attDir(side);
   const defs=entsOf(otherSide(side)).slice().sort((a,b)=>dist2(a,spot)-dist2(b,spot));
   defs.slice(0,3).forEach((e,i)=>{if(e.p.pos==='GK'){e.tx=goalXOwn(otherSide(side));e.ty=50}else{e.tx=clamp(spot.x+att*7,4,96);e.ty=clamp(spot.y+(i-1)*3.2,6,94)}});
   defs.slice(3).forEach(e=>{if(e.p.pos!=='GK'){e.tx=e.hx-att*4;e.ty=e.hy}});
   entsOf(side).forEach(e=>{if(e!==M.fkTaker&&e.p.pos!=='GK'){e.tx=clamp(spot.x+att*6,4,96);e.ty=clamp(spot.y+(e.seed-5)*2.4,8,92)}});
   if(M.fkTaker){M.fkTaker.tx=spot.x-att*3;M.fkTaker.ty=spot.y}
   return;
 }
 if(ph==='pen'){
   M.ents.me.forEach(e=>{e.tx=e.hx;e.ty=e.hy});M.ents.opp.forEach(e=>{e.tx=e.hx;e.ty=e.hy});
   const side=M.penSide;
   const gk=entsOf(otherSide(side)).find(e=>e.p.pos==='GK');
   if(gk){gk.tx=goalXOwn(otherSide(side));gk.ty=50}
   if(M.penTaker){M.penTaker.tx=M.ball.x-attDir(side)*4;M.penTaker.ty=50}
   return;
 }
 if(ph==='goalkick'){
   const side=M.gkSide,att=attDir(side);
   const gk=entsOf(side).find(e=>e.p.pos==='GK');
   if(gk){gk.tx=goalXOwn(side)+att*9;gk.ty=42}
   M.ents.me.forEach(e=>{if(e.p.pos!=='GK'){e.tx=e.hx;e.ty=e.hy}});
   M.ents.opp.forEach(e=>{if(e.p.pos!=='GK'){e.tx=e.hx;e.ty=e.hy}});
   return;
 }
}
function updateBall(dt){
 const b=M.ball;
 if(M.ballMode==='carrier'&&M.carrier&&!M.carrier.sentOff){
   const c=M.carrier,att=attDir(c.team);
   b.x=c.x+att*1.7;b.y=clamp(c.y+Math.sin(M.nowMs/300+c.seed)*0.5,2,98);
 }else if(M.ballMode==='pass'&&M.ballTarget){
   const t=M.ballTarget,dx=t.x-b.x,dy=t.y-b.y,d=Math.hypot(dx,dy),sp=62*dt;
   if(d<=Math.max(1.6,sp))ballArrived();
   else{b.x+=dx/d*sp;b.y+=dy/d*sp;passInterceptCheck()}
 }else if(M.ballMode==='shot'&&M.shotInfo){
   const t=M.shotInfo.target,dx=t.x-b.x,dy=t.y-b.y,d=Math.hypot(dx,dy),sp=95*dt;
   if(d<=Math.max(1.8,sp)){b.x=t.x;b.y=t.y;resolveShotOutcome()}
   else{b.x+=dx/d*sp;b.y+=dy/d*sp}
 }else if(M.ballMode==='loose'){
   let best=null,bd=1e9;
   M.ents.me.concat(M.ents.opp).forEach(e=>{if(e.sentOff||e.p.pos==='GK')return;const dd=dist2(e,b);if(dd<bd){bd=dd;best=e}});
   if(best&&bd<6.5)gainPossession(best,best.team);
   else if(b.x<1||b.x>99||b.y<1.5||b.y>98.5){
     const side=otherSide(M.poss||'me');
     b.x=clamp(b.x,3,97);b.y=clamp(b.y,4,96);
     let near=null,nd=1e9;entsOf(side).filter(e=>!e.sentOff).forEach(e=>{const dd=dist2(e,b);if(dd<nd){nd=dd;near=e}});
     if(near){gainPossession(near,side);if(Math.random()<0.35)addComm(`🏈 پرتاب دستی سریع برای ${side==='me'?myTeam().name:oppNameOf()}.`,null,M.minute)}
   }
 }else if(M.ballMode==='settle'&&M.ballTarget){
   const t=M.ballTarget,dx=t.x-b.x,dy=t.y-b.y,d=Math.hypot(dx,dy),sp=45*dt;
   if(d<2)M.ballMode='dead';else{b.x+=dx/d*sp;b.y+=dy/d*sp}
 }
}
function passInterceptCheck(){
 if(Math.random()>0.3)return;
 const b=M.ball,side=M.poss||'me';
 const defs=entsOf(otherSide(side)).filter(e=>!e.sentOff&&e.p.pos!=='GK');
 let near=null,nd=1e9;defs.forEach(e=>{const d=dist2(e,b);if(d<nd){nd=d;near=e}});
 if(near&&nd<5){
   const pInt=clamp(0.05+((near.p.st.def||70)-70)*0.004,0.02,0.16);
   if(Math.random()<pInt){
     addComm(`✂️ توپ‌گیری! ${near.p.name} پاس رو قطع کرد.`,'chance',M.minute);
     credit(near.p,0.5);M.pendingHeader=null;
     gainPossession(near,near.team);
   }
 }
}
function isOffside(recv){
 const att=attDir(recv.team);
 const sorted=entsOf(otherSide(recv.team)).filter(e=>!e.sentOff).slice().sort((a,b)=>(att>0?b.x-a.x:a.x-b.x));
 const line=sorted[1]?sorted[1].x:(sorted[0]?sorted[0].x:50);
 return att>0?recv.x>line+1:recv.x<line-1;
}
function ballArrived(){
 const recv=M.ballTargetEnt;
 M.ballMode='dead';
 if(!recv||recv.sentOff){M.ballMode='loose';return}
 const side=recv.team;
 M.stats[side==='me'?'passesOkMe':'passesOkOpp']++;
 credit(M.lastPasser?M.lastPasser.p:null,0.15);
 if(M.pendingHeader){
   const ph=M.pendingHeader;M.pendingHeader=null;
   headerShot(recv,ph.taker,ph.side);return;
 }
 if(M.lastPasser&&Math.random()<0.45&&isOffside(recv)){
   addComm(`🚩 آفساید! ${recv.p.name} در موقعیت آفساید بود؛ بازی با ضربهٔ دروازه ادامه پیدا می‌کنه.`,'chance',M.minute);
   stageGoalKick(otherSide(side));return;
 }
 const lp=M.lastPasser;
 gainPossession(recv,side);
 M.lastPasser=lp;
}
function passBall(fromEnt,forcedEnt,forcedPoint){
 const side=fromEnt.team,att=attDir(side);
 let recv=forcedEnt||null;
 if(!recv){
   const mates=entsOf(side).filter(e=>e!==fromEnt&&!e.sentOff&&e.p.pos!=='GK');
   const pool=mates.length?mates:[fromEnt];
   recv=weightedPick(pool,e=>{
     let nd=1e9;entsOf(otherSide(side)).forEach(d=>{const dd=dist2(d,e);if(dd<nd)nd=dd});
     const fwd=att*(e.x-fromEnt.x);
     return Math.max(1,Math.sqrt(nd)*1.3+fwd*0.25+e.p.st.pas*0.22+(e.p.pos==='FW'?7:0)+(e.p.pos==='DF'?-4:0));
   });
 }
 M.stats[side==='me'?'passesMe':'passesOpp']++;
 M.poss=side;M.lastPasser=fromEnt;M.carrier=null;M.ballMode='pass';M.ballTargetEnt=recv;
 M.ballTarget=forcedPoint||{x:clamp(recv.x+att*2,3,97),y:recv.y};
}
function cross(c){
 const side=c.team,att=attDir(side),boxX=goalXAtt(side)-att*11;
 const mates=entsOf(side).filter(e=>e!==c&&!e.sentOff&&e.p.pos!=='GK');
 let best=null,bd=1e9;mates.forEach(e=>{const d=Math.abs(e.x-boxX)+Math.abs(e.y-50)*0.4;if(d<bd){bd=d;best=e}});
 if(!best)return;
 M.stats[side==='me'?'passesMe':'passesOpp']++;
 M.poss=side;M.lastPasser=c;M.carrier=null;M.ballMode='pass';M.ballTargetEnt=best;
 M.ballTarget={x:boxX,y:clamp(best.y,18,82)};
 M.pendingHeader={side,taker:c};
 addComm(`📨 سانتر ${c.p.name} به داخل محوطهٔ جریمه!`,'chance',M.minute);
}
function headerShot(recv,taker,side){
 const defs=entsOf(otherSide(side)).filter(e=>!e.sentOff);
 let near=null,nd=1e9;defs.forEach(e=>{const d=dist2(e,recv);if(d<nd){nd=d;near=e}});
 if(near&&nd<40&&Math.random()<0.45&&(near.p.st.phy+near.p.st.def)>(recv.p.st.phy+recv.p.st.sho)){
   addComm(`🛡️ مدافع حریف ضربهٔ سر ${recv.p.name} رو دفع کرد!`,'chance',M.minute);
   credit(near.p,0.4);M.ballMode='loose';M.poss=side;M.carrier=null;return;
 }
 shootNet(recv,taker,true,null);
}
function shootNet(shooter,assistEnt,isHeader,force){
 const side=shooter.team,att=attDir(side);
 M.stats[side==='me'?'shotsMe':'shotsOpp']++;
 const gkEnt=entsOf(otherSide(side)).find(e=>e.p.pos==='GK');
 const gx=goalXAtt(side);
 const d=Math.hypot(gx-shooter.x,50-shooter.y);
 let xg=clamp(0.52-d*0.0055+(shooter.p.st.sho-72)*0.005+(isHeader?-0.06:0),0.03,0.8);
 const diff=side==='me'?(M.myStr.effAtt-M.opStr.effDef):(M.opStr.effAtt-M.myStr.effDef);
 xg=clamp(xg*(1+diff*0.011),0.02,0.85);
 M.stats[side==='me'?'xgMe':'xgOpp']+=xg;
 let pGoal=xg;
 if(force&&force.pGoal!=null)pGoal=force.pGoal;
 const gkBonus=gkEnt?clamp((gkEnt.p.st.pac-72)*0.004,-0.06,0.10):0;
 const pSave=clamp((1-pGoal)*(0.34+gkBonus),0.05,0.6);
 const r=Math.random();
 let outcome;
 if(r<pGoal)outcome='goal';
 else if(r<pGoal+pSave)outcome='save';
 else if(r<pGoal+pSave+0.06)outcome='post';
 else{
   const defs=entsOf(otherSide(side)).filter(e=>!e.sentOff&&e.p.pos!=='GK');
   let nd=1e9;defs.forEach(e=>{const dd=dist2(e,shooter);if(dd<nd)nd=dd});
   outcome=(nd<120&&Math.random()<0.4)?'blocked':'miss';
 }
 const ty=outcome==='goal'?rnd(43,57):outcome==='save'?(gkEnt?clamp(gkEnt.y+rnd(-8,8),30,70):50):outcome==='post'?(Math.random()<0.5?41:59):(Math.random()<0.5?rnd(14,32):rnd(68,86));
 M.shotInfo={shooter,side,outcome,assistEnt:(assistEnt&&assistEnt!==shooter&&assistEnt.team===side)?assistEnt:(M.lastPasser&&M.lastPasser.team===side&&M.lastPasser!==shooter?M.lastPasser:null),target:{x:gx,y:ty},xg};
 M.carrier=null;M.ballMode='shot';M.phase='play';
 if(xg>0.32&&!force)addComm(`🎯 موقعیت عالی! ${shooter.p.name} شوت می‌زنه...`,'chance',M.minute);
}
function resolveShotOutcome(){
 const si=M.shotInfo;M.shotInfo=null;if(!si)return;
 const side=si.side,shooter=si.shooter.p,on=M.stats,att=attDir(side);
 M.lastEventMin=M.minute;
 if(si.outcome==='goal'){
   (side==='me'?on.onMe++:on.onOp++);
   shooter.goals++;
   const assistP=si.assistEnt?si.assistEnt.p:null;
   if(assistP)assistP.assists++;
   if(side==='me')M.myGoals++;else M.opGoals++;
   M.events.push({minute:M.minute,team:side==='me'?(M.homeIsMe?'home':'away'):(M.homeIsMe?'away':'home'),scorer:shooter.name,assist:assistP?assistP.name:null,side});
   credit(shooter,3);if(assistP)credit(assistP,2);
   M.mom=clamp(M.mom+(side==='me'?16:-16),-100,100);
   M.lastShooterEnt=si.shooter;
   M.phase='goal';M.phaseT=0;M.poss=otherSide(side);M.ballMode='dead';
   M.ball.x=goalXAtt(side)+att*1.2;M.ball.y=si.target.y;
   const teamName=side==='me'?myTeam().name:oppNameOf();
   addComm(pick(side==='me'?COMM.goalMine:COMM.goalOpp).replace('{s}',`<b>${teamName}</b> ـ ${shooter.name}`),'goal',M.minute);
   if(assistP)addComm(`🎯 پاس گل: ${assistP.name}`,'goal',M.minute);
   const gf=$('goalFlash');if(gf){gf.textContent=side==='me'?'⚽ گل!':'⚽ گل حریف';gf.classList.remove('hidden');gf.style.animation='none';void gf.offsetWidth;gf.style.animation='';setTimeout(()=>gf.classList.add('hidden'),1500)}
   if(side==='me'){confettiBurst(90);sndGoalSnd()}else sndBad();
   M.ents.me.concat(M.ents.opp).forEach(e=>e.el.classList.remove('celebrate'));
   if(si.shooter.el)si.shooter.el.classList.add('celebrate');
   M.clip=M.snaps.slice(-170);M.clipTail=55;M.clipLabel='🎬 بازپخش گل';
   updateScoreboard();
 }else if(si.outcome==='save'){
   (side==='me'?on.onMe++:on.onOp++);
   const gkEnt=entsOf(otherSide(side)).find(e=>e.p.pos==='GK');
   if(gkEnt){credit(gkEnt.p,1.5);on[otherSide(side)==='me'?'savesMe':'savesOpp']++}
   addComm(pick(COMM.save),'chance',M.minute);
   M.clip=M.snaps.slice(-140);M.clipTail=40;M.clipLabel='🎬 بازپخش مهار دروازه‌بان';
   sndBad();
   M.ballMode='loose';M.poss=side;M.carrier=null;M.phase='play';
   M.ball.x-=att*rnd(6,12);M.ball.y=clamp(M.ball.y+(Math.random()<0.5?-14:14),8,92);
   if(Math.random()<0.42)setTimeout(()=>{if(M&&!M.finished&&M.phase==='play')stageCorner(side)},600);
 }else if(si.outcome==='post'){
   (side==='me'?on.onMe++:on.onOp++);
   addComm(pick(COMM.post),'chance',M.minute);
   M.ballMode='loose';M.poss=side;M.carrier=null;M.phase='play';
   M.ball.x-=att*rnd(5,10);M.ball.y=clamp(M.ball.y+(Math.random()<0.5?-10:10),10,90);
   if(Math.random()<0.3)setTimeout(()=>{if(M&&!M.finished&&M.phase==='play')stageCorner(side)},600);
 }else if(si.outcome==='blocked'){
   addComm(`🛡️ مدافعان توپ ${shooter.name} رو بلاک کردن!`,'chance',M.minute);
   M.ballMode='loose';M.poss=otherSide(side);M.carrier=null;M.phase='play';
   M.ball.x-=att*rnd(4,9);
   if(Math.random()<0.4)setTimeout(()=>{if(M&&!M.finished&&M.phase==='play')stageCorner(side)},600);
 }else{
   addComm(pick(COMM.miss),'chance',M.minute);
   stageGoalKick(otherSide(side));
 }
}
function applyCard(p,want){
 p.yellows=p.yellows||0;p.reds=p.reds||0;
 M.matchCards[p.id]=(M.matchCards[p.id]||0)+1;
 const side=M.myXI.includes(p)?'me':(M.opXI.includes(p)?'opp':null);
 const teamName=side==='me'?myTeam().name:oppNameOf();
 let col;
 if(M.matchCards[p.id]>=2){p.reds++;p.suspended=true;col='red'}
 else if(want==='red'){p.reds++;p.suspended=true;col='red'}
 else{p.yellows++;col='yellow'}
 if(col==='red'){if(side==='me')M.stats.rMe++;else if(side==='opp')M.stats.rOp++}
 else{if(side==='me')M.stats.yMe++;else if(side==='opp')M.stats.yOp++}
 M.cardEvents.push({minute:M.minute,player:p.name,team:teamName,color:col});
 const e=findEnt(p.id);if(e&&col==='red'){e.sentOff=true;e.el.classList.add('sentOff')}
 return col;
}
function doFoul(fouler,victim){
 const fside=fouler.team;
 M.stats[fside==='me'?'foulsMe':'foulsOpp']++;
 M.lastEventMin=M.minute;
 addComm(`🟥 خطای ${fouler.p.name} روی ${victim.p.name}! داور بازی رو نگه داشت.`,'chance',M.minute);
 const cardRoll=Math.random(),myCards=M.matchCards[fouler.p.id]||0;
 let cardCol=null;
 if(myCards>=1&&cardRoll<0.55)cardCol='red';
 else if(cardRoll<0.24)cardCol='yellow';
 if(cardCol){
   const res=applyCard(fouler.p,cardCol==='red'?'red':null);
   if(res==='red')addComm(`🟥 کارت قرمز برای ${fouler.p.name}! تیمش ده نفره شد.`,'chance',M.minute);
   else addComm(`🟨 کارت زرد برای ${fouler.p.name}.`,'chance',M.minute);
   sndWhistle(1);
 }
 const att=attDir(victim.team);
 const prog=att>0?(victim.x-50)/50:(50-victim.x)/50;
 if(prog>0.45)stageFreeKick(victim.team,{x:victim.x,y:victim.y});
 else if(prog<-0.55)stagePenalty(victim.team);
 else gainPossession(victim,victim.team);
}
function engineDecision(){
 if(!M||M.phase!=='play'||M.ballMode!=='carrier'||!M.carrier||M.carrier.sentOff)return;
 const c=M.carrier,side=c.team,att=attDir(side),tac=side==='me'?M.tac:M.opTac;
 const defs=entsOf(otherSide(side)).filter(e=>!e.sentOff&&e.p.pos!=='GK');
 let near=null,nd=1e9;defs.forEach(e=>{const d=dist2(e,c);if(d<nd){nd=d;near=e}});
 const pressF=[0.55,1,1.5][tac.press];
 if(near&&nd<11){
   const pT=clamp(0.14+(((near.p.st.def+near.p.st.phy)/2)-c.p.st.dri)*0.005,0.03,0.45)*pressF;
   if(Math.random()<pT){
     if(Math.random()<0.13){doFoul(near,c);return}
     addComm(`⚔️ تکل تمیز ${near.p.name}! توپ از ${c.p.name} گرفته شد.`,'chance',M.minute);
     credit(near.p,0.6);gainPossession(near,near.team);return;
   }
 }
 const distGoal=att>0?100-c.x:c.x;
 const inShootZone=att>0?c.x>75:c.x<25;
 if(inShootZone){
   const pShoot=clamp(0.2+(c.p.st.sho-72)*0.004+(tac.tempo-1)*0.09+tac.mental*0.05,0.06,0.75);
   if(Math.random()<pShoot){shootNet(c,(M.lastPasser&&M.lastPasser.team===side)?M.lastPasser:null,false,null);return}
 }
 if((c.y<17||c.y>83)&&distGoal<40&&Math.random()<0.34){cross(c);return}
 if(Math.random()<0.52+(tac.tempo-1)*0.12)passBall(c);
}
function stageCorner(side){
 if(!M||M.finished)return;
 M.phase='corner';M.phaseT=0;M.ballMode='settle';M.carrier=null;M.pendingHeader=null;M.cornerSide=side;
 M.stats[side==='me'?'cornersMe':'cornersOpp']++;
 const gx=goalXAtt(side),cornerY=Math.random()<0.5?5:95;
 M.ballTarget={x:gx,y:cornerY};
 M.cornerTaker=bestOf(side,'pas',true);
 addComm(`🚩 کرنر برای ${side==='me'?myTeam().name:oppNameOf()}! بازیکنان داخل محوطهٔ جریمه آماده می‌شن...`,'chance',M.minute);
 sndClick();
}
function deliverCorner(){
 const side=M.cornerSide,gx=goalXAtt(side);
 const atk=entsOf(side).filter(e=>e.p.pos!=='GK'&&e!==M.cornerTaker&&!e.sentOff);
 let best=null,bd=1e9;atk.forEach(e=>{const d=Math.hypot(gx-e.x,50-e.y);if(d<bd){bd=d;best=e}});
 M.phase='play';
 if(!best){M.ballMode='loose';return}
 M.stats[side==='me'?'passesMe':'passesOpp']++;
 M.poss=side;M.lastPasser=M.cornerTaker;M.carrier=null;M.ballMode='pass';M.ballTargetEnt=best;
 M.ballTarget={x:best.x,y:best.y};
 M.pendingHeader={side,taker:M.cornerTaker};
}
function stageFreeKick(side,spot){
 if(!M||M.finished)return;
 M.phase='fk';M.phaseT=0;M.ballMode='settle';M.carrier=null;M.pendingHeader=null;
 M.fkSide=side;M.fkSpot={x:clamp(spot.x,6,94),y:clamp(spot.y,10,90)};
 M.ballTarget={x:M.fkSpot.x,y:M.fkSpot.y};
 M.fkTaker=bestOf(side,'sho',true)||bestOf(side,'pas',true);
 addComm(`🎯 ضربهٔ ایستگاهی برای ${side==='me'?myTeam().name:oppNameOf()}! دیوار دفاعی بسته شد...`,'chance',M.minute);
}
function deliverFK(){
 M.phase='play';
 if(M.fkTaker&&!M.fkTaker.sentOff)shootNet(M.fkTaker,null,false,null);
 else M.ballMode='loose';
}
function stagePenalty(side){
 if(!M||M.finished)return;
 M.phase='pen';M.phaseT=0;M.ballMode='dead';M.carrier=null;M.pendingHeader=null;M.penSide=side;
 M.ball.x=side==='me'?89:11;M.ball.y=50;
 let taker=null;
 if(side==='me'&&S.penTakerId)taker=entsOf('me').find(e=>e.p.id===S.penTakerId&&!e.sentOff);
 if(!taker)taker=bestOf(side,'sho',true);
 M.penTaker=taker;
 addComm(`🚨 پنالتی برای ${side==='me'?myTeam().name:oppNameOf()}! ${taker?taker.p.name:''} پشت توپ ایستاد...`,'chance',M.minute);
 sndWhistle(1);
}
function takePenalty(){
 const side=M.penSide,taker=M.penTaker;
 M.phase='play';
 if(taker&&!taker.sentOff){
   M.clip=M.snaps.slice(-120);M.clipTail=45;M.clipLabel='🎬 بازپخش پنالتی';
   shootNet(taker,null,false,{pGoal:clamp(0.72+(taker.p.st.sho-75)*0.004,0.55,0.88)});
 }else M.ballMode='loose';
}
function stageGoalKick(side){
 if(!M||M.finished)return;
 M.phase='goalkick';M.phaseT=0;M.gkSide=side;M.ballMode='settle';M.carrier=null;M.pendingHeader=null;
 const att=attDir(side);
 M.ballTarget={x:goalXOwn(side)+att*9,y:42};
 addComm(`🦵 ضربهٔ دروازه برای ${side==='me'?myTeam().name:oppNameOf()}.`,null,M.minute);
}
function distributeGK(){
 const side=M.gkSide,gk=entsOf(side).find(e=>e.p.pos==='GK');
 const mf=entsOf(side).filter(e=>e.p.pos==='MF'&&!e.sentOff);
 const target=mf[0]||null;
 M.phase='play';
 if(gk&&target){M.ball.x=gk.x;M.ball.y=gk.y;passBall(gk,target,{x:target.x,y:target.y})}
 else if(gk){gainPossession(gk,side)}
}
function onNewMinute(){
 if(!M||M.finished)return;
 const min=M.minute;
 const diff=M.opGoals-M.myGoals;
 if(min>72)M.opTac.mental=diff<0?2:diff>0?-1:M.opTac.mental;
 else if(min>45)M.opTac.mental=diff<0?1:diff>0?-1:0;
 if(Math.random()<0.015&&M.ents){
   const all=M.ents.me.concat(M.ents.opp).filter(e=>!e.sentOff&&e.p.pos!=='GK');
   const e=pick(all);
   if(e){
     const res=applyCard(e.p,Math.random()<0.08?'red':null);
     if(res==='red')addComm(`🟥 ${e.p.name} با کارت قرمز اخراج شد!`,'chance',min);
     else addComm(`🟨 کارت زرد برای ${e.p.name} (${e.team==='me'?myTeam().name:oppNameOf()}).`,null,min);
   }
 }
 if(Math.random()<0.007&&M.ents){
   const all=M.ents.me.concat(M.ents.opp).filter(e=>!e.sentOff);
   const e=pick(all);
   if(e){e.p.fitness=clamp((e.p.fitness||70)-18,5,100);M.injuries++;addComm(`🏥 مصدومیت ${e.p.name}! کادر پزشکی بالای سر بازیکن حاضر شد.`,'chance',min)}
 }
 if(min%6===0&&min-M.lastEventMin>=5){addComm(pick(COMM.buildup),null,min);M.lastEventMin=min}
 if(min===45&&M.phase==='play'){
   M.phase='halftime';M.phaseT=0;M.ballMode='dead';M.carrier=null;
   addComm('🔔 سوت پایان نیمهٔ اول! بازیکنان به رختکن می‌رن.',null,min);sndWhistle(2);
 }
 if(min===46)addComm('▶️ نیمهٔ دوم آغاز شد!',null,min);
 if(min===90)addComm(`⏱️ وقت اضافه اعلام شد: ${fa(M.added)} دقیقه!`,'chance',min);
 if(min>=M.matchEnd){M.clockSec=M.matchEnd*60;finishMatch()}
}
function renderEnts(){
 if(!M||!M.ents)return;
 const be=$('ball');
 if(be){
   be.style.left=M.ball.x+'%';be.style.top=M.ball.y+'%';
   const rolling=(M.ballMode==='carrier'||M.ballMode==='pass'||M.ballMode==='shot');
   be.classList.toggle('rolling',rolling);
 }
 M.ents.me.concat(M.ents.opp).forEach(e=>{e.el.style.left=e.x+'%';e.el.style.top=e.y+'%'});
}
function recordSnap(dtR){
 if(M.replaying)return;
 M.recT=(M.recT||0)+dtR;
 if(M.recT<0.06)return;M.recT=0;
 const snap={b:[M.ball.x,M.ball.y],me:M.ents.me.map(e=>[e.x,e.y]),op:M.ents.opp.map(e=>[e.x,e.y])};
 M.snaps.push(snap);
 if(M.snaps.length>1300)M.snaps.splice(0,M.snaps.length-1300);
 if(M.clipTail>0&&M.clip){M.clip.push(snap);M.clipTail--;if(M.clipTail<=0)showReplayBtn()}
}
function showReplayBtn(){
 const rb=$('replayBtn');if(!rb||!M)return;
 rb.textContent=M.clipLabel||'🎬 بازپخش صحنه';
 rb.classList.remove('hidden');
}
function playReplay(){
 if(!M||M.finished)return;
 if(M.replaying){exitReplay();return}
 if(!M.clip||M.clip.length<12)return;
 M.replaying=true;M.replayIdx=0;
 const f=$('stadiumFrame');if(f)f.classList.add('replaying');
 const rb=$('replayBtn');if(rb)rb.textContent='⏹ پایان بازپخش';
 sndClick();
}
function exitReplay(){
 if(!M)return;
 M.replaying=false;
 const f=$('stadiumFrame');if(f)f.classList.remove('replaying');
 const rb=$('replayBtn');if(rb)rb.textContent=M.clipLabel||'🎬 بازپخش صحنه';
 renderEnts();
}
function stepReplay(dtR){
 if(!M.clip){exitReplay();return}
 M.replayIdx+=dtR*17;
 const i=Math.floor(M.replayIdx);
 if(i>=M.clip.length){exitReplay();return}
 const s=M.clip[i],be=$('ball');
 if(be){be.style.left=s.b[0]+'%';be.style.top=s.b[1]+'%'}
 M.ents.me.forEach((e,j)=>{const p=s.me[j];if(p){e.el.style.left=p[0]+'%';e.el.style.top=p[1]+'%'}});
 M.ents.opp.forEach((e,j)=>{const p=s.op[j];if(p){e.el.style.left=p[0]+'%';e.el.style.top=p[1]+'%'}});
}
function engineLoop(ts){
 if(!M||M.finished){if(M)M.rafRunning=false;return}
 M.rafId=requestAnimationFrame(engineLoop);
 const now=ts||performance.now();M.nowMs=now;
 let dtR=Math.min(0.05,(now-(M.lastFrame||now))/1000);M.lastFrame=now;
 if(M.paused||M.skipMode)return;
 if(M.replaying){stepReplay(dtR);return}
 const sp=M.speed||1,dt=dtR*sp;
 M.clockSec+=dt*55;
 const nm=Math.floor(M.clockSec/60);
 if(nm>M.minute&&M.minute<M.matchEnd){M.minute=Math.min(nm,M.matchEnd);onNewMinute();if(M.finished)return}
 updateClockDisplay();
 if(M.phase==='play'&&M.poss==='me')M.stats.possSecMe+=dt*55;
 else if(M.phase==='play'&&M.poss==='opp')M.stats.possSecOpp+=dt*55;
 M.phaseT+=dt;
 if(M.phase==='play')computeTargets();else phaseTargets();
 M.ents.me.concat(M.ents.opp).forEach(e=>moveEnt(e,dt));
 if(M.ref){
   const rx=clamp(M.ball.x+(M.ball.y<50?-7:7),8,92),ry=clamp(M.ball.y+(M.ball.y<50?-9:9),10,90);
   M.ref.x+=(rx-M.ref.x)*Math.min(1,dt*1.6);M.ref.y+=(ry-M.ref.y)*Math.min(1,dt*1.6);
   M.ref.el.style.left=M.ref.x+'%';M.ref.el.style.top=M.ref.y+'%';
 }
 updateBall(dt);
 M.decT+=dt;
 if(M.decT>0.8){M.decT=0;engineDecision()}
 if(M.phase==='kickoff'&&M.phaseT>1.4){M.phase='play';M.ballMode='carrier'}
 else if(M.phase==='goal'&&M.phaseT>2.6){
   M.ents.me.concat(M.ents.opp).forEach(e=>e.el.classList.remove('celebrate'));
   resetKickoff(otherSide(M.poss));
 }else if(M.phase==='corner'&&M.phaseT>2.1)deliverCorner();
 else if(M.phase==='fk'&&M.phaseT>1.9)deliverFK();
 else if(M.phase==='pen'&&M.phaseT>1.7)takePenalty();
 else if(M.phase==='goalkick'&&M.phaseT>1.5)distributeGK();
 else if(M.phase==='halftime'&&M.phaseT>2.4){resetKickoff(M.homeIsMe?'opp':'me');sndWhistle(1)}
 renderEnts();
 recordSnap(dtR);
 M.uiTick=(M.uiTick||0)+1;
 if(M.uiTick>=12){M.uiTick=0;updateScoreboard()}
}
/* شبیه‌سازی سریع باقی مسابقه (از داخل بازی) */
function fastCard(){
 const xi=Math.random()<0.5?M.myXI:M.opXI;
 const pool=xi.filter(p=>p.pos!=='GK');
 const p=pick(pool);if(!p)return;
 applyCard(p,Math.random()<0.08?'red':null);
}
function fastChance(side){
 const res=processChance(side,M.fx,M.myStr,M.opStr,M.myXI,M.opXI,0);
 if(side==='me')M.stats.shotsMe++;else M.stats.shotsOpp++;
 const xg=clamp(0.18+Math.random()*0.3,0.04,0.75);
 if(side==='me')M.stats.xgMe+=xg;else M.stats.xgOpp+=xg;
 if(Math.random()<0.3)(side==='me'?M.stats.cornersMe++:M.stats.cornersOpp++);
 if(res.isGoal){
   if(side==='me'){M.myGoals++;M.stats.onMe++}else{M.opGoals++;M.stats.onOp++}
   M.events.push({minute:M.minute,team:side==='me'?(M.homeIsMe?'home':'away'):(M.homeIsMe?'away':'home'),scorer:res.scorer.name,assist:res.assist?res.assist.name:null,side});
   credit(res.scorer,3);if(res.assist)credit(res.assist,2);
 }else if(Math.random()<0.55){if(side==='me')M.stats.onMe++;else M.stats.onOp++}
}
function fastSimMinute(){
 if(!M)return;
 M.minute++;const min=M.minute;
 if(min%10===0)M.momentum=rnd(-2,2);
 let myAtt=M.myStr.effAtt+M.momentum,myDef=M.myStr.effDef-M.momentum,opAtt=M.opStr.effAtt-M.momentum,opDef=M.opStr.effDef+M.momentum;
 const tac=M.tac||{mental:0,tempo:1};
 myAtt+=tac.mental*2.4;myDef-=tac.mental*2.4;
 const homeBonusMine=M.homeIsMe?0.0035:-0.0015;
 let pMe=clamp(0.034+(myAtt-opDef)*0.0013+(myAtt-opAtt)*0.0004+homeBonusMine,0.015,0.065)*(1+(tac.tempo-1)*0.12+Math.max(0,tac.mental)*0.07);
 let pOp=clamp(0.034+(opAtt-myDef)*0.0013+(opAtt-myAtt)*0.0004-homeBonusMine,0.015,0.065)*(1+(tac.tempo-1)*0.08);
 const roll=Math.random();
 if(roll<pMe)fastChance('me');else if(roll<pMe+pOp)fastChance('opp');
 const pp=clamp(0.5+(M.myStr.effMid-M.opStr.effMid)*0.012,0.3,0.7);
 if(Math.random()<pp)M.stats.possSecMe+=60;else M.stats.possSecOpp+=60;
 if(Math.random()<0.32)(Math.random()<0.5?M.stats.foulsMe++:M.stats.foulsOpp++);
 if(Math.random()<0.07)(Math.random()<0.5?M.stats.cornersMe++:M.stats.cornersOpp++);
 const pA=rnd(5,11),pB=rnd(5,11);
 M.stats.passesMe+=pA;M.stats.passesOkMe+=Math.round(pA*rnd(0.72,0.9));
 M.stats.passesOpp+=pB;M.stats.passesOkOpp+=Math.round(pB*rnd(0.72,0.9));
 if(Math.random()<0.016)fastCard();
 if(Math.random()<0.006)M.injuries++;
}
"""
slice_replace('function setMentalUI(m){', '\nfunction updateScoreboard', ENGINE, 'mental/engine slice')

# ============ updateScoreboard v5 ============
NEW_SCORE = """function updateScoreboard(){
 if(!M)return;
 const h=M.homeIsMe?M.myGoals:M.opGoals,a=M.homeIsMe?M.opGoals:M.myGoals;
 $('sbScore').textContent=`${fa(h)} - ${fa(a)}`;
 const st=M.stats||{possSecMe:0,possSecOpp:0,shotsMe:0,shotsOpp:0,onMe:0,onOp:0,cornersMe:0,cornersOpp:0,foulsMe:0,foulsOpp:0,passesMe:0,passesOkMe:0,passesOpp:0,passesOkOpp:0,xgMe:0,xgOpp:0,yMe:0,yOp:0,rMe:0,rOp:0,savesMe:0,savesOpp:0};
 const tot=(st.possSecMe+st.possSecOpp)||1;const pm=Math.round(st.possSecMe/tot*100);
 const e=id=>document.getElementById(id);
 const set=(id,v)=>{const el=e(id);if(el)el.textContent=v};
 set('msPossMe',fa(pm)+'٪');set('msPossOpp',fa(100-pm)+'٪');
 if(e('msPossFill'))e('msPossFill').style.width=pm+'%';
 set('msShots',`${fa(st.shotsMe)} - ${fa(st.shotsOpp)}`);
 set('msOn',`${fa(st.onMe)} - ${fa(st.onOp)}`);
 set('msCorners',`${fa(st.cornersMe)} - ${fa(st.cornersOpp)}`);
 set('msFouls',`${fa(st.foulsMe)} - ${fa(st.foulsOpp)}`);
 const paMe=st.passesMe?Math.round(st.passesOkMe/st.passesMe*100):0,paOp=st.passesOpp?Math.round(st.passesOkOpp/st.passesOpp*100):0;
 set('msPass',`${fa(paMe)}٪ ـ ${fa(paOp)}٪`);
 set('msXg',`${fa(st.xgMe.toFixed(2))} - ${fa(st.xgOpp.toFixed(2))}`);
 set('msCards',`${fa(st.yMe)} - ${fa(st.yOp)}`);
 set('msSaves',`${fa(st.savesMe)} - ${fa(st.savesOpp)}`);
 const mf=e('momFill');
 if(mf){
   const mom=clamp(M.mom||0,-100,100);
   mf.style.width=(Math.abs(mom)/2)+'%';
   mf.style.marginLeft=mom>=0?'50%':(50-Math.abs(mom)/2)+'%';
   mf.style.background=mom>=0?'linear-gradient(90deg,#f5c542,#2ee57a)':'linear-gradient(90deg,#ff5a5a,#f5c542)';
 }
 const bs=e('bigScreen');
 if(bs&&bs.style.display!=='none')bs.textContent=`${fa(h)} - ${fa(a)}   ${fmtClock()}`;
}
"""
slice_replace('function updateScoreboard(){', '\nfunction skipMatch', NEW_SCORE, 'scoreboard v5')

# ============ skipMatch v5 ============
slice_replace('function skipMatch(){', '\nfunction fmtMin', """function skipMatch(){
 if(!M||M.finished)return;
 M.skipMode=true;M.replaying=false;
 clearInterval(M.timer);clearInterval(M.uiTimer);
 const pm=$('preMatch');if(pm)pm.classList.add('hidden');
 $('matchOverlay').classList.remove('hidden');
 while(M.minute<M.matchEnd)fastSimMinute();
 M.clockSec=M.matchEnd*60;
 finishMatch();
}
""", 'skip v5')

# fmtMin persian
rep("function fmtMin(min){return min>90?('90+'+(min-90)):min}",
    "function fmtMin(min){return min>90?('۹۰+'+fa(min-90)):fa(min)}", 'fmtMin fa')

# ============ full-time stats v5 ============
NEW_FT = """function showFullTimeStats(fx,gate,wages,myRes,fansBefore){
 const box=$('fullTimeBox');if(!box||!M)return;
 const h=teamById(fx.home),a=teamById(fx.away);
 const oppId=fx.home===S.myTeamId?fx.away:fx.home;const opp=teamById(oppId);
 const st=M.stats;const tot=(st.possSecMe+st.possSecOpp)||1;const pm=Math.round(st.possSecMe/tot*100);
 const ratingOf=p=>(M.matchPts[p.id]||0)+(p.rating-70)*0.08;
 const allXI=[...M.myXI,...M.opXI];
 const motm=allXI.map(p=>({p,score:ratingOf(p)+(M.matchPts[p.id]||0)})).sort((x,y)=>y.score-x.score)[0];
 const evList=M.events.length?M.events.map(ev=>`<div style="display:flex;justify-content:space-between;gap:10px;padding:6px 2px;border-bottom:1px solid rgba(255,255,255,.06)"><span>⚽ <b>${ev.scorer}</b> <span class="muted">(${ev.side==='me'?myTeam().name:opp.name})</span>${ev.assist?` ـ پاس گل: ${ev.assist}`:''}</span><span class="gold" dir="ltr">${fmtMin(ev.minute)}'</span></div>`).join(''):'<p class="muted" style="padding:8px 2px">در این بازی گلی رد و بدل نشد.</p>';
 const cardList=(M.cardEvents&&M.cardEvents.length)?M.cardEvents.map(c=>`<div style="padding:5px 2px;border-bottom:1px solid rgba(255,255,255,.06)">${c.color==='red'?'🟥':'🟨'} <b>${c.player}</b> <span class="muted">(${c.team})</span> ـ دقیقهٔ ${fmtMin(c.minute)}</div>`).join(''):'<p class="muted" style="padding:6px 2px">کارتی داده نشد.</p>';
 const subList=(M.subsLog&&M.subsLog.length)?M.subsLog.map(s=>`<div style="padding:5px 2px;border-bottom:1px solid rgba(255,255,255,.06)">🔄 دقیقهٔ ${fmtMin(s.minute)}: <b>${s.inn}</b> به جای ${s.out}</div>`).join(''):'<p class="muted" style="padding:6px 2px">تعویضی انجام نشد.</p>';
 const rateList=xi=>xi.map(p=>`<div style="display:flex;justify-content:space-between;padding:3px 2px"><span>${p.name}</span><b class="gold">${fa(Math.max(4,Math.min(10,Math.round((6.2+ratingOf(p))*2)/2)))}</b></div>`).join('');
 const net=gate-wages;
 const fansDelta=Math.round((S.fans||55)-(fansBefore||55));
 const paMe=st.passesMe?Math.round(st.passesOkMe/st.passesMe*100):0,paOp=st.passesOpp?Math.round(st.passesOkOpp/st.passesOpp*100):0;
 const resTxt=myRes==='win'?'🏆 برد':myRes==='loss'?'😔 باخت':'🤝 مساوی';
 box.innerHTML=`
  <h3 style="margin-bottom:6px">📊 گزارش کامل مسابقه ـ ${resTxt}</h3>
  <p class="muted" style="font-size:13px;line-height:1.9;margin-bottom:12px">${h.name} <b style="color:#fff">${fa(fx.hg)} ـ ${fa(fx.ag)}</b> ${a.name} | ${motm?`⭐ بهترین بازیکن زمین: <b class="gold">${motm.p.name}</b> (${M.myXI.includes(motm.p)?myTeam().name:opp.name})`:''}</p>
  <div class="ftGrid">
    <div class="ftStat"><span class="muted" style="font-size:12px;display:block">🎛️ مالکیت توپ (تو ـ حریف)</span><span class="v">${fa(pm)}٪ ـ ${fa(100-pm)}٪</span></div>
    <div class="ftStat"><span class="muted" style="font-size:12px;display:block">🎯 شوت‌ها (تو ـ حریف)</span><span class="v">${fa(st.shotsMe)} ـ ${fa(st.shotsOpp)}</span><div class="muted" style="font-size:12px;margin-top:3px">در چارچوب: ${fa(st.onMe)} ـ ${fa(st.onOp)}</div></div>
    <div class="ftStat"><span class="muted" style="font-size:12px;display:block">🚩 کرنرها (تو ـ حریف)</span><span class="v">${fa(st.cornersMe)} ـ ${fa(st.cornersOpp)}</span></div>
    <div class="ftStat"><span class="muted" style="font-size:12px;display:block">🟥 خطاها (تو ـ حریف)</span><span class="v">${fa(st.foulsMe)} ـ ${fa(st.foulsOpp)}</span><div class="muted" style="font-size:12px;margin-top:3px">🟨 ${fa(st.yMe)} ـ ${fa(st.yOp)} | 🟥 ${fa(st.rMe)} ـ ${fa(st.rOp)}</div></div>
    <div class="ftStat"><span class="muted" style="font-size:12px;display:block">🎯 دقت پاس (تو ـ حریف)</span><span class="v">${fa(paMe)}٪ ـ ${fa(paOp)}٪</span><div class="muted" style="font-size:12px;margin-top:3px">پاس موفق: ${fa(st.passesOkMe)} ـ ${fa(st.passesOkOpp)}</div></div>
    <div class="ftStat"><span class="muted" style="font-size:12px;display:block">📈 امید گلزنی (تو ـ حریف)</span><span class="v">${fa(st.xgMe.toFixed(2))} ـ ${fa(st.xgOpp.toFixed(2))}</span><div class="muted" style="font-size:12px;margin-top:3px">سیو دروازه‌بان‌ها: ${fa(st.savesMe)} ـ ${fa(st.savesOpp)}</div></div>
    <div class="ftStat"><span class="muted" style="font-size:12px;display:block">💰 پاداش بازی (درآمد ـ حقوق)</span><span class="v" style="color:${net>=0?'#7dffb0':'#ff9a9a'}">${net>=0?'+':''}${fa(net)} میلیارد</span><div class="muted" style="font-size:12px;margin-top:3px">درآمد بازی: ${fa(gate)} | حقوق هفتگی: ${fa(wages)}</div></div>
    <div class="ftStat"><span class="muted" style="font-size:12px;display:block">📣 محبوبیت هواداران</span><span class="v">${fansDelta>0?'+':''}${fa(fansDelta)}</span><div class="muted" style="font-size:12px;margin-top:3px">عدد فعلی: ${fa(Math.round(S.fans||55))} از ۱۰۰ | 🏥 مصدومیت: ${fa(M.injuries||0)}</div></div>
  </div>
  <h4 style="margin:16px 0 8px">⚽ گل‌ها و پاس‌گل‌ها</h4>
  ${evList}
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:6px">
    <div><h4 style="margin-bottom:6px">🟨🟥 کارت‌های بازی</h4>${cardList}</div>
    <div><h4 style="margin-bottom:6px">🔄 تعویض‌ها</h4>${subList}</div>
  </div>
  <h4 style="margin:16px 0 8px">⭐ امتیاز بازیکنان این بازی</h4>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">
    <div style="background:rgba(0,0,0,.25);border:1px solid var(--line);border-radius:13px;padding:11px 13px"><b style="font-size:13px">${myTeam().name}</b>${rateList(M.myXI)}</div>
    <div style="background:rgba(0,0,0,.25);border:1px solid var(--line);border-radius:13px;padding:11px 13px"><b style="font-size:13px">${opp.name}</b>${rateList(M.opXI)}</div>
  </div>
  <p class="muted" style="font-size:12.5px;margin-top:12px">سیستم نهایی تیم تو: ${fa(S.tactic)} | گزارش این بازی در بخش «برنامه مسابقات» ذخیره شد.</p>`;
 box.classList.remove('hidden');
 setTimeout(()=>{try{box.scrollIntoView({behavior:'smooth',block:'center'})}catch(e){}},250);
}
"""
slice_replace('function showFullTimeStats(fx,gate,wages,myRes,fansBefore){', '\nfunction generateRoundNews', NEW_FT, 'fulltime v5')

# finishMatch patches
rep('M.finished=true;clearInterval(M.timer);clearInterval(M.uiTimer);',
    'M.finished=true;clearInterval(M.timer);clearInterval(M.uiTimer);cancelAnimationFrame(M.rafId);M.rafRunning=false;', 'finish raf cancel')
rep(' showFullTimeStats(fx,gate,wages,myRes,fansBefore);\n save();',
    """ showFullTimeStats(fx,gate,wages,myRes,fansBefore);
 if(S.reports){const _pm2=Math.round(M.stats.possSecMe/((M.stats.possSecMe+M.stats.possSecOpp)||1)*100);S.reports.unshift({week:S.week,opp:oppName,score:`${fa(fx.hg)} - ${fa(fx.ag)}`,res:myRes,poss:_pm2,shots:`${fa(M.stats.shotsMe)} - ${fa(M.stats.shotsOpp)}`,xg:`${fa(M.stats.xgMe.toFixed(2))} - ${fa(M.stats.xgOpp.toFixed(2))}`});if(S.reports.length>25)S.reports.length=25}
 save();""", 'reports save')

# fixtures reports list
rep(" $('fixturesWrap').innerHTML=html;\n}",
    """ if(S.reports&&S.reports.length){
   html+=`<div class="card" style="margin-top:16px"><h3>🗂️ گزارش‌های اخیر مسابقات من</h3>${S.reports.slice(0,8).map(r=>`<div class="newsItem">📅 هفتهٔ ${fa(r.week)} ـ ${r.opp}: <b>${r.score}</b> (${r.res==='win'?'برد':r.res==='loss'?'باخت':'مساوی'}) ـ مالکیت ${fa(r.poss)}٪ ـ شوت ${r.shots} ـ امید گلزنی ${r.xg}</div>`).join('')}</div>`;
 }
 $('fixturesWrap').innerHTML=html;
}""", 'fixtures reports')

open(HTML, 'w', encoding='utf-8').write(html)
print(f'done {orig//1024}KB -> {len(html)//1024}KB')
