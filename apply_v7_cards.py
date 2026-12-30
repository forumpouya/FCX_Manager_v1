#!/usr/bin/env python3
"""V7: complete compact redesign of player cards + player profile modal."""
HTML = '/home/user/football-manager-iran.html'
html = open(HTML, encoding='utf-8').read()
orig = len(html)

def slice_replace(start_marker, end_marker, new_text, label):
    global html
    s = html.index(start_marker)
    e = html.index(end_marker, s)
    html = html[:s] + new_text + html[e:]
    print(f'slice: {label}')

# ---------- 1) Compact card CSS ----------
NEW_CARD_CSS = """.squadGrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(155px,1fr));gap:12px;margin-top:14px}
.pcard{position:relative;border-radius:14px;padding:9px 10px 8px;display:flex;flex-direction:column;align-items:center;cursor:pointer;transition:transform .22s ease,box-shadow .22s ease;overflow:hidden;box-shadow:0 8px 18px rgba(0,0,0,.35);color:#1d1a08;border:1px solid rgba(0,0,0,.22)}
.pcard:hover{transform:translateY(-4px) scale(1.015);box-shadow:0 14px 26px rgba(0,0,0,.45)}
.pcard::before{content:'';position:absolute;top:-40%;left:-70%;width:60%;height:220%;background:linear-gradient(100deg,transparent,rgba(255,255,255,.35),transparent);transform:rotate(18deg);transition:.6s;pointer-events:none}
.pcard:hover::before{left:130%}
.tierGold{background:linear-gradient(165deg,#fdf3c4,#f5c542 42%,#b8860b 78%,#8a6308)}
.tierLegend{background:linear-gradient(165deg,#e6dcff,#9d7bff 45%,#5b21b6 85%);color:#fff}
.tierRare{background:linear-gradient(165deg,#cfe8ff,#5aa9ff 50%,#1864ab 90%);color:#fff}
.tierCommon{background:linear-gradient(165deg,#e7f5e3,#8fce7e 55%,#4c8a3f 95%)}
.pcTop{position:absolute;top:8px;left:9px;text-align:center;line-height:1.05;z-index:2}
.pcRating{font-size:21px;font-weight:900;direction:ltr;text-shadow:0 1px 0 rgba(255,255,255,.35)}
.pcPos{font-size:10.5px;font-weight:bold;margin-top:1px;background:rgba(0,0,0,.22);color:#fff;border-radius:6px;padding:1px 5px;display:inline-block}
.pcNum{position:absolute;top:9px;right:10px;font-size:13px;font-weight:bold;opacity:.7;direction:ltr;z-index:2}
.pcFace{margin-top:16px;height:64px;display:flex;align-items:flex-end;justify-content:center;filter:drop-shadow(0 5px 6px rgba(0,0,0,.3))}
.pcFace svg{height:64px;width:auto}
.pcFace .faceWrap{height:64px;width:64px}
.pcName{width:100%;text-align:center;font-size:13.5px;font-weight:800;border-bottom:1.5px solid rgba(0,0,0,.3);padding:5px 2px 4px;margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pcStats{width:100%;display:grid;grid-template-columns:1fr 1fr 1fr;gap:2px 8px;font-size:11px;margin-top:6px;padding:0 4px}
.pcStats b{font-size:12.5px}
.pcMorale{margin-top:7px;font-size:10.5px;background:rgba(0,0,0,.28);color:#fff;border-radius:99px;padding:2px 9px;white-space:nowrap}
"""
slice_replace('.squadGrid{display:grid;', '.controls{display:flex;', NEW_CARD_CSS, 'card CSS v7')
# remove old duplicate .pcard transform-style line (harmless but keep tilt lighter)
if '.pcard{transform-style:preserve-3d;transition:transform .18s ease}' in html:
    html = html.replace('.pcard{transform-style:preserve-3d;transition:transform .18s ease}', '.pcard{transform-style:preserve-3d}', 1)
    print('tilt transition trimmed')

# ---------- 2) Compact playerCard markup ----------
slice_replace('function playerCard(p,team){', '\n/* ---------------- GAME STATE ---------------- */', """function playerCard(p,team){
 const st=statLabels(p);
 return `<div class="pcard ${tierClass(p.rating)}" onclick="openPlayer(${team.id},${p.id})">
   <div class="pcTop"><div class="pcRating">${fa(p.rating)}</div><span class="pcPos">${POS_FA[p.pos]}</span></div>
   <div class="pcNum">${fa(p.num)}</div>
   <div class="pcFace">${faceHTML(p,team)}</div>
   <div class="pcName">${p.name}</div>
   <div class="pcStats">${st.map(([l,v])=>`<span><b>${fa(v)}</b> ${l}</span>`).join('')}</div>
   <div class="pcMorale">❤️ ${fa(Math.round(p.morale))} | ⚽ ${fa(p.goals)} گل${p.suspended?' | 🚫 محروم':''}</div>
 </div>`;
}
""", 'playerCard v7')

# ---------- 3) Player modal CSS ----------
PD_CSS = """
/* ---------- PLAYER PROFILE (compact v7) ---------- */
#playerModalBox{width:min(540px,100%);padding:16px 18px}
.pdHead{display:flex;align-items:center;gap:12px}
.pdFace{width:72px;height:72px;border-radius:50%;overflow:hidden;flex-shrink:0;border:3px solid var(--gold);background:rgba(255,255,255,.12);box-shadow:0 6px 16px rgba(0,0,0,.4)}
.pdFace svg{width:100%;height:100%}
.pdFace .faceWrap{width:100%;height:100%}
.pdMid{flex:1;min-width:0}
.pdName{font-size:19px;font-weight:900;line-height:1.3}
.pdChips{display:flex;gap:5px;flex-wrap:wrap;margin-top:5px}
.pdChip{background:rgba(255,255,255,.09);border:1px solid var(--line);padding:2px 10px;border-radius:99px;font-size:11.5px;white-space:nowrap}
.pdChip.bad{background:#c92a2a;border-color:#c92a2a;color:#fff;font-weight:bold}
.pdRatingBox{text-align:center;flex-shrink:0;background:rgba(245,197,66,.12);border:1px solid rgba(245,197,66,.4);border-radius:13px;padding:6px 14px}
.pdRatingBox .rv{font-size:27px;font-weight:900;color:var(--gold2);direction:ltr;line-height:1.1}
.pdRatingBox .rl{font-size:10.5px;color:var(--muted)}
.pdClose{padding:5px 12px;font-size:12.5px;flex-shrink:0}
.pdAttrs{display:grid;grid-template-columns:1fr 1fr 1fr;gap:7px 14px;margin-top:13px}
.pdAttr{font-size:12px}
.pdAttr .ar{display:flex;justify-content:space-between;margin-bottom:3px}
.pdAttr .al{color:var(--muted)}
.pdAttr .av{font-weight:800}
.pdBar{height:5px;border-radius:99px;background:rgba(255,255,255,.12);overflow:hidden}
.pdBar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#2ee07a,#7bf1a8)}
.pdBar i.goldB{background:linear-gradient(90deg,#f5c542,#ffe08a)}
.pdBar i.blueB{background:linear-gradient(90deg,#4da3ff,#8fc2ff)}
.pdBar i.redB{background:linear-gradient(90deg,#ff6b6b,#ffa3a3)}
.pdInfo{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:11px}
.pdInfo div{background:rgba(0,0,0,.25);border-radius:10px;padding:6px 10px;font-size:12px}
.pdInfo span{color:var(--muted);font-size:10.5px;display:block;margin-bottom:1px}
.pdInfo b{font-size:12.5px}
.pdSec{margin-top:11px}
.pdSecT{font-size:12px;font-weight:bold;color:var(--muted);display:block;margin-bottom:6px}
.pdSeg{display:flex;gap:6px;flex-wrap:wrap}
.pdSegBtn{background:rgba(255,255,255,.08);border:1px solid var(--line);color:#fff;border-radius:99px;padding:5px 13px;font-size:12.5px;cursor:pointer;transition:.15s}
.pdSegBtn:hover{border-color:var(--green)}
.pdSegBtn.on{background:var(--green2);border-color:var(--green);font-weight:bold}
.pdContract{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-top:11px;background:rgba(0,0,0,.22);border:1px solid var(--line);border-radius:12px;padding:8px 12px;font-size:12.5px}
.pdContract .grow{flex:1;min-width:150px}
.pdRef{margin-top:9px;font-size:11.5px;line-height:1.8;color:var(--muted);background:rgba(77,163,255,.08);border:1px dashed rgba(77,163,255,.35);border-radius:10px;padding:7px 11px}
.pdActions{display:flex;gap:8px;margin-top:12px}
.pdActions .btn{padding:8px 14px;font-size:13.5px}
@media(max-width:560px){.pdAttrs{grid-template-columns:1fr 1fr}.pdInfo{grid-template-columns:1fr 1fr}.pdFace{width:60px;height:60px}.pdName{font-size:16.5px}}
"""
anchor = '.infoGrid span{color:var(--muted);font-size:12px;display:block;margin-bottom:2px}'
assert html.count(anchor) == 1
html = html.replace(anchor, anchor + PD_CSS, 1)
print('pd css inserted')

# ---------- 4) Rewrite openPlayer ----------
slice_replace('function openPlayer(teamId,playerId,isPack){', '\nfunction closePlayer()', """function openPlayer(teamId,playerId,isPack){
 const team=teamById(teamId);const p=team.players.find(x=>x.id===playerId);
 if(!p)return;
 modalPlayer={teamId,playerId};
 const mine=teamId===S.myTeamId;
 const st=statLabels(p);
 const sellPrice=Math.max(1,Math.round(p.value*0.7*2)/2);
 const barCls=v=>v>=85?'':v>=72?'goldB':v>=60?'blueB':'redB';
 const infoItem=(l,v)=>`<div><span>${l}</span><b>${v}</b></div>`;
 $('playerModalBox').innerHTML=`
  <div class="pdHead">
    <div class="pdFace">${faceHTML(p,team)}</div>
    <div class="pdMid">
      <div class="pdName">${p.name} ${isPack?'<span style="font-size:13px;color:var(--green)">🎉 بازیکن جدید!</span>':''}</div>
      <div class="pdChips">
        <span class="pdChip">🎯 ${p.posFa||POS_FA[p.pos]}</span>
        <span class="pdChip">👕 پیراهن ${fa(p.num)}</span>
        <span class="pdChip">${p.nat}</span>
        <span class="pdChip">🛡️ ${team.name}</span>
        ${p.suspended?'<span class="pdChip bad">🚫 محروم</span>':''}
      </div>
    </div>
    <div class="pdRatingBox"><div class="rv">${fa(p.rating)}</div><div class="rl">امتیاز کلی</div></div>
    <button class="btnGhost btn pdClose" onclick="closePlayer()">✕</button>
  </div>
  <div class="pdAttrs">${st.map(([l,v])=>`<div class="pdAttr"><div class="ar"><span class="al">${l}</span><span class="av">${fa(v)}</span></div><div class="pdBar"><i class="${barCls(v)}" style="width:${v}%"></i></div></div>`).join('')}</div>
  <div class="pdInfo">
    ${infoItem('🎂 سن',fa(p.age)+' سال')}
    ${infoItem('📈 پتانسیل',fa(p.pot))}
    ${infoItem('❤️ روحیه',fa(Math.round(p.morale)))}
    ${infoItem('🔋 آمادگی',fa(Math.round(p.fitness)))}
    ${infoItem('⚽ گل / 🎯 پاس گل',fa(p.goals)+' / '+fa(p.assists))}
    ${infoItem('👕 بازی‌ها',fa(p.apps))}
    ${infoItem('📏 قد',p.height?fa(p.height)+' سانتی‌متر':'—')}
    ${infoItem('🦶 پای تخصصی',p.foot||'—')}
    ${infoItem('⏱️ دقایق لیگ',fa(p.minutes||0)+' دقیقه')}
    ${infoItem('🟨 زرد / 🟥 قرمز',fa(p.yellows||0)+' / '+fa(p.reds||0))}
    ${infoItem('🧤 کلین‌شیت',fa(p.clean||0))}
    ${infoItem('💎 ارزش',fmtB(p.value))}
  </div>
  ${mine?`<div class="pdSec"><span class="pdSecT">🎯 وظیفهٔ تاکتیکی</span><div class="pdSeg">${[['att','تهاجمی'],['bal','متعادل'],['def','دفاعی']].map(([d,l])=>`<button class="pdSegBtn ${(p.duty||'bal')===d?'on':''}" onclick="setDuty(${p.id},'${d}')">${l}</button>`).join('')}</div></div>
  <div class="pdSec"><span class="pdSecT">🎭 نقش تخصصی</span><div class="pdSeg">${roleOptions(p.pos).map(r=>`<button class="pdSegBtn ${(p.role||'')===r?'on':''}" onclick="setRole(${p.id},'${r}')">${r}</button>`).join('')}</div></div>
  <div class="pdContract">
    <div class="grow">📄 قرارداد: <b>${fa(p.contract||3)} سال</b> | 💰 دستمزد هفتگی: <b class="gold">${fmtB(playerWage(p))}</b></div>
    <button class="btn btnGreen" onclick="renewContract(${p.id})" style="padding:6px 12px;font-size:12.5px">تمدید ـ ${fmtB(Math.max(1,Math.round(p.value*0.15)))}</button>
    <button class="btn" onclick="raiseWage(${p.id})" style="padding:6px 12px;font-size:12.5px">💰 افزایش دستمزد</button>
  </div>`:''}
  <div class="pdRef">📚 آمار واقعی فصل (مرجع فوتبال ۱۱): بازی ${p.refApps!=null?fa(p.refApps):'—'} | دقیقه ${p.refMinutes!=null?fa(p.refMinutes):'—'} | گل ${p.refGoals!=null?fa(p.refGoals):'—'} | پاس‌گل ${p.refAssists!=null?fa(p.refAssists):'—'} | زرد/قرمز ${p.refYellow!=null?fa(p.refYellow):'—'}/${p.refRed!=null?fa(p.refRed):'—'}</div>
  ${mine?`<div class="pdActions">
      <button class="btn btnDanger" onclick="sellPlayer(${p.id})" style="flex:1">💸 فروش ـ ${fmtB(sellPrice)}</button>
      <button class="btn btnGreen" onclick="trainPlayer(${p.id})" style="flex:1">🏋️ تمرین اختصاصی ـ ${fmtB(1)}</button>
    </div>`
  :`<div class="pdActions">
      <button class="btn btnGreen" onclick="buyPlayer(${team.id},${p.id})" style="flex:1">🔄 خرید از ${team.name} ـ ${fmtB(p.value)}</button>
    </div>
    <p class="muted" style="font-size:12px;margin-top:6px">بودجهٔ تو: <b class="gold">${fmtB(S.budget)}</b></p>`}
 `;
 $('playerModal').classList.remove('hidden');
}
""", 'openPlayer v7')

open(HTML, 'w', encoding='utf-8').write(html)
print(f'done {orig//1024}KB -> {len(html)//1024}KB')
