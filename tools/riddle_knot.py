"""灯谜卡红绳的走线：对折绳打一个单结，在空中真实收紧，再接上顶部绳圈和卡片上的孔。"""
import numpy as np


def resample(p, n):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    u = np.linspace(0, d[-1], n)
    return np.stack([np.interp(u, d, p[:, k]) for k in range(3)], 1)


def min_gap(p, R):
    q = p[::8]
    L = np.linalg.norm(q[:, None] - q[None], axis=2)
    n = len(q)
    s = np.linalg.norm(np.diff(q, axis=0), axis=1).mean()
    return L[np.abs(np.subtract.outer(np.arange(n), np.arange(n))) > int(3.2 * R / s)].min()


def tighten(R, n=170, steps=7000):
    """两股各自受张力缩短；任何两段都不许靠近到一个直径以内，所以不会互相穿过去。"""
    t = np.linspace(-2.1, 2.1, 400)
    c = np.stack([(t**4 - 4*t**2 + 1.6) * 11, (t**3 - 3*t) * 13, -(t**5 - 10*t) * 3.6], 1)
    c[:, 2] *= np.clip((2.1 - np.abs(t)) / .12, 0, 1)
    tan = np.gradient(c, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    side = np.cross(tan, [0, 0, 1.])
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    ropes = []
    for sg in (1, -1):
        q = c + sg * side * R * 1.15
        ends = [[q[k, 0] * 0 + sg * np.sign(side[k, 0] or 1) * R * 1.2, np.sign(q[k, 1]) * 75, 0] for k in (0, -1)]
        ropes.append(resample(np.vstack([ends[0], q, ends[1]]), n))
    A, B = ropes
    idx = np.arange(2 * n)
    seg = idx // n
    for it in range(steps):
        for o in (A, B):
            o[1:-1] += .10 * (o[2:] + o[:-2] - 2 * o[1:-1])
        if it % 8 == 0:
            A, B = resample(A, n), resample(B, n)
        P = np.vstack([A, B])
        step = max(np.linalg.norm(np.diff(A, axis=0), axis=1).mean(), .3)
        near = (np.abs(idx[:, None] - idx[None]) < np.ceil(2.9 * R / step)) & (seg[:, None] == seg[None])
        for _ in range(3):
            D = P[:, None] - P[None]
            L = np.sqrt((D**2).sum(2)) + 1e-9
            overlap = np.clip(2.06 * R - L, 0, None) * ~near
            push = .5 * np.einsum("ij,ijk->ik", overlap / L, D) / np.maximum(1, (overlap > 0).sum(1) * .5)[:, None]
            push[[0, n - 1, n, 2 * n - 1]] = 0
            P = P + np.clip(push, -.6, .6)
        A, B = P[:n], P[n:]
        if it % 1400 == 0:
            print(it, "绳长", round(np.linalg.norm(np.diff(A, axis=0), axis=1).sum(), 1))
    return [o if o[0, 1] < o[-1, 1] else o[::-1] for o in (A, B)]


def knot_path(R, T, hole_y):
    A, B = tighten(R)
    P = np.vstack([A, B])
    ys = np.arange(-70, 70, .5)                      # 同一高度上穿过的绳段多于两根，就是结的范围
    cross = sum(((o[:-1, 1][:, None] - ys) * (o[1:, 1][:, None] - ys) < 0).sum(0) for o in (A, B))
    lo, hi = ys[cross > 2].min() - R, ys[cross > 2].max() + R
    cy, half = (lo + hi) / 2, (hi - lo) / 2
    mid = P[(P[:, 1] > lo) & (P[:, 1] < hi)]
    cx = (mid[:, 0].max() + mid[:, 0].min()) / 2
    print("结的大小", np.ptp(mid[:, 0]).round(1), np.ptp(mid[:, 1]).round(1))
    ky = -half - 9                                   # 结的下沿离卡片上沿约 9px
    A, B = [o - [cx * .5, cy - ky, 4] for o in (A, B)]
    A, B = [o[(o[:, 1] > ky - half - 5) & (o[:, 1] < ky + half + 4)] for o in (A, B)]
    if A[0, 0] > B[0, 0]:
        A, B = B, A                                  # A 从左上进
    top = ky - half - 13
    th = np.linspace(0, np.pi, 30)
    arc = np.stack([-8.6 * np.cos(th), top - 9.4 * np.sin(th), np.full(30, -3.)], 1)
    down = [np.array([[0, 3, R*1.3], [0, 10, R*1.35], [0, hole_y - 5, R*1.1], [0, hole_y - 1.5, -.5],
                      [0, hole_y + .5, -6], [0, hole_y + 1, -24]]),
            np.array([[1.2, 1, -T - R*1.2], [1.2, hole_y + 6, -T - R*1.2]])]
    if A[-1, 2] < B[-1, 2]:
        down = down[::-1]
    full = resample(np.vstack([down[0][::-1], A[::-1], arc, B, down[1]]), 1500)
    for _ in range(90):
        full[1:-1] = .25 * full[:-2] + .5 * full[1:-1] + .25 * full[2:]
    print("最近距离/直径", round(min_gap(full, R) / (2 * R), 2), "上沿", full[:, 1].min().round(1), "宽", np.ptp(full[:, 0]).round(1))
    return resample(full, 3000)
