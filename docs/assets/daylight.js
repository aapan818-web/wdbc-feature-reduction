/* All personal pages share one clock. The default is morning; change only
   the light, never the selected destination, photo or position on the page. */
(() => {
  'use strict';
  const key='gavin-lake-light', root=document.documentElement;
  const buttons=[...document.querySelectorAll('[data-light-switch],[data-home-light]')];
  const map=document.getElementById('atlas'), board=map?.querySelector('.land-board');
  const hero=document.querySelector('.cabin-lens,.view-art');
  const meta=document.querySelector('[name="theme-color"]');
  const slides=[...document.querySelectorAll('[data-scene]')];
  const tabs=[...document.querySelectorAll('[data-scene-select]')];
  const preference=()=>{try{return localStorage.getItem(key)}catch{return null}};
  const display=()=>root.dataset.hour==='night';
  const extras=[...document.querySelectorAll('[data-time-art]')].filter(t=>t!==hero&&t!==board);
  let intent=display(), pending=0, lazy;
  const live=document.createElement('span');
  live.setAttribute('role','status');live.className='sr';
  document.body.append(live);
  const jobs=new WeakMap();

  // A <picture> uses the same media queries as the camera and the wallpaper.
  // Decode only the chosen plate, including on a restored night visit.
  async function load(el,image,night){
    image.loading='eager';
    if(night){
      for(const s of el.querySelectorAll('[data-night-src]')){
        if(!s.srcset)s.srcset=s.dataset.nightSrc;
      }
    }
    const url=night?image.dataset.night:image.dataset.src;
    if(url&&(!image.hasAttribute('src')||image.complete&&!image.naturalWidth))image.src=url;
    if(typeof image.decode==='function'){
      try{await image.decode()}catch{
        // A responsive source can change while the device is rotating.
        if(!image.complete||!image.naturalWidth)await image.decode();
      }
    }else if(!image.complete){
      await new Promise((resolve,reject)=>{image.onload=resolve;image.onerror=reject});
    }
    if(!image.naturalWidth)throw Error('Unable to load scene');
    if(night)el.dataset.lit='yes';
  }
  function prepare(el,night=display()){
    const image=el?.querySelector(night?'[data-night]':'.view-day,.atlas-illustration');
    if(!image)return Promise.resolve();
    if(jobs.has(image))return jobs.get(image);
    if(image.complete&&image.naturalWidth&&(!night||el.dataset.lit))return Promise.resolve();
    const job=load(el,image,night).finally(()=>jobs.delete(image));
    jobs.set(image,job);return job;
  }
  const relevant=el=>!el.matches('.scene-frame:not(.is-active)');
  const near=(el,distance)=>{
    const r=el.getBoundingClientRect();
    return r.top<innerHeight+distance&&r.bottom>-distance;
  };
  function labels(){
    const night=display(), title=night?'切换到白天':'切换到夜景';
    for(const button of buttons) {
      button.hidden=false;
      button.setAttribute('aria-label',title);button.title=title;
      button.querySelector('[data-light-name]').textContent=night?'白天':'夜景';
    }
    tabs.forEach((button,i)=>{
      const label=night?button.dataset.eveningLabel:button.dataset.dayLabel;
      button.textContent=slides[i].dataset.sceneName=label;
    });
    const promo=document.querySelector('[data-game-time]');
    if(promo)promo.textContent=night?'AFTER HOURS':'FIVE SHOTS';
    if(map)document.title=document.title.replace(/(湖畔|夜行)列车/,night?'夜行列车':'湖畔列车');
    if(meta)meta.content=night?(map&&!map.open?'#071829':'#173653'):'#c8e6f4';
    if(live.parentNode!==(map?.open?map:document.body))(map?.open?map:document.body).append(live);
  }
  const warm=el=>prepare(el).catch(()=>{});
  if('IntersectionObserver' in window){
    lazy=new IntersectionObserver(events=>events.forEach(e=>{
      if(e.isIntersecting&&relevant(e.target))warm(e.target);
    }),{rootMargin:'580px'});
    for(const el of extras)lazy.observe(el);
  }
  function apply(night,save){
    const changed=display()!==night;
    root.dataset.hour=night?'night':'day';intent=night;
    if(save)try{localStorage.setItem(key,root.dataset.hour)}catch{}
    labels();
    if(changed)window.dispatchEvent(new Event('lake-light'));
    for(const el of extras)if(relevant(el)&&(!lazy||near(el,580)))warm(el);
    if(save)live.textContent=night?'已切换到夜景':'已切换到白天';
  }
  let blend=null, fade=0;
  function change(night,save,id){
    clearTimeout(fade);delete root.dataset.mixing;
    if(!save||root.dataset.motion!=='on'||!document.startViewTransition||
       display()===night||document.visibilityState!=='visible'){
      if(save&&root.dataset.motion==='on'&&display()!==night){
        root.dataset.mixing='true';
        fade=setTimeout(()=>{delete root.dataset.mixing},880);
      }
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
      return transition.updateCallbackDone;
    }catch{
      delete root.dataset.shifting;
      apply(night,save);
    }
  }
  async function choose(night,save=false){
    const id=++pending;
    intent=night;
    blend?.skipTransition();
    const previous=display();
    const visible=extras.filter(el=>!el.matches('.postcard')&&relevant(el)&&near(el,5));
    const needed=[hero,...visible];
    if(map?.open||map&&location.hash.startsWith('#map'))needed.push(board);
    buttons.forEach(b=>b.setAttribute('aria-busy','true'));
    try{
      // Never reveal an undecoded background under inverted text.
      await Promise.all(needed.map(el=>prepare(el,night)));
      if(id===pending)await change(night,save,id);
    }catch{
      if(id===pending){
        apply(save?previous:false,false);
        live.textContent=(night?'夜景':'白天场景')+'暂时未能载入，请重试。';
        for(const btn of buttons)btn.title=live.textContent;
      }
    }finally{
      if(id===pending)buttons.forEach(b=>b.removeAttribute('aria-busy'));
    }
  }
  let requested;
  // Hold only the camera while the time of day is changing. The user may
  // tap again while a painting is loading; that newest choice wins.
  const set=(night,save=false)=>{requested=choose(night,save)};
  async function ready(el){
    // Transmission and a second tap may race with a photo change or departure.
    let current;
    do{
      current=requested;await current;
      await Promise.all([prepare(el),blend?.finished.catch(()=>{})]);
    }while(current!==requested);
  }
  window.LakeLight={ready,get busy(){return !!blend||buttons.some(b=>b.hasAttribute('aria-busy'))}};
  labels();
  buttons.forEach(btn=>btn.addEventListener('click',()=>set(!intent,true)));
  set(intent);
  if(map){
    new MutationObserver(()=>{
      labels();
      if(map.open)warm(board);
    }).observe(map,{attributeFilter:['open']});
    const trigger=document.querySelector('[data-open-map]');
    const preview=()=>prepare(board,intent).catch(()=>{});
    for(const ev of ['pointerover','focus','pointerdown'])trigger?.addEventListener(ev,preview);
  }
  addEventListener('pageshow',e=>{
    const last=preference();
    if(e.persisted&&last!==null)set(last==='night');
  });
  addEventListener('storage',e=>{if(e.key===key||e.key===null)set(e.newValue==='night')});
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
