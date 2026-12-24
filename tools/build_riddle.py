"""渲染灯谜卡的两张素材：
  assets/card/rope.webp  三股红绳穿孔打结（先用“收紧 + 不许穿插”的办法把单结真实拉紧，再做光照、自阴影和投影）
  assets/card/slab.webp  有厚度的纸板卡（九宫格边框，正面透明，只画侧面、倒角、描金线和落影）
  assets/card/paper.webp 正面纸纹（可平铺）
用法：python tools/build_riddle.py"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from riddle_knot import knot_path
OUT = Path(__file__).resolve().parent.parent / "assets" / "card"; OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(7)
R = 2.6                        # 绳子半径（CSS px）
T, DX, DY = 14, 10, 13         # 卡片厚度：向右 DX、向下 DY
HOLE_Y, HOLE_R = 22, 6.3       # 孔心离卡片上沿的距离、孔半径
X0, X1, Y0, Y1 = -34, 34, -68, 40
S, SS = 3, 2                   # 输出 3 倍图，再 2 倍超采样
SHOW = .5                      # 网页上的显示比例：按大尺寸渲染再缩小，绳子约 2.6px 粗（改了要同步 css/card.css 里 .riddle:before 的尺寸）

def plies(p):
    """每根绳子 = 三股互相拧着的细绳；返回球心、每股切线和参考方向。"""
    tan = np.gradient(p, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    u = np.zeros_like(p); u[0] = np.cross(tan[0], [1, .2, .3]); u[0] /= np.linalg.norm(u[0])
    for i in range(1, len(p)):
        v = u[i-1] - tan[i] * (u[i-1] @ tan[i]); u[i] = v / np.linalg.norm(v)
    w = np.cross(tan, u); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    C, U, W, Sx, K = [], [], [], [], []
    for k in range(3):
        a = 2*np.pi*(s / (R * 5.6) + k / 3)
        C.append(p + R*.50*(np.cos(a)[:, None]*u + np.sin(a)[:, None]*w))
        ct = np.gradient(C[-1], axis=0); ct /= np.linalg.norm(ct, axis=1, keepdims=True)
        uu = u - ct * (u*ct).sum(1, keepdims=True); uu /= np.linalg.norm(uu, axis=1, keepdims=True)
        U.append(uu); W.append(np.cross(ct, uu)); Sx.append(s); K.append(np.full(len(p), k))
    return map(np.concatenate, (C, U, W, Sx, K))

def splat(c, r, scale, x0, y0, w, h):
    """球泼溅 z-buffer：返回深度、最前面那颗球的编号。"""
    z = np.full((h, w), -1e9); ident = np.full((h, w), -1, int)
    for i, (x, y, d) in enumerate(c):
        cx, cy, rr = (x-x0)*scale, (y-y0)*scale, r*scale
        a, b, e, f = int(max(cx-rr, 0)), int(min(cx+rr+2, w)), int(max(cy-rr, 0)), int(min(cy+rr+2, h))
        if a >= b or e >= f: continue
        yy, xx = np.mgrid[e:f, a:b]; q = rr*rr - (xx+.5-cx)**2 - (yy+.5-cy)**2
        hit = q > 0; zz = np.where(hit, d + np.sqrt(np.maximum(q, 0))/scale, -1e9)
        sub = z[e:f, a:b]; m = zz > sub; sub[m] = zz[m]; ident[e:f, a:b][m] = i
    return z, ident

def rope():
    p = knot_path(R, T, HOLE_Y); C, U, W, Sx, K = plies(p); r = R * .56
    sc = S * SS; w, h = (X1-X0)*sc, (Y1-Y0)*sc
    yy, xx = np.mgrid[0:h, 0:w]; px, py = (xx+.5)/sc + X0, (yy+.5)/sc + Y0
    hole = np.hypot(px, py - HOLE_Y); inhole = hole < HOLE_R
    z, ident = splat(C, r, sc, X0, Y0, w, h); on = ident >= 0
    # 卡片挡住：卡面以下且不在孔里、深度 < 0 的绳子看不见；孔里只看得到卡片厚度以内的
    on &= ~((py > 0) & ~inhole & (z < 0)) & ~((py > 0) & (z < -T))
    ci = C[ident]; N = np.stack([px, py, z], 2) - ci; N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
    L = np.array([-.45, -.62, .74]); L /= np.linalg.norm(L)
    # 自阴影：从光源方向再泼一遍
    e1 = np.cross(L, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(L, e1); M = np.stack([e1, e2, L])
    lc = C @ M.T; lo = lc.min(0) - 5; hi = lc.max(0) + 5; ls = 7
    lz, _ = splat(lc, r, ls, lo[0], lo[1], int((hi[0]-lo[0])*ls), int((hi[1]-lo[1])*ls))
    def shade(P):
        q = P @ M.T; a = ((q[..., 0]-lo[0])*ls).astype(int).clip(0, lz.shape[1]-1); b = ((q[..., 1]-lo[1])*ls).astype(int).clip(0, lz.shape[0]-1)
        return np.clip((lz[b, a] - q[..., 2] - .55) / .7, 0, 1) * (lz[b, a] > -1e8)
    sh = gaussian_filter(shade(np.stack([px, py, z], 2)) * on, 1.6)
    # 屏幕空间环境光遮蔽
    zf = np.where(on, z, np.where(py > 0, -3, -22)); ao = np.zeros((h, w))
    for sg, a in ((3, .35), (8, .5), (16, .35)): ao += a * np.clip((gaussian_filter(zf, sg) - zf) / (sg*.55), 0, 1)
    ang = np.arctan2((N*W[ident]).sum(2), (N*U[ident]).sum(2)); sx = Sx[ident]
    fib = .5 + .5*np.sin(ang*7 - sx*2*np.pi/1.75 + K[ident]*2.1); fib2 = .5 + .5*np.sin(ang*15 - sx*2*np.pi/.85)
    dif = np.clip(N @ L, 0, 1) * (1 - .62*sh); V = np.array([0, 0, 1.]); Hh = L + V; Hh /= np.linalg.norm(Hh)
    spec = np.clip(N @ Hh, 0, 1)**26 * (1 - sh) * (.5 + .5*fib); rim = np.clip(1 - N[..., 2], 0, 1)**2.5
    lum = (.46 + 1.02*dif) * (1 - .72*np.clip(ao, 0, .8)) * (.80 + .20*fib) * (.92 + .08*fib2)
    lum *= np.where(z < -.4, np.clip(1 + (z+.4)/15, .25, 1), 1) ** np.where(py > 0, 1, .2)
    base = np.array([.74, .15, .12]); deep = np.array([.40, .03, .04]); g = np.clip(lum, 0, 1.15)[..., None]
    col = deep*(1-g)*g*1.1 + base*g + np.array([1, .62, .5])*spec[..., None]*.30 + np.array([.55, .12, .10])*(rim*.16*(1-np.clip(ao, 0, 1)))[..., None]
    rgba = np.zeros((h, w, 4))
    # 绳子落在卡面上的影子
    pl = np.stack([px, py, np.zeros_like(px)], 2); cast = gaussian_filter((shade(pl) * (py > 0)), 4.2) * (py > 0)
    cast = np.clip(cast*.62, 0, .62); rgba[..., :3] = [.22, .10, .05]; rgba[..., 3] = cast
    # 孔：能看到卡片厚度的孔壁，一层层纸
    depth = np.zeros((h, w)); inside = inhole.copy()
    for d in np.linspace(0, 1, 60):
        inside &= np.hypot(px - d*DX*.55, py - HOLE_Y - d*DY*.55) < HOLE_R; depth[inside] = d
    wall = np.array([.70, .55, .36])*(1 - .72*depth[..., None])*(.95 + .05*np.sin(depth*30))[..., None]
    wall *= (1 - .55*np.clip(gaussian_filter((on & inhole).astype(float), 7), 0, 1))[..., None]
    soft = np.clip((HOLE_R - hole)*sc*.5 + .5, 0, 1)
    ring = np.exp(-((hole - HOLE_R - .55)/.55)**2); d_ = (px*L[0] + (py-HOLE_Y)*L[1]) / np.maximum(hole, .1)   # 孔沿压出来的倒角
    def over(dst, c, a):
        A = a[..., None]; oa = A + dst[..., 3:]*(1-A); dst[..., :3] = (c*A + dst[..., :3]*dst[..., 3:]*(1-A)) / np.maximum(oa, 1e-6); dst[..., 3:] = oa
    over(rgba, np.where((d_ > 0)[..., None], [.45, .32, .18], [1, 1, .97]), ring*np.abs(d_)*.4)
    over(rgba, wall, soft)
    over(rgba, np.clip(col, 0, 1), on.astype(float))
    pm = rgba.copy(); pm[..., :3] *= pm[..., 3:]; pm = pm.reshape(h//SS, SS, w//SS, SS, 4).mean((1, 3))
    pm[..., :3] /= np.maximum(pm[..., 3:], 1e-6)
    im = Image.fromarray((np.clip(pm, 0, 1)*255 + .5).astype("uint8"))
    im.resize((round(im.width*SHOW), round(im.height*SHOW)), Image.LANCZOS).save(OUT/"rope.webp", quality=94, method=6, exact=True)
    return im

def slab():
    """九宫格：正面 64×64 px（圆角 9），四周外扩给侧面和影子留位置。"""
    sc, ss = 2, 3; q = sc*ss; F, rad = 64, 9; ol, ot, orr, ob = 10, 8, 44, 54
    w, h = (ol+F+orr)*q, (ot+F+ob)*q; yy, xx = np.mgrid[0:h, 0:w]; x, y = (xx+.5)/q - ol, (yy+.5)/q - ot
    def sdf(ox, oy, inset=0, rr=rad):
        ax, ay = np.abs(x-ox-F/2)-(F/2-inset-rr), np.abs(y-oy-F/2)-(F/2-inset-rr)
        return np.hypot(np.maximum(ax, 0), np.maximum(ay, 0)) + np.minimum(np.maximum(ax, ay), 0) - rr
    aa = lambda d: np.clip(.5 - d*q*.7, 0, 1)
    out = np.zeros((h, w, 4))
    def over(c, a):
        A = np.clip(a, 0, 1)[..., None]; oa = A + out[..., 3:]*(1-A); out[..., :3] = (np.asarray(c)*A + out[..., :3]*out[..., 3:]*(1-A)) / np.maximum(oa, 1e-6); out[..., 3:] = oa
    for off, blur, a in (((15, 21), 9, .26), ((DX+3, DY+4), 3.2, .34)):                      # 远影、接触影
        over([.24, .14, .07], gaussian_filter(aa(sdf(*off)), blur*q)*a)
    n = T*q; strata = gaussian_filter(rng.normal(size=n), 1.6*ss/2); strata /= np.abs(strata).max()
    for i in range(n, -1, -1):                                                             # 侧面：由后往前一层层叠
        d = i/n; s = sdf(d*DX, d*DY); gy, gx = np.gradient(s); g = np.hypot(gx, gy)+1e-9
        lit = .80 + .06*(gx/g) - .12*(gy/g)                                                # 右侧面亮些，底面暗
        ply = .5 + .5*np.sin(d*2*np.pi*4.5)                                               # 四五层裱起来的纸板
        c = np.array([.95, .84, .65])*(1-.20*ply) + .06*strata[min(i, n-1)]
        if d > .84: c = np.array([.70, .17, .13])                                          # 最底一层红纸
        c = c*(1 - .10*d)
        over(np.clip(c*lit[..., None]*1.28, 0, 1), aa(s))
    face = sdf(0, 0); fa = aa(face)
    out[..., 3] *= 1 - fa                                                                  # 正面挖空，露出 CSS 里的纸纹
    gy, gx = np.gradient(face); g = np.hypot(gx, gy)+1e-9; nl = (-gx*.55 - gy*.83)/g       # 倒角高光 / 暗边
    bev = np.exp(-((face+.7)/.65)**2)*fa; over(np.where((nl > 0)[..., None], [1, 1, 1], [.62, .48, .30]), bev*np.abs(nl)*.8)
    over([.48, .36, .22], np.clip((face+4)/4, 0, 1)**2*fa*.10)
    corner = [(x-cx)**2 + (y-cy)**2 for cx in (6, F-6) for cy in (6, F-6)]                 # 描金线：四角内凹的委角
    box = np.maximum(np.abs(x-F/2), np.abs(y-F/2)) - (F/2-6); notch = 5.2 - np.sqrt(np.min(corner, 0)); ln = np.maximum(box, notch)
    over([.72, .57, .33], np.clip(1 - np.abs(ln)/.42, 0, 1)*.85); over([1, 1, 1], np.clip(1 - np.abs(ln+.55)/.4, 0, 1)*.5)
    pm = out.copy(); pm[..., :3] *= pm[..., 3:]; pm = pm.reshape(h//ss, ss, w//ss, ss, 4).mean((1, 3)); pm[..., :3] /= np.maximum(pm[..., 3:], 1e-6)
    im = Image.fromarray((np.clip(pm, 0, 1)*255 + .5).astype("uint8")); im.save(OUT/"slab.webp", lossless=True, method=6, exact=True); return im

def paper():
    n = 360; f = lambda a, b: gaussian_filter(rng.normal(size=(n, n)), (a, b), mode="wrap"); nm = lambda v: v/np.abs(v).max()
    v = .45*nm(f(.8, .8)) + .4*nm(f(.7, 5)) + .4*nm(f(5, .7)) + .5*nm(f(22, 22))
    c = np.array([252, 249, 241]) + v[..., None]*np.array([4.2, 4.8, 6.2]); im = Image.fromarray(np.clip(c, 0, 255).astype("uint8")); im.save(OUT/"paper.webp", quality=82); return im

r, s, p = rope(), slab(), paper()
for f in sorted(OUT.iterdir()): print(f.name, Image.open(f).size, f.stat().st_size//1024, "KB")
if len(sys.argv) > 1:
    bg = Image.new("RGBA", (r.width*3, r.height*3), (247, 244, 238, 255)); d = Image.new("RGBA", (bg.width, (Y1)*S*3), (252, 249, 241, 255)); bg.paste(d, (0, -Y0*S*3))
    bg.alpha_composite(r.resize(bg.size, Image.LANCZOS)); bg.convert("RGB").save(sys.argv[1])
