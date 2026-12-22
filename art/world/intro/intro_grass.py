# Runs inside intro.py. What grows in the field at Home: silver grass in three ages, other grasses, the wild flowers of autumn.
# Every plant is modelled once in metres, with its downwind side along +x, and set down by the thousand where the old field stood.
class Sward:
    """Blades, hairs and petals by the thousand in one mesh. u runs across a blade, v along it; own is its shade; slot its material."""
    def __init__(s): s.v, s.f, s.uv, s.o, s.m, s.n = [], [], [], [], [], 0
    def _add(s, V, q, uv, own_, slot):
        n, k = V.shape[:2]; s.v.append(V.reshape(-1, 3)); s.f.append((q[None] + (np.arange(n) * k)[:, None, None]).reshape(-1, 4) + s.n); s.n += n * k; s.uv.append(np.broadcast_to(uv, (n, k, 2)).reshape(-1, 2)); s.o.append(np.repeat(np.broadcast_to(np.asarray(own_, float), (n,)), k)); s.m.append(np.full(n * len(q), slot, "i4"))
    def strip(s, P, W, side, own_=.5, fold=0., slot=0):
        """n ribbons: P (n, rows, 3), widths (n, rows), side (n, 3) or (n, rows, 3). fold lifts the edges to a gutter."""
        P = np.asarray(P, float); n, m = P.shape[:2]; side = np.asarray(side, float); side = side[:, None] if side.ndim == 2 else side; side = side / (np.linalg.norm(side, axis=-1, keepdims=True) + 1e-9); W = np.broadcast_to(np.asarray(W, float), (n, m))[..., None] / 2; r = 3 if fold else 2; x = np.linspace(-1, 1, r)[None, None, :, None]
        V = P[:, :, None] + side[:, :, None] * W[:, :, None] * x
        if fold: up_ = np.cross(side, np.gradient(P, axis=1)); up_ /= np.linalg.norm(up_, axis=-1, keepdims=True) + 1e-9; V = V + up_[:, :, None] * W[:, :, None] * fold * np.abs(x)
        i = np.arange(m - 1)[:, None] * r + np.arange(r - 1)[None]; q = np.stack([i, i + 1, i + 1 + r, i + r], -1).reshape(-1, 4); uv = np.stack(np.meshgrid(np.linspace(0, 1, r), np.linspace(0, 1, m)), -1).reshape(1, -1, 2); s._add(V.reshape(n, -1, 3), q, uv, own_, slot)
    def kite(s, A, B, side, w, own_=.5, slot=0, v0=0., v1=1., at_=.45):
        """n four-cornered hairs or petals from A to B, widest part way along."""
        A, B = np.broadcast_arrays(np.asarray(A, float), np.asarray(B, float)); n = len(A); side = np.asarray(side, float); side = side / (np.linalg.norm(side, axis=-1, keepdims=True) + 1e-9) * (np.broadcast_to(np.asarray(w, float), (n,))[:, None] / 2); M = A + (B - A) * at_; v0, v1 = (np.broadcast_to(np.asarray(x, float), (n,)) for x in (v0, v1)); c = v0 + (v1 - v0) * at_
        uv = np.stack([np.stack([0 * v0 + .5, v0], -1), np.stack([0 * c, c], -1), np.stack([0 * v1 + .5, v1], -1), np.stack([0 * c + 1, c], -1)], 1); s._add(np.stack([A, M - side, B, M + side], 1), np.array([(0, 1, 2, 3)]), uv, own_, slot)
    def done(s, name, mats, col):
        o = mesh(name, np.concatenate(s.v), np.concatenate(s.f), mats[0], True, np.concatenate(s.uv), {"own": np.concatenate(s.o)}, col)
        if len(mats) > 1: [o.data.materials.append(m) for m in mats[1:]]; o.data.polygons.foreach_set("material_index", np.concatenate(s.m))
        return o
unit_ = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
flat_ = lambda a: np.stack([np.cos(a), np.sin(a), 0 * a], -1)

# ---------------------------------------------------------------- what they are made of
def blade_(t):
    """A grass leaf: dark and damp at its foot, a pale rib, dry ends, light coming through."""
    u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); o, r = own(t), rnd(t); a, b = inst(t, "root"), inst(t, "tip"); vein = noise(t, vec(t, u * 9. + o * 40., v * 1.6, r * 9.), 1., 3, .6)
    c = mix(t, v ** 1.15, a * .6, b) * (.55 + .75 * o) * (.74 + .52 * vein); c = mix(t, smooth(t, .72, 1., o + v * .16) * smooth(t, .1, .8, v) * .85, c, b * vec(t, 1.45, 1.05, .5) + vec(t, .06, .035, .006)); c = mix(t, (1. - smooth(t, .0, .13, (u - .5).abs())) * .5, c, c * 1.5 + .035)
    return surface(t, c, .44, vein, .12, .004, .42, .45, thin=(1.3, 1.3, .8))
def silk_(t):
    """The hair of a silver-grass plume: it hardly has a colour of its own, it burns when the sun stands behind it."""
    u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); o = own(t); c = mix(t, v, inst(t, "root"), inst(t, "tip")) * (.62 + .55 * o); return surface(t, c, .5, spec=.35, through=.66, thin=(1.2, 1.14, 1.))
def straw_leaf(t): u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); return surface(t, mix(t, v, (.085, .1, .028), (.42, .31, .13)) * (.6 + .7 * own(t)), .5, through=.25)
def flower_(t):
    """Petals and leaves of the small flowers; own chooses the shade, v fades to the throat. Slot colours come with each copy."""
    u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); c = inst(t, "tip") * (.6 + .65 * own(t)) * mix(t, smooth(t, 0., .4, v), (.5, .45, .5), (1., 1., 1.)); return surface(t, c, .45, spec=.35, through=.45, thin=1.25)
blade, silk, culm_, corolla = material("Blade", blade_), material("Silk", silk_), material("Culm", straw_leaf), material("Corolla", flower_)
pistil = material("Pistil", lambda t: surface(t, mix(t, own(t), (.55, .3, .02), (1., .72, .12)), .6)); herb = material("Herb", lambda t: surface(t, mix(t, uvy(t), (.035, .06, .014), (.16, .22, .05)) * (.6 + .8 * own(t)), .5, through=.3)); burnet = material("Burnet", lambda t: surface(t, mix(t, own(t), (.09, .004, .012), (.36, .02, .03)), .6, through=.2))

# ---------------------------------------------------------------- grasses
def blades_(g, r, n, h, w, spread, lean=(.05, .45), bend=(.15, .9), rows=6, fold=.35, down=.6, own_=None, slot=0, base=None, az=None):
    """n arching blades from one tuft; all of them give way to +x a little. h, w: ranges in metres."""
    q = np.sqrt(r.random(n)) * spread; a = r.uniform(0, math.tau, n); az = r.uniform(0, math.tau, n) if az is None else az; H = r.uniform(*h, n) if np.ndim(h) else h; y = np.linspace(0, 1, rows)[None]; out = unit_(flat_(az) + np.array((down, 0, 0))); L, B = r.uniform(*lean, n)[:, None], (r.uniform(0, 1, n) ** 1.5 * (bend[1] - bend[0]) + bend[0])[:, None]
    b = np.column_stack([np.cos(a) * q, np.sin(a) * q, 0 * q]) if base is None else base; P = b[:, None] + out[:, None] * (H[:, None] * (L * y + B * y ** 2.3) * .8)[..., None] + UP * (H[:, None] * (y - .32 * B * y ** 2.8))[..., None]; side = np.cross(out, UP) + r.normal(0, .25, (n, 3)); W = r.uniform(*w, n)[:, None] * np.maximum(.05, 1 - y ** 2.4) * (.72 + .4 * np.sin(y * 2.6))
    g.strip(P, W, side, r.random(n) if own_ is None else own_, fold, slot); return P
def silver(name, col, seed, culms=6, spread=.16, h=(1.02, 1.42), racemes=22, hairs=40, wide=.0032, hair=.017, age=.5, leaves=26, leafy=1., rows=8):
    """A stool of silver grass. age 0: copper and still closed. .5: open silver. 1: white, loose and half shed."""
    g, r = Sward(), np.random.default_rng(seed); y = np.linspace(0, 1, rows)[None]; n = culms; a = r.uniform(0, math.tau, n); q = np.sqrt(r.random(n)) * spread; b = np.column_stack([np.cos(a) * q, np.sin(a) * q, 0 * a]); H = r.uniform(*h, n); az = r.normal(0, .8, n); o = flat_(az); L = r.uniform(.1, .34, n)
    P = b[:, None] + o[:, None] * (H[:, None] * L[:, None] * y ** 1.9)[..., None] + UP * (H[:, None] * (y - .1 * L[:, None] * y ** 3))[..., None]; W = np.full((n, rows), .0065 if racemes > 12 else .012) * (1 - .45 * y); s_ = np.cross(o, UP); g.strip(P, W, s_, .5, 0., 1); g.strip(P, W, np.cross(s_, P[:, -1] - P[:, -2]), .5, 0., 1)
    top = P[:, -1]; ax = unit_(P[:, -1] - P[:, -2]); m = racemes; T = np.repeat(top, m, 0); A = np.repeat(ax, m, 0); u = np.tile((np.arange(m) + .5) / m, n); N = n * m; open_ = .35 + .75 * min(age * 1.6, 1.); f = r.uniform(0, math.tau, N); o = flat_(f) * np.array((1., .75, 0)); l = (.27 - .11 * u) * r.uniform(.8, 1.2, N) * (1 + .15 * age); z0 = T + A * (u * .1)[:, None] - A * .02; k = 9; t = np.linspace(0, 1, k)[None]; L_ = l[:, None]
    X = (.18 + .5 * open_) * L_ * t ** 2.; R = z0[:, None] + UP * (L_ * (1.02 * t - (.12 + .34 * open_) * t ** 2.4))[..., None] + o[:, None] * (L_ * open_ * (.3 * t + .22 * t ** 2))[..., None] + np.array((1., 0, 0)) * X[..., None]; g.strip(R, np.full((N, k), wide * .8), np.cross(o, UP) + r.normal(0, .2, (N, 3)), r.uniform(.2, .6, N), 0., 2)
    M = N * hairs; i = np.repeat(np.arange(N), hairs); v = np.clip((np.tile(np.arange(hairs), N) + r.random(M)) / hairs, .02, .999); keep = r.random(M) < 1.05 - .45 * max(age - .6, 0) * (1 + v); i, v = i[keep], v[keep]; M = len(i); j = np.minimum((v * (k - 1)).astype(int), k - 2); w = (v * (k - 1) - j)[:, None]; C = R[i, j] * (1 - w) + R[i, j + 1] * w; D = unit_(R[i, j + 1] - R[i, j]); sp = r.normal(size=(M, 3)); sp = unit_(sp - D * (sp * D).sum(1)[:, None])
    ln = hair * (1.2 - .5 * v) * r.uniform(.7, 1.3, M) * (.75 + .6 * age); E = C + (D * (.95 - .35 * age) + sp * (.3 + .55 * age) + np.array((.3 * age, 0, 0))) * ln[:, None]; g.kite(C, E, np.cross(D, sp), ln * (.15 if racemes > 12 else .3), r.random(M), 2, .25 + .4 * v, .6 + .4 * v)
    if leaves:
        n2 = int(leaves * .45); blades_(g, r, leaves, (.55, 1.05), (.0075, .013), spread * 1.1, (.06, .4), (.25, 1.1), 8, .5, .8); c = r.integers(0, n, n2); t_ = r.uniform(.15, .62, n2); jj = (t_ * (rows - 1)).astype(int); base = P[c, jj]; blades_(g, r, n2, (.35, .75), (.006, .011), 0, (.2, .7), (.5, 1.3), 8, .5, 1.2, base=base)
    return g.done(name, [blade, culm_, silk], col)
def tussock(name, col, seed, n=110, h=(.4, .85), w=(.0022, .0042), spread=.2, rows=6, **kw): g, r = Sward(), np.random.default_rng(seed); blades_(g, r, n, h, w, spread, rows=rows, **kw); return g.done(name, [blade], col)
def foxtail(name, col, seed, n=9):
    """Green bristle grass: drooping, bristly heads that light up along their rim."""
    g, r = Sward(), np.random.default_rng(seed); P = blades_(g, r, n, (.55, .95), (.0025, .0035), .13, (.05, .3), (.35, .9), 9, 0., .8, slot=1); blades_(g, r, 16, (.3, .6), (.005, .009), .14, rows=6)
    e = P[:, -1]; d = unit_(P[:, -1] - P[:, -2]); k = 130; t = np.tile(np.linspace(0, 1, k), n); E_ = np.repeat(e, k, 0) + np.repeat(d, k, 0) * (t * .075)[:, None] - UP * (t ** 2 * .035)[:, None]; b = ball(n * k, r); b = unit_(b + np.repeat(d, k, 0) * .8); R = .0055 * np.sin(np.clip(t * 1.05, 0, 1) * math.pi) ** .5; C = E_ + b * R[:, None]; g.kite(C - b * .004, C + b * r.uniform(.006, .013, n * k)[:, None], ball(n * k, r), .0022, r.random(n * k), 2, .1, 1.); return g.done(name, [blade, culm_, silk], col)
def airy(name, col, seed, n=7):
    """Panic grass: a cloud of tiny seeds on stems too thin to see."""
    g, r = Sward(), np.random.default_rng(seed); P = blades_(g, r, n, (.7, 1.15), (.0022, .003), .12, (.05, .3), (.2, .7), 8, 0., .8, slot=1); blades_(g, r, 18, (.35, .7), (.004, .007), .14, rows=6); m = 16
    e = np.repeat(P[:, -1], m, 0); d = np.repeat(unit_(P[:, -1] - P[:, -3]), m, 0); u = np.tile(np.arange(m) / m, n); a = r.uniform(0, math.tau, n * m); o = flat_(a); l = .17 * (1 - u * .6) * r.uniform(.7, 1.2, n * m); b0 = e - d * ((1 - u) * .24)[:, None]; t = np.linspace(0, 1, 5)[None]; R = b0[:, None] + (d[:, None] * .6 + o[:, None] * .75) * (l[:, None] * t)[..., None] - UP * (l[:, None] * .3 * t ** 2.2)[..., None]; g.strip(R, .0011, np.cross(o, d) + .01, .5, 0., 1)
    k = 11; q = np.repeat(np.arange(n * m), k); v = r.uniform(.25, 1, len(q)); j = np.minimum((v * 4).astype(int), 3); w = (v * 4 - j)[:, None]; C = R[q, j] * (1 - w) + R[q, j + 1] * w; b = ball(len(q), r); g.kite(C, C + b * .012 - UP * .006, ball(len(q), r), .0052, r.random(len(q)), 2, .3, 1.); return g.done(name, [blade, culm_, silk], col)

# ---------------------------------------------------------------- the flowers of autumn: bellflower, valerian, burnet, aster, pink, bush clover
def stems_(g, r, n, h, spread, w=.003, lean=(.05, .3), rows=7, slot=1): return blades_(g, r, n, h, (w, w * 1.2), spread, lean, (.1, .5), rows, 0., .5, slot=slot)
def leaflets(g, r, P, k, L, W, slot=1, lo=.1, hi=.8):
    """Small pointed leaves up the stems."""
    n, m = P.shape[:2]; i = np.repeat(np.arange(n), k); v = r.uniform(lo, hi, n * k); j = np.minimum((v * (m - 1)).astype(int), m - 2); w = (v * (m - 1) - j)[:, None]; C = P[i, j] * (1 - w) + P[i, j + 1] * w; o = flat_(r.uniform(0, math.tau, n * k)); d = o + UP * r.uniform(-.1, .5, (n * k, 1)); g.kite(C, C + unit_(d) * (L * r.uniform(.6, 1.2, n * k))[:, None], np.cross(d, UP) + r.normal(0, .15, (n * k, 3)), W, r.random(n * k), slot, .2, .9)
def stars(g, r, C, N, petals, R, wide, cup=.25, slot=0, notch=0., tilt=.2):
    """Open flowers at C facing N, each petal two kites wide enough to touch."""
    n = len(C); N = unit_(N + r.normal(0, tilt, (n, 3))); a = unit_(np.cross(N, ball(n, r))); b = np.cross(N, a); th = np.tile(np.arange(petals) / petals * math.tau, n) + np.repeat(r.uniform(0, 6, n), petals); i = np.repeat(np.arange(n), petals); d = a[i] * np.cos(th)[:, None] + b[i] * np.sin(th)[:, None]; s_ = np.cross(N[i], d); Q = R * r.uniform(.85, 1.12, n)[i][:, None]; o = np.repeat(r.random(n), petals) * .7 + r.random(n * petals) * .3
    g.kite(C[i] + d * R * .06, C[i] + (d + N[i] * cup) * Q, s_, wide, o, slot, 0., 1., .58)
def button(g, C, N, R, slot): n = len(C); a = unit_(np.cross(N, UP + .01)); b = np.cross(N, a); [g.kite(C - d * R + N * R * .3, C + d * R + N * R * .3, e, R * 1.7, .3 + .5 * k, slot, 0., 1., .5) for k, (d, e) in enumerate(((a, b), (unit_(a + b), unit_(a - b))))]
def bellflower(name, col, seed): g, r = Sward(), np.random.default_rng(seed); P = stems_(g, r, 5, (.45, .75), .1); leaflets(g, r, P, 16, .045, .016, 1); e = P[:, -1]; C = np.concatenate([e, P[:, -2] + r.normal(0, .03, (5, 3))]); N = unit_(flat_(r.uniform(0, 6.3, 10)) * .8 + UP * .7); stars(g, r, C, N, 5, .034, .03, .35, 0); button(g, C + N * .004, N, .005, 2); g.kite(C[5:] - UP * .02, C[5:] + UP * .012, ball(5, r), .02, .8, 0, .6, 1.); return g.done(name, [corolla, herb, pistil], col)
def valerian(name, col, seed):
    """Golden lace: flat-topped clusters of tiny yellow flowers, taller than the grass."""
    g, r = Sward(), np.random.default_rng(seed); P = stems_(g, r, 5, (.75, 1.1), .1, .0036); leaflets(g, r, P, 12, .09, .022, 1, .05, .6); m = 14; e = np.repeat(P[:, -1], m, 0); a = r.uniform(0, math.tau, 5 * m); q = np.sqrt(r.random(5 * m)); T = e + np.column_stack([np.cos(a) * q * .075, np.sin(a) * q * .075, .05 + .015 * r.random(5 * m) - .02 * q ** 2]); g.strip(np.stack([e - UP * .02, (e + T) / 2 - UP * .012, T], 1), .0016, r.normal(size=(5 * m, 3)), .6, 0., 1)
    k = 16; C = np.repeat(T, k, 0) + np.column_stack([r.normal(0, .011, (5 * m * k, 2)), r.normal(0, .004, 5 * m * k)]); stars(g, r, C, np.tile(UP, (len(C), 1)), 3, .0042, .0062, .1, 0, tilt=.5); return g.done(name, [corolla, herb, pistil], col)
def burnets(name, col, seed):
    """Great burnet: dark red knobs on wires, the last thing standing against the light."""
    g, r = Sward(), np.random.default_rng(seed); P = stems_(g, r, 6, (.7, 1.2), .1, .0026, (.05, .3), 8); leaflets(g, r, P, 9, .05, .018, 1, .02, .4); m = 4; i = np.repeat(np.arange(6), m); v = r.uniform(.5, .95, 6 * m); j = (v * 7).astype(int); b0 = P[i, j]; o = flat_(r.uniform(0, 6.3, 6 * m)); T = b0 + o * r.uniform(.04, .1, (6 * m, 1)) + UP * r.uniform(.07, .2, (6 * m, 1)); g.strip(np.stack([b0, (b0 + T) / 2 + o * .02, T], 1), .0018, np.cross(o, UP), .5, 0., 1); C = np.concatenate([P[:, -1], T]); k = 46; n = len(C); D = ball(n * k, r); c = np.repeat(C, k, 0) + D * (.0062, .0062, .0125); g.kite(c - D * .002, c + D * .0038 + UP * .001, np.cross(D, UP) + .001, .0052, r.random(n * k), 0); return g.done(name, [burnet, herb], col)
def aster(name, col, seed): g, r = Sward(), np.random.default_rng(seed); P = stems_(g, r, 7, (.35, .7), .13, .0026); leaflets(g, r, P, 14, .035, .01, 1); m = 3; i = np.repeat(np.arange(7), m); T = P[i, -1] + np.column_stack([r.normal(0, .035, (7 * m, 2)), r.uniform(-.05, .03, 7 * m)]); g.strip(np.stack([P[i, -3], T], 1), .0016, r.normal(size=(7 * m, 3)), .5, 0., 1); N = unit_(r.normal(0, .35, (7 * m, 3)) + UP); stars(g, r, T, N, 13, .0165, .0062, .05, 0); button(g, T, N, .0052, 2); return g.done(name, [corolla, herb, pistil], col)
def pink(name, col, seed): g, r = Sward(), np.random.default_rng(seed); P = stems_(g, r, 8, (.3, .55), .1, .0022); leaflets(g, r, P, 7, .05, .005, 1); N = unit_(flat_(r.uniform(0, 6.3, 8)) * .7 + UP); C = P[:, -1]; stars(g, r, C, N, 5, .02, .016, .1, 0); stars(g, r, C, N, 17, .026, .0022, .02, 0); return g.done(name, [corolla, herb, pistil], col)
def clover(name, col, seed):
    """Bush clover: long arching sprays hung with small magenta flowers."""
    g, r = Sward(), np.random.default_rng(seed); n = 13; P = blades_(g, r, n, (.8, 1.35), (.003, .004), .12, (.15, .6), (.6, 1.3), 12, 0., .7, slot=1); k = 34; i = np.repeat(np.arange(n), k); v = r.uniform(.15, 1, n * k); j = np.minimum((v * 11).astype(int), 10); w = (v * 11 - j)[:, None]; C = P[i, j] * (1 - w) + P[i, j + 1] * w; o = flat_(r.uniform(0, 6.3, n * k))
    for q in (-.5, 0, .5): d = unit_(o + np.cross(o, UP) * q * 1.4 + UP * .15); g.kite(C, C + d * .026, np.cross(d, UP), .014, r.random(n * k), 1, .3, 1., .55)
    f = r.random(n * k) < .75; D = unit_(ball(f.sum(), r) - UP * .5); B = C[f] + r.normal(0, .012, (f.sum(), 3)); [g.kite(B, B + unit_(D + r.normal(0, .5, D.shape)) * .013, ball(len(D), r), .008, r.random(len(D)), 0) for _ in range(2)]; return g.done(name, [corolla, herb], col)

young, prime, late, silverfar, silverfield = (collection("silver " + n) for n in ("young", "prime", "late", "far", "field")); fine, broadleaf_, dry, fox, wisps, sod = (collection("grass " + n) for n in ("fine", "broad", "dry", "foxtail", "airy", "sod"))
for i in range(4): silver(f"Silver young {i}", young, 10 + i, 5, .13, (.95, 1.35), 18, 44, .003, .012, .12); silver(f"Silver prime {i}", prime, 20 + i, 6, .16, (1., 1.42), 24, 44, .0032, .017, .55); silver(f"Silver late {i}", late, 30 + i, 5, .15, (.95, 1.35), 20, 44, .003, .021, .95)
for i in range(4): silver(f"Silver far {i}", silverfar, 40 + i, 9, .5, (.95, 1.45), 7, 9, .012, .055, (.3, .6, .8, .55)[i], 12, rows=5); silver(f"Silver field {i}", silverfield, 50 + i, 16, 1.5, (.95, 1.5), 4, 4, .045, .15, .6, 0, rows=3)
for i in range(4): tussock(f"Fine {i}", fine, 60 + i); tussock(f"Broad {i}", broadleaf_, 70 + i, 26, (.45, .95), (.007, .013), .16, 8, fold=.5, bend=(.3, 1.2)); tussock(f"Dry {i}", dry, 80 + i, 60, (.3, .8), (.003, .006), .2, 6, bend=(.3, 1.6), lean=(.1, .9)); tussock(f"Sod {i}", sod, 90 + i, 90, (.1, .32), (.004, .008), .28, 4, bend=(.3, 1.4))
for i in range(3): foxtail(f"Foxtail {i}", fox, i); airy(f"Airy {i}", wisps, i)
wild = {n: collection("wild " + n) for n in ("bellflower", "valerian", "burnets", "aster", "pink", "clover")}; [globals()[n](f"{n} {i}", c, i + 7) for n, c in wild.items() for i in range(3)]
said("grass makers", {c.name: sum(len(o.data.polygons) for o in c.objects) // len(c.objects) for c in (young, prime, late, silverfar, silverfield, fine, broadleaf_, dry, fox, wisps, sod, *wild.values())})
