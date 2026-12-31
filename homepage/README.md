# 潘冠宇 · Gavin Pan

[24 号的湖畔列车](https://aapan818-web.github.io/wdbc-feature-reduction/)从车窗望向湖心塔。点「开启旅程」可以在湖畔地图上选择地点。向下滚动可以看球场照片、英文介绍和旅行摄影。

第一次坐上列车时，窗外是白天。点月亮看夜景，点太阳回到白天。列车、湖畔球场、旅途摄影、地图、五个栏目和投篮挑战共享所选时段。浏览器允许本地存储时，换站或再次到访会延续上次的选择。

沿着这片湖往下走，可以在[湖畔球场](https://aapan818-web.github.io/wdbc-feature-reduction/#player)翻球场照片，在[远山小径](https://aapan818-web.github.io/wdbc-feature-reduction/#journal)看两组旅行实拍。白天是山谷、湖面和热气球，夜景是雪山、云雾和日落。两组照片按位置对应。

| 栏目 | 地标 | 从站点根目录进入 |
| --- | --- | --- |
| 运动 | 湖畔球场 | [比赛记录与相册](https://aapan818-web.github.io/wdbc-feature-reduction/sports/) |
| 科研 | 研究楼 | [全球卫生、现场调查和课程项目](https://aapan818-web.github.io/wdbc-feature-reduction/research/) |
| 日常 | 湖心塔 | [性格、爱好与生活片段](https://aapan818-web.github.io/wdbc-feature-reduction/me/) |
| 旅行 | 远山小径 | [山野、水边、城市与校园](https://aapan818-web.github.io/wdbc-feature-reduction/places/) |
| 宠物 | 宠物小屋 | [柠檬和路上遇见的小动物](https://aapan818-web.github.io/wdbc-feature-reduction/pets/) |

[WDBC 课程项目](https://aapan818-web.github.io/wdbc-feature-reduction/project/)保留独立入口。各栏目使用相对路径，地图的位置以 `#map` 或 `#map-places` 等链接表示。方向键切换地点，回车进入，Esc 返回。动画可以暂停，系统开启「减少动态效果」时保留手动选图。关闭 JavaScript 后仍可通过列车下方的五个链接进入各栏目。

## 维护个人页面

从仓库根目录运行以下命令即可只生成个人页和配套样式、脚本。无需运行分析或重建课程报告。

```sh
PYTHONPATH=scripts python3 -B -c 'import build_site as site; site.build_home({}, site.load_profile(), None)'
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

然后在浏览器打开 [本机预览](http://127.0.0.1:8000/)。完整构建流程仍由 `scripts/build_site.py` 管理。直接编辑生成的 HTML 会在下一次构建时被覆盖。

| 文件 | 用途 |
| --- | --- |
| `scripts/world.py` | 顶部问候、列车封面、站点名称、球场、地图、投篮与名片 |
| `scripts/build_homepage.py` | 页面组合、照片顺序与静态资源版本 |
| `scripts/chapters.py` | 五站的主题、文字、照片、研究项目入口与相邻站点 |
| `homepage/assets/chapters.css` 和 `homepage/assets/chapters.js` | 各站的排版、轻动效、相册选景与数据预览 |
| `homepage/assets/daylight.css` 和 `homepage/assets/daylight.js` | 全站昼夜选择、图片加载和转场 |
| `homepage/assets/sunrise.css` 和 `docs/assets/sunrise/` | 白天的首页配色、四幅列车构图、湖畔球场和投篮场景 |
| `docs/assets/stops/` | 五站昼夜插画、缩略图和三种画幅的夜景地图 |
| `homepage/content.json` 和 `homepage/icons.json` | 照片目录与图标 |
| `homepage/assets/nightline.css` 和 `homepage/assets/stations.css` | 封面、地图、湖畔球场、远山与页脚 |
| `homepage/assets/world.js` 和 `homepage/assets/crossing.js` | 地标、步行、缩放、列车与入场转场 |
| `homepage/assets/atmosphere.js` 和 `homepage/assets/journal.js` | 动效开关、照片选择、相册和看图 |
| `homepage/assets/court.js` | 五球挑战 |
| `docs/assets/nightline/` 和 `docs/assets/gameday/` | 原创场景插画、动画素材、字体及许可证 |
| `docs/assets/gallery/` 和 `docs/assets/social/` | 已选的 102 张网页照片与抖音名片 |

科研页的特征数切换使用 `docs/project/assets/results.js` 的现成结果，不会启动模型训练。

列车图按屏幕宽高比切换四套构图。调整构图时，同时核对 `scripts/world.py`、`scripts/build_homepage.py` 中的画幅选择和 `homepage/assets/crossing.js` 中的轨道、遮挡范围与塔的位置。脚本会在切换前载入画面，并在浏览器允许时使用 `gavin-lake-light` 记住时段。浏览器或页面设置为减少动效时，可直接切换和进出地图。

自查时请在宽屏和竖屏查看两处滚动交界，试切换昼夜、球场和旅行照片，点五个站点并用浏览器返回。由科研页进入课程项目，切换特征数量并检查报告下载链接。

场景为 AI 辅助制作的原创插画，人物与旅行摄影来自作者的真实照片。字体与图标的许可文件随网站保留。
