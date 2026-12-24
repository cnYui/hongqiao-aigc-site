"""生成线条风格的模拟配图：assets/works/*.svg（12 个模拟作品封面）与 assets/tracks/*.svg（三条赛道）。
换成真实图片时，直接改 js/data.js 里的 cover 路径即可，不必再运行本脚本。
运行：python tools/build_covers.py    需要 numpy、scipy、shapely、fonttools"""
import math
import random
from pathlib import Path

import numpy as np
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from build_visuals import cloud, f, goat, main_hall, path, poly, ridge_lines, roof, spline

ROOT = Path(__file__).resolve().parent.parent
WORKS, TRACKS = ROOT / "assets/works", ROOT / "assets/tracks"
W, H = 1280, 720
PAPER, WASH, ROSE, NIGHT, DEEP, RED = "#F3EFE6", "#DFE8E4", "#F3E6E0", "#2B2725", "#244B49", "#9E2A22"
GOLD, JADE, PALE = "#A98645", "#2F5E5B", "#E3CE9C"

font = instantiateVariableFont(TTFont("C:/Windows/Fonts/NotoSerifSC-VF.ttf"), {"wght": 600})
gset, cmap = font.getGlyphSet(), font.getBestCmap()


def glyphs(text, x, y, size, color, step=1.16):
    """竖排片名，转成轮廓，换机器也不会缺字"""
    s, out = size / font["head"].unitsPerEm, []
    for i, ch in enumerate(text):
        pen = SVGPathPen(gset, lambda v: f"{v:.0f}"); gset[cmap[ord(ch)]].draw(pen)
        out.append(f'<path transform="translate({f(x)} {f(y + size * .88 + i * size * step)}) scale({s:.4f} {-s:.4f})" d="{pen.getCommands()}" fill="{color}"/>')
    return "".join(out)


def save(name, bg, body, title=None, ink="#231F1D", left=True, size=66, folder=WORKS, defs=""):
    t = ""
    if title:
        x = 78 if left else W - 78 - size
        t = glyphs(title, x, 74, size, ink)
        y = 74 + len(title) * size * 1.16 + 12
        t += f'<rect x="{f(x + size / 2 - 11)}" y="{f(y)}" width="22" height="22" rx="2" fill="{RED if bg != RED else PALE}"/>'
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" stroke-linejoin="round" stroke-linecap="round">{defs}<rect width="{W}" height="{H}" fill="{bg}"/>{body}{t}</svg>', encoding="utf8")


def circle(x, y, r, c=GOLD, w=1.2, o=1, fill="none"):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}" stroke="{c}" stroke-width="{w}" opacity="{o}"/>'


def ell(x, y, rx, ry, c=GOLD, w=1.2, o=1, fill="none"):
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}" stroke="{c}" stroke-width="{w}" opacity="{o}"/>'


def slip(x, y, w, h, bg):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg}" stroke="{GOLD}" stroke-width="1.2"/><rect x="{x + 5}" y="{y + 5}" width="{w - 10}" height="{h - 10}" fill="none" stroke="{GOLD}" stroke-width=".6"/>'


def steam(cx, y0, y1, half, n, c, seed, amp=46, w=1.2, spread=1.5):
    rng = np.random.default_rng(seed); a, b, d = rng.uniform(0, 6.28, 3); out = []
    t = np.linspace(0, 1, 70)
    for i in range(n):
        s = -1 + 2 * i / (n - 1)
        x = cx + s * half * (1 + (spread - 1) * t) * (1 - .35 * np.sin(t * 5 + a) * t) + amp * t * np.sin(t * 6.5 + b + s * .7) + amp * .5 * t * np.sin(t * 11 + d)
        out.append(path(poly(zip(x, y0 + (y1 - y0) * t * (1 - .12 * s * s))), c, w, round(.85 - .45 * abs(s), 2)))
    return "".join(out)


def big_lantern(x, y, r, c, cord=0, solid=None):
    o = path(f"M{f(x)} {f(y - r * .82 - cord)}V{f(y - r * .82)}", c, 1.3) if cord else ""
    o += ell(x, y, r, r * .78, c, 1.5, fill=solid or "none")
    o += "".join(ell(x, y, r * k, r * .78, PALE if solid else c, 1, .8) for k in (.28, .56, .8))
    o += path(f"M{f(x)} {f(y - r * .78)}V{f(y + r * .78)}", PALE if solid else c, 1, .8)
    o += path(f"M{f(x - r * .34)} {f(y - r * .8)}h{f(r * .68)}M{f(x - r * .34)} {f(y + r * .8)}h{f(r * .68)}", c, 4)
    o += path("".join(f"M{f(x + k * r * .1)} {f(y + r * .84)}v{f(r * (.7 - abs(k) * .07))}" for k in range(-2, 3)), c, 1.1)
    return o


def firework(x, y, r, n, c, seed, w=1.3, pixel=True):
    rnd = random.Random(seed); o = []
    for i in range(n):
        a = 2 * math.pi * i / n; k = r * rnd.uniform(.82, 1.05); g = k * .16
        p = [(x + math.cos(a) * k * t, y + math.sin(a) * k * t + g * t * t) for t in np.linspace(.16, 1, 12)]
        o.append(path(poly(p), c, w, .8))
        if pixel:
            for t, q in ((1.07, 6), (1.16, 4.5), (1.26, 3)):
                o.append(f'<rect x="{f(x + math.cos(a) * k * t - q / 2)}" y="{f(y + math.sin(a) * k * t + g * t * t - q / 2)}" width="{q}" height="{q}" fill="{c}" opacity="{f(1.9 - t)}"/>')
    return "".join(o)


def train(x, y, s, c, light, body, cars=5, d=1):
    """高铁侧影"""
    o = [f'<g transform="translate({f(x)} {f(y)}) scale({s * d} {s})">']
    L = cars * 130
    shape = f"M{-L} -46H-60C-20 -46 18 -30 44 -10C50 -5 48 0 40 0H{-L}Z"
    o.append(f'<path d="{shape}" fill="{body}" stroke="{c}" stroke-width="2"/><path d="M{-L} -10H42M-28 -38C-8 -34 8 -26 20 -18H-28Z" fill="none" stroke="{c}" stroke-width="1.4"/>')
    for k in range(cars):
        o.append(path(f"M{-L + k * 130} -46V0", c, 1.2))
        for j in range(5):
            xx = -L + k * 130 + 14 + j * 22
            if xx < -56: o.append(f'<rect x="{xx}" y="-36" width="14" height="15" rx="2" fill="{light}" stroke="{c}" stroke-width=".8"/>')
    return "".join(o) + "</g>"


def arches(y, x0, x1, n, r, c, deck=20, w=1.3, o=1):
    out = [path(f"M{f(x0)} {f(y)}H{f(x1)}M{f(x0)} {f(y + deck)}H{f(x1)}", c, w * 1.2, o)]
    span = (x1 - x0) / n
    for i in range(n):
        cx = x0 + span * (i + .5)
        for k in range(4):
            q = span * .46 - k * 7
            out.append(path(f"M{f(cx - q)} {f(y + r)}A{f(q)} {f(r - deck - 12 - k * 7)} 0 0 1 {f(cx + q)} {f(y + r)}", c, w if k == 0 else .9, o * (1 - k * .18)))
    return "".join(out)


def ripple(y0, y1, c, seed, o=.4, n=20):
    rnd = random.Random(seed); d = ""
    for i in range(n):
        y = y0 + (y1 - y0) * (i / n) ** 1.3
        for _ in range(3): d += f"M{f(rnd.uniform(0, W - 160))} {f(y)}h{f(rnd.uniform(50, 240))}"
    return path(d, c, 1, o)


# ---------------------------------------------------------------- 十二张作品封面
def w01():      # 一碗人间
    cx, y = 740, 452
    o = [circle(930, 190, 58, RED, 0, 1, RED), steam(cx, y - 6, 70, 150, 30, GOLD, 8, 44)]
    body = lambda k: f"M{f(cx - 236 * k)} {y}C{f(cx - 226 * k)} {y + 128} {f(cx - 110 * k)} {y + 176} {cx - 74} {y + 180}H{cx + 74}C{f(cx + 110 * k)} {y + 176} {f(cx + 226 * k)} {y + 128} {f(cx + 236 * k)} {y}"
    o.append(f'<path d="{body(1)}Z" fill="{PAPER}"/>')
    for i in range(1, 17):
        t = i / 17; hw = 236 * math.sqrt(max(0, 1 - t ** 2.5)) * .98 + 4
        o.append(path(f"M{f(cx - hw)} {f(y + 176 * t)}Q{cx} {f(y + 176 * t + 34 * (1 - t))} {f(cx + hw)} {f(y + 176 * t)}", JADE, .9, .65))
    o += [path(body(1), JADE, 1.8), ell(cx, y, 236, 40, JADE, 1.8, 1, PAPER), ell(cx, y + 3, 218, 32, JADE, .9, .7), path(f"M{cx - 70} {y + 182}v16H{cx + 70}v-16", JADE, 1.6)]
    o.append(path(f"M{cx - 40} {y - 4}L{cx + 372} {y - 150}M{cx + 4} {y + 6}L{cx + 384} {y - 128}", RED, 4))
    save("01-bowl.svg", PAPER, "".join(o), "一碗人间")


def w02():      # 火候
    cx = 730
    fl = np.array([(0, 0), (-96, -34), (-128, -120), (-84, -208), (-60, -150), (-40, -256), (12, -352), (26, -246), (66, -190), (80, -236), (124, -140), (104, -40)], float)
    o = []
    for k in np.linspace(1, .12, 15):
        p = spline(fl * [k * 1.16, k * .98]) + [cx, 694]
        o.append(path(poly(p) + "Z", GOLD if k > .6 else "#C2452F", 1.5, .95))
    for d in (-1, 1):
        for k in np.linspace(.62, .1, 8): o.append(path(poly(spline(fl * [k * d, k]) + [cx + d * 210, 694]) + "Z", GOLD, 1.1, .6))
    o.append(f'<path d="M{cx - 330} 262C{cx - 300} 392 {cx - 130} 440 {cx} 440S{cx + 300} 392 {cx + 330} 262Z" fill="{NIGHT}"/>')
    for i in range(12):
        t = i / 12; hw = 330 * math.sqrt(1 - t ** 2.1)
        o.append(path(f"M{f(cx - hw)} {f(262 + 178 * t)}Q{cx} {f(262 + 178 * t + 46 * (1 - t))} {f(cx + hw)} {f(262 + 178 * t)}", PALE, 1, .55))
    o += [ell(cx, 262, 330, 50, PALE, 2, 1, NIGHT), ell(cx, 265, 306, 40, PALE, 1, .6), path(f"M{cx + 326} 250L{cx + 470} 196M{cx + 328} 272L{cx + 474} 214M{cx + 470} 196Q{cx + 486} 198 {cx + 474} 214", PALE, 2)]
    o.append(steam(cx, 250, 40, 150, 16, PALE, 3, 30, .9, 1.3))
    save("02-wok.svg", NIGHT, "".join(o), "火候", PALE)


def w03():      # 面有万象
    o = []; t = np.linspace(0, 1, 260)
    for b, (y0, amp, ph, c, n) in enumerate(((180, 120, .2, JADE, 30), (390, 150, 2.1, GOLD, 34), (590, 110, 4.0, JADE, 28))):
        x = -40 + t * (W + 80); cy = y0 + amp * np.sin(t * 7.2 + ph) * .7 + amp * .4 * np.sin(t * 13 + ph * 2); tw = 78 * np.sin(t * 9 + ph * 1.7) + 20 * np.sin(t * 21)
        for i in range(n):
            s = -1 + 2 * i / (n - 1); o.append(path(poly(zip(x[::2], (cy + s * tw)[::2])), c, 1.1, .75))
    o.append(path("M560 -10L842 474M604 -10L866 460", RED, 5))
    o.append(slip(56, 50, 110, 396, WASH))
    save("03-noodle.svg", WASH, "".join(o), "面有万象")


def w04():      # 灯市
    o = [circle(930, 170, 86, PALE, 1.3, .9), circle(930, 170, 95, PALE, .7, .5)]
    for y, sag, n, r, op in ((40, 60, 9, 20, .5), (70, 110, 7, 34, .8)):
        pts = [(x, y + sag * (1 - ((x - W / 2) / (W / 2)) ** 2)) for x in np.linspace(0, W, 60)]
        o.append(path(poly(pts), PALE, 1.1, op))
        for i in range(n):
            x = W * (i + .5) / n; yy = y + sag * (1 - ((x - W / 2) / (W / 2)) ** 2)
            o.append(f'<g opacity="{op}">' + big_lantern(x, yy + 18 + r, r, PALE, 18) + "</g>")
    for x, y, r, s in ((350, 378, 78, None), (640, 340, 104, "#B23A2E"), (944, 392, 72, None), (1150, 330, 58, "#B23A2E")):
        o.append(path(f"M{x} 0V{f(y - r * .8)}", PALE, 1.1, .7)); o.append(f'<circle cx="{x}" cy="{y}" r="{r * 1.7}" fill="{PALE}" opacity=".05"/>'); o.append(big_lantern(x, y, r, PALE, 0, s or DEEP))
    for x, w in ((200, 150), (560, 210), (960, 190), (1230, 140)): o.append(roof(x, 640 - w * .34, 640, w * .5, w, w * .1, 26, PALE, .7, eaves=2))
    for i in range(54): o.append(f'<rect x="{i * 24 + 6}" y="662" width="10" height="58" fill="none" stroke="{PALE}" stroke-width=".8" opacity=".4"/>')
    o.append(f'<rect x="56" y="50" width="110" height="226" fill="{DEEP}"/>')
    save("04-lantern.svg", DEEP, "".join(o), "灯市", PALE)


def w05():      # 守岁
    cx, cy, r = 760, 360, 272
    o = ['<defs><clipPath id="c"><circle cx="760" cy="360" r="258"/></clipPath></defs>', circle(cx, cy, r + 14, PALE, 1.1, .7), circle(cx, cy, r, PALE, 2.2, 1, PAPER)]
    g = [circle(870, 250, 70, GOLD, 1.2, 1, "#FFFDF6")]
    br = spline([(500, 520), (590, 470), (660, 400), (752, 372), (830, 300), (900, 270), (1010, 180)], 12, False)
    for k in (-3.4, -1.2, 1.2, 3.4): g.append(path(poly(br + [0, k]), "#5A4B3D", 1.4))
    for a, b, c2 in (((660, 400), (650, 320), (690, 240)), ((752, 372), (850, 400), (930, 380)), ((830, 300), (820, 230), (850, 170)), ((590, 470), (640, 520), (720, 530))):
        g.append(path(poly(spline([a, b, c2], 10, False)), "#5A4B3D", 1.6))
    rnd = random.Random(6)
    for x, y in ((690, 240), (662, 318), (930, 380), (850, 398), (850, 170), (822, 232), (720, 530), (640, 516), (900, 268), (756, 368), (706, 392), (980, 208)):
        q = rnd.uniform(12, 18)
        for i in range(5):
            a = i * 1.2566 + rnd.random(); g.append(circle(x + math.cos(a) * q * .62, y + math.sin(a) * q * .62, q * .5, RED, 1.2, 1, "#F4D9D2"))
        g.append(circle(x, y, 2.4, RED, 0, 1, RED))
    o.append(f'<g clip-path="url(#c)">{"".join(g)}</g>')
    for x in range(250, W, 92):
        if abs(x - cx) > r + 10: o.append(path(f"M{x} 0V{H}", PALE, .9, .28))
    for y in range(40, H, 92): o.append(path(f"M220 {y}H{f(cx - math.sqrt(max(0, (r + 14) ** 2 - (y - cy) ** 2)))}M{f(cx + math.sqrt(max(0, (r + 14) ** 2 - (y - cy) ** 2)))} {y}H{W}", PALE, .9, .28))
    o.append(path("M1130 720V604M1160 720V604M1126 604H1164", PALE, 1.4)); o.append(f'<path d="M1145 596C1128 576 1140 560 1145 536C1150 560 1162 576 1145 596Z" fill="#E8B45A"/>'); o.append(circle(1145, 570, 54, PALE, .8, .4)); o.append(circle(1145, 570, 78, PALE, .6, .25))
    save("05-window.svg", NIGHT, "".join(o), "守岁", PALE)


def w06():      # 烟火计算
    o = [firework(690, 250, 210, 44, PALE, 2), firework(690, 250, 104, 26, "#D8694F", 3, 1.2, False), firework(1050, 196, 120, 30, "#D8694F", 5), firework(380, 214, 92, 24, PALE, 7)]
    o.append(path("M690 300Q700 480 684 640M1050 226Q1040 460 1050 640M380 240Q390 460 376 640", PALE, 1, .4))
    for x, w in ((180, 130), (420, 170), (690, 220), (960, 170), (1180, 150)): o.append(f'<path d="M{x - w} 720V{f(660 - w * .06)}L{f(x - w * .5)} {f(660 - w * .32)}H{f(x + w * .5)}L{x + w} {f(660 - w * .06)}V720Z" fill="{NIGHT}"/>'); o.append(roof(x, 660 - w * .32, 660, w * .5, w, w * .1, 24, PALE, .75, eaves=2))
    o.append(f'<rect x="56" y="50" width="110" height="390" fill="{NIGHT}"/>')
    save("06-firework.svg", NIGHT, "".join(o), "烟火计算", PALE)


def w07():      # 纸上生肖
    cx, cy, r = 760, 360, 270
    saw = "".join(f"{'M' if i == 0 else 'L'}{f(cx + (r + (9 if i % 2 else 0)) * math.cos(i * math.pi / 90))} {f(cy + (r + (9 if i % 2 else 0)) * math.sin(i * math.pi / 90))}" for i in range(180)) + "Z"
    o = [circle(cx, cy, r + 34, RED, 1.1, .6), circle(cx, cy, r + 26, RED, .8, .4), f'<path d="{saw}" fill="{RED}"/>', circle(cx, cy, r - 16, "#F6E7D8", 1.4, .8)]
    for i in range(24):
        a = i * math.pi / 12; o.append(f'<path transform="translate({f(cx + (r - 34) * math.cos(a))} {f(cy + (r - 34) * math.sin(a))}) rotate({f(math.degrees(a))})" d="M-9 0Q0 -8 9 0Q0 8 -9 0Z" fill="#F6E7D8" opacity=".85"/>')
    o.append(f'<g transform="translate({cx} {cy + 156}) scale(.82) translate(-214 -380)">{goat("#F6E7D8", "#F6E7D8", RED)}</g>')
    save("07-papercut.svg", PAPER, "".join(o), "纸上生肖")


def w08():      # 归途一千四百公里
    vx, vy = 820, 330
    o = [circle(vx, vy - 70, 130, RED, 1.2, .9), f'<circle cx="{vx}" cy="{vy - 70}" r="118" fill="#E9C7BE" opacity=".55"/>', f'<g transform="translate({vx - 960} -250)">{ridge_lines(1920, 600, 190, 16, 11, 4, JADE, .6)}</g>', f'<rect y="{vy + 14}" width="{W}" height="{H}" fill="{PAPER}"/>']
    t = np.linspace(0, 1, 60) ** 1.7; y = vy + 16 + t * (H - vy + 30)
    mid = vx - 150 * np.sin(t * 2.6) - t * 260; hw = 3 + t * 250
    for off in (-1, -.86, .86, 1): o.append(path(poly(zip(mid + hw * off, y)), GOLD, 2 if abs(off) == 1 else 1.2))
    for i in range(2, 60, 1):
        if i % 2 == 0: o.append(path(f"M{f(mid[i] - hw[i] * 1.24)} {f(y[i])}H{f(mid[i] + hw[i] * 1.24)}", GOLD, f(.8 + t[i] * 2.4), .75))
    for k in range(13):
        q = (k / 13) ** 1.8; yy = vy + 24 + q * 420
        o.append(path(f"M0 {f(yy)}Q300 {f(yy - 18 * q)} {f(vx - 60 - q * 700)} {f(yy)}M{f(vx + 40 + q * 320)} {f(yy)}Q1100 {f(yy + 18 * q)} {W} {f(yy)}", JADE, .9, .4))
    o.append(slip(58, 46, 92, 590, PAPER))
    save("08-railway.svg", PAPER, "".join(o), "归途一千四百公里", size=52)


def w09():      # 虹桥夜班车
    o = [circle(930, 150, 60, PALE, 1.2, 1, "#EFE3C2")]
    for k in range(9): o.append(path(f"M{240 + k * 10} 330A{430 - k * 10} {250 - k * 9} 0 0 1 {1100 - k * 10} 330", PALE, 1.1, .75 - k * .07))
    o.append(f'<rect y="331" width="{W}" height="400" fill="{DEEP}"/>')
    o.append(train(1010, 330, 1.12, PALE, "#F4D58C", DEEP, 6)); o.append(arches(332, -60, W + 60, 5, 180, PALE))
    o.append(ripple(520, 712, PALE, 4, .4)); o.append("".join(f'<rect x="{f(330 + k * 27)}" y="{f(530 + (k * 37) % 70)}" width="12" height="{60 + (k * 23) % 60}" fill="#F4D58C" opacity=".13"/>' for k in range(24)))
    save("09-nighttrain.svg", DEEP, f'<g transform="translate(0 74)">{"".join(o)}</g>', "虹桥夜班车", PALE, size=46)


def w10():      # 山那边的炊烟
    o = []
    for k, (b, a, s, c, op) in enumerate(((340, 230, 31, JADE, .5), (470, 210, 42, JADE, .7), (600, 170, 53, GOLD, .8))):
        o.append(f'<g transform="translate(-320 0)">{ridge_lines(1920, b, a, 18, 11, s, c, op)}</g>')
    o.append(f'<path d="M0 720V640Q420 560 780 606T1280 590V720Z" fill="{WASH}"/>')
    for k in range(9): o.append(path(f"M0 {640 + k * 11}Q420 {560 + k * 13} 780 {606 + k * 11}T1280 {590 + k * 12}", JADE, 1, .6 - k * .05))
    o.append(f'<path d="M716 606V548H884V606Z" fill="{WASH}" stroke="{GOLD}" stroke-width="1.3"/>' + roof(800, 500, 550, 62, 112, 12, 22, GOLD, 1, eaves=2) + f'<rect x="784" y="566" width="32" height="40" fill="#F4D58C" stroke="{GOLD}"/>' + path("M740 566h26v22h-26ZM834 566h26v22h-26Z", GOLD, 1.1))
    o.append(steam(846, 494, 60, 5, 9, RED, 12, 64, 1.1, 9))
    o.append(slip(56, 48, 100, 476, WASH))
    save("10-smoke.svg", WASH, "".join(o), "山那边的炊烟", size=56)


def w11():      # 门环
    cx = 700; o = [path(f"M{cx} 0V{H}M{cx + 7} 0V{H}", PALE, 1.6)]
    for d in (-1, 1):
        for i in range(5):
            for j in range(6):
                x, y = cx + 3 + d * (108 + i * 96), 60 + j * 120
                if i in (0, 1) and j in (2, 3): continue
                if d < 0 and x < 190: continue
                o += [circle(x, y, 21, PALE, 1.3, .9), circle(x, y, 14, PALE, .9, .7), circle(x - 3, y - 3, 5, PALE, .9, .9)]
        x, y = cx + 3 + d * 156, 330
        o += [circle(x, y, k, PALE, 1.3 if k in (74, 40) else .8, .95) for k in (74, 64, 54, 40)]
        o += [circle(x, y + 64, k, PALE, 1.8 if k != 58 else 1, 1) for k in (62, 54)]
        o.append("".join(path(f"M{f(x + 88 * math.cos(a))} {f(y + 88 * math.sin(a))}L{f(x + 98 * math.cos(a))} {f(y + 98 * math.sin(a))}", PALE, 1.2, .8) for a in np.linspace(0, 6.283, 37)[:-1]))
        o.append(f'<path d="M{x - 13} {y + 4}H{x + 13}V{y + 20}Q{x} {y + 32} {x - 13} {y + 20}Z" fill="{RED}" stroke="{PALE}" stroke-width="1.8"/>')
    save("11-knocker.svg", RED, "".join(o), "门环", PALE)


def w12():      # 蒸笼宇宙
    cx = 760; o = []
    for k, (rx, ry, a) in enumerate(((430, 120, -14), (330, 92, -14), (230, 64, -14))): o.append(f'<ellipse cx="{cx}" cy="232" rx="{rx}" ry="{ry}" transform="rotate({a} {cx} 232)" fill="none" stroke="{GOLD}" stroke-width="1.1" opacity="{.9 - k * .15}" stroke-dasharray="{"none" if k != 1 else "3 8"}"/>')
    def bun(x, y, r): return f'<path d="M{f(x - r)} {f(y + r * .4)}C{f(x - r * 1.05)} {f(y - r * .4)} {f(x - r * .4)} {f(y - r * .8)} {f(x)} {f(y - r)}C{f(x + r * .4)} {f(y - r * .8)} {f(x + r * 1.05)} {f(y - r * .4)} {f(x + r)} {f(y + r * .4)}Q{f(x)} {f(y + r * .86)} {f(x - r)} {f(y + r * .4)}Z" fill="#FBF6EE" stroke="{RED}" stroke-width="1.5"/>' + path("".join(f"M{f(x)} {f(y - r * .92)}Q{f(x + k * r * .3)} {f(y - r * .5)} {f(x + k * r * .42)} {f(y - r * .06)}" for k in (-2, -1, 0, 1, 2)), RED, 1, .8)
    o += [bun(cx, 226, 66), bun(cx - 402, 330, 30), bun(cx + 336, 190, 38), bun(cx + 120, 102, 20), bun(cx - 214, 208, 22)]
    for i in (2, 1, 0):
        y = 420 + i * 88; o.append(f'<path d="M{cx - 250} {y}V{y + 74}A250 40 0 0 0 {cx + 250} {y + 74}V{y}Z" fill="{ROSE}" stroke="{GOLD}" stroke-width="1.6"/>')
        o.append(path("".join(f"M{f(cx + 250 * math.sin(a))} {f(y + 40 * math.cos(a) + (12 if k % 2 else 0))}V{f(y + 74 + 40 * math.cos(a))}" for k, a in enumerate(np.linspace(-1.5, 1.5, 46))), GOLD, .9, .6))
        for q in (14, 60): o.append(path(f"M{cx - 250} {y + q}A250 40 0 0 0 {cx + 250} {y + q}", GOLD, 1.2, .9))
        o.append(ell(cx, y, 250, 40, GOLD, 1.6, 1, ROSE))
    o += [ell(cx, 420, 232, 34, GOLD, .9, .8)] + [path(f"M{cx - 226 + k * 22} {420 - 30 * math.sqrt(max(0, 1 - ((k * 22 - 226) / 232) ** 2)):.1f}V{420 + 30 * math.sqrt(max(0, 1 - ((k * 22 - 226) / 232) ** 2)):.1f}", GOLD, .7, .6) for k in range(1, 21)]
    save("12-steamer.svg", ROSE, "".join(o), "蒸笼宇宙")


# ---------------------------------------------------------------- 三条赛道
def t1():
    cx, cy = 640, 360; o = [circle(cx, cy, r, GOLD, 1.6 if r in (330, 210) else .8, .9 if r in (330, 210) else .5) for r in (330, 322, 314, 210, 203)]
    rnd = random.Random(3)
    def dish(x, y, r, kind):
        s = [circle(x, y, r, JADE, 1.5, 1, "#F8F6F0"), circle(x, y, r * .84, JADE, .8, .7)]
        if kind == 0: s += [circle(x + rnd.uniform(-.4, .4) * r, y + rnd.uniform(-.4, .4) * r, r * .16, RED, 1.2) for _ in range(9)]
        if kind == 1: s += [path(f"M{f(x - r * .62)} {f(y + k * r * .13)}q{f(r * .31)} {f(-r * .2)} {f(r * .62)} 0t{f(r * .62)} 0", GOLD, 1.1) for k in range(-4, 5)]
        if kind == 2:                                        # 鱼
            s += [path(f"M{f(x - r * .62)} {f(y)}Q{f(x - r * .1)} {f(y - r * .42)} {f(x + r * .42)} {f(y)}Q{f(x - r * .1)} {f(y + r * .42)} {f(x - r * .62)} {f(y)}M{f(x + r * .42)} {f(y)}l{f(r * .24)} {f(-r * .2)}v{f(r * .4)}Z", RED, 1.4), path("".join(f"M{f(x - r * .3 + k * r * .15)} {f(y - r * .2)}q{f(r * .09)} {f(r * .2)} 0 {f(r * .4)}" for k in range(4)), RED, .9, .8), circle(x - r * .46, y - r * .05, 2.6, RED, 0, 1, RED)]
        if kind == 3: s += [circle(x, y, r * k, GOLD, 1, .9) for k in (.68, .52, .36, .2)]
        if kind == 4: s += [path("".join(f"M{f(x)} {f(y)}L{f(x + math.cos(a) * r * .74)} {f(y + math.sin(a) * r * .74)}" for a in np.linspace(0, 6.283, 25)[:-1]), JADE, 1, .8), circle(x, y, r * .22, RED, 1.2, 1, "#F8F6F0")]
        return "".join(s)
    for i in range(8): a = i * math.pi / 4 + .39; o.append(dish(cx + 266 * math.cos(a) * 1.0, cy + 266 * math.sin(a), 46, (0, 1, 3, 4, 1, 0, 4, 3)[i]))
    for i in range(5): a = i * 1.2566 - 1.57; o.append(dish(cx + 122 * math.cos(a), cy + 122 * math.sin(a), 56, (2, 4, 0, 1, 3)[i]))
    o.append(dish(cx, cy, 44, 3)); o.append(path("M1010 150L1190 560M1030 144L1212 552M90 170L250 590", RED, 4)); o.append(path("M112 164L272 582", RED, 4))
    o.append(circle(1100, 120, 40, JADE, 1.4)); o.append(circle(1100, 120, 32, JADE, .8, .7)); o.append(circle(170, 90, 34, JADE, 1.4)); o.append(circle(170, 90, 26, JADE, .8, .7))
    save("track-1-food.svg", "#EDF0EA", "".join(o), folder=TRACKS)


def t2():
    defs = '<defs><linearGradient id="door" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE9B0"/><stop offset="1" stop-color="#FFF9E6"/></linearGradient></defs>'
    o = [firework(300, 170, 120, 32, RED, 4, 1.1), firework(1010, 140, 96, 28, GOLD, 8, 1.1), firework(1140, 290, 60, 20, RED, 9, 1), circle(640, 250, 190, GOLD, 1, .6, "#FBF3EA")]
    o.append(f'<g transform="translate(640 610) scale(.92) translate(-960 -640)">{main_hall(960, 640).replace("#EFF2ED", "#F6ECE5")}</g>')
    for x, y, r in ((100, 250, 58), (218, 400, 42), (1180, 440, 50), (1062, 396, 34)): o.append(path(f"M{x} 0V{f(y - r * .8)}", GOLD, 1.1)); o.append(big_lantern(x, y, r, GOLD, 0, "#B23A2E"))
    save("track-2-spring.svg", "#F6ECE5", "".join(o), folder=TRACKS, defs=defs)


def t3():
    o = [circle(900, 210, 120, GOLD, 1.2, 1, "#FBF8EF"), circle(900, 210, 130, GOLD, .7, .6), f'<g transform="translate(-320 -190)">{ridge_lines(1920, 600, 260, 20, 12, 4, JADE, .65)}</g>', f'<rect y="430" width="{W}" height="300" fill="{WASH}"/>']
    o.append(train(820, 428, 1.0, GOLD, "#F4D58C", "#F7F5EE", 6)); o.append(arches(430, -40, W + 40, 6, 170, GOLD))
    o.append(ripple(604, 712, JADE, 5, .45))
    for x, y, s, d in ((170, 250, .7, 1), (1150, 330, .55, -1), (520, 160, .5, 1)): o.append(cloud(x, y, s, d))
    save("track-3-home.svg", WASH, "".join(o), folder=TRACKS)


if __name__ == "__main__":
    for fn in (w01, w02, w03, w04, w05, w06, w07, w08, w09, w10, w11, w12, t1, t2, t3): fn()
    for p in sorted(WORKS.glob("*.svg")) + sorted(TRACKS.glob("*.svg")): print(p.name, p.stat().st_size // 1024, "KB")
