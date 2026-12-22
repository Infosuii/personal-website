
# ================================================================ things people have made
import bmesh
def ball_(n=7, m=10): v = np.linspace(-math.pi / 2, math.pi / 2, n); a = np.linspace(0, math.tau, m + 1); return np.stack([np.outer(np.cos(v), np.cos(a)), np.outer(np.cos(v), np.sin(a)), np.repeat(np.sin(v)[:, None], m + 1, 1)], -1).reshape(-1, 3) * .5, grid(n, m + 1)
BALL = ball_()
KINDS = list(SKINS)
class Works:
    """Joinery in bulk: thousands of beams, poles and boxes gathered into one mesh. Each piece knows its own shade, its own surface and where its edges are."""
    def __init__(s, seed=3): s.v, s.f, s.c, s.g, s.o, s.sm, s.l, s.h, s.k, s.n, s.r, s.even = [], [], [], [], [], [], [], [], [], 0, np.random.default_rng(seed), False
    def _add(s, V, q, tint, glow=0., soft=False, loc=None, half=(9., 9., 9.), kind=None, own=None):
        n, k = V.shape[:2]; s.v.append(V.reshape(-1, 3)); s.f.append((q[None] + (np.arange(n) * k)[:, None, None]).reshape(-1, 4) + s.n); s.n += n * k; t = np.asarray(C_(tint) if isinstance(tint, str) else tint, float); s.c.append(t if t.ndim == 2 and len(t) == n * k and k > 1 else np.repeat(np.broadcast_to(t, (n, 3)), k, 0)); s.g.append(np.repeat(np.broadcast_to(np.asarray(glow, float), (n,)), k)); s.sm.append(np.full(n * len(q), soft))
        own = np.repeat(np.full(n, .55) if s.even else s.r.random(n), k) if own is None else np.broadcast_to(own, (n, k)).ravel() if np.ndim(own) != 1 or len(np.atleast_1d(own)) != n else np.repeat(own, k); s.o.append(own); s.l.append((V if loc is None else np.broadcast_to(loc, V.shape)).reshape(-1, 3)); s.h.append(np.repeat(np.broadcast_to(np.asarray(half, float), (n, 3)), k, 0)); s.k.append(np.full(n * len(q), KINDS.index(kind or kind_of(tint, glow))))
    def _axes(s, A, B):
        A, B = np.broadcast_arrays(np.asarray(A, float).reshape(-1, 3), np.asarray(B, float).reshape(-1, 3)); d = B - A; L = np.linalg.norm(d, axis=1); d = d / (L[:, None] + 1e-9); e = np.cross(d, UP); k = np.linalg.norm(e, axis=1); e[k < 1e-3] = (1, 0, 0); e = e / np.linalg.norm(e, axis=1)[:, None]; return A, B, d, e, np.cross(e, d), L
    def beam(s, A, B, w, h, tint, glow=0., kind=None, own=None):
        A, B, d, e, u, L = s._axes(A, B); n = len(A); w, h = (np.broadcast_to(np.asarray(x, float), (n,)) / 2 for x in (w, h)); k = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]); off = e[:, None] * k[None, :, :1] * w[:, None, None] + u[:, None] * k[None, :, 1:] * h[:, None, None]; c = np.broadcast_to(k[None], (n, 4, 2)) * np.stack([w, h], 1)[:, None]; l = np.concatenate([np.concatenate([np.broadcast_to((q * L / 2)[:, None, None], (n, 4, 1)), c], 2) for q in (-1, 1)], 1)
        s._add(np.concatenate([A[:, None] + off, B[:, None] + off], 1), np.array([(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)]), tint, glow, False, l, np.stack([L / 2, w, h], 1), kind, own)
    def pole(s, A, B, r, tint, r1=None, m=6, glow=0., kind=None, own=None, along=0.):
        A, B, d, e, u, L = s._axes(A, B); n = len(A); r = np.broadcast_to(np.asarray(r, float), (n,))[:, None, None]; r1 = r if r1 is None else np.broadcast_to(np.asarray(r1, float), (n,))[:, None, None]; a = np.arange(m) / m * math.tau; o = e[:, None] * np.cos(a)[None, :, None] + u[:, None] * np.sin(a)[None, :, None]; i = np.arange(m); c = np.broadcast_to(np.stack([np.cos(a), np.sin(a)], 1)[None], (n, m, 2)); x = np.broadcast_to(np.asarray(along, float), (n,))
        s._add(np.concatenate([A[:, None] + o * r, B[:, None] + o * r1], 1), np.stack([i, (i + 1) % m, (i + 1) % m + m, i + m], 1), tint, glow, True, np.concatenate([np.concatenate([np.broadcast_to((x + q * L)[:, None, None], (n, m, 1)), c * R], 2) for q, R in ((0, r), (1, r1))], 1), (99., 9., 9.), kind or ("lantern" if np.max(glow) > 5 else None), own)
    def box(s, C, size, tint, yaw=0., glow=0., kind=None, own=None):
        C = np.asarray(C, float).reshape(-1, 3); n = len(C); z = np.broadcast_to(np.asarray(size, float), (n, 3)) / 2; y = np.broadcast_to(np.asarray(yaw, float), (n,)); k = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]); P = k[None] * z[:, None]; c, q = np.cos(y)[:, None], np.sin(y)[:, None]; kind = kind or kind_of(tint, glow); i = np.argsort(-z, 1, kind="stable") if kind in ("wood", "lacquer", "bamboo", "planks") else np.broadcast_to(np.arange(3), (n, 3))
        s._add(np.stack([P[..., 0] * c - P[..., 1] * q, P[..., 0] * q + P[..., 1] * c, P[..., 2]], -1) + C[:, None], np.array([(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]), tint, glow, False, np.take_along_axis(P, np.broadcast_to(i[:, None], P.shape), 2), np.take_along_axis(z, i, 1), kind, own)
    def path(s, P, r, tint, m=6, glow=0., r1=None, kind=None): P = np.asarray(P, float); k = np.linspace(0, 1, len(P)); R = r + ((r if r1 is None else r1) - r) * k; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s.pole(P[:-1], P[1:], R[:-1], tint, R[1:], m, glow, kind, np.full(len(P) - 1, s.r.random()), l[:-1])
    def sheet(s, P, tint, glow=0., soft=True, kind=None, own=None, where=None):
        P = np.asarray(P, float); n, m = P.shape[:2]; x = np.cumsum(np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1)]); a = np.cumsum(np.c_[np.zeros(n), np.linalg.norm(np.diff(P, axis=1), axis=2)], 1); q = grid(n, m); q = q if where is None else q[np.asarray(where).ravel()]; s._add(P.reshape(1, -1, 3), q, tint, glow, soft, np.stack([np.broadcast_to(x[:, None], (n, m)), a - a.mean(1)[:, None], 0 * a], -1).reshape(1, -1, 3), (99., 9., 9.), kind or kind_of(tint, glow, True), None if own is None else np.asarray(own).reshape(1, -1))
    def tube(s, P, R, tint, m=10, ridge=0., knots=6., lobes=0., seed=0, glow=0., kind="bark"):
        """One unbroken limb along a path, its bark ridged lengthwise; lobes spreads the first of it into roots."""
        P = np.asarray(P, float); n = len(P); R = np.broadcast_to(np.asarray(R, float), (n,)); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; e = np.zeros((n, 3)); x = np.cross(d[0], (0, 1., 0) if abs(d[0][1]) < .9 else (1., 0, 0))
        for i in range(n): x = x - d[i] * (x @ d[i]); x = x / np.linalg.norm(x); e[i] = x
        u = np.cross(d, e); a = np.linspace(0, math.tau, m + 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; K = np.ones((n, m + 1))
        if ridge: q = fbm3(np.cos(a)[None] * knots, np.sin(a)[None] * knots, (l / (R[0] * 5 + 1e-6))[:, None], 4, seed); K += ridge * np.asarray(q)
        if lobes: g = np.exp(-l / (R[0] * 2.1)); K += lobes * g[:, None] * (.35 + .65 * np.abs(np.sin(a * 2.5 + seed)) ** 1.6)[None]
        s.sheet(P[:, None] + (e[:, None] * np.cos(a)[None, :, None] + u[:, None] * np.sin(a)[None, :, None]) * (R[:, None] * K)[..., None], tint, glow, True, kind)
    def turned(s, prof, at, tint, m=12, glow=0., sy=1., kind=None): p = np.array(prof, float); a = np.linspace(0, math.tau, m + 1); s.sheet(np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)) * sy, np.repeat(p[:, 1:], m + 1, 1)], -1) + np.asarray(at, float), tint, glow, True, kind or ("lantern" if glow > 2 else kind_of(tint, glow)))
    def stamp(s, V0, q, C, size, tint, yaw=0., pitch=0., roll=0., kind="glaze", soft=True, glow=0., own=None):
        """One small shape set down many times."""
        C = np.asarray(C, float).reshape(-1, 3); n = len(C); z = np.asarray(size, float); z = np.broadcast_to(z[:, None] if z.ndim == 1 and len(z) == n and n != 3 else z, (n, 3)); P = V0[None] * z[:, None]; y, p, r = (np.broadcast_to(np.asarray(x, float), (n,))[:, None] for x in (yaw, pitch, roll)); a, b = P[..., 1] * np.cos(r) - P[..., 2] * np.sin(r), P[..., 1] * np.sin(r) + P[..., 2] * np.cos(r); x, b = P[..., 0] * np.cos(p) + b * np.sin(p), b * np.cos(p) - P[..., 0] * np.sin(p); s._add(np.stack([x * np.cos(y) - a * np.sin(y), x * np.sin(y) + a * np.cos(y), b], -1) + C[:, None], q, tint, glow, soft, P, (99., 9., 9.), kind, own)
    def blob(s, C, size, tint, yaw=0., pitch=0., roll=0., kind="glaze", glow=0.): s.stamp(*BALL, C, size, tint, yaw, pitch, roll, kind, True, glow)
    def put(s, w, at, yaw=0., size=1., tilt=0., roll=0.):
        """Set a finished sub-model down here, once or many times."""
        at = np.asarray(at, float).reshape(-1, 3); n = len(at); V, F, C, G, O, SM, L, H, K = (np.concatenate(x) for x in (w.v, w.f, w.c, w.g, w.o, w.sm, w.l, w.h, w.k)); y, z, p, r = (np.broadcast_to(np.asarray(x, float), (n,)) for x in (yaw, size, tilt, roll))
        for i in range(n): cy, sy, cp, sp, cr, sr = math.cos(y[i]), math.sin(y[i]), math.cos(p[i]), math.sin(p[i]), math.cos(r[i]), math.sin(r[i]); R = np.array([(cy, -sy, 0), (sy, cy, 0), (0, 0, 1)]) @ np.array([(cp, 0, sp), (0, 1, 0), (-sp, 0, cp)]) @ np.array([(1, 0, 0), (0, cr, -sr), (0, sr, cr)]); s.v.append((V * z[i]) @ R.T + at[i]); s.f.append(F + s.n); s.n += len(V); s.c.append(C); s.g.append(G); s.o.append((O + s.r.random()) % 1. if n > 1 else O); s.sm.append(SM); s.l.append(L * z[i]); s.h.append(H * z[i]); s.k.append(K)
    def done(s, name, col=None, mat=None, at=None, yaw=0.):
        K = np.concatenate(s.k); used = np.unique(K); o = mesh(name, np.concatenate(s.v), np.concatenate(s.f), mat or SKINS[KINDS[used[0]]], False, None, {"tint": np.concatenate(s.c), "glow": np.concatenate(s.g), "own": np.concatenate(s.o), "loc": np.concatenate(s.l), "half": np.concatenate(s.h)}, col); o.data.polygons.foreach_set("use_smooth", np.concatenate(s.sm))
        if mat is None and len(used) > 1: [o.data.materials.append(SKINS[KINDS[i]]) for i in used[1:]]; o.data.polygons.foreach_set("material_index", np.searchsorted(used, K).astype("i4"))
        if at is not None: o.location = at; o.rotation_euler = (0, 0, yaw)
        return o
def fuse(name, obs, col=None):
    """Several objects made into one, keeping every material, so the whole can be copied or strewn about."""
    bm, mats = bmesh.new(), []
    for o in obs:
        d = o.data; k = np.empty(len(d.polygons), "i4"); d.polygons.foreach_get("material_index", k); d.polygons.foreach_set("material_index", k + len(mats)); mats += list(d.materials); o.matrix_basis and d.transform(o.matrix_basis); bm.from_mesh(d)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; [bpy.data.objects.remove(o) for o in obs]; o = bpy.data.objects.new(name, me); (col or S.collection).objects.link(o); return o
def sag(a, b, drop, n=24): u = np.linspace(0, 1, n)[:, None]; return np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u - UP * (4 * drop * u * (1 - u))
PINE_, OLD, BAMB, ROPE, IRON, RED = "#c08a52", "#5a4030", "#b79a4e", "#c9ad74", "#2c2a2c", "#b3271c"

# ---------------------------------------------------------------- lanterns
def lamp_(color, core, power):
    color, core = C_(color), C_(core)
    def make(t):
        q = now(t); f = node(t, "ShaderNodeLayerWeight", "Facing"); h = attr(t, "high", out="Fac"); p = attr(t, "paper", out="Fac"); k = attr(t, "light", "INSTANCER", "Fac"); r = rnd(t); fl = .88 + .12 * (q["time"] * 5.3 + r * 40.).sin() * (q["time"] * 3.1 + r * 90.).sin(); c = mix(t, (1. - f) ** 1.3 * (1. - (h - .42).abs() * 1.5).sat(), color, core); rib = .8 + .2 * smooth(t, .1, .35, ((h * 13.).fract() - .5).abs())
        return surface(t, mix(t, p, (.03, .022, .018), tuple(v * .35 for v in color)), .7, spec=.15, emit=c * (p * k * fl * rib * power))
    m = material("Lamp " + str(np.round(color, 2)), make); m.cycles.emission_sampling = "NONE"; return m
def lamps(name, kind="round", color="#ff7a22", core="#ffd58a", power=9.):
    """round: a paper lantern hung from its top. box: a standing or floating paper light. stone: a stone lantern."""
    col, mat = collection("lamps " + name), lamp_(color, core, power)
    for i, k in enumerate((1., .82, 1.12)):
        V, F, P, H, n = [], [], [], [], 0
        def ring(prof, m, paper, square=False):
            nonlocal n; p = np.array(prof, float); a = np.linspace(0, math.tau, m + 1) + (math.pi / 4 if square else 0); V.append(np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)), np.repeat(p[:, 1:], m + 1, 1)], -1).reshape(-1, 3)); F.append(grid(len(p), m + 1) + n); n += len(V[-1]); z = p[:, 1]; H.append(np.repeat((z - z.min()) / (np.ptp(z) + 1e-9), m + 1)); P.append(np.full(len(V[-1]), float(paper)))
        if kind == "round": b = np.linspace(-1.15, 1.15, 13); ring([(.2 * k * math.cos(x * .98) ** .6, -.42 + .3 * k * math.sin(x) / math.sin(1.15) * 1.15) for x in b], 12, 1); ring([(0, -.05), (.1, -.05), (.1, -.1)], 8, 0); ring([(.1, -.76), (.1, -.8), (0, -.8)], 8, 0); ring([(.008, 0), (.008, -.06)], 4, 0)
        elif kind == "box": w = .17 * k; ring([(w, .05), (w * 1.02, .2), (w * 1.05, .4 * k + .02)], 4, 1, True); ring([(0, 0), (.24, 0), (.24, .05), (0, .05)], 4, 0, True); ring([(w * 1.12, .4 * k + .02), (w * 1.12, .4 * k + .045), (w * .9, .4 * k + .045)], 4, 0, True)
        mesh(f"{name}{i}", np.concatenate(V), np.concatenate(F), mat, kind == "round", None, {"paper": np.concatenate(P), "high": np.concatenate(H)}, col)
    return col
def string_of(name, runs, col, gap=1.6, size=1., rope=.02, light_=1., seed=0, tint=ROPE):
    """Lanterns on ropes. runs: (from, to, drop) or a list of points."""
    w, at = Works(seed), []
    for q in runs: p = sag(*q, 40) if len(q) == 3 and np.ndim(q[2]) == 0 else np.asarray(q, float); w.path(p, rope, tint, 4); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(int(l[-1] / gap), 1); x = (np.arange(n) + .5) / n * l[-1]; at.append(np.column_stack([np.interp(x, l, p[:, i]) for i in range(3)]))
    at = np.concatenate(at); w.done(name + " rope"); r = np.random.default_rng(seed); return stand(name, at, col, size=size * r.uniform(.85, 1.15, len(at)), light_=light_ * r.uniform(.7, 1.2, len(at)), tilt=r.normal(0, .06, (len(at), 3)), seed=seed), at
bronze = lambda: surface

# ---------------------------------------------------------------- cloth, crests and pictures
def cloth(name, P, loose, mat, amp=.4, wave=1.2, speed=3.2, uv=None, seed=0):
    """A sheet that ripples: loose is 0 where it is tied and 1 at its free edge."""
    P = np.asarray(P, float); n, m = P.shape[:2]; N = normals(P); u, v = np.meshgrid(np.linspace(0, 1, m), np.linspace(1, 0, n)); o = mesh(name, P.reshape(-1, 3), grid(n, m), mat, True, np.stack([u, v], -1).reshape(-1, 2) if uv is None else uv, {"loose": np.broadcast_to(loose, (n, m)).ravel(), "side": N.reshape(-1, 3)}); g = Geo(name); T, l, p = g.T, g.at("loose"), g.pos; s_ = g.at("side", "FLOAT_VECTOR"); x = p.split(); ph = (x[0] + x[1]) * (.7 / wave) + x[2] * (.95 / wave) + seed * 1.7
    k = ((ph + T * speed).sin() * .6 + (ph * 2.1 + T * speed * 1.55 + 1.).sin() * .28 + (ph * .45 + T * speed * .4).sin() * .5) * l * amp; g.move(offset=s_ * k + tuple(float(a) * amp * .0 for a in WIND)); g.on(o); return o
def crest_(ground, mark, n=5, trim=None, glow=0., at=(.5, .62), size=.3, tall=2.6):
    """Dyed cloth carrying a round crest of n petals, with a band of trim at its head and foot."""
    ground, mark = C_(ground), C_(mark)
    def make(t):
        u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); x, y = (u - at[0]) * (1. / size), (v - at[1]) * (tall / size); r = (x * x + y * y) ** .5; th = y._m("ARCTAN2", x); pet = (th * (n / 2.)).sin().abs(); e = .025; d = lambda a: 1. - smooth(t, a if isinstance(a, float) else a, (a + e), r)
        m = (d(1.) - d(.88)).max(1. - smooth(t, 0., .05, r - (.28 + pet * .46))) * (1. - (1. - smooth(t, 0., .04, r - .16))) + (1. - smooth(t, 0., .03, r - .09)); w = noise(t, vec(t, u * 160., v * 160. * tall, 0.), 1., 2, .6); band = smooth(t, .955, .96, v).max(1. - smooth(t, .04, .045, v)); c = mix(t, m.sat().max(band * (1. if trim else 0.)), ground, mark if trim is None else C_(trim)); c = mix(t, m.sat(), c, mark) * (.8 + w * .35)
        return surface(t, c, .7, w, .15, .01, .25, .35, c * glow if glow else None)
    return make
def paper_(file, glow=.3, frame=None):
    im = bpy.data.images.load(os.path.join(HERE, "../../public/work", file), check_existing=True)
    def make(t): x = t.nodes.new("ShaderNodeTexImage"); x.image = im; x.extension = "EXTEND"; c = E(t, x.outputs[0], True); return surface(t, c * .8, .55, spec=.2, emit=c * glow)
    return make, im.size[0] / im.size[1]
def picture(name, file, at, yaw, w, lean=0., bow=.02, glow=.35, frame=OLD, rim=.06, hang=0., sway=0.):
    """One of the project's own pictures as a real object. yaw 0 faces the viewer who looks along +y. Its corners are kept for the site."""
    make, ratio = paper_(file, glow); h = w / ratio; u, v = np.meshgrid(np.linspace(-1, 1, 17), np.linspace(1, -1, 13)); c, s_ = math.cos(yaw), math.sin(yaw); X, Z = u * w / 2, v * h / 2; Y = -(1 - u * u) * bow * w - math.tan(lean) * Z; P = np.stack([X * c - Y * s_, X * s_ + Y * c, Z], -1) + np.asarray(at, float)
    corners[name] = [P[i, j].round(4).tolist() for i, j in ((0, 0), (0, -1), (-1, -1), (-1, 0))]; o = cloth(name, P, 1. - (v + 1) / 2, material(name, make), sway, w * .4) if sway else mesh(name, P.reshape(-1, 3), grid(13, 17), material(name, make), True, np.stack([(u + 1) / 2, (v + 1) / 2], -1).reshape(-1, 2))
    if frame: k = Works(); q = np.array(corners[name]); f = np.array((s_, -c, 0.)) * rim * -.6; e = [(0, 1), (1, 2), (2, 3), (3, 0)]; k.beam([q[a] + f for a, b in e], [q[b] + f for a, b in e], rim * 1.6, rim * 1.6, frame); hang and k.pole([q[0], q[1]], [q[0] + UP * hang, q[1] + UP * hang], rim * .18, ROPE, m=4); k.done(name + " frame")
    return o

# ---------------------------------------------------------------- people
def folk_(t):
    p = attr(t, "part", out="Fac"); q = now(t); is_ = lambda i: 1. - smooth(t, .4, .45, (p - float(i)).abs()); robe = inst(t, "tip"); belt = inst(t, "root"); c = robe * (.75 + .4 * noise(t, node(t, "ShaderNodeTexCoord", "Object", True), 5., 3, .6))
    for i, k in ((1, (.55, .33, .22)), (2, (.62, .46, .24)), (3, (.015, .013, .013)), (6, (.1, .062, .04))): c = mix(t, is_(i), c, k)
    c = mix(t, is_(4).max(is_(7)), c, belt); return surface(t, c, .85, spec=.12, emit=vec(t, is_(5) * 9., is_(5) * 4.2, is_(5) * 1.25) * attr(t, "light", "INSTANCER", "Fac"))
folk, porters, walkers, umbrellas = (collection(n) for n in ("folk", "porters", "walkers with lights", "umbrellas")); folk_mat = material("Folk", folk_)
def person(name, col, hat=0, hold=None, stoop=0., arms=.1):
    V, F, Q, n = [], [], [], 0
    def turned(prof, part, at=(0, 0, 0), m=9, sy=1.):
        nonlocal n; p = np.array(prof, float); a = np.linspace(0, math.tau, m + 1); v = np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)) * sy, np.repeat(p[:, 1:], m + 1, 1)], -1).reshape(-1, 3) + at; V.append(v); F.append(grid(len(p), m + 1) + n); Q.append(np.full(len(v), float(part))); n += len(v)
    def limb_(a, b, r0, r1, part, m=6):
        nonlocal n; a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); e = np.cross(d, (0, 0, 1.) if abs(d[2]) < .95 else (1., 0, 0)); e /= np.linalg.norm(e); u = np.cross(e, d); g = np.linspace(0, math.tau, m + 1); v = np.concatenate([p + (e * np.cos(g)[:, None] + u * np.sin(g)[:, None]) * r for p, r in ((a, r0), (b, r1), (b + d * .01, 0))]); V.append(v); F.append(grid(3, m + 1) + n); Q.append(np.full(len(v), float(part))); n += len(v)
    turned([(.2, .0), (.25, .06), (.23, .4), (.18, .78), (.165, .92)], 0, sy=.8); turned([(.172, .9), (.176, 1.02)], 4, sy=.8); turned([(.17, 1.02), (.2, 1.2), (.215, 1.34), (.15, 1.42), (.055, 1.46), (.05, 1.5)], 0, sy=.72); turned([(0, 1.47), (.07, 1.49), (.095, 1.57), (.098, 1.63), (.07, 1.7), (0, 1.73)], 1, m=8)
    if hat == 0: turned([(.105, 1.6), (.1, 1.68), (.07, 1.75), (0, 1.77)], 3, (0, .012, 0), 8); turned([(.03, 1.75), (.045, 1.79), (0, 1.82)], 3, (0, .03, 0), 6)
    elif hat == 1: turned([(.31, 1.6), (.17, 1.71), (.02, 1.82), (0, 1.82)], 2, m=12); turned([(.31, 1.6), (.1, 1.66), (0, 1.66)], 6, m=12)
    else: turned([(.105, 1.58), (.115, 1.68), (.06, 1.76), (0, 1.77)], 4, m=8)
    for s_ in (-1, 1):
        if hold and s_ == 1: limb_((.2, 0, 1.34), (.27, -.2, 1.12), .062, .055, 0); limb_((.27, -.2, 1.12), (.2, -.36, 1.2), .05, .035, 1)
        else: limb_((s_ * .2, 0, 1.34), (s_ * (.25 + arms), -.03, 1.03), .062, .075, 0); limb_((s_ * (.25 + arms), -.03, 1.03), (s_ * (.23 + arms), -.1, .86), .035, .03, 1)
    if hold == "light": limb_((.2, -.3, 1.15), (.2, -.62, 1.62), .012, .009, 6, 5); turned([(0, 1.16), (.06, 1.18), (.1, 1.3), (.06, 1.42), (0, 1.44)], 5, (.2, -.62, .1), 8); limb_((.2, -.62, 1.62), (.2, -.62, 1.5), .005, .005, 6, 4)
    if hold == "umbrella": limb_((.2, -.36, 1.05), (.12, -.1, 2.25), .013, .01, 6, 5); turned([(.68, 2.02), (.4, 2.17), (.04, 2.31), (0, 2.32)], 7, (.12, -.1, 0), 16); turned([(.68, 2.02), (.03, 2.2)], 2, (.12, -.1, 0), 16)
    if hold == "pole": limb_((-.75, -.02, 1.36), (.75, -.02, 1.4), .02, .02, 6, 5); [(limb_((x, -.02, 1.38), (x, -.02, .78), .006, .006, 6, 4), turned([(0, .42), (.2, .44), (.24, .62), (.22, .78), (.1, .84), (0, .85)], 2, (x, -.02, 0), 9)) for x in (-.72, .72)]
    v = np.concatenate(V); v[:, 1] -= np.maximum(v[:, 2] - .9, 0) * stoop; mesh(name, v, np.concatenate(F), folk_mat, True, None, {"part": np.concatenate(Q)}, col)
for i, (h, s_) in enumerate(((0, .05), (1, .08), (2, .1), (1, .3), (0, .0), (2, .2))): person(f"Person {i}", folk, h, None, s_, .02 + .04 * (i % 3)); person(f"Porter {i}", porters, 1 if i % 2 else 2, "pole", .12); person(f"Walker {i}", walkers, h, "light", s_); person(f"Umbrella {i}", umbrellas, 0, "umbrella", s_ * .5)
CLOTHES = np.array([C_(c) for c in ("#2a3550", "#5b2a2c", "#8a7a5c", "#33443a", "#6d5a7a", "#b7a27c", "#3b3638", "#7c3b22", "#4d6a78", "#d2c4a0")])
def people(name, at, col=None, yaw=None, seed=0, **k): at = np.asarray(at, float).reshape(-1, 3); r = np.random.default_rng(seed); n = len(at); return stand(name, at, col or folk, yaw, r.uniform(.9, 1.06, n), tip=CLOTHES[r.integers(0, len(CLOTHES), n)], root=CLOTHES[r.integers(0, len(CLOTHES), n)], seed=seed, **k)

# ================================================================ buildings
square = lambda h, n: [(np.linspace(-h, h, n), np.full(n, -h), 0), (np.full(n, h), np.linspace(-h, h, n), 1), (np.linspace(h, -h, n), np.full(n, h), 2), (np.full(n, -h), np.linspace(h, -h, n), 3)]      # south, east, north, west
OUT4 = np.array([(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)], float); RUN4 = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)], float)
def ring_beam(w, h, z, wide, tall, tint, past=0.): c = [np.array((-h - past, -h, z)), np.array((h + past, -h, z))]; w.beam([(-h - past, -h, z), (h, -h - past, z), (h + past, h, z), (-h, h + past, z)], [(h + past, -h, z), (h, h + past, z), (-h - past, h, z), (-h, -h - past, z)], wide, tall, tint)
def railing(w, h, z, tall, gap, tint, sides=(0, 1, 2, 3), cap=None):
    n = max(int(2 * h / gap), 2) + 1
    for x, y, s in square(h, n):
        if s in sides: A = np.column_stack([x, y, np.full(n, z)]); w.beam(A, A + UP * tall, tall * .13, tall * .13, tint); [w.beam(A[0] + UP * tall * k, A[-1] + UP * tall * k, tall * .09, tall * .09, tint) for k in (.32, .66, .95)]; cap and w.box(A + UP * tall * 1.04, (tall * .2, tall * .2, tall * .16), cap)
def brackets(w, h, z, step, tiers, n, tint, k=1.):
    """The stepped wooden arms that carry an eave out past its wall: the part of a pagoda that everyone remembers."""
    for x, y, s in square(h, n):
        o, r_ = OUT4[s], RUN4[s]; P = np.column_stack([x, y, np.full(n, z)])
        for j in range(tiers):
            e = step * (j + 1); zz = UP * (.95 * k * j); w.beam(P + zz - o * step * .4, P + zz + o * e, .42 * k, .5 * k, tint); T = P + zz + o * (e - .15 * k) + UP * .45 * k; a = .55 * step + .4 * k; w.beam(T - r_ * a, T + r_ * a, .36 * k, .42 * k, tint); w.box(np.concatenate([T + r_ * a * q + UP * .33 * k for q in (-.88, 0, .88)]), (.55 * k, .55 * k, .3 * k), tint)
    for j in range(tiers): ring_beam(w, h + step * (j + 1), z + .95 * k * j + .82 * k, .34 * k, .36 * k, tint, .6 * k)
def rafters(w, h, reach, z, drop, gap, tint, lift=0., wide=.2, part=1., tip=None, seed=0):
    n = int(2 * (h + reach) / gap); r = np.random.default_rng(seed)
    for x, y, s in square(h + reach, n):
        o, r_ = OUT4[s], RUN4[s]; E_ = np.column_stack([x, y, np.zeros(n)]); a = (E_ @ r_) / (h + reach); up_ = lift * np.abs(a) ** 3.2; inner = np.clip((E_ @ r_), -h, h)[:, None] * r_ + o * h * .96; keep = r.random(n) < part; A, B = inner + UP * z, E_ + UP * (z - drop + up_)[:, None]; w.beam(A[keep], B[keep], wide, wide * 1.3, tint); tip and w.beam((B + (B - A) * .002)[keep], (B + (B - A) * .012)[keep], wide * 1.05, wide * 1.35, tip)
def storey(b, w, h, z, tall, bay, built=1., dark="#4a2f22", pale=PINE_, glow=2.4, seed=0, wall=WHITE, deck=1.6, rail="#7a2a1e"):
    """One floor: columns, beams, plaster, lattice and lit paper. built runs from bare frame (0) to finished (1)."""
    r = np.random.default_rng(seed); t = dark if built >= 1 else pale; n = max(int(round(2 * h / bay)), 3) + 1; k = tall / 9.; g = 2 * h / (n - 1)
    w.box((0, 0, z + .3 * k), (2 * h + 2 * deck, 2 * h + 2 * deck, .6 * k), t); ring_beam(w, h + deck, z + .3 * k, .5 * k, .75 * k, t); railing(w, h + deck - .2 * k, z + .6 * k, 1.25 * max(k, .75), 1.9 * max(k, .8), rail if built >= 1 else pale)
    for x, y, s in square(h, n): A = np.column_stack([x, y, np.full(n, z + .6 * k)])[:-1]; w.pole(A, A + UP * (tall - .6 * k), .46 * k, t, .43 * k, 10)
    for q, a in ((.1, .4), (.36, .32), (.78, .4), (.97, .55)): ring_beam(w, h, z + tall * q, a * k, a * 1.15 * k, t, .5 * k)
    if built >= .5:
        for x, y, s in square(h, n):
            o, r_ = OUT4[s], RUN4[s]; C = np.column_stack([(x[1:] + x[:-1]) / 2, (y[1:] + y[:-1]) / 2, np.zeros(n - 1)]); yaw = (0, math.pi / 2, 0, math.pi / 2)[s]; m = len(C); z1, z2 = z + tall * .37, z + tall * .77; mid, H = (z1 + z2) / 2, z2 - z1; kind = np.array([(1 if (i + s) % 2 == (m // 2) % 2 else 0) for i in range(m)]); size = lambda hh: np.tile((g * .9, .12 * k, hh), (m, 1)); J = o * h
            w.box(C + UP * (z + tall * .87), size(tall * .16), wall, yaw); w.box(C + UP * (z + tall * .235), size(tall * .24), np.array(wall) * .9 if built >= 1 else C_(pale), yaw); lit = kind == 1; w.box((C + UP * mid)[~lit], size(H)[~lit], wall, yaw)
            if lit.any():
                D = (C + UP * mid)[lit]; q = len(D); on = np.where(r.random(q) < .82, r.uniform(.6, 1.25, q), .06) * glow; w.box(D, size(H)[lit], "#ffb35c", yaw, on)
                for v in np.linspace(-.4, .4, 7): w.beam(D + r_ * v * g + o * .1 * k - UP * H / 2, D + r_ * v * g + o * .1 * k + UP * H / 2, .1 * k, .1 * k, dark)
                for v in (-.3, 0, .3): w.beam(D - r_ * g * .45 + o * .1 * k + UP * H * v, D + r_ * g * .45 + o * .1 * k + UP * H * v, .1 * k, .1 * k, dark)
    elif built > 0:
        for x, y, s in square(h, n): A = np.column_stack([x, y, np.full(n, z)]); w.beam(A[:-1:2] + UP * tall * .1, A[1::2][: len(A[:-1:2])] + UP * tall * .78, .3 * k, .34 * k, pale)
    return n
def pagoda(name, w0=46., w1=26., floors=9, built=6, tall0=9.6, tall1=6.6, over=6.4, seed=0, spire=1., glow=2.4, tile=TILE, dark="#4a2f22", base=5., wall=WHITE, rail="#7a2a1e", bay=4.6):
    """A tower of the kind that never stood this high: the lower floors finished and lit, the upper ones still raw timber.
    Returns the object and a record of every floor for hanging scaffold, lanterns and people on."""
    b, w = Build(), Works(seed); z = base; log = []
    if base: b.sweep([(w0 * .5 + 7, -w0 * .5 - 7), (w0 * .5 + 7, w0 * .5 + 7), (-w0 * .5 - 7, w0 * .5 + 7), (-w0 * .5 - 7, -w0 * .5 - 7)], [(3.2, -14, STONE, 2), (1.3, base * .35, STONE, 2), (0, base - .5, STONE, 2)]); w.box((0, 0, base - .3), (w0 + 14.6, w0 + 14.6, .7), "#8a8378"); railing(w, w0 / 2 + 6.4, base, 1.5, 3., rail)
    for i in range(floors):
        u = i / (floors - 1); h = (w0 + (w1 - w0) * u ** .92) / 2; tall = tall0 + (tall1 - tall0) * u; k = tall / 9.; f = 1. if i < built else (.6 if i == built else (.3 if i < floors - 1 else 0.)); t = dark if f >= 1 else PINE_; storey(b, w, h, z, tall, bay * (1 - .2 * u), f, dark, PINE_, glow, seed + i, wall, 1.9 * k, rail); zt = z + tall
        n = max(int(2 * h / (2.35 * k)), 4); brackets(w, h, zt, 1.35 * k, 3, n, t, k) if f > .2 else None; o_ = over * (.8 + .2 * k); ze = zt + 2.75 * k; rise = 3.5 * k + .9; hn = ((w0 + (w1 - w0) * min((i + 1) / (floors - 1), 1.1) ** .92) / 2 + 1.9 * k)
        if f >= .6: rafters(w, h + 3.6 * k, o_ - 3.0 * k, ze + .45 * k, .75 * k, .62 * k, t, 1.5 * k, .2 * k, 1. if f >= 1 else .75, "#d9c79a" if f >= 1 else None, seed + i)
        if f >= 1: b.roof((0, 0, ze), 2 * h + 1.5, 2 * h + 1.5, rise, o_, hn * .82, tile, .965, 1.55 * k, .42 * k, 1)
        log.append(dict(z=z, top=zt, half=h, eave=h + o_, ze=ze, tall=tall, built=f)); z = ze + rise * .93
    top = log[-1]["top"]
    if built >= floors: H = log[-1]["half"]; z = b.roof((0, 0, log[-1]["ze"]), 2 * H + 1.5, 2 * H + 1.5, H * .95, over, .5, tile, .98, 1.6, .5, 1); w.box((0, 0, z - .3), (4, 4, 1.8), "#7d5a24"); s = spire; w.pole((0, 0, z), (0, 0, z + 27 * s), .55, "#a3772c", .2, 10); [w.turned([(r_ * .62, 0), (r_, .18), (r_, .5), (r_ * .62, .68)], (0, 0, z + 3.6 * s + 1.9 * s * j), "#c4913a", 20, .12) for j, r_ in enumerate(np.linspace(2.5, 1.35, 9))]; w.turned([(0, 0), (.7, .5), (.8, 1.1), (0, 2.3)], (0, 0, z + 25.4 * s), "#e0ac46", 14, .25)
    else: w.pole((0, 0, base), (0, 0, top + 16), 1.5, PINE_, 1.1, 14)
    return fuse(name, [b.done(name + " tiles", None), w.done(name + " timber")]), log
def scaffold(w, half, z0, z1, gap=3.4, lift=4.2, deep=2.4, sides=(0, 1, 2, 3), seed=0, tint=BAMB, plank="#a5814f", cover=1.):
    """Bamboo lashed into bays round a square tower. half is a number, or a rule giving half the width at any height. Returns places to stand."""
    r = np.random.default_rng(seed); hw = half if callable(half) else (lambda z: half); lv = np.arange(z0, z1 + .1, lift); spots = []
    for s in sides:
        o, r_ = OUT4[s], RUN4[s]
        for lay in (0., deep):
            for a, c in zip(lv[:-1], lv[1:]):
                ha, hc = hw(a) + lay, hw(c) + lay; n = max(int(2 * ha / gap), 2) + 1; u = np.linspace(-1, 1, n) + r.normal(0, .006, n); w.pole(o * ha + r_ * (u * ha)[:, None] + UP * a, o * hc + r_ * (u * hc)[:, None] + UP * (c + r.uniform(.2, 1.4, n))[:, None], .085, tint, .07, 5)
                for q in (0., .5): zz = a + lift * q; hh = hw(zz) + lay; w.pole(o * hh - r_ * (hh + .9) + UP * zz, o * hh + r_ * (hh + .9) + UP * (zz + r.uniform(-.1, .1)), .07, tint, .06, 5)
                if lay: j = np.arange(0, n - 1, 3); w.pole(o * ha + r_ * (u[j] * ha)[:, None] + UP * a, o * hc + r_ * (u[np.minimum(j + 2, n - 1)] * hc)[:, None] + UP * c, .06, tint, .05, 5)
        for c in lv[1:]:
            h = hw(c); k = max(int(2 * h / 2.6), 1); x = (np.arange(k) + .5) / k * 2 * h - h; x = x[r.random(k) < cover]
            for y in (.45, 1.2, 1.95): w.beam(o * (h + y * deep / 2.4) + r_ * (x - 1.3)[:, None] + UP * (c + .1), o * (h + y * deep / 2.4) + r_ * (x + 1.32)[:, None] + UP * (c + .1 + r.uniform(-.03, .03, len(x)))[:, None], .66, .07, plank)
            spots.append(o * (h + deep * .5) + r_ * (x + r.uniform(-1, 1, len(x)))[:, None] + UP * (c + .14))
    return np.concatenate(spots)
def crane(name, mast=15., reach=17., pitch=48., wheel=3.6, line=14., load="beams", tint=PINE_, seed=0):
    """A treadwheel crane: two people walk inside the wheel and a roof goes up. It points along +x."""
    w = Works(seed); a = math.radians(pitch); foot, tip = np.array((0, 0, mast * .42)), np.array((reach * math.cos(a), 0, mast * .42 + reach * math.sin(a))); top = np.array((-1.2, 0, mast)); w.beam([(-6, -2.6, .3), (-6, 2.6, .3), (-6, -2.6, .3), (3.4, -2.6, .3)], [(4, -2.6, .3), (4, 2.6, .3), (-6, 2.6, .3), (3.4, 2.6, .3)], .6, .6, tint)
    for s_ in (-1, 1): w.pole([(-4.8, 2.4 * s_, .5), (2.6, 2.4 * s_, .5), (-1., 2.5 * s_, .5)], [top, top, top - UP * .4], .28, tint, .2, 8); w.pole((-3.4, 2.1 * s_, mast * .4), (1.2, 2.1 * s_, mast * .4), .18, tint); w.pole(foot + (0, 1.1 * s_, 0), tip, .3, tint, .17, 8)
    k = np.linspace(.15, .9, 7)[:, None]; w.pole(foot + (tip - foot) * k + (0, 1, 0) * (1.1 * (1 - k)), foot + (tip - foot) * k - (0, 1, 0) * (1.1 * (1 - k)), .1, tint); w.pole([top, top, (-6, 0, .5)], [tip, foot + (tip - foot) * .55, top], .06, ROPE, m=5); c = np.array((-2.6, 0, wheel + .7)); g = np.linspace(0, math.tau, 25)
    for s_ in (-1, 1): R = c + np.column_stack([np.cos(g), 0 * g, np.sin(g)]) * wheel + (0, .9 * s_, 0); w.path(R, .17, tint, 6); w.pole(R[:12:3], R[12:24:3], .1, tint)
    P = c + np.column_stack([np.cos(g), 0 * g, np.sin(g)]) * wheel * .97; w.beam(P - (0, .9, 0), P + (0, .9, 0), .55, .08, "#a5814f"); w.pole(c - (0, 1.7, 0), c + (0, 1.7, 0), .3, tint); end = tip - UP * line; w.pole([tip, c + UP * .3], [end + UP * 2.6, foot + (tip - foot) * .9], .055, ROPE, m=5)
    if load == "beams": r = w.r; q = r.uniform(-.7, .7, (9, 2)); w.beam(np.column_stack([np.full(9, end[0]) + q[:, 0] * .5, np.full(9, -5.), end[2] + q[:, 1]]), np.column_stack([np.full(9, end[0]) + q[:, 0] * .5, np.full(9, 5.), end[2] + q[:, 1]]), .42, .42, tint); w.pole([end + UP * 2.6] * 2, [end + (0, -3, .8), end + (0, 3, .8)], .05, ROPE, m=5)
    if load == "ring": R = end + np.column_stack([np.cos(g), np.sin(g), 0 * g]) * 2.2; w.path(R, .34, "#c4913a", 10, .15); w.pole(np.repeat([end + UP * 2.6], 4, 0), R[:24:6], .05, ROPE, m=5)
    return w.done(name), end
def stonebase_far(b, w, d, z0, z1, flare=.32, tone=STONE):
    H = z1 - z0; b.sweep([(w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2)], [(H * flare * (1 - v) ** 1.9, z0 + H * v, tone, 2) for v in np.linspace(0, 1, 9)])
def gable(b, w, at, yaw, wide, high, deep, tile=TILE, trim="#c4913a"):
    """A pointed dormer on a castle roof, with a gilded board along its edge."""
    c, s_ = math.cos(yaw), math.sin(yaw); R = lambda P: np.stack([P[..., 0] * c - P[..., 1] * s_, P[..., 0] * s_ + P[..., 1] * c, P[..., 2]], -1) + np.asarray(at, float); u = np.linspace(0, 1, 9)
    for e in (-1, 1):
        x, z = e * (1 - u) * wide / 2, high * (u ** 1.25); P = np.stack([np.stack([x, np.full(9, y), z], -1) for y in (-.7, deep * .33, deep * .66, deep)], 1); P = P if e > 0 else P[:, ::-1]; uv = np.stack([np.broadcast_to(np.linspace(0, deep, 4)[None], (9, 4)), np.broadcast_to((u * math.hypot(wide / 2, high))[:, None], (9, 4))], -1); b.sheet(R(P), uv, tile, 1); q = R(np.column_stack([x, np.full(9, -.75), z + .06])); w.beam(q[:-1], q[1:], .16, .5, trim, .05)
    k = np.linspace(-1, 1, 13); F_ = np.stack([np.stack([k * wide * .46, np.zeros(13), np.zeros(13)], -1), np.stack([k * wide * .46, np.zeros(13), high * (1 - np.abs(k)) ** 1.25 * .94], -1)]); b.sheet(R(F_), np.zeros((2, 13, 2)), WHITE, 0); w.box(R(np.array([[0, -.1, high * .42]])), (wide * .13, .3, high * .2), "#241a16", yaw)
def keep(name, w=30., d=25., floors=5, base=14., tall=6.4, shrink=.84, wall=WHITE, tile=TILE, trim="#c4913a", accent="#8d1f1a", glow=1.6, seed=0, lower=(.06, .05, .05)):
    """A castle tower on a sloping stone foot: plaster above, black boards below, pointed gables and gold on the ridge."""
    b, k = Build(), Works(seed); r = np.random.default_rng(seed); stonebase(b, w, d, -26., base); z = base; W, D = w - 1., d - 1.
    for i in range(floors):
        h = tall * (.95 ** i); b.box((0, 0, z + h * .29), (W + .16, D + .16, h * .58), lower, 3); b.box((0, 0, z + h * .62), (W, D, h * .86), wall, 0); s = [(W, D, 0, -1), (D, W, 1, 0), (W, D, 0, 1), (D, W, -1, 0)]
        for (L, M, ox, oy) in s:
            n = max(int(L / 3.4), 2); x = (np.arange(n) + .5) / n * L - L / 2; o = np.array((ox, oy, 0.)); r_ = np.array((-oy, ox, 0.)); C = o * (M / 2 + .05) + r_ * x[:, None] + UP * (z + h * .74); y = math.atan2(r_[1], r_[0]); on = np.where(r.random(n) < .45, glow, 0.); k.box(C, (1.25, .1, h * .27), np.where(on[:, None] > 0, C_("#ffb45e"), (.02, .017, .015)), y, on); [k.beam(C + r_ * q + o * .08 - UP * h * .14, C + r_ * q + o * .08 + UP * h * .14, .12, .12, wall) for q in (-.38, 0, .38)]
        last = i == floors - 1; W2, D2 = W * shrink, D * shrink
        if not last:
            b.roof((0, 0, z + h), W, D, 2.5, 2.2, W2 / 2 * .84, tile, .96, .75, .34, 1); rafters(k, 0, 0, 0, 0, 9, trim) if False else None
            if i % 2 == 0: [gable(b, k, (0, e * -(D / 2 + 1.1), z + h + .35), 0 if e > 0 else math.pi, W * .44, W * .2, 3.6, tile, trim) for e in (1, -1)]
            else: [gable(b, k, (e * (W / 2 + 1.1), 0, z + h + .35), e * math.pi / 2, D * .46, D * .21, 3.6, tile, trim) for e in (1, -1)]
            z += h + 1.95
        else:
            zr = b.roof((0, 0, z + h), W, D, D * .46, 2.3, W * .33, tile, .5, .9, .4, 1); railing(k, 0, 0, 0, 1, accent) if False else None; k.box((0, 0, z + h * .1), (W + 2.4, D + 2.4, .3), accent)
            for e in (-1, 1): u = np.linspace(0, 1, 9); k.path(np.column_stack([e * (W * .33 - .2 - 1.1 * np.sin(u * 2.2)), 0 * u, zr + 2.7 * u ** .9]), .5, trim, 8, .2, .1)
        W, D = W2, D2
    return fuse(name, [b.done(name + " walls", None), k.done(name + " fittings")]), zr

# ================================================================ smaller works
def kura(name, w=16., d=11., h=9., glow=9., tile=TILE, seed=0):
    """A fireproof storehouse: thick white walls, a dark lattice skirt, a heavy roof, and one door standing open on a lit room. The door faces -y."""
    b, k = Build(), Works(seed); b.box((0, 0, .5), (w + 1.6, d + 1.6, 1.), STONE, 2); b.box((0, 0, 1 + h / 2), (w, d, h), WHITE, 0); b.box((0, 0, 1 + h * .19), (w + .2, d + .2, h * .38), (.07, .075, .085), 1)
    for (L, o, r_) in ((w, (0, -1), (1, 0)), (d, (1, 0), (0, 1)), (w, (0, 1), (-1, 0)), (d, (-1, 0), (0, -1))):
        o, r_ = np.array((*o, 0.)), np.array((*r_, 0.)); f = (d if L == w else w) / 2 + .13; n = int(L / .95); x = np.linspace(-L / 2, L / 2, n + 1)
        for e in (-1, 1): a = np.clip(x, -L / 2, L / 2); c = np.clip(x + e * h * .36, -L / 2, L / 2); t_ = np.abs(c - a) / (h * .36); m = t_ > .02; k.beam((o * f + r_ * a[:, None] + UP * 1.02)[m], (o * f + r_ * c[:, None] + UP * (1.02 + h * .36 * t_)[:, None])[m], .1, .12, "#cfc8b8")
    b.box((0, 0, h + 1.), (w + .7, d + .7, .5), WHITE, 0); z = b.roof((0, 0, h + 1.3), w, d, d * .42, 1.5, w * .5 + 1.3, tile, 0., .25, .45, 1)
    y = -d / 2; k.box((0, y - .06, 1 + h * .33), (w * .24, .3, h * .6), "#ffb65a", 0, glow); [k.box((e * w * .19, y - .75, 1 + h * .33), (.42, 1.5, h * .64), "#ece6d6") for e in (-1, 1)]; k.box((0, y - .3, 1 + h * .66), (w * .3, .9, .4), "#e3dccb"); [k.beam((x, y - .24, 1 + h * .04), (x, y - .24, 1 + h * .62), .09, .09, "#5a3418") for x in np.linspace(-w * .11, w * .11, 7)]
    for e in (-1, 1): k.box((e * (w * .5 + .1), 0, 1 + h * .72), (.3, 1.5, 1.7), "#ffb65a", 0, glow * .5)
    return fuse(name, [b.done(name + " a", None), k.done(name + " b")])
def arch(name, L=40., wide=5., rise=5., tint=RED, bays=5, cap="#1d1a1c", sag_=.0, seed=0, tall=1.15, foot=6.):
    """An arched timber bridge along x, on trestles. Returns the object and the height of its deck at any x."""
    k = Works(seed); z = lambda x: rise * (1 - (2 * np.asarray(x) / L) ** 2); n = int(L / .42); x = np.linspace(-L / 2, L / 2, n); m = np.column_stack([x, 0 * x, z(x)]); k.beam(m - (0, wide / 2, 0), m + (0, wide / 2, 0), .36, .1, "#8a6a45"); X = np.linspace(-L / 2, L / 2, 40)
    for e in (-1, 1):
        q = np.column_stack([X, np.full(40, e * wide / 2), z(X)]); k.beam(q[:-1] - UP * .34, q[1:] - UP * .34, .34, .62, tint); [k.beam(q[:-1] + UP * tall * a, q[1:] + UP * tall * a, .13, .16, tint) for a in (.5, .96)]; p = np.linspace(-L / 2, L / 2, bays * 4 + 1); B = np.column_stack([p, np.full(len(p), e * wide / 2), z(p)]); k.pole(B - UP * .3, B + UP * tall * 1.05, .1, tint, m=8); M = B[::4]; k.pole(M - UP * .5, M + UP * tall * 1.35, .19, tint, m=10); [k.turned([(.2, 0), (.24, .1), (.13, .2), (.23, .36), (.17, .54), (0, .74)], c + UP * tall * 1.33, cap, 10) for c in M]
    for a in np.linspace(-L / 2, L / 2, bays + 1)[1:-1]:
        [k.pole((a, e * wide * .62, -foot), (a, e * wide * .42, z(a) - .5), .3, tint, .25, 10) for e in (-1, 1)]; [k.beam((a, -wide * .6, q), (a, wide * .6, q), .3, .42, tint) for q in (float(z(a)) - .85, float(z(a)) * .35 - foot * .25)]
    return k.done(name), z
def hanging(name, a, b, drop, wide=2.4, seed=0, lights=None):
    """A rope bridge slung between two cliffs. Returns the middle line of its deck."""
    k = Works(seed); L = np.linalg.norm(np.subtract(b, a)); n = int(L / .5); P = sag(a, b, drop, n); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; s_ = np.cross(d, UP); s_ /= np.linalg.norm(s_, axis=1)[:, None]; keep = k.r.random(n) > .03; k.beam((P - s_ * wide / 2)[keep], (P + s_ * wide / 2)[keep], .4, .08, "#8a6a45")
    for e in (-1, 1): Q = P + s_ * e * wide / 2; H = sag(np.add(a, UP * 1.6), np.add(b, UP * 1.6), drop * .93, n) + s_ * e * wide * .56; k.path(Q[::3], .07, ROPE, 5); k.path(H[::3], .06, ROPE, 5); k.pole(Q[::4], H[::4], .025, ROPE, m=4); [k.pole(c - UP * 2, c + UP * 3.4, .22, OLD, .18, 8) for c in (Q[0], Q[-1])]
    k.done(name); return P
def torii(name, w=14., h=13., tint="#c5301c", foot="#191517", stone=True, seed=0):
    """A great gate, square to the y axis: leaning pillars, a tie beam, and a lintel that lifts at its ends."""
    k = Works(seed); k.even = True; r = w * .042; [(k.pole((e * w * .54, 0, -3), (e * w * .5, 0, h * .92), r * 1.08, tint, r * .9, 24), k.pole((e * w * .5405, 0, -3), (e * w * .537, 0, h * .09), r * 1.25, foot, r * 1.2, 24)) for e in (-1, 1)]; k.beam((-w * .63, 0, h * .73), (w * .63, 0, h * .73), r * .95, r * 2., tint); k.beam((0, 0, h * .73), (0, 0, h * .95), r * 1.5, r * .8, tint); [k.box((e * w * .505 + q * r * 1.35, 0, h * .73 + r * 1.3), (r * .5, r * 1.3, r * .5), foot) for e in (-1, 1) for q in (-1, 1)]
    u = np.linspace(-1, 1, 33); lift = h * .05 * np.abs(u) ** 2.6
    for z, half, a, t_, c in ((h * .925, .66, 1.35, 1.35, tint), (h * .985, .72, 1.75, 1.3, tint), (h * 1.035, .745, 2.15, .5, foot)): P = np.column_stack([u * w * half, 0 * u, z + lift]); k.beam(P[:-1] - (u[1] - u[0], 0, 0), P[1:] + (.02, 0, 0), a * r, t_ * r * 1.3, c)
    k.box((0, -r * .7, h * .84), (r * 1.7, r * .2, r * 2.3), foot); k.box((0, -r * .82, h * .84), (r * 1.35, r * .1, r * 1.95), "#b98a35"); return k.done(name)
def toro(k, at, s=1., glow=7., tint="#8d897f"):
    """A stone lantern, added to a heap of works."""
    at = np.asarray(at, float); T = lambda p, c=tint, g=0., m=6: k.turned([(r * s, z * s) for r, z in p], at, c, m, g); T([(0, 0), (.62, 0), (.62, .16), (.46, .22), (.4, .34), (0, .34)]); T([(.2, .3), (.17, .7), (.21, .76), (.17, .82), (.19, 1.3)], m=12); T([(0, 1.3), (.24, 1.3), (.46, 1.46), (.46, 1.56), (0, 1.56)]); T([(.26, 1.56), (.27, 2.)], "#ffa850", glow); a = np.arange(6) / 6 * math.tau; q = np.column_stack([np.cos(a), np.sin(a), 0 * a]) * .3 * s; k.beam(at + q + UP * 1.55 * s, at + q + UP * 2.02 * s, .09 * s, .09 * s, tint); T([(0, 2.), (.3, 2.), (.68, 2.1), (.66, 2.17), (.34, 2.36), (.13, 2.5), (0, 2.5)]); T([(0, 2.48), (.1, 2.5), (.15, 2.62), (.08, 2.78), (0, 2.86)], m=10)
def stairs(k, P, wide, tint="#8b857a", rise=.17, seed=0):
    """Stone steps laid along a path that climbs."""
    P = np.asarray(P, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]; n = max(int(max(np.abs(np.diff(P[:, 2])).sum() / rise, l[-1] / 1.1)), 2); x = np.linspace(0, l[-1], n); Q = np.column_stack([np.interp(x, l, P[:, i]) for i in range(3)]); d = np.gradient(Q[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; s_ = np.column_stack([d[:, 1], -d[:, 0], 0 * x]); g = l[-1] / n * 1.18; k.beam(Q - s_ * wide / 2 - UP * .16, Q + s_ * wide / 2 - UP * .16, g, .36, tint); return Q
def palisade(k, P, h=4., gap=.42, tint=OLD, seed=0): P = np.asarray(P, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; x = np.arange(0, l[-1], gap); Q = np.column_stack([np.interp(x, l, P[:, i]) for i in range(3)]); t = h * k.r.uniform(.92, 1.08, len(Q)); k.pole(Q - UP, Q + UP * t[:, None], .19, tint, .18, 7); k.pole(Q + UP * t[:, None], Q + UP * (t + .5)[:, None], .18, PINE_, .01, 7); [k.path(P + UP * h * a, .09, ROPE, 5) for a in (.35, .8)]
def stall(name, w=4.2, d=2.6, h=2.7, cloth_="#8e2b20", cloth2="#e8dcc0", glow=2.5, seed=0):
    """A market stall with a striped awning, goods on its counter and a lamp inside. It faces -y."""
    k = Works(seed); r = k.r; [k.pole((x * w / 2, y * d / 2, 0), (x * w / 2, y * d / 2, h - (.0 if y > 0 else .5)), .06, OLD, m=6) for x in (-1, 1) for y in (-1, 1)]; k.box((0, -d * .28, .85), (w, d * .5, .09), PINE_); k.box((0, -d * .5, .45), (w, .06, .8), OLD); k.box((0, d * .48, 1.3), (w, .06, 2.4), "#4c3524"); n = 8; e = np.linspace(-w * .56, w * .56, n + 1)
    for i in range(n): c = cloth_ if i % 2 else cloth2; k.sheet([[(e[i], d * .62, h + .1), (e[i + 1], d * .62, h + .1)], [(e[i], -d * .2, h - .22), (e[i + 1], -d * .2, h - .22)], [(e[i], -d * .92, h - .66), (e[i + 1], -d * .92, h - .66)], [(e[i], -d * .93, h - .95), (e[i + 1], -d * .93, h - .95)]], c, .06)
    m = 26; k.box(np.column_stack([r.uniform(-w * .46, w * .46, m), r.uniform(-d * .48, -d * .1, m), np.full(m, 1.)]), np.column_stack([r.uniform(.12, .34, m), r.uniform(.12, .3, m), r.uniform(.1, .3, m)]), np.array([C_(c) for c in ("#b5652a", "#c9a24a", "#7c2f22", "#5c6b3a", "#d8c9a6", "#8a4d6a")])[r.integers(0, 6, m)], r.uniform(0, 1, m)); k.box((0, d * .42, 1.7), (w * .8, .04, .7), "#ffb866", 0, glow); return k.done(name)
def sign(k, at, arms, h=3.4, yaw=0., tint=OLD):
    """A carved post with pointing boards. arms: (height share, turn, length)."""
    at = np.asarray(at, float); k.beam(at - UP, at + UP * h, .26, .26, tint); k.turned([(.24, 0), (.02, .3)], at + UP * h, tint, 5)
    for q, a, L in arms: a += yaw; d = np.array((math.cos(a), math.sin(a), 0.)); c = at + UP * h * q; k.beam(c - d * .3, c + d * L, .09, .42, PINE_); k.beam(c + d * L, c + d * (L + .34), .085, .22, PINE_); k.beam(c + d * .3 + np.cross(d, UP) * .05, c + d * (L - .25) + np.cross(d, UP) * .05, .02, .07, "#1c1410")

# ---------------------------------------------------------------- boats
def hull(k, L, wide, deep, tint, sheer=.9, flat=.55, stern=.6, inside="#7a5736"):
    """Planked hull along +x, waterline at z = 0."""
    u = np.linspace(-1, 1, 25); half = wide / 2 * np.where(u > 0, 1 - np.abs(u) ** 2.4, 1 - (1 - stern) * np.abs(u) ** 2.2); top = deep * (.55 + sheer * np.abs(u) ** 2.4 * np.where(u > 0, 1.25, .8)); bot = -deep * .45 * (1 - np.abs(u) ** 3); v = np.array([0, .12, .55, 1.]); prof = np.array([0, flat, .86, 1.])
    for e in (-1, 1): P = np.stack([np.stack([u * L / 2 + .06 * L * np.sign(u) * np.abs(u) ** 4 * q, e * half * p, bot + (top - bot) * q], -1) for q, p in zip(v, prof)], 1); k.sheet(P if e < 0 else P[:, ::-1], tint); I = P * (1, .9, 1) + (0, 0, .02); k.sheet(I[:, 1:][:, ::-1] if e < 0 else I[:, 1:], inside); q = P[:, -1]; k.beam(q[:-1], q[1:], .16, .2, "#3a271a")
    k.sheet(np.stack([np.column_stack([u * L / 2 * .97, -half * .8, bot * .2]), np.column_stack([u * L / 2 * .97, half * .8, bot * .2])], 1), inside); k.box((-L / 2 * 1.0, 0, deep * .75), (.2, wide * stern * .9, deep * .9), tint); return lambda x: float(np.interp(x / (L / 2), u, top))
def sampan(name, seed=0, lamp=True): k = Works(seed); hull(k, 7.4, 1.7, .75, "#5d4029"); [k.beam((x, -.7, .32), (x, .7, .32), .3, .07, PINE_) for x in (-2.2, 0., 1.9)]; k.pole((-3.2, .2, .3), (-5.6, .9, -.6), .05, PINE_); lamp and (k.pole((3.1, 0, .6), (3.4, 0, 2.3), .035, OLD), k.turned([(.05, 0), (.15, .1), (.17, .25), (.13, .4), (.04, .46)], (3.42, 0, 1.75), "#ff9a3c", 10, 9.)); return k.done(name)
def yakata(name, L=17., seed=0, tile=(.09, .06, .045), glow=3.4, lights="#ff7d2a"):
    """A pleasure boat: a long lit room under a low roof, a row of red lanterns down each side."""
    k = Works(seed); top = hull(k, L, L * .24, 1.5, "#4b2f20"); w, h = L * .19, 1.95; a, b = -L * .3, L * .27; z = 1.; k.box(((a + b) / 2, 0, z), (b - a + 1.4, w + .5, .12), PINE_); n = 9; x = np.linspace(a, b, n)
    for e in (-1, 1): k.pole(np.column_stack([x, np.full(n, e * w / 2), np.full(n, z)]), np.column_stack([x, np.full(n, e * w / 2), np.full(n, z + h)]), .06, "#7a2a1e"); c = (x[1:] + x[:-1]) / 2; k.box(np.column_stack([c, np.full(n - 1, e * w / 2), np.full(n - 1, z + h * .52)]), (x[1] - x[0] - .12, .05, h * .78), "#ffb862", 0, glow * k.r.uniform(.5, 1.2, n - 1)); [k.beam((a, e * (w / 2 + .05), z + h * q), (b, e * (w / 2 + .05), z + h * q), .05, .05, "#3a271a") for q in (.14, .4, .66, .92)]; m = 13; g = np.linspace(a - .4, b + .4, m); [k.turned([(.04, 0), (.17, .1), (.2, .24), (.17, .38), (.04, .48)], (q, e * (w / 2 + .62), z + h - .42), lights, 9, 7.) for q in g]
    u = np.linspace(-1, 1, 13); R = np.stack([np.stack([np.full(13, q), u * (w / 2 + .85), z + h + .1 + .85 * (1 - np.abs(u) ** 1.7)], -1) for q in np.linspace(a - .9, b + .9, 12)]); k.sheet(R, tile); k.sheet(R[::-1] - UP * .1, "#2a1a12"); k.pole((-L * .42, .6, 1.4), (-L * .62, 1.4, -.8), .06, PINE_); k.turned([(.05, 0), (.26, .15), (.31, .4), (.24, .66), (.05, .75)], (L * .43, 0, 2.3), "#ffa04a", 12, 9.); k.pole((L * .43, 0, 1.2), (L * .43, 0, 3.1), .05, OLD); return k.done(name)
def junk(name, L=30., sails=((.12, 1.), (-.26, .74)), tint="#b4452a", seed=0, glow=.12, trim="#e8c27a"):
    """A trading junk with battened sails, lit from its own lanterns. Returns the object and each sail's corners before placing."""
    k = Works(seed); hull(k, L, L * .27, L * .12, "#54341f", 1.15); k.box((-L * .33, 0, L * .13), (L * .24, L * .19, L * .075), "#6b4327"); k.box([(-L * .33 + q, e * L * .097, L * .135) for q in (-L * .07, 0, L * .07) for e in (-1, 1)], (L * .035, .08, L * .035), "#ffb55c", 0, 4.); k.sheet([[(-L * .47, y, L * .172 + .5 * (1 - (2 * y / (L * .24)) ** 2)), (-L * .19, y, L * .172 + .5 * (1 - (2 * y / (L * .24)) ** 2))] for y in np.linspace(-L * .12, L * .12, 9)][::-1], "#3a2419"); corners_ = []
    for x, s_ in sails:
        H = L * .92 * s_; k.pole((x * L, 0, 0), (x * L, 0, H + L * .1), .22 * L / 30, OLD, .1 * L / 30, 10); n, m = 9, 12; v = np.linspace(0, 1, n); lead, trail = -.13 * L * s_, .36 * L * s_; rows = []
        for q in v: f = lead * (1 - .1 * q), trail * (1 - .34 * q ** 2.2); g = np.linspace(0, 1, m); rows.append(np.column_stack([x * L - (f[0] + (f[1] - f[0]) * g), np.sin(g * math.pi) * .055 * L * s_ + .25, L * .13 + H * .84 * q + .07 * L * s_ * q * g]))
        P = np.array(rows); k.sheet(P, tint, glow); k.beam(P[:, 0] + (0, .06, 0), P[:, -1] + (0, .06, 0), .12, .16, "#3a271a") if False else [k.beam(r_[:-1] + (0, .05, 0), r_[1:] + (0, .05, 0), .1, .15, trim) for r_ in P]; k.pole([(-L * .46, 0, L * .2)] * 4, P[1::2, -1][:4], .03, ROPE, m=4); corners_.append(P)
    for q in ((L * .47, L * .2), (-L * .47, L * .27)): k.turned([(.05, 0), (.34, .2), (.42, .55), (.32, .9), (.05, 1.05)], (q[0], 0, q[1]), "#ff9438", 12, 9.); k.pole((q[0], 0, L * .1), (q[0], 0, q[1] + 1.3), .05, OLD)
    return k.done(name), corners_
def raft(name, L=15., n=9, seed=0): k = Works(seed); r = k.r; y = np.linspace(-2.4, 2.4, n); a = r.uniform(-.6, .6, n); k.pole(np.column_stack([-L / 2 + a, y, 0 * y]), np.column_stack([L / 2 + a, y, 0 * y]), r.uniform(.25, .33, n), "#9a6b42", m=10); [k.pole((x, -2.8, .3), (x, 2.8, .3), .1, ROPE) for x in (-L * .35, 0, L * .35)]; return k.done(name)
