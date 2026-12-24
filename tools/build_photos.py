"""把生成图压成网站用的 webp，并把纸色校到页面底色 #F7F4EE。
原图在 ../hongqiao-demo/source/，换图时保持文件名不变，重新运行即可。"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent.parent
SRC = HERE.parent / "hongqiao-demo" / "source"
JOBS = {"palace": ("kv/palace", 2560), "goats": ("kv/goats", 2560), "far": ("kv/far", 2200),
        "track-1": ("tracks/track-1-food", 1600), "track-2": ("tracks/track-2-spring", 1600), "track-3": ("tracks/track-3-home", 1600)}
for k, (out, w) in JOBS.items():
    a = np.asarray(Image.open(SRC / f"{k}.jpeg").convert("RGB")).astype(np.float32)
    if k != "track-2": a *= np.array([247, 244, 238]) / np.array([248, 244, 233])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    p = HERE / "assets" / f"{out}.webp"; im.save(p, "WEBP", quality=82, method=6); print(p.name, im.size, p.stat().st_size // 1024, "KB")
