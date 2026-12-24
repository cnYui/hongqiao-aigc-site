"""首页轮播图：把原图缩成网页图，并写出 js/slides.js（每张图的中文名、英文名）。
    python tools/build_hero.py [原图文件夹]        原图默认 ../../hongqiao-film/raw/
想加图：把图放进原图文件夹、在下面的 SLIDES 里加一行 (文件名不带后缀, 中文名, 英文名)，再运行一次。
也可以不跑脚本：把 1600×900 左右的 webp 放进 assets/hero/，在 js/slides.js 里照样式加一行。
选手投稿、审核通过的图不用在这里登记，它们由收图服务直接插进轮播（见 server/README.md）。"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "hongqiao-film" / "raw"
OUT = ROOT / "assets" / "hero"

# 顺序就是轮播顺序：先是一路吃过去的地域美食和城市，最后以「回家」收尾，再绕回开头
SLIDES = [
    ("y-tulou", "福建土楼", "Fujian Tulou"),
    ("02-naan", "新疆烤馕", "Xinjiang Baked Naan"),
    ("03-drum", "红鼓鼓钉", "Red Festival Drum"),
    ("y-shanxi", "山西莜面栲栳栳", "Shanxi Oat Noodle Rolls"),
    ("06-dragon", "舞龙", "Dragon Dance"),
    ("08-steamer", "虾饺烧卖", "Har Gow & Siu Mai"),
    ("y-duck", "北京烤鸭", "Peking Roast Duck"),
    ("09-lantern", "红灯笼", "Red Lanterns"),
    ("y-yunnan", "云南过桥米线", "Yunnan Crossing-the-Bridge Noodles"),
    ("y-bund", "上海外滩", "The Bund, Shanghai"),
    ("11-dumpling", "山东水饺", "Shandong Dumplings"),
    ("y-guangxi", "广西五色糯米饭", "Guangxi Five-Color Sticky Rice"),
    ("y-niurou", "兰州牛肉面", "Lanzhou Beef Noodles"),
    ("x-biang", "陕西 biang 面", "Shaanxi Biangbiang Noodles"),
    ("y-jianbing", "天津煎饼果子", "Tianjin Jianbing"),
    ("y-qingke", "青海青稞酸奶", "Qinghai Barley Cake & Yogurt"),
    ("y-huimian", "河南羊肉烩面", "Henan Braised Mutton Noodles"),
    ("y-yangza", "宁夏烩羊杂", "Ningxia Mutton Offal Stew"),
    ("y-duojiao", "湖南剁椒鱼头", "Hunan Fish Head with Chopped Chili"),
    ("y-luroufan", "台湾卤肉饭", "Taiwan Braised Pork Rice"),
    ("y-yuntun", "香港云吞面", "Hong Kong Wonton Noodles"),
    ("y-chougui", "安徽臭鳜鱼", "Anhui Stinky Mandarin Fish"),
    ("y-wajiguan", "江西瓦罐汤", "Jiangxi Clay-Pot Soup"),
    ("14-fish", "清蒸鱼", "Steamed Fish"),
    ("05-noodle", "手拉面", "Hand-Pulled Noodles"),
    ("12-fan", "红折扇", "Red Folding Fan"),
    ("15-fireworks", "金色烟花", "Golden Fireworks"),
    ("y-shengjian", "上海生煎", "Shanghai Pan-Fried Buns"),
    ("y-shouba", "内蒙古手把肉", "Inner Mongolia Hand-Held Lamb"),
    ("y-yanbian", "延边冷面", "Yanbian Cold Noodles"),
    ("y-tianshui", "四川甜水面", "Sichuan Sweet-Water Noodles"),
    ("y-tangbao", "扬州蟹黄汤包", "Yangzhou Crab Roe Soup Dumplings"),
    ("y-lvrou", "保定驴肉火烧", "Baoding Donkey Meat Sandwich"),
    ("y-haili", "福建海蛎煎", "Fujian Oyster Omelette"),
    ("y-dongpo", "杭州东坡肉", "Hangzhou Dongpo Pork"),
    ("y-wenchang", "海南文昌鸡", "Hainan Wenchang Chicken"),
    ("y-regan", "武汉热干面", "Wuhan Hot Dry Noodles"),
    ("y-zanba", "西藏糌粑酥油茶", "Tibetan Tsampa & Butter Tea"),
    ("y-suantang", "贵州红酸汤鱼", "Guizhou Red Sour Soup Fish"),
    ("y-guobao", "辽宁锅包肉", "Liaoning Sweet and Sour Pork"),
    ("y-xiaomian", "重庆小面", "Chongqing Spicy Noodles"),
    ("y-tiezhu", "黑龙江铁锅炖大鹅", "Heilongjiang Iron-Pot Stewed Goose"),
    ("y-dantata", "澳门葡式蛋挞", "Macau Portuguese Egg Tarts"),
    ("x-camels", "沙漠驼队", "Camel Caravan in the Desert"),
    ("01-earth", "地球晨光", "Morning Light on Earth's Rim"),
    ("04-train-v2", "高铁穿过雪原", "High-Speed Train Across the Snow"),
    ("07-road", "盘山公路", "Mountain Road Home"),
    ("10-bus", "夜班客车", "Night Bus Home"),
    ("13-baggage", "行李转盘", "Airport Baggage Carousel"),
    ("16-wiper", "雨刷与家门", "Wipers and the Door of Home"),
    ("17-oldtable", "老木饭桌", "The Old Wooden Table"),
    ("18-family", "团圆饭桌", "Reunion Dinner"),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for key, zh, en in SLIDES:
        src = next((SRC / (key + e) for e in (".jpeg", ".jpg", ".png") if (SRC / (key + e)).exists()), None)
        if not src:
            print("缺图", key); continue
        im = Image.open(src).convert("RGB")
        im = im.resize((1600, round(1600 * im.height / im.width)), Image.LANCZOS)
        out = OUT / (key + ".webp")
        im.save(out, "WEBP", quality=76, method=6)
        rows.append({"src": "assets/hero/%s.webp" % key, "zh": zh, "en": en})
    js = ("// 首页轮播图：src 是图片位置，zh / en 是图下方的中英文名。顺序就是轮播顺序。\n"
          "// 由 tools/build_hero.py 生成，也可以直接手改；选手投稿通过审核的图由收图服务另外插入，不用写在这里。\n"
          "window.HERO_SLIDES = [\n" + ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in rows) + "\n];\n")
    (ROOT / "js" / "slides.js").write_text(js, encoding="utf-8", newline="\n")
    total = sum(p.stat().st_size for p in OUT.glob("*.webp"))
    print(len(rows), "张，共 %.1f MB，最大 %d KB" % (total / 1048576, max(p.stat().st_size for p in OUT.glob("*.webp")) // 1024))


main()
