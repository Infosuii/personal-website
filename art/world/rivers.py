"""Mountains cut by their own rivers: uplift against stream power, solved in whole-array steps by pointer doubling.
Run alone it bakes the volcano and the ranges into data/relief/."""
import math, os, sys, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from relief import *

def receivers(z, dx, wob):
    """Each cell's steepest way down (its own index if it is a pit) and how far that is."""
    n, m = z.shape; P = np.pad(z, 1, mode="edge"); best = np.zeros_like(z); to = np.arange(n * m).reshape(n, m).copy(); far = np.full_like(z, dx); base = to.copy()
    for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        l = math.hypot(a, b) * dx; s = (z - P[1 + a:n + 1 + a, 1 + b:m + 1 + b]) / l * (1 + wob * (1 if a * b == 0 else 1.0)); i, j = np.arange(n)[:, None] + a, np.arange(m)[None] + b; ok = (i >= 0) & (i < n) & (j >= 0) & (j < m); g = ok & (s > best); best = np.where(g, s, best); to = np.where(g, base + a * m + b, to); far = np.where(g, l, far)
    return to.ravel(), far.ravel()
def drain(to, w, rounds):
    s, j = w.copy(), to.copy(); root = to == np.arange(len(to))
    for k in range(rounds):
        live = j != np.arange(len(j)) if k == 0 else alive; add = np.bincount(j[live], s[live], len(j)); alive = live & ~root[j]; s = s + add; j = j[j]
    return s
def carve(z, dx, steps, dt, K, U, m=.45, hard=None, slope=1.1, creep=.0, rounds=11, fix=None, seed=0):
    r = np.random.default_rng(seed); shape = z.shape; z = z.astype("f8")
    for q in range(steps):
        z = z + U * dt; z = z if fix is None else np.where(fix, 0, z); to, far = receivers(z, dx, r.uniform(-.12, .12, shape)); A = drain(to, np.full(z.size, dx * dx), rounds); F = K * dt * A ** m / far; F = F if hard is None else F * hard.ravel(); me = to == np.arange(z.size); a = np.where(me, z.ravel(), z.ravel() / (1 + F)); b = np.where(me, 0, F / (1 + F)); j = to
        for k in range(rounds): a, b, j = a + b * a[j], b * b[j], j[j]
        z = a + b * a[j]; z = np.minimum(z, z[to] + slope * far).reshape(shape)
        if creep: P = np.pad(z, 1, mode="edge"); z = z + creep * (P[2:, 1:-1] + P[:-2, 1:-1] + P[1:-1, 2:] + P[1:-1, :-2] - 4 * z)
    return z, A.reshape(shape)
def bigger(z, n, m):
    """Cubic upsampling, so that no old grid shows through."""
    def one(a, k):
        t = np.linspace(0, a.shape[0] - 1, k); i = np.floor(t).astype(int); f = (t - i)[:, None]; g = lambda o: a[np.clip(i + o, 0, a.shape[0] - 1)]
        return g(-1) * (-.5 * f + f * f - .5 * f ** 3) + g(0) * (1 - 2.5 * f * f + 1.5 * f ** 3) + g(1) * (.5 * f + 2 * f * f - 1.5 * f ** 3) + g(2) * (-.5 * f * f + .5 * f ** 3)
    return one(one(z, n).T, m).T
def grid2(nx, ny, w, d): cx, cy = np.linspace(-w / 2, w / 2, nx), np.linspace(-d / 2, d / 2, ny); return *np.meshgrid(cx, cy), cx[1] - cx[0]

def mountains(w=9., d=5.4, seed=4, nx=1536, ny=920, tall=1., wide=.62):
    up = None; z = None
    for lv, (k, steps, dt) in enumerate(((8, 150, .022), (4, 60, .012), (2, 26, .007), (1, 9, .004))):
        a, b = nx // k, ny // k; X, Y, dx = grid2(a, b, w, d); x, y = X + fbm2(X * .45, Y * .45, 3, seed) * 1.1, Y + fbm2(X * .45, Y * .45, 3, seed + 5) * 1.1
        spine = np.exp(-(np.abs(y + .35 * np.sin(x * .8 + seed)) / (d * wide / 2)) ** 2.4) * np.clip(1.15 - (np.abs(X) / (w / 2)) ** 3, 0, 1); U = spine * (.55 + .9 * np.clip(fbm2(x * .55, y * .55, 3, seed + 11) + .45, 0, 1.4)); rock = np.exp(fbm2(X * 1.6, Y * 1.6, 3, seed + 31) * .9)
        edge = (np.abs(X) > w / 2 - dx * 2) | (np.abs(Y) > d / 2 - dx * 2); z = np.abs(perlin2(X * 5, Y * 5, seed)) * .02 if z is None else bigger(z, b, a) + perlin2(X * 9 * 2 ** lv, Y * 9 * 2 ** lv, seed + lv) * dx * .35
        z, A = carve(z, dx, steps, dt, 2.5, U, .42, rock, 1.9, .012, 11, edge, seed + lv)
    z = np.maximum(z, 0); z = z / np.percentile(z, 99.95) * tall; return z.astype("f4"), np.log(A / dx / dx + 1).astype("f4")
def cone(n=1400, half=5.2, seed=3):
    z = None
    for lv, (k, steps, dt) in enumerate(((7, 60, .02), (3.5, 34, .012), (1.75, 16, .007), (1, 6, .004))):
        a = int(n / k); X, Y, dx = grid2(a, a, half * 2, half * 2); w1, w2 = fbm2(X * .7, Y * .7, 4, 3), fbm2(X * .7, Y * .7, 4, 9); x, y = X + w1 * .16, Y + w2 * .16; r = np.hypot(x, y); an = np.arctan2(y, x); r0 = .13 + .018 * np.sin(an * 3 + 1)
        if z is None: z = np.exp(-np.maximum(r - r0, 0) / 1.22) + fbm2(X * 2.2, Y * 2.2, 4, 21) * .03 * np.clip(r, .1, 1.5) + .1 * np.exp(-(np.hypot(x - .75, y + .55) / .26) ** 2)
        else: z = bigger(z, a, a) + perlin2(X * 7 * 2 ** lv, Y * 7 * 2 ** lv, seed + lv) * dx * .4
        rock = np.exp(fbm2(X * 1.4, Y * 1.4, 3, seed + 31) * .8) * np.clip((r - .1) / .35, .12, 1); edge = (np.abs(X) > half - dx * 2) | (np.abs(Y) > half - dx * 2); z, A = carve(z, dx, steps, dt, .62, .012, .4, rock, 1.1, .02, 11, None, seed + lv)
    bowl = np.clip(1 - (r / r0) ** 2, 0, 1); lip = .02 * np.sin(an * 2 + .6) + .016 * np.sin(an * 5 + 2) + .03 * perlin2(np.cos(an) * 3, np.sin(an) * 3, 5); z = z + lip * np.exp(-(np.maximum(r - r0, 0) / .16) ** 2) - bowl * .12; b = np.hypot(x - .75, y + .55); z = z - .05 * np.exp(-(b / .09) ** 2)
    return (z / np.percentile(z, 99.99)).astype("f4"), np.log(A / dx / dx + 1).astype("f4")
if __name__ == "__main__":
    import bpy; only = sys.argv[sys.argv.index("--") + 1:]
    def picture(name, A): a = np.clip(A, 0, 1); h_, w_ = a.shape; im = bpy.data.images.new(name, w_, h_); px = np.ones((h_, w_, 4), "f4"); px[..., :3] = a[..., None]; im.pixels.foreach_set(px.ravel()); im.filepath_raw = f"{HERE}/out/{name}.png"; im.file_format = "PNG"; im.save()
    for name, make in (("volcano", cone), ("range0", lambda: mountains(seed=4)), ("range1", lambda: mountains(seed=31)), ("range2", lambda: mountains(seed=57, wide=.8))):
        if name not in only: continue
        t0 = time.time(); z, h = make(); np.savez(f"{HERE}/data/relief/{name}.npz", z=z, h=h); st = (10.4 if name == "volcano" else 9.) / z.shape[1]; gx, gy = np.gradient(z, st); print(name, z.shape, "z", z.min().round(3), z.max().round(3), "steep", np.percentile(np.hypot(gx, gy), (50, 90, 99)).round(2), f"{time.time() - t0:.0f}s", flush=True); picture("relief-" + name, (shade(z, st)[::2, ::2] * .9 + .05) ** .8)
