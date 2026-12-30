#!/usr/bin/env python3
"""V6 part2: sprites, trails, roles, seeding, highlights, contracts/staff/pool/career, Toman money."""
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

def slice_replace(start_marker, end_marker, new_text, label):
    global html
    s = html.index(start_marker)
    e = html.index(end_marker, s)
    html = html[:s] + new_text + html[e:]
    print(f'slice: {label}')

# ---------- save key / money ----------
rep("const SAVE_KEY='fm_iran_2026_v5';", "const SAVE_KEY='fm_iran_2026_v6';", 'save key v6')
rep("let d=localStorage.getItem(SAVE_KEY)||localStorage.getItem('fm_iran_2026_v3');",
    "let d=localStorage.getItem(SAVE_KEY)||localStorage.getItem('fm_iran_2026_v5')||localStorage.getItem('fm_iran_2026_v3');", 'loadSave chain')
rep("const fa=n=>Number(n).toLocaleString('fa-IR');",
    "const fa=n=>Number(n).toLocaleString('fa-IR');\nconst fmtB=b=>fa(Math.round((+b||0)*1000000000))+' تومان';", 'fmtB')
rep("$('sideBudgetVal').textContent=fa(S.budget)+' میلیارد';", "$('sideBudgetVal').textContent=fmtB(S.budget);", 'side budget')
rep("<div><span>💰 بودجه</span><b class=\"gold\">${fa(S.budget)} میلیارد تومان</b></div>",
    "<div><span>💰 بودجه</span><b class=\"gold\">${fmtB(S.budget)}</b></div>", 'finance budget')
rep("<div><span>💎 ارزش تیم</span><b>${fa(squadValue)} میلیارد تومان</b></div>",
    "<div><span>💎 ارزش تیم</span><b>${fmtB(squadValue)}</b></div>", 'finance value')
rep("$('shopBudget').textContent=fa(S.budget)+' میلیارد تومان';", "$('shopBudget').textContent=fmtB(S.budget);", 'shop budget')
repall("💰 ${fa(it.price)} میلیارد", "💰 ${fmtB(it.price)}", 'shop prices')
rep("ارتقا ـ ${fa(cost)} میلیارد", "ارتقا ـ ${fmtB(cost)}", 'facility cost')
rep("${net>=0?'+':''}${fa(net)} میلیارد", "${net>=0?'+':''}${fmtB(net)}", 'ft net')
rep("درآمد بازی: ${fa(gate)} | حقوق هفتگی: ${fa(wages)}", "درآمد بازی: ${fmtB(gate)} | حقوق هفتگی: ${fmtB(wages)}", 'ft gate/wages')
rep("درآمد بازی: ${fa(gate)} ـ حقوق هفتگی تیم: ${fa(wages)} میلیارد تومان", "درآمد بازی: ${fmtB(gate)} ـ حقوق هفتگی تیم: ${fmtB(wages)}", 'news gate/wages')
rep("$('marketBudget').textContent=fa(S.budget)+' میلیارد تومان';", "$('marketBudget').textContent=fmtB(S.budget);", 'market budget')
rep("جایزهٔ پایان فصل: <b class=\"gold\">${fa(prize)} میلیارد تومان</b>", "جایزهٔ پایان فصل: <b class=\"gold\">${fmtB(prize)}</b>", 'season prize')

# ---------- pool / generic squads / roles (insert before ensureDefaults) ----------
POOL_JS = """const POOL_DEFS=[
 {name:'سایپا تهران',short:'SAY',color:'#f76707',color2:'#ffffff',rating:70,city:'تهران',stadium:'شهید دستگردی',capacity:8250},
 {name:'مس رفسنجان',short:'RAF',color:'#e03131',color2:'#ffffff',rating:71,city:'رفسنجان',stadium:'شهدای مس',capacity:10000},
 {name:'هوادار تهران',short:'HVD',color:'#7048e8',color2:'#ffffff',rating:69,city:'تهران',stadium:'شهریار',capacity:6000},
 {name:'پاس همدان',short:'PAS',color:'#1971c2',color2:'#ffffff',rating:68,city:'همدان',stadium:'حاجی‌بابایی',capacity:15000},
 {name:'شهرداری تبریز',short:'TAB',color:'#f5c542',color2:'#111111',rating:67,city:'تبریز',stadium:'باغشمال',capacity:25000},
 {name:'داماش گیلان',short:'DAM',color:'#0ca678',color2:'#ffffff',rating:66,city:'رشت',stadium:'سردار جنگل',capacity:11000}
];
function defaultRole(p){
 if(p.pos==='GK')return 'دروازه‌بان';
 if(p.pos==='DF')return Math.random()<0.35?'پیش‌تاخته':'مدافع میانی';
 if(p.pos==='MF')return Math.random()<0.4?'بازیساز':(Math.random()<0.5?'هافبک میانی':'هافبک کناری');
 return Math.random()<0.3?'وینگر چپ':(Math.random()<0.4?'مهاجم هدف':'مهاجم دوم');
}
function roleOptions(pos){
 if(pos==='GK')return ['دروازه‌بان'];
 if(pos==='DF')return ['مدافع میانی','پیش‌تاخته','کناری'];
 if(pos==='MF')return ['هافبک میانی','بازیساز','هافبک کناری'];
 return ['مهاجم هدف','مهاجم دوم','وینگر چپ','وینگر راست'];
}
function buildGenericSquad(teamId,base){
 const counts=[['GK',2],['DF',8],['MF',9],['FW',7]];
 const out=[];let seq=0;
 counts.forEach(([pos,n])=>{
   for(let i=0;i<n;i++){
     const age=rnd(18,34);
     const rating=clamp(Math.round(base+rnd(-7,7)),58,92);
     const p=makePlayer(teamId,5000+seq*13+rnd(0,9),pos,rating,age,Math.random,null);
     p.num=seq+1;p.contract=3;p.role=defaultRole(p);p.clean=0;p.wageMul=1;
     out.push(p);seq++;
   }
 });
 return out;
}
function ensurePool(){
 if(S.pool&&S.pool.length>=3)return;
 S.pool=POOL_DEFS.map((d,i)=>({...d,id:100+i,logo:null,coach:'—',realRank:null,realPts:0,played:0,won:0,drawn:0,lost:0,gf:0,ga:0,pts:0,players:buildGenericSquad(100+i,d.rating)}));
}
function doPromotionSwap(){
 ensurePool();
 const tbl=sortedTable();
 const rel=tbl.filter(t=>t.id!==S.myTeamId).slice(-3);
 S.pool.forEach(t=>{t.pts=0;t.gf=0;t.ga=0;t.played=0});
 for(let i=0;i<S.pool.length;i++)for(let j=i+1;j<S.pool.length;j++){
   const a=S.pool[i],b=S.pool[j];
   const r1=poisson(clamp(1.2+(a.rating-b.rating)*0.05,.3,3)),r2=poisson(clamp(1.1+(b.rating-a.rating)*0.05,.3,3));
   a.gf+=r1;a.ga+=r2;b.gf+=r2;b.ga+=r1;a.played++;b.played++;
   if(r1>r2)a.pts+=3;else if(r2>r1)b.pts+=3;else{a.pts++;b.pts++}
 }
 const prom=[...S.pool].sort((a,b)=>b.pts-a.pts||((b.gf-b.ga)-(a.gf-a.ga))).slice(0,3);
 rel.forEach((t,idx)=>{
   const slot=t.id,p=prom[idx];
   S.pool=S.pool.filter(x=>x!==p);
   p.id=slot;p.played=0;p.won=0;p.drawn=0;p.lost=0;p.gf=0;p.ga=0;p.pts=0;
   S.teams[slot]=p;
   const down={...t,id:200+idx*7+Math.floor(Math.random()*50)};
   S.pool.push(down);
   addNews(`⬇️ سقوط به دستهٔ دوم: ${t.name} از لیگ برتر کنار رفت.`);
   addNews(`⬆️ صعود به لیگ برتر: ${p.name} به لیگ برتر رسید!`);
 });
}
"""
rep('function ensureDefaults(){', POOL_JS + '\nfunction ensureDefaults(){', 'pool/generic/role helpers')

# ensureDefaults additions
rep(" if(!S.cup)S.cup={stage:0,out:false};",
    """ if(!S.cup)S.cup={stage:0,out:false};
 S.staff=Object.assign({train:0,fit:0,gk:0,analyst:0},S.staff||{});
 if(!S.cupHistory)S.cupHistory=[];
 if(S.youthWeek==null)S.youthWeek=0;
 if(S.cornerTakerId===undefined)S.cornerTakerId=null;
 if(S.lastXI===undefined)S.lastXI=null;
 if(S.leagueTitles==null)S.leagueTitles=0;
 if(S.cupTitles==null)S.cupTitles=0;
 if(S.bestStreak==null)S.bestStreak=0;
 if(S.titleSeasons==null)S.titleSeasons=[];
 S.stadiumCustom=Object.assign({pitchCond:'ok',crowd:'crowdHigh',netStyle:'netFine'},S.stadiumCustom||{});
 if(S.teams)S.teams.forEach(t=>t.players.forEach(p=>{
   if(p.contract==null)p.contract=3;
   if(p.wageMul==null)p.wageMul=1;
   if(p.clean==null)p.clean=0;
   if(!p.role)p.role=defaultRole(p);
 }));
 ensurePool();""", 'ensure v6 fields')
rep("customCoords:{}, captainId:null, reports:[], cup:{stage:0,out:false}",
    "customCoords:{}, captainId:null, reports:[], cup:{stage:0,out:false}, staff:{train:0,fit:0,gk:0,analyst:0}, cupHistory:[], youthWeek:0, cornerTakerId:null, lastXI:null, leagueTitles:0, cupTitles:0, bestStreak:0, titleSeasons:[]", 'newgame v6 fields')

# ---------- custom club ----------
slice_replace('function startNewGame(){', '\nfunction continueGame', """function toggleCustomClub(){
 const on=$('ccToggle')&&$('ccToggle').checked;
 const f=$('customClubFields');if(f)f.classList.toggle('hidden',!on);
 if(on){$('startBtn').disabled=false;$('startHint').textContent='🏗️ باشگاه تو ساخته می‌شود — روی «شروع دوران مربیگری» بزن'}
}
function startNewGame(){
 const customOn=$('ccToggle')&&$('ccToggle').checked;
 if(selectedTeamIdx===null&&!customOn){toast('⚠️ اول یک تیم انتخاب کن یا ساخت باشگاه از صفر را فعال کن');return}
 const slot=selectedTeamIdx===null?0:selectedTeamIdx;
 const mgr=$('managerName').value.trim()||'مدیر باشگاه';
 S=newGameState(slot,mgr);
 if(customOn){
   const name=($('ccName').value||'').trim()||'باشگاه من';
   const tm=S.teams[slot];
   const strengthBase={weak:68,mid:76,strong:83}[($('ccStrength')||{}).value||'mid']||76;
   tm.name=name;tm.city=($('ccCity').value||'').trim()||'تهران';tm.stadium=($('ccStadium').value||'').trim()||('ورزشگاه '+name);tm.capacity=15000;
   tm.color=$('ccColor').value||'#2277cc';tm.color2=$('ccColor2').value||'#ffffff';tm.logo=null;tm.short=name.slice(0,3);tm.coach='—';tm.rating=strengthBase;tm.realRank=null;tm.realPts=0;
   tm.players=buildGenericSquad(slot,strengthBase);
   S.news.unshift({txt:`🏗️ باشگاه جدید «${name}» تأسیس شد و دوران مربیگری در آن شروع شد!`,week:1});
 }
 save();showGame();
 toast(`🎉 به ${TEAMS_DATA[slot].name} خوش اومدی، ${mgr}!`);
}
""", 'startNewGame custom')

# ---------- staff / youth / contracts / career (insert before renderShop) ----------
SYSTEMS_JS = """/* ---------------- STAFF / YOUTH / CONTRACTS / CAREER ---------------- */
const STAFF_DEFS=[
 {id:'train',icon:'🏋️',name:'مربی تمرینات',desc:'از سطح ۳: اثر تمرین‌ها قوی‌تر می‌شود'},
 {id:'fit',icon:'🏃',name:'بدنساز و ریکاوری',desc:'هر سطح: ریکاوری بعد از بازی و تمرین +۴ آمادگی'},
 {id:'gk',icon:'🧤',name:'مربی دروازه‌بان‌ها',desc:'هر سطح: واکنش و شیرجهٔ گلرهای تیم +۱ (دائمی)'},
 {id:'analyst',icon:'📊',name:'آنالیزور حریف',desc:'هر سطح: تیم مقابل حریف کمی قوی‌تر بازی می‌کند'}
];
function staffSalary(){return Object.values(S.staff||{}).reduce((s,l)=>s+(+(l||0)),0)}
function renderStaff(){
 const el=$('staffList');if(!el||!S)return;
 el.innerHTML=STAFF_DEFS.map(d=>{
   const lv=(S.staff&&S.staff[d.id])||0;const maxed=lv>=5;const cost=(lv+1)*6;const cant=S.budget<cost;
   return `<div class="facRow"><span style="font-size:28px">${d.icon}</span><div style="flex:1;min-width:0"><b>${d.name}</b> <span class="gold">سطح ${fa(lv)}</span><div class="muted" style="font-size:12.5px">${d.desc}</div><div class="facPips">${'●'.repeat(lv)}<span style="opacity:.3">${'●'.repeat(5-lv)}</span></div></div>${maxed?'<span class="gold" style="font-weight:bold">MAX ✓</span>':`<button class="btn ${cant?'btnGhost':''}" ${cant?'disabled':''} onclick="hireStaff('${d.id}')" style="padding:9px 15px;flex-shrink:0">جذب/ارتقا ـ ${fmtB(cost)}</button>`}</div>`;
 }).join('')+`<p class="muted" style="font-size:12.5px;margin-top:8px">💰 حقوق هفتگی کل کادر فنی: <b class="gold">${fmtB(staffSalary())}</b></p>`;
}
function hireStaff(id){
 const d=STAFF_DEFS.find(x=>x.id===id);if(!d)return;
 const lv=(S.staff&&S.staff[id])||0;if(lv>=5)return;
 const cost=(lv+1)*6;
 if(S.budget<cost){toast('💰 بودجه کافی نیست!');return}
 S.budget-=cost;S.staff[id]=lv+1;
 if(id==='gk')myTeam().players.filter(p=>p.pos==='GK').forEach(p=>{p.st.pac=clamp(p.st.pac+1,0,97);p.st.sho=clamp(p.st.sho+1,0,97)});
 addNews(`🧑‍🏫 ${d.name} به سطح ${fa(lv+1)} رسید.`);
 renderAll();toast(`${d.icon} ${d.name} سطح ${fa(lv+1)} شد!`);sndCoin();
}
function renderYouthArea(){
 const el=$('youthArea');if(!el||!S)return;
 const lv=(S.facilities&&S.facilities.academy)||1;
 const cost=4+lv*2;const used=S.youthWeek===S.week;const cant=S.budget<cost;
 el.innerHTML=`<p class="muted" style="font-size:13px;line-height:1.9">سطح آکادمی: <b class="gold">${fa(lv)}</b> ـ هر هفته می‌توانی یک جوان مستعد (۱۶ تا ۲۰ سال) با پتانسیل بالا جذب کنی. هرچه سطح آکادمی بالاتر، بازیکن بهتر.</p>
 <button class="btn btnGreen" ${used||cant?'disabled':''} onclick="signYouth()" style="width:100%;margin-top:10px">${used?'🎓 سهمیهٔ این هفته استفاده شده است':'🎓 جذب جوان مستعد ـ '+fmtB(cost)}</button>`;
}
function signYouth(){
 if(S.youthWeek===S.week){toast('🎓 این هفته قبلاً جوان جذب کردی!');return}
 const lv=(S.facilities&&S.facilities.academy)||1;const cost=4+lv*2;
 if(S.budget<cost){toast('💰 بودجه کافی نیست!');return}
 if(myTeam().players.length>=40){toast('⚠️ تیم پر است!');return}
 S.budget-=cost;S.youthWeek=S.week;
 const p=makeYouthPlayer(S.myTeamId);
 p.rating=clamp(p.rating+lv-1,62,88);
 p.pot=clamp(p.pot+lv,0,97);
 p.value=playerValue(p.rating,p.age,p.pos);
 p.contract=4;p.role=defaultRole(p);
 myTeam().players.push(p);
 addNews(`🎓 جوان مستعد ${p.name} (${fa(p.age)} ساله، ${POS_FA[p.pos]}) از آکادمی به تیم اضافه شد!`);
 renderAll();openPlayer(S.myTeamId,p.id,true);confettiBurst(50);
}
function playerWage(p){return Math.max(0.05,Math.round((p.rating||70)*0.045*(p.wageMul||1)*100)/100)}
function renewContract(pid){
 const p=myTeam().players.find(x=>x.id===pid);if(!p)return;
 const cost=Math.max(1,Math.round(p.value*0.15));
 if(S.budget<cost){toast('💰 بودجه کافی نیست!');return}
 S.budget-=cost;p.contract=Math.max(p.contract||0,3);p.morale=clamp(p.morale+3,0,100);
 addNews(`📄 قرارداد ${p.name} برای ${fa(p.contract)} فصل تمدید شد.`);
 renderAll();openPlayer(S.myTeamId,pid);toast('📄 قرارداد تمدید شد!');sndCoin();
}
function raiseWage(pid){
 const p=myTeam().players.find(x=>x.id===pid);if(!p)return;
 if(S.budget<2){toast('💰 بودجه کافی نیست!');return}
 S.budget-=2;p.wageMul=(p.wageMul||1)+0.2;p.morale=clamp(p.morale+5,0,100);
 addNews(`💰 دستمزد ${p.name} افزایش یافت؛ روحیه‌اش بالا رفت.`);
 renderAll();openPlayer(S.myTeamId,pid);toast('💰 دستمزد بازیکن زیاد شد!');sndCoin();
}
function setRole(pid,r){
 const p=myTeam().players.find(x=>x.id===pid);if(!p)return;
 p.role=r;sndClick();toast(`🎭 نقش ${p.name} شد: ${r}`);openPlayer(S.myTeamId,pid);
}
function allAssists(){const arr=[];S.teams.forEach(t=>t.players.forEach(p=>{if((p.assists||0)>0)arr.push({p,t})}));return arr.sort((a,b)=>b.p.assists-a.p.assists)}
function allKeepers(){const arr=[];S.teams.forEach(t=>t.players.forEach(p=>{if(p.pos==='GK'&&(p.clean||0)>0)arr.push({p,t})}));return arr.sort((a,b)=>(b.p.clean||0)-(a.p.clean||0))}
function careerStats(){
 let w=0,d=0,l=0,gf=0,ga=0;
 S.fixtures.filter(f=>f.played&&(f.home===S.myTeamId||f.away===S.myTeamId)).forEach(f=>{
   const mh=f.home===S.myTeamId,a=mh?f.hg:f.ag,b=mh?f.ag:f.hg;gf+=a;ga+=b;
   if(a>b)w++;else if(a<b)l++;else d++;
 });
 return {w,d,l,gf,ga,played:w+d+l};
}
function renderCareer(){
 if(!S)return;
 const el=$('careerInfo');if(!el)return;
 const cs=careerStats(),me=myTeam();
 el.innerHTML=`<div class="infoGrid">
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
 </div>`;
 const sc0=allScorers()[0];
 const ach=[
  {icon:'🎉',name:'اولین پیروزی',desc:'اولین بازی لیگ را ببر',done:cs.w>=1},
  {icon:'🔥',name:'آتشین',desc:'۳ برد پیاپی داشته باش',done:(S.bestStreak||0)>=3},
  {icon:'👑',name:'قهرمان لیگ',desc:'لیگ برتر ایران را فتح کن',done:(S.leagueTitles||0)>=1},
  {icon:'🏆',name:'قهرمان جام',desc:'جام حذفی را ببر',done:(S.cupTitles||0)>=1},
  {icon:'🎯',name:'آقای گل‌ساز',desc:'بازیکنی از تیمت آقای گل لیگ شود',done:!!(sc0&&sc0.t.id===S.myTeamId)},
  {icon:'⚽',name:'خط حملهٔ آتشین',desc:'در یک فصل ۵۰ گل بزنی',done:me.gf>=50},
  {icon:'🧤',name:'دیوار دفاعی',desc:'دروازه‌بان تیمت ۵ کلین‌شیت داشته باشد',done:myTeam().players.some(p=>p.pos==='GK'&&(p.clean||0)>=5)},
  {icon:'💰',name:'مدیر ثروتمند',desc:'بودجهٔ باشگاه به ۱۵۰ میلیارد برسد',done:S.budget>=150},
  {icon:'⭐',name:'ستاره‌ساز',desc:'بازیکنی با پتانسیل ۹۰+ داشته باشی',done:myTeam().players.some(p=>(p.pot||0)>=90)}
 ];
 $('achieveList').innerHTML='<div class="shopGrid" style="margin-top:4px">'+ach.map(a=>`<div class="shopCard ${a.done?'achDone':'achLocked'}"><div class="shopIcon">${a.done?'✅':'🔒'} ${a.icon}</div><div class="shopName">${a.name}</div><div class="shopDesc">${a.desc}</div></div>`).join('')+'</div>';
 const hist=[];
 (S.titleSeasons||[]).forEach(s=>hist.push(`🏆 قهرمانی لیگ برتر در فصل ${fa(s)}`));
 (S.cupHistory||[]).slice().reverse().forEach(c=>hist.push(`🏆 جام حذفی ـ فصل ${fa(c.season)} ـ ${c.stage}: برابر ${c.opp} ـ ${c.score} (${c.res})`));
 $('careerHistory').innerHTML=hist.length?hist.map(h=>`<div class="newsItem">${h}</div>`).join(''):'<p class="muted">هنوز افتخاری ثبت نشده؛ اولین جام را ببر!</p>';
}
"""
rep('function renderShop(){', SYSTEMS_JS + '\nfunction renderShop(){', 'staff/youth/career systems')
rep(" renderStadiumCard();\n}\nfunction buyItem(id){",
    " renderStaff();renderYouthArea();\n renderStadiumCard();\n}\nfunction buyItem(id){", 'renderShop staff calls')

# dashboard assist/clean fill
rep(" // news\n $('newsList').innerHTML=",
    """ const _al=allAssists().slice(0,8);
 const _ae=$('assistList');if(_ae)_ae.innerHTML=_al.length?_al.map(({p,t},i)=>`<div class="scorerRow" style="cursor:pointer" onclick="openPlayer(${t.id},${p.id})"><b class="gold" style="width:26px;text-align:center">${fa(i+1)}</b><div class="mFace" style="width:44px;height:44px">${faceHTML(p,t)}</div><div style="flex:1;min-width:0"><div style="font-weight:bold;font-size:14px">${p.name}</div><div class="muted" style="font-size:12px">${t.name}</div></div><b style="color:var(--green)">🎯 ${fa(p.assists)}</b></div>`).join(''):'<p class="muted" style="font-size:14px;line-height:2">هنوز پاس گلی ثبت نشده!</p>';
 const _cl=allKeepers().slice(0,8);
 const _ce=$('cleanList');if(_ce)_ce.innerHTML=_cl.length?_cl.map(({p,t},i)=>`<div class="scorerRow" style="cursor:pointer" onclick="openPlayer(${t.id},${p.id})"><b class="gold" style="width:26px;text-align:center">${fa(i+1)}</b><div class="mFace" style="width:44px;height:44px">${faceHTML(p,t)}</div><div style="flex:1;min-width:0"><div style="font-weight:bold;font-size:14px">${p.name}</div><div class="muted" style="font-size:12px">${t.name}</div></div><b style="color:var(--green)">🧤 ${fa(p.clean||0)}</b></div>`).join(''):'<p class="muted" style="font-size:14px;line-height:2">هنوز هیچ دروازه‌بانی کلین‌شیت نکرده!</p>';
 // news
 $('newsList').innerHTML=""", 'dashboard assist/clean fill')

# training staff effects
rep("const gain=2+(L>=3?1:0)+(L>=5?1:0);",
    "const gain=2+(L>=3?1:0)+(L>=5?1:0)+(((S.staff||{}).train||0)>=3?1:0)+(((S.staff||{}).train||0)>=5?1:0);", 'train staff gain')
rep("me.players.forEach(p=>p.fitness=clamp(p.fitness+20,0,100));",
    "me.players.forEach(p=>p.fitness=clamp(p.fitness+20+(((S.staff||{}).fit||0)*4),0,100));", 'rest staff fit')

# season end titles tracking
rep("if(isChamp)S.trophies=(S.trophies||0)+1;",
    "if(isChamp){S.trophies=(S.trophies||0)+1;S.leagueTitles=(S.leagueTitles||0)+1;(S.titleSeasons=S.titleSeasons||[]).push(S.season)}", 'league titles track')

# newSeason rewrite (promotion + contracts)
slice_replace('function newSeason(){', '\n\n\n/* 3D tilt on player cards */', """function newSeason(){
 $('seasonModal').classList.add('hidden');
 doPromotionSwap();
 S.season=(S.season||1)+1;S.week=1;S.streak=0;S.packWeek=0;
 S.cup={stage:0,out:false,oppId:null,oppForStage:null};
 S.buff={att:0,def:0,team:0};S.trainingsThisWeek=0;S.fans=clamp((S.fans||55)+5,0,100);
 S.teams.forEach(t=>{t.played=0;t.won=0;t.drawn=0;t.lost=0;t.gf=0;t.ga=0;t.pts=0;
   t.players.forEach(p=>{p.age=(p.age||25)+1;if(p.contract==null)p.contract=3;p.contract--});
   if(t.id===S.myTeamId){
     const gone=t.players.filter(p=>p.contract<=0);
     if(gone.length&&t.players.length-gone.length>=15){t.players=t.players.filter(p=>p.contract>0);gone.forEach(p=>addNews(`📄 قرارداد ${p.name} به پایان رسید و او تیم را ترک کرد.`))}
     else t.players.forEach(p=>{if(p.contract<=0)p.contract=1});
   }else{
     const gone=t.players.filter(p=>p.contract<=0);
     if(gone.length){t.players=t.players.filter(p=>p.contract>0);gone.forEach(()=>{const ny=makeYouthPlayer(t.id);ny.contract=3;ny.role=defaultRole(ny);t.players.push(ny)})}
   }
   t.players.forEach(p=>{p.goals=0;p.assists=0;p.apps=0;p.minutes=0;p.yellows=0;p.reds=0;p.suspended=false;p.subbedOut=false;p.countedApp=false;p.subMinute=0;p.fitness=clamp(p.fitness+35,60,100);p.morale=clamp(p.morale+8,40,100);
     if(p.age<25&&Math.random()<0.3){p.rating=clamp(p.rating+1,0,97);p.value=playerValue(p.rating,p.age,p.pos)}})});
 S.fixtures.forEach(f=>{f.played=false;f.applied=false;f.hg=null;f.ag=null;f.events=[]});
 addNews(`🆕 فصل ${fa(S.season)} لیگ برتر ایران آغاز شد!`);
 renderAll();showSection('dashboard');
 toast(`🆕 فصل ${fa(S.season)} شروع شد!`);
}
""", 'newSeason v6')

# ---------- stadium visuals extension ----------
slice_replace('function applyStadiumVisuals(){', '\nfunction setStadiumPattern', """function applyStadiumVisuals(){
 const f=$('stadiumFrame');if(!f||!S)return;
 const sc=S.stadiumCustom||{theme:'classic',upgrades:{}};
 const up=sc.upgrades||{};
 f.className='stadiumFrame theme-'+(sc.theme||'classic')+' '+(sc.pattern||'patV')+' '+(sc.crowd||'crowdHigh')+' '+(sc.netStyle||'netFine')+(sc.pitchCond==='bad'?' pitchBad':'')+(up.led?' hasLED':'')+(up.roof?' hasRoof':'')+(up.hybrid?' hybrid':'');
 if(sc.seat)f.style.setProperty('--seat',sc.seat);
 const bs=$('bigScreen');if(bs)bs.style.display=up.screen?'block':'none';
 const me=myTeam();const txt=sc.boardText||`${me?me.name:''} ـ خانهٔ ${stadiumNameOf(me)}`;
 const t1=$('adTop'),t2=$('adBot');if(t1)t1.textContent='🪧 '+txt;if(t2)t2.textContent='🪧 '+txt;
 document.querySelectorAll('.goalPost').forEach(g=>{g.style.borderColor=sc.postColor||'#fff'});
}
function setPitchCond(v){S.stadiumCustom.pitchCond=v;renderAll();applyStadiumVisuals();toast('🌱 وضعیت چمن زمین تنظیم شد!')}
function setCrowd(v){S.stadiumCustom.crowd=v;renderAll();applyStadiumVisuals();toast('👥 تراکم تماشاگران تنظیم شد!')}
function setNetStyle(v){S.stadiumCustom.netStyle=v;renderAll();applyStadiumVisuals();toast('🥅 سبک تور دروازه عوض شد!')}
""", 'stadium visuals v6')
rep("const _bi=$('boardTextInput');if(_bi&&document.activeElement!==_bi)_bi.value=(S.stadiumCustom&&S.stadiumCustom.boardText)||'';",
    """const _bi=$('boardTextInput');if(_bi&&document.activeElement!==_bi)_bi.value=(S.stadiumCustom&&S.stadiumCustom.boardText)||'';
 document.querySelectorAll('.netBtn').forEach(b=>b.classList.toggle('on',b.dataset.net===((S.stadiumCustom&&S.stadiumCustom.netStyle)||'netFine')));
 const _pc=$('pitchCondSel');if(_pc)_pc.value=(S.stadiumCustom&&S.stadiumCustom.pitchCond)||'ok';
 const _cr=$('crowdSel');if(_cr)_cr.value=(S.stadiumCustom&&S.stadiumCustom.crowd)||'crowdHigh';""", 'stadium card sync v6')

# ---------- editor landscape + chem bar + corner taker ----------
rep("""   const [x,y]=spots[i]||[50,50];
   const d=document.createElement('div');
   d.className='token';d.style.left=x+'%';d.style.top=y+'%';d.dataset.idx=i;""",
    """   const [ac,dp]=spots[i]||[50,50];
   const d=document.createElement('div');
   d.className='token';d.style.left=clamp(6+(90-dp)*1.03,4,96)+'%';d.style.top=clamp(ac,5,95)+'%';d.dataset.idx=i;""", 'editor landscape place')
rep("S.customCoords[S.tactic][i]=[Math.round(parseFloat(d.style.left)),Math.round(parseFloat(d.style.top))];",
    "const _l=parseFloat(d.style.left),_t=parseFloat(d.style.top);S.customCoords[S.tactic][i]=[Math.round(clamp(_t,4,96)),Math.round(clamp(90-(_l-6)/1.03,4,96))];", 'editor drag save inverse')
rep("$('formationInfo').innerHTML=barRow('🎯 حمله',st.att)",
    "$('formationInfo').innerHTML=barRow('🤝 هماهنگی تیمی',chem100(),'blueFill')+barRow('🎯 حمله',st.att)", 'chem bar')
rep("""<p class="muted" style="font-size:12.5px;line-height:1.9;margin-top:8px">🚩 کرنرزن پیشنهادی: <b class="gold">${corT?corT.name:'—'}</b></p>""",
    """<div style="margin-top:10px"><label class="muted" style="font-size:12.5px;font-weight:bold;display:block;margin-bottom:6px">🚩 کرنرزن تیم</label>
     <select class="inp" onchange="setCornerTaker(this.value)" style="padding:8px 10px;width:100%">${xi.map(p=>`<option value="${p.id}" ${p.id===S.cornerTakerId?'selected':''}>${p.name} ـ پاس ${fa(p.st.pas)}</option>`).join('')}</select>
     <p class="muted" style="font-size:12px;margin-top:5px">پیشنهاد خودکار: <b class="gold">${corT?corT.name:'—'}</b></p></div>""", 'corner taker select')
rep("function setPenTaker(v){S.penTakerId=v?+v:null;renderAll();toast('⚽ پنالتی‌زن ذخیره شد')}",
    "function setPenTaker(v){S.penTakerId=v?+v:null;renderAll();toast('⚽ پنالتی‌زن ذخیره شد')}\nfunction setCornerTaker(v){S.cornerTakerId=v?+v:null;renderAll();toast('🚩 کرنرزن ذخیره شد')}", 'setCornerTaker')

# modal: role + contract block (append inside mine duty block)
rep("}).join('')}</div></div>`:''}",
    """}).join('')}</div>
      <div style="margin-top:12px"><span class="muted" style="font-size:12.5px;display:block;margin-bottom:7px;font-weight:bold">🎭 نقش تخصصی بازیکن</span><div class="tacticBtns" style="margin:0">${roleOptions(p.pos).map(r=>`<button class="tacticBtn ${(p.role||'')===r?'on':''}" onclick="setRole(${p.id},'${r}')">${r}</button>`).join('')}</div></div>
      <div class="infoGrid" style="margin-top:12px">
        <div><span>📄 قرارداد</span><b>${fa(p.contract||3)} سال</b></div>
        <div><span>💰 دستمزد هفتگی</span><b>${fmtB(playerWage(p))}</b></div>
        <div><span>🧤 کلین‌شیت</span><b>${fa(p.clean||0)}</b></div>
      </div>
      <div class="rowFlex" style="margin-top:10px">
        <button class="btn btnGreen" onclick="renewContract(${p.id})">📄 تمدید قرارداد ـ ${fmtB(Math.max(1,Math.round(p.value*0.15)))}</button>
        <button class="btn" onclick="raiseWage(${p.id})">💰 افزایش دستمزد ۲۰٪</button>
      </div></div>`:''}""", 'modal role+contract')

# ---------- spotsFor roles ----------
slice_replace('function spotsFor(xi,tactic,isMine){', '\nfunction buildEnts', """function spotsFor(xi,tactic,isMine){
 const c=(isMine&&S.customCoords&&S.customCoords[tactic])?S.customCoords[tactic]:(COORDS[tactic]||COORDS['4-3-3']);
 return xi.map((p,i)=>{
   const v=c[i]||[50,50];
   let x=clamp(6+(90-v[1])*1.03,3,97),y=clamp(v[0],4,96);
   if(isMine&&p.duty){if(p.duty==='att')x+=5;else if(p.duty==='def')x-=5}
   if(p.role){
     if(p.role.indexOf('وینگر')>=0)y=y<50?clamp(y*0.6,6,94):clamp(100-(100-y)*0.6,6,94);
     else if(p.role.indexOf('بازیساز')>=0)y=50+(y-50)*0.72;
     else if(p.role.indexOf('پیش‌تاخته')>=0)x+=3.5;
     else if(p.role.indexOf('مهاجم هدف')>=0)x+=4;
   }
   x=clamp(x,3,97);
   if(!isMine){x=100-x;y=100-y}
   return {x,y,hx:x,hy:y};
 });
}
""", 'spotsFor roles')

# ---------- sprites ----------
SPRITE_JS = """function spriteSVG(p,team){
 const f=p.face||{skin:'#eec27f',hair:'#2b1a0e'};
 const skin=f.skin||'#eec27f',hair=f.hair||'#2b1a0e';
 const isGK=p.pos==='GK';
 const jersey=isGK?(team&&team.id===S.myTeamId?'#37d67a':'#ff922b'):(team?team.color:'#2277cc');
 const shorts=(team&&team.color2&&team.color2!=='#ffffff')?team.color2:'#16222f';
 return `<svg viewBox="0 0 48 48"><ellipse cx="24" cy="44" rx="12" ry="3.2" fill="rgba(0,0,0,.4)"/><rect x="18.6" y="34" width="4.4" height="9" rx="2" fill="${skin}"/><rect x="25" y="34" width="4.4" height="9" rx="2" fill="${skin}"/><rect x="18.6" y="38.5" width="4.4" height="4.5" fill="${jersey}"/><rect x="25" y="38.5" width="4.4" height="4.5" fill="${jersey}"/><ellipse cx="20.6" cy="44.2" rx="3.1" ry="1.8" fill="#111"/><ellipse cx="27.4" cy="44.2" rx="3.1" ry="1.8" fill="#111"/><path d="M10.2 25.5 L8.4 33 L11.8 33.6 L13.4 28 Z" fill="${skin}"/><path d="M37.8 25.5 L39.6 33 L36.2 33.6 L34.6 28 Z" fill="${skin}"/><rect x="16.5" y="27" width="15" height="9" rx="2.5" fill="${shorts}"/><path d="M13.5 20 L9.2 26.5 L13.2 28.5 L14.6 22.5 Z" fill="${jersey}"/><path d="M34.5 20 L38.8 26.5 L34.8 28.5 L33.4 22.5 Z" fill="${jersey}"/><path d="M24 12.5 C30 12.5 34.5 15 35 20.5 L34 28 L14 28 L13 20.5 C13.5 15 18 12.5 24 12.5Z" fill="${jersey}"/><text x="24" y="26" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#fff" stroke="rgba(0,0,0,.5)" stroke-width="2.6" paint-order="stroke" font-family="Vazirmatn,Tahoma">${fa(p.num)}</text><circle cx="24" cy="9.5" r="6.4" fill="${skin}"/><path d="M17.6 9.8 a6.4 6.4 0 0 1 12.8 0 Z" fill="${hair}"/></svg>`;
}
function spriteSVGRef(){
 return `<svg viewBox="0 0 48 48"><ellipse cx="24" cy="44" rx="12" ry="3.2" fill="rgba(0,0,0,.4)"/><rect x="18.6" y="34" width="4.4" height="9" rx="2" fill="#eec27f"/><rect x="25" y="34" width="4.4" height="9" rx="2" fill="#eec27f"/><rect x="16.5" y="27" width="15" height="9" rx="2.5" fill="#111"/><path d="M24 12.5 C30 12.5 34.5 15 35 20.5 L34 28 L14 28 L13 20.5 C13.5 15 18 12.5 24 12.5Z" fill="#151515"/><path d="M14.5 15.5 L33.5 27.5 L33.5 31 L14.5 19 Z" fill="#f5c542"/><circle cx="24" cy="9.5" r="6.4" fill="#eec27f"/><path d="M17.6 9.8 a6.4 6.4 0 0 1 12.8 0 Z" fill="#2b1a0e"/></svg>`;
}
"""
rep('function buildEnts(keepPos){', SPRITE_JS + '\nfunction buildEnts(keepPos){', 'sprite helpers')
rep("""     const d=document.createElement('div');d.className='mToken'+(p.pos==='GK'?' gkTok':'')+(e.sentOff?' sentOff':'');d.style.borderColor=color;
     d.style.left=e.x+'%';d.style.top=e.y+'%';
     d.title=p.name+' ('+POS_FA[p.pos]+') ـ امتیاز '+fa(p.rating);
     d.innerHTML=`<span class="mFace">${faceHTML(p,team)}</span><span class="mNum">${fa(p.num)}</span>`;""",
    """     const d=document.createElement('div');d.className='mToken spriteTok'+(e.sentOff?' sentOff':'');
     d.style.left=e.x+'%';d.style.top=e.y+'%';
     d.title=p.name+' ('+POS_FA[p.pos]+') ـ امتیاز '+fa(p.rating);
     d.innerHTML=`<span class="spriteWrap">${spriteSVG(p,team)}</span><span class="mNum">${fa(p.num)}</span>`;""", 'sprite tokens')
rep(""" let r=$('refToken');
 if(!r){r=document.createElement('div');r.id='refToken';r.className='mToken refTok';r.title='داور مسابقه';pitch.appendChild(r)}""",
    """ let r=$('refToken');
 if(!r){r=document.createElement('div');r.id='refToken';r.className='mToken spriteTok';r.title='داور مسابقه';r.innerHTML='<span class="spriteWrap">'+spriteSVGRef()+'</span>';pitch.appendChild(r)}""", 'ref sprite')

# moveEnt moving flag
rep(" if(d<0.05)return;\n const step=Math.min(d,entSpeed(e,e.sprint)*dt);\n e.x+=dx/d*step;e.y+=dy/d*step;",
    " if(d<0.05){e.moving=false;return}\n const step=Math.min(d,entSpeed(e,e.sprint)*dt);\n e.x+=dx/d*step;e.y+=dy/d*step;e.moving=step>0.02;", 'moving flag')

# renderEnts + trails
slice_replace('function renderEnts(){', '\nfunction recordSnap', """function renderEnts(){
 if(!M||!M.ents)return;
 const be=$('ball');
 if(be){
   be.style.left=M.ball.x+'%';be.style.top=M.ball.y+'%';
   const rolling=(M.ballMode==='carrier'||M.ballMode==='pass'||M.ballMode==='shot');
   be.classList.toggle('rolling',rolling);
 }
 M.ents.me.concat(M.ents.opp).forEach(e=>{e.el.style.left=e.x+'%';e.el.style.top=e.y+'%';const w=e.el.firstElementChild;if(w)w.classList.toggle('running',!!e.moving)});
 M.trailT=(M.trailT||0)+1;
 if((M.ballMode==='pass'||M.ballMode==='shot')&&M.trailT>=2){M.trailT=0;spawnTrail()}
}
function spawnTrail(){
 const pitch=$('matchPitch');if(!pitch||!M)return;
 if(pitch.querySelectorAll('.ballTrail').length>26)return;
 const t=document.createElement('div');t.className='ballTrail';t.style.left=M.ball.x+'%';t.style.top=M.ball.y+'%';
 pitch.appendChild(t);setTimeout(()=>t.remove(),520);
}
""", 'renderEnts trails')

# ---------- seeded rng + highlights + chem + pitch factor (before engine marker) ----------
rep("/* ================= موتور زندهٔ دوبعدی از بالا ================= */",
    """let _seed=987654321;
function srandom(){_seed=(_seed*1103515245+12345)&0x7fffffff;return _seed/0x7fffffff}
function toggleHighlights(btn){
 if(!M||M.finished)return;
 M.highlights=!M.highlights;
 if(btn)btn.classList.toggle('on',M.highlights);
 addComm(M.highlights?'🎞 حالت خلاصه فعال شد: فقط صحنه‌های مهم را می‌بینی.':'🎞 حالت خلاصه خاموش شد؛ بازی کامل پخش می‌شود.',null,M.minute);
 sndClick();
}
function chemVal(){
 if(!S||!M)return 0.75;
 if(!S.lastXI||!S.lastXI.length)return 0.75;
 const ids=new Set(S.lastXI);
 const ov=M.myXI.filter(p=>ids.has(p.id)).length;
 return clamp(0.35+(ov/11)*0.5+(avg(M.myXI.map(p=>p.morale||70))/100)*0.15,0.3,1);
}
function chem100(){return Math.round(chemVal()*100)}
function pitchFactor(){const c=(S&&S.stadiumCustom)?S.stadiumCustom.pitchCond:'ok';return c==='great'?1.12:c==='bad'?0.78:1}

/* ================= موتور زندهٔ دوبعدی از بالا ================= */""", 'seed/highlights/chem helpers')

# setTac rewrite (string-capable)
slice_replace('function setTac(kind,val){', '\nfunction setLiveFormation', """function setTac(kind,val){
 if(!M||M.finished)return;
 M.tac[kind]=isNaN(+val)?val:+val;
 const lbls={press:['پرسینگ عقب‌نشسته','پرسینگ متوسط','پرسینگ با فشار بالا'],tempo:['ریتم آرام','ریتم عادی','ریتم سریع'],line:['خط دفاعی عقب','خط دفاعی میانی','خط دفاعی جلو'],width:['عرض باریک','عرض عادی','عرض عریض'],tackle:['تکل آرام و تمیز','شدت تکل عادی','تکل تهاجمی'],marking:['یارگیری منطقه‌ای','یارگیری ترکیبی','یارگیری نفره']};
 const txtLbls={buildup:{auto:'حمله‌سازی ترکیبی',left:'حمله‌سازی از چپ',center:'حمله‌سازی از مرکز',right:'حمله‌سازی از راست'},atstyle:{mix:'سبک حملهٔ ترکیبی',poss:'سبک حملهٔ مالکانه',direct:'سبک حملهٔ مستقیم',cross:'سبک حمله با سانتر'}};
 let msg='';
 if(lbls[kind]&&lbls[kind][+val]!=null)msg=lbls[kind][+val];
 else if(txtLbls[kind]&&txtLbls[kind][val])msg=txtLbls[kind][val];
 if(msg)addComm(`🎛️ ${msg} فعال شد.`,'chance',M.minute);
 sndClick();
}
""", 'setTac v6')

# openMatch additions
rep("quick:false,tac:{mental:0,press:1,tempo:1,line:1,width:1},",
    "quick:false,tac:{mental:0,press:1,tempo:1,line:1,width:1,buildup:'auto',marking:1,atstyle:'mix',tackle:1},", 'tac fields me')
rep("opTac:{mental:0,press:1,tempo:1,line:1,width:1},oppTactic,",
    "opTac:{mental:0,press:1,tempo:1,line:1,width:1,buildup:'auto',marking:1,atstyle:'mix',tackle:1},oppTactic,", 'tac fields opp')
rep("phase:'kickoff',phaseT:0,decT:0,snaps:[],",
    "phase:'kickoff',phaseT:0,decT:0,highlights:false,counterT:0,counterSide:null,snaps:[],", 'M highlights fields')
rep(" M.matchEnd=90+M.added;",
    """ M.matchEnd=90+M.added;
 _seed=((fx.id+1)*7919+S.week*104729+S.myTeamId*1299709)%2147483647||12345;M.seed=_seed;
 S.lastXI=[...M.myXI.map(p=>p.id)];
 if(S.staff&&S.staff.analyst){myStr.effDef+=S.staff.analyst*0.7;myStr.effAtt+=S.staff.analyst*0.4}""", 'seed+lastXI+analyst')
rep("$('sbStatus').textContent='در حال برگزاری...';",
    "$('sbStatus').textContent=fx.cup?CUP_STAGE_NAMES[fx.stage]:('لیگ برتر ایران ـ هفتهٔ '+fa(S.week));", 'sbStatus comp')
rep(" const rb=$('replayBtn');if(rb)rb.classList.add('hidden');",
    " const rb=$('replayBtn');if(rb)rb.classList.add('hidden');\n const hb=$('hlBtn');if(hb)hb.classList.remove('on');", 'hl btn reset')

# gainPossession counterattack trigger
rep("M.poss=side;M.carrier=ent;M.ballMode='carrier';M.ballTargetEnt=null;M.pendingHeader=null;M.lastPasser=null;M.phase='play';",
    "M.poss=side;M.carrier=ent;M.ballMode='carrier';M.ballTargetEnt=null;M.pendingHeader=null;M.lastPasser=null;M.phase='play';\n if(ent.x<38||ent.x>62){M.counterT=3.5;M.counterSide=side}", 'counter trigger')

# computeTargets: buildup bias + counter sprint + marking
rep("      let ty=e.y+(50-e.y)*0.16;",
    """      let ty=e.y+(50-e.y)*0.16;
      const _bd=tac.buildup;
      if(_bd&&_bd!=='auto'&&att*(e.x-50)<0){const _zy=_bd==='left'?26:_bd==='right'?74:50;ty+=(_zy-e.y)*0.22}""", 'buildup carrier bias')
rep("e.tx=clamp(goalXAtt(side)-att*4,4,96);e.ty=clamp(ty,6,94);e.sprint=!!(near&&nd<130);",
    "e.tx=clamp(goalXAtt(side)-att*4,4,96);e.ty=clamp(ty,6,94);e.sprint=!!(near&&nd<130)||(M.counterT>0&&M.counterSide===side);", 'counter sprint')
rep("""    if(M.ballMode==='loose'&&dist2(e,ball)<260){e.tx=ball.x;e.ty=ball.y;return}
    const has=inPoss===side;""",
    """    if(M.ballMode==='loose'&&dist2(e,ball)<260){e.tx=ball.x;e.ty=ball.y;return}
    const has=inPoss===side;
    if(!has&&M.poss&&tac.marking!=null&&tac.marking>0&&e.p.pos!=='GK'){
      const opps=entsOf(otherSide(side)).filter(o=>!o.sentOff);
      let nOpp=null,ndO=1e9;opps.forEach(o=>{const dd=dist2(o,e);if(dd<ndO){ndO=dd;nOpp=o}});
      const manMark=tac.marking===2||(tac.marking===1&&nOpp&&ndO<420);
      if(manMark&&nOpp){e.tx=clamp(nOpp.x-att*2.2,3,97);e.ty=clamp(nOpp.y,4,96);return}
    }""", 'marking strategies')

# passBall: buildup/atstyle/counter/chem weights + through ball comm
rep("""     const fwd=att*(e.x-fromEnt.x);
     return Math.max(1,Math.sqrt(nd)*1.3+fwd*0.25+e.p.st.pas*0.22+(e.p.pos==='FW'?7:0)+(e.p.pos==='DF'?-4:0));""",
    """     let fwd=att*(e.x-fromEnt.x);
     const tacB=side==='me'?M.tac:M.opTac;
     let mult=1;
     if(tacB.atstyle==='direct')mult=1.7;else if(tacB.atstyle==='poss')mult=0.55;
     if(M.counterT>0&&M.counterSide===side)mult*=1.8;
     let w=Math.sqrt(nd)*1.3+fwd*0.25*mult+e.p.st.pas*0.22+(e.p.pos==='FW'?7:0)+(e.p.pos==='DF'?-4:0);
     const bd2=tacB.buildup;
     if(bd2==='left'&&e.y<38)w+=9;else if(bd2==='right'&&e.y>62)w+=9;else if(bd2==='center'&&e.y>36&&e.y<64)w+=7;
     if(side==='me')w+=(chemVal()-0.75)*6;
     return Math.max(1,w);""", 'pass weights v6')
rep("M.ballTarget=forcedPoint||{x:clamp(recv.x+att*2,3,97),y:recv.y};",
    """M.ballTarget=forcedPoint||{x:clamp(recv.x+att*2,3,97),y:recv.y};
 if(att*(recv.x-fromEnt.x)>16&&Math.random()<0.4)addComm(`🎯 پاس عمقی زیبای ${fromEnt.p.name} به ${recv.p.name}!`,'chance',M.minute);""", 'through ball comm')

# seeded outcome rolls
rep("const r=Math.random();\n let outcome;", "const r=srandom();\n let outcome;", 'seed shot roll')
rep("if(near&&nd<40&&Math.random()<0.45&&", "if(near&&nd<40&&srandom()<0.45&&", 'seed header roll')
rep("if(M.lastPasser&&Math.random()<0.45&&isOffside(recv)){", "if(M.lastPasser&&srandom()<0.45&&isOffside(recv)){", 'seed offside roll')
rep("const cardRoll=Math.random(),myCards=", "const cardRoll=srandom(),myCards=", 'seed card roll')
rep("function passInterceptCheck(){\n if(Math.random()>0.3)return;", "function passInterceptCheck(){\n if(srandom()>0.3)return;", 'seed intercept gate')
rep("if(Math.random()<pInt){", "if(srandom()<pInt){", 'seed intercept roll')
rep("xg=clamp(xg*0.74*(1+diff*0.011),0.02,0.68);",
    "xg=clamp(xg*0.74*(1+diff*0.011),0.02,0.68);\n if(side==='me')xg*=0.9+chemVal()*0.16;\n if((S.stadiumCustom||{}).pitchCond==='bad')xg*=0.92;", 'xg chem/pitch')
rep("d=Math.hypot(dx,dy),sp=62*dt;", "d=Math.hypot(dx,dy),sp=62*pitchFactor()*dt;", 'pass speed pitch')

# engineDecision v6
rep("const pressF=[0.55,1,1.5][tac.press];",
    "const pressF=[0.55,1,1.5][tac.press];\n const tackF=[0.7,1,1.3][tac.tackle==null?1:tac.tackle];", 'tackF')
rep("if(_dg>45)pT*=0.45;", "if(_dg>45)pT*=0.45;pT*=tackF;", 'pT tackle intensity')
rep("if(Math.random()<pT){", "if(srandom()<pT){", 'seed tackle roll')
rep("if(Math.random()<0.3){doFoul(near,c);return}",
    "if(srandom()<(0.3*[0.6,1,1.5][tac.tackle==null?1:tac.tackle])){doFoul(near,c);return}", 'seed foul roll')
rep("credit(near.p,0.6);gainPossession(near,near.team);return;",
    "credit(near.p,0.6);gainPossession(near,near.team);if((att>0?c.x<32:c.x>68)&&Math.random()<0.5){M.clip=M.snaps.slice(-130);M.clipTail=45;M.clipLabel='🎬 بازپخش تکل نجات‌بخش';showReplayBtn()}return;", 'tackle clip')
rep("const inShootZone=att>0?c.x>79:c.x<21;",
    "let _sz=tac.atstyle==='direct'?72:79;if(M.counterT>0&&M.counterSide===side)_sz-=5;const inShootZone=att>0?c.x>_sz:c.x<100-_sz;", 'shoot zone v6')
rep("if(Math.random()<pShoot){shootNet(c,", "if(srandom()<pShoot){shootNet(c,", 'seed shoot roll')
rep("if((c.y<17||c.y>83)&&distGoal<40&&Math.random()<0.34){cross(c);return}",
    "if((c.y<17||c.y>83)&&distGoal<40&&srandom()<(tac.atstyle==='cross'?0.55:0.34)){cross(c);return}", 'cross prob style')
rep(""" const _pPass=(att>0?100-c.x:c.x)>45?0.72:0.58;
 if(Math.random()<_pPass+(tac.tempo-1)*0.1)passBall(c);""",
    """ const _pPass=((att>0?100-c.x:c.x)>45?0.72:0.58)+(tac.atstyle==='poss'?0.12:0);
 if(srandom()<_pPass+(tac.tempo-1)*0.1)passBall(c);""", 'pass prob v6 seed')

# clips for big chances (post/blocked/miss)
rep("addComm(pick(COMM.post),'chance',M.minute);",
    "addComm(pick(COMM.post),'chance',M.minute);\n   if(si.xg>=0.3){M.clip=M.snaps.slice(-150);M.clipTail=45;M.clipLabel='🎬 بازپخش موقعیت خطرناک';showReplayBtn()}", 'post clip')
rep("addComm(`🛡️ مدافعان توپ ${shooter.name} رو بلاک کردن!`,'chance',M.minute);",
    "addComm(`🛡️ مدافعان توپ ${shooter.name} رو بلاک کردن!`,'chance',M.minute);\n   if(si.xg>=0.3){M.clip=M.snaps.slice(-150);M.clipTail=45;M.clipLabel='🎬 بازپخش موقعیت خطرناک';showReplayBtn()}", 'blocked clip')
rep("addComm(pick(COMM.miss),'chance',M.minute);",
    "addComm(pick(COMM.miss),'chance',M.minute);\n   if(si.xg>=0.3){M.clip=M.snaps.slice(-150);M.clipTail=45;M.clipLabel='🎬 بازپخش موقعیت خطرناک';showReplayBtn()}", 'miss clip')

# corner taker manual
rep("M.cornerTaker=bestOf(side,'pas',true);",
    "M.cornerTaker=(side==='me'&&S.cornerTakerId)?(entsOf('me').find(e=>e.p.id===S.cornerTakerId&&!e.sentOff)||bestOf(side,'pas',true)):bestOf(side,'pas',true);", 'corner taker manual')

# engineLoop: highlights speed + counter decrement
rep("const sp=M.speed||1,dt=dtR*sp;",
    """let sp=M.speed||1;
 if(M.highlights){const _danger=M.phase!=='play'||M.ball.x>66||M.ball.x<34;sp=_danger?1.6:7}
 const dt=dtR*sp;""", 'highlights speed')
rep("M.decT+=dt;", "M.decT+=dt;if(M.counterT>0)M.counterT-=dt;", 'counter decrement')

# ---------- finishMatch: clean sheets / wages+staff / bestStreak / cup history ----------
rep(" fx.played=true;fx.events=M.events;\n if(fx.cup){",
    """ fx.played=true;fx.events=M.events;
 {const _hgk=(M.homeIsMe?M.myXI:M.opXI).find(p=>p.pos==='GK');const _agk=(M.homeIsMe?M.opXI:M.myXI).find(p=>p.pos==='GK');if(fx.ag===0&&_hgk)_hgk.clean=(_hgk.clean||0)+1;if(fx.hg===0&&_agk)_agk.clean=(_agk.clean||0)+1}
 if(fx.cup){""", 'clean sheets finish')
rep("const wages=Math.round(myTeam().players.reduce((a,p)=>a+p.rating,0)*0.0025);",
    "let wages=Math.round(myTeam().players.reduce((a,p)=>a+p.rating*0.0025*(p.wageMul||1),0))+staffSalary();", 'wages staff+mul')
rep("if(myRes==='win')S.streak=(S.streak||0)+1;else S.streak=0;",
    "if(myRes==='win')S.streak=(S.streak||0)+1;else S.streak=0;S.bestStreak=Math.max(S.bestStreak||0,S.streak);", 'best streak')
rep("if(S.cup.stage>=3){S.trophies=(S.trophies||0)+1;",
    "if(S.cup.stage>=3){S.trophies=(S.trophies||0)+1;S.cupTitles=(S.cupTitles||0)+1;", 'cup titles')
rep("myTeam().players.forEach(p=>{if(M.myXI.includes(p))p.morale=clamp(p.morale+(myResC==='win'?5:myResC==='loss'?-4:1),0,100)});",
    """myTeam().players.forEach(p=>{if(M.myXI.includes(p))p.morale=clamp(p.morale+(myResC==='win'?5:myResC==='loss'?-4:1),0,100)});
   (S.cupHistory=S.cupHistory||[]).push({season:S.season,stage:CUP_STAGE_NAMES[fx.stage],opp:oppNameC,res:myResC==='win'?'برد':myResC==='loss'?'باخت':'مساوی',score:`${fa(fx.hg)} - ${fa(fx.ag)}`});""", 'cup history push')

# AI matches clean sheets
rep("   fx.events=ev;\n   applyResult(fx);",
    """   fx.events=ev;
   {const _h=bestXI(h,'4-3-3').find(p=>p.pos==='GK');const _a=bestXI(a,'4-3-3').find(p=>p.pos==='GK');if(fx.ag===0&&_h)_h.clean=(_h.clean||0)+1;if(fx.hg===0&&_a)_a.clean=(_a.clean||0)+1}
   applyResult(fx);""", 'ai clean sheets')

# FT seed line
rep("گزارش این بازی در بخش «برنامه مسابقات» ذخیره شد.",
    "گزارش این بازی در بخش «برنامه مسابقات» ذخیره شد. | کد شبیه‌سازی مسابقه: ${fa(M.seed||0)}", 'ft seed')

open(HTML, 'w', encoding='utf-8').write(html)
print(f'done {orig//1024}KB -> {len(html)//1024}KB')
