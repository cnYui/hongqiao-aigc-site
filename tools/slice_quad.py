"""把 Gemini 一次画出的“四宫格”简笔画切成四幅单独的图，并登记到 tools/lineart.json。

    python tools/slice_quad.py <四宫格图片> <输出文件夹> <左上名> <右上名> <左下名> <右下名>

每幅图：找出墨线范围（左右取景）和地平线（底部最长的一条横线），放大到和单幅图差不多的精度，存成 <名>.jpeg。
之后运行 python tools/build_lineart.py <输出文件夹> 把它们转成笔画。"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

CFG = Path(__file__).parent / "lineart.json"
UP = 2.2           # 单幅放大倍数：四宫格里每幅只有 1/2 宽，放大后笔画精度和单幅图相当


def gap(profile, lo, hi):
    """在 [lo, hi) 里找墨量最少的一段（两幅之间的空白），取中间。"""
    seg = profile[lo:hi]
    k = int(np.convolve(seg, np.ones(25) / 25, "same").argmin())
    return lo + k


def main(src, out, names):
    im = Image.open(src).convert("RGB")
    a = np.asarray(im).astype(float)
    H, W = a.shape[:2]
    ink = ndi.gaussian_filter(255 - a.min(2), .8) > 95
    cx = gap(ink.sum(0), int(W * .38), int(W * .62))
    cy = gap(ink.sum(1), int(H * .38), int(H * .62))
    boxes = [(0, 0, cx, cy), (cx, 0, W, cy), (0, cy, cx, H), (cx, cy, W, H)]
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    for name, (x0, y0, x1, y1) in zip(names, boxes):
        m = ink[y0:y1, x0:x1]
        ys, xs = np.nonzero(m)
        bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
        w = bx1 - bx0
        # 地平线：下半部里最长的一条横线（连续墨线最长的那一行，且至少占宽度一半）
        best, row = 0, by1
        for r in range(int(by0 + (by1 - by0) * .5), by1 + 1):
            line = m[r, bx0:bx1 + 1]
            lab, n = ndi.label(line)
            run = max((np.sum(lab == i) for i in range(1, n + 1)), default=0)
            if run >= w * .5 and run >= best - 2 and r >= row - 40:
                best, row = max(best, run), r
        pad = 40
        crop = im.crop((x0 + max(0, bx0 - pad), y0 + max(0, by0 - pad), x0 + min(x1 - x0, bx1 + pad), y0 + min(y1 - y0, by1 + pad)))
        cw, ch = crop.size
        crop = crop.resize((round(cw * UP), round(ch * UP)), Image.LANCZOS)
        # 取景：左右各留 pad，转到放大后的坐标
        left = x0 + max(0, bx0 - pad)
        top = y0 + max(0, by0 - pad)
        ground = round((y0 + row - top) * UP)
        cl = round((x0 + bx0 - left) * UP); cr = round((x0 + bx1 - left) * UP)
        file = name + ".jpeg"
        crop.save(out / file, quality=95)
        cfg[name] = {"file": file, "ground": ground, "crop": [cl, cr]}
        print(f"{name:10s} 范围 {w}px  地平线 {ground}  取景 {cl}-{cr}  图 {crop.size}")
    CFG.write_text("{\n" + ",\n".join(f'  "{k}": ' + json.dumps(v, ensure_ascii=False) for k, v in cfg.items()) + "\n}\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:7])
