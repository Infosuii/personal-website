# The old waterfall cherry: a trunk three metres thick, limbs on crutches, and thousands of strands of flowers.

# ---------------------------------------------------------------- flowers
def ab_petal_(t):
    """Petals: almost white at the rim, pink at the heart, and alight when the sun is behind them."""
    o, d = attr(t, "own", out="Fac"), attr(t, "deep", out="Fac"); r = rnd(t); w = inst(t, "tip"); c = mix(t, smooth(t, 0., .75, d), inst(t, "root"), w) * (.86 + .2 * o) * (.94 + .1 * r)
    b = t.nodes.new("ShaderNodeBsdfDiffuse"); put(t, b.inputs[0], c); l = t.nodes.new("ShaderNodeBsdfTranslucent"); put(t, l.inputs[0], c * (1.12, .98, .98)); x = t.nodes.new("ShaderNodeMixShader"); x.inputs[0].default_value = .6; t.links.new(b.outputs[0], x.inputs[1]); t.links.new(l.outputs[0], x.inputs[2])
    a = t.nodes.new("ShaderNodeAddShader"); t.links.new(x.outputs[0], a.inputs[0]); t.links.new(emit(t, c * (1., .86, .9), .085), a.inputs[1])
    g = t.nodes.new("ShaderNodeBsdfTransparent"); put(t, g.inputs[0], (.92, .74, .74)); y = t.nodes.new("ShaderNodeMixShader"); put(t, y.inputs[0], node(t, "ShaderNodeLightPath", "Is Shadow Ray") * .6); t.links.new(a.outputs[0], y.inputs[1]); t.links.new(g.outputs[0], y.inputs[2]); return y.outputs[0]      # so thin that much of the sun gets past each one
ab_petal = material("Cherry petal", ab_petal_)
ab_twig = material("Cherry twig", lambda t: surface(t, mix(t, own(t), (.12, .06, .05), (.26, .13, .1)), .8, spec=.2))

def ab_flowers(C, D, size, r, fine=False):
    """Five notched petals round each centre C, facing along D. Returns quads, how far out each corner lies, and each flower's shade."""
    n = len(C); D = D / np.linalg.norm(D, axis=1)[:, None]; e = np.cross(D, r.normal(size=(n, 3))); e /= np.linalg.norm(e, axis=1)[:, None]; u = np.cross(D, e); a = np.arange(5) / 5 * math.tau; cup = r.uniform(.12, .55, n)[:, None]; s = (size * r.uniform(.82, 1.15, n))[:, None, None]
    R = e[:, None] * np.cos(a)[None, :, None] + u[:, None] * np.sin(a)[None, :, None]; T = -e[:, None] * np.sin(a)[None, :, None] + u[:, None] * np.cos(a)[None, :, None]; N = D[:, None]; k = r.uniform(.85, 1.1, (n, 5, 1)) * s; q = cup[..., None]
    at = lambda out, side, up: C[:, None] + R * k * out + T * k * side + N * k * (up * q + .02)
    if not fine: V = np.stack([at(.06, 0, 0), at(.62, .4, .55), at(1., 0, 1.), at(.62, -.4, .55)], 2).reshape(-1, 4, 3); return V, np.tile((0., .7, 1., .7), n * 5), np.repeat(r.random(n), 20)
    rows = [(.06, .05, 0.), (.38, .3, .22), (.72, .42, .62), (.98, .3, 1.), (.9, 0., .84)]; G = np.stack([np.stack([at(o, -w, z), at(o, 0, z - .1), at(o, w, z)], 2) for o, w, z in rows[:4]], 2); G[:, :, 3, 1] = at(.88, 0, .86); G = G.reshape(-1, 12, 3)      # rows of three, the last one notched
    q4 = grid(4, 3); V = G[:, q4].reshape(-1, 4, 3); o = np.repeat((.0, .45, .8, 1.), 3)[q4]; return V, np.tile(o.ravel(), n * 5), np.repeat(r.random(n), 5 * 24)

def ab_strand(name, L, col, seed=0, fine=False, gap=.038, each=4, size=.025):
    """One hanging strand of flowers, L metres long, hung from its top."""
    r = np.random.default_rng(seed); m = max(int(L / .16), 6); s = np.linspace(0, 1, m); p = r.uniform(0, 6.3, 4); z = -L * s; amp = .03 * L ** .7; x = amp * (np.sin(z * 1.3 + p[0]) - math.sin(p[0]) + .4 * np.sin(z * 3.7 + p[1])) * s ** .7; y = amp * (np.sin(z * 1.1 + p[2]) - math.sin(p[2]) + .4 * np.sin(z * 4.1 + p[3])) * s ** .7; P = np.stack([x, y, z], 1)
    k = int(L / gap); v = np.clip((np.arange(k) + r.uniform(-.3, .3, k)) / k, .02, 1.); v = np.repeat(v, each); n = len(v); keep = r.random(n) < .93 - .35 * (v < .12); v = v[keep]; n = len(v); C = np.stack([np.interp(v, s, P[:, i]) for i in range(3)], 1); a = r.uniform(0, math.tau, n); out = np.stack([np.cos(a), np.sin(a), r.uniform(-.75, .25, n)], 1); l = r.uniform(.016, .042, n)[:, None]; F = C + out * l; D = out + r.normal(0, .35, (n, 3)) + (0, 0, -.15)
    sz = size * (1. - .35 * ss(.86, 1., v)); V, d, o = ab_flowers(F, D, sz, r, fine); t = Heap(); R = np.interp(s, (0, 1), (.0065, .0016)); a4 = np.arange(4) / 4 * math.tau; T = P[:, None] + np.stack([np.cos(a4), np.sin(a4), 0 * a4], 1)[None] * R[:, None, None]; i = np.arange(m - 1)[:, None] * 4; j = np.arange(4)[None]; q = np.stack([i + j, i + (j + 1) % 4, i + 4 + (j + 1) % 4, i + 4 + j], -1).reshape(-1, 4)
    e = np.cross(out, UP); e /= np.linalg.norm(e, axis=1)[:, None] + 1e-9; S_ = np.stack([C - e * .0011, C + e * .0011, F + e * .0009, F - e * .0009], 1)
    f = mesh(name, V.reshape(-1, 3), np.arange(len(V) * 4).reshape(-1, 4), ab_petal, False, None, {"own": o, "deep": d}, col); w = mesh(name + "w", np.concatenate([T.reshape(-1, 3), S_.reshape(-1, 3)]), np.concatenate([q, np.arange(n * 4).reshape(-1, 4) + m * 4]), ab_twig, True, None, {"own": np.concatenate([np.full(m * 4, .2), np.full(n * 4, .8)]), "deep": np.zeros(m * 4 + n * 4)}, col); return fuse(name, [f, w], col)

def ab_spray(name, col, seed=0, fine=False, R=.34, n=70, size=.024):
    """A loose ball of flowers on short twigs, for the tops of the boughs."""
    r = np.random.default_rng(seed); d = ball(n, r); d[:, 2] = np.abs(d[:, 2]) * .8 - .25; F = d * R * r.uniform(.35, 1., n)[:, None] ** .6; V, dp, o = ab_flowers(F, d + r.normal(0, .4, (n, 3)), np.full(n, size), r, fine); m = n // 3; e = np.cross(F[:m], UP); e /= np.linalg.norm(e, axis=1)[:, None] + 1e-9; S_ = np.stack([-e * .004, e * .004, F[:m] + e * .0015, F[:m] - e * .0015], 1)
    f = mesh(name, V.reshape(-1, 3), np.arange(len(V) * 4).reshape(-1, 4), ab_petal, False, None, {"own": o, "deep": dp}, col); w = mesh(name + "w", S_.reshape(-1, 3), np.arange(m * 4).reshape(-1, 4), ab_twig, True, None, {"own": np.full(m * 4, .3), "deep": np.zeros(m * 4)}, col); return fuse(name, [f, w], col)

# ---------------------------------------------------------------- wood
def ab_bole(k, P, R, seed=0, m=360, tint="#54463f", twist=.34, burls=16, hollow=None):
    """The trunk: several old stems grown into one, twisted, knotted and partly hollow."""
    r = np.random.default_rng(seed); n = len(P); d = np.gradient(P, axis=0); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; d /= np.linalg.norm(d, axis=1)[:, None]; e = np.zeros((n, 3)); x = np.array((1., 0, 0))
    for i in range(n): x = x - d[i] * (x @ d[i]); x /= np.linalg.norm(x); e[i] = x
    u = np.cross(d, e); a = np.linspace(0, math.tau, m + 1)[None]; z = l[:, None]; th = a + twist * z + .25 * np.sin(z * .9 + seed); c, s = np.cos(a), np.sin(a); w = fbm3(c * 1.1, s * 1.1, z * .5, 3, seed); th = th + w * .7
    K = 1 + .2 * (np.abs(np.sin(th * 2.5 + .4)) ** .6 - .66) + .1 * (np.abs(np.sin(th * 4.5 + 1.9 + z * .3)) ** .55 - .66) + .1 * w; flare = np.exp(-z / .85); K = K + flare * .42 * (np.abs(np.sin(a * 3.5 + .6 + w)) ** 1.4 - .3)
    B = np.zeros_like(K)
    for i in range(burls): zb, ab, sz, h = r.uniform(.5, l[-1]), r.uniform(0, math.tau), r.uniform(.16, .46), r.uniform(.05, .17); g = np.exp(-(((z - zb) / sz) ** 2 + ((np.angle(np.exp(1j * (a - ab)))) * R.mean() / sz) ** 2)); B += h * g * (1 + .35 * np.sin(np.angle(np.exp(1j * (a - ab))) * R.mean() * 26 + z * 9))
    if hollow: zh, ah, hw, hh, dp = hollow; q = np.sqrt(((np.angle(np.exp(1j * (a - ah)))) * R.mean() / hw) ** 2 + ((z - zh) / hh) ** 2) + .16 * w; B += -dp * (1 - ss(.55, 1., q)) + .1 * np.exp(-((q - 1.12) / .2) ** 2)
    arc = a * R.mean(); fis = ridge3(c * R.mean() * 3.2, s * R.mean() * 3.2, z * .85 + w, 4, seed + 5); fine = fbm3(c * R.mean() * 13, s * R.mean() * 13, z * 5., 4, seed + 9); D = R[:, None] * K + B + (fis - .55) * .11 + fine * .022; Q = P[:, None] + (e[:, None] * c[..., None] + u[:, None] * s[..., None]) * D[..., None]; dark = np.clip(.62 + (fis - .5) * 1.4 + fine * .5, .3, 1.25) * (1 - .8 * (B < -.12)); col = np.array(C_(tint))[None, None] * dark[..., None]; k.sheet(Q, col.reshape(-1, 3), 0., True, "bark"); return Q
def ab_limb(k, B, R, tint, seed=0, m=12): n = len(B); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B, axis=0), axis=1))]; k.tube(B, R * (1 + .5 * np.exp(-l / (R[0] * 2.6))) * (1 + .1 * np.sin(l * 2.1 + seed) + .07 * np.sin(l * 5.3 + seed * 2)), tint, m, .22, 3.2, 0., seed)
def ab_arc(c, d, L, up, droop, r, n=9):
    """A branch that climbs a little, leans out and bows down under its flowers."""
    s = np.linspace(0, 1, n)[:, None]; side = np.cross(d, UP); return c + d * L * (s - .12 * s ** 2) + UP * L * (up * np.sin(s * 2.2) - droop * s ** 2.4) + side * L * r.normal(0, .1) * np.sin(s * 3.)

AB_LIMBS = [      # start height share on the trunk, points away from the fork, thickness
    ([(-1.6, -.4, 6.4), (-4.4, -1.1, 9.4), (-7.6, -1.9, 11.4), (-10., -2.4, 11.6), (-11.6, -2.8, 10.4)], .5),          # the long bough over the water
    ([(-1., .8, 7.4), (-2.6, 2.2, 11.), (-4., 3.6, 13.8), (-5.4, 4.6, 14.6), (-7., 5.4, 13.4)], .42),
    ([(.5, .5, 8.), (1., .9, 12.), (1.9, 1.2, 15.4), (3.4, 1.4, 17.1), (5.2, 1.4, 16.4)], .56),                         # the leader
    ([(1.6, -.8, 7.2), (3.6, -2.2, 10.8), (5.8, -3.6, 13.4), (8., -4.6, 14.), (10., -5.2, 12.6)], .46),
    ([(2.2, .3, 6.2), (5.4, .9, 8.8), (9., 1.4, 10.8), (12., 1.6, 10.9), (14.2, 1.7, 9.2)], .5),                        # the long bough to the right, on crutches
    ([(.6, -2., 6.2), (1.6, -5.2, 8.8), (2.8, -8.4, 10.6), (3.8, -10.8, 10.6), (4.4, -12.4, 9.4)], .46),                # towards the camera
    ([(-.6, -1.8, 6.6), (-1.4, -4.6, 9.8), (-1.8, -7.2, 11.8), (-2., -9.2, 11.8), (-2.2, -10.6, 10.6)], .36),
    ([(1.4, 2., 6.6), (3.4, 5., 9.6), (5.2, 7.8, 11.6), (6.6, 9.8, 11.5), (7.6, 11.4, 10.2)], .42),
    ([(-.4, 2.2, 6.2), (-1.8, 5.4, 8.8), (-3., 8.4, 10.4), (-3.8, 10.6, 10.2), (-4.4, 12., 8.8)], .4),
    ([(2.6, -1.2, 5.2), (5.8, -3.2, 6.6), (8.8, -5.2, 7.6), (11.4, -6.6, 7.2), (13., -7.4, 5.8)], .38),                 # low, on crutches
]
def ab_cherry(at, eye=None, prune=None, clear=None, seed=4, much=1., floor=lambda x, y: 0 * x, tone=("#fdf0f0", "#f3b6c6"), quick=False):
    """The whole tree. prune(P) gives the lowest a strand may hang at each place, clear(P) is false where nothing may hang.
    Returns the wood, the ends of the limbs and the outline of the trunk."""
    r = np.random.default_rng(seed); at = np.asarray(at, float); k = Works(seed); wood = "#8b766b"
    P = bend_(np.array([(.1, 0, -.9), (.05, 0, 0), (-.28, .05, 1.5), (-.2, .1, 3.1), (.12, .1, 4.5), (.3, .1, 5.5)]), 200 if quick else 420); z = P[:, 2]; R = np.interp(z, (-.9, 0, .5, 1.6, 3.2, 4.4, 5.5), (2., 1.72, 1.42, 1.18, 1.12, 1.2, .9)); Q = ab_bole(k, P, R, seed, 180 if quick else 380, wood, hollow=(2.35, -1.95, .3, .85, .5))
    An, Od, Sp, L_ = [], [], [], []
    for i, (pts, th) in enumerate(AB_LIMBS):
        c0 = P[int(np.interp(4.0 + .5 * (i % 3), z, np.arange(len(z))))]; B = bend_(np.vstack([c0 * .9 + np.array(pts[0]) * .1, pts]), 60); B = B + np.stack([fbm2(np.linspace(0, 5, 60), np.full(60, i * 3.7 + j), 3, seed + j) for j in range(3)], 1) * np.linspace(0, .7, 60)[:, None]; s = np.linspace(0, 1, 60); Rb = th * (1 - .9 * s ** .75) + .03; ab_limb(k, B, Rb, wood, i, 14); L_.append(B)
        for j in range(15):                                                                       # branches
            t = .2 + .8 * ((j + r.random()) / 15); q = int(t * 59); c = B[q]; tan = B[min(q + 1, 59)] - B[max(q - 1, 0)]; tan /= np.linalg.norm(tan); sd = np.cross(tan, UP); sd /= np.linalg.norm(sd); g = (1 if j % 2 else -1) * r.uniform(.45, 1.1); d = tan * r.uniform(.45, .95) + sd * g; d[2] *= .3; d /= np.linalg.norm(d); l = r.uniform(2., 4.3) * (1.1 - .45 * t); b = ab_arc(c, d, l, r.uniform(.2, .42), r.uniform(.25, .5), r, 12); rb = min(Rb[q] * .55, .1); ab_limb(k, b, np.linspace(rb, .016, 12), wood, j, 7); Sp.append(b[4:])
            for e in range(8):                                                                    # twigs
                t2 = r.uniform(.2, 1.); c2 = np.array([np.interp(t2, np.linspace(0, 1, 12), b[:, x]) for x in range(3)]); a = math.atan2(d[1], d[0]) + r.normal(0, .8); d2 = np.array((math.cos(a), math.sin(a), 0.)); l2 = r.uniform(.6, 1.7); b2 = ab_arc(c2, d2, l2, r.uniform(.2, .55), r.uniform(.6, 1.1), r, 7); k.path(b2, .02, wood, 5, r1=.006, kind="bark"); Sp.append(b2[1:]); m = 5; f = r.uniform(.3, 1., m); An.append(np.stack([np.interp(f, np.linspace(0, 1, 7), b2[:, x]) for x in range(3)], 1)); Od.append(np.tile(d2, (m, 1)))
    An, Od, Sp = np.concatenate(An), np.concatenate(Od), np.concatenate(Sp); n = len(An); hor = np.hypot(An[:, 0], An[:, 1]); az = np.arctan2(An[:, 1], An[:, 0]); g = floor(An[:, 0] + at[0], An[:, 1] + at[1]) - at[2]
    folds = fbm2(np.cos(az) * 3.2 + An[:, 2] * .12, np.sin(az) * 3.2 + hor * .22, 4, seed + 3) + .8 * fbm2(An[:, 0] * .55, An[:, 1] * .55, 3, seed + 8); low = g + np.clip(.5 + 2.4 * np.abs(fbm2(An[:, 0] * .35, An[:, 1] * .35, 3, seed + 6)) * 2 + r.gamma(1.3, .5, n), .3, 7); L = np.minimum(An[:, 2] - low, np.interp(An[:, 2], (5, 9, 13, 18), (6.5, 8.6, 6.4, 4.2)) * np.clip(1. + folds * .7, .35, 1.25) * r.uniform(.55, 1.08, n)); L = np.where(hor < 3.2, np.minimum(L, An[:, 2] - g - 5.), L)
    if prune is not None: L = np.minimum(L, An[:, 2] - (prune(An + at) - at[2]))
    ok = (L > .35) & (r.random(n) < much * np.clip(.86 + folds * 1.1, .12, 1.))
    if clear is not None: ok &= clear(An + at) & clear(An + at - UP * L[:, None]) & clear(An + at - UP * (L * .5)[:, None])
    An, L, Od = An[ok], L[ok], Od[ok]; n = len(An); lens = np.array([.8, 1.4, 2.2, 3.2, 4.5, 6., 7.8]); near = np.full(n, False) if eye is None else np.linalg.norm(An + at - UP * (L / 2)[:, None] - np.asarray(eye), axis=1) < 11.
    T, D0 = np.array(C_(tone[0])), np.array(C_(tone[1]))
    for fine in (False, True):
        for i, l in enumerate(lens):
            m = (near == fine) & (np.abs(np.log(L[:, None] / lens)).argmin(1) == i)
            if not m.any(): continue
            name = f"strand {i}{'f' if fine else ''}"; col = bpy.data.collections.get("ab " + name) or collection("ab " + name)
            if not col.objects: [ab_strand(f"{name}.{v}", l, col, seed * 100 + i * 10 + v, fine) for v in range(4 if fine else 3)]
            q = m.sum(); v = r.uniform(.9, 1.04, (q, 1)); plant(f"Cherry {name}", An[m] + at, col, np.column_stack([r.normal(0, .05, q) + Od[m, 1] * .05, r.normal(0, .05, q) - Od[m, 0] * .05, r.uniform(0, math.tau, q)]), np.column_stack([np.ones(q), np.ones(q), L[m] / l]), -.055, .012, tip=T * v, root=D0 * v, light=np.ones(q))
    col = bpy.data.collections.get("ab sprays") or collection("ab sprays")
    if not col.objects: [ab_spray(f"ab spray {v}", col, v) for v in range(6)]
    Sp = Sp[r.random(len(Sp)) < .85 * much] + at; q = len(Sp)
    if clear is not None: Sp = Sp[clear(Sp)]; q = len(Sp)
    v = r.uniform(.9, 1.04, (q, 1)); plant("Cherry sprays", Sp + r.normal(0, .1, (q, 3)), col, np.column_stack([r.normal(0, .5, q), r.normal(0, .5, q), r.uniform(0, math.tau, q)]), r.uniform(.6, 1.25, q), .03, .02, tip=T * v, root=D0 * v, light=np.ones(q))
    o = k.done("Cherry wood", at=at); said("cherry", n, "strands", q, "sprays", len(o.data.polygons), "faces of wood"); return o, L_, Q
