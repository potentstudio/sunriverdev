"""Make a house photo upright: find where the vertical edges of the building point (their vanishing point) and turn the
view so they are truly vertical. That takes out both a tilted camera (roll) and walls leaning in or out (camera pointed up or down)."""
import math, random
import numpy as np, cv2
from PIL import Image, ImageOps

def segments(gray):
    lsd = cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD)
    l = lsd.detect(gray)[0]
    return np.zeros((0, 4)) if l is None else np.asarray(l, dtype=np.float64).reshape(-1, 4)

def find_vp(im, mw=2400, top=0.0, bottom=1.0, seed=7):
    """Returns (V homogeneous in full-res pixel coords, stats, kept segments at mw scale)."""
    sc = mw / im.width
    small = im.resize((mw, round(im.height * sc)), Image.LANCZOS)
    gray = cv2.cvtColor(np.asarray(small.convert("RGB")), cv2.COLOR_RGB2GRAY)
    H, W = gray.shape; segs = []
    for x1, y1, x2, y2 in segments(gray):
        if y2 < y1: x1, y1, x2, y2 = x2, y2, x1, y1
        L = math.hypot(x2 - x1, y2 - y1)
        if L < 0.022 * W: continue
        ang = math.degrees(math.atan2(x2 - x1, y2 - y1))
        if abs(ang) > 9: continue
        my = (y1 + y2) / 2
        if my < top * H or my > bottom * H: continue
        segs.append((x1, y1, x2, y2, L, ang))
    if len(segs) < 6: return None, {"n": len(segs)}, segs, sc
    S = np.array(segs); cx, cy = W / 2, H / 2
    # work in centred coords scaled by W so the numbers are well conditioned
    P1 = np.c_[(S[:, 0] - cx) / W, (S[:, 1] - cy) / W, np.ones(len(S))]; P2 = np.c_[(S[:, 2] - cx) / W, (S[:, 3] - cy) / W, np.ones(len(S))]
    Ls = np.cross(P1, P2); Ls /= np.linalg.norm(Ls[:, :2], axis=1)[:, None]
    mid = (P1 + P2) / 2; dirs = P2[:, :2] - P1[:, :2]; dirs /= np.linalg.norm(dirs, axis=1)[:, None]; wt = S[:, 4]
    def err(V):   # angle (deg) between each segment and the line from its midpoint to V
        t = np.c_[V[0] - mid[:, 0] * V[2], V[1] - mid[:, 1] * V[2]]
        n = np.linalg.norm(t, axis=1); n[n == 0] = 1e-12; t /= n[:, None]
        c = np.abs(np.sum(t * dirs, axis=1)).clip(0, 1)
        return np.degrees(np.arccos(c))
    rng = random.Random(seed); best = (-1, None); idx = list(range(len(S))); TH = 0.45
    for _ in range(4000):
        i, j = rng.sample(idx, 2)
        V = np.cross(Ls[i], Ls[j])
        if np.linalg.norm(V) < 1e-12: continue
        V = V / np.linalg.norm(V)
        sc_ = wt[err(V) < TH].sum()
        if sc_ > best[0]: best = (sc_, V)
    V = best[1]
    for _ in range(4):      # refine on inliers
        inl = err(V) < TH
        A = Ls[inl] * np.sqrt(wt[inl])[:, None]
        V = np.linalg.svd(A)[2][-1]
    inl = err(V) < TH
    # back to full-res pixel coords (homogeneous)
    Wf, Hf = im.width, im.height
    Vp = np.array([V[0] * Wf + V[2] * Wf / 2, V[1] * Wf + V[2] * Hf / 2, V[2]])
    st = {"n": len(S), "inliers": int(inl.sum()), "inlier_len": round(float(wt[inl].sum()) / W, 2), "share": round(float(wt[inl].sum() / wt.sum()), 2)}
    return Vp, st, [s + (bool(k),) for s, k in zip(segs, inl)], sc

def upright_h(V, w, h, f):
    K = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1.0]]); Ki = np.linalg.inv(K)
    d = Ki @ V; d /= np.linalg.norm(d)
    if d[1] < 0: d = -d
    e = np.array([0, 1.0, 0]); ax = np.cross(d, e); s = np.linalg.norm(ax); c = float(d @ e)
    if s < 1e-12: R = np.eye(3)
    else:
        ax /= s; Kx = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        R = np.eye(3) + s * Kx + (1 - c) * (Kx @ Kx)
    roll = math.degrees(math.atan2(d[0], d[1])); pitch = math.degrees(math.asin(max(-1, min(1, d[2]))))
    return K @ R @ Ki, roll, pitch

def inside(quad, pts):
    for p in pts:
        s = []
        for i in range(4):
            a, b = quad[i], quad[(i + 1) % 4]
            s.append((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]))
        if not (all(v >= 0 for v in s) or all(v <= 0 for v in s)): return False
    return True

def warp_crop(im, Hm):
    w, h = im.size
    q = cv2.perspectiveTransform(np.array([[[0, 0], [w, 0], [w, h], [0, h]]], dtype=np.float64), Hm)[0]
    c = cv2.perspectiveTransform(np.array([[[w / 2, h / 2]]], dtype=np.float64), Hm)[0][0]
    lo, hi = 0.5, 1.2
    for _ in range(40):
        m = (lo + hi) / 2; rw, rh = w * m / 2, h * m / 2
        ok = inside(q, [(c[0] - rw, c[1] - rh), (c[0] + rw, c[1] - rh), (c[0] + rw, c[1] + rh), (c[0] - rw, c[1] + rh)])
        lo, hi = (m, hi) if ok else (lo, m)
    m = lo * 0.999; ow, oh = int(w * m), int(h * m)
    T = np.array([[1, 0, -(c[0] - ow / 2)], [0, 1, -(c[1] - oh / 2)], [0, 0, 1.0]])
    out = cv2.warpPerspective(np.asarray(im.convert("RGB")), T @ Hm, (ow, oh), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    return Image.fromarray(out), m

def load(path):
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


if __name__ == "__main__":
    # python3 tools/upright_photo.py IN OUT.webp [35mm-equivalent focal length, default 24] [output width, default 1600]
    # Needs opencv-python, numpy and Pillow (not part of the site build). Start from the original photo when there is one.
    import sys
    src, dst = sys.argv[1], sys.argv[2]
    f35 = float(sys.argv[3]) if len(sys.argv) > 3 else 24.0
    width = int(sys.argv[4]) if len(sys.argv) > 4 else 1600
    im = load(src)
    V, stats, _, _ = find_vp(im)
    if V is None:
        sys.exit("Not enough vertical edges found to straighten %s" % src)
    Hm, roll, pitch = upright_h(V, im.width, im.height, im.width * f35 / 36.0)
    out, keep = warp_crop(im, Hm)
    out.resize((width, round(out.height * width / out.width)), Image.LANCZOS).save(dst, "WEBP", quality=82, method=6)
    print("%s: tilt %+.2f deg, lean %+.2f deg, kept %.1f%% of the frame -> %s" % (src, roll, pitch, keep * 100, dst))
