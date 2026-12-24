"""生成 assets/kv 下的线条画：palace 首屏主视觉、goats 页脚主视觉、band 中段横幅、lantern 侧边灯笼、laurel 奖项标、icon 站点图标。
运行：python tools/build_visuals.py    需要 numpy、scipy、shapely、fonttools"""
import math
import random
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, gaussian_filter1d
from shapely.geometry import Polygon
from shapely.ops import unary_union

OUT = Path(__file__).resolve().parent.parent / "assets" / "kv"
OUT.mkdir(parents=True, exist_ok=True)
GOLD, JADE, RED = "#A98645", "#2F5E5B", "#9E2A22"      # Stitch 稿的鎏金、青、朱红
f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")


def path(d, c=GOLD, w=1.0, o=1.0, fill="none", extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{w}" opacity="{o}" {extra}/>'


def poly(pts):
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts)


# ---------------------------------------------------------------- 线构宫阙
def roof(cx, y0, y1, r, h, lift, n, c=GOLD, o=1.0, ridge=True, eaves=3):
    """一面屋顶：n 条瓦垄线从正脊散向檐口，檐角起翘"""
    H = y1 - y0
    lines = []
    for i in range(n + 1):
        s = -1 + 2 * i / n
        e = abs(s)
        x1, y = h * s, y1 - lift * e ** 5
        mx, my = s * (r + (h - r) * .34), y0 + H * .62 - lift * .12 * e ** 5
        lines.append(f"M{f(cx + s * r)} {f(y0)}Q{f(cx + mx)} {f(my)} {f(cx + x1)} {f(y)}")
    out = [path("".join(lines), c, .8, .62 * o)]
    for k in range(eaves):                                  # 檐口的几道平行线
        pts = []
        for j in range(81):
            s = -1 + j / 40
            pts.append((cx + (h + 3 - k * 3) * s, y1 + k * 5 - lift * abs(s) ** 5))
        out.append(path(poly(pts), c, 1.5 if k == 0 else .8, o))
    for d in (-1, 1):                                       # 垂脊和檐角的卷尾（沿用 Stitch 稿的画法）
        X = lambda v: f(cx + d * v)
        out.append(path(f"M{X(r)} {f(y0)}Q{X(r + (h - r) * .34)} {f(y0 + H * .62 - lift * .12)} {X(h)} {f(y1 - lift)}q{f(d * 9)} {f(-3)} {f(d * 13)} {f(-11)}", c, 1.7, o))
        for t in (.62, .7, .78):                            # 走兽
            q = lambda a, b, e: (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * e
            bx = q(r, r + (h - r) * .34, h); by = q(y0, y0 + H * .62 - lift * .12, y1 - lift)
            out.append(path(f"M{X(bx - 3)} {f(by - 1)}l{f(d * 3)} -7l{f(d * 3)} 6", RED, 1, .8 * o))
    if ridge:
        g = max(.55, H / 130)
        out.append(path(f"M{f(cx - r)} {f(y0)}H{f(cx + r)}M{f(cx - r)} {f(y0 - 7 * g)}H{f(cx + r)}", c, 1.5, o))
        for d in (-1, 1):                                   # 鸱吻
            out.append(f'<path transform="translate({f(cx + d * r)} {f(y0 + 1)}) scale({f(d * g * 10)} {f(g * 10)}) scale(.17)" d="M0 0C9 0 15 -6 13 -13C11 -18 4 -17 3 -12C2 -8 7 -6 10 -9M8 0C13 5 20 2 22 -4" fill="none" stroke="{RED}" stroke-width="1.1" stroke-linecap="round" opacity="{o}"/>')
    return "".join(out)


def bracket(cx, y, h, half, n, o=1.0):
    """檐下斗拱与额枋"""
    d = "".join(f"M{f(cx - half + 2 * half * (i + .18) / n)} {f(y)}v{f(h * .3)}h{f(2 * half / n * .64)}v{f(-h * .3)}M{f(cx - half + 2 * half * (i + .5) / n)} {f(y + h * .3)}v{f(h * .3)}" for i in range(n))
    return path(d, JADE, .8, .7 * o) + path(f"M{f(cx - half)} {f(y + h * .62)}H{f(cx + half)}M{f(cx - half)} {f(y + h)}H{f(cx + half)}", GOLD, 1.1, o)


def lattice(x, y, w, h, o=1.0):
    """隔扇门的菱花格"""
    d = f"M{f(x)} {f(y)}h{f(w)}v{f(h)}h{f(-w)}ZM{f(x)} {f(y + h * .62)}h{f(w)}M{f(x)} {f(y + h * .7)}h{f(w)}"
    step = w / 2
    for i in range(int(h * .62 / step)):
        for j in range(2):
            a, b = x + j * step, y + i * step
            d += f"M{f(a + step / 2)} {f(b)}l{f(step / 2)} {f(step / 2)}l{f(-step / 2)} {f(step / 2)}l{f(-step / 2)} {f(-step / 2)}Z"
    return path(d, GOLD, .7, .6 * o)


def terrace(cx, y, half, levels, o=1.0, hgt=24):
    out = []
    for k in range(levels):
        w, t = half + k * 46, y + k * hgt
        n = round(w / 17)
        out.append(path(f"M{f(cx - w)} {f(t)}H{f(cx + w)}M{f(cx - w - 5)} {f(t + hgt * .62)}H{f(cx + w + 5)}", GOLD, 1.1, o))
        out.append(path("".join(f"M{f(cx - w + 2 * w * i / n)} {f(t - hgt * .4)}V{f(t + hgt * .62)}" for i in range(n + 1)), GOLD, .7, .6 * o))
        out.append(path(f"M{f(cx - w)} {f(t - hgt * .26)}H{f(cx + w)}", GOLD, .7, .7 * o))
    return "".join(out)


def stairs(cx, y, w0, w1, h, n=14):
    d = "".join(f"M{f(cx - (w0 + (w1 - w0) * i / n))} {f(y + h * i / n)}H{f(cx + w0 + (w1 - w0) * i / n)}" for i in range(n + 1))
    return f'<path d="M{f(cx - w0)} {f(y)}H{f(cx + w0)}L{f(cx + w1)} {f(y + h)}H{f(cx - w1)}Z" fill="#F4F3EC"/>' + path(d, GOLD, .9, .8) + path(f"M{f(cx - w0)} {f(y)}L{f(cx - w1)} {f(y + h)}M{f(cx + w0)} {f(y)}L{f(cx + w1)} {f(y + h)}M{f(cx - w0 * .34)} {f(y)}L{f(cx - w1 * .34)} {f(y + h)}M{f(cx + w0 * .34)} {f(y)}L{f(cx + w1 * .34)} {f(y + h)}", GOLD, 1.2)


def veil(pts, o=.86):
    """用底色盖住身后的线，让前后层次分明"""
    return f'<path d="{poly(pts)}Z" fill="#EFF2ED" opacity="{o}"/>'


_font = None


def plaque(text, x, y, size):
    """匾额上的字，转成轮廓"""
    global _font
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    _font = _font or instantiateVariableFont(TTFont("C:/Windows/Fonts/NotoSerifSC-VF.ttf"), {"wght": 700})
    out, k = [], size / _font["head"].unitsPerEm
    for i, ch in enumerate(text):
        pen = SVGPathPen(_font.getGlyphSet(), lambda v: f"{v:.0f}"); _font.getGlyphSet()[_font.getBestCmap()[ord(ch)]].draw(pen)
        out.append(f'<path transform="translate({f(x)} {f(y + size * .88 + i * size * 1.06)}) scale({k:.4f} {-k:.4f})" d="{pen.getCommands()}" fill="{RED}"/>')
    return "".join(out)


def main_hall(cx, base):
    o = [veil([(cx - 330, base - 330), (cx - 190, base - 420), (cx + 190, base - 420), (cx + 330, base - 330), (cx + 300, base - 290), (cx + 450, base - 170), (cx + 360, base - 130), (cx + 350, base + 60), (cx - 350, base + 60), (cx - 360, base - 130), (cx - 450, base - 170), (cx - 300, base - 290)])]
    o.append(bracket(cx, base - 303, 26, 262, 30))
    o.append(roof(cx, base - 418, base - 306, 186, 356, 34, 58))
    o.append(bracket(cx, base - 154, 34, 338, 34))
    o.append(roof(cx, base - 274, base - 158, 264, 452, 42, 76, ridge=False))
    o.append(path(f"M{f(cx - 264)} {f(base - 274)}H{f(cx + 264)}", GOLD, 1.4))
    cols = [-334, -238, -142, -50, 50, 142, 238, 334]
    for x in cols:
        o.append(path(f"M{f(cx + x - 5)} {f(base - 120)}V{f(base)}M{f(cx + x + 5)} {f(base - 120)}V{f(base)}", RED, 1.1, .85))
        o.append(path(f"M{f(cx + x)} {f(base - 120)}V{f(base)}", RED, .6, .5))
    for a, b in zip(cols, cols[1:]):
        if a == -50: continue
        w = (b - a - 22) / 4
        for i in range(4): o.append(lattice(cx + a + 11 + i * w, base - 110, w - 2, 110))
    # 正中的门：敞开，透出光
    o.append(f'<rect x="{f(cx - 39)}" y="{f(base - 112)}" width="78" height="112" fill="url(#door)"/>')
    for d in (-1, 1):
        o.append(f'<path d="M{f(cx + d * 39)} {f(base - 112)}L{f(cx + d * 24)} {f(base - 102)}V{f(base - 3)}L{f(cx + d * 39)} {f(base)}Z" fill="{RED}" opacity=".88"/>')
        o.append("".join(f'<circle cx="{f(cx + d * (28 + i * 4))}" cy="{f(base - 92 + j * 12)}" r=".9" fill="#F3D89A"/>' for i in range(3) for j in range(8)))
    o.append(f'<rect x="{f(cx - 15)}" y="{f(base - 262)}" width="30" height="46" fill="#F7F4EE" stroke="{GOLD}" stroke-width="1.4"/><path d="M{f(cx - 11)} {f(base - 258)}h22v38h-22Z" fill="none" stroke="{GOLD}" stroke-width=".7"/>' + plaque("虹桥", cx - 8, base - 256, 16))
    o.append(terrace(cx, base + 10, 392, 3))
    o.append(stairs(cx, base + 2, 46, 78, 74))
    return "".join(o)


def side_hall(cx, base, s, o):
    """配殿：单檐"""
    h = lambda v: v * s
    out = [veil([(cx - h(150), base - h(70)), (cx - h(70), base - h(140)), (cx + h(70), base - h(140)), (cx + h(150), base - h(70)), (cx + h(126), base + h(16)), (cx - h(126), base + h(16))], .8)]
    out.append(roof(cx, base - h(140), base - h(80), h(76), h(156), h(17), round(34 * s) + 8, o=o, eaves=2))
    out.append(bracket(cx, base - h(78), h(13), h(118), 18, o))
    out.append(path("".join(f"M{f(cx + h(x))} {f(base - h(64))}V{f(base)}" for x in (-116, -70, -24, 24, 70, 116)), RED, 1, .7 * o))
    out.append(path("".join(f"M{f(cx + h(x))} {f(base - h(58))}V{f(base)}" for x in range(-108, 109, 8)), GOLD, .6, .5 * o))
    out.append(terrace(cx, base + h(5), h(134), 1, o, h(18)))
    return "".join(out)


def tower(cx, base, s, o):
    """阙楼：三重小檐"""
    h = lambda v: v * s
    out = [veil([(cx - h(60), base - h(250)), (cx + h(60), base - h(250)), (cx + h(84), base - h(110)), (cx + h(64), base), (cx - h(64), base), (cx - h(84), base - h(110))], .8)]
    for y, r, w in ((-250, 26, 62), (-196, 38, 76), (-140, 50, 90)):
        out.append(roof(cx, base + h(y), base + h(y + 32), h(r), h(w), h(11), 20, o=o, eaves=2, ridge=y == -250))
        out.append(path(f"M{f(cx - h(w * .62))} {f(base + h(y + 40))}V{f(base + h(y + 54))}M{f(cx + h(w * .62))} {f(base + h(y + 40))}V{f(base + h(y + 54))}" + "".join(f"M{f(cx + h(w * .62) * k / 4)} {f(base + h(y + 40))}V{f(base + h(y + 54))}" for k in range(-3, 4)), GOLD, .7, .6 * o))
    out.append(path(f"M{f(cx - h(58))} {f(base - h(96))}L{f(cx - h(66))} {f(base)}H{f(cx + h(66))}L{f(cx + h(58))} {f(base - h(96))}" + "".join(f"M{f(cx - h(58 + 8 * k / 8))} {f(base - h(96 - 96 * k / 8))}H{f(cx + h(58 + 8 * k / 8))}" for k in range(8)), GOLD, .8, .7 * o))
    return "".join(out)


def ridge_lines(W, base, amp, rows, gap, seed, c, o, flat=.0):
    """层叠的山：一族渐变的等高线，左右对称"""
    rng = np.random.default_rng(seed)
    n = 161
    x = np.linspace(0, W / 2, n)
    z = sum(rng.uniform(.5, 1) * np.sin(x / W * 2 * math.pi * k * rng.uniform(.9, 1.4) + rng.uniform(0, 6.28)) / k for k in (1.2, 2.3, 4.1, 7.3))
    z = gaussian_filter1d((z - z.min()) / (z.max() - z.min()), 3)
    z *= 1 - .82 * (x / (W / 2)) ** 1.6                     # 越靠中轴越低，把天空让给宫殿
    out = []
    for k in range(rows):
        t = k / rows
        zz = gaussian_filter1d(z, 1 + 12 * t) * (1 - t * .75)
        y = base - amp * zz + k * gap
        xs = np.concatenate([x, W - x[::-1][1:]]); ys = np.concatenate([y, y[::-1][1:]])
        out.append(path(poly(zip(xs, ys)), c, 1 if k == 0 else .7, f(o * (1 - t) ** 1.2 * 100) if False else round(o * (1 - t) ** 1.2, 3)))
    return "".join(out)


def cloud(x, y, s, d=1, o=1.0):
    """线描祥云，卷头与 Stitch 稿标题旁的云纹同一画法"""
    return (f'<g transform="translate({f(x)} {f(y)}) scale({s * d} {s})" opacity="{o}"><path d="M-230 40H-64C-92 40 -96 10 -66 8C-70 -20 -28 -30 -14 -8C-4 -40 48 -38 52 -6C76 -20 104 2 90 24C112 22 118 40 100 40H260" fill="#F4F5F0" fill-opacity=".9" stroke="none"/>'
            f'<path d="M-230 40H-64C-92 40 -96 10 -66 8C-50 8 -46 26 -58 28C-67 29 -69 18 -61 18M-66 8C-70 -20 -28 -30 -14 -8C-10 8 -32 14 -36 2C-38 -6 -28 -9 -25 -3M-14 -8C-4 -40 48 -38 52 -6C54 14 24 18 20 2C18 -10 34 -13 36 -4M52 -6C76 -20 104 2 90 24C82 32 68 24 73 16M90 24C112 22 118 40 100 40H260M-150 50H180M-60 59H90" fill="none" stroke="{GOLD}" stroke-width="{f(1.2 / s)}" stroke-linecap="round"/></g>')


def lantern(x, y, s, cord):
    """小红灯笼：画面里仅有的实色"""
    return (f'<path d="M{f(x)} {f(y - cord)}V{f(y)}" stroke="{GOLD}" stroke-width=".9"/><g transform="translate({f(x)} {f(y)}) scale({s})"><ellipse cx="0" cy="11" rx="12" ry="10" fill="#B23A2E"/><path d="M0 1C-9 1 -9 21 0 21M0 1C9 1 9 21 0 21M0 1V21" fill="none" stroke="#F3D89A" stroke-width=".7" opacity=".8"/><path d="M-5 1H5M-5 21H5" stroke="{GOLD}" stroke-width="2.4"/><path d="M0 22V36M-2 24V33M2 24V33" stroke="{RED}" stroke-width=".9"/></g>')


def palace():
    random.seed(11)
    W, H, cx, base = 1920, 1080, 960, 640
    water = base + 96
    defs = ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#DCE7E3"/><stop offset=".45" stop-color="#EDF1EC"/><stop offset=".68" stop-color="#F3F4EE"/><stop offset="1" stop-color="#F7F4EE"/></linearGradient>'
            '<radialGradient id="sun"><stop offset="0" stop-color="#FFFDF6"/><stop offset=".7" stop-color="#FFFDF6" stop-opacity=".85"/><stop offset="1" stop-color="#FFFDF6" stop-opacity=".35"/></radialGradient>'
            '<linearGradient id="door" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE9B0"/><stop offset="1" stop-color="#FFF9E6"/></linearGradient>'
            '<radialGradient id="mist"><stop offset="0" stop-color="#F7F6F0"/><stop offset=".5" stop-color="#F7F6F0" stop-opacity=".75"/><stop offset="1" stop-color="#F7F6F0" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="rf" gradientUnits="userSpaceOnUse" x1="0" y1="{water}" x2="0" y2="{water + 250}"><stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="m"><rect x="0" y="{water}" width="{W}" height="300" fill="url(#rf)"/></mask>'
            '<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE9B0" stop-opacity=".75"/><stop offset="1" stop-color="#FFE9B0" stop-opacity="0"/></linearGradient></defs>')
    o = [defs, f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    o.append(f'<circle cx="{cx}" cy="330" r="268" fill="url(#sun)"/><circle cx="{cx}" cy="330" r="268" fill="none" stroke="{GOLD}" stroke-width=".9" opacity=".55"/><circle cx="{cx}" cy="330" r="278" fill="none" stroke="{GOLD}" stroke-width=".6" opacity=".35"/>')
    o.append(ridge_lines(W, 560, 330, 22, 11, 4, JADE, .42))
    o.append(ridge_lines(W, 640, 210, 18, 9, 9, JADE, .5))
    body = []
    for d in (-1, 1):
        body.append(side_hall(cx + d * 800, base - 34, .78, .55))
        body.append(side_hall(cx + d * 560, base - 8, 1.0, .85))
        body.append(tower(cx + d * 706, base + 30, .86, .7))
        # 连廊
        body.append(path(f"M{f(cx + d * 345)} {f(base - 52)}H{f(cx + d * 445)}M{f(cx + d * 345)} {f(base - 46)}H{f(cx + d * 445)}" + "".join(f"M{f(cx + d * (350 + i * 13))} {f(base - 46)}V{f(base + 2)}" for i in range(8)), GOLD, .8, .7))
    body.append(main_hall(cx, base))
    for d in (-1, 1):
        for x, y in ((188, -108), (92, -108), (286, -108)): body.append(lantern(cx + d * x, base + y, .82, 12))
    hall = "".join(body)
    o.append(hall)
    # 生成中：屋脊上方散开的像素
    for d in (-1, 1):
        for _ in range(70):
            t = random.random() ** 1.6
            x = random.uniform(120, 400) + t * 90; y = base - 330 - t * 250 + (x - 200) * .3
            q = random.choice((2.4, 3.2, 4.4)); o.append(f'<rect x="{f(cx + d * x)}" y="{f(y)}" width="{q}" height="{q}" fill="{random.choice((GOLD, GOLD, JADE))}" opacity="{round((1 - t) * .62, 2)}"/>')
    # 倒影与水纹
    o.append(f'<rect x="0" y="{water}" width="{W}" height="{H - water}" fill="#F0F3EE" opacity=".72"/><g mask="url(#m)"><g transform="translate(0 {2 * water}) scale(1 -1)">{hall}</g></g>')
    o.append(f'<path d="M{cx - 26} {water}H{cx + 26}L{cx + 70} {H}H{cx - 70}Z" fill="url(#beam)"/>')
    rip = []
    for i in range(24):
        y = water + 6 + i ** 1.45 * 3.2
        for _ in range(4):
            a = random.uniform(0, 900); ln = random.uniform(60, 240)
            rip.append(f"M{f(a)} {f(y)}h{f(ln)}M{f(W - a)} {f(y)}h{f(-ln)}")
    o.append(path("".join(rip), JADE, .8, .28))
    for x, y, rx, ry in ((330, water - 4, 520, 60), (1590, water - 4, 520, 60), (cx, water + 14, 620, 34), (60, 560, 330, 70), (1860, 560, 330, 70)):
        o.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#mist)"/>')
    for d in (-1, 1):
        o += [cloud(cx + d * 660, water + 2, 1.05, d), cloud(cx + d * 850, water - 92, .8, d, .8), cloud(cx + d * 430, water + 46, .62, d, .9), cloud(cx + d * 620, 250, .62, d, .7)]
    o.append(f'<rect y="{H - 150}" width="{W}" height="150" fill="url(#fade)"/>')
    s = "".join(o).replace('<linearGradient id="beam"', '<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F7F4EE" stop-opacity="0"/><stop offset="1" stop-color="#F7F4EE"/></linearGradient><linearGradient id="beam"')
    (OUT / "palace.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" stroke-linejoin="round">{s}</svg>', encoding="utf8")


# ---------------------------------------------------------------- 三羊
def spline(pts, n=10, closed=True):
    P = np.array(pts, float); N = len(P); out = []
    for i in range(N if closed else N - 1):
        a, b, c, d = (P[(i - 1) % N], P[i], P[(i + 1) % N], P[(i + 2) % N]) if closed else (P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, N - 1)])
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: out.append(P[-1])
    return np.array(out)


def horn(center, w0):
    c = spline(center, 14, False); t = np.gradient(c, axis=0); nrm = np.stack([-t[:, 1], t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None]
    w = w0 * (1 - np.linspace(0, 1, len(c)) ** 1.3)[:, None] + .6
    return np.concatenate([c + nrm * w, (c - nrm * w)[::-1]]), c, nrm, w


BODY = [(352, 116), (343, 100), (322, 84), (305, 76), (290, 80), (276, 96), (262, 122), (246, 146), (222, 158), (180, 161), (140, 160), (108, 164), (88, 172), (74, 168), (66, 178), (72, 190), (80, 196),
        (78, 220), (84, 244), (82, 262), (72, 284), (70, 298), (78, 322), (80, 352), (76, 372), (74, 380), (93, 380), (94, 352), (92, 322), (90, 302), (100, 284), (118, 262), (132, 246),
        (164, 252), (196, 252), (222, 242), (232, 254), (236, 284), (237, 302), (236, 330), (236, 362), (234, 380), (253, 380), (253, 350), (253, 318), (255, 300), (258, 270), (266, 240), (280, 214), (290, 188), (296, 162), (304, 146), (318, 140), (334, 138), (348, 132)]
LEG_B = [(118, 238), (112, 268), (104, 290), (106, 316), (112, 346), (112, 374), (110, 380), (127, 380), (128, 350), (124, 318), (122, 298), (136, 272), (146, 246)]
LEG_F = [(250, 236), (262, 262), (272, 288), (282, 304), (276, 326), (266, 350), (262, 358), (276, 364), (286, 342), (298, 312), (299, 300), (290, 282), (282, 252), (276, 226)]
HORN = [(300, 80), (297, 52), (280, 26), (252, 10), (220, 8), (194, 20), (178, 42)]
HORN2 = [(308, 80), (309, 54), (297, 28), (272, 8), (240, 0), (210, 4), (188, 18)]
EAR = [(290, 88), (272, 84), (256, 90), (246, 100), (262, 104), (280, 100)]
BEARD = [(312, 140), (309, 158), (314, 178), (320, 162), (326, 140)]


def relief(shape, gap, depth, res=2, angle=0.0):
    """把剪影变成浮雕：一族平行线遇到形体就鼓起来"""
    minx, miny, maxx, maxy = shape.bounds
    pad = 6; w, h = int((maxx - minx + 2 * pad) * res), int((maxy - miny + 2 * pad) * res)
    from PIL import Image, ImageDraw
    im = Image.new("L", (w, h)); dr = ImageDraw.Draw(im)
    geoms = shape.geoms if hasattr(shape, "geoms") else [shape]
    for g in geoms: dr.polygon([((x - minx + pad) * res, (y - miny + pad) * res) for x, y in g.exterior.coords], fill=255)
    mask = np.array(im) > 0
    dist = distance_transform_edt(mask) / res
    z = np.sqrt(np.clip(dist, 0, 40)) * depth
    z = gaussian_filter(z, 2.2 * res)
    out = []
    for yy in np.arange(miny - 2, maxy + depth * 8, gap):
        run = []
        for px in range(0, w, 3):
            x = px / res + minx - pad
            y0 = yy + angle * (x - minx)
            py = int((y0 - miny + pad) * res)
            # 找到鼓起后的位置是否仍在形体内
            if not 0 <= py < h:
                if len(run) > 2: out.append(run)
                run = []; continue
            y = y0 - z[py, px]; qy = int((y - miny + pad) * res)
            if 0 <= qy < h and mask[qy, px]: run.append((x, y))
            else:
                if len(run) > 2: out.append(run)
                run = []
        if len(run) > 2: out.append(run)
    return out


def goat(line=GOLD, accent=JADE, bg="#EEF2ED"):
    main = Polygon(spline(BODY)).buffer(0)
    far = [Polygon(spline(p)).buffer(0) for p in (LEG_B, LEG_F)]
    o = []
    for p in far:
        ring = poly(p.exterior.coords)
        o.append(f'<path d="{ring}Z" fill="{bg}"/>' + path(ring + "Z", line, .8, .5) + path("".join(poly(r) for r in relief(p, 3.6, .5)), line, .5, .42))
    for k, (h, w0) in enumerate(((HORN2, 6.5), (HORN, 8))):
        ring, c, n, w = horn(h, w0)
        o.append(f'<path d="{poly(ring)}Z" fill="{bg}" stroke="{line}" stroke-width="1.1" opacity="{.6 if k == 0 else 1}"/>')
        o.append(path("".join(f"M{f(c[i][0] + n[i][0] * w[i][0])} {f(c[i][1] + n[i][1] * w[i][0])}L{f(c[i + 1][0] - n[i][0] * w[i][0])} {f(c[i + 1][1] - n[i][1] * w[i][0])}" for i in range(2, len(c) - 4, 3)), line, .7, .5 if k == 0 else .85))
    ring = poly(main.exterior.coords)
    o.append(f'<path d="{ring}Z" fill="{bg}"/>')
    o.append(path("".join(poly(r) for r in relief(main, 4.0, 2.1, angle=-.05)), line, .62, .8))
    o.append(path(ring + "Z", line, 1.3))
    for p in (BEARD, EAR): o.append(f'<path d="{poly(spline(p))}Z" fill="{bg}" stroke="{line}" stroke-width="1"/>')
    o.append(path("M312 141L315 172M318 141L317 166", line, .6, .7))
    o.append(f'<ellipse cx="318" cy="102" rx="3.2" ry="2.5" fill="{accent}"/><path d="M311 100Q318 94 326 101" fill="none" stroke="{line}" stroke-width="1"/><path d="M346 118Q342 120 341 124M332 131Q342 130 349 126" fill="none" stroke="{line}" stroke-width=".9"/>')
    return "".join(o)


def goats():
    random.seed(5)
    W, H = 1920, 760
    defs = ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F7F4EE"/><stop offset=".5" stop-color="#EDF1EC"/><stop offset="1" stop-color="#DCE7E3"/></linearGradient>'
            '<radialGradient id="mist"><stop offset="0" stop-color="#F4F5F0"/><stop offset=".5" stop-color="#F4F5F0" stop-opacity=".75"/><stop offset="1" stop-color="#F4F5F0" stop-opacity="0"/></radialGradient></defs>')
    o = [defs, f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    o.append(ridge_lines(W, 560, 260, 18, 10, 21, JADE, .4))
    # 近处的坡：等高线
    def hill(base, amp, rows, gap, op):
        x = np.linspace(0, W, 241); z = np.exp(-((x - W / 2) / 420) ** 2) * amp + np.exp(-((x - 260) / 260) ** 2) * amp * .34 + np.exp(-((x - W + 260) / 260) ** 2) * amp * .34
        out = [f'<path d="{poly([(0, H)] + list(zip(x, base - z)) + [(W, H)])}Z" fill="#EEF2ED"/>']
        for k in range(rows):
            t = k / rows; out.append(path(poly(zip(x, base - z * (1 - t * .8) + k * gap)), GOLD if k % 5 == 0 else JADE, .8, round(op * (1 - t * .75), 3)))
        return "".join(out)
    o.append(hill(690, 120, 22, 9, .55))
    g = goat()
    put = lambda x, y, s, d: f'<g transform="translate({f(x)} {f(y)}) scale({s * d} {s}) translate(-205 -380)">{g}</g>'
    o += [put(560, 652, .74, 1), put(1360, 652, .74, -1), put(960, 574, 1.08, 1)]
    for d in (-1, 1):
        o += [cloud(960 + d * 700, 560, .95, d), cloud(960 + d * 250, 700, .7, d, .9), cloud(960 + d * 820, 300, .6, d, .6)]
    o.append(f'<ellipse cx="960" cy="752" rx="1100" ry="70" fill="url(#mist)"/>')
    (OUT / "goats.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" stroke-linejoin="round">{"".join(o)}</svg>', encoding="utf8")


# ---------------------------------------------------------------- 横幅与小件
def svg(name, w, h, body, defs=""):
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" stroke-linejoin="round" stroke-linecap="round">{defs}{body}</svg>', encoding="utf8")


def band():
    W, H = 1920, 420
    defs = ('<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#F3F4EE"/><stop offset="1" stop-color="#E2EAE6"/></linearGradient>'
            '<linearGradient id="v" x1="0" x2="1"><stop offset=".12" stop-color="#F3F4EE"/><stop offset=".55" stop-color="#F3F4EE" stop-opacity="0"/></linearGradient></defs>')
    o = [f'<rect width="{W}" height="{H}" fill="url(#g)"/>', ridge_lines(W, 330, 230, 18, 10, 4, JADE, .5), side_hall(1380, 352, 1.35, 1), tower(1620, 372, 1.0, .8), tower(1150, 372, .8, .6),
         f'<rect y="352" width="{W}" height="80" fill="#E9EEEA"/>', cloud(1380, 356, 1.1), cloud(1700, 368, .8, -1), cloud(1080, 374, .7), cloud(1760, 90, .6, -1, .7), f'<rect width="{W}" height="{H}" fill="url(#v)"/>']
    svg("band.svg", W, H, "".join(o), defs)


def small():
    # 侧边灯笼已改由 tools/build_lantern.py 生成 assets/kv/lantern.svg
    # 奖项标：两枝瑞草托起一角飞檐
    o = []
    for d in (-1, 1):
        pts = [(32 + d * 26 * math.cos(a), 24 + 21 * math.sin(a)) for a in np.linspace(1.35, -.75, 24)]
        o.append(path(poly(pts), GOLD, 1.1))
        for i in range(2, 24, 4):
            x, y = pts[i]; a = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
            for q in (-.75, .75):
                tx, ty = x + 7 * math.cos(a + q), y + 7 * math.sin(a + q)
                o.append(path(f"M{f(x)} {f(y)}Q{f(x + 5 * math.cos(a + q * 1.7))} {f(y + 5 * math.sin(a + q * 1.7))} {f(tx)} {f(ty)}Q{f(x + 5 * math.cos(a + q * .3))} {f(y + 5 * math.sin(a + q * .3))} {f(x)} {f(y)}", GOLD, .8))
    o += [path("M25 18H39M25 18C21 22 17 24 13.5 23.5M39 18C43 22 47 24 50.5 23.5M18 25H46", GOLD, 1.2), path("M25 18c-2 0 -3 -2 -2 -3M39 18c2 0 3 -2 2 -3", RED, 1.1), path("M23 25V34M32 25V34M41 25V34M20 34H44", RED, 1)]
    svg("laurel.svg", 64, 48, "".join(o))
    svg("icon.svg", 32, 32, '<rect width="32" height="32" rx="4" fill="#9E2A22"/>' + path("M10 10H22M10 10C7 13.5 5 14.5 3.5 14M22 10C25 13.5 27 14.5 28.5 14M6 16H26M9 16V25M16 16V25M23 16V25M6 25H26", "#F7F4EE", 1.6))


if __name__ == "__main__":
    palace(); goats(); band(); small()
    for p in sorted(OUT.glob("*.svg")): print(p.name, p.stat().st_size // 1024, "KB")
