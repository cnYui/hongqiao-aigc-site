"""生成灯笼、中国结（assets/arch）和三条赛道的示意配图（assets/tracks）。运行：python tools/build_festive.py"""
from pathlib import Path
import math, random
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
ROOT = Path(__file__).resolve().parent.parent / "assets"
f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
font = instantiateVariableFont(TTFont("C:/Windows/Fonts/NotoSerifSC-VF.ttf"), {"wght": 900})
gs, cmap = font.getGlyphSet(), font.getBestCmap()
def glyph(ch, cx, cy, size, fill):
    """文字转成路径，不依赖字体"""
    p = SVGPathPen(gs); gs[cmap[ord(ch)]].draw(p); k = size / 1000
    return f'<path transform="translate({f(cx-500*k)} {f(cy+380*k)}) scale({k:.4f} {-k:.4f})" d="{p.getCommands()}" fill="{fill}"/>'

LD = '<radialGradient id="lg" cx=".5" cy=".5" r=".62"><stop offset="0" stop-color="#FF9A5A"/><stop offset=".45" stop-color="#DE3B2C"/><stop offset="1" stop-color="#9A1B17"/></radialGradient><linearGradient id="gd" x1="0" x2="1"><stop offset="0" stop-color="#9A6A1E"/><stop offset=".45" stop-color="#FBDD92"/><stop offset="1" stop-color="#A87422"/></linearGradient>'
def lantern(x, y, s, ch="", tassel=1):
    """x,y 为灯顶挂点"""
    o = f'<g transform="translate({x} {y}) scale({s})"><path d="M0 0V16" stroke="#A87422" stroke-width="3"/><ellipse cx="0" cy="72" rx="62" ry="50" fill="url(#lg)"/>'
    o += "".join(f'<path d="M0 22C{f(k*1.33)} 24 {f(k*1.33)} 120 0 122" fill="none" stroke="#7E1512" stroke-opacity=".55" stroke-width="1.5"/>' for k in (-62, -42, -20, 20, 42, 62))
    o += '<path d="M-38 42C-46 56 -48 78 -42 94" fill="none" stroke="#FFD9B0" stroke-opacity=".7" stroke-width="4" stroke-linecap="round"/><rect x="-26" y="14" width="52" height="12" rx="3" fill="url(#gd)" stroke="#8A5A16"/><rect x="-26" y="118" width="52" height="12" rx="3" fill="url(#gd)" stroke="#8A5A16"/>'
    if ch: o += glyph(ch, 0, 72, 52, "#FFE3A0")
    if tassel: o += '<path d="M0 130v12" stroke="#A87422" stroke-width="3"/><circle cx="0" cy="146" r="6" fill="url(#gd)"/>' + "".join(f'<path d="M{f(i*1.3)} 150Q{f(i*2.2)} 175 {f(i*2)} 206" stroke="{"#C8322A" if i%2 else "#E2584A"}" stroke-width="2.2" fill="none"/>' for i in range(-4, 5))
    return o + '</g>'
def svg(path, vb, body, defs=""):
    x, y, w, h = vb
    (ROOT / path).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w}" height="{h}"><defs>{LD}{defs}</defs>{body}</svg>', encoding="utf8"); print(path)
svg("arch/lantern.svg", (-70, 0, 140, 210), lantern(0, 0, 1))
svg("arch/lantern-fu.svg", (-70, 0, 140, 210), lantern(0, 0, 1, "福"))

# 中国结：盘长结
def knot():
    n, g = 6, 17; L = (n - 1) * g / 2; e = L + g * .5
    pos = [(-L + i * g) for i in range(n)]
    cord = lambda d: f'<path d="{d}" fill="none" stroke="#7A1410" stroke-width="10.5" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#CF3026" stroke-width="7.5" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#F2816C" stroke-width="1.8" stroke-linecap="round"/>'
    o = ""
    for i in range(0, n, 2):      # 两端的耳翼
        a, b = pos[i], pos[i+1]
        for d in (f"M{f(a)} {f(-e)}v-3a{g/2} {g*.95} 0 0 1 {g} 0v3", f"M{f(a)} {f(e)}v3a{g/2} {g*.95} 0 0 0 {g} 0v-3", f"M{f(-e)} {f(a)}h-3a{g*.95} {g/2} 0 0 0 0 {g}h3", f"M{f(e)} {f(a)}h3a{g*.95} {g/2} 0 0 1 0 {g}h-3"): o += cord(d)
    for p in pos: o += cord(f"M{f(p)} {f(-e)}V{f(e)}")
    for j, q in enumerate(pos):
        o += cord(f"M{f(-e)} {f(q)}H{f(e)}")
    for i, p in enumerate(pos):
        for j, q in enumerate(pos):
            if (i + j) % 2: o += cord(f"M{f(p)} {f(q-5)}V{f(q+5)}").replace('stroke-linecap="round"', '')
    top = -(e + 20) * math.sqrt(2) ; bot = -top
    t = f'<path d="M0 {f(top-74)}V{f(top)}" stroke="#7A1410" stroke-width="6"/><path d="M0 {f(top-74)}V{f(top)}" stroke="#CF3026" stroke-width="4"/><circle cx="0" cy="{f(top-12)}" r="11" fill="url(#gd)" stroke="#8A5A16"/>'
    for dx in (-1, 1): t += cord(f"M0 {f(top+10)}C{dx*34} {f(top-14)} {dx*52} {f(top+14)} {dx*18} {f(top+26)}")
    t += f'<g transform="rotate(45)">{o}</g><path d="M0 {f(bot-34)}v50" stroke="#CF3026" stroke-width="5"/><circle cx="0" cy="{f(bot+18)}" r="12" fill="#5E9780" stroke="#2A5E4B" stroke-width="1.5"/><circle cx="-3" cy="{f(bot+14)}" r="3.5" fill="#CDE7DA"/><rect x="-13" y="{f(bot+31)}" width="26" height="13" rx="3" fill="url(#gd)" stroke="#8A5A16"/>'
    t += "".join(f'<path d="M{f(i*2)} {f(bot+44)}Q{f(i*3.4)} {f(bot+90)} {f(i*3)} {f(bot+150)}" stroke="{"#A8201A" if i%2 else "#D8473A"}" stroke-width="3.2" fill="none"/>' for i in range(-6, 7))
    return t
svg("arch/knot.svg", (-115, -190, 230, 470), knot())
gold = knot()      # 红墙上用的金色版本
for a, c in (("#7A1410", "#7A4812"), ("#CF3026", "#E2AC4A"), ("#F2816C", "#FFEBB8"), ("#A8201A", "#C48A30"), ("#D8473A", "#F0C568")): gold = gold.replace(a, c)
svg("arch/knot-gold.svg", (-115, -190, 230, 470), gold)
# 海水纹，可平铺
wave = "".join(f'<g transform="translate({x} {y})">' + "".join(f'<circle r="{q}" fill="{c}" stroke="#F4FAF7" stroke-width="1.4"/>' for q, c in ((36, "#B4CFC9"), (27, "#BDD6D0"), (18, "#C8DED8"), (9, "#D6E7E2"))) + '</g>' for y, xs in ((0, (0, 72)), (18, (36,)), (36, (0, 72)), (54, (36,)), (72, (0, 72))) for x in xs)
svg("arch/waves.svg", (0, 18, 72, 36), wave)

random.seed(8)
# ---------- 赛道一：中餐 ----------
def steam(x, y, h, w, o=.5): return f'<path d="M{x} {y}c{-w} {-h*.22} {w} {-h*.35} 0 {-h*.55}s{w*.8} {-h*.3} {w*.1} {-h*.45}" fill="none" stroke="#FFF6E2" stroke-opacity="{o}" stroke-width="{w*.45}" stroke-linecap="round"/>'
D = '<linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4A1713"/><stop offset="1" stop-color="#8E2A1F"/></linearGradient><linearGradient id="cu" x1="0" x2="1"><stop offset="0" stop-color="#7C3D16"/><stop offset=".3" stop-color="#E9A35A"/><stop offset=".45" stop-color="#FFDCA6"/><stop offset=".7" stop-color="#C87530"/><stop offset="1" stop-color="#6E3412"/></linearGradient><radialGradient id="mo"><stop offset="0" stop-color="#FFF6DC"/><stop offset="1" stop-color="#F6D9A0"/></radialGradient><linearGradient id="bm" x1="0" x2="1"><stop offset="0" stop-color="#A8742F"/><stop offset=".4" stop-color="#EBC98A"/><stop offset="1" stop-color="#9A6828"/></linearGradient><linearGradient id="tb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C5402F"/><stop offset="1" stop-color="#7E1F18"/></linearGradient>'
b = '<rect width="800" height="600" fill="url(#b)"/>'
b += "".join(f'<path d="M{x} 0V420M{x+28} 0V420" stroke="#5F1F18" stroke-width="7"/>' for x in (40, 130, 642, 732)) + "".join(f'<path d="M0 {y}H215M585 {y}H800" stroke="#5F1F18" stroke-width="7"/>' for y in (50, 130, 210, 290, 370))
b += '<circle cx="400" cy="195" r="178" fill="#C98A32"/><circle cx="400" cy="195" r="166" fill="#1F4A52"/><clipPath id="w"><circle cx="400" cy="195" r="160"/></clipPath><g clip-path="url(#w)"><rect x="230" y="20" width="340" height="340" fill="#2F6A70"/><circle cx="455" cy="118" r="50" fill="url(#mo)"/><path d="M230 270q60 -90 110 -40t90 -30t150 50v120H230Z" fill="#3F8380"/><path d="M230 310q90 -70 170 -20t180 -10v90H230Z" fill="#5E9C92"/>' + "".join(f'<path d="M{x} 20q{d} 160 {d*.4} 340" stroke="#16393D" stroke-width="7" fill="none"/>' for x, d in ((262, 16), (290, 8))) + "".join(f'<path d="M{x} {y}q34 -4 54 22q-34 2 -54 -22Z" fill="#16393D"/>' for x, y in ((272, 70), (296, 110), (274, 160), (298, 200), (270, 110))) + '</g>'
b += '<ellipse cx="400" cy="560" rx="520" ry="160" fill="#5A1511"/><ellipse cx="400" cy="545" rx="520" ry="158" fill="url(#tb)"/><ellipse cx="400" cy="545" rx="470" ry="134" fill="none" stroke="#E9B45A" stroke-width="3" opacity=".7"/>'
# 蒸笼
b += '<ellipse cx="150" cy="535" rx="118" ry="30" fill="#4E120F" opacity=".5"/>' + "".join(f'<path d="M42 {y}v38a108 28 0 0 0 216 0v-38Z" fill="url(#bm)" stroke="#7C5220" stroke-width="2"/><path d="M42 {y+20}a108 28 0 0 0 216 0" fill="none" stroke="#7C5220" stroke-width="3"/>' for y in (482, 436)) + '<ellipse cx="150" cy="436" rx="108" ry="28" fill="#D9B170" stroke="#7C5220" stroke-width="3"/>' + "".join(f'<path d="M{x-34} {y+10}q-2 -36 34 -38q36 2 34 38q-34 14 -68 0Z" fill="#FFFBF0" stroke="#DCCBA8"/><path d="M{x} {y-24}q-8 8 -14 18M{x} {y-24}q8 8 14 18M{x} {y-24}v16" stroke="#CDB98F" stroke-width="2.4" fill="none"/>' for x, y in ((100, 430), (200, 430), (150, 444))) + steam(120, 390, 130, 22, .35) + steam(180, 385, 150, 22, .4)
# 铜火锅
b += '<ellipse cx="400" cy="560" rx="150" ry="34" fill="#4E120F" opacity=".55"/><path d="M345 500h110l26 58q-81 22 -162 0Z" fill="url(#cu)" stroke="#5E2C0E" stroke-width="2"/><path d="M372 530h56v22h-56Z" fill="#3A1208"/><path d="M380 550q6 -22 12 -6q6 -20 14 0q6 -14 12 6Z" fill="#FFB347"/><path d="M250 418q4 92 150 96q146 -4 150 -96Z" fill="url(#cu)" stroke="#5E2C0E" stroke-width="2"/><ellipse cx="400" cy="418" rx="152" ry="38" fill="#F2B871" stroke="#5E2C0E" stroke-width="2"/><ellipse cx="400" cy="420" rx="136" ry="30" fill="#B92A1C"/><path d="M300 424q30 -14 60 0t-14 14M470 410q30 -8 44 8M440 438q20 -10 50 -2" stroke="#F06A3C" stroke-width="5" fill="none" stroke-linecap="round"/>'
b += "".join(f'<circle cx="{x}" cy="{y}" r="11" fill="#FFF1D6" stroke="#D9A86A" stroke-width="2"/>' for x, y in ((300, 412), (334, 434), (492, 428))) + '<path d="M455 408q16 -18 32 -4q-6 14 -32 4M318 404q18 -12 28 0q-12 10 -28 0" fill="#7FB069"/><path d="M372 418l8 -108h40l8 108q-28 10 -56 0Z" fill="url(#cu)" stroke="#5E2C0E" stroke-width="2"/><ellipse cx="400" cy="310" rx="22" ry="7" fill="#3A1208"/><path d="M238 420q-26 2 -24 30q8 18 34 8M562 420q26 2 24 30q-8 18 -34 8" fill="none" stroke="#A05A22" stroke-width="10" stroke-linecap="round"/>'
b += steam(345, 385, 250, 34, .5) + steam(400, 300, 200, 30, .55) + steam(462, 385, 270, 36, .45)
# 鱼
b += '<ellipse cx="655" cy="520" rx="132" ry="42" fill="#4E120F" opacity=".5"/><ellipse cx="655" cy="508" rx="132" ry="42" fill="#F4F7F5"/><ellipse cx="655" cy="508" rx="118" ry="35" fill="none" stroke="#3C6FA0" stroke-width="4"/><path d="M560 506q50 -44 120 -20q30 10 50 -16q10 34 0 66q-22 -22 -50 -12q-76 22 -120 -18Z" fill="#D9542F" stroke="#8E2A12" stroke-width="2"/><path d="M610 490q12 14 0 30M636 486q14 18 0 36M662 486q14 16 0 32" fill="none" stroke="#8E2A12" stroke-width="3"/><circle cx="580" cy="500" r="4" fill="#2A0D06"/><path d="M600 478l34 10M640 474l20 20M626 520l36 -8" stroke="#8FC46E" stroke-width="5" stroke-linecap="round"/><path d="M560 590L800 440M548 580L796 424" stroke="#E9B45A" stroke-width="7" stroke-linecap="round"/>'
svg("tracks/track-1-food.svg", (0, 0, 800, 600), b, D)

# ---------- 赛道二：春节 ----------
def firework(x, y, r, c, n=18):
    o = ""
    for i in range(n):
        a = 2 * math.pi * i / n; R = r * (1 if i % 2 else .76); ca, sa = math.cos(a), math.sin(a)
        o += f'<path d="M{f(x+ca*r*.2)} {f(y+sa*r*.2)}Q{f(x+ca*R*.7)} {f(y+sa*R*.7-4)} {f(x+ca*R)} {f(y+sa*R+r*.07)}" stroke="{c}" stroke-width="2.6" fill="none" stroke-linecap="round" opacity=".9"/><circle cx="{f(x+ca*R*1.08)}" cy="{f(y+sa*R*1.08+r*.08)}" r="3.4" fill="#FFF3CF"/>'
    return o + f'<circle cx="{x}" cy="{y}" r="5" fill="#fff"/>'
D = '<linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#15284A"/><stop offset=".6" stop-color="#5A2E55"/><stop offset="1" stop-color="#C2503F"/></linearGradient><linearGradient id="sn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#C9D6E6"/></linearGradient><radialGradient id="gl"><stop offset="0" stop-color="#FFB066" stop-opacity=".75"/><stop offset="1" stop-color="#FFB066" stop-opacity="0"/></radialGradient>'
b = '<rect width="800" height="600" fill="url(#b)"/>' + firework(165, 130, 100, "#FFD27A") + firework(640, 110, 88, "#FF9C8A") + firework(560, 230, 52, "#9FE0D2", 14) + firework(255, 265, 46, "#FFB7D0", 14)
def snowroof(cx, y, w, h, wall):
    return (f'<path d="M{cx-w*.4} {y+h-4}H{cx+w*.4}V600H{cx-w*.4}Z" fill="{wall}"/><path d="M{cx-w*.26} {y}H{cx+w*.26}C{cx+w*.32} {y+h*.6} {cx+w*.42} {y+h*.86} {cx+w*.56} {y+h*.74}Q{cx+w*.5} {y+h*1.12} {cx+w*.4} {y+h*1.1}H{cx-w*.4}Q{cx-w*.5} {y+h*1.12} {cx-w*.56} {y+h*.74}C{cx-w*.42} {y+h*.86} {cx-w*.32} {y+h*.6} {cx-w*.26} {y}Z" fill="#33415C"/>'
      f'<path d="M{cx-w*.28} {y-8}H{cx+w*.28}C{cx+w*.33} {y+h*.5} {cx+w*.43} {y+h*.74} {cx+w*.56} {y+h*.66}Q{cx+w*.44} {y+h*1} {cx+w*.34} {y+h*.8}Q{cx+w*.26} {y+h*.98} {cx+w*.17} {y+h*.82}Q{cx+w*.08} {y+h} {cx} {y+h*.84}Q{cx-w*.08} {y+h} {cx-w*.17} {y+h*.82}Q{cx-w*.26} {y+h*.98} {cx-w*.34} {y+h*.8}Q{cx-w*.44} {y+h} {cx-w*.56} {y+h*.66}C{cx-w*.43} {y+h*.74} {cx-w*.33} {y+h*.5} {cx-w*.28} {y-8}Z" fill="url(#sn)"/>')
b += snowroof(118, 400, 300, 64, "#6E2A2E") + snowroof(682, 400, 300, 64, "#6E2A2E") + snowroof(400, 440, 380, 70, "#A8332B")
b += "".join(f'<rect x="{x}" y="525" width="44" height="75" fill="#FFCB73"/><path d="M{x+22} 525v75M{x} 560h44" stroke="#7E2A1E" stroke-width="4"/>' for x in (278, 478)) + '<rect x="352" y="520" width="96" height="80" fill="#7E1F18"/><path d="M400 520v80" stroke="#4E120F" stroke-width="3"/><rect x="332" y="520" width="16" height="80" fill="#E0382A"/><rect x="452" y="520" width="16" height="80" fill="#E0382A"/>' + f'<rect x="364" y="{540}" width="24" height="24" transform="rotate(45 376 552)" fill="#E0382A"/><rect x="412" y="540" width="24" height="24" transform="rotate(45 424 552)" fill="#E0382A"/>' + "".join(f'<rect x="{x}" y="478" width="18" height="0" fill="none"/>' for x in ())
b += '<path d="M-10 36Q200 120 400 20Q600 120 810 36" fill="none" stroke="#3A1A1A" stroke-width="3"/>' + '<circle cx="400" cy="195" r="250" fill="url(#gl)"/>' + lantern(400, 20, 2.05, "春") + lantern(205, 78, .9) + lantern(595, 78, .9) + lantern(70, 62, .68) + lantern(730, 62, .68)
for _ in range(60):
    x, y = random.uniform(0, 800), random.uniform(0, 600); b += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(random.uniform(1.4,3.6))}" fill="#fff" opacity="{f(random.uniform(.5,.95))}"/>'
svg("tracks/track-2-spring.svg", (0, 0, 800, 600), b, D)

# ---------- 赛道三：回家 ----------
D = '<linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1F4E63"/><stop offset=".45" stop-color="#7FA9A0"/><stop offset=".68" stop-color="#F3C795"/></linearGradient><linearGradient id="m1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4E8FA0"/><stop offset="1" stop-color="#A9CBBB"/></linearGradient><linearGradient id="m2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2B6E7C"/><stop offset="1" stop-color="#7DB39B"/></linearGradient><linearGradient id="m3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2C6A58"/><stop offset="1" stop-color="#1D4A40"/></linearGradient><radialGradient id="gl"><stop offset="0" stop-color="#FFF3D0" stop-opacity=".8"/><stop offset="1" stop-color="#FFF3D0" stop-opacity="0"/></radialGradient>'
b = '<rect width="800" height="600" fill="url(#b)"/><circle cx="400" cy="150" r="170" fill="url(#gl)"/><circle cx="400" cy="150" r="82" fill="#FFF5DA"/>'
b += '<path d="M0 330C40 250 90 170 140 180C190 190 200 270 250 280C300 250 330 220 370 235C420 250 440 290 500 270C560 240 590 150 650 160C710 170 740 260 800 300V440H0Z" fill="url(#m1)"/><path d="M0 380C60 330 100 270 160 290C220 310 260 350 330 345C400 335 440 320 500 340C560 350 610 270 680 280C740 290 770 340 800 350V470H0Z" fill="url(#m2)"/>'
b += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="12" fill="#FBF3E2" opacity=".55"/>' for x, y, r in ((150, 330, 150), (640, 325, 160), (400, 350, 120)))
# 高架桥与列车
b += "".join(f'<path d="M{x} 412V500" stroke="#E9DFCB" stroke-width="14"/><path d="M{x+7} 440Q{x+50} 400 {x+93} 440" fill="none" stroke="#E9DFCB" stroke-width="7"/>' for x in range(-40, 840, 100)) + '<rect x="0" y="398" width="800" height="16" fill="#F7F0E0"/><path d="M0 414H800" stroke="#BFB299" stroke-width="3"/>'
b += '<path d="M-10 396V350H520C570 350 606 366 628 388Q632 396 620 396Z" fill="#FDFDFB"/><path d="M-10 384H632Q630 396 620 396H-10Z" fill="#B23A2E"/><path d="M548 356q34 4 56 22h-40q-12 -8 -16 -22Z" fill="#23465A"/>' + "".join(f'<rect x="{x}" y="359" width="24" height="15" rx="3" fill="#FFC766"/>' for x in range(4, 530, 36)) + "".join(f'<path d="M{x} 350v46" stroke="#C9CFCB" stroke-width="2"/>' for x in (180, 360)) + '<path d="M628 388L800 372V404Z" fill="#FFF1C0" opacity=".55"/>'
# 近景村落与归路
b += '<path d="M0 480C150 440 280 470 400 480C540 490 660 440 800 470V600H0Z" fill="url(#m3)"/><path d="M400 478C370 505 470 525 420 548C380 566 330 580 320 600H500C510 570 520 560 500 540C480 518 420 505 412 478Z" fill="#E9D3A4"/>'
def house(x, y, w, h):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#FBF7EC"/><path d="M{x-10} {y+6}V{y-22}h16v-16h18v-14H{x+w-24}v14h18v16h16V{y+6}Z" fill="#FBF7EC"/><path d="M{x-16} {y-22}h26v-16h18v-14H{x+w-28}v14h18v16h26l-6 -9h-12v-16h-18v-14H{x+20}v14h-18v16h-12Z" fill="#33454A"/>'
      f'<rect x="{x+w*.16}" y="{y+18}" width="{w*.22}" height="{h*.36}" fill="#FFC25C" stroke="#5A3A20" stroke-width="3"/><path d="M{x+w*.27} {y+18}v{h*.36}" stroke="#5A3A20" stroke-width="2"/><rect x="{x+w*.56}" y="{y+h*.36}" width="{w*.26}" height="{h*.64}" fill="#9E2A22"/><rect x="{x+w*.5}" y="{y+h*.36-9}" width="{w*.38}" height="9" fill="#33454A"/>')
b += house(80, 480, 150, 84) + house(560, 470, 170, 94) + house(250, 500, 80, 56).replace("#9E2A22", "#7A4A2A") + lantern(548, 462, .26) + lantern(742, 462, .26) + lantern(70, 474, .24) + lantern(238, 474, .24)
b += '<g transform="translate(424 520)"><circle cx="0" cy="-34" r="8" fill="#2A211D"/><path d="M-10 -24q10 -6 20 0l4 30h-28Z" fill="#B23A2E"/><path d="M-6 6v20M6 6v20" stroke="#2A211D" stroke-width="5"/><path d="M11 -18l10 22" stroke="#B23A2E" stroke-width="4"/><rect x="14" y="6" width="17" height="20" rx="2" fill="#D9A441" stroke="#7A5C28"/></g>'
svg("tracks/track-3-home.svg", (0, 0, 800, 600), b, D)

# ---------- 手卷底部的青绿山水 ----------
D = '<linearGradient id="a1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3F8C96"/><stop offset=".5" stop-color="#8DB99A"/><stop offset="1" stop-color="#EBDDB4" stop-opacity=".2"/></linearGradient><linearGradient id="a2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2F6E86"/><stop offset=".55" stop-color="#6FA98E"/><stop offset="1" stop-color="#DCCB98" stop-opacity=".3"/></linearGradient>'
def hills(seed, base, amp, fill, op):
    """左右对称的山，中间低、两侧高"""
    random.seed(seed); x, o = -40, ""
    while x < 560:
        w = random.uniform(70, 150); h = amp * random.uniform(.45, 1) * (1.1 - .8 * x / 600)
        for m in (0, 1):
            X = lambda v: f(1200 - v if m else v)
            o += f'<path d="M{X(x-w*.5)} {base}C{X(x-w*.2)} {f(base-h*.3)} {X(x+w*.1)} {f(base-h*.95)} {X(x+w*.3)} {f(base-h)}C{X(x+w*.5)} {f(base-h)} {X(x+w*.62)} {f(base-h*.5)} {X(x+w*.8)} {f(base-h*.42)}S{X(x+w*1.2)} {f(base-h*.1)} {X(x+w*1.35)} {base}Z" fill="url(#{fill})" opacity="{op}"/>'
        x += w * .72
    return o
svg("arch/scroll-hills.svg", (0, 0, 1200, 150), hills(3, 150, 120, "a1", .55) + hills(5, 150, 92, "a2", .8), D)
