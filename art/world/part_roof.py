
# ================================================================ roofs, stonework and thatch made of real pieces
Build.heap = lambda s: s.__dict__.setdefault("k_", Works(len(s.v) + 5)); Build.pitch, Build.fish, Build.rafter, Build.bells = 0., 0., True, 0.
def sweep_(k, P, prof, tint, kind="tile", closed=True, soft=False):
    """A cross-section [(side, up)…] carried along a path."""
    P = np.asarray(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; e = np.cross(d, UP); e /= np.linalg.norm(e, axis=1)[:, None] + 1e-9; u = np.cross(e, d); q = np.array(list(prof) + ([prof[0]] if closed else []), float); k.sheet(P[:, None] + e[:, None] * q[None, :, :1] + u[:, None] * q[None, :, 1:], tint, 0., soft, kind)
def steps_(P, gap): P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, L[-1], max(1, int(round(L[-1] / gap))) + 1); return np.column_stack([np.interp(t, L, P[:, i]) for i in range(3)])
def ridge_(k, P, w, h, tint, layers=4):
    """Courses of flat tile with a row of half-rounds along the top."""
    Q = steps_(P, .9)
    for j in range(layers): a = w / 2 * (1 - .34 * j / layers) * (1.07 if j % 2 == 0 else .93); sweep_(k, Q, [(-a, h * j / layers), (-a, h * (j + .84) / layers), (a, h * (j + .84) / layers), (a, h * j / layers)], tint)
    C = steps_(P, max(.34, w * .8)) + (0, 0, h); k.pole(C[:-1], C[1:] + (C[1:] - C[:-1]) * .1, w * .33, tint, w * .27, 8, kind="tile")
def oni(k, at, yaw, s, tint):
    """The demon's face that ends a ridge."""
    f = Works(3); f.box((0, 0, .5), (.14, 1., 1.), tint, kind="tile"); f.blob([(.1, 0, .52), (.12, -.2, .66), (.12, .2, .66), (.08, 0, .26), (.06, -.3, .36), (.06, .3, .36), (.09, -.18, .78), (.09, .18, .78)], [(.26, .2, .26), (.16, .17, .13), (.16, .17, .13), (.2, .5, .17), (.14, .2, .26), (.14, .2, .26), (.14, .24, .08), (.14, .24, .08)], tint, kind="tile")
    for q in (-1, 1): f.path([(.02, q * .24, .92), (.1, q * .34, 1.12), (.12, q * .26, 1.34)], .075, tint, 6, 0., .015, "tile"); f.blob([(0, q * .56, .22), (0, q * .62, .44), (0, q * .54, .66)], (.13, .26, .26), tint, kind="tile")
    f.pole([(.1, -.07, .24), (.1, .07, .24)], [(.15, -.07, .14), (.15, .07, .14)], .03, "#c9c2ae", .005, 5, kind="tile"); k.put(f, at, yaw, s)
def shachi(k, at, yaw, s, tint="#e0aa35"):
    """The gilded carp that guards a castle's ridge: it bites the tiles and throws its tail to the sky."""
    f = Works(5); t = np.linspace(0, 1, 15); P = bend_(np.array([(.35, 0, .12), (.05, 0, .25), (-.3, 0, .75), (-.28, 0, 1.35), (.1, 0, 1.85), (.42, 0, 2.2)]), 15); R = .34 * np.interp(t, (0, .12, .3, .7, 1), (.75, 1.1, 1., .55, .16)); f.tube(P, R, tint, 12, kind="metal"); f.blob([(.3, -.2, .42), (.3, .2, .42)], .14, "#1c1510", kind="glaze"); f.blob((.42, 0, .1), (.5, .5, .3), tint, kind="metal")
    def fan(o, d, side, L, n=7, spread=1.):
        d, side = np.asarray(d, float), np.asarray(side, float); a = np.linspace(-.62, .62, n) * spread; r = np.array([.12, .6, 1.])[:, None, None]; l = (1 - .16 * (np.arange(n) % 2))[None, :, None]; D = np.cos(a)[:, None] * d + np.sin(a)[:, None] * side; f.sheet(np.asarray(o) + D[None] * r * L * l, tint, 0., False, "metal")
    fan((.36, 0, 2.1), (.35, 0, .94), (0, 1, 0), .95, 9, 1.35); fan((.36, 0, 2.1), (.2, 0, .98), (.98, 0, -.2), .85, 9, 1.2); [fan((-.05, q * .28, .55), (-.3, q * .8, .35), (.2, .1 * q, .9), .62) for q in (-1, 1)]; [fan((-.52 + .1 * j, 0, .7 + .33 * j), (-.85, 0, .5), (.4, 0, .85), .4, 5) for j in range(4)]; k.put(f, at, yaw, s)
def bend_(P, n=24): P = np.asarray(P, float); t = np.linspace(0, len(P) - 1, n); i = np.clip(t.astype(int), 0, len(P) - 2); f = (t - i)[:, None]; g = lambda j: P[np.clip(j, 0, len(P) - 1)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
def gegyo(k, at, yaw, s, tint, gold="#c4913a"):
    """The carved pendant under a gable's peak."""
    f = Works(2); f.blob([(0, 0, -.1), (0, -.24, -.2), (0, .24, -.2), (0, -.4, -.06), (0, .4, -.06), (0, 0, -.42), (0, 0, -.66)], [(.1, .5, .5), (.1, .34, .3), (.1, .34, .3), (.09, .26, .16), (.09, .26, .16), (.1, .34, .3), (.09, .16, .26)], tint, kind="wood"); f.blob((.05, 0, -.1), (.08, .2, .2), gold, kind="metal"); k.put(f, at, yaw, s)
def bell(k, at, s=1., tint="#6f8a72"): f = Works(4); f.path([(0, 0, .3), (0, 0, 0)], .012, "#2a2320", 5, kind="metal"); f.turned([(.02, .02), (.07, 0), (.1, -.06), (.12, -.24), (.15, -.32), (.13, -.32), (.1, -.2)], (0, 0, 0), tint, 10, kind="metal"); f.path([(0, 0, -.2), (0, 0, -.5)], .008, "#2a2320", 5, kind="metal"); f.box((0, 0, -.6), (.12, .015, .2), tint, kind="metal"); k.put(f, at, 0., s)
def slopes_(W, Dp, g, rise, hipped, lift):
    """The four sides of a roof as surfaces: a function of (metres along the eave, share of the way up), half the eave, how far up each place reaches, metres up."""
    prof = lambda q: rise * (.62 * q + .38 * np.maximum(q, 0) ** 2.1); up_ = lambda u, v: lift * np.abs(np.clip(u, -1, 1)) ** 3.2 * (1 - v) ** 2; out = []
    for sg in (-1, 1):
        def S(x, v, sg=sg): L = W + (g - W) * np.clip(v / hipped, 0, 1) if hipped else W; return np.stack(np.broadcast_arrays(x * -sg, sg * Dp * (1 - v), prof(v) + up_(x / L, v)), -1)
        out.append((S, W, (lambda x: np.where(np.abs(x) <= g, 1., hipped * (W - np.abs(x)) / max(W - g, 1e-6))) if hipped else (lambda x: np.ones_like(x)), math.hypot(Dp, rise), max(Dp - 0, .1)))
    if hipped:
        for sg in (-1, 1):
            def S(y, v, sg=sg): return np.stack(np.broadcast_arrays(sg * (W + (g - W) * v / hipped), y * sg, prof(v) + up_(y / np.maximum(Dp * (1 - v), 1e-3), v)), -1)
            out.append((S, Dp, lambda y: np.minimum(hipped, 1 - np.abs(y) / Dp), math.hypot(W - g, float(prof(hipped))) / hipped, (W - g) / hipped))
    return out, prof
def facing(S, x, v): a = S(x + .02, v) - S(x - .02, v); b = S(x, v + .004) - S(x, v - .004); n = np.cross(a, b); return n / (np.linalg.norm(n, axis=-1)[..., None] + 1e-12)
def disc_(m=9): p = np.array([(0, .06), (.42, .06), (.5, 0), (.74, 0), (.8, .1), (1, .1), (1, -.6)]); a = np.linspace(0, math.tau, m + 1); return np.stack([np.repeat(p[:, 1:], m + 1, 1), np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a))], -1).reshape(-1, 3), grid(len(p), m + 1)
DISC = disc_()
def kawara(s, c, w, d, rise, over=1., g=None, tone=(.05, .055, .065), hipped=.5, lift=.35, thick=.2, kind=1, trim=(.42, .4, .36)):
    """A roof laid tile by tile: pans, half-round covers, crested eave ends, stacked ridges, demon faces, rafters underneath."""
    if kind == 5: return kaya(s, c, w, d, rise, over, g, tone, hipped, lift, thick)
    if kind != 1: return Build.roof_(s, c, w, d, rise, over, g, tone, hipped, lift, thick, kind, trim)
    k = s.heap(); c = np.array(c, float); W, Dp = w / 2 + over, d / 2 + over; g = W - over * .9 if hipped == 0 else (W - (Dp * hipped) * 1.02 if g is None else g); g = max(g, .25); g = W if hipped == 0 else g; sl, prof = slopes_(W, Dp, g, rise, hipped, lift); p = s.pitch or float(np.clip(2 * W / 46, .3, .6)); q_ = p / .3; r = p * .235; rn = k.r; wood = "#4b3424"; tile = np.asarray(tone, float) * 1.25
    for S, half, top, metres, run in sl:
        n = max(3, int(round(2 * half / p))); st = 2 * half / n; m = max(2, int(round(metres / (p * .98))))
        def lay(X, across, high, lipz, flare, rows=None):
            x, j = np.meshgrid(X, np.arange(m) if rows is None else rows, indexing="ij"); x, j = x.ravel(), j.ravel(); vm = top(x); v0 = j / m; ok = v0 < vm - .25 / m; x, j, v0, vm = x[ok], j[ok], v0[ok], vm[ok]; v1 = np.minimum((j + 1.14) / m, vm); N = facing(S, x, (v0 + v1) / 2 * .98 + .004); a, h = np.asarray(across), np.asarray(high); lz = np.where(j == 0, lipz[1], lipz[0]); V, H = [], []
            for v, hh, f in ((v0, np.broadcast_to(lz[:, None], (len(x), len(a))), 1.), (v0, np.broadcast_to(h + flare, (len(x), len(a))), 1.), (v1, np.broadcast_to(h * .84, (len(x), len(a))), .9)): V.append(S(x[:, None] + a[None] * f, np.broadcast_to(v[:, None], hh.shape)) + N[:, None] * hh[..., None] + c); H.append(hh)
            V = np.concatenate(V, 1); hh = np.concatenate(H, 1); k._add(V, grid(3, len(a)), tile * (.8 + .4 * rn.random(len(x)))[:, None], 0., True, np.stack([np.tile(np.repeat((0, 0, p), len(a))[None], (len(x), 1)), np.tile(np.tile(a, 3)[None], (len(x), 1)), hh], -1), (99., 9., 9.), "tile")
        X = -half + st * (np.arange(n) + .5); lay(X, np.array((-.36, -.15, .15, .36)) * st, np.array((.05, .012, .012, .05)) * q_, (-.01 * q_, -.1 * q_), .026 * q_); XB = -half + st * np.arange(1, n); th = np.linspace(math.pi, 0, 5); lay(XB, r * np.cos(th), r * np.sin(th) * 1.1 + .03 * q_, (0., -.02), .012 * q_)
        o = np.zeros(len(XB)); E = S(XB, o) + facing(S, XB, o + .004) * r * .75 + c; D = S(XB, o) - S(XB, o + .02); k.stamp(*DISC, E + D / np.linalg.norm(D, axis=1)[:, None] * .05 * q_, r * 1.32, tile * 1.15, np.arctan2(D[:, 1], D[:, 0]), kind="tile", soft=False)
        v = np.linspace(0, 1, 9)[:, None]; e = np.where(v <= (hipped or 2), half + ((g if half == W and hipped else half) - half) * np.clip(v / (hipped or 1), 0, 1), g) if S in (sl[0][0], sl[1][0]) else half * (1 - v * (hipped or 1)); vv = v if S in (sl[0][0], sl[1][0]) else v * hipped; u = np.linspace(-1, 1, 25)[None]; x = u * e; vv = np.broadcast_to(vv, x.shape); B = S(x, vv); N = facing(S, x, np.clip(vv, .004, .99)); k.sheet(B - N * .02 + c, "#1a1512", 0., True, "wood"); k.sheet((B - N * thick)[:, ::-1] + c, "#5a4130", 0., True, "planks"); k.sheet(np.stack([B[0] - N[0] * .02, B[0] - N[0] * thick]) + c, trim, 0., True, "wood")
        if s.rafter:
            for lay_, (dn, out, wide) in enumerate(((.26, .55, 1.), (.1, .02, .8))): X = np.arange(-half + .25 * q_, half - .2 * q_, .44 * q_); hi = np.minimum(top(X), over / run * 1.12); X, hi = X[hi > .05], hi[hi > .05]; lo = np.minimum(over / run * out * .5 + .012, hi * .5); N = facing(S, X, lo + .004); A, B = S(X, hi) - N * (thick + dn * .5 * q_) + c, S(X, lo) - N * (thick + dn * .5 * q_) + c; k.beam(A, B, .11 * q_ * wide, .13 * q_ * wide, wood); d_ = (B - A) / np.linalg.norm(B - A, axis=1)[:, None]; k.beam(B, B + d_ * .02, .1 * q_ * wide, .12 * q_ * wide, trim, kind="plaster")
    rw = float(np.clip(.02 * w + .16, .24, .9)); rh = rw * 1.05; dark = tile * .8; low = hipped > .9; L = (.9, .72)
    if not low:
        ridge_(k, np.array([(-g - .2, 0, rise - .04), (0, 0, rise - .1), (g + .2, 0, rise - .04)]) + c, rw, rh, dark, 5)
        for q in (-1, 1): (shachi(k, c + (q * (g + .02), 0, rise + rh * .95), 0. if q < 0 else math.pi, s.fish) if s.fish else None); oni(k, c + (q * (g + .22), 0, rise - rh * .35), 0. if q > 0 else math.pi, rw * 2.1, dark)
    for sx in (-1, 1):
        for sy in (-1, 1):
            if hipped: v = np.linspace(.0, hipped, 9); P = np.stack([sx * (W + (g - W) * v / hipped), sy * Dp * (1 - v), prof(v) + lift * (1 - v) ** 2 + .02], -1); P[0] += (sx * .1, sy * .1, .07 * lift); ridge_(k, P + c, rw * L[0], rh * L[1], dark, 3); oni(k, P[0] + c + (0, 0, -.02), math.atan2(sy * Dp, sx * (W - g + .01)), rw * 1.35, dark)
            if not low: v = np.linspace(hipped, 1, 7); x = sx * (g - rw * .7 if hipped else W - .2); P = np.stack([np.full(7, x), sy * Dp * (1 - v), prof(v) + (0. if hipped else lift * (1 - v) ** 2) + .03], -1); ridge_(k, P + c, rw * .7, rh * .5, dark, 2); oni(k, P[0] + c + (0, sy * .1, -.03), sy * math.pi / 2, rw * 1.1, dark)
            if s.bells and hipped: bell(k, c + (sx * (W - .15), sy * (Dp - .15), lift - thick - .3 * s.bells), s.bells)
        if not low:
            v = np.linspace(hipped, 1, 9); x = sx * (g + .02 if hipped else W + .03); y = Dp * (1 - v); z = prof(v) - .12 + (0. if hipped else lift * (1 - v) ** 2); m = 1. if hipped else .7; b = min(.5, .09 * d) * (1.1 if hipped else .8); gx = sx * (g - .35 * over if hipped else w / 2 - .06); k.sheet(np.stack([np.stack([np.full(9, gx), q * y * .97, z + .05], -1) for q in ((-1, 1) if sx > 0 else (1, -1))]) + c, "#d9d0bd", 0., True, "plaster")
            for q in (-1, 1): sweep_(k, np.stack([np.full(9, x), q * y, z], -1) + c, [(-.05, -b), (-.05, .06), (.05, .06), (.05, -b)], "#3a2219", "wood"); sweep_(k, np.stack([np.full(9, x + sx * .06), q * y, z - b * .8], -1) + c, [(-.02, -.05), (-.02, .02), (.02, .02), (.02, -.05)], "#b98a35", "metal")
            hy = np.arange(-Dp * (1 - hipped) * .72, Dp * (1 - hipped) * .72, .34 * q_); hz = np.interp(1 - np.abs(hy) / Dp, v, prof(v)); base = prof(hipped); k.beam(np.stack([np.full(len(hy), gx + sx * .04), hy, np.full(len(hy), base)], -1) + c, np.stack([np.full(len(hy), gx + sx * .04), hy, np.maximum(hz - b * .7, base + .02)], -1) + c, .07 * q_, .07 * q_, wood); gegyo(k, c + (x + sx * .1, 0, rise - .3 - b * .5), 0. if sx > 0 else math.pi, b * 1.9, "#3a2219")
    return c[2] + rise
def kaya(s, c, w, d, rise, over=1., g=None, tone=None, hipped=.5, lift=.1, thick=.5):
    """Thatch: a thick mat of reed, combed downhill, trimmed at the eaves, tied down along the ridge."""
    k = s.heap(); r = k.r; c = np.array(c, float); W, Dp = w / 2 + over, d / 2 + over; g = W if hipped == 0 else (W - (Dp * hipped) * 1.02 if g is None else g); g = max(g, .4); T = max(thick, .42); sl, prof = slopes_(W, Dp, g, rise, hipped, lift); straw = np.array(C_("#8d7a4e"))
    for i, (S, half, top, metres, run) in enumerate(sl):
        nv, nu = max(8, int(metres / .17)), max(12, int(2 * half / .2)); v = np.linspace(0, 1. if i < 2 else hipped, nv)[:, None]; u = np.linspace(-1, 1, nu)[None]; e = (W + (g - W) * np.clip(v / hipped, 0, 1) if hipped else W + 0 * v) if i < 2 else half * (1 - v); x = u * e; vv = np.broadcast_to(v, x.shape); B = S(x, vv); N = facing(S, x, np.clip(vv, .004, .98)); y = vv * metres; h = fbm2(x * .55 + i * 9, y * .55, 4, 3) * .16 + fbm2(x * 3.1, y * .7, 3, 8) * .07 - .06 * ((y / .55 + fbm2(x * .9, y * .1, 2, 5) * .8) % 1.); w_ = np.minimum(1, (1 - np.abs(u)) * 5.5) if hipped else np.ones_like(h); w_ = np.where((i < 2) & (vv > hipped) if hipped else False, 1, w_); P = B + N * ((T + h) * w_)[..., None] + np.array((0, 0, 1.)) * ((1 - w_) * T * 1.12)[..., None]; col = straw * (.62 + .75 * np.clip(fbm2(x * .8, y * .5, 4, 11) + .5, 0, 1))[..., None]; k.sheet(P + c, col.reshape(-1, 3), 0., True, "straw")
        E = [P[0] + (S(x[0], vv[0] + .0) - S(x[0], vv[0] + .03)) * a + N[0] * b + (0, 0, z) for a, b, z in ((0, 0, 0), (.35, -.04, -.03), (.42, -T * .3, -.02), (.18, -T * .36, 0), (.3, -T * .62, 0), (.08, -T * .68, 0), (.16, -T, 0), (-1.5, -T, 0))]; k.sheet(np.stack(E)[::-1] + c, "#7a683f", 0., True, "straw")
        n = int(metres * half * 2 * 14); x, v = r.uniform(-half, half, n), r.random(n) ** 1.2 * .97; ok = v < top(x) - .02; x, v = x[ok], v[ok]; N = facing(S, x, np.clip(v, .004, .98)); L = r.uniform(.3, .75, len(x)) / metres; A = S(x, v) + N * (T + .03); B = S(x + r.normal(0, .05, len(x)), v - L) + N * (T + r.uniform(-.02, .07, len(x)))[:, None]; k.beam(A + c, B + c, .022, .012, straw * r.uniform(.55, 1.55, (len(x), 1)), kind="straw")
        n = int(half * 2 * 42); x = r.uniform(-half, half, n) * .985; o = np.zeros(n); N = facing(S, x, o + .004); t = r.random(n) * T; D = S(x, o) - S(x, o + .02); D /= np.linalg.norm(D, axis=1)[:, None]; A = S(x, o + .01) + N * t[:, None]; k.beam(A + c, A + D * r.uniform(.12, .3, (n, 1)) + r.normal(0, .02, (n, 3)) + c, .02, .014, straw * r.uniform(.4, 1.3, (n, 1)), kind="straw")
    z = rise + T; P = np.array([(-g - .25, 0, z), (0, 0, z - .06), (g + .25, 0, z)]) + c; k.path(bend_(P, 9), .34, "#6b5a38", 9, kind="straw"); X = np.arange(-g + .3, g, .95); q = r.uniform(-.06, .06, len(X)); [k.pole(np.stack([X + q, 0 * X + y * 1.15, 0 * X + z - .78], -1) + c, np.stack([X - q, 0 * X - y * .42, 0 * X + z + .74], -1) + c, .062, "#54402c", .05, 7, kind="bark") for y in (-1, 1)]
    for y, h in ((-.44, .1), (.44, .1), (0, .36)): k.path(bend_(np.array([(-g - .5, y, z + h), (0, y, z + h - .06), (g + .5, y, z + h)]) + c, 9), .055, BAMB, 7)
    k.path([c + (x + .05 * math.sin(a), .4 * math.cos(a) + .0, z + .1 + .38 * math.sin(a)) for x in X[::2] for a in np.linspace(0, math.tau, 7)], .018, ROPE, 4) if False else None; n = int(g * 60); x = r.uniform(-g, g, n); y = r.normal(0, .2, n); A = np.stack([x, y, 0 * x + z + .2 - np.abs(y) * .5], -1) + c; k.beam(A, A + np.stack([r.normal(0, .12, n), r.normal(0, .12, n), r.uniform(.12, .5, n)], -1), .02, .008, np.array(C_("#5f7030")) * r.uniform(.6, 1.7, (n, 1)), kind="bamboo")
    if hipped and hipped < .95 or hipped == 0:
        for sx in (-1, 1): q = np.linspace(hipped, 1, 7); gx = sx * (g - .3 if hipped else w / 2 - .05); k.sheet(np.stack([np.stack([np.full(7, gx), t * Dp * (1 - q), prof(q) + T * .3], -1) for t in ((-1, 1) if sx > 0 else (1, -1))]) + c, "#5c4630", 0., True, "planks")
    return c[2] + z
Build.roof_, Build.done_ = Build.roof, Build.done; Build.roof = kawara
def done_(s, name, col=None):
    k = s.__dict__.pop("k_", None)
    if not s.v: return k.done(name, col)
    o = Build.done_(s, name, col); return o if k is None or not k.v else fuse(name, [o, k.done(name + " pieces", col)], col)
Build.done = done_
def finer(P, rows, cols):
    n, m = P.shape[:2]; a, b = np.linspace(0, n - 1, rows), np.linspace(0, m - 1, cols); i, j = np.minimum(a.astype(int), n - 2), np.minimum(b.astype(int), m - 2); fa, fb = (a - i)[:, None, None], (b - j)[None, :, None]; return (P[i][:, j] * (1 - fa) + P[i + 1][:, j] * fa) * (1 - fb) + (P[i][:, j + 1] * (1 - fa) + P[i + 1][:, j + 1] * fa) * fb
def masonry(k, P, size=1.1, deep=.16, tint="#857f72", seed=0, flat=1.25, fine=11., moss=.5):
    """Fitted stones pushed out of a wall; P runs up in rows and left to right in columns as seen from outside."""
    P = np.asarray(P, float); H = np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1).sum(); L = np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0).sum(); Q = finer(P, max(5, int(H / size * fine)), max(5, int(L / size * fine))); X, Y = np.meshgrid(np.linspace(0, L, Q.shape[1]), np.linspace(0, H, Q.shape[0])); a = fbm2(X / size * .7, Y / size * .7, 2, seed); d1, d2, i = cells2(X / size + a * .3, Y / size * flat + a * .2, seed, .82); e = np.clip((d2 - d1 - .025) / .17, 0, 1); q = 1 - (1 - e) ** 2.4; h = deep * (q * (.7 + .6 * i) + fbm2(X / size * 3, Y / size * 3, 4, seed + 5) * .3 * e)
    N = np.cross(np.gradient(Q, axis=1), np.gradient(Q, axis=0)); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; g = np.clip((fbm2(X * .3, Y * .3, 4, seed + 9) + .5) * 1.6 - .5, 0, 1) * moss * (1 - q * .75); col = np.array(C_(tint)) * (.05 + .95 * q ** 1.4)[..., None] * (.8 + .45 * ((i * 3.7) % 1))[..., None]; col = col * (1 - g[..., None]) + np.array(C_("#4a5a22")) * g[..., None]; k.sheet(Q + N * h[..., None], col.reshape(-1, 3), 0., True, "stone", (i * 7.31) % 1)
def stonebase(b, w, d, z0, z1, flare=.32, tone=STONE, size=None, seed=3):
    """A castle's foot: stones fitted dry on a curve that steepens to the top, long blocks laced at the corners."""
    k = b.heap() if isinstance(b, Build) else b; H = z1 - z0; size = size or float(np.clip(H * .13, .5, 1.3)); t = np.linspace(0, 1, 9); o = H * flare * (1 - t) ** 1.8; z = z0 + H * t; r = np.random.default_rng(seed)
    for i, (hx, hy, a) in enumerate(((w, d, 0), (d, w, math.pi / 2), (w, d, math.pi), (d, w, -math.pi / 2))): R = np.array([(math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)]); masonry(k, np.stack([np.stack([-(hx / 2 + o), -(hy / 2 + o), z], -1), np.stack([hx / 2 + o, -(hy / 2 + o), z], -1)], 1) @ R, size, size * .2, seed=seed + i)
    n = max(3, int(H / (size * .62))); zc = z0 + (np.arange(n) + .5) * H / n; oc = np.interp(zc, z, o)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): L = np.where((np.arange(n) + i) % 2, 1.9, .95) * size * r.uniform(.9, 1.1, n); M = np.where((np.arange(n) + i) % 2, .95, 1.9) * size * r.uniform(.9, 1.1, n); k.box(np.stack([sx * (w / 2 + oc + .1 * size - L / 2), sy * (d / 2 + oc + .1 * size - M / 2), zc], -1), np.stack([L, M, np.full(n, H / n * .97)], -1), "#948d7e", kind="stone")
