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
test('all management sections include a local photographic header',()=>{
 for(const id of ['squad','formation','career','shop','league']){
  const section=html.slice(html.indexOf(`id="sec-${id}"`)).split('</section>')[0];
  const image=section.match(/class="sectionVisual[^]*?<img src="([^"]+)"/);
  assert.ok(image,`${id} needs its own photographic header`);
  assert.ok(fs.existsSync(require('node:path').join(__dirname,'..',image[1])));
 }
});

test('transfers market uses its photo as page background', ()=>{
 const css=html.slice(html.indexOf('#sec-transfers.marketPage')).split('}')[0];
 assert.ok(css.includes('assets/images/transfer-market-bg.jpg'));
 assert.ok(fs.existsSync(require('node:path').join(__dirname,'..','assets/images/transfer-market-bg.jpg')));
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
