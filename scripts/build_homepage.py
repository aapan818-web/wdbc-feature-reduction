#!/usr/bin/env python3
"""Render the personal site from its public photo catalogue. No analysis runs."""
from pathlib import Path
import html
import json
import hashlib
import chapters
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
                      for name in ('atmosphere.css', 'atmosphere.js', 'world.css', 'world.js', 'nightline.css', 'crossing.js', 'court.js', 'journal.js', 'journal.css', 'stations.css', 'sunrise.css', 'daylight.css', 'daylight.js', 'chapters.css', 'chapters.js')}

    journeys = ((303, '山谷', 332, '雪山'), (260, '湖面', 307, '云雾'), (262, '热气球', 291, '日落'))

    def landscape_scenes():
        frames = []
        for i, (day, label, night, _) in enumerate(journeys):
            a, b = photos[str(day)], photos[str(night)]
            fallback = f'<noscript><img loading="lazy" src="assets/gallery/{a["file"]}" alt=""></noscript>' if i == 0 else ''
            frames.append(
                f'<div class="scene-frame{" is-active" if i == 0 else ""}" data-time-art="travel" data-scene="{i}" data-scene-name="{label}">'
                f'{fallback}<img class="view-day" data-src="assets/gallery/{a["file"]}" loading="lazy" width="{a["width"]}" height="{a["height"]}" alt="" decoding="async">'
                f'<img class="view-night" data-night="assets/gallery/{b["file"]}" width="{b["width"]}" height="{b["height"]}" alt="" decoding="async"></div>')
        return '<div class="landscape-layers" aria-hidden="true">' + ''.join(frames) + '<div class="landscape-shade"></div></div>'

    def landscape_controls():
        buttons = ''.join(f'<button type="button" data-scene-select="{i}" data-day-label="{label}" data-evening-label="{moon}" aria-pressed="{"true" if i == 0 else "false"}">{label}</button>' for i,(_,label,_,moon) in enumerate(journeys))
        return f'<div class="wrap scene-bar"><p class="scene-caption">{sym("Aperture")}<span>GAVIN PAN</span>旅途摄影</p><div class="scene-controls" role="group" aria-label="切换旅行照片" hidden>{buttons}</div><span class="scene-status" role="status" aria-live="polite"></span></div>'

    def img(ident, prefix='', eager=False, cls=''):
        p = photos[str(ident)]
        return f'<img class="{cls}" src="{prefix}assets/gallery/{p["file"]}" width="{p["width"]}" height="{p["height"]}" alt="{E(p["caption"])}" loading="{"eager" if eager else "lazy"}" decoding="async"{chr(32)+"fetchpriority=high" if eager else ""}>'

    def footer(slug):
        pre = '../' if slug else ''
        return f'<footer class="wrap footer"><a href="{pre or "./"}">Gavin Pan © 2026</a><a href="#top">回到顶部</a></footer>'

    def gallery(keys, prefix='../', heading='相册', limit=12):
        ids = [i for key in keys for i in groups[key]]
        if keys == ['me']:
            early=['246','277','278']
            ids = [k for k in early if k in ids]+[k for k in ids if k not in early]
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
        if slug:
            experiment='<script defer src="../project/assets/results.js"></script>' if slug=='research' else ''
            extra+='<link rel="stylesheet" href="../assets/chapters.css?v='+asset_versions['chapters.css']+'">'+experiment+'<script defer src="../assets/chapters.js?v='+asset_versions['chapters.js']+'"></script>'
        extra+='<link rel="stylesheet" href="'+pre+'assets/daylight.css?v='+asset_versions['daylight.css']+'"><script defer src="'+pre+'assets/daylight.js?v='+asset_versions['daylight.js']+'"></script>'
        if not slug:
            extra+='<link rel="stylesheet" href="assets/sunrise.css?v='+asset_versions['sunrise.css']+'">'
        sky_init="<script>try{if(localStorage.getItem('gavin-lake-light')==='night')document.documentElement.dataset.hour='night'}catch{}</script>"
        if not slug:
            # Start the matching train before the deferred scripts. Keep the other
            # picture lazy until a visitor actually chooses the opposite time.
            sky_init+="""<script>(()=>{const m=s=>matchMedia('(max-aspect-ratio:'+s+')').matches;
const crop=m('17/25')?'-portrait':m('17/20')?'-tablet':m('5/4')?'-square':'';
const line=document.documentElement.dataset.hour==='night'?'nightline/rail':'sunrise/express';
const l=document.createElement('link');l.rel='preload';l.as='image';l.fetchPriority='high';
l.href='assets/'+line+crop+'.webp';document.head.append(l)})();</script>"""
        header=chapters.head(slug) if slug else masthead('')
        stop_class=' world-stop' if slug else ''
        theme='#c4e5f9' if slug else '#c8e6f4'
        return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><title>{E(title)}｜Gavin Pan · 潘冠宇</title><meta name="description" content="{E(description)}"><meta name="theme-color" content="{theme}"><meta name="color-scheme" content="light"><style>@view-transition{{navigation:auto}}</style>{sky_init}<link rel="canonical" href="{canonical}"><meta property="og:type" content="website"><meta property="og:title" content="{E(title)}｜Gavin Pan · 潘冠宇"><meta property="og:description" content="{E(description)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{BASE_URL}assets/gallery/{photos[str(cover)]['file']}"><link rel="icon" href="{pre}assets/mark.svg" type="image/svg+xml"><link rel="stylesheet" href="{pre}assets/journal.css?v={asset_versions['journal.css']}"><link rel="stylesheet" href="{pre}assets/atmosphere.css?v={asset_versions['atmosphere.css']}"><link rel="stylesheet" href="{pre}assets/world.css?v={asset_versions['world.css']}"><link rel="stylesheet" href="{pre}assets/nightline.css?v={asset_versions['nightline.css']}"><script src="{pre}assets/journal.js?v={asset_versions['journal.js']}" defer></script><script src="{pre}assets/atmosphere.js?v={asset_versions['atmosphere.js']}" defer></script><script src="{pre}assets/world.js?v={asset_versions['world.js']}" defer></script>{extra}</head><body class="page-{slug or 'home'}{stop_class}" id="top">{header}<main id="main">{body}{chapters.routes(slug) if slug else ''}{follow(slug)}</main>{footer(slug)}<dialog class="lightbox" aria-label="照片查看器"><div class="lightbox-top"><p data-lightbox-counter></p><button type="button" data-close aria-label="关闭照片">关闭 ×</button></div><div class="lightbox-stage"><button type="button" data-prev aria-label="上一张照片">←</button><img data-lightbox-image alt=""><button type="button" data-next aria-label="下一张照片">→</button></div><div class="lightbox-caption"><p data-lightbox-caption></p><a data-lightbox-original target="_blank" rel="noopener">打开大图 ↗</a></div></dialog></body></html>'''

    home = render_cover(img,landscape_scenes(),landscape_controls())
    sports = chapters.sports(img,gallery,game_invite)
    research = chapters.research(img)
    me = chapters.journal(img,gallery)
    places = chapters.places(img,gallery,content['places'])
    pets = chapters.pets(img,gallery)

    pages = {'':('24 号的湖畔列车','潘冠宇 Gavin Pan，北大二队 24 号锋卫摇摆人，全球卫生硕士生。逛湖畔地图，看比赛、旅途和宠物。',home,205),'sports':('运动','潘冠宇的运动记录、篮球与腰旗橄榄球比赛成绩和照片。',sports,208),'research':('科研与学习','潘冠宇的全球卫生学习、科研参与经历与公开数据项目。',research,238),'me':('性格与日常','潘冠宇，ENTP。爱好、童年照片与生活片刻。',me,217),'places':('旅行与风景','青甘大环线、北疆、大理、香格里拉和更多旅途中的照片。',places,332),'pets':('宠物','潘冠宇的猫咪柠檬，以及旅行中遇见的小动物。',pets,270)}
    for slug,(title,description,body,cover) in pages.items():
        dest = directory / slug / 'index.html'
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(page(slug,title,description,body,cover))
    return list(pages)


if __name__ == '__main__':
    print('Built:', ', '.join(build_homepage()))
