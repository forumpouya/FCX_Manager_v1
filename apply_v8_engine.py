#!/usr/bin/env python3
"""V8: complete professional match-engine rewrite (possession phases, AI subs, fatigue, xG-2)."""
HTML = '/home/user/football-manager-iran.html'
html = open(HTML, encoding='utf-8').read()
orig = len(html)

def slice_replace(start_marker, end_marker, new_text, label):
    global html
    s = html.index(start_marker)
    e = html.index(end_marker, s)
    html = html[:s] + new_text + html[e:]
    print(f'slice: {label}')

def rep(old, new, label):
    global html
    n = html.count(old)
    if n != 1:
        print(f'!! {label}: {n} occurrences')
    html = html.replace(old, new, 1)

# ================= moveEnt: arrive easing + direction + stumble =================
slice_replace('function moveEnt(e,dt){', '\nfunction computeTargets()', """function moveEnt(e,dt){
 if(e.sentOff)return;
 const tx=e.tx==null?e.hx:e.tx,ty=e.ty==null?e.hy:e.ty;
 const dx=tx-e.x,dy=ty-e.y,d=Math.hypot(dx,dy);
 if(d<0.08){e.moving=false;return}
 let sp=entSpeed(e,e.sprint);
 if(e.stumbleUntil&&M.nowMs<e.stumbleUntil)sp*=0.42;
 const arriveF=clamp(d/7,0.32,1);
 const step=Math.min(d,sp*arriveF*dt);
 e.dirx=dx/d;e.diry=dy/d;
 e.x+=dx/d*step;e.y+=dy/d*step;e.moving=step>0.015;
}
""", 'moveEnt v8')

# ================= gainPossession: counter by space =================
slice_replace('function gainPossession(ent,side){', '\nfunction entSpeed', """function gainPossession(ent,side){
 if(!ent)return;
 M.poss=side;M.carrier=ent;M.ballMode='carrier';M.ballTargetEnt=null;M.pendingHeader=null;M.lastPasser=null;M.phase='play';
 M.bigChanceFor=null;M.assistType=null;
 const att=attDir(side);
 const prog=att>0?ent.x-50:50-ent.x;
 const nearOpp=entsOf(otherSide(side)).filter(e=>!e.sentOff&&dist2(e,ent)<300).length;
 if(prog<-8&&nearOpp<=3){M.counterT=4.2;M.counterSide=side}
 else if(prog<-25){M.counterT=1.6;M.counterSide=side}
}
""", 'gainPossession v8')

# ================= computeTargets: professional team shape =================
slice_replace('function computeTargets(){', '\nfunction phaseTargets()', """function computeTargets(){
 const ball=M.ball,now=M.nowMs||0;
 ['me','opp'].forEach(side=>{
  const att=attDir(side),tac=side==='me'?M.tac:M.opTac;
  const has=M.poss===side;
  const ballProg=att>0?(ball.x-50)/50:(50-ball.x)/50; // -1 own box ... +1 opp goal
  const widthF=[0.8,1,1.2][tac.width];
  const list=entsOf(side),oppList=entsOf(otherSide(side));
  const oppDF=oppList.filter(e=>!e.sentOff&&e.p.pos==='DF').map(e=>e.x);
  const oppLine=oppDF.length?(att>0?Math.max(...oppDF):Math.min(...oppDF)):(att>0?74:26);
  // pressing trigger set
  const pressSet=new Set();
  if(M.poss&&M.poss!==side&&M.carrier&&M.ballMode==='carrier'){
    const nPress=tac.press===2?3:tac.press===1?2:(ballProg<-0.35?2:1);
    list.filter(e=>!e.sentOff&&e.p.pos!=='GK').slice().sort((a,b)=>dist2(a,M.carrier)-dist2(b,M.carrier)).slice(0,nPress).forEach(e=>pressSet.add(e));
  }
  // loose-ball chasers (nearest 2 per team)
  const looseSet=new Set();
  if(M.ballMode==='loose'){
    list.filter(e=>!e.sentOff&&e.p.pos!=='GK').slice().sort((a,b)=>dist2(a,ball)-dist2(b,ball)).slice(0,2).forEach(e=>looseSet.add(e));
  }
  list.forEach(e=>{
    e.sprint=false;
    if(e.sentOff){e.tx=side==='me'?3:97;e.ty=6;return}
    const burst=(M.burstSide===side&&M.burstUntil&&now<M.burstUntil&&M.carrier===e);
    if(e.p.pos==='GK'){
      const sweeper=ballProg<-0.55;
      e.tx=clamp(goalXOwn(side)+att*(sweeper?13:3.5),2,98);
      e.ty=clamp(50+(ball.y-50)*(ballProg<-0.2?0.45:0.62),24,76);
      if(ballProg>0.45)e.tx=goalXOwn(side)+att*2;
      return;
    }
    if(M.carrier===e&&M.ballMode==='carrier'){
      // channel discipline: drift central late, stay wide early if winger
      let chY=e.hy+(50-e.hy)*clamp(ballProg,0,1)*0.55;
      if(M.counterT>0&&M.counterSide===side)chY=50+(chY-50)*0.7;
      const aheadL={x:clamp(e.x+att*13,4,96),y:e.y-13},aheadR={x:clamp(e.x+att*13,4,96),y:e.y+13};
      let nearD=null,ndD=1e9;oppList.forEach(d=>{if(!d.sentOff){const dd=dist2(d,e);if(dd<ndD){ndD=dd;nearD=d}}});
      const lane=(nearD&&dist2(nearD,aheadL)<dist2(nearD,aheadR))?aheadR:aheadL;
      e.tx=clamp(goalXAtt(side)-att*5,4,96);
      e.ty=clamp(e.y+(lane.y-e.y)*0.32+(chY-e.y)*0.22,6,94);
      if(nearD&&ndD<220)e.ty+=e.y<nearD.y?-6:6;
      e.sprint=burst||(nearD&&ndD<130)||(M.counterT>0&&M.counterSide===side);
      return;
    }
    if(pressSet.has(e)){
      const fromGoal=att>0?M.carrier.x-100:100-M.carrier.x;
      e.tx=clamp(M.carrier.x-att*1.2,3,97);e.ty=clamp(M.carrier.y,4,96);e.sprint=true;
      return;
    }
    if(M.ballMode==='pass'&&M.ballTargetEnt===e&&M.ballTarget){e.tx=clamp(M.ballTarget.x,3,97);e.ty=clamp(M.ballTarget.y,4,96);e.sprint=true;return}
    if(looseSet.has(e)){e.tx=ball.x;e.ty=ball.y;e.sprint=dist2(e,ball)>60;return}
    // forward run behind the defensive line (timed, occasional)
    if(has&&e.p.pos!=='GK'&&ballProg>-0.25){
      if(now>(e.nextRun||0)&&Math.random()<0.0035){e.runUntil=now+rnd(2000,3000);e.nextRun=now+rnd(7000,14000)}
      if(e.runUntil&&now<e.runUntil){
        e.tx=clamp(oppLine+att*7,4,96);
        e.ty=clamp(50+(e.hy-50)*0.72,16,84);
        e.sprint=true;return;
      }
    }
    // man-marking only in the final third (natural defensive transition)
    if(!has&&M.poss&&ballProg>0.3&&e.p.pos==='DF'){
      let nOpp=null,ndO=1e9;oppList.forEach(o=>{if(!o.sentOff&&o.p.pos!=='GK'){const dd=dist2(o,e);if(dd<ndO){ndO=dd;nOpp=o}}});
      if(nOpp&&ndO<400){e.tx=clamp(nOpp.x-att*1.8,3,97);e.ty=clamp(nOpp.y,4,96);e.sprint=ndO>90;return}
    }
    // base shape: shift with ball, compact without it
    let shiftX;
    if(has)shiftX=att*(2+Math.max(0,ballProg)*15+(ballProg<0?ballProg*7:0));
    else shiftX=att*(-5+ballProg*7+(e.p.pos==='DF'||e.p.pos==='MF'?(tac.line-1)*4.5:0));
    if(has&&e.p.pos==='FW')shiftX+=att*6;
    if(e.p.duty==='att')shiftX+=att*5;else if(e.p.duty==='def')shiftX-=att*5;
    if(!has&&e.p.pos==='DF'&&ballProg<-0.3)shiftX=att*clamp(Math.abs(shiftX),7,20)*(att>0?1:1);
    let tyBase=50+(e.hy-50)*widthF;
    if(!has)tyBase=ball.y+(tyBase-ball.y)*0.68; // squeeze toward ball side
    e.tx=clamp(e.hx+shiftX+Math.sin(now/900+e.seed*7)*1.1,3,97);
    e.ty=clamp(tyBase+Math.cos(now/1100+e.seed*5)*0.8,5,95);
  });
 });
}
""", 'computeTargets v8')

# ================= updateBall: dribble touches + proportional pass speed =================
rep(""" if(M.ballMode==='carrier'&&M.carrier&&!M.carrier.sentOff){
   const c=M.carrier,att=attDir(c.team);
   b.x=c.x+att*1.7;b.y=clamp(c.y+Math.sin(M.nowMs/300+c.seed)*0.5,2,98);
 }""",
    """ if(M.ballMode==='carrier'&&M.carrier&&!M.carrier.sentOff){
   const c=M.carrier,att=attDir(c.team);
   const fx=c.dirx!=null?c.dirx:att,fy=c.diry!=null?c.diry:0;
   b.x=clamp(c.x+fx*2.1,2,98);b.y=clamp(c.y+fy*2.1+Math.sin(M.nowMs/170+c.seed*3)*0.55,2,98);
 }""", 'ball touch v8')
rep("const t=M.ballTarget,dx=t.x-b.x,dy=t.y-b.y,d=Math.hypot(dx,dy),sp=62*pitchFactor()*dt;",
    "const t=M.ballTarget,dx=t.x-b.x,dy=t.y-b.y,d=Math.hypot(dx,dy),sp=clamp(30+d*1.05,30,95)*pitchFactor()*dt;", 'pass speed v8')

# ================= passBall: openness/progression/switch play =================
slice_replace('function passBall(fromEnt,forcedEnt,forcedPoint){', '\nfunction cross(c){', """function passBall(fromEnt,forcedEnt,forcedPoint){
 const side=fromEnt.team,att=attDir(side),tacB=side==='me'?M.tac:M.opTac;
 let recv=forcedEnt||null;
 const progOf=e=>att>0?e.x-50:50-e.x;
 if(!recv){
   const fromGK=fromEnt.p.pos==='GK';
   const mates=entsOf(side).filter(e=>e!==fromEnt&&!e.sentOff&&(fromGK?(e.p.pos==='DF'||e.p.pos==='MF'):e.p.pos!=='GK'));
   const pool=mates.length?mates:[fromEnt];
   const curProg=progOf(fromEnt);
   recv=weightedPick(pool,e=>{
     let nd=1e9;entsOf(otherSide(side)).forEach(d=>{if(!d.sentOff){const dd=dist2(d,e);if(dd<nd)nd=dd}});
     const open=Math.sqrt(nd);
     const fwd=progOf(e)-curProg;
     let w=1.5+open*1.15+e.p.st.pas*0.16;
     const phaseW=curProg<-15?0.5:(curProg>22?1.5:1.05);
     let styleMult=1;
     if(tacB.atstyle==='direct')styleMult=1.55;else if(tacB.atstyle==='poss')styleMult=0.65;
     if(M.counterT>0&&M.counterSide===side)styleMult*=1.7;
     w+=fwd*0.30*phaseW*styleMult;
     if(fwd<-8)w+=curProg<-15?7:3; // recycle safely when deep
     if(e.p.pos==='FW')w+=curProg>0?9:4;
     if(e.p.pos==='DF'&&curProg>25)w*=0.35; // defenders rarely bomb forward late
     const bd=tacB.buildup;
     if(bd==='left'&&e.y<38)w+=8;else if(bd==='right'&&e.y>62)w+=8;else if(bd==='center'&&e.y>36&&e.y<64)w+=6;
     if(Math.abs(e.y-fromEnt.y)>42&&open>15)w+=16; // switch of play to free side
     if(tacB.atstyle==='cross'&&(e.y<22||e.y>78))w+=5;
     if(side==='me')w+=(chemVal()-0.75)*5;
     return Math.max(1,w);
   });
 }
 M.stats[side==='me'?'passesMe':'passesOpp']++;
 M.poss=side;M.lastPasser=fromEnt;M.carrier=null;M.ballMode='pass';M.ballTargetEnt=recv;
 const fwd2=att*(recv.x-fromEnt.x);
 M.assistType=null;M.throughFor=null;
 if(fwd2>17&&recv.p.pos==='FW'&&!forcedPoint){M.ballTarget={x:clamp(recv.x+att*6,4,96),y:recv.y};M.assistType='through';M.throughFor=recv;if(Math.random()<0.45)addComm(`🎯 پاس عمقی زیبای ${fromEnt.p.name} به ${recv.p.name}!`,'chance',M.minute)}
 else if(Math.abs(recv.y-fromEnt.y)>40){M.ballTarget={x:recv.x,y:recv.y};M.assistType='switch'}
 else M.ballTarget=forcedPoint||{x:clamp(recv.x+att*2.5,3,97),y:recv.y};
}
""", 'passBall v8')

# cross assist type
rep("M.pendingHeader={side,taker:c};", "M.pendingHeader={side,taker:c};M.assistType='cross';", 'cross assist type')

# ================= ballArrived: big chance after through ball =================
rep(""" const lp=M.lastPasser;
 gainPossession(recv,side);
 M.lastPasser=lp;""",
    """ const lp=M.lastPasser;
 const wasThrough=(M.throughFor===recv);
 gainPossession(recv,side);
 M.lastPasser=lp;
 if(wasThrough){M.throughFor=null;const dg=attDir(side)>0?100-recv.x:recv.x;if(dg<34){M.bigChanceFor=recv;M.decT=99}}""", 'through big chance')

# ================= shootNet: new xG model =================
slice_replace('function shootNet(shooter,assistEnt,isHeader,force){', '\nfunction resolveShotOutcome()', """function shootNet(shooter,assistEnt,isHeader,force){
 const side=shooter.team,att=attDir(side);
 M.stats[side==='me'?'shotsMe':'shotsOpp']++;
 const gkEnt=entsOf(otherSide(side)).find(e=>e.p.pos==='GK');
 const gx=goalXAtt(side);
 const dGoal=Math.hypot(gx-shooter.x,50-shooter.y);
 const dyC=Math.abs(50-shooter.y);
 let xg=clamp(0.80-dGoal*0.0155-dyC*0.0035,0.02,0.78);
 // pressure from nearest defender
 let ndD=1e9;entsOf(otherSide(side)).forEach(d=>{if(!d.sentOff){const dd=dist2(d,shooter);if(dd<ndD)ndD=dd}});
 const pDist=Math.sqrt(ndD);
 if(pDist<5&&!isHeader)xg*=0.55;else if(pDist<9)xg*=0.76;
 if(isHeader)xg=Math.max(0.03,xg-0.07);
 if(M.assistType==='through')xg*=1.28;
 else if(M.assistType==='cross'&&!isHeader)xg*=0.9;
 xg*=0.84+(shooter.p.st.sho-70)*0.0052;
 if((shooter.p.fitness||80)<55)xg*=0.85;
 const diff=side==='me'?(M.myStr.effAtt-M.opStr.effDef):(M.opStr.effAtt-M.myStr.effDef);
 xg=clamp(xg*0.82*(1+diff*0.009),0.02,0.75);
 if(side==='me')xg*=0.92+chemVal()*0.12;
 if((S.stadiumCustom||{}).pitchCond==='bad')xg*=0.92;
 M.stats[side==='me'?'xgMe':'xgOpp']+=xg;
 let pGoal=xg;
 if(force&&force.pGoal!=null)pGoal=force.pGoal;
 const gkBonus=gkEnt?clamp((gkEnt.p.st.pac-72)*0.004,-0.06,0.10):0;
 const pSave=clamp((1-pGoal)*(0.36+gkBonus),0.05,0.6);
 const r=srandom();
 let outcome;
 if(r<pGoal)outcome='goal';
 else if(r<pGoal+pSave)outcome='save';
 else if(r<pGoal+pSave+0.05)outcome='post';
 else outcome=(pDist<8&&srandom()<0.42)?'blocked':'miss';
 const ty=outcome==='goal'?rnd(41,59):outcome==='save'?(gkEnt?clamp(gkEnt.y+rnd(-9,9),30,70):50):outcome==='post'?(srandom()<0.5?40.5:59.5):(srandom()<0.5?rnd(12,30):rnd(70,88));
 M.shotInfo={shooter,side,outcome,assistEnt:(assistEnt&&assistEnt!==shooter&&assistEnt.team===side)?assistEnt:(M.lastPasser&&M.lastPasser.team===side&&M.lastPasser!==shooter?M.lastPasser:null),target:{x:gx,y:ty},xg};
 M.carrier=null;M.ballMode='shot';M.phase='play';M.assistType=null;M.bigChanceFor=null;
 if(xg>0.3&&!force)addComm(`🎯 موقعیت عالی! ${shooter.p.name} شوت می‌زنه...`,'chance',M.minute);
}
""", 'shootNet v8')

# ================= engineDecision: professional carrier AI =================
slice_replace('function engineDecision(){', '\nfunction stageCorner(side){', """function engineDecision(){
 if(!M||M.phase!=='play'||M.ballMode!=='carrier'||!M.carrier||M.carrier.sentOff)return;
 const c=M.carrier,side=c.team,att=attDir(side),tac=side==='me'?M.tac:M.opTac;
 const now=M.nowMs||0;
 if(M.burstSide===side&&M.burstUntil&&now<M.burstUntil)return; // dribbling burst in progress
 const defs=entsOf(otherSide(side)).filter(e=>!e.sentOff&&e.p.pos!=='GK');
 let near=null,nd=1e9;defs.forEach(e=>{const dd=dist2(e,c);if(dd<nd){nd=dd;near=e}});
 const dNear=Math.sqrt(nd);
 let aheadD=1e9;defs.forEach(e=>{if(att*(e.x-c.x)>0){const dd=dist2(e,c);if(dd<aheadD)aheadD=dd}});
 const aheadDist=Math.sqrt(aheadD);
 const prog=att>0?c.x-50:50-c.x;
 const distGoal=att>0?100-c.x:c.x;
 const underPress=dNear<5.2;
 const tackF=[0.7,1,1.3][tac.tackle==null?1:tac.tackle];
 // tackle contest when defender is right on the carrier
 if(near&&dNear<3.4){
   let pT=clamp(0.16+(((near.p.st.def+near.p.st.phy)/2)-c.p.st.dri)*0.005,0.04,0.5);
   if(Math.abs(prog)<12)pT*=0.55; // midfield: less aggressive
   pT*=tackF;
   if(srandom()<pT){
     if(srandom()<(0.3*[0.6,1,1.5][tac.tackle==null?1:tac.tackle])){doFoul(near,c);return}
     if(srandom()<0.22){ // ball squirts loose: second-ball scramble
       addComm(`⚔️ توپ بین ${near.p.name} و ${c.p.name} گیر کرد و آزاد شد!`,'chance',M.minute);
       M.ballMode='loose';M.poss=side;M.carrier=null;return;
     }
     addComm(`⚔️ تکل تمیز ${near.p.name}! توپ از ${c.p.name} گرفته شد.`,'chance',M.minute);
     credit(near.p,0.6);gainPossession(near,near.team);
     if((att>0?c.x<32:c.x>68)&&Math.random()<0.5){M.clip=M.snaps.slice(-130);M.clipTail=45;M.clipLabel='🎬 بازپخش تکل نجات‌بخش';showReplayBtn()}
     return;
   }
 }
 // big chance right after a through ball
 if(M.bigChanceFor===c){
   M.bigChanceFor=null;
   if(distGoal<28&&srandom()<0.8){shootNet(c,(M.lastPasser&&M.lastPasser.team===side)?M.lastPasser:null,false,null);return}
   if((c.y<20||c.y>80)&&distGoal<42){cross(c);return}
 }
 // shoot only in the final zone, by xG estimate
 const xgE=clamp(0.78-Math.hypot(distGoal,Math.abs(50-c.y))*0.0145,0.02,0.7);
 if(distGoal<31){
   let pShoot=clamp(0.06+xgE*0.85+(c.p.st.sho-72)*0.005+tac.mental*0.035,0.02,0.72);
   if(underPress)pShoot*=0.55;
   if(tac.atstyle==='poss'&&distGoal>18)pShoot*=0.7;
   if(srandom()<pShoot){shootNet(c,(M.lastPasser&&M.lastPasser.team===side)?M.lastPasser:null,false,null);return}
 }
 // cross when wide with numbers in the box
 const wide=c.y<20||c.y>80;
 const gxA=goalXAtt(side);
 const inBox=entsOf(side).filter(e=>!e.sentOff&&e!==c&&e.p.pos!=='GK'&&Math.abs(e.x-(gxA-att*11))<9&&Math.abs(e.y-50)<34).length;
 if(wide&&distGoal<44&&inBox>=2&&srandom()<(tac.atstyle==='cross'?0.62:0.4)){cross(c);return}
 // through ball to a runner beyond the line
 if(prog>-18){
   const oppDF=entsOf(otherSide(side)).filter(e=>!e.sentOff&&e.p.pos==='DF').map(e=>e.x);
   const line=oppDF.length?(att>0?Math.max(...oppDF):Math.min(...oppDF)):(att>0?74:26);
   let runner=null;
   entsOf(side).forEach(e=>{if(!e.sentOff&&(e.p.pos==='FW'||e.p.pos==='MF')&&att*(e.x-line)>1){
     let mnd=1e9;defs.concat(entsOf(otherSide(side)).filter(d=>d.p.pos==='GK')).forEach(d=>{const dd=dist2(d,e);if(dd<mnd)mnd=dd});
     if(mnd>40&&!runner)runner=e;
   }});
   if(runner&&srandom()<0.34){passBall(c,runner,null);return}
 }
 // dribble burst: sudden acceleration past the man
 if(aheadDist<13&&dNear>3.6&&prog>-25&&srandom()<clamp(0.10+(c.p.st.dri-70)*0.007,0.03,0.42)){
   M.burstSide=side;M.burstUntil=now+rnd(950,1250);
   if(near&&srandom()<clamp(0.34+(c.p.st.dri-near.p.st.def)*0.008,0.08,0.66)){
     near.stumbleUntil=now+950;
     addComm(`🪄 فریب زیبای ${c.p.name}! از مدافعش رد شد.`,'chance',M.minute);
     credit(c.p,0.5);
   }
   return;
 }
 // clearance under heavy pressure deep in own territory
 if(prog<-30&&underPress&&(c.p.pos==='DF'||c.p.pos==='GK')&&srandom()<0.45){
   const fw=entsOf(side).filter(e=>!e.sentOff&&e.p.pos==='FW')[0];
   if(fw){passBall(c,fw,{x:clamp(fw.x+att*8,4,96),y:fw.y});M.assistType='clearance';return}
 }
 // default: pass (recycle/progress weights inside passBall)
 passBall(c);
}
""", 'engineDecision v8')

# ================= AI manager: subs + tactical adaptation =================
AI_JS = """function posRank(pos){return {GK:0,DF:1,MF:2,FW:3}[pos]!=null?{GK:0,DF:1,MF:2,FW:3}[pos]:2}
function aiManage(){
 if(!M||M.finished||!M.ents)return;
 const min=M.minute,diff=M.opGoals-M.myGoals;
 if(min===46||min===62||min===75){
   let changed=false;
   if(diff>=2||(diff===1&&min>=70)){
     if(M.oppTactic==='5-4-1'||M.oppTactic==='5-3-2'){M.oppTactic='4-3-3';changed=true}
     M.opTac.mental=2;M.opTac.press=2;
   }else if(diff<=-2&&min>=70){
     M.opTac.mental=-2;if(M.oppTactic==='4-3-3'){M.oppTactic='5-4-1';changed=true}
   }else if(diff===-1&&min>=75){M.opTac.mental=-1}
   if(changed){buildEnts(true);addComm(`🧠 سرمربی حریف سیستم تیمش را به ${M.oppTactic} تغییر داد!`,'chance',min)}
 }
 if([56,68,78,84].indexOf(min)<0)return;
 if((M.opSubsUsed||0)>=3)return;
 const oppTeam=teamById(M.fx.home===S.myTeamId?M.fx.away:M.fx.home);
 const xiEnts=entsOf('opp').filter(e=>!e.sentOff&&e.p.pos!=='GK');
 if(!xiEnts.length)return;
 const outEnt=xiEnts.slice().sort((a,b)=>(((a.p.fitness||70)*0.6+a.p.rating*0.4))-(((b.p.fitness||70)*0.6+b.p.rating*0.4)))[0];
 const fatigueOut=(outEnt.p.fitness||70)<67;
 const latePush=diff>=1&&min>=68;
 const finalFresh=min>=78&&Math.random()<0.55;
 if(!(fatigueOut||latePush||finalFresh))return;
 const bench=oppTeam.players.filter(p=>!M.opXI.includes(p)&&!p.suspended).sort((a,b)=>{
   const pa=Math.abs(posRank(a.pos)-posRank(outEnt.p.pos)),pb=Math.abs(posRank(b.pos)-posRank(outEnt.p.pos));
   return pa-pb||b.rating-a.rating;
 });
 const inn=bench[0];if(!inn)return;
 const wasCarrier=M.carrier&&M.carrier.p.id===outEnt.p.id;
 const oeX=outEnt.x,oeY=outEnt.y;
 outEnt.p.countedApp=true;outEnt.p.apps++;outEnt.p.minutes=(outEnt.p.minutes||0)+min;outEnt.p.subbedOut=true;
 inn.subMinute=min;inn.fitness=Math.max(inn.fitness||80,88);inn.subbedOut=false;
 M.opXI=M.opXI.map(p=>p.id===outEnt.p.id?inn:p);
 M.opStr=teamStrengths(oppTeam,M.oppTactic,false,M.opXI);
 M.opSubsUsed=(M.opSubsUsed||0)+1;
 (M.subsLog=M.subsLog||[]).push({minute:min,out:outEnt.p.name,inn:inn.name});
 buildEnts(true);
 const ne=findEnt(inn.id);
 if(ne){ne.x=oeX;ne.y=oeY;if(wasCarrier){M.carrier=ne;M.ballMode='carrier'}}
 addComm(`🔄 تعویض برای ${oppTeam.name}: <b>${inn.name}</b> به جای <b>${outEnt.p.name}</b> وارد زمین شد.`,'chance',min);
 sndClick();
}
"""
rep('function onNewMinute(){', AI_JS + '\nfunction onNewMinute(){', 'aiManage insert')

# ================= onNewMinute: fatigue + momentum + AI =================
slice_replace('function onNewMinute(){', '\nfunction renderEnts()', """function onNewMinute(){
 if(!M||M.finished)return;
 const min=M.minute;
 const tempoF=[0.9,1,1.16][(M.tac&&M.tac.tempo!=null)?M.tac.tempo:1];
 M.myXI.concat(M.opXI).forEach(p=>{
   if(p.subbedOut&&p.countedApp)return;
   const rate=(p.pos==='MF'?0.55:p.pos==='FW'?0.5:0.42)*tempoF;
   p.fitness=clamp((p.fitness||85)-rate*(0.8+Math.random()*0.5),30,100);
 });
 aiManage();
 M.mom=clamp((M.mom||0)*0.93+(M.myStr.effMid-M.opStr.effMid)*0.05+rnd(-3,3),-100,100);
 if(min%8===0&&min-M.lastEventMin>=6){addComm(pick(COMM.buildup),null,min);M.lastEventMin=min}
 if(Math.random()<0.004&&M.ents){
   const all=M.ents.me.concat(M.ents.opp).filter(e=>!e.sentOff);
   const e=pick(all);
   if(e){e.p.fitness=clamp((e.p.fitness||70)-18,5,100);M.injuries++;addComm(`🏥 مصدومیت ${e.p.name}! کادر پزشکی بالای سر بازیکن حاضر شد.`,'chance',min)}
 }
 if(min===45&&M.phase==='play'){
   M.phase='halftime';M.phaseT=0;M.ballMode='dead';M.carrier=null;
   addComm('🔔 سوت پایان نیمهٔ اول! بازیکنان به رختکن می‌رن.',null,min);sndWhistle(2);
 }
 if(min===46)addComm('▶️ نیمهٔ دوم آغاز شد!',null,min);
 if(min===90)addComm(`⏱️ وقت اضافه اعلام شد: ${fa(M.added)} دقیقه!`,'chance',min);
 if(min>=M.matchEnd){M.clockSec=M.matchEnd*60;finishMatch()}
}
""", 'onNewMinute v8')

# ================= GK distribution variety =================
rep(""" const mf=entsOf(side).filter(e=>e.p.pos==='MF'&&!e.sentOff);
 const target=mf[0]||null;""",
    """ const mf=entsOf(side).filter(e=>!e.sentOff&&e.p.pos!=='GK').sort((a,b)=>dist2(a,gk)-dist2(b,gk));
 const fwLong=entsOf(side).filter(e=>!e.sentOff&&e.p.pos==='FW')[0];
 const target=(fwLong&&Math.random()<0.3)?fwLong:(mf[0]||null);""", 'gk distribution')

# ================= engineLoop: randomized decision rhythm + watchdog =================
rep(""" M.decT+=dt;if(M.counterT>0)M.counterT-=dt;
 if(M.decT>0.8){M.decT=0;engineDecision()}""",
    """ M.decT+=dt;if(M.counterT>0)M.counterT-=dt;
 if(M.phase==='play'&&M.ballMode==='dead'&&!M.carrier&&M.poss){
   let nb=null,nbd=1e9;entsOf(M.poss).forEach(e=>{if(!e.sentOff){const dd=dist2(e,M.ball);if(dd<nbd){nbd=dd;nb=e}}});
   if(nb)gainPossession(nb,M.poss);
 }
 if(M.decT>(M.nextDec||0.7)){M.decT=0;M.nextDec=(M.bigChanceFor?0.12:rnd(0.5,0.9));engineDecision()}""", 'loop decision rhythm')

# ================= fast sim rewrite =================
slice_replace('function fastChance(side){', '\nfunction updateScoreboard()', """function fastChance(side){
 const res=processChance(side,M.fx,M.myStr,M.opStr,M.myXI,M.opXI,0);
 if(side==='me')M.stats.shotsMe++;else M.stats.shotsOpp++;
 const xg=clamp(0.06+(res.scorer.st.sho-65)*0.007+Math.random()*0.26,0.03,0.8);
 if(side==='me')M.stats.xgMe+=xg;else M.stats.xgOpp+=xg;
 if(Math.random()<0.32)(side==='me'?M.stats.cornersMe++:M.stats.cornersOpp++);
 if(res.isGoal){
   if(side==='me'){M.myGoals++;M.stats.onMe++}else{M.opGoals++;M.stats.onOp++}
   M.events.push({minute:M.minute,team:side==='me'?(M.homeIsMe?'home':'away'):(M.homeIsMe?'away':'home'),scorer:res.scorer.name,assist:res.assist?res.assist.name:null,side});
   credit(res.scorer,3);if(res.assist)credit(res.assist,2);
 }else if(Math.random()<0.55){if(side==='me')M.stats.onMe++;else M.stats.onOp++}
}
function fastSimMinute(){
 if(!M)return;
 M.minute++;const min=M.minute;
 M.mom=clamp((M.mom||0)*0.92+(M.myStr.effMid-M.opStr.effMid)*0.06+rnd(-4,4),-100,100);
 const tac=M.tac||{mental:0,tempo:1};
 const fatigue=clamp(1-(min/95)*0.16,0.8,1);
 const menF=(M.ents&&M.ents.opp)?M.ents.opp.filter(e=>e.sentOff).length:0;
 const menFm=(M.ents&&M.ents.me)?M.ents.me.filter(e=>e.sentOff).length:0;
 const myAtt=(M.myStr.effAtt+M.mom*0.10+tac.mental*2.6)*fatigue*(1-menFm*0.14);
 const myDef=(M.myStr.effDef-M.mom*0.08-tac.mental*2.2)*fatigue*(1-menFm*0.10);
 const opAtt=(M.opStr.effAtt-M.mom*0.10+(M.opTac?M.opTac.mental*2.2:0))*(1-menF*0.14);
 const opDef=(M.opStr.effDef+M.mom*0.08-(M.opTac?M.opTac.mental*1.8:0))*(1-menF*0.10);
 const homeBonusMine=M.homeIsMe?0.0035:-0.0015;
 let pMe=clamp(0.036+(myAtt-opDef)*0.0012+(myAtt-opAtt)*0.0004+homeBonusMine,0.016,0.062)*(1+(tac.tempo-1)*0.12+Math.max(0,tac.mental)*0.07);
 let pOp=clamp(0.036+(opAtt-myDef)*0.0012+(opAtt-myAtt)*0.0004-homeBonusMine,0.016,0.062)*(1+(tac.tempo-1)*0.08);
 const roll=Math.random();
 if(roll<pMe)fastChance('me');else if(roll<pMe+pOp)fastChance('opp');
 const pp=clamp(0.5+(M.myStr.effMid-M.opStr.effMid)*0.012+ (M.mom||0)*0.0008,0.3,0.7);
 if(Math.random()<pp)M.stats.possSecMe+=60;else M.stats.possSecOpp+=60;
 if(Math.random()<0.3)(Math.random()<0.5?M.stats.foulsMe++:M.stats.foulsOpp++);
 if(Math.random()<0.07)(Math.random()<0.5?M.stats.cornersMe++:M.stats.cornersOpp++);
 const pA=rnd(5,11),pB=rnd(5,11);
 M.stats.passesMe+=pA;M.stats.passesOkMe+=Math.round(pA*rnd(0.72,0.9));
 M.stats.passesOpp+=pB;M.stats.passesOkOpp+=Math.round(pB*rnd(0.72,0.9));
 if(Math.random()<0.016)fastCard();
 if(Math.random()<0.004)M.injuries++;
 // opponent fresh legs in fast mode
 if(min===68||min===80){M.opStr.effAtt+=0.8;M.opStr.effDef+=0.8;M.opStr.effMid+=0.6}
}
""", 'fast sim v8')

open(HTML, 'w', encoding='utf-8').write(html)
print(f'done {orig//1024}KB -> {len(html)//1024}KB')
