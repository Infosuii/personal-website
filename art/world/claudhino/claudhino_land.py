"""The gorge: walls broken block by block along their joints, ledges to stand on, gullies where water found its way."""

def facets(x, y, s=0, jit=.8):
    """Jointed rock: how far a point is from the middle of its own block and from the next one, where in the block it lies, and three numbers of that block."""
    x, y = np.asarray(x, "f4"), np.asarray(y, "f4"); i, j = np.floor(x), np.floor(y); a = np.full(x.shape, 9., "f4"); b, U, V, I, J = a.copy(), a.copy(), a.copy(), a.copy(), a.copy()
    for p in (-1, 0, 1):
        for q in (-1, 0, 1):
            h = hashed(i + p, j + q, 0, s); u = x - (i + p + .5 + ((h & 0xffff).astype("f4") / 65535 - .5) * jit); v = y - (j + q + .5 + ((h >> 16).astype("f4") / 65535 - .5) * jit); d = (np.abs(u) ** 3 + np.abs(v) ** 3) ** .3333
            near = d < a; b = np.where(near, a, np.minimum(b, d)); a = np.where(near, d, a); U, V, I, J = np.where(near, u, U), np.where(near, v, V), np.where(near, i + p, I), np.where(near, j + q, J)
    h = hashed(I, J, 3, s + 9); return a, b, U, V, (h & 0x3ff).astype("f4") / 1023, ((h >> 10) & 0x3ff).astype("f4") / 1023, ((h >> 20) & 0x3ff).astype("f4") / 1023

class Bluff:
    """A rock face along a path. ledges: [(height, depth)…] as numbers or arrays over the wall's length; high: its top. It remembers its points so that things can be stood on it."""
    def __init__(s, path, high, ledges=(), du=1., ds=1., z0=-7., lean=.1, seed=0, side=1, big=(9., 75.), blocks=((4.2, 17., 38.), (1.9, 6.5, 13.), (.7, 2.1, 3.6)), grain=.55, back=70., rise=.3, cuts=(), closed=False, bed=(1.1, 9.)):
        q = np.asarray(path, float); q = np.vstack([q, q[:1]]) if closed else q; l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; nu = max(int(l[-1] / du), 8); A = np.linspace(0, l[-1], nu); s.L = l[-1]; b = np.column_stack([np.interp(A, l, q[:, k]) for k in (0, 1)]); w_ = max(int(min(6, l[-1] / 40) / du), 1); m_ = 2 * w_ + 2; i_ = np.arange(-m_, nu + m_); over_ = np.where(i_ < 0, i_, np.maximum(i_ - nu + 1, 0))[:, None]
        c = b[i_ % (nu - 1)] if closed else b[np.clip(i_, 0, nu - 1)] + np.where(over_ < 0, b[1] - b[0], b[-1] - b[-2]) * over_; k = np.hanning(2 * w_ + 3)[1:-1]; k /= k.sum(); c = np.column_stack([np.convolve(c[:, i], k, "same") for i in (0, 1)]); d = np.gradient(c, axis=0); b, d = c[m_:m_ + nu], d[m_:m_ + nu]; d /= np.linalg.norm(d, axis=1)[:, None]; N = np.column_stack([d[:, 1], -d[:, 0]]) * side; W_ = N.copy(); far_ = max(int(min(34, l[-1] / 8) / du), 1); q_ = np.pad(W_, ((far_, far_), (0, 0)), "wrap" if closed else "edge"); q_ = np.cumsum(np.vstack([q_[:1] * 0, q_]), 0); W_ = (q_[2 * far_:][:nu] - q_[:-2 * far_][:nu]); W_ /= np.linalg.norm(W_, axis=1)[:, None]
        f = lambda v: np.broadcast_to(np.asarray(v(A) if callable(v) else v, float), (nu,)).copy(); hi = f(high); O, Z, kind = [np.zeros(nu)], [np.full(nu, z0)], []
        for zk, dk in ledges: zk, dk = np.maximum(np.minimum(f(zk), hi - 3), Z[-1] + .5), np.maximum(f(dk), 0); O.append(O[-1] - (zk - Z[-1]) * lean); Z.append(zk); kind.append(1.); O.append(O[-1] - dk); Z.append(zk + dk * .05); kind.append(0.)
        O.append(O[-1] - (hi - Z[-1]) * lean); Z.append(hi); kind.append(1.); O.append(O[-1] - back); Z.append(hi + back * rise); kind.append(0.)
        o_, z_, w = [], [], []; s.seg = []
        for i, kd in enumerate(kind): m = max(int(np.percentile(np.hypot(O[i + 1] - O[i], Z[i + 1] - Z[i]), 88) / (ds if i < len(kind) - 1 else ds * 3)), 2); t = np.arange(m)[None] / m; s.seg.append((sum(x.shape[1] for x in o_), m, kd)); o_.append(O[i][:, None] * (1 - t) + O[i + 1][:, None] * t); z_.append(Z[i][:, None] * (1 - t) + Z[i + 1][:, None] * t); w.append(np.full((nu, m), kd))
        o_, z_, w = (np.concatenate(x + [y[-1][:, None] if y is not w else w[-1][:, :1]], 1) for x, y in ((o_, O), (z_, Z), (w, w))); nr = o_.shape[1]; e = np.stack([o_, z_, w], -1); e = (np.pad(e, ((0, 0), (1, 1), (0, 0)), "edge")[:, :-2] + 2 * e + np.pad(e, ((0, 0), (1, 1), (0, 0)), "edge")[:, 2:]) / 4; o_, z_, w = e[..., 0], e[..., 1], e[..., 2]
        a = np.repeat(A[:, None], nr, 1); bx, by = b[:, :1], b[:, 1:]; R = l[-1] / math.tau; ax, ay = (np.cos(a / R) * R, np.sin(a / R) * R) if closed else (a, 0 * a); fade = 1. if closed else ss(0, 12, a) * ss(l[-1], l[-1] - 12, a)
        o_ = o_ + big[0] * 1.5 * fbm3(ax / big[1], ay / big[1], z_ / (big[1] * 2.6), 3, seed) * (.35 + .65 * w)
        for at_, wide, deep in cuts: o_ = o_ - deep * np.exp(-((a - at_ - fbm2(z_ / 40, z_ * 0 + at_, 2, seed) * wide) / wide) ** 2) * ss(-20, 90, z_)
        k_ = np.clip(-o_ / 45, 0, 1); nx, ny = N[:, :1] * (1 - k_) + W_[:, :1] * k_, N[:, 1:] * (1 - k_) + W_[:, 1:] * k_; m_ = np.hypot(nx, ny); nx, ny = nx / m_, ny / m_; x, y, S_ = bx + nx * o_, by + ny * o_, z_ - o_ * .8; g1, g2 = fbm3(x / 31, y / 31, z_ / 31, 3, seed + 20), fbm3(x / 31, y / 31, z_ / 31, 3, seed + 33); D = np.zeros((nu, nr))
        for n, (amp, wu, wv) in enumerate(blocks):
            nn = max(int(round(l[-1] / wu)), 3); u_ = a / l[-1] * nn if closed else a / wu; r1, r2, dx, dy, c1, c2, c3 = facets(u_ + g1 * 12 / wu * .8, S_ / wv + g2 * 10 / wv, seed * 5 + 40 + n); D += amp * ((c1 - .5) * 1.5 + (c2 - .5) * 1.7 * dx + (c3 - .4) * 1.5 * dy) - amp * .42 * (1 - ss(.0, .13, r2 - r1)) ** 2
        t = (S_ + a * .06 + g1 * 16) / bed[1]; f_ = t - np.floor(t); D += bed[0] * (ss(0, .12, f_) * (1.15 - .8 * f_) - .5) * (.5 + unit01(hashed(np.floor(t), np.floor(t) * 0, 0, seed + 3)))
        D += grain * (1.1 * fbm3(x / 7, y / 7, z_ / 5, 3, seed + 60) + .7 * (ridge3(x / 2.4, y / 2.4, z_ / 4, 2, seed + 80) - .5)); flat = .5 * fbm3(x / 8, y / 8, z_ / 8, 3, seed + 70) + grain * .5 * fbm3(x / 1.9, y / 1.9, z_ / 1.9, 2, seed + 75)
        n = np.stack([nx * w, ny * w, 1.05 - w], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); D = D * w + flat * (1 - w); P = np.stack([x, y, z_], -1) + n * D[..., None]
        if closed: P[-1] = P[0]; D[-1] = D[0]
        s.P, s.w, s.A, s.D, s.du, s.side, s.closed, s.line, s.Os, s.Zs = P, w, a, D, du, side, closed, b, np.stack(O, 1), np.stack(Z, 1); s.N = normals(P) * -side; s.nz = s.N[..., 2]; s.way = N
    def build(s, name, mat): h = s.D - blur(s.D, max(int(3.5 / s.du), 2)); return skin(name, s.P, mat, {"cav": np.clip(h / 1.8 + .5, 0, 1), "ledge": 1 - s.w}, s.side > 0)
    def spots(s, n, ok=None, seed=0, flat=.72, lift=0.):
        """Places level enough to grow on: points and the way out from the rock."""
        r = np.random.default_rng(seed); m = s.nz > flat; p = s.P[m]; q = s.N[m]
        if ok is not None: k = np.asarray(ok(p[:, 0], p[:, 1], p[:, 2]), float) > r.random(len(p)); p, q = p[k], q[k]
        i = r.permutation(len(p))[:n]; return p[i] + UP * lift, q[i]
    def rim(s, n, deep=16., seed=0):
        """Places along the top edge, thickest right at the brink."""
        r = np.random.default_rng(seed); a, m, _ = s.seg[-1]; i, j = r.integers(0, len(s.P), n), a + (np.abs(r.normal(0, .5, n)) * m * deep / 70).astype(int) + 1; return s.P[i, np.minimum(j, a + m - 1)], s.N[i, np.minimum(j, a + m - 1)]
    def shelf(s, level, edge=.12):
        """The line along a ledge near its outer edge (0) or its back (1), and the way out."""
        a, m, _ = s.seg[2 * level + 1]; return s.P[:, a + int(m * edge)], s.way
    def foot(s, z=0.): i = np.argmax(s.P[..., 2] > z, 1); return s.P[np.arange(len(i)), i][:, :2]

def ledges(A_, top, n, seed=0, deep=(0., 6.5), first=14.):
    """Natural ledges: each keeps roughly to its bed, comes and goes along the wall, and here and there is wide enough for a grove."""
    r = np.random.default_rng(seed); z = np.sort(first + (top - first - 12) * (np.arange(n) + r.uniform(.1, .9, n)) / n); return [(lambda a, z=z_, i=i: z + 9 * fbm2(a / 90, 0 * a + i * 3.7, 2, seed) + a * .02, lambda a, i=i: deep[0] + (deep[1] - deep[0]) * np.clip(1.9 * fbm2(a / 46, 0 * a + i * 5.3, 3, seed + 7) + .28, 0, 1.5)) for i, z_ in enumerate(z)]

def crag(name, dark="#0d141a", mid="#3a4851", pale="#7b8c92", moss="#1c3322", turf="#2b4a2c", soil="#191a17", wet=.6, grow=.66):
    """Split rock. Every chip of it is a plane with its own tilt, at three sizes; water darkens its runs, moss keeps to what is damp and level."""
    dark, mid, pale, moss, turf, soil = map(C_, (dark, mid, pale, moss, turf, soil))
    def make(t):
        P, _ = where_(t); x, y, z = P.split(); nz = node(t, "ShaderNodeNewGeometry", "Normal", True).split()[2]; cav = attr(t, "cav", out="Fac"); lie = attr(t, "ledge", out="Fac"); far = node(t, "ShaderNodeCameraData", "View Distance"); w = (noise(t, P, .16, 3, .55, 1) - .5) * 5.
        def chip(kx, kz):
            n = t.nodes.new("ShaderNodeTexVoronoi"); q = (P + w) * (kx, kx, kz); put(t, n.inputs["Vector"], q); n.inputs["Scale"].default_value = 1.; c = E(t, n.outputs["Color"], True); return (q - E(t, n.outputs["Position"], True)).dot((c - .5) * 2.) * (1. / kx), c.split()[0]
        a, ra = chip(.34, .17); b, rb = chip(1.1, .7); c_, rc = chip(3.4, 2.4); big, m_, fine = noise(t, P, .02, 4, .6), noise(t, P * (1., 1., .5), .14, 6, .64), noise(t, P * (1., 1., .6), 1.3, 6, .7)
        run = noise(t, vec(t, x * .5, y * .5, z * .02), 1., 5, .62); bed = noise(t, vec(t, x * .015, y * .015, z * .42 + big * 6.), 1., 5, .66); seam = 1. - smooth(t, 0., .035, (noise(t, vec(t, x * .03, y * .03, z * .3 + big * 5.), 1., 3, .5) - .5).abs()); split_ = 1. - smooth(t, 0., .03, (noise(t, (P + w * .4) * (.5, .5, .12), 1., 4, .6) - .5).abs())
        c = mix(t, smooth(t, .3, .72, ra * .34 + rb * .22 + m_ * .44), dark, mid); c = mix(t, smooth(t, .52, .72, bed) * .55, c, pale) * (.7 + .5 * rc) * (.72 + .56 * fine); c = c * (1. - seam * .55) * (1. - split_ * .6) * mix(t, smooth(t, .2, .7, cav), (.42, .45, .52), (1.3, 1.26, 1.2)); damp = smooth(t, .54, .7, run) * (1. - nz.max(0.)); c = c * (1. - damp * .55)
        up = nz + (m_ - .5) * .55 + (fine - .5) * .3; g = smooth(t, grow - .42, grow - .1, up) * smooth(t, .42, .6, big * .45 + m_ * .55); c = mix(t, g * .9, c, moss * 1. if isinstance(moss, E) else mix(t, fine, tuple(v * .45 for v in moss), moss)); top = smooth(t, grow - .04, grow + .12, up); c = mix(t, top, c, mix(t, smooth(t, .35, .65, fine), soil, turf)); soft = g.max(top)
        h = (a * .42 + b * .3 + c_ * .2) * (1. - soft * .8) + fine * (.03 + .06 * soft) - seam * .05 - split_ * .09; return pbr(t, c, mix(t, damp * wet, .82, .2) + soft * .1, h, spec=.4)
    return material(name, make)

# ---------------------------------------------------------------- what grows on rock
GREENS = ["#2a5446", "#234c46", "#36604a", "#2b5a50", "#41664a"]
def rooted(name, at, out, col, size=(.8, 1.3), tips=GREENS, deep=.3, lean=.05, shiver=.015, turn=.7, tilt=.1, sink=.25, seed=0):
    """Trees that lean out from the rock they hold on to."""
    r = np.random.default_rng(seed); n = len(at); T = np.array([C_(c) for c in tips])[r.integers(0, len(tips), n)] * r.uniform(.7, 1.25, (n, 1)); k = r.uniform(*size, n); a = np.arctan2(out[:, 1], out[:, 0]) + r.normal(0, turn, n)
    return plant(name, np.asarray(at) - UP * (sink * k)[:, None], col, np.column_stack([r.normal(0, tilt * .4, n), tilt * r.uniform(0, 1, n), a]), k, lean, shiver, tip=T, root=T * deep, light=np.ones(n))
def ridge_line(name, box, step, crest, mat, seed=0, spine=0., wide=120.):
    """A far wooded ridge running left to right, cut by gullies. crest: its height for any x. Returns the land."""
    def f(X, Y): d = Y - (box[2] + box[3]) / 2 - spine * fbm2(X / 150, 0 * X, 3, seed); k = np.clip(1 - np.abs(d) / wide, 0, 1); return -14 + (crest(X) + 14) * k ** .8 * (1 - .16 * (ridge3(X / 46, Y / 75, 0 * X, 3, seed + 3) - .3) * (1 - k ** 2)) + 7 * fbm2(X / 22, Y / 22, 4, seed + 5) * k
    L = Land(box, step, f); L.build(name, mat, {"ledge": 0 * L.Z}); return L

# ---------------------------------------------------------------- water and the horizon
def river_(deep="#03141a", body="#0a3a44", foam="#a9cfd2", flow=(0., -2.2), chop=1.):
    """A deep slow river. Heights are metres, so the lamps draw out into streaks as long as real ones; `foam` marks where rock breaks the stream."""
    deep, body, foam = C_(deep), C_(body), C_(foam)
    def make(t):
        q = now(t); T = q["time"]; p, _ = where_(t); far = node(t, "ShaderNodeCameraData", "View Distance"); m = vec(t, T * flow[0], T * flow[1], T * .35); f = attr(t, "foam", out="Fac")
        warp = (noise(t, p * (.02, .02, 1.), 1., 3, .5, 1) - .5) * 14.; r = p + warp; big = noise(t, (r - m) * (.09, .16, .2), 1., 2, .5); mid = noise(t, (r - m * 1.2) * (.34, .62, .3), 1., 3, .55); low = noise(t, (r - m * .8) * (1.3, 2.1, .6), 1., 3, .6); gust_ = smooth(t, .4, .64, noise(t, (p - m * .3) * (.011, .006, 1.), 1., 4, .6)); near = 1. - smooth(t, 60., 420., far)
        h = (big * .34 + mid * (.1 + .1 * gust_) + low * (.012 + .03 * gust_) * near) * chop
        run = noise(t, (r - m) * (.55, .07, .3), 1., 5, .66); lace = noise(t, (r - m) * (1.1, .5, .5), 1., 6, .7); w = smooth(t, .54, .7, f * .62 + run * .3 + lace * .34 - .12) * smooth(t, .03, .3, f)
        c = mix(t, w, mix(t, smooth(t, .35, .7, run) * .5, deep, body), foam); return pbr(t, c, .05 + w * .6 + gust_ * .05, h + w * .03, spec=.5)
    return make
def flood(name, box, step, mat, shores, reach=9.):
    """The river's surface, foaming where it meets rock. shores: outlines and stones as points (n, 2)."""
    from mathutils.kdtree import KDTree
    x, y = np.arange(box[0], box[1] + 1, step), np.arange(box[2], box[3] + 1, step); X, Y = np.meshgrid(x, y); pts = np.concatenate(shores); k = KDTree(len(pts)); [k.insert((a, b, 0.), i) for i, (a, b) in enumerate(pts)]; k.balance(); d = np.array([k.find((a, b, 0.))[2] for a, b in zip(X.ravel(), Y.ravel())]).reshape(X.shape); return skin(name, np.stack([X, Y, 0 * X], -1), mat, {"foam": np.clip(1 - d / reach, 0, 1) ** 1.6}, True)
def lastlight(name, wood="#122a36", bare="#26395a", snow="#6f83bd", glow="#ff9c86", gold="#ffd0a0", side=(-.8, -.35, .3), line=.4, k=.9):
    """The great mountain after sunset: blue in its own shadow, while one flank of the snow still holds the sun."""
    wood, bare, snow, glow, gold = map(C_, (wood, bare, snow, glow, gold)); s_ = np.array(side) / np.linalg.norm(side)
    def make(t):
        p, _ = where_(t); n = node(t, "ShaderNodeNewGeometry", "Normal", True); nz = n.split()[2]; f, h = attr(t, "flow", out="Fac"), attr(t, "tall", out="Fac"); a, b, r = noise(t, p, .0022, 7, .62), noise(t, p, .02, 6, .7), noise(t, p * (1., 1., .22), .012, 6, .7); rib = smooth(t, .42, .6, r * .6 + b * .4 - (f - .3) * .35)
        lay = smooth(t, line - .14, line + .13, h + (a - .5) * .3 + (b - .5) * .16 + (f - .25) * .3) * (1. - rib * smooth(t, 1.05, .45, h) * .85); lit = smooth(t, .02, .75, n.dot(tuple(map(float, s_))) + (b - .5) * .3) * smooth(t, .3, .62, h + (a - .5) * .15)
        c = mix(t, smooth(t, line * .3, line * .8, h + (a - .5) * .2), wood, bare) * (.6 + .8 * b); c = mix(t, lay, c, snow * 1. if isinstance(snow, E) else snow); hot = mix(t, smooth(t, .55, .95, h), glow, gold); return surface(t, c * (1. - lit * .6), .8, b * .7 + a, .6, 14., .1, emit=hot * (lit * (.22 + .78 * lay) * k) + c * .16)
    return material(name, make)
