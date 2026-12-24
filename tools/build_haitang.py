"""生成 css/haitang.css：全站按钮、选项卡片用“海棠角”九宫格边框（48×48 SVG，四角各 16）。
用法：python tools/build_haitang.py   （改颜色在下面 RED / LINE）"""
import sys, urllib.parse
from pathlib import Path
sys.dont_write_bytecode = True
RED, LINE = "#9E2A22", "#B79A63"
OUT = Path(__file__).resolve().parent.parent / "css" / "haitang.css"
O = "M14 1H34V5A9 9 0 0 1 43 14H47V34H43A9 9 0 0 1 34 43V47H14V43A9 9 0 0 1 5 34H1V14H5A9 9 0 0 1 14 5Z"
I = "M16 4.500H32V8A8 8 0 0 1 40 16H43.500V32H40A8 8 0 0 1 32 40V43.500H16V40A8 8 0 0 1 8 32H4.500V16H8A8 8 0 0 1 16 8Z"

def ninth(fill, stroke, inner, fo=1, so=1, io=1):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">'
           f'<path d="{O}" fill="{fill}" fill-opacity="{fo}" stroke="{stroke}" stroke-opacity="{so}"/>'
           f'<path d="{I}" fill="none" stroke="{inner}" stroke-opacity="{io}" stroke-width=".8"/></svg>')
    return 'url("data:image/svg+xml,' + urllib.parse.quote(svg, safe="") + '")'

V = {"fill": ninth(RED, RED, "#E3B9A2"), "line": ninth("#FCFBF8", RED, "#D9A79F"), "soft": ninth("#F5E6E4", RED, "#D9A79F"),
     "card": ninth("#FCFBF8", LINE, "#D5C6AA"),
     "glass": ninth("#FFFFFF", "#FFFFFF", "#FFFFFF", .10, .8, .35), "glasshi": ninth("#FCFBF8", "#FFFFFF", "#D9A79F", .94, .9, 1)}

CSS = "/* 海棠角：由 tools/build_haitang.py 生成，别手改 */\n:root{" + ";".join(f"--s-{k}:{v}" for k, v in V.items()) + "}\n" + r'''
/* 按钮公用：边框就是形状，底色交给 border-image 的 fill，所以去掉 Tailwind 的底色和圆角 */
:is(a,button).rounded-DEFAULT.bg-palace-vermilion,
:is(a,button).rounded-DEFAULT.bg-palace-card.border-palace-vermilion,
button.rounded-DEFAULT.bg-palace-card.border-palace-gold-line,
.top-nav-btn,
button[data-filter=track]{
  border-style:solid;border-color:transparent;border-width:10px;border-radius:0;background-color:transparent!important;
  padding-block:0!important;padding-inline:14px!important;line-height:20px;transition:filter .2s,color .2s}
:is(a,button).rounded-DEFAULT.bg-palace-vermilion,.top-nav-btn[aria-current]{border-image:var(--s-fill) 16 fill/10px stretch}
:is(a,button).rounded-DEFAULT.bg-palace-vermilion:hover,.top-nav-btn[aria-current]:hover{filter:brightness(1.12)}
:is(a,button).rounded-DEFAULT.bg-palace-card.border-palace-vermilion{border-image:var(--s-line) 16 fill/10px stretch}
:is(a,button).rounded-DEFAULT.bg-palace-card.border-palace-vermilion:hover{border-image-source:var(--s-fill)}
button.rounded-DEFAULT.bg-palace-card.border-palace-gold-line{border-image:var(--s-card) 16 fill/10px stretch}
button.rounded-DEFAULT.bg-palace-card.border-palace-gold-line:hover{border-image-source:var(--s-soft)}
.top-nav-btn:not([aria-current]):hover{border-image:var(--s-soft) 16 fill/10px stretch}
button[data-filter=track]{border-image:var(--s-card) 16 fill/10px stretch}
button[data-filter=track][aria-pressed=true]{border-image-source:var(--s-soft)}
:is(a,button):active{transform:translateY(1px)}

/* 语言切换：外框一个海棠角，当前语言一个小海棠角 */
header [role=group][aria-label]{border:8px solid transparent;border-radius:0;background:transparent!important;padding:0;border-image:var(--s-card) 16 fill/8px stretch}
[data-lang]{border:5px solid transparent;border-radius:0;background:transparent!important;padding:0 8px!important;line-height:16px}
[data-lang][aria-pressed=true]{border-image:var(--s-line) 16 fill/5px stretch}

/* 表单选项卡 */
.choice{border:12px solid transparent;border-radius:0;background:transparent;padding:4px 6px;border-image:var(--s-card) 16 fill/12px stretch}
.choice:hover,.choice:has(:checked){border-image-source:var(--s-soft)}
.choice.choice-img{padding:0 0 6px}

/* 首页顶部透明顶栏：按钮换成玻璃质感的海棠角 */
body[data-page=home] header:not(.is-solid) [data-register]{border-image:var(--s-glass) 16 fill/10px stretch}
body[data-page=home] header:not(.is-solid) [data-register]:hover{border-image-source:var(--s-fill)}
body[data-page=home] header:not(.is-solid) .top-nav-btn:not([aria-current]):hover{border-image:var(--s-glass) 16 fill/10px stretch}
body[data-page=home] header:not(.is-solid) [role=group][aria-label]{border-image:var(--s-glass) 16 fill/8px stretch}
body[data-page=home] header:not(.is-solid) [data-lang][aria-pressed=true]{border-image:var(--s-glasshi) 16 fill/5px stretch}
'''
OUT.write_text(CSS, encoding="utf8"); print(OUT, len(CSS))
