/* The secondary game scene loads independently from the printed profile. */

(() => {
 'use strict';
 const dialog=document.getElementById('game');
 if(!dialog||!dialog.showModal)return;
 const $=q=>dialog.querySelector(q);
 const link=document.querySelector('[data-open-game]');
 const promo=document.querySelector('[data-court-promo]');
 const canvas=$('canvas'),ctx=canvas.getContext('2d');
 if(!ctx||!link)return;
 const launch=document.currentScript.src;
 const squad=new Image();
 const shoot=$('[data-shoot]'),manualToggle=$('[data-mode]'),range=$('#force'),manualPanel=$('.fine-tune');
 const notice=$('[data-call]'),counter=$('[data-shot]'),pips=Array.from(dialog.querySelectorAll('.shot-pips i'));
 const bestKey='gavin-five-shot-best-1';
 const reduce=()=>document.documentElement.dataset.motion!=='on';
 const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
 const rim={x:791,y:224,r:42}, ballR=19, tube=3, floor=491, board=856;
 const targets=[48,66,39,56,74],margin=5;
 const target=()=>targets[Math.min(attempts.length,targets.length-1)];
 const distance=value=>190+value*6;
 const spot=value=>rim.x-distance(value)-40;
 let best=0;
 try{best=clamp(Math.round(Number(localStorage.getItem(bestKey))||0),0,5)}catch{}
 let hits=0,attempts=[],mode='ready',manual=false,force=0,chargeStart=0,anim=0,owner='',tour=null;
 // Coordinates describe the same 1000 × 560 court regardless of screen density.
 const dpr=clamp(devicePixelRatio||1,1,2);
 canvas.width=Math.round(1000*dpr);canvas.height=Math.round(560*dpr);
 ctx.scale(dpr,dpr);
 function line(points,color,width=2){
  ctx.beginPath();ctx.strokeStyle=color;ctx.lineWidth=width;
  points.forEach(([x,y],i)=>ctx[i?'lineTo':'moveTo'](x,y));ctx.stroke();
 }
 function oval(x,y,rx,ry,fill){
  ctx.beginPath();ctx.ellipse(x,y,rx,ry,0,0,Math.PI*2);ctx.fillStyle=fill;ctx.fill();
 }
 function polygon(points,color){
  ctx.fillStyle=color;ctx.beginPath();points.forEach(([x,y],i)=>ctx[i?'lineTo':'moveTo'](x,y));ctx.closePath();ctx.fill();
 }
 function hoop(){
  // Posts, side-on glass, support struts and a shallow ellipse at the rim.
  oval(882,484,84,10,'#271d3d85');
  polygon([[883,397],[933,404],[950,475],[872,475]],'#101b34');
  polygon([[871,474],[951,475],[939,486],[857,486]],'#262a4b');
  line([[917,450],[917,230],[864,176]],'#141a30',24);
  line([[909,442],[909,230],[864,184]],'#565376',4);
  line([[847,198],[910,273]],'#17192f',11);
  line([[875,164],[919,201],[919,245]],'#131f39',12);
  polygon([[888,364],[931,367],[931,473],[888,471]],'#772239');
  polygon([[888,364],[925,367],[925,467],[888,466]],'#b23941');
  ctx.save();ctx.translate(905,417);ctx.rotate(-Math.PI/2);ctx.font='28px PanSport, sans-serif';ctx.textAlign='center';ctx.fillStyle='#fff1c1';ctx.fillText('24',0,9);ctx.restore();
  polygon([[board+55,100],[board+64,107],[board+64,242],[board+54,236]],'#1e223f');
  polygon([[board,86],[board+57,98],[board+57,243],[board,239]],'#cdd5e870');
  const glass=[[board,86],[board+57,98],[board+57,243],[board,239],[board,86]];
  line(glass,'#1a213a',10);line(glass,'#f5e9d1',5);
  line([[board+9,220],[board+9,168],[board+32,172],[board+32,221]],'#fff9df',4);
  line([[board+8,151],[board+30,111]],'#f5eee25e',4);
  line([[board+28,155],[board+49,117]],'#f5eee25e',2);
  line([[rim.x+rim.r,rim.y],[board+7,rim.y]],'#652438',13);
  line([[rim.x+rim.r,rim.y-3],[board+5,rim.y-3]],'#f07836',6);
  oval(rim.x,rim.y,rim.r+4,7,'#632137');oval(rim.x,rim.y-3,rim.r+2,6,'#f26e33');
  oval(rim.x,rim.y-3,rim.r-1,3,'#69233c');
 }
 function mesh(sway=0,graze=0){
  const knots=[[],[],[],[],[]];
  for(let j=0;j<=4;j++){
    for(let i=0;i<=8;i++){
      const shrink=1-.078*j+.07*graze*j;
      knots[j].push([rim.x+sway*j/4+(i-4)*9.8*shrink+(j%2?3:-1),rim.y+1+13*j+graze*j*2]);
    }
  }
  ctx.save();ctx.lineJoin='round';
  for(let j=0;j<4;j++)for(let i=0;i<8;i++){
    const edges=[[knots[j][i],knots[j+1][i+1]],[knots[j][i+1],knots[j+1][i]]];
    edges.forEach(p=>{line(p,'#63294575',3.3);line(p,'#fff2dc',1.6)});
  }
  line([[rim.x-rim.r,rim.y],[rim.x+rim.r,rim.y]],'#6e2436',9);
  line([[rim.x-rim.r,rim.y-2],[rim.x+rim.r,rim.y-2]],'#ff8432',5);
  line([[rim.x-rim.r,rim.y-4],[rim.x+rim.r-6,rim.y-4]],'#ffd080',2);ctx.restore();
 }
 function ball(x,y,rotation){
  ctx.save();ctx.translate(x,y);
  const tint=ctx.createRadialGradient(-8,-9,1,1,1,21);
  tint.addColorStop(0,'#ffd084');tint.addColorStop(.42,'#ef7b29');tint.addColorStop(.88,'#bf411b');tint.addColorStop(1,'#68191c');
  oval(0,0,ballR,ballR,tint);
  ctx.lineWidth=2.6;ctx.strokeStyle='#3c1822';ctx.stroke();ctx.clip();
  ctx.rotate(rotation);ctx.lineWidth=1.7;ctx.beginPath();ctx.moveTo(0,-21);ctx.lineTo(0,21);
  ctx.moveTo(-21,0);ctx.lineTo(21,0);ctx.moveTo(-14,-19);ctx.bezierCurveTo(-3,-9,-3,9,-14,19);
  ctx.moveTo(14,-19);ctx.bezierCurveTo(3,-9,3,9,14,19);ctx.stroke();ctx.restore();
 }
 function player(x,pose,jump=0){
   oval(x,floor,56-jump*.4,8,'#24132f99');
   oval(x,floor+3,39-jump*.4,4,'#1b153688');
   if(!squad.naturalWidth)return;
   const sw=squad.naturalWidth/2,sh=squad.naturalHeight/2;
   const size=264,feet=[.932,.927,.93,.93],offset=[.5,.48,.5,.47];
   ctx.drawImage(squad,sw*(pose%2),sh*Math.floor(pose/2),sw,sh,x-size*offset[pose],floor-size*feet[pose]-jump,size,size);
 }
 function resetCourt(){
  ctx.clearRect(0,0,1000,560);ctx.lineJoin='round';ctx.lineCap='round';
  hoop();
 }
 function readyFrame(){
   resetCourt();const x=spot(target());
   mesh();player(x,mode==='charging'?1:0);
 }
 function flightAt(plan,t){
   return {x:plan.sx+plan.vx*t,y:plan.sy+plan.vy*t+plan.g*t*t/2};
 }
 // Vary release speed with the meter. The descending centre must clear
 // both sides of the rim by the ball radius, with allowance for the tube.
 function planFlight(power){
   const sweet=target(),dist=distance(sweet),sx=rim.x-dist,sy=203;
   const time=.76+dist*.00032,clearance=rim.r-ballR-tube;
   const g=1180+dist*.16;
   const vx=(dist+(power-sweet)*clearance/margin)/time;
   const vy=(rim.y-sy)/time-.5*g*time;
   const plan={sx,sy,vx,vy,g,time,sweet};
   const crossing=flightAt(plan,time);
   const delta=crossing.x-rim.x;
   plan.hit=Math.abs(delta)<=clearance+1e-7;
   plan.kind=plan.hit?'made':delta<0?'short':'long';
   plan.contact=time;plan.bounce=false;
   if(!plan.hit){
     const glass=(board-ballR-sx)/vx;
     if(delta>0&&glass<time&&flightAt(plan,glass).y>=83){
       plan.contact=glass;plan.bounce='glass';
     }else if(Math.abs(delta)<rim.r+ballR+5){
       plan.contact=time-.016;plan.bounce='ring';
     }
   }
   plan.impact=flightAt(plan,plan.contact);
   return plan;
 }
 function afterContact(plan,t){
   if(t<plan.contact)return flightAt(plan,t);
   const dt=t-plan.contact, p=plan.impact;
   let vx=plan.vx,vy=plan.vy+plan.g*plan.contact;
   if(plan.hit){
     vx=.075*plan.vx;vy*=.74;
   }else if(plan.bounce){
     vx=plan.bounce==='glass'?-plan.vx*.6:-plan.vx*.41;
     vy=plan.bounce==='glass'?-180:-262;
   }
   let y=p.y+vy*dt+plan.g*dt*dt/2;
   const floorY=floor-ballR;
   if(y>floorY){
     const at=(-vy+Math.sqrt(vy*vy+2*plan.g*(floorY-p.y)))/plan.g;
     const since=dt-at;
     y=Math.min(floorY,floorY-(vy+at*plan.g)*.43*since+plan.g*since*since/2);
   }
   const x=plan.hit?rim.x+(p.x-rim.x)*Math.exp(-dt*8)+vx*dt:p.x+vx*dt;
   return {x,y};
 }
 function flare(t){
   if(t<0||t>.56)return;
   const f=t/.56;
   ctx.save();ctx.globalAlpha=(1-f)*(1-f);
   for(let i=0;i<18;i++){
     const a=i*2.4,r=30+(70+i%3*25)*f;
     const x=rim.x+Math.cos(a)*r,y=rim.y+Math.sin(a)*r+65*f*f;
     ctx.save();ctx.translate(x,y);ctx.rotate(a+f*5);ctx.fillStyle=i%2?'#fff5b7':'#ffc348';
     ctx.fillRect(-3,-6,6,12);ctx.restore();
   }
   ctx.restore();
 }
 function renderShot(plan,t){
   resetCourt();
   const dt=t-plan.contact,px=spot(plan.sweet);
   const jump=36*Math.max(0,1-Math.pow((t+.005)/.205,2));
   player(px,t<-.104?1:t<.36?2:3,jump);
   if(t<-.104){mesh();return}
   let position=afterContact(plan,t);
   if(t<0){
     const s=(t+.104)/.104;
     position={x:px+38+2*s,y:floor-178-jump-74*s};
   }
   const net=plan.hit&&dt>0?Math.sin(Math.min(.3,dt)*Math.PI/.3):0;
   const sway=plan.hit&&dt>0?Math.sin(dt*21)*13*Math.exp(-dt*4.4):0;
   const behind=plan.hit&&dt>=-.02&&dt<.17;
   if(!behind)mesh(sway,net);
   if(t>=0){
    oval(position.x,floor+1,clamp(22-(floor-position.y)*.022,9,22),3.7,'#2a183676');
    if(dt<0)for(let i=1;i<=7;i++){
     if(t-i*.033<0)continue;
     const q=flightAt(plan,t-i*.033);
     oval(q.x,q.y,5-.5*i,5-.5*i,'rgba(255,238,173,'+(.98-i*.117)+')');
    }
   }
   ball(position.x,position.y,-t*10);
   if(behind)mesh(sway,net);
   if(plan.hit)flare(dt);
 }

 function setForce(value){
   force=clamp(value,0,100);
   $('.power-needle').style.left=force+'%';
   $('output').value=String(Math.round(force));
 }
 function showScore(){
   $('[data-hits]').textContent=hits;$('[data-best]').textContent=best;
   pips.forEach((pip,i)=>{
      pip.className=i===attempts.length?'active':i<attempts.length?attempts[i]?'made':'miss':'';
   });
   $('.shot-pips').setAttribute('aria-label',attempts.length?'依次为'+attempts.map(v=>v?'命中':'未进').join('、'):'还没出手');
 }
 function disableFlightActions(on){
   shoot.setAttribute('aria-disabled',String(on));
   manualToggle.disabled=on;range.disabled=on;
 }
 function setupShot(note){
   mode='ready';tour=null;owner='';disableFlightActions(false);
   const v=target();
   $('.green-zone').style.left=(v-margin)+'%';
   $('.green-zone').style.width=(2*margin)+'%';
   $('[data-tgt]').textContent='目标 '+(v-margin)+'–'+(v+margin)+'%';
   range.value='50';setForce(manual?50:0);
   counter.textContent='第 '+(attempts.length+1)+' 球';
   manualPanel.hidden=!manual;
   $('.game-result').hidden=true;
   $('.meter').hidden=false;
   $('.shot-bottom').hidden=false;
   $('[data-reset-shot]').hidden=false;
   manualToggle.textContent=manual?'切换为蓄力':'手动调节力度';
   manualToggle.setAttribute('aria-pressed',String(manual));
   shoot.textContent=manual?'按当前力度投篮':'按住蓄力，松开投篮';
   $('.shot-help').textContent=manual?'拖动滑块或用方向键调整。':'也可以按住空格键蓄力。';
   notice.textContent=note||'把力度停在金色区域。';
   showScore();readyFrame();
 }
 function restart(){
   cancelAnimationFrame(anim);attempts=[];hits=0;setupShot();
 }
 function endRound(){
   mode='done';tour=null;owner='';disableFlightActions(false);
   $('.meter').hidden=true;manualPanel.hidden=true;$('.shot-bottom').hidden=true;
   $('[data-reset-shot]').hidden=true;
   const result=$('.game-result');
   result.hidden=false;
   $('.game-result strong').textContent=hits+' / 5';
   $('.game-result span').textContent=['下一个回合见。','开张了！','投进两球。','三球到手！','差一点就全中。','五投全中！'][hits];
   counter.textContent='全场结束';
   notice.textContent='本局命中 '+hits+' 球，最佳 '+best+' 球。';
   shoot.textContent='再来一局';
   readyFrame();
   if(dialog.open)shoot.focus({preventScroll:true});
 }
 function account(plan){
   if(plan.counted)return;
   plan.counted=true;attempts.push(plan.hit);
   if(plan.hit)hits++;
   if(hits>best){
     best=hits;
     try{localStorage.setItem(bestKey,String(best))}catch{}
   }
   showScore();
   plan.note=plan.hit?'进了！':plan.kind==='short'?'力度小了。':'力度大了。';
   notice.textContent=plan.note;
 }
 function finish(plan){
   account(plan);
   if(attempts.length===targets.length)endRound();
   else setupShot(plan.note+' 下一球换个距离。');
 }
 function fire(value){
   if(!['charging','ready'].includes(mode))return;
   cancelAnimationFrame(anim);owner='';setForce(Math.round(value));
   mode='flight';disableFlightActions(true);shoot.textContent='出手！';
   const plan=tour=planFlight(force);
   if(reduce()){finish(plan);return}
   const start=performance.now();
   function loop(now){
      if(!dialog.open||plan!==tour)return;
      const t=(now-start)/1000-.155;
      if(reduce()||t>=plan.contact+.56){finish(plan);return}
      if(t>=plan.contact)account(plan);
      renderShot(plan,t);anim=requestAnimationFrame(loop);
   }
   anim=requestAnimationFrame(loop);
 }
 function powerAt(now){
   return (1-Math.abs(1-(((now-chargeStart)/1150)%2)))*100;
 }
 function begin(input){
   if(mode!=='ready'||manual)return;
   mode='charging';owner=input;chargeStart=performance.now();
   shoot.textContent=input==='toggle'?'再按一次投篮':'松开投篮';
   readyFrame();
   function meter(now){
     if(mode!=='charging'||!dialog.open)return;
     setForce(powerAt(Math.max(now,chargeStart)));
     anim=requestAnimationFrame(meter);
   }
   anim=requestAnimationFrame(meter);
 }
 function release(input){
   if(mode==='charging'&&owner===input)fire(powerAt(performance.now()));
 }
 function cancel(){
   if(mode!=='charging')return;
   cancelAnimationFrame(anim);setupShot('蓄力取消，重新出手。');
 }
 let pointerUsed=false;
 shoot.addEventListener('pointerdown',e=>{
   if(e.button!==0||!e.isPrimary)return;
   pointerUsed=false;
   if(manual||mode!=='ready')return;
   pointerUsed=true;e.preventDefault();shoot.focus({preventScroll:true});
   shoot.setPointerCapture(e.pointerId);begin(e.pointerId);
 });
 shoot.addEventListener('pointerup',e=>release(e.pointerId));
 shoot.addEventListener('pointercancel',cancel);
 shoot.addEventListener('lostpointercapture',e=>{if(owner===e.pointerId)cancel()});
 shoot.addEventListener('contextmenu',e=>e.preventDefault());
 shoot.addEventListener('click',e=>{
   if(e.detail>0&&pointerUsed){pointerUsed=false;return}
   if(mode==='flight')return;
   if(mode==='done'){restart();return}
   if(manual){fire(+range.value);return}
   if(mode==='ready')begin('toggle');else release('toggle');
 });
 dialog.addEventListener('keydown',e=>{
    if(e.metaKey||e.ctrlKey||e.altKey||manual||mode==='done')return;
    if(e.code!=='Space'&&!(e.key==='Enter'&&e.target===shoot))return;
    if(e.target.closest('button,input,a')&&e.target!==shoot)return;
    e.preventDefault();if(!e.repeat)begin(e.code);
 });
 dialog.addEventListener('keyup',e=>{
   if(mode==='charging'&&owner===e.code){e.preventDefault();release(e.code)}
 });
 shoot.addEventListener('blur',cancel);
 window.addEventListener('blur',cancel);
 document.addEventListener('visibilitychange',()=>{if(document.hidden)cancel()});
 range.addEventListener('input',()=>{if(mode==='ready')setForce(+range.value)});
 manualToggle.addEventListener('click',()=>{
   if(mode!=='ready')return;
   manual=!manual;setupShot();
   if(manual)range.focus({preventScroll:true});else shoot.focus({preventScroll:true});
 });
 $('[data-reset-shot]').addEventListener('click',()=>{restart();shoot.focus({preventScroll:true})});
 $('[data-close-game]').addEventListener('click',()=>dialog.close());
 dialog.addEventListener('click',e=>{
   if(e.target!==dialog)return;
   const r=dialog.getBoundingClientRect();
   if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();
 });
 // An event from a history-driven close may be delivered between popstate
 // and hashchange of the next visit. Never turn that event into a second Back.
 let historyCloses=0;
 const syncHash=()=>{
   if(location.hash!=='#shoot'){
     if(dialog.open){historyCloses++;dialog.close()}
     return;
   }
   if(dialog.open)return;
   if(!squad.src)squad.src=new URL('gameday/shooter.webp',launch).href;
   manual=reduce();dialog.showModal();dialog.scrollTop=0;restart();shoot.focus({preventScroll:true});
 };
 squad.onload=()=>{if(dialog.open&&mode==='ready')readyFrame()};
 link.hidden=false;if(promo)promo.hidden=false;
 link.addEventListener('click',e=>{
    if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
    e.preventDefault();history.pushState({gavinView:'shot'},'','#shoot');syncHash();
 });
 dialog.addEventListener('close',()=>{
   const fromNavigation=historyCloses>0;
   if(fromNavigation)historyCloses--;
   if(dialog.open)return;
   cancelAnimationFrame(anim);owner='';tour=null;mode='closed';
   if(fromNavigation||location.hash!=='#shoot')return;
   if(history.state?.gavinView==='shot')history.back();
   else history.replaceState(null,'',location.pathname+location.search);
 });
 addEventListener('hashchange',syncHash);
 addEventListener('pageshow',syncHash);
 syncHash();
})();
