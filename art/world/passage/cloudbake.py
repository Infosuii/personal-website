"""cloudbake.py up|out [--voxel 1.5]: the two banks of cloud the camera flies through, worked out once and kept as grids (vapour.py puts them into the scenes) -> cloud-up.vdb, cloud-out.vdb. For "out", crew/gambit/gambit_height.py has to have written down how high the sea of cloud stands.
Shape: heaps upon heaps of round cells, eaten away at the edge by finer ones. Light: how much of the sun or moon, of the open sky and of the lamps below gets through to every spot."""
import os, sys, time, numpy as np
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); import glide
side = sys.argv[1]; opt = lambda n, d: type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d; VOX = opt("--voxel", 1.5); T0 = time.time(); pool = ThreadPoolExecutor(12)
def said(*a): print(f"[{time.time() - T0:5.1f}s]", *a, flush=True)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def remap(x, a, b): return np.clip((x - a) / np.maximum(b - a, 1e-4), 0, 1)

# ---------------------------------------------------------------- two small blocks of noise that repeat without a seam
def worley(n, c, seed):
    """1 at the heart of each round cell, 0 far from all of them."""
    p = np.random.default_rng(seed).random((c, c, c, 3)).astype("f4"); g = ((np.arange(n) + .5) / n * c).astype("f4"); i = g.astype(int); f = g - i; best = np.full((n, n, n), 9., "f4")
    def one(o): I, J, K = (i + o[0]) % c, (i + o[1]) % c, (i + o[2]) % c; q = p[I[:, None, None], J[None, :, None], K[None, None, :]]; return (o[0] + q[..., 0] - f[:, None, None]) ** 2 + (o[1] + q[..., 1] - f[None, :, None]) ** 2 + (o[2] + q[..., 2] - f[None, None, :]) ** 2
    for d in pool.map(one, [(a, b, e) for a in (-1, 0, 1) for b in (-1, 0, 1) for e in (-1, 0, 1)]): np.minimum(best, d, out=best)
    return 1 - np.clip(np.sqrt(best), 0, 1)
def perlin(n, c, seed):
    v = np.random.default_rng(seed).normal(size=(c, c, c, 3)).astype("f4"); v /= np.linalg.norm(v, axis=-1, keepdims=True); g = ((np.arange(n) + .5) / n * c).astype("f4"); i = g.astype(int); f = g - i; s = f * f * f * (f * (f * 6 - 15) + 10); out = np.zeros((n, n, n), "f4")
    for a in (0, 1):
        for b in (0, 1):
            for e in (0, 1):
                q = v[((i + a) % c)[:, None, None], ((i + b) % c)[None, :, None], ((i + e) % c)[None, None, :]]; w = (s if a else 1 - s)[:, None, None] * (s if b else 1 - s)[None, :, None] * (s if e else 1 - s)[None, None, :]
                out += w * (q[..., 0] * (f - a)[:, None, None] + q[..., 1] * (f - b)[None, :, None] + q[..., 2] * (f - e)[None, None, :])
    return out
def tri(tex, x, y, z):
    """A block of noise read at places given in lengths of the block."""
    n = tex.shape[0]; flat = tex.ravel()
    def part(k):
        a, b, c = (q[k] * n - .5 for q in (x, y, z)); i, j, l = np.floor(a).astype("i4"), np.floor(b).astype("i4"), np.floor(c).astype("i4"); u, v, w = a - i, b - j, c - l; i0, i1, j0, j1, l0, l1 = i % n * n * n, (i + 1) % n * n * n, j % n * n, (j + 1) % n * n, l % n, (l + 1) % n
        return ((flat[i0 + j0 + l0] * (1 - w) + flat[i0 + j0 + l1] * w) * (1 - v) + (flat[i0 + j1 + l0] * (1 - w) + flat[i0 + j1 + l1] * w) * v) * (1 - u) + ((flat[i1 + j0 + l0] * (1 - w) + flat[i1 + j0 + l1] * w) * (1 - v) + (flat[i1 + j1 + l0] * (1 - w) + flat[i1 + j1 + l1] * w) * v) * u
    return np.stack(list(pool.map(part, range(x.shape[0]))))
keep = os.path.join(HERE, "noise.npz")
if os.path.exists(keep): N_ = np.load(keep); base, fine = N_["base"], N_["fine"]
else:
    w = .6 * worley(128, 4, 1) + .27 * worley(128, 9, 2) + .13 * worley(128, 18, 3); p = np.clip(.5 + .75 * (perlin(128, 4, 4) + .5 * perlin(128, 8, 5) + .25 * perlin(128, 16, 6)), 0, 1); base = (w + p * (1 - w)).astype("f4"); base = remap(base, *np.percentile(base, (1, 99))).astype("f4")
    fine = .6 * worley(96, 6, 7) + .27 * worley(96, 12, 8) + .13 * worley(96, 24, 9); fine = remap(fine, *np.percentile(fine, (1, 99))).astype("f4"); np.savez(keep, base=base, fine=fine)
said("noise", np.percentile(base, (10, 50, 90)).round(2), np.percentile(fine, (10, 50, 90)).round(2))

# ---------------------------------------------------------------- where there is cloud
if side == "up":                                         # it hangs over the gorge, and its underside climbs away on all sides, so that nobody sees it from the lookout
    R_ = glide.ways("claudhino")["out"]; ON = 380; C = R_[ON - 1, :3]; lo, hi = np.array((-236., 150., 176.)), np.array((250., 560., 330.)); LIGHT = glide.heading(-38., 44.); LAMP = np.array((54., 300., 158.))
else:                                                    # it stands on the sea of cloud, round the foot of the cliff
    R_ = glide.ways("gambit")["in"]; M_ = np.load(os.path.join(HERE, "..", "gambit", "sea-height.npz")); H, SEA = M_["Z"], M_["sea"]; lo, hi = np.array((-150., 80., 124.)), np.array((190., 380., 268.)); LIGHT = glide.heading(-18.6, 8.25); LAMP = None
size = np.ceil((hi - lo) / VOX).astype(int); ax = [(lo[i] + (np.arange(size[i]) + .5) * VOX).astype("f4") for i in range(3)]; X, Y, Z = np.meshgrid(*ax, indexing="ij"); said("grid", size, f"{X.size / 1e6:.1f} M")
warp = [(tri(base, X / 260. + o, Y / 260., Z / 260. + o) - .5) * a for o, a in ((.13, 34.), (.57, 34.), (.81, 14.))]
n = tri(base, (X + warp[0]) / 210., (Y + warp[1]) / 210. + .3, (Z + warp[2]) / 170.); m = tri(base, (X + warp[0]) / 84. + .4, (Y + warp[1]) / 84., (Z + warp[2]) / 72. + .2); k = tri(base, (X + warp[1]) / 33., (Y + warp[0]) / 33. + .7, (Z + warp[2]) / 29.); n = n * .56 + m * .29 + k * .15
if side == "up":
    r = np.hypot(X - C[0], Y - C[1]); low = np.maximum(r * .62 + C[2] + 16., 192.) + (tri(base, X / 420., Y / 420., 0 * Z + .5) - .5) * 26.; cover = ss(-22., 44., Z - low) * (1 - ss(hi[2] - 46., hi[2] - 6., Z)) * (1 - ss(200., 262., r))
else:
    at = R_[45, :2]; pick = lambda x, y: H[np.clip(((y - SEA[2]) / (SEA[3] - SEA[2]) * (H.shape[0] - 1)).astype(int), 0, H.shape[0] - 1), np.clip(((x - SEA[0]) / (SEA[1] - SEA[0]) * (H.shape[1] - 1)).astype(int), 0, H.shape[1] - 1)]
    sea = pick(X[:, :, 0], Y[:, :, 0]); here = float(pick(np.array([at[0]]), np.array([at[1]]))[0]); top = float(R_[62, 2]) + 5.; d2 = (X[:, :, 0] - at[0]) ** 2 + (Y[:, :, 0] - at[1]) ** 2; high = sea + np.exp(-d2 / 96. ** 2) * (top - here); said("the sea stands at", round(here), "the heap at", round(top)); edge = np.sqrt(d2)
    cover = (1 - ss(-52., 20., Z - high[..., None])) * (1 - ss(120., 168., edge))[..., None]
D = remap(n, 1.03 - cover * 1.08, 1.03 - cover * 1.08 + .46); e = tri(fine, (X + warp[1] * .5) / 38., (Y + warp[0] * .5) / 38., Z / 32.); D = remap(D, (1 - e) * .62 * (1 - ss(.3, .95, D)), 1.); e = tri(fine, X / 15., Y / 15. + .4, Z / 13.); D = remap(D, (1 - e) * .3 * (1 - ss(.2, .8, D)), 1.); D = (ss(0., .7, D) * (cover > 0)).astype("f4"); said("cloud in", f"{(D > .01).mean() * 100:.0f} % of it")

# ---------------------------------------------------------------- what light gets there
def shifted(a, u, v):
    out = np.zeros_like(a)
    for i in (0, 1):
        for j in (0, 1):
            di, dj = int(np.floor(u)) + i, int(np.floor(v)) + j; w = (u - np.floor(u) if i else 1 - u + np.floor(u)) * (v - np.floor(v) if j else 1 - v + np.floor(v)); s = a[max(di, 0):a.shape[0] + min(di, 0), max(dj, 0):a.shape[1] + min(dj, 0)]; out[max(-di, 0):max(-di, 0) + s.shape[0], max(-dj, 0):max(-dj, 0) + s.shape[1]] += w * s
    return out
def through(d, way):
    """Metres of cloud between every spot and a light far off in that direction."""
    k = int(np.argmax(np.abs(way))); q = np.moveaxis(d, k, 0); rest = [i for i in range(3) if i != k]; fw = way[k] > 0; q = q[::-1] if fw else q; u, v = (way[i] / abs(way[k]) for i in rest); out = np.zeros_like(q); step = VOX / abs(way[k])
    for i in range(1, q.shape[0]): out[i] = shifted(out[i - 1] + q[i - 1] * step * .5, u, v) + q[i] * step * .5
    return np.moveaxis(out[::-1] if fw else out, 0, k)
def lit(I, a, b): return (.6 * np.exp(-I * a) + .4 * np.exp(-I * b)).astype("f4")      # what is scattered many times gets further than what comes straight
grids = dict(density=D, sun=lit(through(D, LIGHT), .15, .03), sky=lit(through(D, np.array((0., 0., 1.))), .09, .02), low=lit(through(D, np.array((0., 0., -1.))), .13, .026)); said("light")
if LAMP is not None:
    s = 3; d = D[::s, ::s, ::s]; x, y, z = X[::s, ::s, ::s], Y[::s, ::s, ::s], Z[::s, ::s, ::s]; I = np.zeros_like(d); far = np.sqrt((x - LAMP[0]) ** 2 + (y - LAMP[1]) ** 2 + (z - LAMP[2]) ** 2)
    for q in (np.arange(18) + .5) / 18: ij = [np.clip(((c + (LAMP[i] - c) * q - lo[i]) / VOX / s).astype(int), 0, d.shape[i] - 1) for i, c in enumerate((x, y, z))]; I += d[tuple(ij)] * (z + (LAMP[2] - z) * q > lo[2]) * far / 18
    w = np.exp(-I * .09) / (1 + (far / 34.) ** 2); w = np.repeat(np.repeat(np.repeat(w, s, 0), s, 1), s, 2)[:D.shape[0], :D.shape[1], :D.shape[2]]
    for a_ in range(3): w = (np.roll(w, 1, a_) + np.roll(w, -1, a_) + w * 2) / 4; w = (np.roll(w, 2, a_) + np.roll(w, -2, a_) + w * 2) / 4
    grids["lamp"] = w.astype("f4"); said("lamps")
import openvdb
near = D > .002
for a_ in range(3): near = near | np.roll(near, 1, a_) | np.roll(near, -1, a_)
near[[0, -1]] = near[:, [0, -1]] = False; near[:, :, [0, -1]] = False; T = openvdb.createLinearTransform([[VOX, 0, 0, 0], [0, VOX, 0, 0], [0, 0, VOX, 0], [*(lo + VOX / 2).tolist(), 1]]); made = []
for k, a in grids.items(): g = openvdb.FloatGrid(); g.copyFromArray(np.ascontiguousarray(np.where(near, a, 0).astype("f4"))); g.name = k; g.transform = T; g.saveFloatAsHalf = True; g.gridClass = openvdb.GridClass.FOG_VOLUME if k == "density" else openvdb.GridClass.UNKNOWN; made.append(g)
openvdb.write(os.path.join(HERE, f"cloud-{side}.vdb"), grids=made); said("written", f"{os.path.getsize(os.path.join(HERE, f'cloud-{side}.vdb')) / 1e6:.0f} MB")
if "--look" in sys.argv:                                  # a quick picture of a slice and of the light, to see whether it is a cloud at all
    import OpenImageIO as oiio
    j = int(np.argmin(np.abs(ax[1] - (R_[-1, 1] if side == "up" else at[1])))); L = grids["sun"] * .8 + grids["sky"] * .25; c = np.concatenate([D[:, j].T[::-1], (L[:, j] * D[:, j]).T[::-1]], 0); c = np.repeat(np.repeat(c, 3, 0), 3, 1); oiio.ImageBuf(np.ascontiguousarray(c[..., None].repeat(3, 2).astype("f4"))).write(opt("--look", "slice.png"), "uint8")
