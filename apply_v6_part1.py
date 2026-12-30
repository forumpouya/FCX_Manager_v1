#!/usr/bin/env python3
"""V6 part1: Vazirmatn font embed, graphics/animation CSS, HTML for all remaining systems."""
import base64
HTML = '/home/user/football-manager-iran.html'
html = open(HTML, encoding='utf-8').read()
orig = len(html)

def rep(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        print(f'!! {label}: {n} occurrences')
    html = html.replace(old, new, 1)

# ---------- font embed ----------
font_css = []
for w in (400, 500, 700, 900):
    data = open(f'/tmp/fonts/arabic-{w}.woff2', 'rb').read()
    b64 = base64.b64encode(data).decode()
    font_css.append(f"@font-face{{font-family:'Vazirmatn';src:url(data:font/woff2;base64,{b64}) format('woff2');font-weight:{w};font-display:swap}}")
FONT_CSS = '\n'.join(font_css)
print('font css bytes:', len(FONT_CSS))
rep('<style>', '<style>\n' + FONT_CSS, 'font embed')

CSS6 = """
/* --- v6 graphics & animation --- */
body{font-family:'Vazirmatn','Tahoma',sans-serif!important}
input,button,select,textarea{font-family:inherit}
.page.active{animation:pageIn .45s ease}
@keyframes pageIn{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
.btn{position:relative;overflow:hidden}
.btn::after{content:'';position:absolute;top:0;left:-90%;width:45%;height:100%;background:linear-gradient(100deg,transparent,rgba(255,255,255,.28),transparent);transform:skewX(-20deg);transition:left .55s ease;pointer-events:none}
.btn:hover::after{left:130%}
.navBtn{transition:all .25s ease}
.navBtn.active{box-shadow:0 0 0 1px rgba(245,197,66,.55),0 6px 18px rgba(245,197,66,.18)}
#matchPitch::before{content:'';position:absolute;inset:0;background:linear-gradient(115deg,transparent 32%,rgba(255,255,255,.08) 48%,transparent 62%);background-size:260% 100%;animation:sheenMove 8s linear infinite;pointer-events:none;z-index:1}
@keyframes sheenMove{from{background-position:130% 0}to{background-position:-130% 0}}
.stadiumFrame.pitchBad #matchPitch::after{content:'';position:absolute;inset:0;background:radial-gradient(ellipse 90px 36px at 22% 30%,rgba(101,67,33,.35),transparent 70%),radial-gradient(ellipse 120px 44px at 68% 62%,rgba(101,67,33,.30),transparent 70%),radial-gradient(ellipse 70px 30px at 45% 82%,rgba(101,67,33,.28),transparent 70%);pointer-events:none;z-index:1}
.stadiumFrame.crowdLow{background-size:17px 17px,23px 23px,100% 100%}
.stadiumFrame.crowdMed{background-size:11px 11px,15px 15px,100% 100%}
.stadiumFrame.crowdHigh{background-size:8px 8px,11px 11px,100% 100%}
.stadiumFrame.crowdFull{background-size:5.5px 5.5px,8px 8px,100% 100%}
.stadiumFrame.netCoarse .goalPost{background:repeating-linear-gradient(0deg,rgba(255,255,255,.55) 0 7px,rgba(255,255,255,.06) 7px 15px)!important}
.stadiumFrame.netNone .goalPost{background:#fff!important}
.ballTrail{position:absolute;width:13px;height:13px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.85),transparent 70%);transform:translate(-50%,-50%);pointer-events:none;z-index:7;animation:trailFade .5s ease-out forwards}
@keyframes trailFade{to{opacity:0;transform:translate(-50%,-50%) scale(.25)}}
.mToken.spriteTok{width:36px;height:44px;border:none;background:transparent;box-shadow:none;overflow:visible;border-radius:0}
.spriteWrap{display:block;width:100%;height:100%;position:relative}
.spriteWrap svg{width:100%;height:100%;display:block;overflow:visible}
.spriteWrap.running{animation:bob .28s ease-in-out infinite alternate}
@keyframes bob{from{transform:translateY(0)}to{transform:translateY(-2.6px)}}
.sbScore{display:inline-block}
.sbScore.scorePop{animation:scorePop .7s ease}
@keyframes scorePop{35%{transform:scale(1.4);color:#2ee57a}}
#pitchEl{aspect-ratio:16/10!important}
#pitchEl .token{width:78px}
#pitchEl .faceBox{width:44px;height:44px}
.netBtn.on{background:var(--gold)!important;color:#231a02!important;border-color:var(--gold)!important}
.achDone{border-color:rgba(46,229,122,.5)!important;background:rgba(46,229,122,.08)}
.achLocked{opacity:.45}
"""
rep('@media(max-width:960px){', CSS6 + '\n@media(max-width:960px){', 'CSS v6')

# ---------- HTML: career nav + section ----------
rep("""<button class="navBtn" data-sec="fixtures" onclick="showSection('fixtures',this)">📅 برنامهٔ مسابقات</button>""",
    """<button class="navBtn" data-sec="fixtures" onclick="showSection('fixtures',this)">📅 برنامهٔ مسابقات</button>
    <button class="navBtn" data-sec="career" onclick="showSection('career',this)">👑 کارنامهٔ مربی</button>""", 'career nav')
rep('fixtures:\'📅 برنامهٔ مسابقات\'};', "fixtures:'📅 برنامهٔ مسابقات',career:'👑 کارنامهٔ مربی'};", 'page title career')
rep(" if(sec==='fixtures')renderFixtures();",
    " if(sec==='fixtures')renderFixtures();\n if(sec==='career')renderCareer();", 'showSection career hook')
CAREER_HTML = """    <!-- CAREER -->
    <section id="sec-career" class="page">
      <div class="card"><h3>👤 کارنامهٔ مربیگری</h3><div id="careerInfo"></div></div>
      <div class="card" style="margin-top:16px"><h3>🏅 افتخارات و دستاوردها</h3><div id="achieveList"></div></div>
      <div class="card" style="margin-top:16px"><h3>🗂️ تاریخچهٔ جام‌ها و فصل‌ها</h3><div id="careerHistory"></div></div>
    </section>

    <!-- TRANSFERS -->"""
rep('    <!-- TRANSFERS -->', CAREER_HTML, 'career section')

# dashboard assist/clean lists
rep('<div class="card"><h3>⚽ آقای گل‌های لیگ</h3><div id="scorerList"></div></div>',
    """<div class="card"><h3>⚽ آقای گل‌های لیگ</h3><div id="scorerList"></div></div>
        <div class="card" style="margin-top:14px"><h3>🎯 آقای پاس گل‌های لیگ</h3><div id="assistList"></div></div>
        <div class="card" style="margin-top:14px"><h3>🧤 بهترین دروازه‌بان‌ها (کلین‌شیت)</h3><div id="cleanList"></div></div>""", 'dashboard assist/clean')

# custom club block on start screen
rep("""      <input id="managerName" class="inp" type="text" placeholder="مثلاً: علی کریمی" maxlength="28" style="flex:1;min-width:220px">
    </div>""",
    """      <input id="managerName" class="inp" type="text" placeholder="مثلاً: علی کریمی" maxlength="28" style="flex:1;min-width:220px">
    </div>
    <div class="card" style="margin-top:16px;text-align:right">
      <label style="display:flex;gap:9px;align-items:center;font-weight:bold;font-size:15px;cursor:pointer"><input type="checkbox" id="ccToggle" onchange="toggleCustomClub()" style="width:19px;height:19px"> 🏗️ ساخت باشگاه از صفر (به‌جای تیم انتخاب‌شده)</label>
      <div id="customClubFields" class="hidden" style="margin-top:13px">
        <div class="rowFlex">
          <input id="ccName" class="inp" type="text" placeholder="اسم باشگاه تو... مثلاً: ستارهٔ خزر" maxlength="26" style="flex:1;min-width:200px">
          <input id="ccCity" class="inp" type="text" placeholder="شهر باشگاه" maxlength="18" style="min-width:130px">
          <input id="ccStadium" class="inp" type="text" placeholder="اسم ورزشگاه" maxlength="26" style="flex:1;min-width:180px">
        </div>
        <div class="rowFlex" style="margin-top:10px;align-items:center">
          <span class="muted" style="font-size:13px;font-weight:bold">🎨 رنگ لباس اصلی:</span><input id="ccColor" type="color" value="#2277cc" style="width:44px;height:34px;border:none;background:none;cursor:pointer">
          <span class="muted" style="font-size:13px;font-weight:bold">رنگ دوم:</span><input id="ccColor2" type="color" value="#ffffff" style="width:44px;height:34px;border:none;background:none;cursor:pointer">
          <span class="muted" style="font-size:13px;font-weight:bold">💪 قدرت تیم:</span>
          <select id="ccStrength" class="inp" style="min-width:130px;padding:8px 10px"><option value="mid">متوسط</option><option value="strong">قوی</option><option value="weak">ضعیف</option></select>
        </div>
        <p class="muted" style="font-size:12.5px;margin-top:8px">باشگاه تو جایگزین تیم انتخاب‌شده از لیست می‌شود و ترکیبش از بازیکنان جدید ساخته می‌شود.</p>
      </div>
    </div>""", 'custom club block')

# match controls: highlights btn + extra tactical selects
rep('<span class="muted" style="font-size:12.5px">سرعت پخش زنده</span>',
    '<button class="speedBtn" id="hlBtn" onclick="toggleHighlights(this)">🎞 خلاصهٔ بازی</button><span class="muted" style="font-size:12.5px">سرعت پخش زنده</span>', 'highlights btn')
rep('<label> ↔️ عرض زمین<select class="inp tacSel" onchange="setTac(\'width\',this.value)"><option value="0">باریک</option><option value="1" selected>عادی</option><option value="2">عریض</option></select></label>',
    """<label> ↔️ عرض زمین<select class="inp tacSel" onchange="setTac('width',this.value)"><option value="0">باریک</option><option value="1" selected>عادی</option><option value="2">عریض</option></select></label>
          <label>🧭 جهت حمله‌سازی<select class="inp tacSel" onchange="setTac('buildup',this.value)"><option value="auto" selected>ترکیبی</option><option value="left">از چپ</option><option value="center">از مرکز</option><option value="right">از راست</option></select></label>
          <label>👥 یارگیری<select class="inp tacSel" onchange="setTac('marking',this.value)"><option value="0">منطقه‌ای</option><option value="1" selected>ترکیبی</option><option value="2">نفره (من‌تو‌من)</option></select></label>
          <label>⚽ سبک حمله<select class="inp tacSel" onchange="setTac('atstyle',this.value)"><option value="mix" selected>ترکیبی</option><option value="poss">مالکانه روی زمین</option><option value="direct">مستقیم و سریع</option><option value="cross">سانتر از کناره‌ها</option></select></label>
          <label>🩹 شدت تکل<select class="inp tacSel" onchange="setTac('tackle',this.value)"><option value="0">آرام و تمیز</option><option value="1" selected>عادی</option><option value="2">تهاجمی</option></select></label>""", 'extra tac selects')

# stadium extra controls (pitch condition, crowd, nets)
rep('<div class="shopGrid" id="stadiumShopGrid" style="margin-top:6px"></div>',
    """<div class="rowFlex" style="margin:10px 0;align-items:center;flex-wrap:wrap">
          <label class="muted" style="font-size:13px;font-weight:bold">🌱 وضعیت چمن:
            <select class="inp tacSel" id="pitchCondSel" onchange="setPitchCond(this.value)" style="min-width:130px"><option value="great">عالی</option><option value="ok" selected>خوب</option><option value="bad">نامناسب و گِلی</option></select></label>
          <label class="muted" style="font-size:13px;font-weight:bold">👥 تراکم تماشاگران:
            <select class="inp tacSel" id="crowdSel" onchange="setCrowd(this.value)" style="min-width:130px"><option value="crowdLow">کم</option><option value="crowdMed">متوسط</option><option value="crowdHigh" selected>زیاد</option><option value="crowdFull">استادیوم پر</option></select></label>
        </div>
        <div class="tacticBtns" id="netBtns" style="margin-bottom:12px">
          <span class="muted" style="font-size:13px;font-weight:bold;align-self:center">🥅 سبک تور دروازه:</span>
          <button class="netBtn tacticBtn on" data-net="netFine" onclick="setNetStyle('netFine')">تور ظریف</button>
          <button class="netBtn tacticBtn" data-net="netCoarse" onclick="setNetStyle('netCoarse')">تور درشت</button>
          <button class="netBtn tacticBtn" data-net="netNone" onclick="setNetStyle('netNone')">بدون تور (کلاسیک)</button>
        </div>
        <div class="shopGrid" id="stadiumShopGrid" style="margin-top:6px"></div>""", 'stadium v6 controls')

# staff + youth cards in shop section (after facilities card)
rep('<div class="card"><h3>🏗️ امکانات باشگاه</h3><div id="facilityList"></div></div>',
    """<div class="card"><h3>🏗️ امکانات باشگاه</h3><div id="facilityList"></div></div>
        <div class="card" style="margin-top:16px"><h3>🧑‍🏫 کادر فنی باشگاه</h3><p class="muted" style="font-size:13px;line-height:1.9;margin-bottom:10px">هر عضو کادر فنی حقوق هفتگی می‌گیرد ولی اثر واقعی دارد: مربی تمرین، تمرین‌ها را قوی‌تر می‌کند؛ بدنساز، ریکاوری را بهتر می‌کند؛ مربی دروازه‌بان‌ها، واکنش گلرها را بالا می‌برد؛ آنالیزور، دفاع تیم را مقابل حریف تقویت می‌کند.</p><div id="staffList"></div></div>
        <div class="card" style="margin-top:16px"><h3>🎓 آکادمی جوانان</h3><div id="youthArea"></div></div>""", 'staff/youth cards')

open(HTML, 'w', encoding='utf-8').write(html)
print(f'done {orig//1024}KB -> {len(html)//1024}KB')
