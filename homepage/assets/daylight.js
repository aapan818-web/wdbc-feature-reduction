/* A single choice for the five stops and their map. The Nightline train
   is deliberately lit as an evening train in both modes. */
(() => {
  'use strict';
  const key='gavin-lake-light', root=document.documentElement;
  const buttons=[...document.querySelectorAll('[data-light-switch]')];
  const map=document.getElementById('atlas');
  const meta=document.querySelector('[name="theme-color"]');
  const preference=()=>{try{return localStorage.getItem(key)}catch{return null}};
  const display=()=>root.dataset.hour==='night';
  const targets=[...document.querySelectorAll('[data-time-art]')];
  const art=targets.find(x=>x.matches('.land-board,.view-art'));
  let intent=display(), pending=0, lazy;
  const live=document.createElement('span');
  live.setAttribute('role','status');live.className='sr';
  (map||document.body).appendChild(live);

  // Clone no resource until the user asks for the evening art. The map has
  // its own source selectors to keep paths on the same bridges after rotation.
  async function preload(el){
    if(!el) return;
    if(el.dataset.lit==='yes')return;
    const image=el.querySelector('[data-night]');
    if(!image) return;
    for(const s of el.querySelectorAll('[data-night-src]')) {
      if(!s.srcset)s.srcset=s.dataset.nightSrc;
    }
    if(!image.hasAttribute('src')||image.complete&&!image.naturalWidth)image.src=image.dataset.night;
    if(typeof image.decode==='function') {
      try{await image.decode()}catch(err){
        if(!image.naturalWidth){
          // Picture sources can switch between initiating and decoding a request.
          await image.decode();
        }
      }
    }else if(!image.complete) {
      await new Promise((resolve,reject)=>{image.onload=resolve;image.onerror=reject});
    }
    if(!image.naturalWidth)throw Error('Evening illustration unavailable');
    el.dataset.lit='yes';
  }
  function labels(){
    const night=display(), title=night?'切换到白天':'切换到夜景';
    for(const button of buttons) {
      button.hidden=false;
      button.setAttribute('aria-label',title);button.title=title;
      button.querySelector('[data-light-name]').textContent=night?'白天':'夜景';
    }
    if(meta && (!map||map.open))meta.content=night?'#173653':'#c8e6f4';
    else if(meta)meta.content='#071829';
  }
  const readyThumb=el=>{if(display())preload(el).catch(()=>{})};
  if('IntersectionObserver' in window) {
    lazy=new IntersectionObserver(events=>events.forEach(e=>{
      if(e.isIntersecting&&display())readyThumb(e.target);
    }),{rootMargin:'450px'});
    for(const thumb of targets.filter(t=>t!==art))lazy.observe(thumb);
  }
  function updateThumbs() {
    if(display())for(const el of targets.filter(t=>t!==art)){
      if(!lazy || el.getBoundingClientRect().top<innerHeight+450)readyThumb(el);
    }
  }
  function apply(night,save){
    root.dataset.hour=night?'night':'day';intent=night;
    if(save)try{localStorage.setItem(key,root.dataset.hour)}catch{}
    labels();updateThumbs();
    if(save)live.textContent=night?'已切换到夜景':'已切换到白天';
  }
  let blend=null;
  function change(night,save,id){
    if(!save||root.dataset.motion!=='on'||!document.startViewTransition||
       display()===night||document.visibilityState!=='visible'){
      apply(night,save);return;
    }
    root.dataset.shifting='true';
    try{
      const transition=document.startViewTransition(()=>{if(id===pending)apply(night,save)});
      // A newer tap can supersede the blend before its first frame.
      // Browsers reject ready in that case even though the DOM update succeeds.
      transition.ready.catch(()=>{});
      blend=transition;
      transition.finished.catch(()=>{}).finally(()=>{
        if(blend===transition){delete root.dataset.shifting;blend=null}
      });
    }catch{
      delete root.dataset.shifting;
      apply(night,save);
    }
  }
  async function choose(night,save=false){
    const id=++pending;
    intent=night;
    blend?.skipTransition();
    buttons.forEach(b=>b.removeAttribute('aria-busy'));
    if(!night||map&&!map.open){change(night,save,id);return}
    buttons.forEach(b=>b.setAttribute('aria-busy','true'));
    try{
      await preload(art);
      if(id===pending)change(true,save,id);
    }catch{
      if(id===pending) {
        apply(false,false);
        live.textContent='夜景暂时未能载入，点击月亮重试。';
        for (const btn of buttons)btn.title=live.textContent;
      }
    }finally{
      if(id===pending)buttons.forEach(b=>b.removeAttribute('aria-busy'));
    }
  }
  labels();
  buttons.forEach(btn=>btn.addEventListener('click',()=>choose(!intent,true)));
  choose(intent);
  if(map){
    new MutationObserver(()=>{
      if(map.open)choose(intent);
      else labels();
    }).observe(map,{attributeFilter:['open']});
    const warm=()=>{if(intent)preload(art).catch(()=>{})};
    const trigger=document.querySelector('[data-open-map]');
    for(const ev of ['pointerover','focus','pointerdown'])trigger?.addEventListener(ev,warm);
    if(location.hash.startsWith('#map'))warm();
  }
  // Session restoration may use a cached page with the old sky state.
  addEventListener('pageshow',e=>{
    const last=preference();
    if(e.persisted&&last!==null)choose(last==='night');
  });
  addEventListener('storage',e=>{if(e.key===key)choose(e.newValue==='night')});
})();

/* Only the personal pages share the transition. Hand off to the independent
   project, photo downloads and external destinations as regular navigation. */
addEventListener('pageswap',event=>{
 const transition=event.viewTransition;
 if(!transition)return;
 const destination=event.activation?.entry?.url;
 const here=new URL(document.querySelector('.world-stop')?'../':'./',location.href).href;
 const allowed=destination&&destination.startsWith(here)&&/^(?:(?:sports|research|me|places|pets)\/)?(?:index\.html)?(?:[?#].*)?$/.test(destination.substring(here.length));
 if(!allowed||document.documentElement.dataset.motion==='off'){
   transition.ready.catch(()=>{});
   transition.skipTransition();
 }
});
