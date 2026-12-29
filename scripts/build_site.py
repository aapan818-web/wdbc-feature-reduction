#!/usr/bin/env python3
"""Build the two local/GitHub Pages-compatible pages from verified analysis outputs.

No training or publication occurs here. Run after outputs/summary.json exists.
Optional profile.json fields: display_name, username, bio, github_url,
repository_url, homepage_status, public_report_approved. Public report inputs
are public_report/main.pdf and public_report/overleaf_source.zip.
"""
from pathlib import Path
import csv
import html
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs'
DOCS = ROOT / 'docs'
PROJECT = DOCS / 'project'
ASSETS = PROJECT / 'assets'
DOWNLOADS = PROJECT / 'downloads'
E = lambda value: html.escape(str(value), quote=True)


def number(value, places=3):
    return '未定义' if value is None else f'{float(value):.{places}f}'


def interval(lo, hi):
    return f'[{number(lo)}, {number(hi)}]'


def positive(value):
    return f'{float(value):+.4f}'


def url(value, fallback='#'):
    text = str(value or '')
    return E(text) if text.startswith(('https://', 'http://')) else fallback


def load_profile():
    path = ROOT / 'profile.json'
    profile = json.loads(path.read_text()) if path.exists() else {}
    profile.setdefault('username', 'aapan818-web')
    profile.setdefault('homepage_status', 'deferred_by_user')
    profile.setdefault('display_name', profile.get('name') or profile['username'])
    profile.setdefault('bio', '这里记录 Python 课程中的学习与实践：从数据读取、统计分析到模型评价，让每一项结论都有可追溯的依据。')
    profile.setdefault('github_url', f'https://github.com/{profile["username"]}')
    return profile


CSS = r'''
:root{--paper:#f6f5ef;--white:#fff;--ink:#17312f;--muted:#5d6e68;--line:#d8dfd7;--teal:#14675b;--light:#e7eee5;--orange:#b66639;--navy:#203f4c;--yellow:#e6d89d;--mono:ui-monospace,SFMono-Regular,Consolas,monospace}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:88px}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.8 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}a{color:inherit;text-decoration-thickness:1px;text-underline-offset:5px}a:hover{color:var(--teal)}button,a,input{touch-action:manipulation}button{font:inherit}button:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid #c98735;outline-offset:5px}button{cursor:pointer}.skip{position:fixed;top:-100px;left:16px;background:var(--ink);color:#fff;padding:10px;z-index:99}.skip:focus{top:8px}.wrap{width:min(1180px,calc(100% - 80px));margin:0 auto}.topbar{position:sticky;top:0;z-index:5;background:rgba(246,245,239,.98);border-bottom:1px solid var(--line)}.nav{display:flex;align-items:center;justify-content:space-between;min-height:76px;gap:20px}.brand{display:flex;align-items:center;gap:12px;text-decoration:none;font-size:15px;font-weight:700;letter-spacing:.02em}.brand-mark{display:grid;place-items:center;border:1px solid var(--ink);width:35px;height:35px;font-family:var(--mono);font-size:12px}.nav-links{display:flex;align-items:center;gap:26px;font-size:13px}.nav-links a{text-decoration:none}.nav-links a.active{color:var(--teal);border-bottom:1px solid var(--teal)}.eyebrow{display:flex;align-items:center;gap:10px;color:var(--teal);font:11px/1.6 var(--mono);letter-spacing:.13em;text-transform:uppercase}.eyebrow::before{content:'';width:25px;height:1px;background:currentColor}.hero{padding:80px 0 58px}.home-hero{display:grid;grid-template-columns:1.2fr .8fr;gap:60px;align-items:center;min-height:550px}.hero h1{font-size:clamp(36px,4.4vw,58px);letter-spacing:-.04em;line-height:1.3;margin:22px 0}.hero h1 em{font-style:normal;color:var(--teal)}.hero p.lede{color:var(--muted);max-width:690px;font-size:17px;line-height:1.9}.hero .intro{max-width:600px;color:var(--muted)}.button-row{display:flex;gap:12px;flex-wrap:wrap;margin-top:28px}.button{display:inline-flex;align-items:center;justify-content:center;gap:20px;text-decoration:none;padding:11px 20px;border:1px solid var(--ink);font-size:13px;background:transparent;color:var(--ink)}.button.primary{background:var(--ink);color:var(--white)}.button:hover{background:var(--light);color:var(--ink)}.button.primary:hover{background:var(--teal);color:var(--white)}.button.disabled{color:var(--muted);border-color:var(--line);cursor:default}.hero-note{font-size:12px;color:var(--muted);margin-top:18px}.research-cover{background:var(--ink);padding:32px;color:#f1f4ea;min-height:330px;position:relative;overflow:hidden}.cover-top{display:flex;justify-content:space-between;color:#c4d5c4;font:10px var(--mono);letter-spacing:.1em}.cover-circles{display:flex;align-items:center;gap:12px;margin:50px 0 38px}.cover-circle{display:flex;align-items:center;justify-content:center;border:1px solid #9faf9e;border-radius:50%;font:32px var(--mono);width:100px;height:100px}.cover-circle:nth-child(2){width:80px;height:80px;background:#d1dcc5;color:var(--ink)}.cover-circle:nth-child(3){width:64px;height:64px;border-color:#cba36e;color:#e5ca9f}.cover-line{height:1px;flex:1;background:#8da89a}.research-cover h2{font-size:19px;line-height:1.6;font-weight:500;margin:0 0 5px}.research-cover p{font-size:12px;line-height:1.9;color:#c4d5c4;margin:0}.section{padding:58px 0;border-top:1px solid var(--line)}.section-head{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:end;margin-bottom:28px}.section-head h2{font-size:30px;line-height:1.4;letter-spacing:-.02em;margin:10px 0 0}.section-head p{color:var(--muted);font-size:14px;margin:0;max-width:600px}.section-number{font:11px var(--mono);color:var(--teal);letter-spacing:.09em}.project-feature{display:grid;grid-template-columns:1fr 1fr;border:1px solid var(--line);background:white}.project-feature .feature-body{padding:38px}.project-feature h3{font-size:25px;line-height:1.5;margin:18px 0 16px}.project-feature p{font-size:14px;color:var(--muted)}.tags{display:flex;flex-wrap:wrap;gap:7px}.tag{display:inline-block;padding:3px 9px;background:var(--light);color:var(--teal);font-size:11px}.feature-data{padding:35px;background:#e9eee5;display:flex;flex-direction:column;justify-content:center}.feature-data h4{font-size:14px;font-weight:500;margin:0 0 16px}.mini-row{display:grid;grid-template-columns:45px 1fr 50px;gap:14px;align-items:center;font:12px var(--mono);margin:16px 0}.mini-track{height:10px;background:#d8e0d5}.mini-fill{height:10px;background:var(--teal)}.mini-foot{font-size:11px;color:var(--muted);margin:16px 0 0;line-height:1.8}.learning-list{display:grid;grid-template-columns:repeat(3,1fr);gap:32px}.learning-item{border-top:2px solid var(--ink);padding-top:16px}.learning-item span{font:11px var(--mono);color:var(--teal)}.learning-item h3{font-size:18px;margin:12px 0 8px}.learning-item p{font-size:14px;color:var(--muted);margin:0}.footbar{border-top:1px solid var(--line);padding:28px 0;margin-top:20px;color:var(--muted);font-size:12px}.footer-flex{display:flex;justify-content:space-between;gap:30px}.footer-flex p{margin:0}.project-hero{padding:54px 0 40px}.project-hero h1{max-width:860px}.metadata{display:flex;flex-wrap:wrap;gap:8px 23px;color:var(--muted);font-size:12px;margin-top:24px}.metadata b{color:var(--ink);font-weight:500}.rule{height:1px;background:var(--line);margin:25px 0}.facts{display:grid;grid-template-columns:repeat(4,1fr);padding:22px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}.fact{padding:0 22px;border-left:1px solid var(--line)}.fact:first-child{padding-left:0;border-left:0}.fact strong{display:block;font:32px/1.4 var(--mono);font-weight:500}.fact span{font-size:12px;color:var(--muted)}.lab{background:#fff;border:1px solid var(--line);padding:30px}.lab-top{display:flex;align-items:center;justify-content:space-between;gap:20px;margin-bottom:24px}.lab-title{margin:0;font-size:17px}.lab-top p{font-size:12px;color:var(--muted);margin:3px 0 0}.switch{display:inline-flex;border:1px solid var(--ink);padding:4px;gap:4px;flex-shrink:0}.switch button{min-width:66px;border:0;background:transparent;padding:9px 14px;font:14px var(--mono);color:var(--ink)}.switch button[aria-pressed=true]{background:var(--ink);color:white}.lab-status{font-size:12px;color:var(--teal);margin:12px 0}.metric-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:15px;padding:24px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}.metric .caption{font-size:11px;color:var(--muted)}.metric strong{display:block;font:34px/1.5 var(--mono);color:var(--ink);font-weight:400}.metric small{font-size:11px;color:var(--muted);display:block}.experiment-grid{display:grid;grid-template-columns:1fr 1.1fr;gap:36px;margin-top:28px}.panel-label{font-size:13px;margin:0 0 12px;font-weight:600}.matrix{border-collapse:separate;border-spacing:4px;width:100%;font-size:12px;text-align:center}.matrix td,.matrix th{padding:13px 6px;text-align:center;border:0}.matrix th{font-weight:500;color:var(--muted);background:transparent}.matrix td{background:#edf2eb}.matrix td.error{background:#f5e7d8}.matrix .count{display:block;font:30px/1.4 var(--mono);color:var(--ink)}.matrix .cellname{font-size:11px;color:var(--muted)}.feature-list{display:flex;flex-wrap:wrap;gap:6px;align-content:start}.feature-token{font:11px/1.6 var(--mono);padding:5px 9px;border:1px solid var(--line);background:#f6f8f3;overflow-wrap:anywhere}.small{font-size:12px;color:var(--muted);line-height:1.8}.muted{color:var(--muted)}.table-scroll{overflow-x:auto;max-width:100%;border:1px solid var(--line);background:#fff}.results-table{border-collapse:collapse;width:100%;font-size:12px;min-width:850px}.results-table th,.results-table td{padding:13px 14px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}.results-table thead th{background:#e9eee5;font-weight:600}.results-table tbody th{font-weight:600}.results-table td.num{font-family:var(--mono);font-size:12px}.results-table .cv-cell{background:#f3f6f1}.results-table tbody tr:last-child td,.results-table tbody tr:last-child th{border-bottom:0}.results-table .model-current th{box-shadow:inset 3px 0 var(--teal)}.table-caption{display:flex;gap:20px;flex-wrap:wrap;font-size:11px;color:var(--muted);margin:12px 0}.table-caption span::before{content:'';display:inline-block;width:9px;height:9px;margin-right:6px;background:#e9eee5}.table-caption span:last-child::before{background:#fff;border:1px solid #a6b4a7}.grid2{display:grid;grid-template-columns:1fr 1fr;gap:24px}.figure{margin:0;background:#fff;border:1px solid var(--line);padding:15px}.figure img{display:block;width:100%;height:auto}.figure figcaption{font-size:12px;color:var(--muted);padding:13px 6px 4px;line-height:1.8}.span2{grid-column:1/-1}.method-grid{display:grid;grid-template-columns:1fr 1fr;gap:40px}.method-list{counter-reset:method;margin:0;padding:0;list-style:none}.method-list li{counter-increment:method;border-top:1px solid var(--line);padding:17px 0 17px 38px;position:relative;font-size:14px}.method-list li:before{content:'0' counter(method);position:absolute;left:0;color:var(--teal);font:11px var(--mono);top:21px}.method-list strong{display:block;margin-bottom:5px}.method-list p{margin:0;color:var(--muted);font-size:13px}.note{padding:20px 24px;background:#eaf0e6;border-left:3px solid var(--teal);font-size:13px;color:var(--ink);margin:20px 0}.note.warm{background:#f3ecdf;border-left-color:var(--orange)}.note p{margin:0}.note p+p{margin-top:10px}.boundaries{display:grid;grid-template-columns:repeat(3,1fr);gap:30px}.boundary{border-top:1px solid var(--ink);padding-top:17px}.boundary h3{font-size:16px;margin:0 0 8px}.boundary p{font-size:13px;color:var(--muted);margin:0}.sources{display:grid;grid-template-columns:1fr 1fr;gap:36px}.sources h3{font-size:16px}.sources p,.sources li{font-size:13px;color:var(--muted)}.sources ul{padding-left:18px}.download-list{display:flex;flex-direction:column;gap:10px}.download-list a{display:flex;justify-content:space-between;gap:20px;padding:12px 0;border-bottom:1px solid var(--line);text-decoration:none;font-size:13px}.download-list small{color:var(--muted);font-family:var(--mono)}.contrast{display:flex;gap:20px;padding:15px 0;border-bottom:1px solid var(--line);justify-content:space-between}.contrast b{font-weight:500;font-size:14px}.contrast span{font:13px var(--mono)}details{margin:18px 0;padding:16px 0;border-top:1px solid var(--line)}summary{cursor:pointer;font-size:13px;font-weight:600}.plain-table{border-collapse:collapse;font-size:12px;width:100%;min-width:540px}.plain-table td,.plain-table th{padding:10px;border-bottom:1px solid var(--line);text-align:left}.plain-table th{background:#eef2eb}.pending{border:1px dashed #aebbb1;padding:20px;color:var(--muted);font-size:13px}.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
@media(max-width:950px){.wrap{width:calc(100% - 48px)}.nav-links{gap:17px}.home-hero{gap:32px}.cover-circles{gap:8px}.cover-circle{width:85px;height:85px}.cover-circle:nth-child(2){width:70px;height:70px}.cover-circle:nth-child(3){width:55px;height:55px}.hero h1{font-size:42px}.experiment-grid{gap:20px}.metric strong{font-size:29px}.lab{padding:22px}.project-feature .feature-body{padding:28px}}
@media(max-width:700px){html{scroll-padding-top:72px}.wrap{width:calc(100% - 36px)}.nav{min-height:66px;align-items:center;gap:12px}.brand{font-size:12px;gap:8px}.brand-mark{width:28px;height:28px;font-size:10px}.nav-links{gap:13px;font-size:12px}.nav-links .desktop-only{display:none}.hero{padding:44px 0 32px}.home-hero{display:block;min-height:0}.home-hero .research-cover{margin-top:32px;min-height:280px}.hero h1{font-size:35px}.hero p.lede{font-size:15px}.hero .intro{font-size:14px}.cover-circles{margin:35px 0 30px;max-width:280px}.section{padding:38px 0}.section-head{grid-template-columns:1fr;gap:14px;margin-bottom:22px}.section-head h2{font-size:25px}.section-head p{font-size:13px}.project-feature{grid-template-columns:1fr}.project-feature .feature-body,.feature-data{padding:25px}.project-feature h3{font-size:22px}.learning-list{grid-template-columns:1fr;gap:22px}.learning-item{padding-top:12px}.learning-item h3{margin:8px 0}.facts{grid-template-columns:repeat(2,1fr);gap:24px 0}.fact:nth-child(3){padding-left:0;border-left:0}.fact strong{font-size:26px;white-space:nowrap}.fact{padding-left:18px}.project-hero h1{font-size:34px}.metadata{font-size:11px;gap:5px 15px}.lab{padding:17px}.lab-top{display:block;margin-bottom:18px}.switch{margin-top:18px;width:100%}.switch button{flex:1}.metric-grid{grid-template-columns:1fr 1fr;gap:18px 12px;padding:18px 0}.metric strong{font-size:30px}.experiment-grid,.grid2,.method-grid,.sources,.boundaries{grid-template-columns:1fr}.experiment-grid{gap:24px}.method-grid{gap:16px}.boundaries{gap:24px}.grid2{gap:18px}.figure{padding:8px}.figure figcaption{font-size:11px}.span2{grid-column:auto}.note{padding:17px;font-size:12px}.footer-flex{display:block}.footer-flex p+p{margin-top:10px}.contrast{display:block}.contrast span{display:block;margin-top:5px}.sources{gap:20px}.button-row{gap:10px}.button{padding:10px 14px;font-size:12px}.table-scroll{margin-left:0;margin-right:0}.feature-token{font-size:10px}.footbar{padding:24px 0}.research-cover{padding:25px}.cover-circle{font-size:26px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
@media print{.topbar,.button-row,.switch,.skip{display:none}.wrap{width:100%}.hero,.section{padding:20px 0}.hero h1{font-size:28px}.lab,.figure{break-inside:avoid}.table-scroll{overflow:visible}.results-table{min-width:0;font-size:9px}.results-table th,.results-table td{padding:6px}.grid2,.experiment-grid{grid-template-columns:1fr 1fr}body{background:white;font-size:11px}.footbar{font-size:9px}a{text-decoration:none}}
'''


def shell(title, content, profile, is_project=False):
    up = '../' if is_project else ''
    home = ('../index.html' if is_project else 'index.html') if profile.get('homepage_status') != 'deferred_by_user' else 'index.html'
    project_href = 'index.html' if is_project else 'project/index.html'
    name = E(profile['display_name'])
    home_nav = f'<a href="{home}">主页</a>' if profile.get('homepage_status') != 'deferred_by_user' else ''
    section_nav = '<a href="#experiment">交互</a><a href="#results">结果</a><a href="#methods" class="desktop-only">方法</a><a href="#materials">材料</a>' if is_project else ''
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="Python课程项目：WDBC乳腺肿块良恶性分类中的特征减量，比较5、10、30个特征的模型表现与不确定性。"><meta name="color-scheme" content="light"><title>{E(title)}</title><link rel="stylesheet" href="{up}assets/site.css"></head><body><a class="skip" href="#main">跳到主要内容</a><header class="topbar"><div class="wrap nav"><a class="brand" href="{home}" aria-label="{name}，{'项目首页' if profile.get('homepage_status') == 'deferred_by_user' else '个人主页'}"><span class="brand-mark" aria-hidden="true">{E(profile["display_name"][0])}</span><span>{name}</span></a><nav class="nav-links" aria-label="主要导航">{home_nav}<a href="{project_href}" {'class="active"' if is_project else ''}>项目</a>{section_nav}<a class="desktop-only" href="{url(profile.get('github_url'))}" target="_blank" rel="noopener noreferrer">GitHub ↗</a></nav></div></header><main id="main">{content}</main><footer class="footbar"><div class="wrap footer-flex"><p>© 2026 {name} · Python 课程学习与实践</p><p>公开数据 · 可复现分析 · 结论限定于本次实验</p></div></footer>{'<script src="assets/results.js"></script><script src="assets/project.js"></script>' if is_project else ''}</body></html>'''


def copy_figure(path):
    if not path:
        return None
    source = (OUT / path).resolve()
    if not source.is_relative_to(OUT.resolve()) or not source.is_file():
        return None
    dest = ASSETS / source.name
    shutil.copy2(source, dest)
    return 'assets/' + dest.name


def figure(path, caption, alt, wide=False):
    source = copy_figure(path)
    if not source:
        return ''
    with (PROJECT/source).open('rb') as handle:
        header = handle.read(24)
    dimensions = f' width="{int.from_bytes(header[16:20], "big")}" height="{int.from_bytes(header[20:24], "big")}"' if header.startswith(bytes.fromhex('89504e470d0a1a0a')) else ''
    return f'<figure class="figure {"span2" if wide else ""}"><a href="{E(source)}" target="_blank" rel="noopener" aria-label="打开大图：{E(alt)}"><img src="{E(source)}" alt="{E(alt)}" loading="eager"{dimensions}></a><figcaption>{caption}</figcaption></figure>'


def download_files(profile):
    # Only the approved, separately prepared public edition enters the website.
    report = source_archive = None
    if profile.get('public_report_approved') is True:
        report = ROOT / 'public_report/main.pdf'
        source_archive = ROOT / 'public_report/overleaf_source.zip'
        for item in (report, source_archive):
            if not item.is_file():
                raise FileNotFoundError(f'已批准的公开报告文件尚未准备完成：{item.relative_to(ROOT)}')
        shutil.copy2(report, DOWNLOADS/'report.pdf')
        shutil.copy2(source_archive, DOWNLOADS/'overleaf_source.zip')
    else:
        # Remove only build-owned public exports if public approval is withdrawn.
        (DOWNLOADS/'report.pdf').unlink(missing_ok=True)
        (DOWNLOADS/'overleaf_source.zip').unlink(missing_ok=True)
    shutil.copy2(OUT/'summary.json', DOWNLOADS/'summary.json')
    tables = sorted((OUT/'tables').glob('*.csv')) if (OUT/'tables').exists() else []
    for p in tables:
        shutil.copy2(p, DOWNLOADS/p.name)
    return report, tables, source_archive


def build_project_entry():
    """Create a project redirect, never a substitute personal homepage."""
    (DOCS/'index.html').write_text('''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="refresh" content="0; url=project/index.html"><title>课程项目入口</title><link rel="stylesheet" href="assets/site.css"></head><body><main class="wrap"><section class="hero"><h1>课程项目展示</h1><p>正在进入项目页面。</p><p><a class="button primary" href="project/index.html">进入项目展示页 →</a></p></section></main></body></html>''')


HOME_CSS = r'''
.home-page{--home-muted:#65716b;--home-line:#d7ddd4;background:#f6f5ef}.home-page .home-wrap{width:min(1180px,calc(100% - 80px));margin:auto}.home-page .home-nav{display:flex;justify-content:space-between;align-items:center;min-height:80px;gap:24px}.home-page .home-brand{display:flex;align-items:center;gap:13px;text-decoration:none;font-size:14px;letter-spacing:.08em;font-weight:600}.home-page .home-mark{font-family:"Songti SC","STSong",serif;border:1px solid var(--ink);display:grid;place-items:center;width:36px;height:36px;font-size:19px;line-height:1}.home-page .home-links{display:flex;gap:30px;align-items:center;font-size:12px}.home-page .home-links a{text-decoration:none}.home-page .home-topbar{border-bottom:1px solid var(--home-line)}.home-page .home-intro{display:grid;grid-template-columns:1.12fr .88fr;gap:88px;align-items:center;padding:62px 0 66px}.home-page .home-overline{font:11px/1.7 var(--mono);letter-spacing:.16em;color:var(--teal);margin:0 0 24px}.home-page .home-name{font-size:92px;letter-spacing:.06em;font-weight:600;line-height:1.15;margin:0 0 28px}.home-page .home-tagline{font-family:"Songti SC","STSong",serif;font-size:28px;font-weight:500;letter-spacing:.02em;margin:0 0 20px;line-height:1.6}.home-page .home-lead{color:var(--home-muted);max-width:390px;font-size:15px;line-height:2.1;margin:0 0 12px}.home-page .home-intro .button-row{margin-top:30px}.home-page .home-scroll{font:10px var(--mono);letter-spacing:.12em;color:var(--home-muted);display:flex;align-items:center;gap:16px;margin-top:62px}.home-page .home-scroll:before{content:'';height:1px;width:48px;background:#a5b3a5}.home-page .home-portrait{margin:0;position:relative;padding-left:18px}.home-page .home-portrait:before{content:'';position:absolute;width:55%;height:75%;left:0;bottom:45px;background:#dce3d8;z-index:-1}.home-page .home-portrait img{display:block;width:100%;height:570px;object-fit:cover;object-position:50% 44%;background:#d7c8bc}.home-page .home-portrait figcaption{display:flex;justify-content:space-between;gap:20px;font-size:11px;color:var(--home-muted);padding:13px 0;letter-spacing:.04em}.home-page .home-portrait figcaption span:first-child{font-family:var(--mono)}.home-page .home-section{padding:70px 0;border-top:1px solid var(--home-line)}.home-page .home-section-label{font:11px var(--mono);letter-spacing:.12em;color:var(--teal);margin:0 0 18px}.home-page .home-section h2{font-size:32px;letter-spacing:.01em;font-weight:500;line-height:1.5;margin:0}.home-page .home-about{display:grid;grid-template-columns:.8fr 1.2fr;gap:100px}.home-page .home-about-title h2{font-family:"Songti SC","STSong",serif;font-size:37px;line-height:1.65}.home-page .home-about-copy{font-size:16px;line-height:2.15;color:#3f5149;padding-top:22px}.home-page .home-about-copy p{margin:0 0 22px}.home-page .home-about-copy p:last-child{margin-bottom:0}.home-page .home-section-heading{display:flex;justify-content:space-between;align-items:end;gap:40px;margin-bottom:32px}.home-page .home-section-heading>p{font-size:13px;color:var(--home-muted);max-width:390px;margin:0 0 5px;line-height:1.9}.home-page .home-photo-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}.home-page .home-photo{margin:0}.home-page .home-photo a{display:block;overflow:hidden;background:#e1e4dc}.home-page .home-photo img{display:block;width:100%;height:410px;object-fit:cover;object-position:center 44%;transition:transform .3s ease}.home-page .home-photo a:hover img{transform:scale(1.015)}.home-page .home-photo figcaption{font-size:13px;color:#42544c;padding-top:14px;display:flex;gap:18px;align-items:baseline}.home-page .home-photo figcaption span{font:10px var(--mono);color:var(--home-muted)}.home-page .home-photo:last-child img{object-position:55% center}.home-page .home-project-panel{background:#17312f;color:#f8f8ef;display:grid;grid-template-columns:1.15fr .85fr;gap:60px;padding:48px 50px;align-items:center}.home-page .home-project-kicker{font:10px var(--mono);color:#c1d3c2;letter-spacing:.12em;margin:0 0 20px}.home-page .home-project-panel h3{font-size:28px;font-weight:500;line-height:1.6;letter-spacing:.01em;margin:0 0 20px}.home-page .home-project-panel p{font-size:13px;color:#cad7cc;line-height:2;max-width:560px}.home-page .home-project-panel .button{border-color:#d4dfd1;color:#f8f8ef}.home-page .home-project-panel .button:hover{background:#dfe7db;color:#17312f}.home-page .home-project-panel .home-code-link{color:#d4dfd1;font-size:12px;align-self:center;text-underline-offset:6px}.home-page .home-feature-comparison{border-left:1px solid #50655b;padding-left:50px}.home-page .home-feature-caption{font:10px var(--mono);letter-spacing:.1em;color:#c1d3c2;margin-bottom:24px}.home-page .home-feature-line{display:flex;align-items:baseline;gap:15px;margin:16px 0}.home-page .home-feature-line strong{font:42px/1.2 var(--mono);font-weight:400;width:72px}.home-page .home-feature-line i{display:block;height:2px;background:#d5c799;width:var(--bar);align-self:center}.home-page .home-feature-line small{font-size:11px;color:#c1d3c2;margin-left:auto;white-space:nowrap}.home-page .home-project-note{font-size:11px;color:#afc3b5;line-height:1.8;margin-top:25px;max-width:280px}.home-page .home-closing{display:flex;justify-content:space-between;align-items:center;gap:35px;padding:60px 0 68px;border-top:1px solid var(--home-line)}.home-page .home-closing p{font-family:"Songti SC","STSong",serif;font-size:23px;margin:0;letter-spacing:.04em}.home-page .home-closing a{font-size:12px}.home-page .home-footer{border-top:1px solid var(--home-line);padding:22px 0;color:var(--home-muted);font-size:11px}.home-page .home-footer .home-wrap{display:flex;justify-content:space-between;gap:24px}.home-page .home-footer p{margin:0}
@media(max-width:1050px){.home-page .home-intro{gap:44px;grid-template-columns:1fr 1fr}.home-page .home-name{font-size:78px}.home-page .home-portrait img{height:515px}.home-page .home-about{gap:50px}.home-page .home-photo img{height:350px}.home-page .home-project-panel{padding:36px;gap:35px}.home-page .home-feature-comparison{padding-left:30px}}
@media(max-width:700px){.home-page .home-wrap{width:calc(100% - 36px)}.home-page .home-nav{min-height:68px;gap:15px}.home-page .home-brand{font-size:13px;gap:10px}.home-page .home-mark{width:30px;height:30px;font-size:17px}.home-page .home-links{gap:18px;font-size:12px}.home-page .home-links .optional{display:none}.home-page .home-intro{grid-template-columns:1fr;gap:30px;padding:38px 0 38px}.home-page .home-overline{font-size:10px;margin-bottom:19px}.home-page .home-name{font-size:66px;margin-bottom:20px}.home-page .home-tagline{font-size:24px;margin-bottom:15px}.home-page .home-lead{font-size:14px;line-height:1.95;max-width:100%}.home-page .home-intro .button-row{margin-top:22px}.home-page .home-scroll{display:none}.home-page .home-portrait{padding-left:12px;margin-top:0}.home-page .home-portrait img{height:445px;object-position:50% 36%}.home-page .home-portrait figcaption{font-size:10px;padding:11px 0}.home-page .home-section{padding:42px 0}.home-page .home-about{grid-template-columns:1fr;gap:6px}.home-page .home-about-title h2{font-size:29px;line-height:1.55}.home-page .home-about-title br{display:none}.home-page .home-about-copy{padding-top:13px;font-size:15px;line-height:2.05}.home-page .home-section-label{font-size:10px;margin-bottom:13px}.home-page .home-section h2{font-size:27px}.home-page .home-section-heading{display:block;margin-bottom:24px}.home-page .home-section-heading>p{margin-top:15px;font-size:12px;max-width:100%}.home-page .home-photo-grid{grid-template-columns:1fr;gap:30px}.home-page .home-photo img{height:auto;max-height:520px;aspect-ratio:4/5;object-fit:cover}.home-page .home-photo figcaption{font-size:12px;padding-top:11px}.home-page .home-project-panel{grid-template-columns:1fr;gap:28px;padding:26px 23px}.home-page .home-project-panel h3{font-size:24px;margin-bottom:15px}.home-page .home-project-panel p{font-size:12px}.home-page .home-feature-comparison{border-left:0;border-top:1px solid #50655b;padding:25px 0 0}.home-page .home-feature-line{margin:13px 0}.home-page .home-feature-line strong{font-size:34px}.home-page .home-project-note{max-width:100%;margin-top:20px}.home-page .home-closing{display:block;padding:38px 0}.home-page .home-closing p{font-size:21px;margin-bottom:20px}.home-page .home-footer .home-wrap{display:block}.home-page .home-footer p+p{margin-top:5px}}
@media(prefers-reduced-motion:reduce){.home-page .home-photo img{transition:none}.home-page .home-photo a:hover img{transform:none}}
'''


def home_image(photo, eager=False):
    source = str(photo['src'])
    if not source.startswith('assets/photos/') or not (DOCS/source).is_file():
        raise ValueError(f'主页照片缺失或路径不正确：{source}')
    load = 'eager' if eager else 'lazy'
    priority = ' fetchpriority="high"' if eager else ''
    return f'<img src="{E(source)}" alt="{E(photo["alt"])}" width="{int(photo["width"])}" height="{int(photo["height"])}" loading="{load}"{priority}>'


def build_home(s, p, report):
    home = p.get('home', {})
    if home.get('template'):
        template = (ROOT / home['template']).resolve()
        if not template.is_relative_to(ROOT.resolve()) or not template.is_file():
            raise ValueError('个人主页模板必须是项目目录内的实际文件')
        if home.get('sections'):
            from build_homepage import build_homepage
            built = build_homepage(template.parent)
            for section in home['sections']:
                if section not in built or section not in {'sports', 'research', 'me', 'places', 'pets'}:
                    raise ValueError('未识别的个人主页栏目')
                destination = DOCS / section / 'index.html'
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(template.parent / section / 'index.html', destination)
        (DOCS / 'index.html').write_text(template.read_text())
        for asset in (template.parent / 'assets').iterdir():
            if asset.is_file() and asset.suffix in {'.css', '.js', '.svg'}:
                shutil.copyfile(asset, DOCS / 'assets' / asset.name)
        return
    photos = home.get('photos', [])
    if len(photos) < 2:
        raise ValueError('个人主页需要已选定的肖像与照片素材')
    portrait = next(photo for photo in photos if photo['key'] == 'portrait')
    gallery = [photo for photo in photos if photo['key'] != 'portrait']
    gallery_html = ''.join(f'<figure class="home-photo"><a href="{E(photo["src"])}" target="_blank" rel="noopener" aria-label="查看完整照片：{E(photo["caption"])}">{home_image(photo)}</a><figcaption><span>{index:02d}</span>{E(photo["caption"])}</figcaption></figure>' for index, photo in enumerate(gallery, 1))
    paragraphs = ''.join(f'<p>{E(paragraph)}</p>' for paragraph in home.get('about_paragraphs', []))
    name = E(p['display_name'])
    github = url(p.get('github_url'))
    repo = url(p.get('repository_url'))
    body = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="潘冠宇的个人主页：生活照片、学习记录与 Python 课程项目。"><meta name="color-scheme" content="light"><title>{name}｜个人主页</title><link rel="stylesheet" href="assets/site.css"><link rel="stylesheet" href="assets/home.css"></head><body class="home-page"><a class="skip" href="#main">跳到主要内容</a><header class="home-topbar"><div class="home-wrap home-nav"><a class="home-brand" href="index.html" aria-label="{name}，个人主页"><span class="home-mark" aria-hidden="true">潘</span><span>{name}</span></a><nav class="home-links" aria-label="主要导航"><a href="#about">关于</a><a href="#moments">照片</a><a href="#project">项目</a><a class="optional" href="{github}" target="_blank" rel="noopener noreferrer">GitHub ↗</a></nav></div></header><main id="main"><div class="home-wrap"><section class="home-intro" aria-labelledby="home-name"><div><p class="home-overline">PAN GUANYU / PERSONAL NOTES</p><h1 class="home-name" id="home-name">{name}</h1><h2 class="home-tagline">{E(home.get('headline', '把日常留在这里。'))}</h2><p class="home-lead">{E(home.get('lead', '照片、学习，以及一些还在继续的事。'))}</p><div class="button-row"><a class="button primary" href="project/index.html">查看课程项目 <span aria-hidden="true">↗</span></a><a class="button" href="#about">往下读 <span aria-hidden="true">↓</span></a></div><p class="home-scroll">LIFE, LEARNING & THE NEXT PAGE</p></div><figure class="home-portrait"><a href="{E(portrait['src'])}" target="_blank" rel="noopener" aria-label="查看完整单人肖像">{home_image(portrait,True)}</a><figcaption><span>PORTRAIT / 01</span><span>镜头前</span></figcaption></figure></section><section class="home-section home-about" id="about" aria-labelledby="about-title"><div class="home-about-title"><p class="home-section-label">01 / ABOUT</p><h2 id="about-title">几句话，<br>介绍我。</h2></div><div class="home-about-copy"><p>{E(p.get('bio',''))}</p>{paragraphs}</div></section><section class="home-section" id="moments" aria-labelledby="moments-title"><div class="home-section-heading"><div><p class="home-section-label">02 / MOMENTS</p><h2 id="moments-title">一些具体的片刻</h2></div><p>照片留下当时的光，<br>也给记忆留一个可以回去的地方。</p></div><div class="home-photo-grid">{gallery_html}</div></section><section class="home-section" id="project" aria-labelledby="project-title"><div class="home-section-heading"><div><p class="home-section-label">03 / A QUESTION, WORKED THROUGH</p><h2 id="project-title">从一个问题开始</h2></div><p>把学习落在一个具体的项目里。<br>方法、结果与不确定性，都留在可以核对的地方。</p></div><article class="home-project-panel"><div><div class="home-project-kicker">PYTHON COURSE PROJECT · WDBC</div><h3>乳腺肿块分类中的<br>特征减量</h3><p>同一份数据、同一套验证条件，比较 30、10、5 个特征下的分类表现。把结果、误判与不确定性一并展示。</p><div class="button-row"><a class="button" href="project/index.html">进入项目展示 <span aria-hidden="true">↗</span></a><a class="home-code-link" href="{repo}" target="_blank" rel="noopener noreferrer">查看代码</a></div></div><div class="home-feature-comparison" aria-label="比较30、10、5个特征的模型"><div class="home-feature-caption">MODEL INPUTS / 特征数量</div><div class="home-feature-line"><strong>30</strong><i style="--bar:120px" aria-hidden="true"></i><small>完整特征</small></div><div class="home-feature-line"><strong>10</strong><i style="--bar:40px" aria-hidden="true"></i><small>减量方案</small></div><div class="home-feature-line"><strong>5</strong><i style="--bar:20px" aria-hidden="true"></i><small>减量方案</small></div><div class="home-project-note">{s['source']['rows']} 条公开记录 · {len(s['models'])} 个预设模型<br>变量更少之后，表现如何变化？</div></div></article></section><div class="home-closing"><p>还没写完的，留给下一页。</p><a href="{github}" target="_blank" rel="noopener noreferrer">在 GitHub 查看更多 ↗</a></div></div></main><footer class="home-footer"><div class="home-wrap"><p>© 2026 {name}</p><p>生活片刻 · 学习记录</p></div></footer></body></html>'''
    (DOCS/'index.html').write_text(body)
    (DOCS/'assets/home.css').write_text(HOME_CSS)


def compare_errors(summary):
    """Aggregate paired test errors without publishing sample identifiers."""
    with (OUT/'predictions/test_predictions.csv').open(encoding='utf-8-sig', newline='') as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != summary['split']['test']['n']:
        raise ValueError('预测明细与汇总中的测试集样本数不一致')
    keys = [row['row_index'] for row in rows]
    if len(keys) != len(set(keys)):
        raise ValueError('测试预测明细中存在重复行标识')
    errors = {'LR30': set(), 'LR5': set()}
    counts = {name: dict(tn=0, fp=0, fn=0, tp=0) for name in errors}
    disagreement = 0
    for row in rows:
        truth = int(row['true_label'])
        predictions = {name: int(row[name+'_prediction']) for name in errors}
        if truth not in (0, 1) or any(value not in (0, 1) for value in predictions.values()):
            raise ValueError('预测明细应仅含 0/1 标签')
        disagreement += predictions['LR30'] != predictions['LR5']
        for name, prediction in predictions.items():
            counts[name][{(0, 0): 'tn', (0, 1): 'fp', (1, 0): 'fn', (1, 1): 'tp'}[(truth, prediction)]] += 1
            if prediction != truth:
                errors[name].add(row['row_index'])
    for name, values in counts.items():
        if any(value != summary['models'][name]['test'][metric] for metric, value in values.items()):
            raise ValueError(f'{name} 预测明细与模型汇总的混淆矩阵不一致')
    overlap = len(errors['LR30'] & errors['LR5'])
    return {'n': len(rows), 'disagreement': disagreement, 'both_wrong': overlap,
            'both_correct': len(rows) - len(errors['LR30'] | errors['LR5']),
            'lr30_only_wrong': len(errors['LR30'] - errors['LR5']),
            'lr5_only_wrong': len(errors['LR5'] - errors['LR30']), 'counts': counts}


def build_project(s, p, report, tables, source_archive=None):
    """Render a complete static fallback. The model selector only updates its own panel."""
    from string import Template
    template_dir = ROOT/'scripts/project'
    models, split = s['models'], s['split']
    default = s['default_model']
    dev, test = split['development'], split['test']
    current = models[default]
    t,c = current['test'],current['cv']
    analysis = s['paired_analysis']
    cases = analysis['cases']
    paired = compare_errors(s)
    if len(cases) != paired['disagreement']:
        raise ValueError('逐条对照与测试预测不符')
    rep = s['sensitivity_analysis']
    r5 = rep['models']['LR5']
    counts = analysis['classification']
    figures = s['figures']
    names = dict(radius='半径', texture='纹理', perimeter='周长', area='面积',
                 smoothness='平滑度', compactness='紧致度', concavity='凹度',
                 concave_points='凹点数', symmetry='对称性', fractal_dimension='分形维数')
    def feature_label(f):
        prefix, base=f.split('_',1)
        return names[base]+' · '+{'mean':'均值','se':'标准误','worst':'高值'}[prefix]
    labels = {f:feature_label(f) for f in models['LR30']['features']}
    def table(headers, rows):
        head = ''.join(f'<th scope="col">{E(name)}</th>' for name in headers)
        body = ''.join('<tr><th scope="row">'+E(row[0])+'</th>'+''.join('<td>'+E(v)+'</td>' for v in row[1:])+'</tr>' for row in rows)
        return f'<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'
    def pic(key,caption,wide=False):
        return figure(figures[key+'_png'],caption,caption,wide)
    def legend_button(k):
        active = str(default == 'LR'+str(k)).lower()
        return f'<button type="button" data-model="LR{k}" aria-pressed="{active}" aria-controls="experiment-results">{k} 特征</button>'
    def metric(title,key,value,detail,detail_id):
        return f'<div><span>{title}</span><strong id="metric-{key}">{value}</strong><small id="{detail_id}">{detail}</small></div>'
    cards = ''.join([
        metric("测试 ROC-AUC","auc",number(t['auc'],4),f"95% CI [{t['auc_ci_low']:.4f}, {t['auc_ci_high']:.4f}]","metric-auc-ci"),
        metric("灵敏度","sensitivity",f"{t['sensitivity']:.1%}",f"识别恶性 {t['tp']} / {test['malignant']}","sensitivity-n"),
        metric("特异度","specificity",f"{t['specificity']:.1%}",f"识别良性 {t['tn']} / {test['benign']}","specificity-n"),
        metric("漏判 / 误报","errors",f"{t['fn']} / {t['fp']}","FN / FP","error-n")])
    def cell(key,name):
        cls = 'error' if key in ('fn','fp') else 'correct'
        return f'<td class="{cls}"><strong id="cm-{key}">{t[key]}</strong><span>{name}</span></td>'
    matrix = ('<tr><th scope="row">良性</th>'+cell('tn','正确排除')+cell('fp','误报')+'</tr>'
              '<tr><th scope="row">恶性</th>'+cell('fn','漏判')+cell('tp','正确识别')+'</tr>')
    paired_plot, case_rows = [], []
    for item in sorted(cases,key=lambda x:(-x['truth'],x['record'])):
        a,b = item['LR30'],item['LR5']
        true = '恶性' if item['truth'] else '良性'
        wrong = 'LR30' if int(a >= s['methods']['threshold']) != item['truth'] else 'LR5'
        desc = f"第 {item['record']} 行，真实{true}，LR30 为 {a:.3f}，LR5 为 {b:.3f}"
        paired_plot.append(f'<span class="case-id"><b>{item["record"]}</b>{true}</span>'
             f'<div class="track" role="img" title="{desc}" aria-label="{desc}">'
             f'<i class="segment" style="left:{100*min(a,b):.4f}%;width:{100*abs(b-a):.4f}%"></i>'
             f'<i class="dot" style="left:{100*a:.4f}%"></i><i class="dot round" style="left:{100*b:.4f}%"></i></div>')
        case_rows.append([item['record'],true,number(a),number(b),wrong])
    model_rows, detail = [], []
    for k in ['DUMMY','LR30','LR10','LR5','RF30']:
        x,y=models[k]['cv'],models[k]['test']
        vals = [models[k]['k'],f"{x['mean_auc']:.4f} ± {x['sd_auc']:.4f}",number(y['auc'],4),
                f"{y['sensitivity']:.1%}",f"{y['specificity']:.1%}",number(y['precision']),
                number(y['f1']),number(y['accuracy']),f"{y['fn']} / {y['fp']}"]
        model_rows.append(f'<tr data-model-row="{k}"><th scope="row">{k}</th>'+''.join(f'<td>{v}</td>' for v in vals)+'</tr>')
        detail.append([k]+[number(v,4) for v in x['fold_auc']]+[
            '–'.join(f'{v:.1%}' for v in counts[k][m+'_ci']) for m in ['sensitivity','specificity']])
    ranks = {q['feature']:q['rank'] for q in s['statistics']['development_f_scores']}
    stats=[]
    for v in s['statistics']['features']:
        f=v['feature']
        def distribution(key):
            x=v[key]
            n=4 if f=='mean_smoothness' else 2
            return f'{x["median"]:.{n}f} [{x["q1"]:.{n}f}, {x["q3"]:.{n}f}]'
        stats.append([labels[f],distribution('benign'),distribution('malignant'),
                     '<0.001' if v['p_holm']<.001 else number(v['p_holm']),
                     number(v['rank_biserial'])+' '+interval(v['rank_biserial_ci_low'],v['rank_biserial_ci_high']),ranks[f]])
    def link(filename,title):
        return f'<a href="downloads/{E(filename)}" download><span>{E(title)}</span><small>{filename.split(".")[-1].upper()} ↓</small></a>'
    files=[]
    if report: files.append(link('report.pdf','公开报告'))
    if source_archive: files.append(link('overleaf_source.zip','LaTeX 源码'))
    files.append(f'<a href="{url(p["repository_url"])}"><span>代码和复现说明</span><small>GitHub ↗</small></a>')
    data_links = {'model_test_metrics':'测试集指标','group_comparisons':'开发集统计比较','development_f_scores':'单变量筛选名次',
        'auc_comparisons':'配对 AUC 差值','discordant_cases':'预测不同的记录','repeated_cv_rounds':'逐轮验证结果',
        'repeated_selection':'重复验证入选次数','cv_fold_metrics':'原始五折结果','classification_intervals':'分类指标区间'}
    files.extend(link(k+'.csv',title) for k,title in data_links.items())
    files.append(link('summary.json','完整汇总数据'))
    miss_rows=''.join(f'<div class="miss-row"><span>{k}</span><i style="width:{v["fn"]["median"]/20*100:.2f}%"></i><b>{v["fn"]["median"]:g}</b></div>' for k,v in rep['models'].items())
    comparisons=''.join(f'<div><b>{E(q["contrast"])}</b><span>{q["estimate"]:+.4f}　95% CI [{q["ci_low"]:.4f}, {q["ci_high"]:.4f}]</span></div>' for q in s['comparisons'])
    facts=''.join(f'<div><b>{v}</b><span>{name}</span></div>' for v,name in [
        (s['source']['rows'],'原始记录'),(dev['n'],'开发集记录'),(test['n'],'测试集记录'),(test['malignant'],'测试集恶性记录')])
    context=dict(test_n=test['n'],errors=paired['lr30_only_wrong']+paired['both_wrong'],
        report_button='<a class="button primary" href="downloads/report.pdf" download>下载报告 <span aria-hidden="true">↓</span></a>' if report else '',
        author=E(p['display_name']),diff_n=paired['disagreement'],paired='<div class="pairs">'+''.join(paired_plot)+'</div>',
        facts=facts,default=default,buttons=''.join(legend_button(k) for k in (5,10,30)),
        status=f"{default}　开发集五折 AUC {c['mean_auc']:.4f} ± {c['sd_auc']:.4f}",cards=cards,matrix=matrix,
        reading=f"在 {test['n']} 条记录中判对 {t['tp']+t['tn']} 条，准确率为 {t['accuracy']:.1%}。",
        feature_tokens=''.join(f'<span class="feature-token" title="{E(f)}">{labels[f]}</span>' for f in current['features']),
        pairs=f"{counts['LR30']['pairs']:,}",inv30=counts['LR30']['inversions'],inv5=counts['LR5']['inversions'],
        model_rows=''.join(model_rows),detailed='<div class="table-scroll" tabindex="0">'+table(['模型','第 1 折','第 2 折','第 3 折','第 4 折','第 5 折','测试灵敏度 95% CI','测试特异度 95% CI'],detail)+'</div>',
        performance=pic('performance','四种有特征输入的模型。左图为五折观测、均值和标准差，右图为测试 AUC 与区间。'),
        roc=pic('roc','ROC 全图与低假阳性率区域。点击图形可查看大图。'),
        contrast=pic('bootstrap','LR5、LR10 相对 LR30 的测试 AUC 差值及配对 95% 区间。'),
        comparisons=comparisons,boot=f"{s['methods']['bootstrap_repeats']:,}",both=paired['both_correct'],overlap=paired['both_wrong'],
        case_table=table(['行号','真实标签','LR30 分数','LR5 分数','判错模型'],case_rows),only30=paired['lr30_only_wrong'],only5=paired['lr5_only_wrong'],
        rounds=rep['rounds'],repeat_figure=pic('repeated','每轮的平均 AUC 差与漏判数。左图零线表示与 LR30 分数相同。'),
        miss_rows=miss_rows,dev_m=dev['malignant'],below=r5['below_full'],
        common_range=f"{r5['both_wrong']['min']:g} 至 {r5['both_wrong']['max']:g}",
        stats_table=table(['特征','良性中位数 [Q1, Q3]','恶性中位数 [Q1, Q3]','Holm P','秩二列相关 [95% CI]','F 值名次'],stats),
        dev_b=dev['benign'],distribution=pic('descriptives','开发集的半径、纹理和平滑度。点为原始观测，箱体为四分位距。'),
        retained=pic('retained','五项保留特征的相关性与重复验证入选次数。左右编号一一对应。'),
        rho=number(next(x['rho'] for x in analysis['selected_correlations'] if {x['first'],x['second']}=={'worst_radius','worst_perimeter'})),
        fits=rep['rounds']*rep['folds'],correlation=pic('correlation','开发集 30 项特征的 Spearman 相关矩阵。'),
        selection=pic('selection','主分析中，LR5、LR10 在原五折训练中的筛选频次。'),
        coefficients=pic('coefficients','完整开发集上各逻辑回归的标准化系数。',True),total=s['source']['rows'],files=''.join(files))
    content=Template((template_dir/'page.html').read_text(encoding='utf-8')).substitute(context)
    page=shell('特征减量｜WDBC 课程项目',content,p,True).replace('../assets/site.css','assets/project.css')
    page=page.replace('</head>', '<link rel="icon" href="data:,"><noscript><style>.switch{display:none}</style></noscript></head>')
    (PROJECT/'index.html').write_text(page,encoding='utf-8')
    payload={**s, 'feature_labels':labels}
    (ASSETS/'results.js').write_text('window.PROJECT_RESULTS = '+json.dumps(payload,ensure_ascii=False,allow_nan=False).replace('</','<\\/')+';\n')
    for name in ('project.css','project.js'):
        shutil.copy2(template_dir/name,ASSETS/name)


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-only',action='store_true',help='只生成课程项目页与下载文件')
    args=parser.parse_args()
    if not (OUT/'summary.json').exists():
        raise SystemExit('真实分析结果 outputs/summary.json 尚未生成；未填入任何示例数据。')
    s=json.loads((OUT/'summary.json').read_text())
    for key in ['DUMMY','LR30','LR10','LR5','RF30']:
        if key not in s['models']:
            raise ValueError(f'分析结果缺少预设模型 {key}')
    if args.project_only:
        for d in [ASSETS,DOWNLOADS]: d.mkdir(parents=True,exist_ok=True)
        p=load_profile()
        build_project(s,p,*download_files(p))
        print('Built docs/project only')
        return
    for d in [DOCS/'assets',ASSETS,DOWNLOADS]:d.mkdir(parents=True,exist_ok=True)
    (DOCS/'assets/site.css').write_text(CSS)
    (DOCS/'.nojekyll').write_text('')
    p=load_profile()
    report,tables,source_archive=download_files(p)
    if p.get('homepage_status') != 'deferred_by_user':
        build_home(s,p,report)
    else:
        build_project_entry()
    build_project(s,p,report,tables,source_archive)
    status={'analysis_loaded':True,'report_available':bool(report),'public_report_source_available':bool(source_archive),'repository_link_available':bool(p.get('repository_url')),'display_name':p['display_name'],'homepage_status':p.get('homepage_status'),'personal_homepage_built':p.get('homepage_status') != 'deferred_by_user','entrypoint_kind':'project_redirect' if p.get('homepage_status') == 'deferred_by_user' else 'personal_homepage','outputs':['docs/project/index.html','docs/index.html'],'tables_copied':len(tables)}
    (DOCS/'build_status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2))
    print(json.dumps(status,ensure_ascii=False))


if __name__=='__main__':main()
