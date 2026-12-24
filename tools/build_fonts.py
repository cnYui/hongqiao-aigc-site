"""裁出网页字体并生成 css/fonts.css。思源宋体、思源黑体、Alata 都是 SIL OFL 1.1。
core：页面现有文字，首屏加载；rest：GB2312 其余汉字，文案里出现新字时浏览器才下载（正文缺字由系统黑体补上）。
运行：python tools/build_fonts.py    需要 fonttools、brotli 和 Windows 自带的 NotoSerifSC-VF.ttf、NotoSansSC-VF.ttf"""
import sys
from pathlib import Path
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(sys.argv[1] if len(sys.argv) > 1 else "C:/Windows/Fonts")
files = [*ROOT.glob("*.html"), *(ROOT / "js" / n for n in ("site.js", "data.js", "config.js", "en.js", "slides.js", "contribute.js", "hero.js"))]
core = {ord(c) for p in files for c in p.read_text("utf8") if ord(c) > 0x1F}
core |= set(range(0x20, 0x7F)) | {ord(c) for c in "，。、；：？！“”‘’（）《》—…·×￥≥–年月日时分一二三四五六七八九十百千万零集"}
gb = {ord(c) for a in range(0xB0, 0xF8) for b in range(0xA1, 0xFF) for c in bytes([a, b]).decode("gb2312", "ignore")} - core


def build(src, chars, wght, out):
    font = instantiateVariableFont(TTFont(FONTS / src), {"wght": wght})
    opt = Options(); opt.layout_features = ["kern", "locl"]
    sub = Subsetter(opt); sub.populate(unicodes=chars); sub.subset(font)
    font.flavor = "woff2"; font.save(ROOT / "assets/fonts" / out)
    print(out, (ROOT / "assets/fonts" / out).stat().st_size // 1024, "KB", len(chars), "chars")


build("NotoSerifSC-VF.ttf", core, (600, 700), "serif-core.woff2")
build("NotoSansSC-VF.ttf", core, (400, 500), "sans-core.woff2")
build("NotoSerifSC-VF.ttf", gb, 700, "serif-rest.woff2")
runs = []
for c in sorted(gb):
    if runs and c == runs[-1][1] + 1: runs[-1][1] = c
    else: runs.append([c, c])
ur = ",".join(f"U+{a:X}" + (f"-{b:X}" if b > a else "") for a, b in runs)
face = lambda fam, file, w, extra="": f'@font-face{{font-family:"{fam}";src:url(../assets/fonts/{file}) format("woff2");font-weight:{w};font-display:swap;{extra}}}\n'
(ROOT / "css/fonts.css").write_text(
    face("Alata", "alata.woff2", "400 700", "unicode-range:U+20-2F,U+3A-7E,U+B7"  # Alata 的 1 像 I，数字改用思源黑体
         )
    + face("Noto Serif SC", "serif-core.woff2", "400 700") + face("Noto Sans SC", "sans-core.woff2", "400 500")
    + face("Noto Serif Rest", "serif-rest.woff2", "400 700", f"unicode-range:{ur}"), encoding="utf8")
