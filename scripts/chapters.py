"""The five places on the lake. Keep the same anchors as the photo journal."""
from world import PLACES, sym, motion_switch, quicklinks, sky_button

from html import escape
TITLES = {
    'sports': ('COURTSIDE', '湖畔球场', '24 号，', '锋卫摇摆人。', '湖边篮球架和长凳上的 24 号球衣，隔湖是湖心塔。'),
    'research': ('RESEARCH', '研究楼', '从预防医学，', '到全球卫生。', '白桥通向研究楼，圆顶的望远镜朝向雪山上空。'),
    'me': ('DAILY LIFE', '湖心塔', 'Life on', '&amp; off the court.', '湖边的少年望向对岸的塔，柳枝映在水面上。'),
    'places': ('TRAVELS', '远山小径', '从北疆，', '到仙本那。', '山脊上的小径伸向雪峰，背包和相机放在路边。'),
    'pets': ('PETS', '宠物小屋', '我家的猫，', '叫柠檬。', '柠檬趴在湖畔木屋的廊下，抬头看花瓣。'),
}

def head(slug):
    # A single set of five navigable stops; the menu remains available on small screens.
    current=lambda s: f'class="here" aria-label="{PLACES[s][0]}，当前页"' if s==slug else ''
    nav = ''.join(f'<a href="../{s}/" {current(s)}><span>{item[0]}</span></a>' for s,item in PLACES.items())
    return f"""<a class="skip" href="#main">跳到内容</a>
<header class="pan-head inner-head">
 <div class="head-align">
  <a class="identity" href="../" aria-label="返回潘冠宇主页">
    <img class="monogram" src="../assets/nightline/monogram.webp" width="64" height="60" alt=""><span class="signature">潘冠宇</span>
  </a>
  <nav class="hello stations" aria-label="湖畔五站">{nav}</nav>
  <div class="head-actions">
   <a class="back-map" aria-label="回到地图" href="../#map-{slug}">{sym('Map')}<span>回到地图</span></a>
   {sky_button()}{motion_switch()}
   <details class="index-menu"><summary class="round-control" aria-label="栏目目录">{sym('NightMenu')}{sym('NightClose')}</summary>
   <nav aria-label="栏目目录"><a href="../">{sym('House')}首页</a>{quicklinks(slug)}
   <a href="#follow">{sym('Music2')}抖音名片</a>
   <button type="button" class="share-button" data-share hidden>{sym('Send')}复制本页链接</button>
   <span class="share-status" role="status"></span></nav></details>
  </div>
 </div>
</header>"""

def hero(slug):
    seq = list(PLACES).index(slug)+1
    tag,name,line,finish,alt = TITLES[slug]
    desc,major,minor = {
       'sports': (f'{sym("NightBall")}北大二队 · 医学队长<br>{sym("Flag")}北大 DRAGONS · 腰旗橄榄球', ('#record','赛场记录'), ('#gallery','比赛相册')),
       'research': ('北京大学 · 全球卫生方向专硕研一<br>健康政策、社区调查与数据分析', ('#work','科研经历'), ('../project/','数据项目')),
       'me': ('<span lang="en">Gavin Pan &nbsp; / &nbsp; ENTP<br>Basketball, global health &amp; life.</span>', ('#about','认识我'), ('#gallery','日常相册')),
       'places': ('雪山、湖泊、海边和城市街角。', ('#gallery','翻开旅行相册'), ('#routes','我的足迹')),
       'pets': ('名字很酸，长得很甜。', ('#lemon','认识柠檬'), ('#gallery','动物相册')),
    }[slug]
    lang=' lang="en"' if slug=='me' else ''
    links=''.join(f'<a class="jump" href="{link}">{label}{sym("ChevronDown" if link.startswith("#") else "NightArrow")}</a>' for link,label in (major,minor))
    return f"""<section class="chapter-intro vista-{slug}" aria-labelledby="chapter-name">
 <div class="view-art" data-time-art>
  <img class="view-day" src="../assets/stops/{slug}.webp" width="1868" height="842" alt="{alt}" fetchpriority="high" draggable="false">
  <img class="view-night" data-night="../assets/stops/{slug}-eve.webp" width="1868" height="842" alt="" draggable="false" aria-hidden="true">
  <canvas class="lake-air" aria-hidden="true"></canvas>
 </div>
 <div class="scene-body wrap">
   <p class="place-stamp"><span class="island-badge">{sym(PLACES[slug][2])}</span><span>{name}</span><span lang="en">0{seq} &nbsp; / &nbsp; {tag}</span></p>
   <h1 id="chapter-name"{lang}>{line}<br><em>{finish}</em></h1>
   <p class="chapter-description">{desc}</p>
   <div class="chapter-jumps">{links}</div>
 </div>
</section>"""

def routes(slug):
    tiles=[]
    keys=list(PLACES)
    start=keys.index(slug)+1
    for i in (keys[start:]+keys[:start-1]):
        label,where,icon=PLACES[i][:3]
        tiles.append(f'''<a href="../{i}/" class="onward-{i}">
          <span class="postcard" aria-hidden="true" data-time-art>
            <img loading="lazy" src="../assets/stops/{i}-thumb.webp" alt="" width="510" height="230">
            <img class="view-night" data-night="../assets/stops/{i}-eve-thumb.webp" alt="" width="510" height="230">
          </span>
          <span class="onward-title">{sym(icon)}<b>{where}</b><small>{label}</small>{sym('NightArrow')}</span>
        </a>''')
    return f'''<aside class="wrap next-pages">
    <div class="way-heading"><h2>继续探索</h2><a class="route-map" href="../#map-{slug}">{sym("Map")}回到地图</a></div>
    <div class="onward-grid">{''.join(tiles)}</div>
   </aside>'''

def label(icon, text):
    return f'<p class="lake-label">{sym(icon)}<span lang="en">{escape(text)}</span></p>'

def stack(img, ids, captions, title):
    """Switch among curated public photos without autoplay or duplicate gallery links."""
    frames=[]
    for ix, ident in enumerate(ids):
        frames.append(f'<figure class="memory-photo" data-slide="{ix}"{"" if ix==0 else " hidden"}>{img(ident,"../")}<figcaption>{escape(captions[ix])}</figcaption></figure>')
    return f"""<div class="memory" data-reel role="group" aria-label="{escape(title)}">
     {''.join(frames)}
     <div class="memory-control" hidden>
     <button type="button" data-step="-1" aria-label="上一张{title}">{sym('NightBack')}</button>
     <span class="frame-number" aria-hidden="true">01 / {len(ids):02d}</span>
     <button type="button" data-step="1" aria-label="下一张{title}">{sym('NightArrow')}</button>
     </div><p class="sr" role="status"></p></div>"""

def sports(img,gallery,game_invite):
    field=stack(img,[208,210,273,222],['夜间赛场','带球推进','比赛中的攻防','腰旗橄榄球 · 场上'],'赛场照片')
    return hero('sports')+f"""
    <section class="wrap records-section" id="record" aria-labelledby="record-title">
     <div class="ledger">
      {label('Trophy','The scoreboard')}
      <h2 id="record-title">赛场记录</h2>
      <div class="trophy"><p>2026 · 北大 3v3 超级联赛</p><h3>冠军 <i>&amp;</i> MVP</h3></div>
      <dl class="results-list">
       <div><dt><small>2026 · 代表北京大学</small>澳门大学世界名校邀请赛</dt><dd>四强</dd></div>
       <div><dt><small>2026 · 北大 DRAGONS</small>安德玛巅峰碗 · 腰旗橄榄球</dt><dd>全国八强</dd></div>
       <div><dt>2021—2024 届北大杯</dt><dd>冠军</dd></div>
       <div><dt>2021 届北大新生杯</dt><dd>冠军</dd></div>
      </dl>
     </div>
     <div class="field-side">{field}<div class="off-court">{sym('Activity')}<p>健身 · 攀岩 · 滑雪 · 游泳 · 羽毛球</p></div></div>
    </section>
    """+game_invite()+gallery(['basketball','flag','training'],heading='比赛、训练，还有队友。')

def research(img):
    work=[
      ('2024.12 — 2025.07','对非卫生援助的媒体报道研究','参与非洲新闻媒体相关报道研究，负责数据筛选。'),
      ('2024.07 — 2024.08','北方农村常见慢性病家系队列','参与现场调查，搜集并清洗数据。'),
      ('2024.06 — 2024.07','区域协同救援与远程医疗接受度','参与暑期科研项目。'),
      ('2024.02 — 2024.03','关节、脊柱类医用耗材集中采购政策','参与政策资料整理。')]
    steps=''.join(f'<article><time>{date}</time><div><h3>{name}</h3><p>{detail}</p></div></article>' for date,name,detail in work)
    return hero('research')+f"""
     <section class="wrap field-notes" id="work">
      <div class="field-author">
       {label('NightBook','Field notes')}
       <h2>从现场到数据</h2>
       <p>在北方农村做慢性病家系队列调查时，我参与了从现场搜集到清洗数据的过程。我也做过健康政策资料整理和非洲媒体报道筛选。</p>
       <figure>{img(238,'../')}<figcaption>毕业那天</figcaption></figure>
      </div>
      <div class="study-log">
        <h3 class="log-heading">科研经历</h3>
        <div class="log-path">{steps}</div>
        <div class="placement"><h3>{sym('GraduationCap')}实习与奖励</h3>
          <p>北京海淀医院 <time>2024.02 — 2025.01</time></p>
          <p>深圳市疾病预防控制中心 <time>2025.06 — 2025.09</time></p>
          <p>北京大学第 32 届挑战杯五四青年科学奖 · 校级三等奖</p>
        </div>
      </div>
     </section>
     <section id="study" class="research-project wrap">
       <div>{label('Activity','Data project · Python')}
        <h2>变量少一点，模型会怎样？</h2>
        <p>我用 WDBC 公开数据做了一次特征减量实验。在训练时筛选特征，再用同一批独立测试样本比较三个逻辑回归模型。</p>
        <div class="actions"><a class="project-link" href="../project/">打开交互项目{sym('NightArrow')}</a>
         <a href="https://github.com/aapan818-web/wdbc-feature-reduction" target="_blank" rel="noopener noreferrer">代码与报告{sym('NightArrow')}</a></div>
       </div>
       <div class="study-switch" aria-label="WDBC 课程项目预览">
        <div class="study-choices"><span>输入特征数</span><div hidden data-model-options role="group" aria-label="选择输入特征数">
          <button type="button" data-size="30" aria-pressed="true">30</button>
          <button type="button" data-size="10" aria-pressed="false">10</button>
          <button type="button" data-size="5" aria-pressed="false">5</button></div></div>
        <div class="study-readout" aria-live="polite"><span>30 / 10 / 5 项特征</span></div>
       </div>
     </section>"""

def journal(img,gallery):
    memories=stack(img,[217,246,244,238],['红墙前','小时候','海边','毕业那天'],'日常照片')
    return hero('me')+f"""
    <section id="about" class="wrap introduction">
      <div class="memo">
       {label('UserRound','Pan Guanyu · ENTP')}
       <h2 lang="en">Hi, I’m Gavin.</h2>
       <div class="letter" lang="en">
         <p>On the basketball court, look for No. 24. I play guard and forward for PKU’s second team. On the flag football field, I play for PKU DRAGONS.</p>
         <p>I studied Preventive Medicine. Now I’m a first-year master’s student in Global Health at Peking University.</p>
         <p>When I’m away from my desk, you’ll find me climbing, lifting, skiing, swimming, or playing badminton.</p>
         <p>My camera roll is mostly mountains, coastlines, and a cat named <a href="../pets/">Lemon</a>.</p>
       </div>
       <a class="inline-more" href="#gallery">从小时候的照片看起{sym('ChevronDown')}</a>
      </div>
      {memories}
    </section>
    """+gallery(['me'],heading='从小时候，到现在。')

def places(img,gallery,destinations):
    groups=[('mountains','山野',332,'雪山与云'),('water','水边',291,'海边的晚霞'),('cities','城市',343,'鱼尾狮与城市'),('campus','校园',279,'夜色中的湖与塔')]
    cards=''.join(f'<a href="#gallery" class="waypoint" data-goto="{key}">{img(ident,"../")}<span><b>{name}</b>{sym("NightArrow")}</span><small>{caption}</small></a>' for key,name,ident,caption in groups)
    stops=''.join(f'<li>{escape(name)}</li>' for name in destinations)
    return hero('places')+f"""
    <section id="routes" class="wrap trip-notes">
      {label('MapPin','Places & light')}
      <h2>我走过的地方</h2>
      <ul class="footprints">{stops}</ul>
      <nav class="waypoints" aria-label="按风景进入旅行相册">{cards}</nav>
    </section>"""+gallery(['mountains','water','cities','campus'],heading='旅行相册')

def pets(img,gallery):
    photos=stack(img,[270,247,275,248],['抬头看我','在沙发上','躲在桌子下','出门啦'],'柠檬的照片')
    return hero('pets')+f"""
     <section id="lemon" class="wrap lemon">
       {photos}
       <div>
        {label('NightCat','Meet Lemon')}
        <h2>柠檬<span lang="en">Lemon</span></h2>
        <p>有时候在沙发上，有时候在桌子底下。<br>一抬头，就成了我相册里的主角。</p>
        <div class="little-friends">
          <a class="inline-more" href="#gallery" data-goto="cats">看柠檬的照片{sym('NightArrow')}</a>
          <a class="inline-more" href="#gallery" data-goto="animals">路上遇见的小动物{sym('NightArrow')}</a>
        </div>
       </div>
     </section>"""+gallery(['cats','animals'],heading='柠檬和路上的小动物')
