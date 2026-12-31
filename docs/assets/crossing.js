/*
 * Nightline. Camera position is solved from surveyed tower landmarks in each
 * plate. All UI remains selectable and ordinary HTML; the motion is optional.
 */
(() => {
 'use strict';
 const $=s=>document.querySelector(s),root=document.documentElement;
 const vista=$('.vista'),lens=$('.cabin-lens'),sky=$('.rail-illustration'),atlas=$('#atlas');
 if(!sky||!atlas||!vista)return;
 const scene=$('.atlas-frame'),veil=$('.passage'),night=$('.window-fx'),day=$('.ripples');
 const wctx=night.getContext('2d'),lctx=day.getContext('2d');
 const canMove=()=>root.dataset.motion==='on'&&!matchMedia('(prefers-reduced-motion: reduce)').matches;
 const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
 const mix=(a,b,x)=>a+(b-a)*x;
 const s=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
 const angle=Math.PI*2;
 const type=()=>matchMedia('(max-aspect-ratio:17/25)').matches?'portrait':matchMedia('(max-aspect-ratio:17/20)').matches?'tablet':matchMedia('(max-aspect-ratio:5/4)').matches?'square':'wide';
 // Each rail point is [station time, x, y, apparent height] in the original artwork.
 // Far to near, perspective projection is faster on the near side of the curve.
 const lines={
   wide:{w:1586,h:992,tower:[1158,433,115],moon:[532,226],aurora:[594,292,863,94],
     clip:[[766,471],[1564,468],[1564,680],[987,680],[940,634],[889,618],[766,579]],
     bokeh:[[742,537,173,54],[940,540,276,55],[1266,640,144,71]],
     reflection:[[1159,545,31,53],[1048,542,21,41],[914,538,26,36],[1276,661,19,54],[1380,629,16,65]],
     rail:[[0,1284,485,7],[1,1348,490,8],[2,1406,496,10],[3,1467,505,12],[3.9,1508,517,14],[4.38,1521,526,15],[4.72,1523,533,16],[5.11,1513,543,17],[5.83,1472,558,19],[6.65,1401,574,22],[7.52,1314,589,25],[8.29,1223,603,26.5],[9.32,1083,621,30],[10.5,898,643,32],[11.2,773,656,34]],train:7.92,period:17.2,speed:.7,car:.795},
   portrait:{w:903,h:1742,tower:[682,934,110],moon:[325,764],aurora:[380,818,677,664],
     clip:[[378,934],[901,934],[901,1211],[554,1201],[551,1127],[531,1105],[524,1080],[506,1105],[484,1100],[466,1084],[466,1114],[391,1145]],
     bokeh:[[380,1030,251,50],[581,1103,271,127]],reflection:[[674,1037,23,40],[602,1030,21,37],[761,1112,20,56],[675,1126,18,63]],
     rail:[[0,726,986,8],[1,766,990,9],[2,809,996,11],[3,850,1003,13],[3.76,872,1013,16],[4.14,877,1021,17],[4.65,866,1031,18],[5.25,837,1044,20],[6,781,1058,22],[7,699,1075,24],[8,596,1094,28],[9,482,1112,31],[10.15,338,1132,32]],train:7.17,period:15.5,speed:.67,car:.90},
   tablet:{w:1086,h:1448,tower:[787,774,106],moon:[289,596],aurora:[348,659,559,530],
     clip:[[480,808],[1072,798],[1072,1036],[509,991],[490,973]],
     bokeh:[[423,865,309,53],[636,987,241,60]],reflection:[[783,882,24,45],[700,869,23,51],[924,954,21,47],[810,988,21,61]],
     rail:[[0,880,828,8],[1,928,833,9],[2,981,840,11],[3,1022,850,12],[3.7,1041,860,15],[4.05,1048,868,16],[4.48,1041,880,17],[5.04,1016,893,18],[5.92,960,911,21],[6.91,881,928,24],[7.9,789,945,26],[8.85,676,960,28],[10.1,528,978,32],[10.67,453,987,34]],train:7.43,period:16,speed:.7,car:.88},
   square:{w:1254,h:1254,tower:[919,653,103],moon:[331,458],aurora:[386,517,663,338],
     clip:[[505,683],[1232,664],[1244,876],[786,885],[708,844],[578,829],[523,800]],
     bokeh:[[580,757,360,44],[992,847,187,56]],reflection:[[914,752,20,56],[787,753,16,40],[1074,837,19,54],[955,856,30,54]],
     rail:[[0,1013,697,7],[1,1062,702,9],[2,1119,710,11],[3,1167,718,13],[3.75,1193,726,15],[4.1,1206,735,15],[4.5,1202,746,16],[5.15,1174,759,18],[6,1117,777,20],[7,1031,796,23],[8,919,815,27],[9.05,785,830,29],[10.25,613,846,32],[11.1,486,856,34]],train:7.65,period:16.7,speed:.7,car:.835}
 };
 // June service. Measure each bend in its own painting; the screen projection
 // is shared with the moonlit train. Clip near-side cars behind the cat,
 // the passenger and leaves in the foreground, not on top of the glass.
 const morning={
   wide:{w:1585,h:992,tower:[1159,432,119],sky:[497,225,346,72],
     clip:[[716,459],[1570,455],[1562,650],[968,655],[937,632],[866,640],[805,622],[746,635]],
     water:[[680,530,88,47],[930,524,347,66],[1155,530,42,61],[1310,516,175,56],[1250,653,296,37]],
     rail:[[0,1259,485,7],[1,1328,488,8],[2,1396,495,10],[3,1462,505,12],[3.8,1499,515,13],[4.32,1519,526,15],[4.68,1523,534,16],[5.13,1511,546,17],[5.86,1467,562,19],[6.65,1401,577,22],[7.52,1314,591,25],[8.29,1223,604,27],[9.32,1083,622,30],[10.5,898,641,32],[11.4,740,658,35]],train:8.44,period:17.1,speed:.7,car:.795},
   portrait:{w:903,h:1742,tower:[679,935,114],sky:[74,704,516,95],
     clip:[[364,966],[901,948],[901,1191],[555,1183],[542,1127],[531,1115],[524,1080],[500,1100],[487,1101],[465,1088],[460,1124],[385,1142],[367,1115]],
     water:[[485,1028,181,44],[683,1023,45,39],[724,1122,285,70],[837,1092,88,58]],
     rail:[[0,738,985,8],[1,777,990,9],[2,816,996,11],[3,852,1006,13],[3.72,872,1015,16],[4.08,876,1022,17],[4.65,866,1032,18],[5.25,837,1045,20],[6,781,1060,22],[7,699,1077,24],[8,596,1095,28],[9,482,1110,31],[10.15,338,1130,32]],train:7.36,period:15.7,speed:.67,car:.90},
   tablet:{w:1086,h:1448,tower:[787,780,110],sky:[168,549,556,81],
     clip:[[475,804],[1078,786],[1078,1048],[505,991],[488,962],[475,910]],
     water:[[609,868,219,52],[783,864,25,56],[907,968,254,51],[810,934,81,12]],
     rail:[[0,872,827,8],[1,928,832,9],[2,981,841,11],[3,1022,852,12],[3.72,1041,862,15],[4.14,1048,871,16],[4.55,1041,882,17],[5.04,1016,894,18],[5.92,960,912,21],[6.91,881,930,24],[7.9,789,946,26],[8.85,676,961,28],[10.1,528,980,32],[10.67,453,989,34]],train:7.56,period:16.2,speed:.7,car:.88},
   square:{w:1254,h:1254,tower:[915,665,112],sky:[166,436,442,74],
     clip:[[512,678],[1238,664],[1244,880],[797,887],[748,865],[725,840],[668,854],[615,846],[542,819]],
     water:[[734,749,328,41],[917,746,24,50],[1074,840,185,51],[942,868,69,34]],
     rail:[[0,981,703,7],[1,1049,707,9],[2,1119,714,11],[3,1167,723,13],[3.75,1193,731,15],[4.1,1205,739,16],[4.48,1206,747,17],[5.04,1184,761,18],[6,1117,782,20],[7,1031,797,23],[8,919,815,27],[9.05,785,832,29],[10.25,613,849,32],[11.1,486,864,34]],train:7.76,period:16.8,speed:.7,car:.835}
 };
 let nightRect,dayRect,nightTime=0,dayTime=0,loop=0,stamp=0,vistaVisible=true,flight=null,layer='';
 const comet=new Image();comet.decoding='async';comet.src='assets/nightline/comet.webp';
 function resolution(canvas,context,w,h,limit){
   if(!context||!w||!h)return;
   const density=Math.min(devicePixelRatio||1,limit/Math.max(w,h),1.65);
   canvas.width=Math.round(w*density);canvas.height=Math.round(h*density);
   context.setTransform(canvas.width/w,0,0,canvas.height/h,0,0);
 }
 function resizeNight(){
   const k=type(),cfg=(root.dataset.hour==='night'?lines:morning)[k],W=vista.clientWidth,H=vista.clientHeight;
   const ratio=Math.max(W/cfg.w,H/cfg.h);
   const [ax,ay]=getComputedStyle(sky).objectPosition.split(' ').map(x=>parseFloat(x)/100);
   nightRect={x:(W-cfg.w*ratio)*ax,y:(H-cfg.h*ratio)*ay,W,H,cfg,ratio};
   resolution(night,wctx,W,H,2112);paintNight(nightTime);
 }
 // Pre-render the optical glow kernel once; no per-frame blur of the full viewport.
 function kernel(r,g,b){
   const canvas=document.createElement('canvas');canvas.width=canvas.height=96;
   const ctx=canvas.getContext('2d');
   const falloff=ctx.createRadialGradient(48,48,0,48,48,48);
   for(const [at,a] of [[0,1],[.15,.66],[.36,.29],[.65,.075],[1,0]]){
     falloff.addColorStop(at,'rgba('+r+','+g+','+b+','+a+')')
   }
   ctx.fillStyle=falloff;ctx.fillRect(0,0,96,96);return canvas
 }
 const warm=kernel(255,190,100),pearlescent=kernel(173,231,255),jade=kernel(42,215,193);
 function light(ctx,texture,x,y,rx,ry,opacity){
   ctx.globalAlpha=clamp(opacity);ctx.drawImage(texture,x-rx,y-ry,rx*2,ry*2)
 }
 // Monotone station interpolation. The carriage ends share coupler coordinates.
 function project(track,t){
   let j=0;
   while(j<track.length-2&&track[j+1][0]<t)j++;
   const a=track[j],b=track[j+1],prev=track[j-1]||a,next=track[j+2]||b;
   const dt=b[0]-a[0],u=clamp((t-a[0])/dt),v=1-u;
   const coord=i=>{
     const da=(b[i]-prev[i])/(b[0]-prev[0]),db=(next[i]-a[i])/(next[0]-a[0]);
     return mix(a[i],b[i],u*u*(3-2*u))+dt*(u*v*v*da-v*u*u*db);
   };
   return [coord(1),coord(2),coord(3)]
 }
 // The day train is drawn directly in the perspective of the railway.
 // Sample both edges as they go around the bend. A single rotated rectangle
 // would cut the corner and appear to reverse when a car crosses the apex.
 function express(ctx,cfg,car,t){
   const cab=car===0||car===5, rear=car===5;
   const points=[];
   const steps=20;
   for(let i=0;i<=steps;i++){
     points.push(project(cfg.rail,t-cfg.car*(rear?1-i/steps:i/steps)));
   }
   const nose=[.31,.61,.77,.88,.945,.98];
   function panel(start,last,top,bottom,fill){
     ctx.beginPath();
     for(let i=start;i<=last;i++){
       const [x,y,h]=points[i];
       const upper=Math.min(cab?nose[i]??1:1,top);
       ctx.lineTo(x,y-h*upper);
     }
     for(let i=last;i>=start;i--){
       const [x,y,h]=points[i];
       ctx.lineTo(x,y-h*bottom);
     }
     ctx.closePath();ctx.fillStyle=fill;ctx.fill()
   }
   // Dark bogies and shaded side, pearl roof, horizon reflected in the
   // panoramic glazing. The yellow band becomes a pinstripe in the distance.
   panel(cab?2:0,steps,.36,-.035,'#244359');
   panel(0,steps,1,.08,'#325567');
   panel(0,steps,.96,.145,'#f8f8e9');
   panel(0,steps,.83,.76,'#badbe5');
   panel(0,steps,.69,.40,'#116182');
   panel(0,steps,.39,.31,'#e49130');
   panel(0,steps,.22,.09,'#b4cfd6');
   if(cab){
     ctx.beginPath();
     for(const [i,fraction] of [[0,.26],[1,.52],[2,.68],[3,.79],[6,.77],[4,.42],[1,.38]]){
       const [x,y,h]=points[i];ctx.lineTo(x,y-h*fraction);
     }
     ctx.closePath();ctx.fillStyle='#153d55';ctx.fill();
     panel(1,5,.59,.4,'#153d55');
     panel(2,5,.65,.6,'#769eaf');
     panel(0,1,.30,.21,'#ffffdd');
   }
   for(let i=cab?6:0;i<steps;i+=2){
     const [x,y,h]=points[i], [u,v,r]=points[i+2];
     ctx.beginPath();ctx.moveTo(x,y-h*.655);
     ctx.lineTo(mix(x,u,.76),mix(y-h*.655,v-r*.655,.76));
     ctx.lineTo(mix(x,u,.76),mix(y-h*.445,v-r*.445,.76));
     ctx.lineTo(x,y-h*.445);ctx.closePath();ctx.fillStyle='#1a3b52';ctx.fill();
   }
   const [x,y,h]=points[steps];
   ctx.strokeStyle='#314f61';ctx.lineWidth=Math.max(.5,h*.046);
   ctx.beginPath();ctx.moveTo(x,y-h*.94);ctx.lineTo(x,y-h*.065);ctx.stroke();
 }
 function clearSky(c,cfg,t){
   const [sx,sy,sw,sh]=cfg.sky;
   // The birds bank gently in the free sky just above the distant peaks.
   c.save();c.strokeStyle='#365f76';c.lineWidth=1.55;c.lineCap='round';
   const u=((t+12)%34)/34;
   const v=s(0,.13,u)*(1-s(.78,1,u));
   for(let i=0;i<4;i++){
     const x=sx+sw*u-i*19+Math.sin(t*.63+i)*3;
     const y=sy+sh*(.55-.28*Math.sin(u*4))+(i%2?1:-1)*i*5+Math.sin(t*.98+i)*3;
     const span=8-i*.76, beat=(1+Math.sin(t*3.83+i*.92+Math.sin(i+t*.9)))*2.3;
     c.globalAlpha=v*(.68-i*.075);
     c.beginPath();c.moveTo(x-span,y-beat);c.quadraticCurveTo(x-span*.28,y-beat*.84-1,x,y+1.7);
     c.quadraticCurveTo(x+span*.39,y-beat*.79-1,x+span,y-beat-1);c.stroke();
   }
   c.restore();
   c.globalCompositeOperation='lighter';
   glitter(c,cfg.water,t,.63,pearlescent);
   glitter(c,cfg.water.slice(0,2),t*.65,.36,warm);
 }
 function train(ctx,cfg,clock) {
   if(!cfg.sky&&(!comet.complete||!comet.naturalWidth))return;
   const rail=cfg.rail, end=rail.at(-1)[0], now=(cfg.train+clock*cfg.speed)%cfg.period;
   if(now>end+cfg.car*6)return;
   ctx.save();ctx.beginPath();
   cfg.clip.forEach(([x,y],i)=>ctx[i?'lineTo':'moveTo'](x,y));ctx.closePath();ctx.clip();
   ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='medium';
   const count=6;
   for(let car=count-1;car>=0;car--){
     const t=now-car*cfg.car;
     if(t<0||t>end+cfg.car)continue;
     const visibility=s(0,.85,t)*(1-s(end-1.15,end+.33,t));
     if(cfg.sky){
       ctx.save();ctx.globalAlpha=visibility;
       express(ctx,cfg,car,t);
       ctx.restore();continue;
     }
     const [x1,y1,h1]=project(rail,t),[x2,y2,h2]=project(rail,t-cfg.car);
     const dx=x2-x1,dy=y2-y1,h=(h1+h2)/2;
     const src=car===0?[13,351]:car===count-1?[734,341]:[361,376];
     ctx.save();ctx.translate(x1,y1+1);
     // Orthographic projection of the car body follows the bridge rather than rotating like a billboard.
     // At the far apex only a sliver of the side is visible. Centring the
     // foreshortened body on its axles avoids a jump when the sign flips.
     const span=Math.max(Math.abs(dx)+.9,h*.44);
     const width=Math.sign(dx||1)*span;
     ctx.translate((dx-width)*.5,0);
     ctx.transform(width/src[1],dy/src[1],0,h/50,0,0);
     ctx.globalAlpha=visibility;ctx.drawImage(comet,src[0],159,src[1],51,0,-51,src[1],51);
     ctx.restore();
     ctx.globalCompositeOperation='lighter';
     light(ctx,warm,(x1+x2)/2,(y1+y2)/2-h*.53,Math.abs(dx)*.66+1,h*.67,.19*visibility);
     if(car===0){
       light(ctx,warm,x1,y1-h*.29,h*.83,h*.38,.79*visibility);
       light(ctx,warm,x1,y1-h*.25,h*1.65,h*.125,.36*visibility);
     }
     ctx.globalCompositeOperation='source-over'
   }
   ctx.restore()
 }
 function glitter(ctx,zones,t,alpha,tex){
   for(let j=0;j<zones.length;j++){
     const [x,y,w,h]=zones[j];
     for(let i=0;i<18;i++){
       const id=j*18+i, shine=Math.max(0,Math.sin(t*(1.25+(id%9)*.17)+id*13.3))**5;
       if(shine<.035)continue;
       const xx=x+Math.cos(id*3.13859+1.7*id)*w*.5+Math.sin(t*.76+id)*2;
       const yy=y+(i*.6173%1)*h+Math.sin(t+id*.93)*.94;
       light(ctx,tex,xx,yy,2+shine*9,1.45+shine*1.15,alpha*shine)
     }
   }
 }
 function paintNight(t){
   if(!wctx||!nightRect)return;
   const c=wctx,{x,y,W,H,cfg,ratio}=nightRect;
   c.clearRect(0,0,W,H);
   c.save();c.translate(x,y);c.scale(ratio,ratio);
   train(c,cfg,t);
   if(cfg.sky){clearSky(c,cfg,t);c.restore();return}
   c.globalCompositeOperation='lighter';
   const [mx,my]=cfg.moon;
   light(c,pearlescent,mx,my,91,91,.09+.04*Math.sin(t*.64));
   const [x1,y1,x2,y2]=cfg.aurora;
   for(let i=0;i<31;i++){
     const p=i/30,l=.5+.5*Math.sin(t*.76-p*11.8);
     const u=mix(x1,x2,p)+Math.sin(p*7+t*.34)*7,v=mix(y1,y2,p)+Math.sin(p*8-2.1)*15;
     c.save();c.translate(u,v);c.rotate(.31);
     light(c,jade,0,-10,21,39+12*l,.052*l*Math.sin(Math.PI*p));c.restore();
   }
   for(let i=0;i<78;i++){
     const peak=(.5+.5*Math.cos(t*(.35+(i%5)*.15)+i*17.38))**6;
     if(peak<.1)continue;
     const u=cfg.w*(.22+(i*.617141%1)*.77);
     const v=cfg.h*(.102+(i*.91634%1)*(cfg.w>cfg.h?.16:.276));
     if(v<cfg.h*.19&&u<cfg.w*.56)continue;
     light(c,pearlescent,u,v,2.6,2.6,.68*peak)
   }
   glitter(c,cfg.reflection,t,.53,warm);
   glitter(c,cfg.bokeh,t*.68,.20,pearlescent);
   for(let j=0;j<5;j++){
     const [tx,ty,th]=cfg.tower;
     light(c,warm,tx,ty+(j-1.1)*th*.123,th*.3,th*.083,.07+.08*Math.sin(.75*t+j));
   }
   c.restore()
 }
 function paintDay(t){
   if(!lctx||!dayRect)return;
   const {w,h,type}=dayRect,c=lctx;
   c.clearRect(0,0,w,h);c.save();c.scale(w/1000,h/1000);c.globalCompositeOperation='lighter';
   const groups=type==='portrait'?[[502,530,83,164],[362,653,98,77],[703,492,160,33],[651,678,130,41],[184,451,83,53],[433,700,211,31]]:
    type==='square'?[[496,537,90,122],[672,653,99,67],[781,436,150,49],[337,710,171,56],[184,429,149,65],[464,781,200,24]]:
    [[504,538,62,154],[632,667,80,71],[206,414,213,71],[122,386,61,40],[812,388,175,80],[407,644,128,86],[476,761,186,40]];
   glitter(c,groups,t*.8,.64,pearlescent);
   glitter(c,groups.slice(0,1),t*1.3,.29,warm);
   c.restore();
 }
 function tick(now){
   loop=requestAnimationFrame(tick);
   const dt=now-stamp;if(dt<32)return;
   stamp=now;
   if(layer==='map'){dayTime+=Math.min(dt,75)*.001;paintDay(dayTime)}
   if(layer==='cover'){nightTime+=Math.min(dt,75)*.001;paintNight(nightTime)}
 }
 function balance(){
   cancelAnimationFrame(loop);loop=0;
   const active=document.querySelector('dialog[open]');
   layer=active===atlas?'map':!active&&vistaVisible?'cover':'';
   if(!layer||!canMove()||document.hidden||flight)return;
   stamp=performance.now();loop=requestAnimationFrame(tick)
 }
 function onMap(size){
   dayRect=size;resolution(day,lctx,size.w,size.h,1560);paintDay(dayTime)
 }


 // A matched dolly through the window. We solve a common trajectory in CSS pixels
 // for the centre and apparent height of the pagoda on both paintings. Keyframes
 // are handed to the compositor rather than recalculating geometry during playback.
 function frames(size,tower){
   const {W,H,w,h,ox,oy,sx,sy}=size;
   const {cfg,ratio,x,y}=nightRect;
   const n=[x+cfg.tower[0]*ratio,y+cfg.tower[1]*ratio,cfg.tower[2]*ratio];
   const d=[ox+tower[0]*sx,oy+tower[1]*sy,tower[2]*sy];
   const peak=Math.max(d[2]*1.52,n[2]*2.53);
   const joinX=W*.532,joinY=H*.444;
   const results={dark:[],light:[]};
   const pose=(landmark,tx,ty,height)=>{
     const z=Math.max(1,height/landmark[2]);
     const left=clamp(tx-landmark[0]*z,W*(1-z),0);
     const top=clamp(ty-landmark[1]*z,H*(1-z),0);
     return 'translate3d('+left.toFixed(3)+'px,'+top.toFixed(3)+'px,0) scale('+z.toFixed(5)+')';
   };
   for(let i=0;i<=100;i++){
     const t=i/100;
     const inT=s(.028,.506,t),outT=s(.49,.955,t),u=1-(1-outT)**1.63;
     const tx=mix(mix(n[0],joinX,inT),d[0],u);
     const ty=mix(mix(n[1],joinY,inT),d[1],u)-Math.sin(inT*Math.PI)*.029*H;
     const height=mix(mix(n[2],peak,inT**1.42),d[2],u);
     results.dark.push({offset:t,transform:pose(n,tx,ty,height)});
     results.light.push({offset:t,transform:pose(d,tx,ty,height),opacity:s(.362,.598,t)});
   }
   return results
 }
 function finish(){
   if(!flight)return;
   const record=flight;flight=null;
   record.animations.forEach(a=>a.cancel());
   clearTimeout(record.safety);
   veil.hidden=true;delete atlas.dataset.flying;delete root.dataset.flying;
   scene.removeAttribute('inert');
   record.done?.();
   if(atlas.open)document.querySelector('.land-stage').focus({preventScroll:true});
   balance()
 }
 function fly(size,tower,back=false,done=null){
   const windowImage=root.dataset.hour==='night'?lens.querySelector('.view-night'):sky;
   if(!canMove()||!lens.animate||!nightRect||!windowImage.naturalWidth||document.hidden){done?.();return}
   finish();
   const record={animations:[],done};flight=record;
   balance();
   const duration=back?1110:2260;
   const opt={duration,fill:'both',direction:back?'reverse':'normal',easing:'linear'};
   const run=(el,frames)=>{const ani=el.animate(frames,opt);record.animations.push(ani);return ani};
   try{
     const path=frames(size,tower);
     veil.hidden=false;
     scene.setAttribute('inert','');
     atlas.dataset.flying=root.dataset.flying=back?'return':'outbound';
     // The background stays visible behind the transparent dialog until first light.
     const master=run(lens,path.dark);
     run(scene,path.light);
     const banks=[
       [$('.fog-in'),-1,1,1],
       [$('.fog-out'),1,-1,.78]
     ];
     for(const [el,side,up,opacity] of banks){
       const cloud=[];
       for(let i=0;i<=42;i++){
         const t=i/42,travel=s(.14,.89,t),reach=s(.18,.47,t)*(1-s(.51,.79,t));
         const x=side*(36-80*travel),y=up*(58-100*travel),z=1+travel*.46;
         const transform='translate3d('+x+'%,'+y+'%,0) scale('+z+')';
         cloud.push({offset:t,transform,opacity:reach*opacity*(side===1?.77:.91)});
       }
       run(el,cloud)
     }
     for(const item of [$('.window-haze'),$('.descend')]){
       run(item,[{offset:0,opacity:1},{offset:.045,opacity:1},{offset:.18,opacity:0},{offset:1,opacity:0}]);
     }
     for(const item of [$('.over-sky'),$('.scene-story'),$('.quick-travel')]){
       run(item,[{offset:0,opacity:1,translate:'0 0'},{offset:.052,opacity:.95,translate:'0 0'},
         {offset:.168,opacity:0,translate:item.matches('.quick-travel')?'0 13px':'0 -12px'},{offset:1,opacity:0}])
     }
     const incoming=[$('.traveler'),...['me','sports','research','places','pets'].map(k=>$('[data-pin='+k+']')),$('.atlas-bar'),$('.zoom-set'),$('.land-info')];
     for(let i=0;i<incoming.length;i++){
       const start=.685+.019*i;
       run(incoming[i],[{offset:0,opacity:0},{offset:start,opacity:0,translate:'0 9px',easing:'cubic-bezier(.2,.82,.35,1)'},
         {offset:start+.15,opacity:1,translate:'0 0'},{offset:1,opacity:1,translate:'0 0'}])
     }
     master.finished.then(()=>{if(flight===record)finish()},()=>{});
     record.safety=setTimeout(()=>{if(flight===record)finish()},duration+480);
   }catch(error){finish();console.warn('Transition ended early',error)}
 }
 veil.addEventListener('click',finish);
 window.Nightline={onMap,fly,finish};
 window.addEventListener('lake-light',()=>{
   if(flight)finish();
   resizeNight();balance();
 });
 resizeNight();
 if(atlas.open){
   const board=$('.land-board');
   if(board.clientWidth)onMap({w:board.clientWidth,h:board.clientHeight,type:type()==="tablet"?"portrait":type()})
 }
 comet.addEventListener('load',()=>paintNight(nightTime));
 sky.addEventListener('load',resizeNight);
 new ResizeObserver(()=>{if(!flight)resizeNight()}).observe(vista);
 new IntersectionObserver(([e])=>{vistaVisible=e.isIntersecting;balance()}).observe(vista);
 new MutationObserver(()=>{if(!canMove())finish();balance()}).observe(root,{attributes:true,attributeFilter:['data-motion']});
 document.querySelectorAll('dialog').forEach(el=>new MutationObserver(balance).observe(el,{attributes:true,attributeFilter:['open']}));
 window.addEventListener('resize',resizeNight);
 document.addEventListener('visibilitychange',()=>{if(document.hidden)finish();balance()});
 window.addEventListener('pagehide',finish);
 window.addEventListener('pageshow',balance);
 balance()
})();
