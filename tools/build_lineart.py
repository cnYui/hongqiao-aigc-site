"""把 Gemini 生成的白底简笔画转成一笔一笔的线条，写进 js/lineart.js。

    python tools/build_lineart.py <图片文件夹> [景名 ...]

做法：去掉白底 → 把线条细化成中心线 → 在交叉处按走势接成长笔画 → 抽稀 → 换算到 320 宽的格子（y=0 是地平线）。
线条的颜色和粗细不存在这里，由 css/scenery.css 决定。
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize, remove_small_objects

SITE = Path(__file__).resolve().parent.parent
OUT = SITE / "js/lineart.js"
NB = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

# 每张图：ground = 地平线在图里的高度（像素，None 表示没有地平线），crop = 左右取景范围，
# faint = 要画淡的区域 [左, 上, 右, 下, 至少多扁]
SCENES = json.loads((Path(__file__).parent / "lineart.json").read_text(encoding="utf-8"))


def branches(sk):
    """把一像素宽的中心线拆成两端都在端点 / 交叉点上的小段。"""
    h, w = sk.shape
    deg = ndi.convolve(sk.astype(np.uint8), np.ones((3, 3), np.uint8), mode="constant") - 1
    node = sk & (deg != 2)
    lab, n = ndi.label(node, np.ones((3, 3)))          # 挨在一起的交叉像素算一个节点
    cen = np.array(ndi.center_of_mass(node, lab, range(1, n + 1))) if n else np.zeros((0, 2))
    used = np.zeros_like(sk)
    out = []

    def near(y, x):
        for dy, dx in NB:
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and sk[yy, xx]:
                yield yy, xx

    for y, x in zip(*np.nonzero(node)):
        for sy, sx in near(y, x):
            if node[sy, sx] or used[sy, sx]:
                continue
            a, path, prev, cur, end = lab[y, x], [(sy, sx)], (y, x), (sy, sx), 0
            used[sy, sx] = True
            while True:
                step = None
                for q in near(*cur):
                    if q == prev or (node[q] and lab[q] == a and len(path) < 3):
                        continue
                    if node[q]:
                        end = lab[q]; step = None
                        break
                    if not used[q]:
                        step = q
                if end or step is None:
                    break
                used[step] = True
                prev, cur = cur, step
                path.append(step)
            pts = [tuple(cen[a - 1])] + path + ([tuple(cen[end - 1])] if end else [])
            out.append([a, end, np.array(pts, float)])
    rest = sk & ~node & ~used                           # 没有端点的闭合圈
    for y, x in zip(*np.nonzero(rest)):
        if used[y, x]:
            continue
        path, cur = [(y, x)], (y, x)
        used[y, x] = True
        while True:
            step = next((q for q in near(*cur) if rest[q] and not used[q]), None)
            if step is None:
                break
            used[step] = True
            cur = step
            path.append(step)
        if len(path) > 8:
            out.append([0, 0, np.array(path + [path[0]], float)])
    return out


def join(br, reach=14):
    """交叉处：走势最接近的两段接成一笔，像人手画的那样一气呵成。"""
    ends = {}
    for i, (a, b, p) in enumerate(br):
        for node, side in ((a, 0), (b, 1)):
            if node:
                q = p if side == 0 else p[::-1]
                v = q[min(reach, len(q) - 1)] - q[0]
                ends.setdefault(node, []).append((i, side, v / (np.hypot(*v) + 1e-9)))
    link = {}
    for es in ends.values():
        pairs = sorted((float(np.dot(p[2], q[2])), p[:2], q[:2]) for k, p in enumerate(es) for q in es[k + 1:] if p[0] != q[0])
        for c, p, q in pairs:
            if c < -.72 and p not in link and q not in link:
                link[p], link[q] = q, p
    done, out = set(), []
    order = [i for i in range(len(br)) if (i, 0) not in link or (i, 1) not in link] + list(range(len(br)))
    for s in order:
        if s in done:
            continue
        i, side = s, 0 if (s, 0) not in link else (1 if (s, 1) not in link else 0)
        pts = []
        while i not in done:
            done.add(i)
            p = br[i][2] if side == 0 else br[i][2][::-1]
            pts.append(p if not pts else p[1:])
            nxt = link.get((i, 1 - side))
            if not nxt:
                break
            i, side = nxt
        out.append(np.concatenate(pts))
    return out


def thin(p, tol):
    """Douglas–Peucker 抽稀。"""
    keep, stack = np.zeros(len(p), bool), [(0, len(p) - 1)]
    keep[[0, -1]] = True
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        d = p[b] - p[a]
        n = np.hypot(*d)
        q = p[a + 1:b] - p[a]
        dist = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / n if n > 1e-6 else np.hypot(q[:, 0], q[:, 1])
        k = int(dist.argmax())
        if dist[k] > tol:
            keep[a + 1 + k] = True
            stack += [(a, a + 1 + k), (a + 1 + k, b)]
    return p[keep]


def smooth(p, s=3.2):
    if len(p) < 7:
        return p
    if np.hypot(*(p[0] - p[-1])) < 2:
        return ndi.gaussian_filter1d(p, s, axis=0, mode="wrap")
    q = ndi.gaussian_filter1d(p, s, axis=0, mode="nearest")
    q[0], q[-1] = p[0], p[-1]
    return q


def trace(file, cfg):
    im = np.asarray(Image.open(file).convert("RGB")).astype(float)
    H, W = im.shape[:2]
    x0, x1 = cfg.get("crop", [0, W])
    ink = ndi.gaussian_filter(255 - im.min(2), .8)      # 黑线和红线都比白底深
    mask = ink > cfg.get("ink", 95)
    mask[:, :x0] = mask[:, x1:] = False
    for a, b, c, d in cfg.get("erase", []):
        mask[b:d, a:c] = False
    mask = remove_small_objects(mask, 30)
    holes = remove_small_objects(~mask, 14, connectivity=1)
    mask = ~holes
    red = ndi.gaussian_filter(im[..., 0] - im[..., 1:].max(2), 1.2)
    width = ndi.distance_transform_edt(mask)
    unit = 320 / (x1 - x0)
    ground = cfg.get("ground") or H
    strokes = []
    for p in join(branches(skeletonize(mask))):
        q = smooth(p)
        ln = np.hypot(*np.diff(q, axis=0).T).sum() * unit
        if ln < cfg.get("min", 1.6):
            continue
        i = np.clip(np.round(p).astype(int), 0, [H - 1, W - 1])
        kind = "r" if np.median(red[i[:, 0], i[:, 1]]) > 45 else "b" if ln < cfg.get("fine", 11) else "a"
        w, h = np.ptp(q[:, 1]), np.ptp(q[:, 0]) + 1e-6
        if kind == "a" and any(x <= q[:, 1].mean() <= xx and y <= q[:, 0].mean() <= yy and w / h >= r for x, y, xx, yy, r in cfg.get("faint", [])):
            kind = "b"                                  # 远山、流云、水纹、热气画淡一点
        xy = np.stack([(q[:, 1] - x0) * unit, (q[:, 0] - ground) * unit], 1)
        strokes.append((kind, thin(xy, .13), ln, float(np.median(width[i[:, 0], i[:, 1]]))))
    return strokes


def order(strokes):
    """落笔顺序：大体从左到右，同一处先画长线（轮廓）再画短线（细节）。"""
    return sorted(strokes, key=lambda s: s[1][:, 0].min() - min(s[2], 160) * .35)


def room(strokes):
    """每一笔离比它长的笔画有多远。缩小显示时，挨得太近的短线就不画，免得糊成一团。"""
    out, pts = [9.] * len(strokes), np.zeros((0, 2))
    for i in sorted(range(len(strokes)), key=lambda i: -strokes[i][2]):
        p = strokes[i][1]
        at = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        t = np.linspace(0, at[-1], max(3, int(at[-1] / .7)))
        q = np.stack([np.interp(t, at, p[:, 0]), np.interp(t, at, p[:, 1])], 1)
        if len(pts):
            out[i] = float(np.percentile(cKDTree(pts).query(q)[0], 82))
        pts = np.concatenate([pts, q])
    return out


def pack(strokes):
    out = []
    for (kind, p, _, _), gap in zip(strokes, room(strokes)):
        v = np.round(p * 10).astype(int)
        if v[0, 0] > v[-1, 0] + 20:
            v = v[::-1]
        d = np.concatenate([v[:1], np.diff(v, axis=0)])
        out.append(kind + "0123456789abcdefghijklmnopqrstuvwxyz"[min(35, int(gap / .15))] + re.sub(r" (?=-)", "", " ".join(str(n) for n in d.ravel())))
    return out


if __name__ == "__main__":
    src, only = Path(sys.argv[1]), sys.argv[2:]
    data = {}
    if OUT.exists():
        data = json.loads(re.search(r"= (\{.*\});", OUT.read_text(encoding="utf-8"), re.S).group(1))
    for name, cfg in SCENES.items():
        if only and name not in only:
            continue
        st = order(trace(src / cfg["file"], cfg))
        ys = np.concatenate([s[1][:, 1] for s in st])
        data[name] = {"up": round(float(-ys.min()), 1), "down": round(float(max(ys.max(), 0)), 1), "s": pack(st)}
        print(f"{name:9s} 笔画 {len(st):4d}  点 {sum(len(s[1]) for s in st):5d}  高 {data[name]['up']:.0f}/{data[name]['down']:.0f}  长 {sum(s[2] for s in st):.0f}")
    body = ",\n".join(f'"{k}":' + json.dumps(v, ensure_ascii=False, separators=(",", ":")) for k, v in data.items())
    OUT.write_text("/* 简笔画的笔画数据，由 tools/build_lineart.py 从 Gemini 生成的图片转出来，不要手改。\n"
                   "   每一笔：首字母是样式（a 主线 b 细节 r 朱红），第二位是离旁边长线的距离，后面是起点和逐点位移，单位 0.1，格子宽 320，y=0 是地平线。 */\n"
                   f"window.LINEART = {{\n{body}\n}};\n", encoding="utf-8", newline="\n")
    print("js/lineart.js", OUT.stat().st_size // 1024, "KB")
