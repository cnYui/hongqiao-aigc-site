// 模拟数据。接真实数据时，保持字段名不变即可；cover 可以换成任意图片路径。
// group：long 长片组 / short 短片组 / series AI剧集组；track：1 中餐 / 2 春节 / 3 回家
window.WORKS = [
  { id: "01", title: "一碗人间", group: "short", track: 1, cover: "assets/works/01-bowl.svg", length: "04:32", author: "青瓷影像", tags: ["市井", "情感"], views: 11240, likes: 862, date: "2027-02-18",
    intro: "清晨五点，巷口的第一碗面端上桌。镜头跟着热气往上走，走进食客各自的一天，再回到同一只碗里。" },
  { id: "02", title: "火候", group: "short", track: 1, cover: "assets/works/02-wok.svg", length: "03:18", author: "半山工作室", tags: ["美食", "实验"], views: 5413, likes: 376, date: "2027-03-02",
    intro: "一口锅，七种火。用火焰的形状讲中餐里最难写进菜谱的那个词。" },
  { id: "03", title: "面有万象", group: "long", track: 1, cover: "assets/works/03-noodle.svg", length: "28:40", author: "麦浪小组", tags: ["人文", "纪实"], views: 8421, likes: 640, date: "2027-02-25",
    intro: "从一粒麦子到一百种面。影片沿黄河而行，用生成影像补上那些没有被拍下来的手艺。" },
  { id: "04", title: "灯市", group: "long", track: 2, cover: "assets/works/04-lantern.svg", length: "24:16", author: "夜行灯社", tags: ["非遗", "奇幻"], views: 15830, likes: 1204, date: "2027-02-20",
    intro: "元宵夜，灯市里的灯一盏盏醒来，去找当年扎它们的人。" },
  { id: "05", title: "守岁", group: "short", track: 2, cover: "assets/works/05-window.svg", length: "05:46", author: "窗棂计划", tags: ["家庭", "水墨"], views: 7318, likes: 531, date: "2027-02-11",
    intro: "一扇圆窗，一支蜡烛，一家人。窗外的梅花从落雪开到天亮。" },
  { id: "06", title: "烟火计算", group: "short", track: 2, cover: "assets/works/06-firework.svg", length: "02:57", author: "零点零一秒", tags: ["科幻", "节庆"], views: 6092, likes: 418, date: "2027-03-08",
    intro: "当烟花由算法点燃，它会记得哪一年的天空？" },
  { id: "07", title: "纸上生肖", group: "series", track: 2, cover: "assets/works/07-papercut.svg", length: "6 集", author: "红纸屋", tags: ["剪纸", "动画"], views: 9377, likes: 705, date: "2027-02-06",
    intro: "羊年到来之前，剪纸匣子里的十二生肖要选出今年的守门人。" },
  { id: "08", title: "归途一千四百公里", group: "long", track: 3, cover: "assets/works/08-railway.svg", length: "31:52", author: "北站以北", tags: ["公路", "情感"], views: 18650, likes: 1533, date: "2027-02-14",
    intro: "没有抢到票的父亲决定沿着铁路走回家。一千四百公里，他一路收到陌生人递来的年味。" },
  { id: "09", title: "虹桥夜班车", group: "short", track: 3, cover: "assets/works/09-nighttrain.svg", length: "06:21", author: "末班车影组", tags: ["城市", "夜景"], views: 10126, likes: 794, date: "2027-03-11",
    intro: "最后一班列车驶离虹桥，车窗里的人都在和同一座城市道别。" },
  { id: "10", title: "山那边的炊烟", group: "series", track: 3, cover: "assets/works/10-smoke.svg", length: "5 集", author: "南坡工作室", tags: ["乡村", "治愈"], views: 6780, likes: 566, date: "2027-03-05",
    intro: "村里只剩一根烟囱还在冒烟。每一集，都有一个人循着它回来。" },
  { id: "11", title: "门环", group: "long", track: 3, cover: "assets/works/11-knocker.svg", length: "22:08", author: "朱门影像", tags: ["家族", "悬疑"], views: 4967, likes: 329, date: "2027-03-13",
    intro: "老宅要拆了，门环却在每个深夜响三声。" },
  { id: "12", title: "蒸笼宇宙", group: "series", track: 1, cover: "assets/works/12-steamer.svg", length: "8 集", author: "小笼星人", tags: ["科幻", "喜剧"], views: 13204, likes: 1088, date: "2027-02-28",
    intro: "掀开笼盖是一片星系，每一只包子都是一颗有人居住的行星。" },
];

// 获奖名单：work 对应上面的 id，顺序就是页面上的顺序
window.AWARDS = [
  { group: "long", name: "最佳 AIGC 长片", desc: "表彰叙事、视听语言与 AI 技术融合最完整的年度作品。", work: "08" },
  { group: "long", name: "最佳视效", desc: "表彰画面质感统一、风格鲜明的视觉呈现。", work: "04" },
  { group: "long", name: "最佳技术突破", desc: "表彰在生成方法与制作流程上的新尝试。", work: "03" },
  { group: "short", name: "最佳 AIGC 短片", desc: "表彰在有限时长里把故事讲得最动人的作品。", work: "01" },
  { group: "short", name: "最佳美术设计", desc: "表彰对传统美学的当代转译。", work: "05" },
  { group: "short", name: "最佳声音设计", desc: "表彰声音与画面彼此成就的作品。", work: "09" },
  { group: "series", name: "最佳 AI 剧集", desc: "表彰世界观完整、集集有看点的系列作品。", work: "12" },
  { group: "series", name: "最佳角色塑造", desc: "表彰跨集保持一致、令人记住的角色。", work: "07" },
  { group: "series", name: "最佳叙事创新", desc: "表彰在分集结构上的新写法。", work: "10" },
];

window.GROUPS = { long: "长片组", short: "短片组", series: "AI剧集组" };
window.TRACKS = { 1: "中餐", 2: "春节", 3: "回家" };
