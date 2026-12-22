"""Land that looks as if rain has worked on it for a million years.  Every array is x across, y down the rows.
Run alone it bakes the volcano and the mountain ranges into data/relief/."""
import math, os, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
u32 = np.uint32

def hashed(x, y, z=0, s=0):
    with np.errstate(over="ignore"):
        h = (np.asarray(x).astype(np.int64).astype(u32) * u32(73856093)) ^ (np.asarray(y).astype(np.int64).astype(u32) * u32(19349663)) ^ (np.asarray(z).astype(np.int64).astype(u32) * u32(83492791)) ^ u32((s * 2654435761 + 97) & 0xffffffff)
        h ^= h >> u32(13); h = h * u32(1274126177); h ^= h >> u32(16); h = h * u32(2246822519); return h ^ (h >> u32(13))
unit = lambda h: (h & u32(0xffffff)).astype("f4") / 16777215.

def perlin2(x, y, s=0, slope=False):
    """Gradient noise, about -.7 to .7, with its own slope if asked."""
    x, y = np.asarray(x, "f4"), np.asarray(y, "f4"); i, j = np.floor(x), np.floor(y); f, g = x - i, y - j
    u, v = f * f * f * (f * (f * 6 - 15) + 10), g * g * g * (g * (g * 6 - 15) + 10); r, G = [], []
    for b in (0, 1):
        for a in (0, 1): t = unit(hashed(i + a, j + b, 0, s)) * (2 * math.pi); gx, gy = np.cos(t), np.sin(t); G.append((gx, gy)); r.append(gx * (f - a) + gy * (g - b))
    n = (r[0] * (1 - u) + r[1] * u) * (1 - v) + (r[2] * (1 - u) + r[3] * u) * v
    if not slope: return n
    du, dv = 30 * f * f * (f * (f - 2) + 1), 30 * g * g * (g * (g - 2) + 1); m = lambda k: (G[0][k] * (1 - u) + G[1][k] * u) * (1 - v) + (G[2][k] * (1 - u) + G[3][k] * u) * v
    return n, m(0) + du * ((r[1] - r[0]) * (1 - v) + (r[3] - r[2]) * v), m(1) + dv * ((r[2] - r[0]) * (1 - u) + (r[3] - r[1]) * u)

def perlin3(x, y, z, s=0):
    x, y, z = (np.asarray(a, "f4") for a in (x, y, z)); i, j, k = np.floor(x), np.floor(y), np.floor(z); f, g, h = x - i, y - j, z - k; q = lambda t: t * t * t * (t * (t * 6 - 15) + 10); u, v, w = q(f), q(g), q(h); out = 0.
    for c in (0, 1):
        for b in (0, 1):
            for a in (0, 1):
                e = hashed(i + a, j + b, k + c, s); t = unit(e) * (2 * math.pi); zz = ((e >> u32(24)).astype("f4") / 255. * 2 - 1); r = np.sqrt(np.maximum(0, 1 - zz * zz)); d = np.cos(t) * r * (f - a) + np.sin(t) * r * (g - b) + zz * (h - c)
                out = out + d * (u if a else 1 - u) * (v if b else 1 - v) * (w if c else 1 - w)
    return out
def fbm2(x, y, oct=5, s=0, gain=.5, lac=2.03):
    o, a = 0., 1.
    for i in range(oct): o = o + perlin2(x, y, s + i) * a; a *= gain; x, y = np.asarray(x) * lac + 17.3, np.asarray(y) * lac - 9.1
    return o
def fbm3(x, y, z, oct=4, s=0, gain=.5, lac=2.03):
    o, a = 0., 1.
    for i in range(oct): o = o + perlin3(x, y, z, s + i) * a; a *= gain; x, y, z = np.asarray(x) * lac + 17.3, np.asarray(y) * lac - 9.1, np.asarray(z) * lac + 4.7
    return o
def ridge3(x, y, z, oct=4, s=0, gain=.5, lac=2.03):
    """Creases: 1 on the crest of a fold, falling to 0."""
    o, a, k = 0., 1., 0.
    for i in range(oct): o = o + (1 - np.abs(perlin3(x, y, z, s + i)) * 2.2) * a; k += a; a *= gain; x, y, z = np.asarray(x) * lac + 17.3, np.asarray(y) * lac - 9.1, np.asarray(z) * lac + 4.7
    return o / k
def cells2(x, y, s=0, jitter=.9):
    """Distance to the nearest of one scattered point per cell, the next nearest, and that cell's own number."""
    x, y = np.asarray(x, "f4"), np.asarray(y, "f4"); i, j = np.floor(x), np.floor(y); a = np.full(x.shape, 9., "f4"); b = a.copy(); c = np.zeros(x.shape, "f4")
    for p in (-1, 0, 1):
        for q in (-1, 0, 1):
            h = hashed(i + p, j + q, 0, s); hx = unit(h); hy = unit(hashed(i + p, j + q, 7, s + 5)); d = np.hypot(i + p + .5 + (hx - .5) * jitter - x, j + q + .5 + (hy - .5) * jitter - y)
            near = d < a; b = np.where(near, a, np.minimum(b, d)); c = np.where(near, unit(hashed(i + p, j + q, 3, s + 9)), c); a = np.where(near, d, a)
    return a, b, c

def gullies(x, y, gx, gy, s=0):
    """One size of gully: stripes that run straight down whatever slope (gx, gy) says, blended cell by cell."""
    i, j = np.floor(x), np.floor(y); f, g = x - i, y - j; dx, dy = gy, -gx; v = np.zeros_like(x); sx = np.zeros_like(x); sy = np.zeros_like(x); wt = np.full_like(x, 1e-6)
    for a in (-2, -1, 0, 1):
        for b in (-2, -1, 0, 1):
            h = hashed(i - a, j - b, 0, s); px, py = f + a - unit(h) * .5, g + b - unit(hashed(i - a, j - b, 5, s + 3)) * .5; w = np.exp(-(px * px + py * py) * 2.); m = (px * dx + py * dy) * (2 * math.pi); wt += w; v += np.cos(m) * w; q = -np.sin(m) * w; sx += q * (px + dx); sy += q * (py + dy)
    return v / wt, sx / wt, sy / wt
def erode(X, Y, Z, dx, freq=4., strength=.16, steep=3., branch=1.6, octs=5, gain=.46, mask=None, s=0):
    """Cuts branching gullies into a height field. dx is the grid step, in the same units as X and Y."""
    gy, gx = np.gradient(Z, dx); gx, gy = gx.astype("f4"), gy.astype("f4"); h = np.zeros_like(Z, "f4"); hx = np.zeros_like(h); hy = np.zeros_like(h); a = 1. if mask is None else mask.astype("f4"); f = freq
    for o in range(octs): v, vx, vy = gullies((X * f).astype("f4"), (Y * f).astype("f4"), gx * steep + hx * branch, gy * steep + hy * branch, s + o * 11); h += v * a; hx += vx * a; hy += vy * a; a = a * gain; f *= 2.
    return Z + h * strength, h

def shade(Z, dx, az=-40, el=32):
    gy, gx = np.gradient(Z, dx); n = np.stack([-gx, -gy, np.ones_like(Z)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); a, e = math.radians(az), math.radians(el); return np.clip(n @ np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)]), 0, 1)
def volcano(n=1500, half=5.2):
    """A lone cone one unit high, its flanks as concave as Yotei's, with a broken lip and a blister on one shoulder."""
    c = np.linspace(-half, half, n, dtype="f4"); X, Y = np.meshgrid(c, c); dx = c[1] - c[0]; w1, w2 = fbm2(X * .8, Y * .8, 4, 3), fbm2(X * .8, Y * .8, 4, 9); x, y = X + w1 * .13, Y + w2 * .13; r = np.hypot(x, y); an = np.arctan2(y, x); r0 = .135 + .02 * np.sin(an * 3 + 1)
    Z = np.exp(-np.maximum(r - r0, 0) / 1.28); bowl = np.clip(1 - (r / r0) ** 2, 0, 1); lip = .02 * np.sin(an * 2 + .6) + .018 * np.sin(an * 5 + 2) + .03 * perlin2(np.cos(an) * 3, np.sin(an) * 3, 5); near = np.exp(-(np.maximum(r - r0, 0) / .16) ** 2); Z = Z + lip * near - bowl * .1
    b = np.hypot(x - .72, y + .5); Z = Z + .075 * np.exp(-(b / .2) ** 2) - .05 * np.exp(-(b / .085) ** 2); Z = Z + fbm2(X * 1.4, Y * 1.4, 5, 21) * .035 * np.clip(r * .8, .1, 1.4)
    m = np.clip((r - .1) / .5, .1, 1) * np.clip(1.25 - r / 4.6, .12, 1); Z2, h = erode(X, Y, Z, dx, 3.2, .042, 4.2, 1.1, 5, .5, m, 2); return Z2.astype("f4"), h.astype("f4")
def ranges(nx=1500, ny=900, w=9., d=5.4, seed=4, sharp=1.):
    """A stretch of mountains with a crest running its length, sinking to nothing at every edge."""
    cx, cy = np.linspace(-w / 2, w / 2, nx, dtype="f4"), np.linspace(-d / 2, d / 2, ny, dtype="f4"); X, Y = np.meshgrid(cx, cy); dx = cx[1] - cx[0]; x, y = X + fbm2(X * .5, Y * .5, 3, seed) * .8, Y + fbm2(X * .5, Y * .5, 3, seed + 5) * .8
    r = 0; a = 1.; f = .42
    for o in range(4): q = 1 - np.abs(perlin2(x * f + o * 3.1, y * f * 1.25, seed + 20 + o)) * 1.9; r = r + a * np.clip(q, 0, 1) ** (1.6 * sharp); a *= .42; f *= 2.05
    edge = np.clip(1.12 - np.abs(X) / (w / 2) ** 1. , 0, 1); fall = np.clip(1.1 - (np.abs(Y + .5 * np.sin(X * .9 + seed)) / (d / 2)) ** 1.5, 0, 1); k = (edge * 2.2).clip(0, 1) ; k = k * k * (3 - 2 * k) * fall ** 1.15; Z = r * .72 * k
    Z2, h = erode(X, Y, Z, dx, 2.2, .085, 2.4, 1.5, 6, .5, np.clip(Z * 2.2, 0, 1), seed); return np.maximum(Z2, 0).astype("f4"), h.astype("f4")

def baked(name):
    p = f"{HERE}/data/relief/{name}.npz"; q = np.load(p); return q["z"], q["h"]
if __name__ == "__main__":
    import bpy
    def picture(name, A):
        a = np.clip(A, 0, 1); h_, w_ = a.shape; im = bpy.data.images.new(name, w_, h_); px = np.ones((h_, w_, 4), "f4"); px[..., :3] = a[..., None]; im.pixels.foreach_set(px.ravel()); im.filepath_raw = f"{HERE}/out/{name}.png"; im.file_format = "PNG"; im.save()
    for name, make in (("volcano", volcano), ("range0", lambda: ranges(seed=4)), ("range1", lambda: ranges(seed=31, sharp=1.25)), ("range2", lambda: ranges(seed=57, sharp=.8))):
        t0 = time.time(); z, h = make(); np.savez(f"{HERE}/data/relief/{name}.npz", z=z, h=h); print(name, z.shape, "z", z.min().round(3), z.max().round(3), "h", h.min().round(2), h.max().round(2), f"{time.time() - t0:.0f}s", flush=True)
        st = (10.4 if name == "volcano" else 9.) / z.shape[1]; picture("relief-" + name, (shade(z, st)[::2, ::2] * .9 + .05) ** .8)
