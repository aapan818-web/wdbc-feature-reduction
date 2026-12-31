"""Original lake-world pages. All personal material is selected from the public catalogue."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ICONS = json.loads((ROOT/'homepage/icons.json').read_text())
PROFILE = json.loads((ROOT/'profile.json').read_text())
H = html.escape
# Identical slugs support the gallery, map, deep links and the printed project links.
PLACES = {
    'sports': ('运动', '湖畔球场', 'NightBall', 208, '北大二队的 24 号，打锋卫摇摆人。换上腰旗，我跟北大 DRAGONS 一起上场。', '比赛与训练'),
    'research': ('科研', '研究楼', 'NightBook', 238, '我在北大读全球卫生。这里有我参加的社区调查、健康政策研究和数据项目。', '看看我的研究'),
    'me': ('日常', '湖心塔', 'NightLife', 217, '我是潘冠宇，英文名 Gavin。从小时候的旅行照翻到现在，看看球场外的我。', '认识我'),
    'places': ('旅行', '远山小径', 'NightRange', 332, '北疆的雪山、青甘环线上的湖，还有仙本那的海。', '翻开旅行相册'),
    'pets': ('宠物', '宠物小屋', 'NightCat', 270, '我家的猫叫柠檬。翻到后面，还能看见旅途中遇到的小兔子和白狗。', '去看宠物'),
}

def sym(name):
    return ICONS[name]

def quicklinks(slug='', compact=False):
    pre='../' if slug else ''
    links=[]
    for key,(name,where,icon,*_) in PLACES.items():
        active=' aria-current="page"' if key==slug else ''
        label=name if compact else {'me':'性格与日常','places':'旅行与风景'}.get(key,name)
        links.append(f'<a href="{pre}{key}/"{active}>{sym(icon)}<span>{label}</span></a>')
    return ''.join(links)

def motion_switch():
    return f"""<button type="button" class="round-control motion-toggle" data-motion-toggle aria-pressed="true" aria-label="暂停页面动画" hidden>
 <span class="motion-icon" aria-hidden="true"></span>{sym('NightPause')}{sym('NightPlay')}<span class="sr" data-motion-label>暂停动效</span></button>"""

def sky_button(home=False):
    control='data-home-light' if home else 'data-light-switch'
    return f"""<button type="button" class="sky-mode" {control} hidden aria-label="切换到夜景" title="切换到夜景">
    {sym('Moon')}{sym('Sun')}<span data-light-name>夜景</span></button>"""

def masthead(slug):
    prefix='../' if slug else ''
    scene=(f'<a class="back-map" aria-label="回到地图" href="../#map-{slug}">{sym("Map")}<span>回到地图</span></a>') if slug else ''
    return f"""<a class="skip" href="#main">跳到内容</a>
<header class="pan-head {'inner-head' if slug else 'over-sky'}">
 <div class="hello"><p>欢迎来到潘潘潘冠冠的小世界，祝你天天开心。</p>
 <p lang="en">Welcome to Gavin’s little world. Have a great day!</p></div>
 <div class="head-align">
 <a class="identity" href="{prefix or '#player'}" aria-label="{'返回潘冠宇主页' if slug else '查看潘冠宇的个人介绍'}">
  <img class="monogram" src="{prefix}assets/nightline/monogram.webp" width="64" height="60" alt="">
  <span class="signature">潘冠宇</span>
 </a>
 <div class="head-actions">{scene}{sky_button(True)}{motion_switch()}
 <details class="index-menu"><summary class="round-control" aria-label="栏目目录">{sym('NightMenu')}{sym('NightClose')}</summary>
  <nav aria-label="栏目目录"><a href="{prefix or '#player'}">{sym('House')}{'首页' if slug else '个人介绍'}</a>{quicklinks(slug)}
  <a href="#follow">{sym('Music2')}抖音名片</a></nav></details>
 </div></div>
</header>"""

def stations():
    return ''.join(f"""<a class="stop" href="{k}/" data-stop="{k}">
    <span class="stop-icon" aria-hidden="true">{sym(place[2])}</span>
    <span class="stop-name">{place[0]}</span></a>""" for k,place in PLACES.items())

def follow(slug):
    pre='../' if slug else ''
    social=PROFILE['home']['public_social']
    card=pre+social['card_image']
    nickname=H(social['nickname'])
    return f"""<section class="social" id="follow" aria-label="社交平台">
 <div class="wrap"><details class="social-drawer">
 <summary>{sym('Music2')}<span>抖音</span><strong>{nickname}</strong><span class="social-open">{sym('ScanLine')} <span>查看名片</span></span></summary>
 <div class="social-card"><a href="{card}" target="_blank" rel="noopener" aria-label="查看抖音名片原图">
 <img src="{card}" alt="{nickname} 的抖音名片" loading="lazy" width="1125" height="1680"></a>
 <div><p>保存图片后，用抖音扫一扫从相册打开。</p><a class="download-link" href="{card}" download="gavin-pan-douyin.jpg">{sym('Download')} 保存名片</a></div></div>
 </details></div></section>"""

def vista_source(name, cls, alt):
    priority='high' if name=='rail' else 'low'
    directory='assets/sunrise/express' if name=='rail' else 'assets/nightline/'+name
    boundary='17/25' if name=='rail' else '17/20'
    tablet=f'<source media="(max-aspect-ratio: 17/20)" srcset="{directory}-tablet.webp">' if name=='rail' else ''
    return f"""<picture class="{cls}">
    <source media="(max-aspect-ratio: {boundary})" srcset="{directory}-portrait.webp">{tablet}
    <source media="(max-aspect-ratio: 5/4)" srcset="{directory}-square.webp">
    <img class="{'atlas-illustration' if name=='islands' else 'rail-illustration view-day'}" loading="lazy" fetchpriority="{priority}" draggable="false" src="{directory}.webp" alt="{alt}" width="{1585 if name=='rail' else 1586}" height="992">
   </picture>"""

def atlas():
    points=[]
    for key,(name,where,icon,photo,desc,action) in PLACES.items():
        points.append(f"""<button type="button" class="landmark landmark-{key}" data-pin="{key}"
 aria-label="{where}，{name}" aria-pressed="false" aria-controls="destination" data-photo="assets/gallery/p{photo}.webp"
 data-desc="{H(desc)}" data-action="{action}" data-href="{key}/">
 <span class="pin-body"><span class="pin-stamp">{sym('NightPin')}{sym('NightCheck')}</span><span class="place-label">{where}</span></span>
 <span class="leader" aria-hidden="true">{sym("NightDot")}</span></button>""")
    return f"""<dialog id="atlas" class="atlas" aria-labelledby="atlas-title">
 <div class="atlas-frame">
 <div class="land-stage" tabindex="0" role="group" aria-label="湖畔地图。点地标探索，方向键切换地点，按回车进入栏目。">
 <div class="land-board" data-time-art>
 {vista_source('islands','daylight','湖心塔立在湖中，四座石桥分别连接球场、雪山小径、研究楼和宠物小屋。')}
 <picture class="map-evening" aria-hidden="true">
  <source media="(max-aspect-ratio: 17/20)" data-night-src="assets/stops/atlas-portrait-eve.webp">
  <source media="(max-aspect-ratio: 5/4)" data-night-src="assets/stops/atlas-square-eve.webp">
  <img class="view-night" data-night="assets/stops/atlas-eve.webp" alt="" draggable="false">
 </picture>
 <canvas class="ripples" aria-hidden="true"></canvas>
 <img class="bank bank-a" aria-hidden="true" alt="" src="assets/nightline/mist.webp" draggable="false" fetchpriority="low">
 <img class="bank bank-b" aria-hidden="true" alt="" src="assets/nightline/mist.webp" draggable="false" fetchpriority="low">
 <canvas class="trail" aria-hidden="true"></canvas>
 <div class="traveler" aria-hidden="true"><i><img src="assets/gameday/runner.webp" width="864" height="432" fetchpriority="low" alt="" draggable="false"></i></div>
 {''.join(points)}</div></div>
 <div class="atlas-bar">
   <div class="map-heading">{sym('NightCompass')}<div><h2 id="atlas-title">湖畔地图</h2><p data-progress>已探索 0 / 5</p></div></div>
   <a hidden class="sky-print" href="assets/nightline/cabin.webp" download="Gavin-Pan-24.webp" aria-label="保存列车壁纸">{sym('Download')}<span>保存壁纸</span></a>
   {sky_button()}{motion_switch()}
   <button class="return-cabin" type="button" data-close-map aria-label="返回列车，关闭地图">{sym('NightBack')}<span>返回列车</span></button>
 </div>
 <div class="zoom-set" role="group" aria-label="地图视野">
 <button type="button" data-zoom="in" aria-label="放大地图">{sym('Plus')}</button>
 <button type="button" data-zoom="out" aria-label="缩小地图">{sym('Minus')}</button>
 <button type="button" data-zoom="fit" aria-label="查看全图">{sym('NightScope')}</button></div>
 <div class="land-info">
 <p class="map-hint">{sym('NightCompass')}<span>点选地标，跟我走</span></p>
 <section id="destination" class="arrival" aria-labelledby="arrival-title" hidden><img width="156" height="116" alt=""><div class="arrival-copy">
 <h3 id="arrival-title"></h3><p></p><a class="map-go" href="sports/"><span></span>{sym('NightArrow')}</a></div><button class="arrival-close" type="button" aria-label="收起地点介绍">{sym('NightClose')}</button></section>
 </div><p class="sr" role="status" data-travel-status></p>
 </div>
 <div class="passage" hidden aria-hidden="true"><img class="fog-in" alt="" draggable="false" fetchpriority="low" src="assets/nightline/mist.webp"><img class="fog-out" alt="" draggable="false" fetchpriority="low" src="assets/nightline/mist.webp"></div>
 </dialog>"""

def challenge():
    return f"""<dialog id="game" class="game" aria-labelledby="shot-title">
 <div class="game-box">
 <header class="game-head"><div><span lang="en">GAVIN’S COURT</span><h2 id="shot-title">五球挑战</h2></div>
 <div class="score"><span>命中 <b data-hits>0</b> / 5</span><span>最佳 <b data-best>0</b></span></div>
 <button class="round-control" type="button" aria-label="关闭投篮挑战" data-close-game>{sym('X')}</button></header>
 <div class="arcade-court"><canvas width="1000" height="560" role="img" aria-label="湖畔球场，24 号球员正面向篮筐"></canvas>
 <div class="shot-pips" aria-label="每球结果" role="img">{'<i></i>'*5}</div>
 <div class="game-result" hidden><p lang="en">FINAL SCORE</p><strong></strong><span></span></div></div>
 <div class="game-body">
 <div class="shot-caption"><strong data-shot>第 1 球</strong><p data-call role="status">把力度停在金色区域。</p></div>
 <div class="meter" aria-hidden="true"><span class="green-zone"></span><i class="power-needle"></i></div>
 <div class="fine-tune" hidden><div><label for="force">力度 <output for="force">50</output>%</label><span data-tgt id="target-zone"></span></div>
 <input type="range" id="force" min="0" max="100" value="50" aria-describedby="target-zone"></div>
 <div class="shot-actions"><button class="shoot primary" type="button" data-shoot>按住蓄力，松开投篮</button>
 <button type="button" class="reset-shot" data-reset-shot aria-label="重新开始五球挑战">{sym('RotateCcw')}重来</button></div>
 <div class="shot-bottom"><p class="shot-help">也可以按住空格键蓄力。</p><button type="button" data-mode aria-pressed="false">手动调节力度</button></div>
 </div></div></dialog>"""

def cover(img,scenery,controls):
    return f"""<section class="vista" aria-label="潘冠宇的湖畔列车">
 <div class="cabin-lens" data-time-art="train" role="img" aria-label="穿着红色 24 号球衣的潘冠宇与白猫坐在窗边，望向雪山下的湖心塔。">
 {vista_source('rail','panorama','')}
 <picture class="panorama evening-rail" aria-hidden="true">
  <source media="(max-aspect-ratio: 17/25)" data-night-src="assets/nightline/rail-portrait.webp">
  <source media="(max-aspect-ratio: 17/20)" data-night-src="assets/nightline/rail-tablet.webp">
  <source media="(max-aspect-ratio: 5/4)" data-night-src="assets/nightline/rail-square.webp">
  <img class="view-night" data-night="assets/nightline/rail.webp" width="1586" height="992" fetchpriority="high" draggable="false" alt="">
 </picture>
 <canvas class="window-fx" aria-hidden="true"></canvas></div>
 <div class="window-haze" aria-hidden="true"></div>
 <div class="scene-story">
 <p class="player-label"><span class="number"><strong>#24</strong></span><span>北大二队</span><span class="slash" aria-hidden="true">/</span><span>锋卫摇摆人</span></p>
 <h1 lang="en">Gavin Pan</h1>
 <div class="portal-actions">
 <a href="#map" class="depart" data-open-map aria-haspopup="dialog" aria-controls="atlas" hidden>{sym('NightPlane')}<span>开启旅程</span></a>
 <a href="#shoot" class="challenge-link" data-open-game aria-haspopup="dialog" aria-controls="game" hidden>投篮挑战</a>
 <noscript><a class="depart" href="sports/">{sym('NightBall')}比赛与训练</a></noscript>
 </div></div>
 <nav id="explore" class="quick-travel" aria-label="直接进入栏目">{stations()}</nav>
 <a class="descend" href="#player" aria-label="向下看个人介绍">{sym('ChevronDown')}</a>
 </section>

 <section id="player" class="court-stop" data-time-art="court" aria-labelledby="profile-name">
 <img class="lakeside view-day" src="assets/sunrise/morning-court.webp" width="1840" height="855" alt="" loading="lazy" decoding="async" fetchpriority="low">
 <img class="lakeside view-night" data-night="assets/nightline/sideline.webp" alt="" loading="lazy" decoding="async" fetchpriority="low">
 <div class="profile-block wrap">
  <figure class="player-window" aria-label="我的球场相册">
   <div class="portrait-frame" data-portrait="0">{img(205)}</div>
   <div class="player-glass"></div>
   <figcaption>
    <span class="jersey" aria-hidden="true">24</span>
    <button type="button" class="swap-photo" hidden aria-label="下一张球场照片">
      <span data-portrait-count>01 / 03</span>{sym('NightArrow')}
    </button>
    <span class="sr portrait-status" role="status"></span>
   </figcaption>
   <template class="next-portraits"><div class="portrait-frame" data-portrait="1">{img(210)}</div><div class="portrait-frame" data-portrait="2">{img(208)}</div></template>
  </figure>
  <div class="profile-info">
   <p class="stop-heading">{sym('NightBall')}<span>湖畔球场</span><small lang="en">Courtside</small>{sky_button(True)}</p>
   <h2 id="profile-name" lang="en">Hi, I’m Gavin.</h2>
   <p class="bio" lang="en">I’m a first-year master’s student in Global Health at Peking University. I wear No. 24 and play guard and forward for PKU’s second team. I also play flag football for PKU DRAGONS.</p>
   <p class="team-line"><span>{sym('NightBall')}北大二队 · 医学队长</span><span>{sym('Flag')}北大 DRAGONS</span></p>
   <a class="achievement" href="sports/#record">{sym('Trophy')}<span>2026 北大 3v3 超级联赛　冠军 &amp; MVP</span>{sym('NightArrow')}</a>
   <p class="hobby-list">健身 · 攀岩 · 滑雪 · 游泳 · 羽毛球</p>
   <blockquote lang="en">Don’t ever underestimate the heart of a champion.</blockquote>
   <nav class="story-actions" aria-label="了解更多"><a href="me/">个人档案{sym('NightArrow')}</a><a href="sports/">比赛与训练{sym('NightArrow')}</a><a href="research/">科研与学习{sym('NightArrow')}</a></nav>
  </div>
 </div>
 </section>
 <section id="journal" class="journey" data-scenic-stage aria-labelledby="journey-name">
 {scenery}<div class="journey-content wrap">
 <p class="stop-heading">{sym('NightRange')}<span>远山小径</span><small lang="en">Travel journal</small>{sky_button(True)}</p>
 <h2 id="journey-name">球场外的风景</h2>
 <a class="text-action" href="places/">{sym('Camera')}旅行相册{sym('NightArrow')}</a>
 </div>{controls}</section>
 {atlas()}{challenge()}"""

def game_invite():
    return f"""<section class="wrap arcade-invite" hidden data-court-promo data-time-art="promo">
 <img class="view-day" src="../assets/sunrise/courtside.webp" alt="球场边，穿 24 号球衣的我和柠檬坐在长椅上。" width="1774" height="887" loading="lazy">
 <img class="view-night" data-night="../assets/gameday/gavin-evening.webp" alt="" width="1774" height="887">
 <div><p lang="en" data-game-time>FIVE SHOTS</p><h2>留五球给你。</h2><a class="primary" href="#shoot" aria-haspopup="dialog" aria-controls="game" data-open-game hidden>{sym('Gamepad2')}投篮挑战</a></div></section>{challenge()}"""
