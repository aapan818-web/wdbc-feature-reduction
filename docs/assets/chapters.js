/* Each chapter works as a readable page with real links before scripts run. */
(() => {
 'use strict';
 const $=(s,el=document)=>el.querySelector(s);
 const all=(s,el=document)=>[...el.querySelectorAll(s)];
 for(const reel of all('[data-reel]')){
   const pictures=all('[data-slide]',reel);
   const controls=$('.memory-control',reel);
   if(!controls || pictures.length<2)continue;
   controls.hidden=false;
   const status=$('[role=status]',reel);
   const pad=n=>String(n).padStart(2,'0');
   let index=0,desired=0,version=0,origin;
   async function move(step) {
     const id=++version;
     desired=(desired+step+pictures.length)%pictures.length;
     const next=pictures[desired], photo=$('img',next);
     photo.loading='eager';
     try{if(photo.decode)await photo.decode()}
     catch{
       if(id===version){desired=index;status.textContent='照片尚未载入，请重试。'}
       return;
     }
     if(id!==version)return;
     pictures[index].hidden=true;
     next.hidden=false;
     next.setAttribute('data-open','');
     index=desired;
     $('.frame-number',reel).textContent=pad(index+1)+' / '+pad(pictures.length);
     status.textContent='第 '+(index+1)+' 张，共 '+pictures.length+' 张。'+$('figcaption',next).textContent;
   }
   for(const button of all('button[data-step]',reel))button.addEventListener('click',()=>move(Number(button.dataset.step)));
   reel.addEventListener('keydown',event=>{
     if(!['ArrowLeft','ArrowRight'].includes(event.key)||event.metaKey||event.altKey||event.ctrlKey)return;
     event.preventDefault();move(event.key==='ArrowRight'?1:-1);
   });
   reel.addEventListener('pointerdown',event=>{
     if(!event.isPrimary||event.button!==0||!event.target.closest('figure')){origin=null;return}
     origin={x:event.clientX,y:event.clientY,id:event.pointerId};
     reel.setPointerCapture?.(event.pointerId);
   });
   reel.addEventListener('dragstart',e=>e.preventDefault());
   reel.addEventListener('pointercancel',()=>{origin=null});
   reel.addEventListener('pointerup',event=>{
     if(!origin || origin.id!==event.pointerId)return;
     const dx=event.clientX-origin.x,dy=event.clientY-origin.y;
     origin=null;
     if(Math.abs(dx)>44&&Math.abs(dx)>1.55*Math.abs(dy))move(dx>0?-1:1);
   });
 }
 for(const link of all('[data-goto]')){
   link.addEventListener('click',e=>{
     if(e.button||e.metaKey||e.shiftKey||e.altKey||e.ctrlKey)return;
     const button=all('[data-filter]').find(btn=>btn.dataset.filter===link.dataset.goto);
     button?.click();
   });
 }
 // Leave the linked course and its data untouched. Read the same exported
 // values as the original project page; never recalculate them in the browser.
 const options=$('[data-model-options]'), data=window.PROJECT_RESULTS;
 if(options&&data){
    const buttons=all('[data-size]',options);
    const valid=n=>{
      const t=data.models?.['LR'+n]?.test;
      return !!t && [t.auc,t.fn,t.fp].every(Number.isFinite);
    };
    if(buttons.every(btn=>valid(btn.dataset.size))&&Number.isFinite(data.split?.test?.n)){
      const show=n=>{
        const t=data.models['LR'+n].test;
        const row=(label,value)=>{
          const s=document.createElement('span'),b=document.createElement('b');
          s.textContent=label;b.textContent=value;s.appendChild(b);return s;
        };
        for(const btn of buttons)btn.setAttribute('aria-pressed',String(btn.dataset.size===n));
        $('.study-readout').replaceChildren(row('测试 AUC',t.auc.toFixed(4)),
          row('样本',data.split.test.n),row('漏判',t.fn),row('误报',t.fp));
      };
      for(const btn of buttons)btn.addEventListener('click',()=>show(btn.dataset.size));
      show('30');options.hidden=false;
    }
 }
})();

/* A few scene-specific cues, kept in the world coordinates of the panorama.
   No photo filters, autoplay or motion when the reader has left the scene. */
(() => {
 'use strict';
 const canvas=document.querySelector('.lake-air'),ctx=canvas?.getContext('2d');
 if(!ctx || !('IntersectionObserver' in window))return;
 const art=canvas.parentElement,day=art.querySelector('.view-day'),root=document.documentElement;
 const key=document.querySelector('.stations .here').getAttribute('href').split('/')[1];
 const reduced=matchMedia('(prefers-reduced-motion:reduce)');
 let visible=false, raf=0, last=0, t=0, ratio=1, scale=1, originX=0, originY=0;
 const tau=2*Math.PI;
 const {sin,cos}=Math;
 const frac=x=>x-Math.floor(x);
 const seeds=Array.from({length:34},(_,i)=>[
   frac(.3717*i+.41),frac(.61803*i+.1625),frac(.827*i+.62),frac(.2587*i+.1)
 ]);
 const resize=()=>{
   const w=canvas.clientWidth,h=canvas.clientHeight;
   ratio=Math.min(1.4,window.devicePixelRatio||1);
   canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio);
   const offset=parseFloat(getComputedStyle(day).objectPosition)*.01;
   scale=Math.max(w/1868,h/842);
   originX=(w-1868*scale)*offset;originY=(h-842*scale)*.5;
   ctx.setTransform(ratio*scale,0,0,ratio*scale,originX*ratio,originY*ratio);
 };
 function clear(){
   ctx.clearRect(-originX/scale-1,-originY/scale-1,canvas.width/(scale*ratio)+3,canvas.height/(scale*ratio)+3);
 }
 // Reflections stay on the lake; the centre of the twinkle shifts with each wave.
 function water(x0,y0,w,h,n,night){
   ctx.save();ctx.lineCap='round';
   ctx.strokeStyle=night?'#ffecab':'#ffffff';
   for(let i=0;i<n;i++){
     const [a,b,c,d]=seeds[i],u=t*(1.1+d)+a*32,s=Math.max(0,sin(u));
     if(!s)continue;
     const x=x0+b*w+sin(u*.74)*9,y=y0+c*h+cos(u*.68)*1.6;
     const radius=(3+a*9)*s;
     ctx.lineWidth=1.3+c;ctx.globalAlpha=s*s*.9;ctx.beginPath();ctx.moveTo(x-radius,y);ctx.lineTo(x+radius,y);
     if(i%5===1&&s>.9){ctx.moveTo(x,y-s*5);ctx.lineTo(x,y+s*5)}
     ctx.stroke();
   }
   ctx.restore();
 }
 function glints(minX,minY,w,h,n,night){
   ctx.save();
   ctx.fillStyle=night?'#fff2ac':'#fffef1';
   if(night){ctx.shadowColor='#ffd078';ctx.shadowBlur=6}
   for(let i=0;i<n;i++){
      const [a,b,c,d]=seeds[i],phase=t*(.77+d)+a*24;
      const x=minX+w*a+sin(phase*.6)*17,y=minY+h*b+cos(phase*.65)*12;
      ctx.globalAlpha=(.5-.5*cos(phase))**2*.91;
      ctx.beginPath();ctx.arc(x,y,.9+c*2.1,0,tau);ctx.fill();
   }
   ctx.restore();
 }
 function leaves(petal,night){
   ctx.save();
   const n=petal?10:6;
   for(let i=0;i<n;i++){
     const [a,b,c,d]=seeds[i],q=frac(t*(.04+c*.029)+b);
     const w=t*1.3+b*18;
     const x=1130+a*880-410*q+sin(w)*46+cos(q*1.5*tau)*60;
     const y=12+q*738+cos(w*1.25)*18;
     // Keep Lemon's face and the basketball backboard in clear view.
     const behind=petal && (x-1370)**2/34000+(y-392)**2/31000<1;
     if(behind)continue;
     ctx.save();ctx.translate(x,y);ctx.rotate(w*.92+sin(q*13));ctx.scale(.64+.79*d,.2+Math.abs(cos(w*.74))*.96);
     ctx.globalAlpha=Math.min(1,q*7,(1-q)*5)*.87;
     ctx.fillStyle=petal?(i%2?'#ffb5c9':'#ffe0e4'):(night?'#e4df78':i%2?'#e6ed70':'#b6d958');
     ctx.beginPath();ctx.moveTo(-9,0);
     if(petal){ctx.bezierCurveTo(-6,-5,8,-8,8,-2);ctx.lineTo(6,0);ctx.lineTo(8,1);ctx.bezierCurveTo(8,6,-2,7,-9,0)}
     else{ctx.quadraticCurveTo(3,-8,11,0);ctx.quadraticCurveTo(0,7,-9,0)}
     ctx.fill();ctx.restore();
   }
   ctx.restore();
 }
 function birds(night){
   const q=frac((t+6)/37),sx=570+q*685;
   ctx.save();ctx.globalAlpha=Math.min(1,6*q,(1-q)*7)*(night?.46:.71);
   ctx.lineCap='round';ctx.strokeStyle=night?'#f6f7df':'#325871';
   for(const [i,dx,dy,z] of [[0,0,0,1],[1,-42,-16,.74],[2,-77,12,.62]]){
      const x=sx+dx,y=169+dy+7*sin(5*q+i)+14*cos(q*5)-q*64;
      const wing=sin(7*t+i*2)*4.5-2;
      ctx.beginPath();ctx.lineWidth=2*z;
      ctx.moveTo(x-10*z,y+wing*z);ctx.quadraticCurveTo(x-3*z,y+wing/2-2*z,x,y);
      ctx.quadraticCurveTo(x+4*z,y+wing/2-4*z,x+11*z,y+wing*z);
      ctx.stroke();
   }
   ctx.restore();
 }
 function meteor(){
   const q=frac((t+3)/15);
   if(q>.084)return;
   const s=q/.084,x=1070-245*s,y=58+84*s;
   const g=ctx.createLinearGradient(x,y,x+160,y-55);
   g.addColorStop(0,'#fffdeb');g.addColorStop(1,'#bdffff00');
   ctx.save();ctx.lineWidth=2;ctx.globalAlpha=Math.sin(s*Math.PI)*.86;
   ctx.strokeStyle=g;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x+160,y-55);ctx.stroke();ctx.restore();
 }
 const scenes={
   sports(n){leaves(false,n);water(730,515,400,40,14,n)},
   research(n){water(1045,668,320,72,14,n);glints(784,62,370,128,9,n);if(n)meteor()},
   me(n){water(502,550,700,109,28,n);glints(1280,113,525,230,18,n)},
   places(n){birds(n);water(517,492,419,109,17,n);glints(1310,375,470,155,10,n)},
   pets(n){leaves(true,n);water(694,485,238,53,14,n)}
 };
 function frame(now){
   raf=requestAnimationFrame(frame);
   if(now-last<1000/32)return;
   if(last)t+=Math.min(.1,(now-last)/1000);
   last=now;
   clear();scenes[key]?.(root.dataset.hour==='night');
 }
 const update=()=>{
   const play=visible&&!document.hidden&&!document.querySelector('dialog[open]')&&
     !reduced.matches&&root.dataset.motion==='on';
   if(play&&!raf){last=0;raf=requestAnimationFrame(frame)}
   if(!play&&raf){cancelAnimationFrame(raf);raf=0;clear()}
 };
 const observer=new MutationObserver(update);
 observer.observe(root,{attributeFilter:['data-motion']});
 for(const dialog of document.querySelectorAll('dialog'))observer.observe(dialog,{attributeFilter:['open']});
 new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;update()}).observe(canvas);
 if('ResizeObserver' in window)new ResizeObserver(resize).observe(art);
 else addEventListener('resize',resize,{passive:true});
 document.addEventListener('visibilitychange',update);
 addEventListener('pageshow',update);
 resize();
})();
