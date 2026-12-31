// Run with: node --test tests/match-engine.test.cjs (no dependencies needed).
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const html=fs.readFileSync(require('node:path').join(__dirname,'../FCX_Manager.html'),'utf8');
const script=html.split('<script>')[1].split('</script>')[0];
const source=script.slice(script.indexOf('function createMatchEngine('),script.indexOf('/* Adapter:'));
// Shared stadium drawing helpers (used by both the match and the stadium page) live above the engine.
const drawSource=script.slice(script.indexOf('const GOAL_HALF_WIDTH='),script.indexOf('function createMatchEngine('));
const formation=[[4,34],[22,10],[18,26],[18,42],[22,58],[42,20],[38,34],[42,48],[62,12],[66,34],[62,56]];
function fixture(seed=1,kickoff=0){
 let value=seed;
 const math=Object.create(Math);
 math.random=()=>{value=(Math.imul(value,1664525)+1013904223)>>>0;return value/4294967296};
 const context=vm.createContext({Math:math,stadiumArtwork:{complete:false,naturalWidth:0}});
 vm.runInContext(drawSource+'\n'+source,context);
 const lineups=[0,1].map(t=>formation.map((_,i)=>({id:t*100+i,num:i===9?99:i+1,name:`Player ${t}-${i}`,rating:75,st:{pac:75,pas:75,sho:75,def:75,dri:75}})));
 const goals=[],cards=[],logs=[],controls={men:0,prs:1,sty:0};
 const drawing=new Proxy({},{get:(_,key)=>key==='createRadialGradient'||key==='createLinearGradient'?()=>({addColorStop(){}}):key==='measureText'?text=>({width:String(text).length*.55}):()=>{},set:()=>true});
 const engine=context.createMatchEngine({canvas:{getContext:()=>drawing},names:['Home','Away'],colors:['#ff0','#f00'],lineups,kickoff,
  formation:()=>formation,controls:id=>controls[id],onGoal:(...args)=>goals.push(args),onCard:(...args)=>cards.push(args),onLog:(...args)=>logs.push(args)});
 return {engine,goals,cards,logs,controls,lineups};
}
function run(engine){
 let ticks=0;
 while(!engine.state.done&&ticks++<60000)engine.step(.04);
 assert.ok(engine.state.done,'fixture must finish without falling back to the removed engine');
 return ticks;
}
test('the entire application script parses; old gameplay and replay controls are removed',()=>{
 new vm.Script(script);
 assert.doesNotMatch(script,/function (fastSimMinute|engineDecision|buildEnts|processChance|playReplay)\(/);
 assert.match(html,/<canvas id="matchCanvas" width="1600" height="1000"/);
 assert.doesNotMatch(html,/<[^>]+id="(matchPitch|replayBtn|hlBtn)"/);
});
test('lineups, attributes and kickoff come from the club fixture',()=>{
 const {engine,lineups}=fixture(2,1);
 assert.equal(engine.players.length,22);
 assert.equal(engine.players[0].record,lineups[0][0]);
 assert.equal(engine.players[0].pas,.75);
 assert.equal(engine.players[9].n,99,'use the squad number, not the lineup index');
 assert.equal(engine.state.dead.p.t,1);
 engine.draw();
});
test('substitution preserves the on-field player object and ball references',()=>{
 const {engine}=fixture();
 const player=engine.players[2],x=player.x,y=player.y;
 engine.ball.owner=player;player.from=engine.players[1];player.yc=1;
 const replacement={id:500,num:74,rating:88,st:{pac:90,pas:88,sho:85,def:82,dri:87}};
 assert.equal(engine.substitute(player.record.id,replacement),true);
 assert.equal(engine.ball.owner,player);
 assert.equal(player.record,replacement);
 assert.deepEqual([player.x,player.y],[x,y]);
 assert.equal(player.from,null);assert.equal(player.yc,0);assert.equal(player.pas,.88);assert.equal(player.n,74);
 player.off=true;
 assert.equal(engine.substitute(replacement.id,{id:501}),false);
});
test('live formation updates base positions without resetting the fixture',()=>{
 const {engine}=fixture();
 const player=engine.players[1],before=player.x;
 // Same array is returned by formation(), so changing it is a live tactical update.
 const saved=formation[1];formation[1]=[30,15];
 engine.setFormation(0);
 assert.deepEqual(Array.from(player.f),[30,15]);assert.equal(player.x,before);
 formation[1]=saved;
});
test('second-half kickoff belongs to the other team for both home and away fixtures',()=>{
 for(const kickoff of [0,1]){
  const {engine}=fixture(2,kickoff);
  engine.state.time=2700;engine.state.dead=null;engine.step(.04);
  assert.equal(engine.state.dead.type,'half');
  for(let i=0;i<80&&engine.state.half===1;i++)engine.step(.04);
  assert.equal(engine.state.half,2);assert.equal(engine.state.dead.p.t,1-kickoff);
 }
});
test('a real goal crossing emits a single result event with the real scorer',()=>{
 const {engine,goals}=fixture();
 const shooter=engine.players[9];engine.state.dead=null;
 Object.assign(engine.ball,{x:104.99,y:34,z:0,vz:0,vx:30,vy:0,last:shooter,owner:null,shot:shooter});
 engine.step(.04);
 assert.equal(engine.state.score[0],1);assert.equal(goals.length,1);
 assert.equal(goals[0][1].record,shooter.record);assert.equal(goals[0][3],false);
 for(let i=0;i<10;i++)engine.step(.04);
 assert.equal(goals.length,1);
});
test('own goals count for the opposite side without an assist',()=>{
 const {engine,goals}=fixture();
 const defender=engine.players[11];engine.state.dead=null;
 Object.assign(engine.ball,{x:104.99,y:34,z:0,vz:0,vx:30,vy:0,last:defender,owner:null,shot:null});
 engine.step(.04);
 assert.equal(engine.state.score[0],1);assert.equal(goals.length,1);
 assert.equal(goals[0][3],true);assert.equal(goals[0][2],null);
});
test('full fixtures complete, switch ends and retain internally consistent statistics',()=>{
 for(const seed of [1,7,42,199]){
  const {engine,goals,logs}=fixture(seed,seed%2);
  run(engine);engine.draw();
  assert.equal(engine.state.half,2);assert.ok(engine.state.time>=5400);
  assert.equal(engine.state.score[0]+engine.state.score[1],goals.length);
  assert.ok(logs.some(([s])=>s==='پایان نیمه اول'));
  for(let t=0;t<2;t++){
   assert.ok(engine.state.on[t]<=engine.state.sh[t]);
   assert.ok(engine.state.pc[t]<=engine.state.pa[t]);
   assert.ok(Number.isFinite(engine.state.xg[t]));
  }
  assert.ok(engine.players.every(p=>Number.isFinite(p.x)&&Number.isFinite(p.y)));
  const score=engine.state.score.join(',');engine.step(1);assert.equal(engine.state.score.join(','),score);
 }
});
test('fixed-step live and skip execution produce identical results',()=>{
 const a=fixture(123),b=fixture(123);
 run(a.engine);
 // Like skipMatch(), run the same steps in batches rather than a second simulator.
 while(!b.engine.state.done)for(let i=0;i<1500&&!b.engine.state.done;i++)b.engine.step(.04);
 for(const key of ['score','sh','on','pa','pc','cor','fl','ofs'])assert.deepEqual(Array.from(a.engine.state[key]),Array.from(b.engine.state[key]));
});

test('wider rendered goals and physical goal detection agree',()=>{
 const {engine,goals}=fixture();engine.state.dead=null;
 Object.assign(engine.ball,{x:104.99,y:37.8,z:0,vz:0,vx:30,vy:0,last:engine.players[9],owner:null,shot:engine.players[9]});
 engine.step(.04);assert.equal(goals.length,1,'a shot inside the enlarged goal counts');
});
test('home and away scores bind to separate RTL team-aligned elements',()=>{
 const nodes=new Map();
 const get=id=>{if(!nodes.has(id))nodes.set(id,{textContent:'',style:{},setAttribute(k,v){this[k]=v}});return nodes.get(id)};
 const stats={possSecMe:4,possSecOpp:6,shotsMe:2,shotsOpp:1,onMe:1,onOp:0,cornersMe:0,cornersOpp:0,foulsMe:0,foulsOpp:0,passesMe:2,passesOkMe:1,passesOpp:3,passesOkOpp:2,xgMe:.5,xgOpp:.1,yMe:0,yOp:0,rMe:0,rOp:0,savesMe:0,savesOpp:0};
 const context=vm.createContext({$:get,document:{getElementById:get},fa:String,clamp:(v,a,b)=>Math.max(a,Math.min(b,v)),teamById:id=>({name:id===1?'Home':'Away'}),fmtClock:()=> '10:00'});
 vm.runInContext(script.slice(script.indexOf('function updateScoreboard('),script.indexOf('function fmtMin(')),context);
 for(const homeIsMe of [true,false]){
  context.M={homeIsMe,myGoals:3,opGoals:1,fx:{home:1,away:2},stats,mom:0};
  context.updateScoreboard();
  assert.equal(get('sbHomeGoals').textContent,homeIsMe?'3':'1');
  assert.equal(get('sbAwayGoals').textContent,homeIsMe?'1':'3');
  assert.match(get('sbScore')['aria-label'],homeIsMe?/Home 3، Away 1/:/Home 1، Away 3/);
 }
});
test('photo headers only use local artwork and the squad header stays photo free',()=>{
 for(const id of ['formation','career','shop']){
  const section=html.slice(html.indexOf(`id="sec-${id}"`)).split('</section>')[0];
  const image=section.match(/class="sectionVisual[^]*?<img src="([^"]+)"/);
  assert.ok(image,`${id} needs its own photographic header`);
  assert.ok(fs.existsSync(require('node:path').join(__dirname,'..',image[1])));
 }
 // The squad header drops the AI-made backdrop on purpose: the player photos stay.
 const squad=html.slice(html.indexOf('id="sec-squad"')).split('</section>')[0];
 assert.match(squad,/class="sectionVisual noPhoto"/);
 assert.doesNotMatch(squad,/class="sectionVisual[^]*?<img src="assets\/images\/[^"]+"/);
});

test('transfers market background uses the new high quality artwork',()=>{
 assert.ok(!html.includes("url('assets/images/transfer-market-bg.jpg')"),'the oversized market photo must be gone');
 const rule=html.slice(html.lastIndexOf('#sec-transfers.marketPage{background')).split('}')[0];
 assert.ok(rule.includes("url('assets/images/transfer-market-bg-v2.jpg')"),'the market page needs the new artwork');
 assert.ok(rule.includes('linear-gradient'),'the artwork needs a dark readability overlay');
 assert.ok(fs.existsSync(require('node:path').join(__dirname,'../assets/images/transfer-market-bg-v2.jpg')),'the new market artwork must exist');
});

test('cards of 90+ players render on a purple background and 98+ are legendary red',()=>{
 assert.match(script,/function tierClass\(r\)\{return r>=98\?'tierLegend':r>=90\?'tierIcon'/);
 const iconRule=html.slice(html.lastIndexOf('.pcard.tierIcon{')).split('}')[0];
 assert.ok(/8b5cf6|7c3aed|6d28d9|5b21b6|9333ea|a78bfa/i.test(iconRule),'tierIcon must be a purple gradient');
 const legendRule=html.slice(html.lastIndexOf('.pcard.tierLegend{')).split('}')[0];
 assert.ok(/f43f5e|b91c1c|e11d48|dc2626|ef4444/i.test(legendRule),'tierLegend must be a red gradient');
 assert.match(script,/TIER_NAME=\{tierLegend:'LEGENDARY'/);
 // 98 and above is legendary, 90-97 stays on the purple icon tier.
 const tier=script.slice(script.indexOf('function tierClass('),script.indexOf('const TIER_NAME='));
 const context=vm.createContext({});
 vm.runInContext(tier,context);
 const tierOf=r=>vm.runInContext(`tierClass(${r})`,context);
 assert.equal(tierOf(98),'tierLegend');
 assert.equal(tierOf(99),'tierLegend');
 assert.equal(tierOf(97),'tierIcon');
 assert.equal(tierOf(90),'tierIcon');
 assert.equal(tierOf(85),'tierElite');
});

test('players with a real photo show no generated viewbox behind the picture',()=>{
 const fn=script.slice(script.indexOf('function faceHTML('),script.indexOf('function tierClass('));
 assert.match(fn,/class="faceWrap photoFace"/);
 assert.match(fn,/class="fallbackFace"/);
 assert.match(fn,/onerror="this\.parentNode\.classList\.add\('noPhoto'\);this\.remove\(\)"/);
 // The generated avatar is only used as a fallback when the photo fails to load.
 const css=html.slice(html.lastIndexOf('.photoFace{')).split('}')[0];
 assert.match(css,/background:transparent/);
 assert.match(html,/\.photoFace \.fallbackFace\{display:none/);
 assert.match(html,/\.photoFace\.noPhoto \.fallbackFace\{display:block\}/);
});

test('the dashboard news shows the last four items and keeps at most twelve',()=>{
 assert.match(script,/const items=S\.news\.slice\(0,12\)/);
 const scroll=html.slice(html.lastIndexOf('#sec-dashboard .newsScroll{')).split('}')[0];
 assert.match(scroll,/min-height:0;max-height:none/,'the news window stretches with the column instead of being capped');
 assert.match(html,/\.newsScroll\{[^}]*overflow-y:auto/,'the rest of the news is reachable by scrolling');
 assert.match(html,/flex:1 1 0/,'the news card fills the column down to the next-match bottom');
});

test('the player placeholder is a transparent avatar instead of a question mark box',()=>{
 const fn=script.slice(script.indexOf('function faceHTML('),script.indexOf('function tierClass('));
 assert.doesNotMatch(fn,/mysteryFace/);
 assert.doesNotMatch(fn,/<\/text>/);
 assert.match(fn,/faceSVG\(p,team\)/);
});

test('every league club has a real home kit and away kit',()=>{
 const shorts=[...html.matchAll(/"short":"([A-Z]{3})"/g)].map(m=>m[1]);
 assert.ok(shorts.length>=18,`expected at least 18 clubs, found ${shorts.length}`);
 const kits=[...script.matchAll(/([A-Z]{3}):\{home:\['#[0-9a-f]{6}','#[0-9a-f]{6}'\],away:\['#[0-9a-f]{6}','#[0-9a-f]{6}'\]\}/gi)];
 assert.equal(kits.length,shorts.length,'every club needs exactly one kit entry');
 const kitCodes=kits.map(m=>m[1]);
 for(const code of shorts) assert.ok(kitCodes.includes(code),`${code} has no kit`);
 assert.match(script,/colors:\[myKit\.shirt,oppKit\.shirt\],kits:\[myKit,oppKit\]/);
 assert.doesNotMatch(script,/colors:\['#ffd23f','#e8453c'\]/);
 // Home and away strips must differ, and kitFor must return the right one for each side.
 const kitSrc=script.slice(script.indexOf('const KIT_DATA='),script.indexOf('const FORM_LINES='));
 const lumStart=script.indexOf('function hexLum(');
 const lumSrc=script.slice(lumStart,script.indexOf('\nfunction ',lumStart+10));
 const context=vm.createContext({});
 vm.runInContext(lumSrc+kitSrc,context);
 for(const code of shorts){
  const team={short:code,color:'#123456',color2:'#ffffff'};
  const home=vm.runInContext(`kitFor(${JSON.stringify(team)},true,0)`,context);
  const away=vm.runInContext(`kitFor(${JSON.stringify(team)},false,1)`,context);
  assert.notEqual(home.shirt,away.shirt,`${code} home and away strips must differ`);
  assert.match(home.shirt,/^#[0-9a-f]{6}$/);
  assert.ok(home.shorts&&home.socks&&home.gk,`${code} kit is missing shorts, socks or keeper strip`);
  assert.equal(typeof home.light,'boolean');
  assert.equal(typeof home.gkLight,'boolean');
 }
});

test('suggested formations sit below the pitch in a scrollable row',()=>{
 const row=html.slice(html.lastIndexOf('#tacticBtns{')).split('}')[0];
 assert.match(row,/flex-wrap:nowrap/,'the systems must stay on one row');
 assert.match(row,/overflow-x:auto/);
 const card=html.slice(html.lastIndexOf('#tacticBtns .tacCard{')).split('}')[0];
 const width=Number((card.match(/flex:0 0 (\d+)px/)||[])[1]);
 assert.ok(width>=70&&width<=100,`the system cards must stay small, found ${width}px`);
 assert.match(card,/width:\d+px/);
 // The dock belongs below the pitch and inside its column, so a narrow
 // pitch can scroll the systems instead of stretching the whole page.
 const section=html.slice(html.indexOf('id="sec-formation"')).split('<!-- CAREER -->')[0];
 assert.ok(section.indexOf('id="pitchEl"')<section.indexOf('id="tacticBtns"'),'the systems must sit below the pitch');
 assert.ok(section.indexOf('id="tacticBtns"')<section.indexOf('id="benchList"'),'the bench must remain below the systems');
 assert.match(section,/formationPitchColumn[\s\S]*id="tacticBtns"/);
});

test('the live match has a right column: intelligence on top, dugout below',()=>{
 const overlay=html.slice(html.indexOf('id="matchOverlay"')).split('<!-- The report is outside')[0];
 const side=overlay.slice(overlay.indexOf('<div class="sideColumn">'));
 const insightsAt=side.indexOf('class="matchInsights"');
 const dugoutAt=side.indexOf('class="managerConsole compactDugout"');
 assert.ok(insightsAt>0&&dugoutAt>insightsAt,'MATCH INTELLIGENCE has to sit above THE DUGOUT');
 assert.match(side,/MATCH INTELLIGENCE/);
 assert.match(side,/THE DUGOUT/);
 // the stage keeps the pitch and the side column side by side
 assert.match(html,/\.matchStage\{grid-template-columns:340px minmax\(0,1fr\);align-items:stretch\}/);
 // the intelligence panel hugs its content, the dugout sticks right below it
 assert.match(html,/\.matchStage>\.sideColumn\{grid-column:1;grid-row:1;display:grid;grid-template-rows:auto minmax\(0,1fr\)/);
 // …and they collapse to one column on small screens.
 assert.match(html,/@media\(max-width:960px\)\{\s*\.matchStage\{grid-template-columns:minmax\(0,1fr\)\}/);
});

test('the commentary shows the last three lines and scrolls for the rest',()=>{
 const rule=html.slice(html.lastIndexOf('#matchOverlay .sideColumn .matchInsights .commentary{')).split('}')[0];
 assert.match(rule,/height:1\d\dpx/,'the commentary window must stay short');
 assert.match(rule,/overflow-y:auto/);
 assert.match(rule,/flex:0 0 auto/,'it must not stretch over the dugout');
 // the feed keeps every line and always shows the newest one
 assert.match(script,/feed\.appendChild\(d\);feed\.scrollTop=feed\.scrollHeight;/);
});

test('the dugout and the intelligence panel have the same width',()=>{
 const insights=html.slice(html.lastIndexOf('#matchOverlay .sideColumn .matchInsights{')).split('}')[0];
 const dugout=html.slice(html.lastIndexOf('#matchOverlay .compactDugout{')).split('}')[0];
 const pad=r=>(r.match(/padding:([^;]+);/)||[])[1];
 assert.equal(pad(insights),pad(dugout),'both right hand panels need the same padding');
 assert.match(insights,/border-radius:14px!important/);
 assert.match(dugout,/border-radius:14px!important/);
});

test('the scoreboard is exactly as wide as the stadium',()=>{
 const overlay=html.slice(html.indexOf('id="matchOverlay"')).split('<!-- The report is outside')[0];
 const stage=overlay.slice(overlay.indexOf('<div class="matchStage">'));
 const main=stage.slice(stage.indexOf('<div class="stageMain">'));
 assert.ok(main.indexOf('class="scoreboard"')>0,'the scoreboard belongs to the stadium column');
 const rule=html.slice(html.lastIndexOf('#matchOverlay .scoreboard{width:')).split('}')[0];
 const frame=html.slice(html.lastIndexOf('#stadiumFrame.stadiumFrame{width:')).split('}')[0];
 const widthOf=r=>(r.match(/width:([^;]+);/)||[])[1];
 assert.equal(widthOf(rule),widthOf(frame),'scoreboard and stadium must share the same width');
});

test('the match view drops the zoom and cinematic buttons and the stadium labels',()=>{
 assert.doesNotMatch(html,/id="pitchZoomBtn"/);
 assert.doesNotMatch(html,/id="stadiumFocusBtn"/);
 assert.doesNotMatch(html,/togglePitchZoom|toggleStadiumFocus/);
 assert.doesNotMatch(html,/id="liveStadiumName"/);
 assert.doesNotMatch(html,/id="liveMatchHalf"/);
 assert.doesNotMatch(html,/focusMode|classList\.toggle\('zoomed'\)/);
 // the player names button now lives in the broadcast bar next to the sound toggle
 const bar=html.slice(html.indexOf('class="speedRow"'),html.indexOf('class="matchActions"'));
 assert.match(bar,/id="namesBtn"/);
 assert.match(bar,/id="soundBtn"/);
});

test('a goal is shouted in Persian',()=>{
 assert.match(html,/<div class="goalBig hidden" id="goalBig" aria-hidden="true">گلللل!<\/div>/);
 assert.match(html,/<span class="goalEyebrow">گل<\/span>/);
 assert.match(html,/\.goalBig\{[^}]*direction:rtl/);
});

test('the full time report keeps the crests and the score fixed above a scrolling report',()=>{
 const dialog=html.slice(html.indexOf('<dialog id="fullTimeModal"')).split('</dialog>')[0];
 const header=dialog.slice(dialog.indexOf('<header class="fullTimeHeader">'),dialog.indexOf('<div class="fullTimeBody"'));
 assert.match(header,/id="fullTimeHero"/,'the crests and the score belong to the fixed header');
 assert.match(header,/class="fullTimeHeadRow"/);
 assert.doesNotMatch(header,/ftTm/,'no team crest may stay inside the scrolling body');
 // the hero is filled from the match data instead of the body markup
 assert.match(script,/\$\('fullTimeHero'\)\.innerHTML=/);
 const body=dialog.slice(dialog.indexOf('<div class="fullTimeBody"'));
 assert.doesNotMatch(body,/ftHero/);
 // the header does not scroll, the body does
 assert.match(html,/\.fullTimeHeader\{[^}]*flex-shrink:0/);
 assert.match(html,/\.fullTimeBody\{[^}]*overflow-y:auto/);
});

test('the stadium customisation uses button groups instead of dropdowns',()=>{
 const section=html.slice(html.indexOf('id="sec-stadium"')).split('</section>')[0];
 assert.doesNotMatch(section,/<select[^>]+id="(seatSel|pitchCondSel|crowdSel)"/);
 for(const id of ['seatBtns','pitchCondBtns','crowdBtns','themeBtns','patternBtns','netBtns']){
  assert.match(section,new RegExp(`id="${id}"`),`${id} panel is missing`);
 }
});

test('the dashboard keeps the team status short and gives the club news the room',()=>{
 const status=html.slice(html.lastIndexOf('#sec-dashboard .statusCard{')).split('}')[0];
 assert.match(status,/flex:0 0 auto/);
 const news=html.slice(html.lastIndexOf('#sec-dashboard .newsCard{')).split('}')[0];
 assert.match(news,/flex:1 1 0/,'the news panel stretches to the bottom of the next-match card even when empty');
 assert.match(html,/class="newsScroll" id="newsList"/);
});

test('formation labels retain their separators when localized to Persian',()=>{
 const declaration=script.match(/^const fa=.*;$/m)[0];
 const context=vm.createContext({});vm.runInContext(declaration,context);
 assert.equal(vm.runInContext("fa('4-2-3-1')",context),'۴-۲-۳-۱');
 assert.equal(vm.runInContext('fa(99)',context),'۹۹');
});

function fullTimeContext(){
 const controls=[{disabled:false},{disabled:false},{disabled:false}],classes=new Set();
 const pill={innerHTML:''},overlay={inert:false,classList:{toggle(name,on){if(on)classes.add(name);else classes.delete(name)}},setAttribute(name,v){this[name]=v},querySelectorAll:()=>controls,querySelector:()=>pill};
 const nodes={matchOverlay:overlay,endMatchBtn:{disabled:false},fullTimeOutcome:{dataset:{}},fullTimeBody:{scrollTop:25},fullTimeTitle:{focus(){this.focused=true}},fullTimeModal:{open:false,shows:0,showModal(){this.open=true;this.shows++}}};
 const context=vm.createContext({$:id=>nodes[id],M:{finished:false}});
 vm.runInContext(script.slice(script.indexOf('function setMatchControlsLocked('),script.indexOf('function showFullTimeStats(')),context);
 return {context,nodes,controls,classes};
}
test('full-time locks all match controls but not the separate Continue button',()=>{
 const {context,nodes,controls,classes}=fullTimeContext();context.setMatchControlsLocked(true);
 assert.equal(nodes.matchOverlay.inert,true);assert.ok(controls.every(c=>c.disabled));
 assert.ok(classes.has('isFinished'));assert.equal(nodes.endMatchBtn.disabled,false);
 context.setMatchControlsLocked(false);
 assert.equal(nodes.matchOverlay.inert,false);assert.ok(controls.every(c=>!c.disabled));assert.equal(classes.has('isFinished'),false);
});
test('the report opens only for completed fixtures, with focus and no duplicate dialogs',()=>{
 const {context,nodes}=fullTimeContext();context.openFullTimeReport('win');
 assert.equal(nodes.fullTimeModal.open,false);
 context.M.finished=true;context.openFullTimeReport('win');context.openFullTimeReport('win');
 assert.equal(nodes.fullTimeModal.open,true);assert.equal(nodes.fullTimeModal.shows,1);
 assert.equal(nodes.fullTimeBody.scrollTop,0);assert.equal(nodes.fullTimeTitle.focused,true);
 assert.equal(nodes.fullTimeOutcome.dataset.result,'win');
});
test('Continue returns to the dashboard and advances a league week only once',()=>{
 const calls=[],nodes={fullTimeModal:{open:true,close(){this.open=false}},goalCelebration:{classList:{add(){}}},matchOverlay:{classList:{add(){}}}};
 const context=vm.createContext({M:{finished:true,fx:{cup:false}},S:{week:1,trainingsThisWeek:2},$:id=>nodes[id],clearTimeout(){},setMatchControlsLocked(){},document:{body:{style:{}},querySelector:()=>({focus(){}})},totalRounds:()=>34,showSection:id=>calls.push(id),renderAll:()=>calls.push('render'),addNews(){},toast(){},fa:String});
 vm.runInContext(script.slice(script.indexOf('function closeMatch('),script.indexOf('function openSeasonEnd(')),context);
 context.closeMatch();context.closeMatch();
 assert.equal(context.S.week,2);assert.equal(context.M,null);assert.equal(nodes.fullTimeModal.open,false);
 assert.deepEqual(calls,['dashboard','render']);
});
