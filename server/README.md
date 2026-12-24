# 收件服务（选手投稿图片、参赛报名 → 飞书多维表格）

网站本身是纯静态的；只有「接收投稿图片」需要这个小服务。**网站只收图，不审核**：网站里没有区分选手和主办方的账号，所以挑选放在飞书表格里做。不装它，网站其余部分照常用，投稿页会提示「收图服务还没有开通」。

## 它做什么

| 谁 | 页面 / 工具 | 接口（都在 `<网站地址>/api/` 下） |
|---|---|---|
| 选手 | `contribute.html`：选图、选类别和地区、填中英文名、邮箱、署名、两条声明 | `POST submit`（图在浏览器里先缩到 1600 像素、重新编码，去掉照片里的位置等信息） |
| 选手 | `register.html`：组别、赛道、作品名称、链接、简介、AI 工具、作者、邮箱、原创声明 | `POST register`（JSON） |
| 转飞书的脚本 | `tools/feishu_inbox.py` | `GET admin/list?unsent=1`、`GET admin/img/<id>`、`POST admin/sent`、`POST admin/delete`；报名是 `GET admin/reg/list?unsent=1`、`POST admin/reg/sent`、`POST admin/reg/delete`（都要口令） |

没有任何公开的读取接口：投稿的图、邮箱都只有拿口令的人看得到。

类别（地域美食 / 城市地标 / 春节年味 / 回家路上 / 其他）和地区（34 个省级行政区 + 海外）写在 `hongqiao-api.mjs` 顶部的 `CATS`、`REGIONS`，要和 `contribute.html` 的选项、飞书表里的选项保持一致；改一处，三处一起改。

## 转进飞书

飞书里有一张多维表格「虹桥黑客松 · 选手投稿图片」，字段：序号（自动，按转入先后）、图片、中文名、英文名、邮箱、提交时间、类别、地区、署名、同意署名展示、入选（主办方勾）、奖励已发（主办方勾）、备注、投稿编号、入表时间，另有一张同名表单。

同一个多维表格里还有「选手报名」表：序号（自动）、作品名称、组别、赛道、作品链接、作品简介、AI 工具、作者或团队、邮箱、提交时间、资格审查通过、入围（主办方勾）、备注、报名编号、入表时间。组别和赛道的名称写在 `hongqiao-api.mjs` 的 `GROUPS`、`TRACKS`，要和表里的选项一致。

    set HQ_ADMIN_TOKEN=<取件口令>
    python tools/feishu_inbox.py

脚本按提交先后，把还没转过的投稿一条条写进飞书（含图片），写完回报服务器标记已转；可以反复运行，中途断了再跑会接着传。需要本机装好 `lark-cli` 并登录。

## 运行

只用 Node 自带模块（Node 18 以上），不用 `npm install`。

    node server/hongqiao-api.mjs

环境变量：`PORT`（默认 4180）、`DATA`（数据目录，默认 `server/data`）、`BASE`（网站所在的路径前缀，默认 `/hongqiao`，网站放在根目录就设成空）、`STATIC`（只在本机调试时用：同时托管网站文件，这样不用 nginx 也能整套跑起来）。

本机整套试一遍：

    PORT=4181 DATA=/tmp/hq-data STATIC=. node server/hongqiao-api.mjs
    # 打开 http://127.0.0.1:4181/hongqiao/contribute.html ；取件口令在 /tmp/hq-data/admin-token.txt

## 数据与口令

- `data/items.json`：每条投稿一项（中英文名、邮箱、类别、地区、署名、提交时间、是否已转飞书）。
- `data/regs.json`：每条报名一项（含邮箱，权限 600）。
- `data/img/`：图片文件，名字是随机 id。
- `data/admin-token.txt`：取件口令，第一次启动时自动生成，权限 600。要换口令就直接改这个文件，重启服务。
- 邮箱属于个人信息：只在飞书表里给主办方看，不要外传；选手要求删除时，调 `POST admin/delete`（`{"ids":["<投稿编号>"]}`，请求头 `X-Admin-Token`）删服务器上的图和记录，再到飞书表里删那一行。

## 防护

单个 IP 每小时最多投 8 张、报名 20 次；内容完全相同的报名只留一条；还没转进飞书的投稿满 600 条暂停收件；单张图 4 MB、整个请求 6 MB；只认 JPG / PNG / WebP（按文件头判断，不看扩展名）；类别、地区、邮箱格式在服务端再校验一遍；表单里有一个隐藏的陷阱字段，机器人填了就丢弃；口令错 10 次锁 10 分钟。

## 放到服务器上（nginx 反向代理）

nginx 里给 `/hongqiao/api/` 单独开一个 location，其余路径仍然是静态文件：

    location ^~ /hongqiao/api/ {
        client_max_body_size 7m;
        proxy_pass http://127.0.0.1:4180;     # 不带路径，原样转发 /hongqiao/api/...
        proxy_set_header Host $host;
        proxy_read_timeout 30s;
    }

服务用 launchd（Mac）、systemd（Linux）或 pm2 常驻。数据目录放在发布目录之外，换版本不会丢投稿。
