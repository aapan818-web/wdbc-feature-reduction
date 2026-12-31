/* Public routes work both under a GitHub Pages prefix and on a disconnected file system. */
(() => {
 'use strict';
 const $=(q,el=document)=>el.querySelector(q);
 const $$=(q,el=document)=>[...el.querySelectorAll(q)];
 if(location.protocol==='file:') {
   for(const link of $$('a[href]')){
     const dest=link.getAttribute('href');
     if(!/^([a-z]+:|#|\/)/i.test(dest))link.setAttribute('href',dest.replace(/\/(?=#|$)/,'/index.html'));
   }
 }
 const menu=$('.index-menu');
 if(menu){
   document.addEventListener('click',e=>{if(!menu.contains(e.target)||e.target.closest('a'))menu.open=false});
   document.addEventListener('keydown',e=>{
     if(e.key==='Escape'&&menu.open){
       menu.open=false;menu.querySelector('summary').focus({preventScroll:true})
     }
   });
   menu.addEventListener('focusout', e=>{if(e.relatedTarget&&!menu.contains(e.relatedTarget))menu.open=false});
 }
 const follow=()=>{const card=$('.social-drawer');if(card)card.open=true};
 $$('a[href="#follow"]').forEach(a=>a.addEventListener('click',follow));
 if(location.hash==='#follow')follow();
 for(const toggle of $$('[data-motion-toggle]')){
   const title=()=>{toggle.title=toggle.getAttribute('aria-label')};
   title();new MutationObserver(title).observe(toggle,{attributes:true,attributeFilter:['aria-label']});
 }
 const stops=$$('.stop');
 if(stops.length){
    const light=station=>stops.forEach(s=>s.classList.toggle('is-lit',s===station));
    const line=$('.quick-travel');
    let remembered=stops[0];
    light(remembered);
    stops.forEach(s=>{
      s.addEventListener('pointerenter',e=>{if(e.pointerType!=='touch')light(s)});
      s.addEventListener('focus',()=>light(s));
      s.addEventListener('click',()=>{remembered=s;light(s)});
    });
    line.addEventListener('pointerleave',()=>light(stops.find(s=>s.matches(':focus-visible'))||remembered));
    line.addEventListener('focusout',e=>{if(!line.contains(e.relatedTarget))light(remembered)});
 }
})();

(() => {
 'use strict';
 const atlas=document.getElementById('atlas');
 if(!atlas?.showModal)return;
 const $=s=>atlas.querySelector(s);
 const root=document.documentElement;
 const trigger=document.querySelector('[data-open-map]');
 const stage=$('.land-stage'),board=$('.land-board'),image=$('.atlas-illustration');
 const runner=$('.traveler'),line=$('.trail'),ctx=line.getContext('2d');
 const pins=[...atlas.querySelectorAll('[data-pin]')],pinFor=k=>pins.find(p=>p.dataset.pin===k);
 const status=$('[data-travel-status]'),panel=$('.arrival'),hint=$('.map-hint');
 const reduce=()=>root.dataset.motion!=='on';
 const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
 const lerp=(a,b,f)=>a+(b-a)*f;
 const storageKey='gavin-lakeside-visited-1';
 const fileMode=location.protocol==='file:';
 const keys=pins.map(p=>p.dataset.pin);
 const kind=()=>matchMedia('(max-aspect-ratio:17/20)').matches?'portrait':matchMedia('(max-aspect-ratio:5/4)').matches?'square':'wide';
 // Pixel coordinates measured on each independent painting: tower centre and height,
 // pin attachment, landmark hit ellipse, and the actual intersections of every bridge.
 const plates={
  wide:{w:1586,h:992,tower:[809,337,232],suffix:'',start:[802,469],
   dots:{me:[810,219],places:[365,219],research:[1266,204],sports:[301,561],pets:[1260,545]},
   land:{me:[800,385,166,130],places:[363,258,216,112],research:[1270,259,199,108],sports:[318,620,236,119],pets:[1274,635,219,125]},
   path:{
    sports:[[771,469],[718,474],[685,488],[635,496],[587,507],[547,523],[503,552],[452,573],[418,588],[376,611],[323,639]],
    places:[[746,462],[687,430],[642,412],[586,398],[538,380],[493,354],[461,344],[429,343],[383,332],[344,319],[373,303],[323,280],[375,257]],
    research:[[851,463],[899,430],[944,413],[1007,388],[1059,356],[1106,341],[1144,335],[1176,313],[1215,295],[1271,291]],
    pets:[[860,472],[893,482],[959,505],[996,528],[1033,552],[1088,578],[1126,596],[1161,631],[1207,656]]
   }},
  portrait:{w:894,h:1760,tower:[452,743,224],suffix:'-portrait',start:[447,870],
   dots:{me:[452,660],places:[177,597],research:[717,588],sports:[176,973],pets:[719,966]},
   land:{me:[450,790,141,133],places:[170,673,174,107],research:[713,664,184,114],sports:[170,1044,174,115],pets:[719,1042,171,115]},
   path:{
    sports:[[413,870],[361,894],[316,920],[288,949],[255,991],[228,1016],[190,1047]],
    places:[[403,858],[371,829],[320,804],[281,779],[242,748],[204,739],[173,722],[186,705],[158,684],[194,662]],
    research:[[498,861],[523,824],[554,811],[594,777],[626,748],[642,734],[658,704],[683,694],[713,690]],
    pets:[[494,868],[541,897],[563,916],[597,955],[624,987],[650,1009],[654,1055],[688,1072]]
   }},
  square:{w:1254,h:1254,tower:[626,502,211],suffix:'-square',start:[619,617],
   dots:{me:[625,394],places:[270,370],research:[998,352],sports:[248,711],pets:[1006,698]},
   land:{me:[629,538,150,132],places:[258,429,186,103],research:[994,430,178,92],sports:[240,776,195,105],pets:[1002,772,175,116]},
   path:{
    sports:[[578,614],[511,643],[463,660],[424,686],[381,718],[332,739],[282,757],[242,784]],
    places:[[573,612],[526,582],[476,570],[404,544],[364,519],[321,508],[284,501],[255,471],[279,452],[247,430]],
    research:[[674,607],[716,584],[780,554],[825,526],[863,506],[904,495],[919,468],[952,454],[1003,459]],
    pets:[[672,618],[731,645],[771,661],[817,710],[872,740],[910,769],[952,800]]
   }}
 };
 let visited=new Set();
 try{
   const saved=JSON.parse(localStorage.getItem(storageKey));
   if(Array.isArray(saved))visited=new Set(saved.filter(k=>keys.includes(k)));
 }catch{}
 let plate,paths,point='me',selected='',size,frameId=0,position,backtrack;
 let cam={x:0,y:0,z:1},click=null,gesture=null,launchId=0;
 const pointers=new Map();
 const marked=()=>/^#map(?:-(sports|me|research|places|pets))?$/.exec(location.hash);
 const reward=$('.sky-print');
 function wallpaper(){
   if(!plate)return;
   // Keep the commemorative night plate. By day save the full window
   // artwork, including its own tablet crop when available.
   const evening=root.dataset.hour==='night';
   const day=document.querySelector('.rail-illustration');
   reward.href=evening?'assets/nightline/cabin'+plate.suffix+'.webp':day.currentSrc||day.src;
 }
 addEventListener('lake-light',wallpaper);
 document.querySelector('.rail-illustration')?.addEventListener('load',wallpaper);
 const updateProgress=()=>{
   $('[data-progress]').textContent='已探索 '+visited.size+' / '+pins.length;
   reward.hidden=visited.size!==pins.length;
   pins.forEach(p=>p.classList.toggle('visited',visited.has(p.dataset.pin)));
 };
 // Camera target and displayed position are kept separate while zoom eases.
 // Read the displayed position on direct manipulation to avoid a jump mid-gesture.
 let drawn=null,focusFrame=0,hovered='';
 const displayCamera=({x,y,z})=>{
   drawn={x,y,z};
   board.style.transform='translate3d('+x+'px,'+y+'px,0) scale('+z+')';
   board.style.setProperty('--counter-scale',1/z);
   board.style.setProperty('--body-scale',Math.min(1,1.35/z));
 };
 function showHover(k=''){
   if(k===hovered)return;
   pinFor(hovered)?.classList.remove('is-near');
   pinFor(k)?.classList.add('is-near');hovered=k;
   stage.classList.toggle('over-island',!!k);
 }
 function islandAt(px,py){
   if(!drawn||!size)return '';
   const {x,y,z}=drawn;
   const u=(px-x)/(z*size.sx),v=(py-y)/(z*size.sy);
   return Object.entries(plate.land).find(([_,[cx,cy,rx,ry]])=>Math.hypot((u-cx)/rx,(v-cy)/ry)<1)?.[0]||'';
 }
 function commitCamera(ease=false){
   cancelAnimationFrame(focusFrame);focusFrame=0;showHover();
   const {W,H,w,h,ox,oy}=size,z=cam.z;
   cam.x=clamp(cam.x,W-w*z,0);cam.y=clamp(cam.y,H-h*z,0);
   if(z===1){cam.x=ox;cam.y=oy}
   $('[data-zoom=in]').disabled=z>=2.599;
   $('[data-zoom=out]').disabled=z<=1.001;
   stage.classList.toggle('zooming',z>1);
   if(!drawn||!ease||reduce()||(cam.z===drawn.z&&cam.x===drawn.x&&cam.y===drawn.y)){
     displayCamera(cam);return;
   }
   const src=drawn,target={...cam},start=performance.now();
   function step(now){
     const t=clamp((now-start)/235,0,1);
     if(t===1||reduce()||!atlas.open){displayCamera(target);focusFrame=0;return}
     const p=1-(1-t)**3;
     displayCamera({x:lerp(src.x,target.x,p),y:lerp(src.y,target.y,p),z:lerp(src.z,target.z,p)});
     focusFrame=requestAnimationFrame(step);
   }
   focusFrame=requestAnimationFrame(step);
 }
 const homeView=(ease=false)=>{cam={x:size.ox,y:size.oy,z:1};commitCamera(ease)};
 function moveSpr(pos,frame=0,row=1,flip=false){
   position=pos;
   runner.style.left=pos[0]/plate.w*100+'%';runner.style.top=pos[1]/plate.h*100+'%';
   const sprite=runner.firstElementChild;
   sprite.firstElementChild.style.transform='translate('+(-25*frame)+'%,'+(-50*row)+'%)';
   sprite.style.transform='scaleX('+(flip?-1:1)+')';
 }
 function drawLine(nodes=[]){
   ctx.clearRect(0,0,size.w,size.h);if(nodes.length<2)return;
   ctx.save();ctx.beginPath();
   nodes.forEach(([x,y],i)=>ctx[i?'lineTo':'moveTo'](x*size.sx,y*size.sy));
   ctx.lineJoin='round';ctx.lineCap='round';
   ctx.strokeStyle='#07547694';ctx.lineWidth=3.5/cam.z;ctx.stroke();
   ctx.setLineDash([1.7/cam.z,6/cam.z]);ctx.lineWidth=2.35/cam.z;ctx.strokeStyle='#f7fffe';ctx.stroke();
   ctx.restore();
 }
 function settle(){
   cancelAnimationFrame(frameId);runner.classList.remove('running');
   if(!paths)return;
   backtrack=paths[point].slice().reverse();moveSpr(backtrack[0]);drawLine()
 }
 function resetTouch(){pointers.clear();gesture=click=null}
 function setup(){
   if(!atlas.open)return;
   resetTouch();showHover();
   const type=kind();plate=plates[type];
   wallpaper();
   const W=stage.clientWidth,H=stage.clientHeight, ratio=plate.w/plate.h;
   let w=Math.max(W,H*ratio),h=w/ratio;
   // Limit cropping at tablet and very wide aspect ratios, so both far islands remain usable.
   if(w>W*1.32)w=W*1.32;
   if(h>H*1.37&&type!=='portrait')h=H*1.37;
   const oy=-(h-H)*(type==='portrait'?.515:type==='square'?.44:.33);
   size={type,W,H,w,h,ox:(W-w)/2,oy,sx:w/plate.w,sy:h/plate.h};
   board.style.width=w+'px';board.style.height=h+'px';
   board.style.setProperty('--sprite-size',clamp(Math.min(w,h)*.077,40,92)+'px');
   const density=Math.min(1.55,window.devicePixelRatio||1,2200/Math.max(w,h));
   line.width=Math.round(w*density);line.height=Math.round(h*density);ctx.setTransform(density,0,0,density,0,0);
   paths={me:[plate.start]};
   for(const [k,points] of Object.entries(plate.path))paths[k]=[plate.start,...points];
   pins.forEach(pin=>{
     const [x,y]=plate.dots[pin.dataset.pin];
     pin.style.left=(x*size.sx)+'px';
     pin.style.top=(y*size.sy)+'px';
   });
   homeView();
   const leftBar=$('.map-heading').getBoundingClientRect(),rightBar=$('.sky-print:not([hidden]),.atlas-bar [data-light-switch]:not([hidden]),.atlas-bar [data-motion-toggle]').getBoundingClientRect();
   pins.forEach(p=>{
     const rawX=parseFloat(p.style.left)+size.ox;
     const x=clamp(rawX,p.offsetWidth/2+7,W-p.offsetWidth/2-7);
     const nearActions=(x-p.offsetWidth/2<leftBar.right+4||x+p.offsetWidth/2>rightBar.left-8);
     const clearance=nearActions?Math.max(leftBar.bottom,rightBar.bottom)+6:8;
     p.style.left=(x-size.ox)+'px';
     p.style.top=Math.max(clearance+p.offsetHeight-size.oy,parseFloat(p.style.top))+'px';
   });
   settle();window.Nightline?.onMap(size);
 }
 // Each route starts where the previous animation actually was, even with rapid taps.
 function travel(k){
   if(point===k){if(!runner.classList.contains('running'))settle();return}
   cancelAnimationFrame(frameId);
   const from=backtrack||[position,plate.start],nodes=from.concat(paths[k].slice(1));
   const pivot=from.length-1;
   point=k;
   if(reduce()){settle();return}
   const lengths=[0];let total=0;
   for(let i=1;i<nodes.length;i++){
     total+=Math.hypot((nodes[i][0]-nodes[i-1][0])*size.sx,(nodes[i][1]-nodes[i-1][1])*size.sy);
     lengths.push(total);
   }
   if(total<.1){settle();return}
   const ms=clamp(total/Math.max(225,size.w*.345)*1000,530,1820);
   const start=performance.now();
   runner.classList.add('running');
   function step(now){
     const f=clamp((now-start)/ms,0,1);
     if(f>=1||reduce()||!atlas.open){settle();return}
     const dist=total*(f*.65+.35*f*f*(3-2*f));
     let i=1;
     while(i<nodes.length-1&&lengths[i]<dist)i++;
     const a=nodes[i-1],b=nodes[i],p=(dist-lengths[i-1])/Math.max(.01,lengths[i]-lengths[i-1]);
     const pos=[lerp(a[0],b[0],p),lerp(a[1],b[1],p)];
     const left=b[0]<a[0],upward=b[1]<a[1]&&Math.abs(b[1]-a[1])*size.sy>Math.abs(b[0]-a[0])*size.sx*.65;
     moveSpr(pos,Math.floor((now-start)/87)%4,upward?1:0,left);
     backtrack=[pos,...(i<=pivot?nodes.slice(i,pivot+1):nodes.slice(pivot,i).reverse())];
     drawLine([pos,...nodes.slice(i)]);
     frameId=requestAnimationFrame(step);
   }
   frameId=requestAnimationFrame(step)
 }
 function locate(k){
   if(cam.z===1)return;
   const pin=pinFor(k), [x,y]=paths[k].at(-1);
   cam.x=size.W*.5-(x*size.sx+parseFloat(pin.style.left))*.5*cam.z;
   cam.y=size.H*.46-(y*size.sy+parseFloat(pin.style.top))*.5*cam.z;
   commitCamera(true)
 }
 function choose(pin,save=true){
   if(!pin||!atlas.open)return;
   window.Nightline?.finish();
   const {pin:k,photo,desc,action,href}=pin.dataset;
   selected=k;
   const place=pin.querySelector('.place-label').textContent;
   pins.forEach(p=>p.setAttribute('aria-pressed',String(p===pin)));
   // Use a distinct element so a slow image never shows the previous station.
   const old=$('.arrival img');
   if(old.getAttribute('src')!==photo){
      const preview=new Image(156,116);
      preview.alt=place+'的照片';preview.decoding='async';
      preview.className='is-pending';
      preview.onload=preview.onerror=()=>preview.classList.remove('is-pending');
      old.replaceWith(preview);preview.src=photo;
   }
   $('.arrival-copy h3').textContent=place;$('.arrival-copy p').textContent=desc;
   $('.map-go').href=href+(fileMode?'index.html':'');$('.map-go span').textContent=action;
   hint.hidden=true;panel.hidden=false;
   const rewardNew=visited.size===pins.length-1&&!visited.has(k);
   visited.add(k);updateProgress();
   try{localStorage.setItem(storageKey,JSON.stringify([...visited]))}catch{}
   locate(k);travel(k);
   status.textContent='已选择'+place+'。'+desc+' 按回车'+action+'。'+(rewardNew?'已探索全部地点，可以保存列车壁纸。':'');
   if(save)history.replaceState(history.state,'','#map-'+k);
 }
 function clear(){
   selected='';hint.hidden=false;panel.hidden=true;
   pins.forEach(p=>p.setAttribute('aria-pressed','false'));
   status.textContent='';
 }
 function dismiss(){
   const prev=pinFor(selected);clear();history.replaceState(history.state,'','#map');
   prev?.focus({preventScroll:true});
 }
 function zoomAt(n,x=size.W/2,y=size.H/2,fixed=cam){
    const z=clamp(n,1,2.6);
    cam={x:x-(x-fixed.x)*z/fixed.z,y:y-(y-fixed.y)*z/fixed.z,z};
    commitCamera(false)
 }
 function zoomBy(delta){
   const z=clamp(Math.round((cam.z+delta)*10)/10,1,2.6);
   const x=size.W/2,y=size.H/2;
   cam={x:x-(x-cam.x)*z/cam.z,y:y-(y-cam.y)*z/cam.z,z};
   if(selected&&z>1)locate(selected);else commitCamera(true)
 }
 for(const p of pins){
   p.addEventListener('click',()=>choose(p));
   p.addEventListener('focus',()=>{if(p.matches(':focus-visible'))locate(p.dataset.pin)});
 }
 $('.arrival-close').addEventListener('click',dismiss);
 stage.addEventListener('pointerleave',()=>showHover());
 $('[data-zoom=fit]').addEventListener('click',()=>homeView(true));
 $('[data-zoom=out]').addEventListener('click',()=>zoomBy(-.4));
 $('[data-zoom=in]').addEventListener('click',()=>zoomBy(.4));
 stage.addEventListener('wheel',e=>{
   if(e.ctrlKey||e.metaKey)return;
   e.preventDefault();
   const delta=clamp(e.deltaY*(e.deltaMode===0?.002:.04),-.25,.25);
   zoomAt(drawn.z-delta,e.clientX,e.clientY,drawn)
 },{passive:false});
 const distance=()=>{
   const [a,b]=[...pointers.values()];
   return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.max(1,Math.hypot(a.x-b.x,a.y-b.y))};
 };
 stage.addEventListener('pointerdown',e=>{
   if(e.button!==0||e.target.closest('button')||pointers.size>1)return;
   if(focusFrame){cam={...drawn};commitCamera()}
   pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});stage.setPointerCapture(e.pointerId);
   if(pointers.size===2){click=null;gesture={...distance(),cam:{...cam}};return}
   click={x:e.clientX,y:e.clientY,startX:cam.x,startY:cam.y,id:e.pointerId};
 });
 stage.addEventListener('pointermove',e=>{
   if(!pointers.has(e.pointerId)){
     if(e.pointerType!=='touch'&&!gesture&&!focusFrame)showHover(e.target.closest('button')?'':islandAt(e.clientX,e.clientY));
     return
   }
   pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
   if(gesture&&pointers.size===2){
     const p=distance(),z=clamp(gesture.cam.z*p.d/gesture.d,1,2.6);
     cam={x:p.x-(gesture.x-gesture.cam.x)*z/gesture.cam.z,y:p.y-(gesture.y-gesture.cam.y)*z/gesture.cam.z,z};
     commitCamera();return;
   }
   if(!click||click.id!==e.pointerId||cam.z<=1)return;
   cam.x=click.startX+e.clientX-click.x;cam.y=click.startY+e.clientY-click.y;commitCamera()
 });
 stage.addEventListener('pointercancel',resetTouch);
 stage.addEventListener('pointerup',e=>{
   if(!pointers.has(e.pointerId))return;
   pointers.delete(e.pointerId);
   if(gesture){gesture=null;click=null;return}
   if(!click||click.id!==e.pointerId)return;
   const tapped=Math.hypot(e.clientX-click.x,e.clientY-click.y)<8;
   click=null;
   if(!tapped)return;
   const zone=islandAt(e.clientX,e.clientY);
   if(zone)choose(pinFor(zone));
   else if(selected)dismiss();
 });
 const dirs={me:['places','pets','research','sports'],sports:['places','me','places','pets'],places:['sports','research','research','me'],research:['places','pets','places','me'],pets:['me','research','research','sports']};
 atlas.addEventListener('keydown',e=>{
   if(e.metaKey||e.ctrlKey||e.altKey)return;
   if(atlas.hasAttribute('data-flying')&&['Enter',' ','Tab'].includes(e.key)){
     e.preventDefault();window.Nightline?.finish();return;
   }
   const i=['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','a','d','w','s'].indexOf(e.key);
   if(i>=0){
     e.preventDefault();
     const pin=pinFor(dirs[point][i%4]);choose(pin);pin.focus({preventScroll:true});
   } else if(['+','=','-'].includes(e.key)){
     e.preventDefault();window.Nightline?.finish();zoomBy(e.key==='-'?-.4:.4)
   } else if(e.key==='Enter'&&selected&&(e.target===stage||e.target===pinFor(selected)||e.target===atlas)){
     e.preventDefault();$('.map-go').click()
   }
 });
 // An event from a history-driven close may be delivered between popstate
 // and hashchange of the next visit. Never turn that event into a second Back.
 let historyCloses=0;
 function syncHash(animate=false){
   const m=marked();
   if(!m){if(atlas.open){historyCloses++;window.Nightline?.finish();atlas.close()}return}
   if(!atlas.open){
     point='me';clear();updateProgress();atlas.showModal();
     setup();stage.focus({preventScroll:true});
     if(animate===true&&!reduce())window.Nightline?.fly(size,plate.tower,false);
   }
   if(m[1]&&m[1]!==selected)choose(pinFor(m[1]),false);
   else if(!m[1])clear();
 }
 trigger.hidden=false;
 trigger.addEventListener('click',async e=>{
   if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
   e.preventDefault();
   if(trigger.hasAttribute('aria-busy'))return;
   const id=++launchId, from=location.href;
   trigger.setAttribute('aria-busy','true');
   // Wait for the selected light and image before starting the camera.
   try {
     if(window.LakeLight)await window.LakeLight.ready(board);
     else if(!image.complete||!image.naturalWidth)await image.decode();
   } catch {
     trigger.removeAttribute('aria-busy');trigger.querySelector('span').textContent='重新加载地图';
     if(!image.naturalWidth)image.src=image.currentSrc||image.src;
     return;
   }
   if(id!==launchId||from!==location.href){trigger.removeAttribute('aria-busy');return}
   trigger.removeAttribute('aria-busy');trigger.querySelector('span').textContent='开启旅程';
   if(scrollY>1)window.scrollTo({top:0,behavior:'instant'});
   history.pushState({gavinView:'atlas'},'','#map');
   syncHash(true);
 });
 async function leave(){
   if(window.LakeLight?.busy&&!atlas.dataset.flying){
     // Do not run the entire return underneath a screen transition.
     try{await window.LakeLight.ready(document.querySelector('.cabin-lens'))}catch{}
   }
   if(!atlas.open||atlas.dataset.flying==='return')return;
   const close=()=>{if(atlas.open)atlas.close()};
   if(!reduce()&&window.Nightline&&!atlas.dataset.flying&&scrollY<2){
     homeView(true);window.Nightline.fly(size,plate.tower,true,close)
   } else {window.Nightline?.finish();close()}
 }
 $('[data-close-map]').addEventListener('click',leave);
 atlas.addEventListener('cancel',e=>{e.preventDefault();leave()});
 atlas.addEventListener('close',()=>{
   const fromNavigation=historyCloses>0;
   if(fromNavigation)historyCloses--;
   if(atlas.open)return;
   window.Nightline?.finish();cancelAnimationFrame(frameId);resetTouch();
   cancelAnimationFrame(focusFrame);focusFrame=0;showHover();
   runner.classList.remove('running');launchId++;
   if(fromNavigation||!marked())return;
   if(history.state?.gavinView==='atlas')history.back();
   else history.replaceState(null,'',location.pathname+location.search);
 });
 window.addEventListener('resize',()=>{
   if(!atlas.open)return;
   window.Nightline?.finish();setup();
 });
 new MutationObserver(()=>{
   if(!reduce()||!atlas.open||!paths)return;
   settle();commitCamera()
 }).observe(root,{attributes:true,attributeFilter:['data-motion']});
 // The plate is measured from the viewport. A late load must not reset an
 // already zoomed or panned map, especially after changing the lighting.
 image.addEventListener('load',()=>{
   if(atlas.open&&!atlas.dataset.flying&&size?.type!==kind())setup();
 });
 window.addEventListener('hashchange',()=>syncHash());
 window.addEventListener('pageshow',()=>syncHash());
 syncHash();
})();
