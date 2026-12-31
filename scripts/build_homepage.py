#!/usr/bin/env python3
"""Render the personal site from its public photo catalogue. No analysis runs."""
from pathlib import Path
import html
import json
import hashlib
from world import masthead, follow, cover as render_cover, game_invite, PLACES, PROFILE, sym

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = PROFILE['homepage_url']
E = lambda value: html.escape(str(value), quote=True)
SECTIONS = [('sports','运动','01'),('research','科研','02'),('me','性格与日常','03'),('places','旅行与风景','04'),('pets','宠物','05')]
LABELS = {'basketball':'篮球','flag':'腰旗橄榄球','training':'训练与其他运动','mountains':'山野','water':'水边','cities':'城市','campus':'校园','me':'生活','cats':'柠檬','animals':'路遇'}


def build_homepage(directory=None):
    directory = directory or ROOT / 'homepage'
    content = json.loads((directory / 'content.json').read_text())
    photos, groups = content['photos'], content['groups']
    asset_versions = {name: hashlib.sha256((directory / 'assets' / name).read_bytes()).hexdigest()[:12]
                      for name in ('atmosphere.css', 'atmosphere.js', 'world.css', 'world.js', 'nightline.css', 'crossing.js', 'court.js', 'journal.js', 'journal.css', 'stations.css')}

    def landscape_scenes():
        frames = []
        for index, (ident, label) in enumerate(((332, '雪山'), (307, '云雾'), (291, '日落'))):
            photo = photos[str(ident)]
            source = f'assets/gallery/{photo["file"]}'
            source_attr = f'src="{source}" loading="lazy"' if index == 0 else f'data-src="{source}"'
            frames.append(f'<div class="scene-frame{" is-active" if index == 0 else ""}" data-scene="{index}" data-scene-name="{label}"><img {source_attr} width="{photo["width"]}" height="{photo["height"]}" alt="" decoding="async"></div>')
        return '<div class="landscape-layers" aria-hidden="true">' + ''.join(frames) + '<div class="landscape-shade"></div></div>'

    def landscape_controls():
        buttons = ''.join(f'<button type="button" data-scene-select="{i}" aria-pressed="{"true" if i == 0 else "false"}">{label}</button>' for i,label in enumerate(('雪山','云雾','日落')))
        return f'<div class="wrap scene-bar"><p class="scene-caption">{sym("Aperture")}<span>GAVIN PAN</span>旅途摄影</p><div class="scene-controls" role="group" aria-label="切换旅行照片" hidden>{buttons}</div><span class="scene-status" role="status" aria-live="polite"></span></div>'

    def chapter_atmosphere(slug):
        chosen = {'sports':240, 'research':279, 'me':255, 'places':307, 'pets':308}
        if not slug:
            return ''
        photo = photos[str(chosen[slug])]
        return f'<div class="chapter-atmosphere" aria-hidden="true"><img src="../assets/gallery/{photo["file"]}" width="{photo["width"]}" height="{photo["height"]}" alt="" decoding="async"></div>'

    def img(ident, prefix='', eager=False, cls=''):
        p = photos[str(ident)]
        return f'<img class="{cls}" src="{prefix}assets/gallery/{p["file"]}" width="{p["width"]}" height="{p["height"]}" alt="{E(p["caption"])}" loading="{"eager" if eager else "lazy"}" decoding="async"{chr(32)+"fetchpriority=high" if eager else ""}>'

    def footer(slug):
        pre = '../' if slug else ''
        return f'<footer class="wrap footer"><a href="{pre or "./"}">Gavin Pan © 2026</a><a href="#top">回到顶部</a></footer>'

    def next_pages(slug):
        return '<aside class="wrap next-pages"><p class="eyebrow">ANOTHER SIDE</p><h2>继续探索</h2><div>'+''.join(f'<a href="../{s}/">{sym(PLACES[s][2])}<span>{name}<small>{PLACES[s][1]}</small></span></a>' for s,name,n in SECTIONS if s!=slug)+'</div></aside>'

    def gallery(keys, prefix='../', heading='相册', limit=12):
        ids = [i for key in keys for i in groups[key]]
        filters = ''.join(f'<button type="button" data-filter="{key}" aria-pressed="false">{LABELS[key]} <small>{len(groups[key])}</small></button>' for key in keys)
        figures = ''
        for ident in ids:
            p = photos[ident]
            figures += f'''<figure class="gallery-item" data-group="{p['group']}"><a class="photo-link" href="{prefix}assets/gallery/{p['file']}" data-caption="{E(p['caption'])}" aria-label="放大查看：{E(p['caption'])}" target="_blank" rel="noopener">{img(ident,prefix)}<span class="photo-zoom" aria-hidden="true">↗</span></a><figcaption><span>{E(p['caption'])}</span><small>{LABELS[p['group']]}</small></figcaption></figure>'''
        return f'''<section class="wrap gallery-section" id="gallery" data-gallery data-limit="{limit}"><div class="section-heading"><div><p class="eyebrow">PHOTO JOURNAL</p><h2>{heading}</h2></div><p class="gallery-count" data-gallery-count aria-live="polite">{len(ids)} 张照片</p></div><div class="filter-row" data-filters hidden><button type="button" data-filter="all" aria-pressed="true">全部 <small>{len(ids)}</small></button>{filters}</div><div class="photo-grid">{figures}</div><div class="gallery-bottom"><button type="button" class="button outline" data-more hidden>再看 12 张 ↓</button></div></section>'''

    def page(slug,title,description,body,cover):
        pre = '../' if slug else ''
        canonical = BASE_URL + (slug+'/' if slug else '')
        extra = '<script defer src="' + pre + 'assets/court.js?v=' + asset_versions['court.js'] + '"></script>' if slug in ('', 'sports') else ''
        if not slug:
            extra='<link rel="stylesheet" href="assets/stations.css?v='+asset_versions['stations.css']+'"><script defer src="assets/crossing.js?v='+asset_versions['crossing.js']+'"></script>'+extra
        return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><title>{E(title)}｜Gavin Pan · 潘冠宇</title><meta name="description" content="{E(description)}"><meta name="theme-color" content="{'#071829' if not slug else '#0c2737'}"><meta name="color-scheme" content="light"><link rel="canonical" href="{canonical}"><meta property="og:type" content="website"><meta property="og:title" content="{E(title)}｜Gavin Pan · 潘冠宇"><meta property="og:description" content="{E(description)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{BASE_URL}assets/gallery/{photos[str(cover)]['file']}"><link rel="icon" href="{pre}assets/mark.svg" type="image/svg+xml"><link rel="stylesheet" href="{pre}assets/journal.css?v={asset_versions['journal.css']}"><link rel="stylesheet" href="{pre}assets/atmosphere.css?v={asset_versions['atmosphere.css']}"><link rel="stylesheet" href="{pre}assets/world.css?v={asset_versions['world.css']}"><link rel="stylesheet" href="{pre}assets/nightline.css?v={asset_versions['nightline.css']}"><script src="{pre}assets/journal.js?v={asset_versions['journal.js']}" defer></script><script src="{pre}assets/atmosphere.js?v={asset_versions['atmosphere.js']}" defer></script><script src="{pre}assets/world.js?v={asset_versions['world.js']}" defer></script>{extra}</head><body class="page-{slug or 'home'}" id="top">{chapter_atmosphere(slug)}{masthead(slug)}<main id="main">{body}{next_pages(slug) if slug else ''}{follow(slug)}</main>{footer(slug)}<dialog class="lightbox" aria-label="照片查看器"><div class="lightbox-top"><p data-lightbox-counter></p><button type="button" data-close aria-label="关闭照片">关闭 ×</button></div><div class="lightbox-stage"><button type="button" data-prev aria-label="上一张照片">←</button><img data-lightbox-image alt=""><button type="button" data-next aria-label="下一张照片">→</button></div><div class="lightbox-caption"><p data-lightbox-caption></p><a data-lightbox-original target="_blank" rel="noopener">打开大图 ↗</a></div></dialog></body></html>'''

    def intro(slug,eyebrow,title,description):
        return f'''<div class="wrap breadcrumb"><a href="../">首页</a><span>/</span><span>{dict((s,n) for s,n,i in SECTIONS)[slug]}</span><button class="share-button" type="button" data-share hidden>分享这一页</button><span class="share-status" role="status" aria-live="polite"></span></div><section class="wrap chapter-intro"><div><p class="eyebrow place-stamp">{sym(PLACES[slug][2])}<span>{PLACES[slug][1]}</span><span lang="en">{eyebrow}</span></p><h1>{title}</h1></div><p class="chapter-description">{description}</p></section>'''

    home = render_cover(img,landscape_scenes(),landscape_controls())

    sports = intro('sports','01 / SPORTS','24 号，<br><em>锋卫摇摆人。</em>',f"""{sym('NightBall')} 北大二队 · 医学队长<br>{sym('Flag')} 北大 DRAGONS · 腰旗橄榄球<br><a class="jump" href="#record">赛场记录 ↓</a><a class="jump" href="#gallery">比赛相册 ↓</a>""")
    sports += f'<figure class="wrap chapter-cover sports-cover">{img(208,"../",True)}<figcaption><span>ON THE COURT</span><span>球场上的时间。</span></figcaption></figure>'
    sports += '''<section id="record" class="wrap records-section"><div class="section-heading"><div><p class="eyebrow">THE SCOREBOARD</p><h2>赛场记录</h2></div></div><div class="records-grid"><article class="record big"><span>2026 / 北大 3v3 超级联赛</span><h3>冠军 <i>&amp;</i> MVP</h3><p>团队冠军 · 个人最有价值球员</p></article><article class="record"><span>2026 / 代表北京大学</span><h3>四强</h3><p>澳门大学世界名校邀请赛</p></article><article class="record"><span>2026 / 北大 DRAGONS</span><h3>全国八强</h3><p>安德玛巅峰碗 · 腰旗橄榄球</p></article><article class="record campus-record"><span>校园篮球</span><h3>从新生杯到北大杯。</h3><p>2021 届北大新生杯冠军<br>2021—2024 届北大杯冠军</p></article></div><div class="hobby-line"><span>我的运动清单</span><p>篮球 / 腰旗橄榄球 / 健身 / 攀岩 / 滑雪 / 游泳 / 羽毛球</p></div></section>'''
    sports += gallery(['basketball','flag','training'],heading='比赛、训练，还有队友。')

    sports += game_invite()

    research = intro('research','02 / RESEARCH','从预防医学，<br><em>到全球卫生。</em>','北京大学 · 全球卫生方向专硕研一<br>健康政策、社区调查与数据分析')
    research += f'''<section class="wrap research-intro"><figure>{img(238,'../',True)}<figcaption>校园里的我。</figcaption></figure><div><p class="eyebrow">PUBLIC HEALTH / GLOBAL HEALTH</p><h2>社区里，数据从哪里来？</h2><p>在北方农村常见慢性病家系队列项目里，我参与了现场调查，搜集和清洗数据。我也做过健康政策资料整理，在医院和疾控中心实习过。</p><div class="research-topics"><span>全球卫生</span><span>健康政策</span><span>社区调查</span><span>数据分析</span></div><a class="text-link" href="#work">科研经历</a></div></section>'''
    research += '''<section class="wrap research-project"><div><p class="eyebrow">DATA PROJECT / PYTHON</p><h2>变量少一点，<br>模型会怎样？</h2><p>用 WDBC 公开数据比较 30、10、5 个特征的逻辑回归模型。这是我学习 Python 时完成的课程项目。我在训练时做特征筛选，再用独立测试集比较三个模型的表现。</p><div class="actions"><a class="button red" href="../project/">打开交互项目</a><a class="text-link" href="https://github.com/aapan818-web/wdbc-feature-reduction" target="_blank" rel="noopener noreferrer">代码与报告</a></div></div><div class="feature-art" aria-label="比较30、10、5个输入特征"><span>FEATURES</span><div><b>30</b><i>→</i><b>10</b><i>→</i><b>5</b></div><p>特征减量 · 模型比较 · 可复现分析</p></div></section>
<section class="wrap research-work" id="work"><div class="section-heading"><div><p class="eyebrow">EXPERIENCE</p><h2>参与过的工作。</h2></div></div><div class="timeline"><article><time>2024.12 — 2025.07</time><div><h3>对非卫生援助的媒体报道研究</h3><p>参与非洲新闻媒体相关报道研究，负责数据筛选。</p></div></article><article><time>2024.07 — 2024.08</time><div><h3>北方农村常见慢性病家系队列</h3><p>参与现场研究，负责数据搜集与清洗。</p></div></article><article><time>2024.06 — 2024.07</time><div><h3>区域协同救援与远程医疗接受度</h3><p>参与暑期科研项目。</p></div></article><article><time>2024.02 — 2024.03</time><div><h3>关节、脊柱类医用耗材集中采购政策</h3><p>参与政策资料整理。</p></div></article></div><div class="experience-bottom"><div><p class="eyebrow">INTERNSHIPS</p><h3>医院与疾控实习</h3><p>北京海淀医院 · 2024.02—2025.01<br>深圳市疾病预防控制中心 · 2025.06—2025.09</p></div><div><p class="eyebrow">CAMPUS AWARD</p><h3>挑战杯 · 校级三等奖</h3><p>北京大学第 32 届挑战杯<br>五四青年科学奖</p></div></div></section>'''

    me = intro('me','03 / A LITTLE ABOUT ME','<span lang="en">Life, on<br><em>and off the court.</em></span>','<span lang="en">Gavin Pan / ENTP<br>Basketball · Global Health · Life</span>')
    me += f'''<section class="wrap me-intro"><div><p class="eyebrow">HELLO AGAIN</p><h2 lang="en">Hi, I’m Gavin.</h2><p lang="en">Look for No. 24 on the court. I play both guard and forward for PKU’s second basketball team. On the flag football field, I play for PKU DRAGONS.</p><p lang="en">I studied Preventive Medicine and am now in my first year of a master’s in Global Health at Peking University. When I’m away from my desk, you’ll find me climbing, lifting, skiing, swimming, or playing badminton.</p><p lang="en">My camera roll is mostly mountains, coastlines, and a cat named Lemon.</p><div class="me-labels" lang="en"><span>ENTP</span><span>Sports</span><span>Travel</span><span>Cats</span></div></div><figure>{img(217,'../',True)}<figcaption>红墙前，留一张。</figcaption></figure></section>'''
    me += gallery(['me'],heading='从小时候，到现在。')

    places = intro('places','04 / PLACES & LIGHT','从北疆，<br><em>到仙本那。</em>','雪山、湖泊、海边和城市街角。<br><a class="jump" href="#gallery">翻开旅行相册 ↓</a>')
    places += f'<figure class="wrap chapter-cover landscape-cover">{img(332,"../",True)}<figcaption><span>OUT THERE</span><span>山峰上的光。</span></figcaption></figure>'
    places += '<section class="wrap destinations"><p class="eyebrow">去过的地方</p><div>'+''.join(f'<span>{E(x)}</span>' for x in content['places'])+'</div></section>'
    places += gallery(['mountains','water','cities','campus'],heading='把风景收进相册。')

    pets = intro('pets','05 / PETS & LITTLE FRIENDS','这位，<br><em>叫柠檬。</em>','我家的猫。<br>名字很酸，长得很甜。')
    pets += f'''<section class="wrap pet-intro"><figure class="pet-cover">{img(270,'../',True)}</figure><div><p class="eyebrow">MEET LEMON</p><h2>柠檬<span class="pet-dot">。</span></h2><p class="pet-subtitle">Lemon</p><p>沙发上、桌子下，还有抬头看我的时候。</p><a class="text-link" href="#gallery">看看它的照片</a></div></section>'''
    pets += gallery(['cats','animals'],heading='柠檬，和路上的小动物。')

    pages = {'':('24 号的夜行列车','潘冠宇 Gavin Pan，北大二队 24 号锋卫摇摆人，全球卫生硕士生。逛湖畔地图，看比赛、旅途和宠物。',home,205),'sports':('运动','潘冠宇的运动记录、篮球与腰旗橄榄球比赛成绩和照片。',sports,208),'research':('科研与学习','潘冠宇的全球卫生学习、科研参与经历与公开数据项目。',research,238),'me':('性格与日常','潘冠宇，ENTP。爱好、童年照片与生活片刻。',me,217),'places':('旅行与风景','青甘大环线、北疆、大理、香格里拉和更多旅途中的照片。',places,332),'pets':('宠物','潘冠宇的猫咪柠檬，以及旅行中遇见的小动物。',pets,270)}
    for slug,(title,description,body,cover) in pages.items():
        dest = directory / slug / 'index.html'
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(page(slug,title,description,body,cover))
    return list(pages)


if __name__ == '__main__':
    print('Built:', ', '.join(build_homepage()))
