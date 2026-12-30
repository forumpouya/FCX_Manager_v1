#!/usr/bin/env python3
"""Patch football-manager-iran.html with real footba11 2026/27 data."""
import json, re, base64, io, subprocess, sys
from bs4 import BeautifulSoup

HTML = '/home/user/football-manager-iran.html'
DATA = '/home/user/real_data.json'

data = json.load(open(DATA, encoding='utf-8'))
teams = data['teams']

STYLE = {
    1514: ('PER', '#d00000', '#ffffff'),
    1523: ('EST', '#0033a0', '#4da3ff'),
    1525: ('SEP', '#f5c542', '#111111'),
    1527: ('TIR', '#c1121f', '#ffffff'),
    1524: ('FUL', '#e03131', '#f5c542'),
    13401: ('KHE', '#2b8a3e', '#ffffff'),
    9220: ('ALU', '#2f9e44', '#ffffff'),
    9354: ('GOH', '#1971c2', '#ffffff'),
    1533: ('FAJ', '#f5c542', '#2563eb'),
    23414: ('CHA', '#1e40af', '#ffffff'),
    1522: ('PAY', '#4361ee', '#ffffff'),
    1516: ('ZOB', '#12b76a', '#ffffff'),
    9216: ('NAS', '#e03131', '#1971c2'),
    1520: ('KHU', '#1c7ed6', '#ffffff'),
    1521: ('SAN', '#f5c542', '#111111'),
    20871: ('SHA', '#0ca678', '#ffffff'),
    1530: ('MAL', '#e7f5ff', '#1864ab'),
    13861: ('MSH', '#f76707', '#111111'),
}
NAME_FIX = {
    'خیبر خرم آباد': 'خیبر خرم‌آباد',
    'گل گهر': 'گل‌گهر',
    'ذوب آهن': 'ذوب‌آهن',
    'شمس آذر': 'شمس‌آذر',
    'استقلال خوزستان': 'استقلال خوزستان',
    'صنعت نفت': 'صنعت نفت آبادان',
}

def logo_data_uri(url):
    if not url or 'team_no_logo' in url or 'placeholders' in url:
        return ''
    try:
        raw = subprocess.run(['curl', '-s', '-L', '--max-time', '25', '-A', 'Mozilla/5.0', url],
                             capture_output=True, timeout=40).stdout
        if not raw or len(raw) < 200:
            return ''
        from PIL import Image
        im = Image.open(io.BytesIO(raw)).convert('RGBA')
        im.thumbnail((140, 140))
        buf = io.BytesIO()
        im.save(buf, 'PNG', optimize=True)
        b = buf.getvalue()
        if len(b) > 90000:
            im.thumbnail((96, 96)); buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True); b = buf.getvalue()
        return 'data:image/png;base64,' + base64.b64encode(b).decode()
    except Exception as e:
        print('logo err', url, e)
        return ''

print('Downloading logos...')
entries = []
squads = {}
for t in teams:
    fid = t['f11id']
    short, color, color2 = STYLE.get(fid, (t['name'][:3].upper(), '#12b76a', '#ffffff'))
    ppg = (t['pts'] / t['played']) if t['played'] else 1.2
    rating = max(66, min(86, round(62 + ppg * 11)))
    logo = logo_data_uri(t.get('logo', ''))
    print(fid, t['name'], 'rating', rating, 'logoKB', len(logo)//1024)
    name = NAME_FIX.get(t['name'], t['name'])
    entries.append({
        'name': name, 'f11id': fid, 'short': short, 'color': color, 'color2': color2,
        'rating': rating, 'city': t.get('city', ''), 'stadium': t.get('stadium', ''),
        'capacity': t.get('capacity', 0), 'coach': t.get('coach', ''),
        'realRank': t['rank'], 'realPts': t['pts'], 'logo': logo,
        'logoUrl': (t.get('logo', '').split('?')[0]),
    })
    rows = []
    for p in t['players']:
        rows.append([
            p['name'], p.get('num', 0), p['pos'], p.get('country', 'ایران'),
            p.get('age') or 0, p.get('height') or 0, (p.get('foot') or '—'),
            p.get('posFa') or '', p.get('photo', ''),
            p.get('apps', 0), p.get('minutes', 0), p.get('goals', 0),
            p.get('assists', 0), p.get('yellow', 0), p.get('red', 0),
        ])
    squads[fid] = rows

def js(v):
    return json.dumps(v, ensure_ascii=False, separators=(',', ':'))

teams_js = 'const TEAMS_DATA=[\n' + ',\n'.join(js(e) for e in entries) + '\n];'
squads_js = 'const REAL_SQUADS=' + js({str(k): v for k, v in squads.items()}) + ';'

html = open(HTML, encoding='utf-8').read()
orig_len = len(html)

def replace_once(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        print(f'!! {label}: found {n} occurrences')
    html = html.replace(old, new, 1)

# 1) TEAMS_DATA block
start = html.index('const TEAMS_DATA=[')
end = html.index('\n];', start) + 3
html = html[:start] + teams_js + html[end:]
print('TEAMS_DATA replaced')

# 2) STARS + buildSquad -> REAL_SQUADS + real builder (keep makePlayer/makeYouthPlayer after it)
s_start = html.index('const STARS={')
s_end = html.index('function makeYouthPlayer')
new_builder = squads_js + """
const FLAG_MAP={'ایران':'🇮🇷','ازبکستان':'🇺🇿','کرواسی':'🇭🇷','مجارستان':'🇭🇺','کنگو':'🇨🇩','مونته‌نگرو':'🇲🇪','آلبانی':'🇦🇱','پرتغال':'🇵🇹','تونس':'🇹🇳','برزیل':'🇧🇷','پاراگوئه':'🇵🇾','اکوادور':'🇪🇨','گابن':'🇬🇦'};
function buildSquad(teamIdx){
 const t=TEAMS_DATA[teamIdx];
 const list=REAL_SQUADS[t.f11id]||[];
 const R=mulberry(777+teamIdx*137);
 return list.map((r,i)=>{
   const name=r[0],num=r[1],pos=r[2],country=r[3],age=r[4],height=r[5],foot=r[6],posFa=r[7],photo=r[8],apps=r[9]||0,minutes=r[10]||0,goals=r[11]||0,assists=r[12]||0,yellow=r[13]||0,red=r[14]||0;
   let rating=t.rating-6+R()*9;
   if(apps>=1)rating+=2.5;
   if(apps>=8)rating+=2;
   if(apps>=14)rating+=1.5;
   if(pos==='FW')rating+=Math.min(5,goals*0.55);
   if(pos==='MF')rating+=Math.min(4,goals*0.4+assists*0.35);
   if(pos==='DF')rating+=Math.min(2.5,goals*0.5);
   if(pos==='GK'&&apps>=15)rating+=1;
   rating=clamp(Math.round(rating),60,90);
   const ag=age||21;
   return {
     id:teamIdx*1000+i, name, pos, rating,
     pot:clamp(rating+Math.max(0,Math.round((28-ag)*0.7+R()*3)),rating,97),
     age:ag, num:num||(i+1),
     nat:country+(FLAG_MAP[country]?' '+FLAG_MAP[country]:''),
     country, height:height||null, foot:(foot&&foot!=='-')?foot:'—', posFa:posFa||POS_FA[pos],
     photo:photo||'',
     st:makeStats(pos,rating,R), value:playerValue(rating,ag,pos),
     morale:Math.round(clamp(66+R()*24+(apps>=10?6:0),50,98)),
     fitness:Math.round(84+R()*15),
     goals, assists, apps, minutes, yellows:yellow, reds:red,
     face:{skin:SKINS[Math.floor(R()*SKINS.length)],hair:HAIRS[Math.floor(R()*HAIRS.length)],style:Math.floor(R()*4),beard:R()<0.38}
   };
 });
}
"""
html = html[:s_start] + new_builder + html[s_end:]
print('builder replaced')

# 3) fixtures generalize to n teams
f_start = html.index('function generateFixtures(){')
f_end = html.index('\n}\nfunction newGameState', f_start) + 2
new_fix = """function generateFixtures(){
 const n=TEAMS_DATA.length;
 const idx=[...Array(n).keys()];const rounds=[];let arr=[...idx];
 for(let r=0;r<n-1;r++){
   const pairs=[];
   for(let i=0;i<n/2;i++){
     const a=arr[i],b=arr[n-1-i];
     if(r%2===0)pairs.push([a,b]);else pairs.push([b,a]);
   }
   rounds.push(pairs);
   arr=[arr[0],arr[n-1],...arr.slice(1,n-1)];
 }
 const fixtures=[];let id=0;
 rounds.forEach((pairs,r)=>pairs.forEach(([h,a])=>fixtures.push({id:id++,round:r+1,home:h,away:a,hg:null,ag:null,played:false,applied:false,events:[]})));
 rounds.forEach((pairs,r)=>pairs.forEach(([h,a])=>fixtures.push({id:id++,round:rounds.length+r+1,home:a,away:h,hg:null,ag:null,played:false,applied:false,events:[]})));
 return fixtures;
}"""
html = html[:f_start] + new_fix + html[f_end:]
print('fixtures generalized')

# 4) crestSVG logo support
replace_once("function crestSVG(team,size){\n const s=size||64;",
             "function crestSVG(team,size){\n const s=size||64;\n if(team.logo&&team.logo.startsWith('data:image')) return `<img src=\"${team.logo}\" alt=\"${team.name}\" style=\"width:${s}px;height:${s}px;object-fit:contain;filter:drop-shadow(0 6px 12px rgba(0,0,0,.45))\">`;",
             'crest logo')

# 5) faceHTML + CSS
replace_once("function tierClass(r)",
             """function faceHTML(p,team){
 const svg=faceSVG(p,team);
 if(!p.photo) return svg;
 return `<span class="faceWrap">${svg}<img class="realPhoto" src="${p.photo}" alt="${p.name}" loading="lazy" onerror="this.remove()"></span>`;
}
function tierClass(r)""", 'faceHTML')
replace_once('.legend{display:flex',
             """.faceWrap{position:relative;display:block;width:100%;height:100%;overflow:hidden}
.faceWrap>svg{width:100%;height:100%;display:block}
.token .faceBox .faceWrap>svg{width:100%;height:100%}
.realPhoto{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center top}
.pcFace{width:124px}
.legend{display:flex""", 'face CSS')

# face usages
for old, new in [
    ('<div class="pcFace">${faceSVG(p,team)}</div>', '<div class="pcFace">${faceHTML(p,team)}</div>'),
    ('<div class="faceBox">${faceSVG(p,me)}</div>', '<div class="faceBox">${faceHTML(p,me)}</div>'),
    ('<div class="mFace" style="width:38px;height:38px">${faceSVG(p,me)}</div>', '<div class="mFace" style="width:38px;height:38px">${faceHTML(p,me)}</div>'),
    ('style="cursor:pointer">${faceSVG(p,t)}</div>', 'style="cursor:pointer">${faceHTML(p,t)}</div>'),
    ('<div class="mFace" style="width:44px;height:44px">${faceSVG(p,t)}</div>', '<div class="mFace" style="width:44px;height:44px">${faceHTML(p,t)}</div>'),
]:
    c = html.count(old)
    print('face usage', c, old[:50])
    html = html.replace(old, new)

# 6) totalRounds helper + hardcoded 30 fixes
replace_once("function myPosition(){return sortedTable().findIndex(t=>t.id===S.myTeamId)+1}",
             "function myPosition(){return sortedTable().findIndex(t=>t.id===S.myTeamId)+1}\nfunction totalRounds(){return S&&S.teams?S.teams.length*2-2:34}", 'totalRounds helper')
for old, new, lab in [
    ('<b id="topWeek">۱</b> از ۳۰', '<b id="topWeek">۱</b> از <span id="topTotal">۳۴</span>', 'top total'),
    ("$('topWeek').textContent=fa(Math.min(S.week,30));", "$('topWeek').textContent=fa(Math.min(S.week,totalRounds()));$('topTotal').textContent=fa(totalRounds());", 'top week'),
    ('if(S.week>30||!fx){', 'if(S.week>totalRounds()||!fx){', 'dashboard season end'),
    ("eb.textContent=S.week>=30?", "eb.textContent=S.week>=totalRounds()?", 'end btn'),
    ('const wasLastWeek=S.week>=30;', 'const wasLastWeek=S.week>=totalRounds();', 'close match'),
    ('for(let r=1;r<=30;r++){', 'for(let r=1;r<=totalRounds();r++){', 'fixtures loop'),
    ("Math.min(saved.week||1,30)", "Math.min(saved.week||1,(saved.teams?saved.teams.length*2-2:34))", 'continue info'),
    ("const SAVE_KEY='fm_iran_2026_v1';", "const SAVE_KEY='fm_iran_2026_v2';", 'save key'),
    ('🏆 لیگ ۱۶ تیمی کامل', '🏆 لیگ ۱۸ تیمی کامل ـ فصل ۲۰۲۶/۲۷', 'chip'),
    ('جدول لیگ برتر ایران ـ فصل ۲۰۲۶ ـ ۲۰۲۵', 'جدول لیگ برتر ایران ـ فصل ۲۰۲۶/۲۷', 'league heading'),
    ("me.players.length>=26", "me.players.length>=40", 'pack guard'),
]:
    replace_once(old, new, lab)

# 7) hero + footer texts
replace_once('⚽ فصل ۲۰۲۶ ـ ۲۰۲۵ | لیگ برتر ایران', '⚽ فصل ۲۰۲۶/۲۷ | لیگ برتر ایران ـ ۱۸ تیم', 'hero badge')
replace_once('چهره‌های بازیکنان به‌صورت گرافیکی و منحصربه‌فرد برای هر بازیکن ساخته شده‌اند. بازی در مرورگر شما ذخیره می‌شود.',
             '📊 اطلاعات واقعی تیم‌ها و بازیکنان (لوگو، عکس بازیکن، سن، قد، پای تخصصی و آمار فصل لیگ برتر) از فوتبال ۱۱ ـ فصل ۲۰۲۶/۲۷، تا هفتهٔ هفدهم لیگ، به‌روز شده است. اگر عکسی بارگذاری نشود، چهرهٔ گرافیکی اختصاصی بازیکن نمایش داده می‌شود. بازی در مرورگر شما ذخیره می‌شود.',
             'footer note')

# 8) team picker meta: coach + real rank
replace_once("<div class=\"tmeta\">📍 ${t.city} | 🏟️ ورزشگاه ${t.stadium}<br>بودجهٔ شروع: ${fa(Math.round(150-t.rating*0.85))} میلیارد تومان</div>",
             "<div class=\"tmeta\">📍 ${t.city} | 🏟️ ${t.stadium} (${fa(t.capacity)} نفر)<br>👤 سرمربی: ${t.coach||'—'}<br>🏆 رتبهٔ واقعی لیگ: ${fa(t.realRank)} ـ ${fa(t.realPts)} امتیاز<br>بودجهٔ شروع: ${fa(Math.round(150-t.rating*0.85))} میلیارد تومان</div>",
             'picker meta')

# 9) player modal extra real info
replace_once("<div><span>👕 بازی‌ها</span><b>${fa(p.apps)}</b></div>",
             """<div><span>👕 بازی‌ها</span><b>${fa(p.apps)}</b></div>
        <div><span>📏 قد</span><b>${p.height?fa(p.height)+' سانتی‌متر':'—'}</b></div>
        <div><span>🦶 پای تخصصی</span><b>${p.foot||'—'}</b></div>
        <div><span>🎯 پست اصلی</span><b>${p.posFa||POS_FA[p.pos]}</b></div>
        <div><span>⏱️ دقایق بازی لیگ</span><b>${fa(p.minutes||0)} دقیقه</b></div>
        <div><span>🟨 کارت زرد / 🟥 قرمز</span><b>${fa(p.yellows||0)} / ${fa(p.reds||0)}</b></div>""",
             'modal real info')

# 10) dashboard finance: coach + stadium
replace_once("<div><span>📅 فصل</span><b>فصل ${fa(S.season)}</b></div>",
             """<div><span>📅 فصل</span><b>فصل ${fa(S.season)}</b></div>
   <div><span>👤 سرمربی</span><b>${me.coach||'—'}</b></div>
   <div><span>🏟️ ورزشگاه</span><b>${me.stadium||'—'} (${fa(me.capacity||0)} نفر)</b></div>""",
             'finance coach')

# 11) initial news source note
replace_once("news:[{txt:`🔥 دوران مربیگری در ${TEAMS_DATA[teamIdx].name} شروع شد! هواداران منتظر قهرمانی‌اند.`,week:1}],",
             "news:[{txt:`🔥 دوران مربیگری در ${TEAMS_DATA[teamIdx].name} شروع شد! هواداران منتظر قهرمانی‌اند.`,week:1},{txt:'📊 اطلاعات تیم‌ها و بازیکنان (لوگو، عکس، سن، قد، پای تخصصی و آمار واقعی فصل) از فوتبال ۱۱ ـ فصل ۲۰۲۶/۲۷ به‌روز شده است.',week:1}],",
             'news source')

# 12) minutes increment in matches
replace_once("M.myXI.forEach(p=>{p.apps++;p.fitness=clamp(p.fitness-rnd(8,15),5,100)});",
             "M.myXI.forEach(p=>{p.apps++;p.minutes=(p.minutes||0)+90;p.fitness=clamp(p.fitness-rnd(8,15),5,100)});", 'my minutes')
replace_once("M.opXI.forEach(p=>{p.apps++;p.fitness=clamp(p.fitness-rnd(8,15),5,100)});",
             "M.opXI.forEach(p=>{p.apps++;p.minutes=(p.minutes||0)+90;p.fitness=clamp(p.fitness-rnd(8,15),5,100)});", 'op minutes')
replace_once("const diff=(h.rating-a.rating)/10;",
             "const diff=(h.rating-a.rating)/10;\n   [h,a].forEach(tm=>bestXI(tm,'4-3-3').forEach(p=>{p.apps++;p.minutes=(p.minutes||0)+90}));", 'ai minutes')

open(HTML, 'w', encoding='utf-8').write(html)
print(f'done: {orig_len//1024}KB -> {len(html)//1024}KB')
