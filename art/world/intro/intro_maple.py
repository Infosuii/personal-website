# Runs inside intro.py. The maples: each keeps the crown the old tree had, leaf cluster for leaf cluster, and grows a real trunk, limbs and twigs under it.
def cloudof(name):
    """Where the leaves of an old tree were: places, sizes, turns and how much light each caught."""
    me = bpy.data.objects[name].data; n = len(me.vertices); get = lambda a, k, kind: (lambda b: (a.foreach_get(kind, b), b.reshape(n, k) if k > 1 else b)[1])(np.empty(n * k, "f4")); return get(me.vertices, 3, "co").astype(float), get(me.attributes["scale"].data, 3, "vector"), get(me.attributes["rot"].data, 3, "vector"), get(me.attributes["light"].data, 1, "value")
def heaps(P, k, r, turns=14):
    """k-means: the centre of each cluster and whose point is whose."""
    c = P[r.choice(len(P), k, replace=False)]
    for _ in range(turns): i = np.argmin(((P[:, None] - c[None]) ** 2).sum(2), 1); c = np.array([P[i == j].mean(0) if (i == j).any() else c[j] for j in range(k)])
    return c, i
def palm(points=((0, 1.), (.62, .95), (-.62, .95), (1.2, .74), (-1.2, .74), (1.92, .4), (-1.92, .4))):
    """A maple leaf of seven pointed fingers, each creased along its rib, the whole a little cupped."""
    V, q, uv = [(0, 0, 0)], [], [(.5, 0)]
    for a, l in points: b = len(V); V += [(math.sin(a + d) * k * l, math.cos(a + d) * k * l, z) for d, k, z in ((-.2, .5, .035), (0, 1., -.17 * l), (.2, .5, .035), (0, .5, -.05))]; uv += [(0, .5), (.5, 1), (1, .5), (.5, .5)]; q += [(0, b, b + 1, b + 3), (0, b + 3, b + 1, b + 2)]
    return np.array(V), np.array(q), np.array(uv)
PALM, PALMQ, PALMU = palm()
def leaves_at(g, C, D, N, size, r, slot=0, own_=None):
    """A maple leaf at each C, its middle finger along D, its face to N."""
    D = unit_(D); s_ = unit_(np.cross(D, N)); N = np.cross(s_, D); k = np.asarray(size, float).reshape(-1, 1, 1); g._add(C[:, None] + (PALM[None, :, :1] * s_[:, None] + PALM[None, :, 1:2] * D[:, None] + PALM[None, :, 2:] * N[:, None]) * k, PALMQ, PALMU, r.random(len(C)) if own_ is None else own_, slot)
def mapleleaf_(t):
    u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); o, r = own(t), rnd(t); c = mix(t, smooth(t, .08, .95, o * .72 + r * .28), inst(t, "root"), inst(t, "tip")); c = mix(t, (1. - smooth(t, .0, .1, (u - .5).abs())) * .4, c, c * 1.35 + .02) * (.82 + .26 * v)
    return surface(t, c, .36, spec=.45, through=.66, thin=(1.5, 1.9, 1.3))
mapleleaf = material("Maple leaf", mapleleaf_); twig_ = material("Twig", lambda t: surface(t, mix(t, own(t), (.02, .012, .01), (.075, .045, .035)), .8))
fans, litter = collection("maple fans"), collection("maple litter")
def fan(name, col, seed, m=42, size=(.09, .16)):
    """A flat spray about two metres across: one bough tip, its twigs in pairs, leaves hanging off every end in two loose layers."""
    g, r = Sward(), np.random.default_rng(seed); k = 11; a = np.linspace(-2.5, 2.5, k) + r.normal(0, .12, k); L = (1 - .1 * np.abs(a)) * r.uniform(.75, 1.05, k); y = np.linspace(0, 1, 6)[None]; o = flat_(a); P = o[:, None] * (L[:, None] * y)[..., None] + np.cross(o, UP)[:, None] * (.09 * np.sin(y * 4 + a[:, None]))[..., None] - UP * (.2 * L[:, None] ** 2 * y ** 2)[..., None]; g.strip(P, .012 * (1.15 - y), np.cross(o, UP), r.random(k), 0., 1)
    i = r.integers(0, k, m); v = np.sqrt(r.uniform(.03, 1.06, m)); j = np.minimum((v * 5).astype(int), 4); w = (v * 5 - j)[:, None]; C = P[i, j] * (1 - w) + P[i, j + 1] * w; e = np.where(r.random(m) < .5, 1, -1)[:, None] * np.cross(o[i], UP); d = unit_(o[i] * r.uniform(.1, 1.2, (m, 1)) + e * r.uniform(.1, 1., (m, 1)) - UP * r.uniform(.1, .75, (m, 1))); C = C + e * r.uniform(.02, .16, (m, 1)) + UP * r.uniform(-.06, .05, (m, 1)); leaves_at(g, C, d, unit_(UP + r.normal(0, .38, (m, 3)) + o[i] * .25), r.uniform(*size, m), r); return g.done(name, [mapleleaf, twig_], col)
for i in range(8): fan(f"Fan {i}", fans, 200 + i)
for i in range(6):
    g, r = Sward(), np.random.default_rng(220 + i); n = 46; q = np.sqrt(r.random(n)) * .62; a = r.uniform(0, 6.3, n); leaves_at(g, np.column_stack([q * np.cos(a), q * np.sin(a), r.uniform(.008, .05, n)]), flat_(r.uniform(0, 6.3, n)) + r.normal(0, .16, (n, 3)), unit_(UP + r.normal(0, .3, (n, 3))), r.uniform(.05, .085, n), r); g.done(f"Litter {i}", [mapleleaf], litter)

def grown_path(a, b, r, n=14, rise=.3, crook=.1):
    """A limb from a to b: it first climbs, then leans out, with the elbows of an old tree."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); t = np.linspace(0, 1, 6)[:, None]; Q = a + d * t + UP * (L * rise * np.sin(t * math.pi) * (1 - t * .4)) + r.normal(0, crook * L, (6, 3)) * np.sin(t * math.pi) * (1, 1, .6); return bend(Q, n)
def maple(name, crown, foot, girth, seed, limbs=7, pads=46, roots=8, twigs=6):
    """An ancient maple under an existing crown of clusters. Returns its trunk's middle line."""
    r = np.random.default_rng(seed); w = Works(seed); P = crown[0]; foot = np.asarray(foot, float); C, own_ = heaps(P * (1, 1, 1.5), pads, r); C = C / (1, 1, 1.5); G, of = heaps(C * (1, 1, .8), limbs, r); G = G / (1, 1, .8); top = P.mean(0); H = np.percentile(P[:, 2], 12) - foot[2]; lean_ = (top - foot) * (1, 1, 0) * .3
    T = bend([foot - UP * .5, foot + UP * H * .12, foot + lean_ * .5 + np.array((.32, -.2, 0)) * girth + UP * H * .32, foot + lean_ * .9 + np.array((-.3, .3, 0)) * girth + UP * H * .56, foot + lean_ + UP * H * .8], 60); k = np.linspace(0, 1, 60); w.tube(T, girth * (1 - .3 * k) * (1 + .1 * np.sin(k * 11 + seed)), BARK2, 44, .3, 3.4, 1.05, seed)
    for i in range(roots):                                   # roots that run over the ground before they go under
        a = i / roots * math.tau + r.uniform(-.3, .3); l = girth * r.uniform(2.6, 5.); t = np.linspace(0, 1, 12); b = a + np.cumsum(r.normal(0, .12, 12)); p = foot + np.column_stack([np.cos(b) * (girth * .7 + l * t), np.sin(b) * (girth * .7 + l * t), 0 * t]); p[:, 2] = hz(p[:, 0], p[:, 1]) + girth * (.42 * (1 - t) ** 2.2 - .1 * t - .02) + .03 * np.sin(t * 13 + i); w.tube(p, girth * (.36 * (1 - t) ** .8 + .05), BARK2, 12, .3, 3., 0., seed + i)
    for g in range(limbs):
        mine_ = np.flatnonzero(of == g)
        if not len(mine_): continue
        s_ = r.uniform(.72, 1.); f = T[int(s_ * 59)]; share = len(mine_) / pads; r0 = girth * .82 * (share * 1.35) ** .45; end = G[g] * .8 + top * .2 - UP * .5; L = grown_path(f - unit_(end - f) * girth * .35, end, r, 26, .1, .055); w.tube(L, np.linspace(r0, r0 * .42, 26), BARK2, 18, .22, 3., 0., seed + 20 + g)
        for c in mine_:                                      # a bough to every pad of leaves, and twigs across it
            e = C[c] - UP * .22; j = int(np.clip(np.argmin(np.linalg.norm(L[8:] - e, axis=1)) + 8 - 5, 6, 25)); r1 = max(r0 * (.62 - .3 * j / 25), .05); B = grown_path(L[j], e, r, 14, .08, .07); w.tube(B, np.linspace(r1, r1 * .3, 14), BARK2, 9, .15, 3., 0., seed + 60 + c); Q = P[own_ == c]
            if len(Q) > twigs: D, _ = heaps(Q, twigs, r, 5); [w.path(grown_path(B[r.integers(7, 13)], q - UP * .08, r, 6, .05, .08), r1 * .24, BARK2, 5, 0., .012, "bark") for q in D]
    w.done(name + " wood"); return T
FIRE, EMBER, WINE, SUNNY = (np.array(C_(c)) for c in ("#f22c0c", "#ff5c12", "#c2160e", "#ff9c24"))
def crown_(name, crown, size=1., seed=0, glow=1.):
    """The old clusters again as new sprays: wine red inside, scarlet over it, orange where the sun comes through the rim."""
    r = np.random.default_rng(seed); thin = r.random(len(crown[0])) < .8; P, S_, R_, l = (x[thin] for x in crown); n = len(P); q = np.clip((l - l.min()) / (np.ptp(l) + 1e-6) + r.normal(0, .16, n), 0, 1)[:, None]; k = np.asarray(fbm2(P[:, 0] / 3.1, P[:, 1] / 3.1 + P[:, 2] * .5, 3, seed), float)[:, None]; h = np.clip(q * 1.1 - .1 + k * .5, 0, 1); tip = FIRE * (1 - h) + EMBER * h; g = np.clip((h - .72) * 3, 0, 1) * .55; tip = tip * (1 - g) + SUNNY * g; root = WINE * (1 - h * .8) + FIRE * h * .8
    return plant(name, P, fans, R_, S_[:, 0] * size * r.uniform(.85, 1.15, n), .06, .05, tip=tip * glow, root=root * glow)
TREES = {}
for i, (tree_, leaf_, girth, limbs, pads) in enumerate((("Tree 0", "Leaves 1", .72, 8, 60), ("Tree 2", "Leaves 3", .42, 6, 26), ("Tree 4", "Leaves 5", .44, 6, 24), ("Tree 6", "Leaves 7", .4, 6, 24))):
    crown = cloudof(leaf_); M = np.array(bpy.data.objects[tree_].matrix_world)[:3, 3]; foot = np.array((M[0], M[1], float(hz(M[0], M[1])))); TREES[i] = maple(f"Maple {i}", crown, foot, girth, 31 + i, limbs, pads, 9 if i == 0 else 5, 7 if i == 0 else 4), foot; crown_(f"Maple {i} leaves", crown, 1.02, i + 4); drop(tree_, leaf_)
# The carpet: thick at the foot, thinning out downwind and along the path.
at_ = TREES[0][1]; n = 1500; a, q = sowr.uniform(0, math.tau, n), np.abs(sowr.normal(0, 1, n)) * 5.2; p = at_[:2] + np.column_stack([np.cos(a) * q, np.sin(a) * q]) + WIND[:2] * q[:, None] * .3; ok = q > .7; p = p[ok]; p = np.column_stack([p, hz(p[:, 0], p[:, 1]) + .015]); m = len(p); h = sowr.random((m, 1)); plant("Leaf carpet", p, litter, np.column_stack([sowr.normal(0, .06, (m, 2)), sowr.uniform(0, 6.3, m)]), sowr.uniform(.8, 1.5, m), 0., 0., tip=FIRE * (1 - h) + EMBER * h, root=WINE * .8 + FIRE * .2 * h)
said("maples", {i: tuple(np.round(f, 1)) for i, (_, f) in TREES.items()})
