# 虹桥国际科技周黑客松 · AIGC 赛事官网

纯静态网站，双击 `index.html` 就能看，整个文件夹传到任意静态服务器即可上线。图片和字体都在本地，不请求外部域名。

## 页面

| 文件 | 内容 |
| --- | --- |
| `index.html` | 首页：赛事背景、赛题、荣誉设置、作品要求、征集时间、福利、作品回顾、组织架构、联系方式 |
| `entries.html` | 参赛作品：长片组、短片组、AI剧集组，可按赛道筛选和搜索 |
| `awards.html` | 获奖作品 |
| `work.html?id=01` | 作品详情 |
| `register.html` | 报名表单，提交后进飞书「选手报名」表（需要收件服务） |
| `contribute.html` | 素材征集：选手投一张家乡美食 / 城市风光图（需要收图服务）。网站只收图，不审核 |

## 上线前要换掉的内容

目前只有主办方“虹桥国际科技周 × 去探索”和三条赛道是确定的，**其余全部是模拟内容**。

| 内容 | 在哪里改 |
| --- | --- |
| 作品和获奖名单 | `js/data.js`，字段名不变即可；封面改 `cover` 的路径 |
| 日期、奖项、作品要求、福利、各类合作单位 | 直接改 `index.html` |
| 报名入口和表单接收地址 | `js/config.js` 的 `registerUrl`、`submitApi`。`submitApi` 写 `"auto"`（默认）就发给收件服务；留空时表单只校验，**不会发送** |
| 联系邮箱、两个二维码 | 邮箱在 `js/config.js`，二维码在 `index.html` 的“联系方式” |
| 英文文案 | `js/en.js`，键就是页面上的中文原文，改了中文要同步改键。图片要在英文版换一张时，给 `<img>` 加 `data-en-src`（去探索的英文品牌是 ExplorNeo） |

## 图片

主视觉、中段横幅和三条赛道的配图由 Gemini 生成，原图在 `../hongqiao-demo/source/`。换图时保持文件名不变，再运行 `python tools/build_photos.py`（需要 Pillow、numpy），会自动压缩并把纸色校到页面底色。

作品封面、灯笼、奖项标是线条 SVG，作品封面只是占位。

## 首页轮播与素材征集

- 首页顶部是一张张慢慢淡入淡出的图（每张约 5 秒，点一下换下一张），图下方是中英文名。图和名字在 `js/slides.js`，图片在 `assets/hero/`。加图：把原图放进文件夹、在 `tools/build_hero.py` 的 `SLIDES` 里加一行，运行 `python tools/build_hero.py`（需要 Pillow）。
- 选手投稿的图走 `contribute.html` → 收图服务按提交先后存下来 → `python tools/feishu_inbox.py` 把它们转进飞书多维表格「虹桥黑客松 · 选手投稿图片」（图片、中英文名、邮箱、提交时间、类别、地区、署名都在表里，“入选”框留给主办方勾）。网站本身不审核（没有选手 / 主办方账号之分），挑选在飞书里做；入选的图按上一条的办法加进 `js/slides.js` 就上轮播。收图服务的部署和口令见 `server/README.md`；`js/config.js` 的 `api` 写 `"auto"`（默认）就是网站所在地址下的 `./api`。

## 背景简笔画

参赛作品、获奖作品两页背景里的山水、高铁、村口、饭桌，滑到哪里就一笔一笔画到哪里。

- 原图由 Gemini 生成，在 `../hongqiao-film/lineart/gen/`，共 39 幅。换图时保持文件名不变（白底线稿），再运行 `python tools/build_lineart.py ../hongqiao-film/lineart/gen`（需要 Pillow、numpy、scipy、scikit-image），会去掉白底并转成笔画，写进 `js/lineart.js`。地平线、裁切和画淡的区域在 `tools/lineart.json`。一次画四幅的“四宫格”图，先用 `python tools/slice_quad.py <四宫格图> <输出文件夹> <左上名> <右上名> <左下名> <右下名>` 切开并登记。
- 线条颜色、粗细和卡片间距在 `css/scenery.css`。
- 每一幕画多久（`DRAW`，秒）、电脑上景物多大（`SIZE`）、放哪些景物，在 `js/scenery.js`。

## 改样式和字体

- 样式：改 `tools/tailwind/input.css`，或直接在 HTML 里写 Tailwind 类名，然后在本目录运行：
  `npx tailwindcss@3.4.17 -c tools/tailwind/tailwind.config.js -i tools/tailwind/input.css -o css/site.css --minify`
- 字体：文案定稿后运行 `python tools/build_fonts.py`（需要 fonttools、brotli）。不运行也能正常显示，只是出现新字时会多下载约 1.2 MB。

字体为思源宋体、思源黑体和 Alata，均按 SIL Open Font License 1.1 授权，可商用，见 `assets/fonts/LICENSE.txt`。

## 不再使用的旧文件

第一版留下的，页面没有引用，可以删：`assets/arch/`、`css/style.css`、`css/fonts-rest.css`、`js/main.js`、`tools/build_arch.py`、`tools/build_festive.py`。

`assets/kv/` 的 `palace.svg`、`goats.svg`、`band.svg` 和 `assets/tracks/*.svg` 是生成图的线稿参考，上线也不需要。
