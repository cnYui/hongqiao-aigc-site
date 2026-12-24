"""生成 assets/arch 下的古建 SVG。改配色或比例后运行：python tools/build_arch.py"""
from pathlib import Path
import math
OUT = Path(__file__).resolve().parent.parent / "assets" / "arch"
f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")

# 瓦色：gold 黄琉璃（主殿、主办方） green 绿琉璃（赛道、机构） slate 黛瓦（平台、社区）
GLAZE = {
  "gold":  dict(t=("#A5631A", "#E9A63C", "#FFDE94", "#DB9330", "#8F5214"), base="#8A5216", line="#7A4812", hip=("#EDB24C", "#FFE7AE"), drip=("#4C8C6F", "#2A5E4B")),
  "green": dict(t=("#34675A", "#6FA593", "#B4D6C6", "#5B9482", "#2C594E"), base="#2F5E53", line="#264E45", hip=("#86B8A5", "#D6EBDF"), drip=("#D9A850", "#8A5F20")),
  "slate": dict(t=("#5F6C70", "#93A0A2", "#C9D2D1", "#818E91", "#536064"), base="#566366", line="#465154", hip=("#A4B0B1", "#E0E6E4"), drip=("#8FA5A0", "#5F7570")),
}
G = GLAZE["gold"]
def defs():
    t = G["t"]
    return f'''<defs>
<linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="{t[0]}"/><stop offset=".3" stop-color="{t[1]}"/><stop offset=".48" stop-color="{t[2]}"/><stop offset=".7" stop-color="{t[3]}"/><stop offset="1" stop-color="{t[4]}"/></linearGradient>
<linearGradient id="sh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t[4]}" stop-opacity=".5"/><stop offset=".5" stop-color="{t[4]}" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity=".14"/></linearGradient>
<linearGradient id="r" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t[2]}"/><stop offset=".45" stop-color="{t[1]}"/><stop offset="1" stop-color="{t[0]}"/></linearGradient>
</defs>'''

def chiwen(x, y, s, d):
    """鸱吻：龙口吞脊、尾部上卷。d=1 朝右吞脊（放在左端）"""
    return (f'<g transform="translate({f(x)} {f(y)}) scale({f(s*d*100)} {f(s*100)}) scale(.01)">'
      f'<path d="M-9 14V-14C-9 -27 -2 -34 7 -35C15 -36 20 -30 18 -24C16 -19 10 -19 9 -23C5 -20 6 -14 10 -11C17 -9 24 -5 27 1L20 3L26 7L19 9V14Z" fill="url(#r)" stroke="{G["line"]}" stroke-width="1.4" stroke-linejoin="round"/>'
      f'<path d="M-5 -20L-13 -25L-8 -15M-6 -9L-14 -12L-9 -3M1 -27C-2 -20 -1 -12 4 -7" fill="none" stroke="{G["line"]}" stroke-width="1.6" stroke-linecap="round"/>'
      f'<circle cx="12" cy="-4" r="2.4" fill="#2A1405"/><path d="M-3 4H12M-3 9H12" stroke="{G["line"]}" stroke-width="1.2"/></g>')

def beast(x, y, s, d):
    """蹲坐的脊兽，面朝檐角"""
    return (f'<path transform="translate({f(x)} {f(y)}) scale({f(s*d*10)} {f(s*10)}) scale(.1)" '
      f'd="M-5 1C-7 -5 -5 -10 -1 -12L-2 -17L1 -15L4 -18L5 -14L9 -12L8 -9L5 -9C5 -6 6 -3 6 1Z" fill="{G["t"][3]}" stroke="{G["line"]}" stroke-width="1" stroke-linejoin="round"/>')

def roof(cx, top, eave, ridge, half, kind, pitch, lift, beasts=5, orn=1.0, drop=.5, cap=True):
    """kind: wudian 庑殿 | xieshan 歇山 | yingshan 硬山 | skirt 下檐。half=檐口半宽 ridge=正脊半长"""
    H = eave - top
    flat = kind == "yingshan"
    def ey(x):
        t = abs(x - cx) / half
        return eave - (0 if flat else lift * max(0, (t - .42) / .58) ** 3)
    tip = ey(cx + half)
    start = top + (H * drop if kind == "xieshan" else 0)
    def hip(x):
        u = min(1, max(0, (abs(x - cx) - ridge) / (half - ridge))) if half > ridge else 0
        return start + (eave - lift * .48 - start) * (1 - (1 - u) ** 1.8) - lift * .52 * max(0, (u - .62) / .38) ** 2
    def ty(x): return top if abs(x - cx) <= ridge or flat else hip(x)
    o = []
    n = round(2 * half / pitch); p = 2 * half / n
    # 底瓦
    xs = [cx - half + 2 * half * i / 120 for i in range(121)]
    up = [(x, ty(x)) for x in xs]
    if not flat:
        up = [q for q in up if q[0] < cx - ridge] + [(cx-ridge, hip(cx-ridge)), (cx-ridge, top), (cx+ridge, top), (cx+ridge, hip(cx+ridge))] + [q for q in up if q[0] > cx + ridge]
    dn = [(x, ey(x)) for x in reversed(xs)]
    shape = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in up + dn) + "Z"
    o.append(f'<path d="{shape}" fill="{G["base"]}"/>')
    # 筒瓦、瓦当、滴水
    tiles, joints, dang, drip = [], [], [], []
    w = p * .62
    for i in range(n):
        x = cx - half + p * (i + .5)
        y0, y1 = ty(x), ey(x)
        if y1 - y0 > 2: tiles.append(f'<rect x="{f(x-w/2)}" y="{f(y0)}" width="{f(w)}" height="{f(y1-y0)}" fill="url(#t)"/>')
        step = p * 1.25; y = y1 - step
        while y > y0 + 2:
            joints.append(f"M{f(x-w/2)} {f(y)}q{f(w/2)} {f(w*.28)} {f(w)} 0"); y -= step
        dang.append((x, y1))
        if i: 
            xd = x - p / 2; yd = ey(xd)
            drip.append(f"M{f(xd-p*.34)} {f(yd-1)}h{f(p*.68)}q{f(-p*.04)} {f(p*.42)} {f(-p*.34)} {f(p*.62)}q{f(-p*.3)} {f(-p*.2)} {f(-p*.34)} {f(-p*.62)}Z")
    o += tiles
    o.append(f'<path d="{"".join(joints)}" fill="none" stroke="{G["line"]}" stroke-width="{f(max(.6,p*.07))}" opacity=".6"/>')
    o.append(f'<path d="{shape}" fill="url(#sh)"/>')
    o.append(f'<path d="{"".join(drip)}" fill="{G["drip"][0]}" stroke="{G["drip"][1]}" stroke-width=".7"/>')
    for x, y in dang:
        o.append(f'<circle cx="{f(x)}" cy="{f(y+p*.06)}" r="{f(p*.36)}" fill="{G["hip"][0]}" stroke="{G["line"]}" stroke-width="{f(p*.07)}"/><circle cx="{f(x)}" cy="{f(y+p*.06)}" r="{f(p*.14)}" fill="{G["t"][0]}"/>')
    # 斜脊 / 垂脊
    rw = 9 * orn
    for d in (-1, 1):
        if flat:
            x = cx + d * (half - rw * .6)
            o.append(f'<path d="M{f(x)} {f(top)}V{f(eave-2)}" stroke="{G["line"]}" stroke-width="{f(rw*1.25)}"/><path d="M{f(x)} {f(top)}V{f(eave-3)}" stroke="{G["hip"][0]}" stroke-width="{f(rw*.8)}"/>')
            o.append(beast(x, eave - H*.2, orn*.95, d)); continue
        pts = [(cx + d * (ridge + (half - ridge) * k / 30),) for k in range(31)]
        pts = [(q[0], hip(q[0])) for q in pts]
        line = "M" + "L".join(f"{f(a)} {f(b)}" for a, b in pts)
        if kind == "xieshan":
            o.append(f'<path d="M{f(cx+d*ridge)} {f(top)}V{f(start+2)}" stroke="{G["line"]}" stroke-width="{f(rw*1.3)}"/><path d="M{f(cx+d*ridge)} {f(top)}V{f(start+1)}" stroke="{G["hip"][0]}" stroke-width="{f(rw*.8)}"/>')
        o.append(f'<path d="{line}" fill="none" stroke="{G["line"]}" stroke-width="{f(rw*1.3)}" stroke-linecap="round"/><path d="{line}" fill="none" stroke="{G["hip"][0]}" stroke-width="{f(rw*.8)}" stroke-linecap="round"/><path d="{line}" fill="none" stroke="{G["hip"][1]}" stroke-width="{f(rw*.22)}" stroke-linecap="round" transform="translate(0 {f(-rw*.16)})"/>')
        ex, eyy = pts[-1]   # 檐角起翘的套兽
        o.append(f'<path d="M{f(ex-d*4*orn)} {f(eyy-5*orn)}q{f(d*11*orn)} {f(-1*orn)} {f(d*15*orn)} {f(-12*orn)}q{f(d*5*orn)} {f(12*orn)} {f(-d*5*orn)} {f(20*orn)}q{f(-d*6*orn)} {f(3*orn)} {f(-d*10*orn)} 0Z" fill="{G["drip"][0]}" stroke="{G["drip"][1]}" stroke-width="1"/>')
        bx, by = ex - d * 5 * orn, eyy + 9 * orn
        o.append(f'<path d="M{f(bx)} {f(by)}v{f(9*orn)}" stroke="{G["line"]}" stroke-width="{f(1.2*orn)}"/><path d="M{f(bx-2.4*orn)} {f(by+9*orn)}h{f(4.8*orn)}l{f(2.4*orn)} {f(11*orn)}q{f(-4.8*orn)} {f(2.6*orn)} {f(-9.6*orn)} 0Z" fill="#C99B45" stroke="#7A5C28" stroke-width="{f(.8*orn)}"/><path d="M{f(bx)} {f(by+21*orn)}v{f(6*orn)}" stroke="#9E2A22" stroke-width="{f(2*orn)}"/>')
        for k in range(beasts):
            bx = cx + d * (half - (half - ridge) * .07 - k * max((half - ridge) * .115, 19 * orn))
            o.append(beast(bx, hip(bx) - rw * .55, orn * (1 if k else 1.12), d))
    # 正脊
    if cap:
        rh = 13 * orn; e = ridge if not flat else half
        o.append(f'<rect x="{f(cx-e)}" y="{f(top-rh)}" width="{f(2*e)}" height="{f(rh*1.25)}" fill="url(#r)" stroke="{G["line"]}" stroke-width="1"/><path d="M{f(cx-e)} {f(top-rh*.62)}H{f(cx+e)}M{f(cx-e)} {f(top-rh*.12)}H{f(cx+e)}" stroke="{G["drip"][0]}" stroke-width="{f(1.8*orn)}"/>')
        o.append(chiwen(cx - e, top - rh * .25, orn * 1.15, 1)); o.append(chiwen(cx + e, top - rh * .25, orn * 1.15, -1))
    else:
        o.append(f'<rect x="{f(cx-ridge)}" y="{f(top-5*orn)}" width="{f(2*ridge)}" height="{f(9*orn)}" fill="url(#r)" stroke="{G["line"]}" stroke-width="1"/>')
    return "".join(o)

def dougong(cx, y, half, h, n):
    """檐下：椽头、斗拱、额枋彩画"""
    o = [f'<rect x="{f(cx-half)}" y="{f(y)}" width="{f(2*half)}" height="{f(h)}" fill="#34524E"/>']
    r = h * .16; m = round(2 * half / (r * 1.9)); g = 2 * half / m
    for i in range(m):
        o.append(f'<rect x="{f(cx-half+g*(i+.18))}" y="{f(y+h*.04)}" width="{f(g*.64)}" height="{f(r)}" fill="#5E9780"/>')
    by, bh = y + h * .26, h * .42
    for i in range(n):
        x = cx - half + 2 * half * (i + .5) / n; u = min(half / n * .92, bh * 1.1)
        a, b = ("#4F7F9E", "#5E9780") if i % 2 else ("#5E9780", "#4F7F9E")
        o.append(f'<g stroke="#E9C46A" stroke-width="{f(h*.018)}"><path d="M{f(x-u)} {f(by)}h{f(2*u)}v{f(bh*.2)}q{f(-u*.1)} {f(bh*.2)} {f(-u*.4)} {f(bh*.2)}h{f(-u*1.2)}q{f(-u*.3)} 0 {f(-u*.4)} {f(-bh*.2)}Z" fill="{a}"/><path d="M{f(x-u*.6)} {f(by+bh*.42)}h{f(1.2*u)}v{f(bh*.14)}q{f(-u*.1)} {f(bh*.18)} {f(-u*.35)} {f(bh*.18)}h{f(-u*.5)}q{f(-u*.25)} 0 {f(-u*.35)} {f(-bh*.18)}Z" fill="{b}"/><rect x="{f(x-u*.24)}" y="{f(by+bh*.74)}" width="{f(u*.48)}" height="{f(bh*.26)}" fill="#B5463A"/></g>')
    ay, ah = y + h * .7, h * .3
    o.append(f'<rect x="{f(cx-half)}" y="{f(ay)}" width="{f(2*half)}" height="{f(ah)}" fill="#3C6A84"/>')
    k = max(3, round(half * 2 / (ah * 7)) | 1); s = 2 * half / k
    for i in range(k):
        x = cx - half + s * (i + .5); c = "#B5463A" if i % 2 == k // 2 % 2 else "#4C8873"
        o.append(f'<path d="M{f(x-s*.36)} {f(ay+ah/2)}L{f(x-s*.28)} {f(ay+ah*.16)}H{f(x+s*.28)}L{f(x+s*.36)} {f(ay+ah/2)}L{f(x+s*.28)} {f(ay+ah*.84)}H{f(x-s*.28)}Z" fill="{c}" stroke="#E9C46A" stroke-width="{f(ah*.07)}"/><path d="M{f(x-s*.16)} {f(ay+ah/2)}q{f(s*.04)} {f(-ah*.3)} {f(s*.08)} 0t{f(s*.08)} 0t{f(s*.08)} 0t{f(s*.08)} 0" fill="none" stroke="#F6D27A" stroke-width="{f(ah*.08)}"/>')
    o.append(f'<path d="M{f(cx-half)} {f(ay)}H{f(cx+half)}M{f(cx-half)} {f(y+h-1)}H{f(cx+half)}" stroke="#E9C46A" stroke-width="{f(h*.03)}"/>')
    return "".join(o)

def shadow(cx, y, half, h):
    return f'<rect x="{f(cx-half)}" y="{f(y)}" width="{f(2*half)}" height="{f(h)}" fill="#140A04" opacity=".38"/>'

def save(name, w, h, *parts, y0=0):
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {y0} {w} {h}" width="{w}" height="{h}">{defs()}{"".join(parts)}</svg>', encoding="utf8")
    print(name, len("".join(parts)) // 1024, "KB")

# 首屏：重檐庑殿顶
save("roof-hero.svg", 1400, 492,
  dougong(700, 186, 440, 62, 22), shadow(700, 186, 440, 14),
  dougong(700, 396, 560, 74, 26), shadow(700, 396, 560, 18),
  roof(700, 262, 398, 462, 682, "skirt", 19, 66, 5, 1.15, cap=False),
  roof(700, 48, 188, 290, 560, "wudian", 19, 62, 7, 1.3), y0=-22)
# 主办方：重檐庑殿顶（矮一些）
save("roof-host.svg", 1200, 312,
  dougong(600, 124, 430, 40, 26), shadow(600, 124, 430, 9),
  dougong(600, 250, 540, 50, 30), shadow(600, 250, 540, 12),
  roof(600, 172, 252, 450, 590, "skirt", 15, 38, 4, .85, cap=False),
  roof(600, 40, 126, 330, 510, "wudian", 15, 38, 6, 1), y0=-12)
# 赛道与机构：歇山顶
G = GLAZE["green"]
save("roof-xieshan.svg", 480, 190,
  dougong(240, 142, 196, 48, 11), shadow(240, 142, 196, 10),
  roof(240, 42, 144, 128, 228, "xieshan", 14, 40, 3, .95, drop=.4))
# 平台与社区：硬山顶
G = GLAZE["slate"]
save("roof-yingshan.svg", 480, 104,
  dougong(240, 78, 206, 26, 17), shadow(240, 78, 206, 6),
  roof(240, 34, 80, 218, 218, "yingshan", 14, 0, 0, .72))
# 宫墙墙帽，可横向平铺
G = GLAZE["gold"]
def wall():
    o = [f'<rect width="480" height="64" fill="{G["base"]}"/>']
    for i in range(24):
        x = 20 * i + 10
        o.append(f'<rect x="{x-6.2}" y="14" width="12.4" height="46" fill="url(#t)"/><path d="M{x-6.2} 46q6.2 3.5 12.4 0M{x-6.2} 31q6.2 3.5 12.4 0" fill="none" stroke="{G["line"]}" opacity=".6"/>')
    o.append('<rect width="480" height="64" fill="url(#sh)"/><rect width="480" height="16" fill="url(#r)"/><path d="M0 5H480M0 11H480" stroke="#4C8C6F" stroke-width="1.6"/>')
    for i in range(24):
        x = 20 * i + 10
        for q in (x - 10,) + ((480,) if i == 23 else ()):
            o.append(f'<path d="M{q-6.8} 59h13.6q-1 8 -6.8 12.4q-5.8 -4 -6.8 -12.4Z" fill="{G["drip"][0]}" stroke="{G["drip"][1]}" stroke-width=".7"/>')
        o.append(f'<circle cx="{x}" cy="61" r="7.2" fill="{G["hip"][0]}" stroke="{G["line"]}" stroke-width="1.4"/><circle cx="{x}" cy="61" r="2.8" fill="{G["t"][0]}"/>')
    return "".join(o)
save("wall-cap.svg", 480, 74, wall())

# 四孔白石拱桥（虹桥）
def bridge():
    W = 1200; deck = lambda x: 150 - 96 * (1 - ((x - 600) / 600) ** 2)
    holes = [(162, 98), (450, 122), (750, 122), (1038, 98)]; base = 430
    def arch(cx, r, g=0):
        top = deck(cx) + 62 - g; R = r + g; k = min(R, base - top)
        return f"M{cx-R} {base}V{f(top+k)}A{R} {f(k)} 0 0 1 {cx+R} {f(top+k)}V{base}Z"
    d = "M0 150" + "".join(f"L{x} {f(deck(x))}" for x in range(0, 1201, 20)) + f"L1200 {base}H0Z"
    o = ['<defs><linearGradient id="st" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBF8F0"/><stop offset="1" stop-color="#D8D2C2"/></linearGradient><clipPath id="bc"><path d="'+d+'"/></clipPath><mask id="m"><rect width="1200" height="520" fill="#fff"/>' + "".join(f'<path d="{arch(c,r)}" fill="#000"/>' for c, r in holes) + '</mask></defs>']
    o.append(f'<g mask="url(#m)"><path d="{d}" fill="url(#st)"/><g clip-path="url(#bc)" stroke="#BDB49F" stroke-width="1.2" fill="none">')
    rows = []
    for j, y in enumerate(range(70, 431, 30)):
        rows.append(f"M0 {y}H1200" + "".join(f"M{x} {y}v30" for x in range(30 * (j % 2), 1201, 60)))
    o.append(f'<path d="{"".join(rows)}" opacity=".65"/></g>')
    for c, r in holes:
        o.append(f'<path d="{arch(c,r,20)}" fill="#EFE9DA" stroke="#A89E86" stroke-width="1.6"/>')
        top = deck(c) + 62; k = min(r, base - top)
        seg = []
        for a in range(0, 181, 12):
            q = math.radians(a); seg.append(f"M{f(c+r*math.cos(q))} {f(top+k-k*math.sin(q))}L{f(c+(r+20)*math.cos(q))} {f(top+k-(k+20)*math.sin(q))}")
        o.append(f'<path d="{"".join(seg)}" stroke="#A89E86" stroke-width="1.3"/>')
    o.append('</g>')
    for c, r in holes:   # 券洞内侧的厚度
        top = deck(c) + 62; k = min(r, base - top)
        o.append(f'<path d="M{c-r} {base}V{f(top+k)}A{r} {f(k)} 0 0 1 {c+r} {f(top+k)}V{base}" fill="none" stroke="#8E8570" stroke-width="3"/>')
        o.append(f'<g transform="translate({c} {f(top-9)})"><path d="M-13 -11H13L10 12Q0 18 -10 12Z" fill="#F7F2E6" stroke="#8E8570" stroke-width="1.5"/><path d="M-6 -3h3M3 -3h3M-5 5q5 4 10 0" stroke="#8E8570" stroke-width="1.6" fill="none"/></g>')
    # 栏杆
    rail = lambda off: "M" + "L".join(f"{x} {f(deck(x)-off)}" for x in range(0, 1201, 20))
    o.append(f'<path d="{rail(15)}" fill="none" stroke="#EDE7D8" stroke-width="30"/><path d="{rail(30)}" fill="none" stroke="#A89E86" stroke-width="2"/><path d="{rail(0)}" fill="none" stroke="#A89E86" stroke-width="3"/><path d="{rail(21)}" fill="none" stroke="#BDB49F" stroke-width="1.4"/>')
    for x in range(12, 1200, 49):
        y = deck(x); o.append(f'<rect x="{x-5}" y="{f(y-40)}" width="10" height="42" fill="#FBF8F0" stroke="#A89E86" stroke-width="1.3"/><path d="M{x-5} {f(y-40)}q-2 -9 5 -15q7 6 5 15Z" fill="#FBF8F0" stroke="#A89E86" stroke-width="1.3"/>')
    for a, b in ((0, 44), (580, 620), (1156, 1200), (292, 324), (876, 908)):   # 分水尖
        o.append(f'<path d="M{a} 430H{b}L{b-6} 452H{a+6}Z" fill="#CFC7B4"/>')
    return "".join(o)
(OUT / "bridge.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 455" width="1200" height="455">{bridge()}</svg>', encoding="utf8")

# 铺首衔环
(OUT / "knocker.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 76"><defs><radialGradient id="g" cx=".4" cy=".35"><stop offset="0" stop-color="#FFE9A8"/><stop offset=".55" stop-color="#D9A441"/><stop offset="1" stop-color="#8A5A16"/></radialGradient></defs><circle cx="30" cy="48" r="20" fill="none" stroke="#6B3F0B" stroke-width="8"/><circle cx="30" cy="48" r="20" fill="none" stroke="#E2A93C" stroke-width="5"/><path d="M30 3C40 3 44 8 50 6C50 14 53 18 53 26C53 39 43 46 30 46C17 46 7 39 7 26C7 18 10 14 10 6C16 8 20 3 30 3Z" fill="url(#g)" stroke="#6B3F0B" stroke-width="2"/><circle cx="21" cy="21" r="4" fill="#4A2806"/><circle cx="39" cy="21" r="4" fill="#4A2806"/><path d="M26 29h8l2 5h-12ZM18 38q12 6 24 0M14 13q7 -4 12 1M46 13q-7 -4 -12 1" fill="none" stroke="#4A2806" stroke-width="2.4" stroke-linecap="round"/></svg>', encoding="utf8")

# ---------- 空灵的部分：远处宫阙、金线配殿、祥云 ----------
def hall_outline(cx, base, s):
    """殿宇剪影：台基、屋身、重檐"""
    P = lambda x, y: f"{f(cx+x*s)} {f(base+y*s)}"
    def eave(y0, y1, r, h):
        return (f"M{P(-r,y0)}C{P(-r-(h-r)*.35,y0+(y1-y0)*.7)} {P(-h*.86,y1)} {P(-h,y1-12)}Q{P(-h*.8,y1+5)} {P(-h*.55,y1+5)}H{f(cx+h*.55*s)}Q{P(h*.8,y1+5)} {P(h,y1-12)}C{P(h*.86,y1)} {P(r+(h-r)*.35,y0+(y1-y0)*.7)} {P(r,y0)}Z")
    return [eave(-150, -104, 62, 128), f"M{P(-96,-99)}H{f(cx+96*s)}V{f(base-84*s)}H{f(cx-96*s)}Z", eave(-84, -54, 100, 158), f"M{P(-124,-49)}H{f(cx+124*s)}V{f(base)}H{f(cx-124*s)}Z"]
def far():
    o = ['<defs>' + "".join(f'<linearGradient id="f{i}" gradientUnits="userSpaceOnUse" x1="0" y1="{a}" x2="0" y2="{b}"><stop offset="0" stop-color="{c}" stop-opacity="{q}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>' for i, (a, b, c, q) in enumerate([(60, 420, "#9FB9B4", .38), (190, 470, "#86A59F", .42), (240, 560, "#6E918B", .5)])) + '</defs>']
    o.append('<path d="M0 330C90 250 150 180 230 190C300 198 330 110 420 90C500 72 540 190 620 200C700 208 740 130 800 130C860 130 900 208 980 200C1060 190 1100 72 1180 90C1270 110 1300 198 1370 190C1450 180 1510 250 1600 330V560H0Z" fill="url(#f0)"/>')
    for cx, s_ in ((330, .62), (1270, .62), (520, .5), (1080, .5)): o.append(f'<path d="{"".join(hall_outline(cx, 400, s_))}" fill="url(#f1)"/>')
    for cx, s_ in ((130, 1), (1470, 1)): o.append(f'<path d="{"".join(hall_outline(cx, 500, s_))}" fill="url(#f2)"/>')
    return "".join(o)
(OUT / "far-palace.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 560" width="1600" height="560">{far()}</svg>', encoding="utf8")

def line_hall():
    """金线勾勒的配殿：载入时逐笔画出"""
    d = hall_outline(330, 420, 2)
    P = lambda x, y: f"{f(330+x*2)} {f(420+y*2)}"
    ext = ["".join(f"M{P(x,-49)}V420" for x in (-124, -83, -41, 0, 41, 83, 124)), "".join(f"M{P(x*.9,-146)}L{P(x*1.5,-100)}" for x in range(-60, 61, 12)), "".join(f"M{P(x,-82)}L{P(x*1.22,-50)}" for x in range(-96, 97, 12)), f"M{P(-138,0)}H606V440H54ZM{P(-150,10)}H630V460H30Z",
      "".join(f"M{P(x,-40)}h60v80h-60ZM{P(x,-40)}l60 80m0 -80l-60 80" for x in (-120, -78, -37, 4, 45, 86))]
    css = "<style>path{fill:none;stroke:#B08D4C;stroke-width:1.3;stroke-linejoin:round;stroke-dasharray:1;animation:d 4.5s ease-in-out both}path:nth-of-type(n+5){stroke-width:.8;animation-delay:1.6s}@keyframes d{from{stroke-dashoffset:1}}@media(prefers-reduced-motion:reduce){path{animation:none}}</style>"
    return css + "".join(f'<path pathLength="1" d="{p}"/>' for p in d + ext)
(OUT / "line-hall.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 90 660 372" width="660" height="372">{line_hall()}</svg>', encoding="utf8")

def xiangyun(x, y, s, d=1):
    """祥云：如意云头加飘带"""
    return (f'<g transform="translate({x} {y}) scale({s*d} {s})"><path d="M-150 44C-110 44 -96 30 -62 34C-84 12 -58 -14 -34 -2C-34 -36 14 -46 28 -16C46 -34 82 -20 76 8C104 -2 124 26 102 42C130 40 170 46 214 44C170 56 60 58 0 58C-60 58 -110 54 -150 44Z" fill="url(#c)" stroke="#C9B07A" stroke-width="1.5" stroke-linejoin="round"/>'
      '<path d="M-34 -2C-20 4 -18 22 -32 24C-42 25 -44 12 -35 12M28 -16C40 -4 34 20 16 20C2 20 0 2 12 1C20 1 21 11 15 12M76 8C74 24 60 30 52 24C46 18 54 11 59 16M-62 34C-30 40 40 44 102 42" fill="none" stroke="#C9B07A" stroke-width="1.5" stroke-linecap="round"/></g>')
CD = '<defs><linearGradient id="c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#F3F1EA" stop-opacity=".82"/></linearGradient><radialGradient id="m"><stop offset="0" stop-color="#FBFAF6"/><stop offset=".55" stop-color="#FBFAF6" stop-opacity=".8"/><stop offset="1" stop-color="#FBFAF6" stop-opacity="0"/></radialGradient></defs>'
mist = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="url(#m)"/>' for x, y, a, b in ((200, 170, 420, 110), (1400, 170, 420, 110), (800, 210, 700, 90), (520, 150, 300, 70), (1080, 150, 300, 70)))
clouds = xiangyun(250, 120, 1.25) + xiangyun(1350, 120, 1.25, -1) + xiangyun(520, 178, .8) + xiangyun(1080, 178, .8, -1) + xiangyun(40, 185, .9) + xiangyun(1560, 185, .9, -1)
(OUT / "cloud-sea.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 300" width="1600" height="300">{CD}{mist}{clouds}</svg>', encoding="utf8")
(OUT / "cloud.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-160 -50 390 115" width="390" height="115">{CD}{xiangyun(0, 0, 1)}</svg>', encoding="utf8")

# 汉白玉台基（丹陛）：三层须弥座加望柱栏板
def terrace():
    o = ['<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFEFA"/><stop offset="1" stop-color="#E2DDD0"/></linearGradient></defs>']
    for k, (y, x0) in enumerate(((34, 110), (92, 50))):
        w = 1400 - 2 * x0
        o.append(f'<rect x="{x0}" y="{y-24}" width="{w}" height="22" fill="#F4F0E6" stroke="#CFC6B2"/><path d="M{x0} {y-13}H{x0+w}" stroke="#DCD4C2" stroke-width="2"/>')
        n = round(w / 50)
        for i in range(n + 1):
            x = x0 + w * i / n
            o.append(f'<path d="M{f(x-5)} {y}V{y-27}q-2 -6 5 -10q7 4 5 10V{y}Z" fill="#FFFEFA" stroke="#BDB39C"/>')
        o.append(f'<rect x="{x0-12}" y="{y-2}" width="{w+24}" height="8" fill="#FFFEFA" stroke="#CFC6B2"/><rect x="{x0-4}" y="{y+6}" width="{w+8}" height="34" fill="url(#s)" stroke="#CFC6B2"/>')
        o.append('<path d="' + "".join(f"M{f(x0+20+j*40)} {y+27}q10 -14 20 0t20 0" for j in range(int((w - 30) // 40))) + f'" fill="none" stroke="#CFC6B2" stroke-width="1.4"/>')
    o.append('<path d="M610 0H790L830 132H570Z" fill="url(#s)" stroke="#CFC6B2"/>' + "".join(f'<path d="M{f(610-40*i/11)} {12*i}H{f(790+40*i/11)}" stroke="#CFC6B2"/>' for i in range(1, 11)) + '<path d="M668 0H732L746 132H654Z" fill="#F8F5EC" stroke="#BDB39C"/><path d="M700 18c-18 8 -18 26 0 30s18 24 0 32s-16 22 0 34M676 30q10 -8 16 2M724 62q-10 -8 -16 2M672 96q10 -8 18 2" fill="none" stroke="#BDB39C" stroke-width="2"/>')
    return "".join(o)
(OUT / "terrace.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -8 1400 140" width="1400" height="140">{terrace()}</svg>', encoding="utf8")
