"""joins.py FROM TO A_FOLDER A_LAST B_FOLDER OUT [--w N] [--only j,j,...] [--jobs N]: how one place turns into the next. No two flights do it the same way.
Every flight hands over in a way that belongs to what you follow: an ember burns through the picture, a letter opens on a drawing of where it is going, leaves cover the view, rain falls on it, a gate opens on another place.
JOINS (ways_calm.py) says how: `kind`, `long` = frames it takes, `a` = for how many of them the first place goes on, `b` = the frame at which the second one starts to move, `turn` = when the picture is mostly the second one.
A_FOLDER and B_FOLDER hold every frame at 60 a second, named 0001.png on; OUT gets `long` frames named the same way. The last frame of A_FOLDER that belongs to the flight is A_LAST."""
import math, os, sys, numpy as np, OpenImageIO as oiio
from multiprocessing import Pool
import glide
HERE = os.path.dirname(os.path.abspath(__file__))
def arg(name, d=None): return type(d)(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else d
def read(path, w=0):
    b = oiio.ImageBuf(path)
    if w and b.spec().width != w: b = oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, w, 0, round(w * b.spec().height / b.spec().width), 0, 1, 0, b.spec().nchannels))
    return b.get_pixels(oiio.FLOAT)
def write(path, a, seed=0):
    a = np.clip(a, 0, 1).astype("f4"); a = np.round(a * 255 + (np.random.default_rng(seed).random(a.shape[:2] + (1,), dtype="f4") - .5) * .7).clip(0, 255).astype("u1"); s = oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], oiio.UINT8); s.attribute("png:compressionLevel", 3); b = oiio.ImageBuf(s); b.set_pixels(s.roi, a); b.write(path)
def soft(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, k): return a + (b - a) * k
def hexed(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], "f4") / 255
def blur(a, r):
    """A gaussian of about r pixels."""
    one = a.ndim == 2; a = a[..., None] if one else a; b = oiio.ImageBuf(np.ascontiguousarray(a, "f4")); k = oiio.ImageBufAlgo.make_kernel("gaussian", r * 3, 1); k2 = oiio.ImageBufAlgo.make_kernel("gaussian", 1, r * 3); o = oiio.ImageBufAlgo.convolve(oiio.ImageBufAlgo.convolve(b, k), k2).get_pixels(oiio.FLOAT); return o[..., 0] if one else o
def cloud(h, w, cells, octaves=5, rough=.55, seed=0):
    """Soft noise between 0 and 1, `cells` blobs to the height of the picture at its coarsest."""
    r = np.random.default_rng(seed); out = np.zeros((h, w), "f4"); amp = 1.; tot = 0.
    for i in range(octaves):
        n = cells * 2 ** i; m = int(math.ceil(n * w / h)) + 3; n = int(math.ceil(n)) + 3
        if n > h: break
        g = oiio.ImageBuf(r.random((n, m, 1)).astype("f4")); s = h / (cells * 2 ** i); big = oiio.ImageBufAlgo.resize(g, "cubic", roi=oiio.ROI(0, int(m * s), 0, int(n * s), 0, 1, 0, 1)).get_pixels(oiio.FLOAT)[..., 0]; o = int(s); out += amp * big[o:o + h, o:o + w]; tot += amp; amp *= rough
    out /= tot; lo, hi = np.percentile(out, (.5, 99.5)); return np.clip((out - lo) / (hi - lo), 0, 1)
def taken(a, x, y):
    """The picture at any places (pixels), bilinear."""
    h, w = a.shape[:2]; x = np.clip(x, 0, w - 1.001); y = np.clip(y, 0, h - 1.001); i, j = x.astype("i4"), y.astype("i4"); f, g = (x - i).astype("f4"), (y - j).astype("f4")
    if a.ndim == 3: f, g = f[..., None], g[..., None]
    F = a.reshape(h * w, -1) if a.ndim == 3 else a.reshape(-1); k = j * w + i; return (F[k] * (1 - f) + F[k + 1] * f) * (1 - g) + (F[k + w] * (1 - f) + F[k + w + 1] * f) * g
def field(h, w): y, x = np.mgrid[0:h, 0:w].astype("f4"); return (x + .5) / h, (y + .5) / h          # both in picture heights
def sprinkle(out, x, y, r, c):
    """Adds small round lights. x, y, r in pixels, c a colour each."""
    h, w = out.shape[:2]
    for X, Y, R, C in zip(x, y, r, c):
        n = int(R * 3) + 1; i, j = int(X), int(Y); x0, x1, y0, y1 = max(i - n, 0), min(i + n + 1, w), max(j - n, 0), min(j + n + 1, h)
        if x0 >= x1 or y0 >= y1: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]; out[y0:y1, x0:x1] += np.exp(-((xx + .5 - X) ** 2 + (yy + .5 - Y) ** 2) / (R * R))[..., None].astype("f4") * C

# ---------------------------------------------------------------- DOOMSDAY to Claudhino: the ember burns a hole in the picture, and the night is behind it
def burn_ready(h, w, J):
    x, y = field(h, w); c = np.array(J.get("at", glide_hand())) * (w / h, 1); r = np.random.default_rng(4); low, mid, fine = cloud(h, w, 2.6, 4, .55, 3), cloud(h, w, 9, 5, .6, 5), cloud(h, w, 46, 4, .6, 7)
    a = np.arctan2(y - c[1], x - c[0]); d = np.hypot(x - c[0], (y - c[1])) * (1 + .16 * np.sin(a * 2 + 1.) + .08 * np.sin(a * 5 + 2)); d = d + (low - .5) * .34 * soft(.0, .5, d) + (mid - .5) * .15 * soft(0, .2, d) + (fine - .5) * .022
    # sparks that fly ahead set light to it here and there, a little later
    for i in range(9): q = c + (r.uniform(-.75, .95), r.uniform(-.38, .5)); e = np.hypot(x - q[0], y - q[1]); far = np.hypot(*(q - c)); d = np.minimum(d, e * 1.05 + far * .72 + .12 + (mid - .5) * .14 + (fine - .5) * .024)
    m = 520; seeds = r.random((m, 8)); return dict(d=d.astype("f4"), mid=mid, fine=fine, seeds=seeds, c=c)
def burn(a, b, t, j, J, R):
    h, w = a.shape[:2]; r = -.03 + 1.62 * t ** 1.75; s = r - R["d"]; glow = .82 + .36 * np.sin(j * .9 + R["fine"] * 21) * (.4 + .6 * R["mid"])
    # the paper browns and blackens in front of the fire
    near = np.exp(np.clip(s, -9, 0) / .062); char = np.exp(np.clip(s, -9, 0) / .021); tone = a * (1 - near[..., None] * (.45, .62, .78)) * (1 - .97 * char[..., None] ** .8)
    lit = np.exp(-np.clip(s, 0, 9) / .11)[..., None] * hexed("#ff7a26") * .22 * soft(0, .02, s)[..., None]
    out = mix(tone, b + lit * (.35 + b), soft(0., .0035, s)[..., None])
    line = np.exp(-((s + .0035) / .0042) ** 2) * glow; seam = np.exp(-((s + .012) / .013) ** 2) * (.3 + .7 * R["mid"]) * glow; wide = np.exp(-np.abs(s) / .05)
    out = out + line[..., None] * np.array((1.5, 1.05, .5), "f4") + seam[..., None] * np.array((1.05, .3, .05), "f4") + wide[..., None] * np.array((.30, .085, .012), "f4") * (1 - .5 * t)
    # sparks leave the edge and rise
    q = R["seeds"]; born = q[:, 0] * J["long"]; age = (j - born) / 60; on = (age > 0) & (age < .35 + q[:, 1] * .9)
    if on.any():
        g = q[on]; e = age[on]; u = (born[on] / J["long"]); rad = np.maximum(-.03 + 1.62 * u ** 1.75, 0); an = g[:, 2] * math.tau; px = R["c"][0] + np.cos(an) * rad * (.9 + .2 * g[:, 3]) + (g[:, 4] - .35) * .34 * e + .015 * np.sin(e * 9 + g[:, 5] * 6); py = R["c"][1] + np.sin(an) * rad * (.9 + .2 * g[:, 3]) - (.12 + .3 * g[:, 5]) * e
        k = np.sin(np.clip(e / (.35 + g[:, 1] * .9), 0, 1) * math.pi) ** .6; sprinkle(out, px * h, py * h, (.0010 + .0016 * g[:, 6] ** 2) * h, (k[:, None] * np.array((1.5, .74, .22)) * (.6 + .8 * g[:, 7:8])).astype("f4"))
    return out

# ---------------------------------------------------------------- Jane to Cysense: the picture lies on water, and the first drops of the rain bring the next place with them
def rain_ready(h, w, J):
    r = np.random.default_rng(12); c = np.array(J.get("at", glide_hand())) * (w / h, 1); D = [(c[0], c[1], 0., 1.25)]
    for i in range(1, 30): D.append((r.uniform(.02, w / h - .02), r.uniform(.03, .97), .16 + .56 * (i / 29) ** .8 + r.uniform(-.02, .02), r.uniform(.5, .9)))
    x, y = field(h, w); return dict(D=D, x=x, y=y, wob=cloud(h, w, 5, 4, .5, 9))
def rain(a, b, t, j, J, R):
    h, w = a.shape[:2]; x, y = R["x"], R["y"]; gx = np.zeros((h, w), "f4"); gy = np.zeros((h, w), "f4"); m = np.zeros((h, w), "f4"); sec = t * J["long"] / 60
    for X, Y, at, big in R["D"]:
        age = sec - at * J["long"] / 60
        if age <= 0: continue
        dx, dy = x - X, (y - Y) * 1.0; d = np.hypot(dx, dy) + 1e-5; front = (.95 * big + .1) * age ** .86; lam = .062 + .02 * age; u = (d - front) / lam; env = np.where(u < 0, np.exp(-(u / 2.6) ** 2), np.exp(-(u / .55) ** 2)) * big * math.exp(-age * .85) * min(age / .05, 1); s = np.cos(u * math.tau) * env; gx += dx / d * s; gy += dy / d * s
        m = np.maximum(m, soft(.0, .085, front - d + (R["wob"] - .5) * .05))
    m = np.maximum(m, soft(.8, 1., np.float32(t))); push = .0125 * h; sx, sy = x * h - .5 + gx * push, y * h - .5 + gy * push; A, B = taken(a, sx, sy), taken(b, sx, sy); out = mix(A, B, m[..., None])
    shine = np.clip(-gx * .5 - gy * .85, 0, 3); dark = np.clip(gx * .5 + gy * .85, 0, 3); sky = mix(hexed("#ffd9c0"), hexed("#cfeae6"), np.clip(m, 0, 1)[..., None]); edge = np.exp(-((m - .5) / .28) ** 2) * (m > .01) * (m < .99)
    return out * (1 - .30 * np.clip(dark, 0, 1.4)[..., None]) + (shine ** 1.7 * .34)[..., None] * sky + (edge * .05)[..., None] * sky

def glide_hand(): return (.41, .43)

# ---------------------------------------------------------------- More to About: through a cherry in bloom that brushes past the lens (crew/passage/blossom.py)
def blossom_ready(h, w, J): return dict(wob=cloud(h, w, 4, 3, .5, 51))
def blossom(a, b, t, j, J, R):
    L = layer("blossom", min(max(j + 1, 45), 109), a.shape[1], 0) * float(1 - soft(J["long"] - 9, J["long"] - 1, j)); k = soft(-5.5, 5.5, np.float32(j - J["turn"]) + (R["wob"] - .5) * 9)[..., None]; return a * (1 - k) + over(b, L) * k          # the bough on this side hangs in More's canyon itself. It is drawn from 45 to 109: before that nothing of it shows, and after that it is all but gone

# ---------------------------------------------------------------- Cysense to Futures: the rain stands still, and one drop of it holds the winter. A few pictures of what lies around are all it needs (crew/passage/drop-*.png): light is bent at the drop's skin as in any raindrop, twice, so the other place hangs in it upside down, turns over as we come close, and is all there is once we are inside
WATER = 1.333; BEAD = .005
def halves():
    """Each picture and its halves down to a few pixels, kept beside it, so that a small drop shows all of it without a flicker, and every process reads the same memory."""
    d = f"{HERE}/crew/passage/"; 
    for n in (f"{d}drop-near-24", f"{d}drop-near-60"):
        if os.path.exists(n + ".png") and not (os.path.exists(n + ".npy") and os.path.getmtime(n + ".npy") > os.path.getmtime(n + ".png")): np.save(n + ".npy", read(n + ".png")[..., :3].astype("f2"))
    for k in ("winter", "gorge"):
        p = f"{d}drop-{k}.png"
        if os.path.exists(f"{d}drop-{k}-0.npy") and os.path.getmtime(f"{d}drop-{k}-0.npy") > os.path.getmtime(p): continue
        a = read(p)[..., :3]; i = 0
        while a.shape[0] >= 16: np.save(f"{d}drop-{k}-{i}.npy", np.concatenate([a, a[:, :1]], 1).astype("f2")); h, w = a.shape[:2]; a = oiio.ImageBufAlgo.resize(oiio.ImageBuf(np.ascontiguousarray(a)), "box", roi=oiio.ROI(0, w // 2, 0, h // 2, 0, 1, 0, 3)).get_pixels(oiio.FLOAT); i += 1
def around(P, d, foot):
    """What lies in these directions. foot: the angle one sample stands for."""
    s = d.shape; d = d.reshape(-1, 3); az = np.arctan2(d[:, 0], d[:, 1]) / math.tau + .5; el = .5 - np.arcsin(np.clip(d[:, 2], -1, 1)) / math.pi; lev = np.clip(np.log2(np.maximum(foot.ravel(), 1e-9) * (P[0].shape[1] - 1) / math.tau), 0, len(P) - 1.001); i = lev.astype("i4"); k = (lev - i).astype("f4"); out = np.zeros(d.shape, "f4")
    for n in np.unique(i):
        for m, g in ((n, 1 - k), (n + 1, k)): q = np.flatnonzero(i == n); H, W = P[m].shape[0], P[m].shape[1] - 1; out[q] += taken(P[m], az[q] * W - .5, el[q] * H - .5).astype("f4") * g[q, None]
    return out.reshape(s)
def closer(see, d, foot, near, M, lens):
    """What lies in the middle of the first look, from a picture taken with a longer lens, wherever the drop magnifies more than the picture of everything can give."""
    fine = 2.4 * 18 / lens * 2 / near.shape[1]; v = d @ M; z = np.maximum(-v[..., 2], 1e-3); x, y = v[..., 0] / z * lens / 18, v[..., 1] / z * lens / 18 * 16 / 9; k = (1 - soft(.86, .99, np.maximum(np.abs(x), np.abs(y)))) * (v[..., 2] < 0) * (1 - soft(fine, fine * 1.8, foot))
    if k.max() <= 0: return see
    h, w = near.shape[:2]; return see * (1 - k[..., None]) + taken(near, (x + 1) / 2 * w - .5, (1 - y) / 2 * h - .5).astype("f4") * k[..., None]
def bent(d, n, eta):
    """A ray through a skin of water; n looks towards where it comes from. Also how much of the light is thrown back."""
    c = -(d * n).sum(-1, keepdims=True); t = np.sqrt(np.maximum(1 - eta * eta * (1 - c * c), 0)); a, b = (1., 1 / eta) if eta < 1 else (eta, 1.); F = (((a * c - b * t) / (a * c + b * t)) ** 2 + ((a * t - b * c) / (a * t + b * c)) ** 2) / 2; return eta * d + (eta * c - t) * n, F
def drop_ready(h, w, J):
    A, B = glide.ways("cysense")["out"], glide.ways("futures")["in"]; d = f"{HERE}/crew/passage/"; get = lambda k: [np.load(f"{d}drop-{k}-{i}.npy", mmap_mode="r") for i in range(sum(f.startswith(f"drop-{k}-") and f[-5].isdigit() and f.endswith(".npy") for f in os.listdir(d)))]
    return dict(near=[(np.load(f"{d}drop-near-{l}.npy", mmap_mode="r"), float(l)) for l in ("24", "60") if os.path.exists(f"{d}drop-near-{l}.npy")], aim=glide.turned(np.array([[0, 0, 0, *J["aim"], 0, 24.]]))[0][0], A=A, B=B, MA=glide.turned(A)[0], MB=glide.turned(B)[0], C=np.array(glide.plans()["WAYS"]["cysense"]["out"]["drop"], float), winter=get("winter"), gorge=get("gorge"))
def drop(a, b, t, j, J, R):
    h, w = a.shape[:2]; na, nb = J["a"], J["b"]; A, B = R["A"], R["B"]; n = len(A); i = n - na + min(j, na - 1); k = min(max(0, j - nb), len(B) - 1); past = min(max(j - na + 1, 0) / J["open"], 1.); M = R["MA"][i]; c = (R["C"] - A[i, :3]) / BEAD; c = c * (1 - past) ** 2; D = float(np.linalg.norm(c)); zoom = float(mix(A[i, 6], B[k, 6], soft(0, 1, np.float32(past)))) / 18; whole = float(soft(nb + 8, nb + 36, np.float32(j)))
    if whole >= 1: return b
    one = 2 / w / zoom; v = M.T @ c; size = math.tan(math.asin(1 / D)) / one if D > 1.02 else 1e9          # how many pixels it measures from its middle to its edge
    full = size > .56 * w; ss = 4 if size < 40 else 2 if size < 460 else 1
    if full: x0, x1, y0, y1 = 0, w, 0, h
    else:
        if v[2] > 0: return a
        px, py = (v[0] / -v[2] * zoom + 1) / 2 * w, (1 - v[1] / -v[2] * zoom * w / h) / 2 * h; e = size * 1.08 + 3; x0, x1, y0, y1 = max(int(px - e), 0), min(int(px + e) + 2, w), max(int(py - e), 0), min(int(py + e) + 2, h)
        if x1 <= x0 or y1 <= y0: return a
    X, Y = np.meshgrid((np.arange((x1 - x0) * ss) + .5) / ss + x0, (np.arange((y1 - y0) * ss) + .5) / ss + y0); X, Y = (X / w * 2 - 1) / zoom, (1 - Y / h * 2) / zoom * h / w; d = np.stack([X, Y, -np.ones_like(X)], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True)
    # touching it sends one small wave over its skin
    age = (j - na - 6) / 60.
    if 0 < age < 1.3: ax = np.hypot(X, Y) + 1e-6; f = ax - age * 1.05; ring = np.sin(f * 21.) * np.exp(-(f / .16) ** 2) * .0085 * math.exp(-age * 2.) * min(age / .08, 1.); d[..., 0] += X / ax * ring; d[..., 1] += Y / ax * ring; d /= np.linalg.norm(d, axis=-1, keepdims=True)
    d = d @ M.T; go = (d @ c)[..., None]; back = 0.
    if D > 1.: q = np.sqrt(np.maximum(1 - (D * D - go * go), 0)); p = d * (go - q) - c; p /= np.linalg.norm(p, axis=-1, keepdims=True); in_, F = bent(d, p, 1 / WATER); back = d - 2 * (d * p).sum(-1, keepdims=True) * p
    else: p = np.broadcast_to(-c, d.shape); in_, F = bent(d, np.broadcast_to(-c / max(D, 1e-9), d.shape), 1 / WATER)
    def leave(p, d1): e = (p * d1).sum(-1, keepdims=True); p2 = p + d1 * (np.sqrt(np.maximum(e * e - (p * p).sum(-1, keepdims=True) + 1, 0)) - e); p2 /= np.linalg.norm(p2, axis=-1, keepdims=True); return bent(d1, -p2, WATER)
    out, F2 = leave(p, in_); skin = float(soft(.45, 1.25, np.float32(D)))
    if skin < 1: out = out * skin + leave(np.broadcast_to(-c, d.shape), d)[0] * (1 - skin)
    out /= np.linalg.norm(out, axis=-1, keepdims=True); look = B[k].copy(); look[3:6] = mix(np.array((*J["aim"], 0.)), B[k, 3:6], float(soft(.02, .6, np.float32(past)))); turn = R["MA"][-1] @ glide.turned(look[None])[0][0].T; foot = np.sqrt(np.maximum(np.linalg.norm(np.gradient(out, axis=1), axis=-1) * np.linalg.norm(np.gradient(out, axis=0), axis=-1), 1e-12))
    def far_(o):
        p = around(R["winter"], o, foot)
        for pic_, l_ in R["near"] if size > 120 else (): p = closer(p, o, foot, pic_, R["MB"][0] if l_ < 40 else R["aim"], l_)
        return p
    # red bends a little less than blue
    see = np.empty(out.shape, "f4")
    if 25 < size < 1e8:
        for ch, g in enumerate((-.0054, 0., .0126)): o = d + (out - d) * (1 + g * (.3 + .7 * float(soft(1.8, 3.4, np.float32(D))))); see[..., ch] = far_((o / np.linalg.norm(o, axis=-1, keepdims=True)) @ turn)[..., ch]
    else: see = far_(out @ turn)
    if D > 1.: lit = around(R["gorge"], back, foot * 1.5); see = see * (1 - F * skin) * (1 - F2 * skin) + (lit + 7 * np.maximum(lit - .72, 0)) * F * skin
    if D > 1.:          # the break in the storm on its shoulder, the lamps along the road on its belly
        for az, el, wide, c_, k_ in ((-100, 40, 15, (.80, .95, 1.), .62), (-84, 27, 6, (.80, .95, 1.), .4), (118, -32, 9, (1., .62, .26), .5), (96, -38, 5, (1., .62, .26), .42)): u_ = np.degrees(np.arccos(np.clip(back @ glide.heading(az, el), -1, 1))); see += (soft(1., .35, u_ / wide) * k_ * float(soft(1.25, 2.1, np.float32(D))))[..., None] * np.array(c_, "f4")
    see = see * (1 + .3 * float(soft(12, 400, np.float32(D)))); m = np.clip((math.asin(1 / D) - np.arccos(np.clip(go[..., 0] / D, -1, 1))) / (one / ss) + .5, 0, 1)[..., None] if D > 1.02 else np.ones((*go.shape[:2], 1)); m = m * float(1 - soft(1500, 2300, np.float32(D)))
    if ss > 1: s = (y1 - y0, ss, x1 - x0, ss); see = (see * m).reshape(*s, 3).mean((1, 3)); m = m.reshape(*s, 1).mean((1, 3))
    else: see = see * m
    pic = a.copy(); pic[y0:y1, x0:x1] = pic[y0:y1, x0:x1] * (1 - m) + see
    if 3 < size < 1.2 * w and past <= 0:          # its own light, a little beyond its edge
        glow = np.zeros_like(pic); glow[y0:y1, x0:x1] = np.maximum(see - .3 * m, 0); g_ = max(2, min(size * .3, w / 26)); pic = pic + blur(glow, g_) * .3 * float(1 - soft(.5 * w, 1.1 * w, np.float32(size)))
    return pic if not whole else pic * (1 - whole) + b * whole

# ---------------------------------------------------------------- Futures to More: up into the sky and down on its other side. Both cameras turn alike, so the aurora on the one side runs over into morning cloud on the other
def sky_ready(h, w, J): B = glide.ways("more")["in"]; return dict(rows=B, M=glide.turned(B)[0], wide=cloud(h, w, 1.5, 3, .5, 41), wisps=cloud(h, w, 7, 5, .55, 42))
def sky(a, b, t, j, J, R):
    h, w = a.shape[:2]; row = R["rows"][j]; f = 18 / row[6]; X, Y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2); d = np.stack([X * f, Y * f * h / w, -np.ones_like(X)], -1); d = ((d / np.linalg.norm(d, axis=-1, keepdims=True)) @ R["M"][j].T).astype("f4")
    # how far over the top each point lies: 0 where the first look is, growing the way the camera turns
    c = glide.heading(66., 66.); e = glide.heading(101., 4.); e = e - c * (e @ c); e /= np.linalg.norm(e); far = np.degrees(np.arctan2(d @ e, d @ c)) + (R["wide"] - .5) * 16 + (R["wisps"] - .5) * 7
    seam = 78 - 134 * float(soft(0, 1, np.float32(t))) ** 1.05; late = 15 * blur(a.max(-1), max(2, w // 320)); k = soft(-19, 19, far - seam - late)[..., None]; k = np.maximum(k, (t - .94) / .06); return a * (1 - k) + b * k      # the bright curtains go last

# ---------------------------------------------------------------- Jane to Cysense: down through the lake among the lanterns, beneath them, and up out of the pool below the falls (crew/passage/plunge.py)
def flat(name, i, w): return passage(name, i, w)[..., :3]
def lens(pic, R, gx, gy): h = pic.shape[0]; return taken(pic, R["x"] * h - .5 + gx * h, R["y"] * h - .5 + gy * h)
def dive_ready(h, w, J):
    x, y = field(h, w); r = np.random.default_rng(6); n = 58; drops = np.column_stack([r.uniform(.02, w / h - .02, n), r.uniform(.02, .96, n), .0035 + .017 * r.random(n) ** 2.6, r.uniform(.3, 1.1, n), r.uniform(0, .16, n)])
    return dict(x=x, y=y, w=w, run=blur(cloud(h * 2, w, 5.5, 3, .5, 14), max(2, w // 240)), sheet=blur(cloud(h, w, 2.6, 2, .5, 15), max(3, w // 90)), drops=drops)
def glassline(i, h, w):
    """How far under water each point of the front glass is, in picture heights, as plunge.py worked it out from its waves."""
    draft = "--draft" in sys.argv; d = [f"{HERE}/crew/passage/plunge{k}-line" for k in (("-all", "") if draft else ("-big-all",))]; f = next((f"{q}/{i:04d}.npy" for q in d if os.path.exists(f"{q}/{i:04d}.npy")), None)
    if f is None: raise RuntimeError(f"no waterline {i}")
    a = np.load(f); y, x = np.meshgrid((np.arange(h) + .5) / h * a.shape[0] - .5, (np.arange(w) + .5) / w * a.shape[1] - .5, indexing="ij"); return taken(a[..., None].astype("f4"), x.astype("f4"), y.astype("f4"))[..., 0] / a.shape[0]
def dive(a, b, t, j, J, R):
    h, w = R["x"].shape; d, n = J["down"], J["under"]; i = j - d + 1
    if i < 1: return a
    if i <= 14: k = float(soft(0, 15, np.float32(i))); return a * (1 - k) + flat("plunge", i, w) * k          # the same lake, the same second, the same camera
    if j < J["b"]: return flat("plunge", i, w)
    # the water sinks past the glass, and what is above it is Cysense; it runs off in a sheet, then in drops
    age = max(i - (J["b"] - d + 1) - 5, 0) / 60.; wet = math.exp(-age * 4.6); L = glassline(i, h, w) if i <= n else np.full((h, w), -9., "f4"); q = int(min(age * 1.05, .98) * h); run = R["run"][h - q:2 * h - q]; gy, gx = np.gradient(run); sy, sx = np.gradient(R["sheet"]); film = np.exp(np.minimum(L, 0) / .12); k1, k2 = .55 * wet, film
    B = lens(b, R, (gx * k1 * .036 + sx * k2 * .06) * h, (gy * k1 * .022 + sy * k2 * .10) * h + .012 * wet - .035 * np.exp(np.minimum(L, 0) / .02)) if wet > .01 or i <= n else b.copy()
    # drops that stay on the glass a moment longer
    for X, Y, rad, life, slip in R["drops"]:
        fade_ = float(1 - soft(life * .62, life * .62 + .22, np.float32(age))) * float(soft(0, .05, np.float32(age)))
        if fade_ <= .01: continue
        cy = Y + slip * age * age * 1.6; e = int(rad * 1.5 * h) + 2; px, py = int(X * h), int(cy * h); x0, x1, y0, y1 = max(px - e, 0), min(px + e, w), max(py - e, 0), min(py + e, h)
        if x1 - x0 < 3 or y1 - y0 < 3: continue
        u, v = (R["x"][y0:y1, x0:x1] - X) / rad, (R["y"][y0:y1, x0:x1] - cy) / (rad * 1.12); rr = u * u + v * v; k = (1 - soft(.8, 1., rr)) * fade_; m = 5.5; col_ = taken(b, (X - u * rad * m) * h, (cy - v * rad * m) * h); rim = soft(.35, 1., rr); col_ = col_ * (1.1 - .7 * rim)[..., None] + np.exp(-((u + .3) ** 2 + (v + .42) ** 2) / .045)[..., None] * .22; B[y0:y1, x0:x1] = mix(B[y0:y1, x0:x1], col_, k[..., None])
    if i > n: return B
    U = flat("plunge", i, w); m = soft(-.0022, .0022, -L); out = mix(U, B, m[..., None]); edge = np.exp(-((L + .004) / .0042) ** 2); return out * (1 - .6 * edge)[..., None]          # the dark brim where the water climbs the glass

# ---------------------------------------------------------------- Claudhino to GAMBIT: up into a bank of real cloud over the gorge (crew/passage/cloudbake.py, vapour.py), and out of the sea of cloud into the morning
def passage(name, i, w):
    """One frame of a film from crew/passage: NAME-big-all for the finished flight. A draft makes do with NAME-all or the nearest frame of NAME."""
    draft = "--draft" in sys.argv
    for d in (f"{HERE}/crew/passage/{name}-all", f"{HERE}/crew/passage/{name}") if draft else (f"{HERE}/crew/passage/{name}-big-all",):
        if os.path.exists(f"{d}/{i:04d}.png"): return read(f"{d}/{i:04d}.png", w)
    if not draft: raise RuntimeError(f"no frame {i} of {name}-big-all")
    have = [int(f[:-4]) for f in os.listdir(f"{HERE}/crew/passage/{name}") if f[:4].isdigit()]
    return read(f"{HERE}/crew/passage/{name}/{min(have, key=lambda k: abs(k - i)):04d}.png", w)
def over(pic, L): return pic * (1 - L[..., 3:4]) + L[..., :3]
def layer(name, i, w, edge=1.):
    """One frame of a film with a clear ground. What reads the file has already multiplied its colour by how much of it is there."""
    a = np.clip(passage(name, i, w), 0, 1)
    if not edge: return a
    k = blur(a[..., 3], max(2, round(w / 640))); return np.concatenate([a[..., :3] * (k / np.maximum(a[..., 3], .02)).clip(0, 1.6)[..., None], k[..., None]], -1)
def clouds_ready(h, w, J):
    c = cloud(h, w, 1.6, 4, .55, 21); x, y = field(h, w); d = np.hypot(x - .425 * w / h, y - .415) / (.072 * w / h); m = (1 - soft(.62, 1.2, d)).astype("f4"); return dict(soft_=(c - c.min()) / (c.max() - c.min()), spot=m[..., None], round_=np.maximum(blur((1 - m)[..., None], w // 14), 1e-3))
def mist(im, much, R):
    """The paper plane goes into the cloud and out of it again: where it flies, the picture gives way to what surrounds it."""
    if much <= 0: return im
    m = R["spot"] * much; return im * (1 - m) + blur(im * (1 - R["spot"]), im.shape[1] // 14) / R["round_"] * m
def clouds(a, b, t, j, J, R):
    """Both cameras are inside real cloud here (crew/passage/vapour.py), so one only has to give way to the other, a drift at a time. The plane turns meanwhile, unseen."""
    u = float(j) / (J["long"] - 1); k = soft(0, 1, (u * 1.7 - R["soft_"]) / .7)[..., None]; a = mist(a, float(soft(2, 17, np.float32(j))), R) if j < J["long"] - 1 else a; b = mist(b, 1 - float(soft(22, 40, np.float32(j))), R); return a * (1 - k) + b * k          # nothing of the second at the start, all of it at the end

# ---------------------------------------------------------------- GAMBIT to Jane: both cameras fly the same line, one over the wooden city on the table and one over the real one. The real moon rises in the paper one, and its light runs down the canal and over the roofs
def model_ready(h, w, J):
    B = glide.ways("jane")["in"]; names = {d: [int(f[:4]) for f in os.listdir(d) if f.endswith(".exr")] for d in (f"{HERE}/crew/jane/maps-big", f"{HERE}/crew/jane/maps") if os.path.isdir(d)}; d = next(d for d in names if len(names[d]) > 70); return dict(rows=B, M=glide.turned(B)[0], wob=cloud(h, w, 5, 4, .55, 33), folder=d, maps=np.array(sorted(names[d])))
def model_when(h, w, j, R):
    """When the change reaches each point, 0 to 1: outwards from the moon over the sky, and from the horizon down through the streets towards us, one roof after the other."""
    have = R["maps"]; F = have[int(np.argmin(np.abs(have - (j + 1))))]; p = oiio.ImageBuf(f"{R['folder']}/{F:04d}.exr").get_pixels(oiio.FLOAT)[..., :3]; mh, mw = p.shape[:2]; row = R["rows"][j]; f = 18 / row[6]; X, Y = np.meshgrid((np.arange(mw) + .5) / mw * 2 - 1, 1 - (np.arange(mh) + .5) / mh * 2); d = np.stack([X * f, Y * f * 9 / 16, -np.ones_like(X)], -1); d = (d / np.linalg.norm(d, axis=-1, keepdims=True)) @ R["M"][j].T
    az, el = np.degrees(np.arctan2(d[..., 0], d[..., 1])), np.degrees(np.arcsin(np.clip(d[..., 2], -1, 1))); ang = np.hypot((az - 4.) * np.cos(np.radians(el)), np.maximum(el, 0.) - 7.9 * (el > 0) - 0. * el); ang = np.where(el > 0, ang, np.hypot(az - 4., 7.9)); above = .62 * np.clip((ang - 7.5) / 66., 0, 1.3) ** .9; far = np.linalg.norm(p - row[:3], axis=-1); there = np.abs(p).sum(-1) > 1e-6; near = there & (far < 900); mount = there & (far > 900) & (p[..., 2] > 2.); tail = soft(21., 33., ang); wide = np.where(mount, .36 - .275 * tail, np.where(near, .075, np.where(el < 0, .17, .085)))          # the mountain keeps its outline, so its wood can turn to rock slowly
    down = np.where(near, np.degrees(np.arctan2(row[2] - np.minimum(p[..., 2], 14.), np.hypot(p[..., 0] - row[0], p[..., 1] - row[1]))), np.maximum(-el, 0)); town = near & (p[..., 1] < 262.) & (p[..., 2] < 26.)      # a tall roof or a tree goes with the ground it stands on, not with what is behind it
    house = np.modf(np.abs(np.sin(np.floor(p[..., 0] / 10.) * 12.9898 + np.floor(p[..., 1] / 10.) * 78.233) * 43758.5453))[0]; m = above + (1.02 - above * .55) * .92 * np.clip((down - 1.) / 35.5, 0, 1.1) ** .72 + np.where(town, (house - .5) * .06, 0); m = np.where(mount, (.01 + .11 * np.clip((ang - 7.5) / 40., 0, 1) + .11 * (1 - soft(-2.4, 1.2, el))) * (1 - tail) + above * tail, np.where((el < 0) & ~near, .1 + .85 * m, m)); q = max(1, mw // 640); b = oiio.ImageBuf(np.ascontiguousarray(np.stack([blur(np.minimum(m, 1.02).astype("f4"), q), blur(town.astype("f4"), q), blur(wide.astype("f4"), q)], -1))); b = oiio.ImageBufAlgo.resize(b, "cubic", roi=oiio.ROI(0, w, 0, h, 0, 1, 0, 3)).get_pixels(oiio.FLOAT); return b[..., 0], b[..., 1], b[..., 2]
def model(a, b, t, j, J, R):
    h, w = a.shape[:2]; m, town, wide = model_when(h, w, j, R); m = m + (R["wob"] - .5) * .05; f = -.09 + 1.22 * float(soft(-.03, 1.03, t)); k = soft(m - .015, m + wide, f); early = soft(m - .13, m - .02, f) * (1 - k); lamps = np.clip(b - .42, 0, 1) * 1.5 * town[..., None]; near = np.exp(-((f - m - .03) / .05) ** 2)
    out = mix(a, b, k[..., None]); return out + lamps * (early * .75 + near * .5)[..., None]          # the lamps are lit first, while the houses are still wood

# ---------------------------------------------------------------- all of them
KINDS = dict(burn=(burn_ready, burn), rain=(rain_ready, rain), clouds=(clouds_ready, clouds), model=(model_ready, model), dive=(dive_ready, dive), sky=(sky_ready, sky), drop=(drop_ready, drop), blossom=(blossom_ready, blossom))
def one(job):
    j, J, A, last, B, out, w = job; global READY
    n = J["long"]; na, nb = J.get("a", n), J.get("b", 0); path = f"{out}/{j + 1:04d}.png"
    a = read(f"{A}/{last - na + 1 + min(j, na - 1):04d}.png", w)[..., :4]; b = read(f"{B}/{max(1, j - nb + 1):04d}.png", w)[..., :3]
    ready, make = KINDS[J["kind"]]
    if "READY" not in globals() or READY is None: READY = ready(b.shape[0], b.shape[1], J)
    write(path, make(a if J["kind"] == "gate" else a[..., :3], b, j / (n - 1), j, J, READY), j); return path
READY = None
if __name__ == "__main__":
    a, b, A, last, B, out = sys.argv[1:7]; J = glide.plans()["JOINS"][f"{a}-{b}"]; os.makedirs(out, exist_ok=True); only = arg("--only", ""); js = [int(v) for v in only.split(",")] if only else range(J["long"]); w = arg("--w", 0); J["kind"] == "drop" and halves()
    with Pool(arg("--jobs", 5)) as p: done = p.map(one, [(j, J, A, int(last), B, out, w) for j in js], chunksize=1)
    print(len(done), "frames of", J["kind"])
