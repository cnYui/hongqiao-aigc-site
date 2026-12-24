"""侧边灯笼（assets/kv/lantern.svg）：扁圆的红灯笼 + 一枚盘长结 + 流苏，简笔画风格，用代码画。
灯面填页面的朱红；盘长结是真正“编”出来的：四根横绳、四根竖绳两两成环（八个耳翼），一上一下交替穿过，
每根绳都画成“深色描边 + 红色绳身 + 一道浅色高光”，转 45° 成菱形。
运行：python tools/build_lantern.py
"""
import math, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "assets", "kv", "lantern.svg")

RED, RED_D, RED_L = "#C93C30", "#7A1C16", "#EE8576"      # 灯面/绳身、描边、高光
GOLD, GOLD_D, GOLD_L = "#E4BD66", "#9B7228", "#F6DE9E"    # 金属件
f = lambda v: ("%.2f" % v).rstrip("0").rstrip(".")


def cord(d, w=2.5, hl=True):
    """一根绳：描边 + 绳身 + 高光。"""
    s = f'<path d="{d}" fill="none" stroke="{RED_D}" stroke-width="{f(w + 1.5)}" stroke-linecap="round" stroke-linejoin="round"/>'
    s += f'<path d="{d}" fill="none" stroke="{RED}" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round"/>'
    if hl:
        s += f'<path d="{d}" fill="none" stroke="{RED_L}" stroke-width="{f(w * .26)}" stroke-linecap="round" stroke-linejoin="round" opacity=".75"/>'
    return s


def knot(g=8.6, w=2.3, s=.5):
    """盘长结，中心在原点，未旋转。n=4：横竖各四根，(0,1) 和 (2,3) 各成一个环。"""
    n = 4
    pos = [(i - (n - 1) / 2) * g for i in range(n)]
    L = pos[-1]                                   # 格子的半宽
    E = L + s * g                                 # 绳伸出格子的长度
    r = g / 2
    rows = [f"M{f(-E)} {f(pos[i])}H{f(E)}A{f(r)} {f(r)} 0 0 1 {f(E)} {f(pos[i + 1])}H{f(-E)}A{f(r)} {f(r)} 0 0 1 {f(-E)} {f(pos[i])}Z" for i in (0, 2)]
    cols = [f"M{f(pos[i])} {f(-E)}V{f(E)}A{f(r)} {f(r)} 0 0 0 {f(pos[i + 1])} {f(E)}V{f(-E)}A{f(r)} {f(r)} 0 0 0 {f(pos[i])} {f(-E)}Z" for i in (0, 2)]
    o = "".join(cord(d, w) for d in rows) + "".join(cord(d, w) for d in cols)
    # 交叉处：横绳在上的格子，把横绳那一小段再盖一遍
    for i, y in enumerate(pos):
        for j, x in enumerate(pos):
            if (i + j) % 2 == 0:
                seg = f"M{f(x - w * 1.35)} {f(y)}H{f(x + w * 1.35)}"
                o += f'<path d="{seg}" stroke="{RED_D}" stroke-width="{f(w + 1.5)}" fill="none"/>'.replace('stroke-width', 'stroke-linecap="butt" stroke-width')
                o += f'<path d="{seg}" stroke="{RED}" stroke-width="{f(w)}" fill="none" stroke-linecap="butt"/>'
                o += f'<path d="{seg}" stroke="{RED_L}" stroke-width="{f(w * .26)}" fill="none" stroke-linecap="butt" opacity=".75"/>'
    cy = (pos[2] + pos[3]) / 2                    # 转 45° 后菱形最高处在耳翼的 45° 方向
    return o, (E + cy) / math.sqrt(2) + r + (w + 1.5) / 2


def coin(cx, cy, w=7, h=6):
    """小结：一枚束腰的绳结，用来收住绳头。"""
    s = f'<rect x="{f(cx - w / 2)}" y="{f(cy - h / 2)}" width="{f(w)}" height="{f(h)}" rx="2.2" fill="{RED}" stroke="{RED_D}" stroke-width="1.1"/>'
    s += f'<path d="M{f(cx - w / 2 + 1)} {f(cy - h / 6)}H{f(cx + w / 2 - 1)}M{f(cx - w / 2 + 1)} {f(cy + h / 6)}H{f(cx + w / 2 - 1)}" stroke="{RED_D}" stroke-width=".7" opacity=".8"/>'
    s += f'<path d="M{f(cx - w / 2 + 1.4)} {f(cy - h / 2 + 1)}H{f(cx + w / 2 - 1.4)}" stroke="{RED_L}" stroke-width=".7" stroke-linecap="round" opacity=".8"/>'
    return s


def lantern():
    W, cx = 100, 50
    o = []
    # 挂环 + 短柄
    o.append(f'<circle cx="{cx}" cy="5" r="4.2" fill="none" stroke="{GOLD_D}" stroke-width="1.5"/><circle cx="{cx}" cy="5" r="4.2" fill="none" stroke="{GOLD}" stroke-width=".7"/>')
    o.append(f'<path d="M{cx} 9.2V18" stroke="{GOLD_D}" stroke-width="2.6" stroke-linecap="round"/><path d="M{cx} 9.2V18" stroke="{GOLD}" stroke-width="1.2" stroke-linecap="round"/>')
    # 灯身：扁圆，竖向的骨架线
    by, rx, ry = 70, 46, 37
    o.append(f'<ellipse cx="{cx}" cy="{by}" rx="{rx}" ry="{ry}" fill="{RED}" stroke="{RED_D}" stroke-width="1.6"/>')
    for k in (16, 30, 42):                                   # 骨架：由里到外的三对弧线加中线
        o.append(f'<ellipse cx="{cx}" cy="{by}" rx="{k}" ry="{ry}" fill="none" stroke="{RED_D}" stroke-width=".9" opacity=".62"/>')
    o.append(f'<path d="M{cx} {by - ry}V{by + ry}" stroke="{RED_D}" stroke-width=".9" opacity=".62"/>')
    for k in (-1, 1):                                        # 灯面上的两道高光，贴着骨架走
        o.append(f'<path d="M{f(cx + k * 22)} {f(by - 28)}C{f(cx + k * 30)} {f(by - 12)} {f(cx + k * 30)} {f(by + 12)} {f(cx + k * 22)} {f(by + 28)}" fill="none" stroke="{RED_L}" stroke-width="1.5" stroke-linecap="round" opacity=".5"/>')
    # 上下金帽
    for top in (True, False):
        y0, y1 = (19, 33) if top else (by + ry - 3, by + ry + 11)
        a, b = (17, 19) if top else (19, 17)               # 上帽往下张开，下帽往下收
        o.append(f'<path d="M{cx - a} {y0}H{cx + a}L{cx + b} {y1}H{cx - b}Z" fill="{GOLD}" stroke="{GOLD_D}" stroke-width="1.2" stroke-linejoin="round"/>')
        mid = (y0 + y1) / 2
        o.append(f'<path d="M{cx - 17.6} {f(mid)}H{cx + 17.6}" stroke="{GOLD_D}" stroke-width=".7"/><path d="M{cx - 14} {f(y0 + 2.4)}H{cx + 14}" stroke="{GOLD_L}" stroke-width=".8" stroke-linecap="round"/>')
        o.append("".join(f'<circle cx="{cx + d}" cy="{f(mid + (y1 - y0) * .24)}" r=".8" fill="{GOLD_D}"/>' for d in (-10, -5, 0, 5, 10)))
    # 灯下的金钩，红绳穿过它，打成吊环
    cap_b = by + ry + 11
    ky = cap_b + 12                                           # 吊环顶
    yt, yb = cap_b + 4.4, ky + 30                              # 吊环从金钩里穿过，所以环顶在钩圈中间
    loop = f"M{cx} {f(yb)}C{cx - 6.8} {f(yb - 8)} {cx - 6.8} {f(yt + 12)} {cx} {f(yt)}C{cx + 6.8} {f(yt + 12)} {cx + 6.8} {f(yb - 8)} {cx} {f(yb)}"
    o.append(cord(loop, 2.2))
    o.append(f'<circle cx="{cx}" cy="{cap_b + 3.4}" r="2.6" fill="none" stroke="{GOLD_D}" stroke-width="1.4"/><circle cx="{cx}" cy="{cap_b + 3.4}" r="2.6" fill="none" stroke="{GOLD}" stroke-width=".6"/>')
    o.append(coin(cx, ky + 31, 8, 6.4))
    # 盘长结：转 45°
    kg, E = knot()
    kc = ky + 31 + 3.2 + E - 1.4                              # 菱形顶点贴着小结
    o.append(f'<g transform="translate({cx} {f(kc)}) rotate(45)">{kg}</g>')
    # 下面的小结和流苏
    ty = kc + E - 1.4
    o.append(coin(cx, ty + 3.4, 8, 6.4))
    hy = ty + 8                                               # 流苏头
    o.append(f'<path d="M{cx - 4.6} {f(hy)}Q{cx - 6.2} {f(hy + 6)} {cx - 5} {f(hy + 12)}H{cx + 5}Q{cx + 6.2} {f(hy + 6)} {cx + 4.6} {f(hy)}Z" fill="{RED}" stroke="{RED_D}" stroke-width="1.1" stroke-linejoin="round"/>')
    o.append("".join(f'<path d="M{f(cx + d)} {f(hy + 1.2)}Q{f(cx + d * 1.3)} {f(hy + 6)} {f(cx + d * 1.1)} {f(hy + 11)}" fill="none" stroke="{RED_D}" stroke-width=".5" opacity=".6"/>' for d in (-2.6, 0, 2.6)))
    o.append(f'<path d="M{cx - 5.6} {f(hy + 12.2)}H{cx + 5.6}V{f(hy + 15.4)}H{cx - 5.6}Z" fill="{GOLD}" stroke="{GOLD_D}" stroke-width=".9" stroke-linejoin="round"/>')
    fy, fl = hy + 15.4, 46
    H = round(fy + fl + 4)
    mass = f'M{cx - 5.4} {f(fy)}C{cx - 6.5} {f(fy + fl * .5)} {cx - 9.4} {f(fy + fl * .85)} {cx - 9.6} {f(fy + fl)}H{cx + 9.6}C{cx + 9.4} {f(fy + fl * .85)} {cx + 6.5} {f(fy + fl * .5)} {cx + 5.4} {f(fy)}Z'
    o.append(f'<path d="{mass}" fill="{RED}" stroke="none"/>')
    n = 17
    for i in range(n):
        t = i / (n - 1) * 2 - 1                              # -1..1
        x0, x1 = cx + t * 5.2, cx + t * 9.4
        ln = fl * (1 - .09 * abs(t) ** 2 - (.04 if i % 2 else 0))
        o.append(f'<path d="M{f(x0)} {f(fy)}C{f(x0 + t * .6)} {f(fy + ln * .5)} {f(x1 - t * .8)} {f(fy + ln * .8)} {f(x1)} {f(fy + ln)}" fill="none" stroke="{RED_D if i % 2 else RED_L}" stroke-width="{.55 if i % 2 else .45}" stroke-linecap="round" opacity="{.85 if i % 2 else .6}"/>')
    o.append(f'<path d="M{cx - 5.4} {f(fy)}C{cx - 6.5} {f(fy + fl * .5)} {cx - 9.4} {f(fy + fl * .85)} {cx - 9.6} {f(fy + fl)}M{cx + 5.4} {f(fy)}C{cx + 6.5} {f(fy + fl * .5)} {cx + 9.4} {f(fy + fl * .85)} {cx + 9.6} {f(fy + fl)}" fill="none" stroke="{RED_D}" stroke-width="1" stroke-linecap="round"/>')
    return W, H, "".join(o)


if __name__ == "__main__":
    W, H, body = lantern()
    open(OUT, "w", encoding="utf-8", newline="\n").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" stroke-linejoin="round" stroke-linecap="round">{body}</svg>')
    print(OUT, W, H, os.path.getsize(OUT), "bytes")
