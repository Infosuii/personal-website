# Runs inside jane.py. The things only this city has: drum bridges, great halls, the lanterns on the water.
LACQ, INK, GILT, BRONZE, GESSO = "#a5281a", "#1b1418", "#c9942f", "#7b8f6c", "#cfc6b4"
SIDES = [(np.array((0, -1., 0)), np.array((1., 0, 0))), (np.array((1., 0, 0)), np.array((0, 1., 0))), (np.array((0, 1., 0)), np.array((-1., 0, 0))), (np.array((-1., 0, 0)), np.array((0, -1., 0)))]      # outward, along: south, east, north, west
def sides(w, d): return [(o, a, (w if i % 2 == 0 else d) / 2, (d if i % 2 == 0 else w) / 2, (0, math.pi / 2, math.pi, -math.pi / 2)[i]) for i, (o, a) in enumerate(SIDES)]
def band(k, w, d, z, wide, tall, tint, past=0., kind="wood"):
    """A beam all the way round a rectangle, its ends running past the corners."""
    for o, a, L, D, y in sides(w, d): k.beam(o * D - a * (L + past) + UP * z, o * D + a * (L + past) + UP * z, wide, tall, tint, kind=kind)
def rail_(k, P, tall, tint, gap=2.2, cap=BRONZE, s=1., lamp=None, every=3):
    """A bridge or balcony rail along a path: posts with onion caps, three rails, short uprights between."""
    P = np.asarray(P, float); Q_ = steps_(P, gap); up = UP * tall
    for h, w, t in ((.98, .15, .13), (.62, .1, .09), (.22, .12, .12)): k.path(P + up * h, w * s * .55, tint, 6, kind="lacquer" if tint in (LACQ, RED) else "wood")
    k.pole(Q_ - UP * .1, Q_ + up * 1.08, .1 * s, tint, .095 * s, 10); M = (Q_[1:] + Q_[:-1]) / 2; k.beam(M + up * .22, M + up * .62, .07 * s, .07 * s, tint); [k.turned([(.1 * s, 0), (.13 * s, .05 * s), (.09 * s, .12 * s), (.15 * s, .26 * s), (.12 * s, .4 * s), (.03 * s, .56 * s), (0, .6 * s)], q + up * 1.08, cap, 10, kind="metal") for q in Q_]
    if lamp: [add(k, lamp, q + UP * (tall * .9) + np.array((0, 0, .0)), 0., s) for q in Q_[every // 2::every]]
    return Q_
def arc_(L, rise, n=60, off=0.):
    """The round back of a drum bridge: points, outward normals and the height of its deck at any x."""
    R = (L * L / 4 + rise * rise) / (2 * rise); A = math.asin(L / 2 / R); a = np.linspace(-A, A, n); nn = np.stack([np.sin(a), 0 * a, np.cos(a)], -1); return nn * (R + off) - UP * (R - rise), nn, lambda x: np.sqrt(np.maximum(R * R - np.asarray(x, float) ** 2, 0)) - (R - rise), R * 2 * A
def drum(name, L, wide, rise, grade=1, tint=OLD, seed=0, lamp="lamp_red", mark="第一年"):
    """A drum bridge along x that springs from bank to bank in one leap of laminated ribs. grade 1 to 5 makes it grander.
    Its ends lie at z = 0. Returns the object and the height of its deck at any x."""
    k = Works(seed + 5); r = k.r; s = .8 + .12 * grade; P, N, z, run = arc_(L, rise, int(L * 1.2)); kd = "lacquer" if grade > 2 else "wood"; H = wide / 2; deep = .42 + .16 * grade
    x = np.linspace(-L / 2, L / 2, int(run / .36)); D = np.column_stack([x, 0 * x, z(x)]); k.beam(D - (0, H, 0), D + (0, H, 0), np.gradient(x) * 1.12, .14, "#7a5a3c", kind="wood")
    for y in np.linspace(-H + .35, H - .35, 2 + grade):                                     # ribs: three courses of timber, bound with iron
        for j in range(3): q = deep / 3; sweep_(k, P - N * (.16 + q * (j + .5)) + (0, y, 0), [(-.17 * s, -q * .47), (-.17 * s, q * .47), (.17 * s, q * .47), (.17 * s, -q * .47)], np.array(C_(tint)) * (.8 + .15 * j), kd)
    i = np.arange(2, len(P) - 2, 3); t = np.stack([N[i, 2], 0 * i, -N[i, 0]], -1)
    for e in (-1, 1):
        for a in (-.42, .42): k.beam(P[i] - N[i] * .14 + (0, e * (H - .35), 0) + t * a * .2, P[i] - N[i] * (.2 + deep) + (0, e * (H - .35), 0) + t * a * .2, .42 * s, .05, IRON, kind="metal")
    c = P[i] - N[i] * (deep + .3); k.beam(c - (0, H + .55 * s, 0), c + (0, H + .55 * s, 0), .26 * s, .3 * s, tint, kind=kd); [k.beam(c + (0, e * (H + .55 * s), 0), c + (0, e * (H + .57 * s), 0), .27 * s, .31 * s, GESSO, kind="plaster") for e in (-1, 1)]
    for e in (-1, 1):                                                                       # the edge: fascia, a moulding, arms under it on the grander ones
        E_ = P + (0, e * (H + .06), 0); sweep_(k, E_ - N * .1, [(-.05, -.2 * s), (-.05, .17), (.05, .17), (.05, -.2 * s)], tint, kd); sweep_(k, E_ + (0, e * .05, 0) + N * .1, [(-.07, -.04), (-.07, .05), (.07, .05), (.07, -.04)], GILT if grade > 3 else INK, "metal" if grade > 3 else "wood")
        if grade > 2: a = P[i] - N[i] * .34; k.beam(a + (0, e * (H - .5), 0), a + (0, e * (H + .5 * s), 0), .22 * s, .24 * s, tint, kind=kd); k.box(a + (0, e * (H + .3 * s), 0) + N[i] * .16, (.34 * s, .34 * s, .2 * s), GILT if grade > 4 else tint)
        rail_(k, E_ + N * .04, 1.02 * s, tint, 2.3 + .1 * grade, GILT if grade > 3 else BRONZE, s, None)
        X = np.linspace(-L / 2, L / 2, max(int(run / (5.2 - .35 * grade)), 5))[1:-1]; q = np.column_stack([X, np.full(len(X), e * (H + .42 * s)), z(X) + 1.55 * s]); k.beam(q - (0, e * .42 * s, 0) + UP * .1, q + (0, e * .06, 0) + UP * .1, .06, .07, INK); k.pole(q - (0, e * .36 * s, 1.6 * s), q - (0, e * .36 * s, -.2), .05 * s, INK, m=7); [add(k, lamp, p + UP * .07, 0., .8 * s, int(r.integers(3))) for p in q]
    top = np.array((0, -H - .34, float(z(0)) - .3 * s)); w = .95 * s; k.box(top, (w * 1.9, .1, w * .62), INK, kind="lacquer"); k.box(top + [(0, 0, w * .33), (0, 0, -w * .33)], (w * 2., .14, .06), GILT, kind="metal"); write(k, mark, top - (0, .07, 0), w * .42, GILT, 0., "metal", down=False, glow=0.)
    return k.done(name), z
def tier(k, w, d, z, tall, bay, lit=.7, glow=2.6, seed=0, wood=INK, wall="#b9aa98", deck=1.4, rail=LACQ, low=.36, open_=()):
    """One floor of a great building: posts, beams, plaster, lattice and lit paper on all four sides, with a gallery round it."""
    r = np.random.default_rng(seed); u = tall / 6.
    if deck: band(k, w + deck, d + deck, z + .06 * u, deck * 1.05, .2 * u, wood); [rail_(k, np.stack([o * (D + deck * .9) - a * (L + deck * .9) + UP * (z + .15 * u), o * (D + deck * .9) + a * (L + deck * .9) + UP * (z + .15 * u)]), 1. * u, rail, 1.9 * u, GILT, .8 * u) for o, a, L, D, y in sides(w, d)]
    for q, t in ((.06, .3), (low, .24), (.76, .28), (.95, .42)): band(k, w, d, z + tall * q, t * .8 * u, t * u, wood, .3 * u)
    for si, (o, a, L, D, yaw) in enumerate(sides(w, d)):
        n = max(int(round(2 * L / bay)), 2); x = np.linspace(-L, L, n + 1); g = x[1] - x[0]; p = o * D + a * x[:, None] + UP * z; k.pole(p[:-1], p[:-1] + UP * tall, .24 * u, wood, .22 * u, 12, kind="lacquer"); C = o * D + a * ((x[1:] + x[:-1]) / 2)[:, None] + UP * z; h0, h1 = tall * low, tall * .76
        k.box(C + UP * tall * .85, (g * .92, .14 * u, tall * .17), wall, yaw, kind="plaster"); k.box(C + UP * tall * low * .53, (g * .92, .12 * u, tall * low * .8), "#2a1f22", yaw, kind="planks"); on = r.random(n) < lit; G = np.where(on, r.uniform(.45, 1.25, n), .03) * glow; M = C + UP * (h0 + h1) / 2; H = h1 - h0
        warm = np.array([C_(c) for c in ("#ffb45a", "#ff9a3e", "#ffc987", "#ff8a4a")])[r.integers(0, 4, n)]; k.box(M - o * .1 * u, np.stack([np.full(n, g * .9), np.full(n, .05), np.full(n, H * .96)], 1), warm, yaw, G, kind="paper")
        for v in np.linspace(-.42, .42, 9): k.beam(M + a * v * g - UP * H / 2 + o * .02, M + a * v * g + UP * H / 2 + o * .02, .05 * u, .05 * u, wood)
        for v in (-.3, 0., .3): k.beam(M - a * g * .45 + UP * H * v + o * .02, M + a * g * .45 + UP * H * v + o * .02, .045 * u, .045 * u, wood)
def arms(k, w, d, z, step, tiers, gap, tint, k_=1., tip=GESSO):
    """Stepped bracket arms that carry an eave out past the wall."""
    for o, a, L, D, yaw in sides(w, d):
        n = max(int(2 * L / gap), 2) + 1; P = o * D + a * np.linspace(-L, L, n)[:, None] + UP * z
        for j in range(tiers):
            e = step * (j + 1); zz = UP * .62 * k_ * j; k.beam(P + zz - o * step * .4, P + zz + o * e, .26 * k_, .32 * k_, tint, kind="lacquer"); T = P + zz + o * (e - .12 * k_) + UP * .3 * k_; b = gap * .3; k.beam(T - a * b, T + a * b, .22 * k_, .26 * k_, tint, kind="lacquer"); k.box(np.concatenate([T + a * b * q + UP * .22 * k_ for q in (-.86, 0, .86)]), (.34 * k_, .34 * k_, .2 * k_), tint, kind="lacquer"); k.beam(P + zz + o * e, P + zz + o * (e + .03), .27 * k_, .33 * k_, tip, kind="plaster")
        for j in range(tiers): e = step * (j + 1); k.beam(o * (D + e) - a * (L + e) + UP * (z + .62 * k_ * j + .55 * k_), o * (D + e) + a * (L + e) + UP * (z + .62 * k_ * j + .55 * k_), .2 * k_, .22 * k_, tint, kind="lacquer")
def gatehouse(name, w=23., d=12.5, seed=0):
    """Two floors and a great roof for the crown of the last bridge. It stands on z = 0 and is 29 m high."""
    b, k = Build(), Works(seed + 2); b.pitch = .42; k.box((0, 0, -1.), (w + 4, d + 2.6, 2.), INK, kind="planks"); band(k, w + 4.2, d + 2.8, .02, .3, .34, GILT, .1, "metal"); tier(k, w, d, 0, 7.2, 3.9, .95, 3.4, seed, deck=1.9, low=.12); arms(k, w, d, 7.1, .85, 2, 1.95, LACQ, 1.15); b.roof((0, 0, 8.6), w, d, 2.3, 3.3, w / 2 * .84, (.05, .048, .07), .93, 1.1, .26); z = 10.6
    tier(k, w * .84, d * .8, z, 6., 3.2, 1., 3.4, seed + 1, deck=1.5, low=.22); arms(k, w * .84, d * .8, z + 5.9, .85, 3, 1.75, LACQ, 1.1); b.fish = 1.7; b.bells = 1.4; b.roof((0, 0, z + 8.), w * .84, d * .8, 7.6, 4.1, None, (.05, .048, .07), .5, 1.6, .3); rz = z + 15.6
    k.beam((-w * .32, 0, rz + .5), (w * .32, 0, rz + .5), .34, .3, GILT, kind="metal"); [k.box((q * w * .5, e * (d / 2 + .35), 5.6), (.09, .02, 1.), GILT, kind="metal") for q in (-.5, 0, .5) for e in (-1, 1)]
    for e in (-1, 1): [add(k, "lamp_red", (x, e * (d / 2 + 2.5), 8.3), 0., 2.1) for x in np.linspace(-w * .52, w * .52, 9)]; [add(k, "lamp_amber", (x, e * (d * .4 + 2.4), z + 7.6), 0., 1.7) for x in np.linspace(-w * .42, w * .42, 8)]
    k.box((0, -d / 2 - 1.2, 8.1), (5.4, .2, 1.7), INK, kind="lacquer"); band_ = [(-2.75, 0), (2.75, 0)]; k.box((0, -d / 2 - 1.32, 8.1), (5.0, .06, 1.35), "#2a1a16", kind="lacquer"); write(k, "第五年", (0, -d / 2 - 1.4, 8.1), 1.15, GILT, 0., "metal", down=False); return fuse(name, [b.done(name + " roofs", None), k.done(name + " body")])

# ---------------------------------------------------------------- lanterns on the water
def flame_(t):
    """Paper lit by a candle: hottest low in the middle, the frame dark in front of it."""
    q = now(t); p, h = attr(t, "paper", out="Fac"), attr(t, "high", out="Fac"); f = node(t, "ShaderNodeLayerWeight", "Facing"); k, tip = attr(t, "light", "INSTANCER", "Fac"), inst(t, "tip"); r = rnd(t); P = node(t, "ShaderNodeTexCoord", "Object", True); fib = noise(t, P * (9., 9., 3.), 3., 4, .7)
    fl = .86 + .14 * (q["time"] * 6.1 + r * 40.).sin() * (q["time"] * 3.7 + r * 90.).sin(); hot = ((1. - f) ** 1.2 * (1. - (h - .32).abs() * 1.55).sat()) ** 1.3; c = mix(t, hot, tip * .5, mix(t, .55, tip, (1., .78, .45)) * 1.5) * (.7 + .6 * fib); return surface(t, mix(t, p, vec(t, .05, .03, .02), tip * .3), .7, spec=.2, emit=c * (p * k * fl))
def lightboxes():
    """Six kinds of floating paper light, each on its wooden raft: square, tall, six-sided, lotus."""
    c = collection("floating lights"); mat = material("Flame", flame_)
    for i, (kind, w, h) in enumerate((("box", .17, .4), ("box", .19, .34), ("box", .15, .48), ("hex", .2, .36), ("box", .18, .42), ("lotus", .2, .22))):
        V, F, P_, H, n = [], [], [], [], 0; r = np.random.default_rng(i + 3)
        def put_(v, f, paper, high): nonlocal n; V.append(np.asarray(v, float)); F.append(np.asarray(f) + n); n += len(V[-1]); P_.append(np.full(len(V[-1]), float(paper))); H.append(np.broadcast_to(high, (len(V[-1]),)))
        def ring_(prof, m, paper, a0=0.): p = np.array(prof, float); a = np.linspace(0, math.tau, m + 1) + a0; z = p[:, 1]; put_(np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)), np.repeat(p[:, 1:], m + 1, 1)], -1).reshape(-1, 3), grid(len(p), m + 1), paper, np.repeat((z - z.min()) / (np.ptp(z) + 1e-9), m + 1))
        def bar(A, B_, t_): A, B_ = np.array(A, float), np.array(B_, float); d = (B_ - A) / np.linalg.norm(B_ - A); e = np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0)); e /= np.linalg.norm(e); u = np.cross(d, e); o = [(-e - u) * t_, (e - u) * t_, (e + u) * t_, (-e + u) * t_]; put_([A + x for x in o] + [B_ + x for x in o], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], 0, 0.)
        put_([(-.27, -.27, 0), (.27, -.27, 0), (.27, .27, 0), (-.27, .27, 0), (-.27, -.27, .035), (.27, -.27, .035), (.27, .27, .035), (-.27, .27, .035)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 0, 0.); [bar((x, -.29, .045), (x, .29, .045), .016) for x in (-.18, .18)]
        if kind == "lotus":
            for j, (m, R, z0, up) in enumerate(((9, .26, .05, .1), (8, .2, .07, .19), (6, .13, .09, .25))):
                for a in np.arange(m) / m * math.tau + j * .35: s_ = np.array((-math.sin(a), math.cos(a), 0)); o = np.array((math.cos(a), math.sin(a), 0)); v = np.linspace(0, 1, 5)[:, None]; mid_ = o * (.05 + (R - .05) * v ** .8) + UP * (z0 + up * v ** 1.7); wd = .075 * np.sin(np.clip(v * 2.7 + .35, 0, math.pi)); put_(np.stack([mid_ - s_ * wd, mid_ + o * .012, mid_ + s_ * wd], 1).reshape(-1, 3), grid(5, 3), 1, np.repeat(v[:, 0], 3) * .8)
        else:
            m, a0 = (4, math.pi / 4) if kind == "box" else (6, 0.); R = w * (1.414 if m == 4 else 1.1); ring_([(R * .9, .05), (R * .93, .05 + h * .25), (R * .97, .05 + h * .6), (R, .05 + h)], m, 1, a0); a = np.arange(m) / m * math.tau + a0
            for q in a: bar((R * .92 * math.cos(q), R * .92 * math.sin(q), .03), (R * 1.03 * math.cos(q), R * 1.03 * math.sin(q), .07 + h), .009)
            for z0, R0 in ((.055, .91), (.05 + h * .5, .965), (.055 + h, 1.02)): pts = np.stack([R * R0 * np.cos(a), R * R0 * np.sin(a), 0 * a + z0], 1); [bar(pts[j], pts[(j + 1) % m], .008) for j in range(m)]
        mesh(f"light {i}", np.concatenate(V), np.concatenate(F), mat, False, None, {"paper": np.concatenate(P_), "high": np.concatenate(H)}, c)
    return c

# ---------------------------------------------------------------- the treasury, and the tea house whose eave we sit under
def treasury(name, w=44., d=26., seed=0):
    """The great hall where the rice tax is counted. Stone foot, two floors, a roof larger than both, gold along its ridge. Front faces -y, 38 m high."""
    b, k = Build(), Works(seed + 4); b.pitch = .56; T = (.045, .042, .062); stonebase(k, w + 9, d + 9, -1., 3.2, .2, size=1.2); k.box((0, 0, 3.1), (w + 9.4, d + 9.4, .35), "#77717a", kind="stone"); z = 3.3; tier(k, w, d, z, 8., 4.4, .8, 3., seed, deck=2.2, low=.14); arms(k, w, d, z + 7.9, .95, 2, 2.2, LACQ, 1.25); b.roof((0, 0, z + 9.7), w, d, 3.1, 4., w / 2 * .86, T, .94, 1.4, .32); z += 12.2
    tier(k, w * .82, d * .78, z, 6.4, 4., .85, 3., seed + 1, deck=1.7, low=.2); arms(k, w * .82, d * .78, z + 6.3, .95, 3, 2., LACQ, 1.2); b.fish = 3.1; b.bells = 1.8; b.roof((0, 0, z + 8.6), w * .82, d * .78, 12.6, 5., None, T, .5, 2.1, .36); rz = z + 21.2; W2 = w * .82 / 2 + 5 - (d * .39 + 5) * .51
    for s_, h in ((.95, .3), (.72, .62), (.5, .94)): k.box((0, 0, rz + h * 1.3), (W2 * 2 + .5, s_, .36), GILT, kind="metal")
    k.stamp(*BALL, np.column_stack([np.linspace(-W2, W2, 23), np.full(23, -.62), np.full(23, rz + .8)]), (.62, .2, .62), "#e8b64a", kind="metal")
    for e in (-1, 1): k.path(bend_(np.array([(e * W2, 0, rz + .4), (e * (W2 + 1.1), 0, rz + 1.1), (e * (W2 + 1.5), 0, rz + 2.6)]), 9), .42, GILT, 8, r1=.1, kind="metal"); [add(k, "lamp_red", (x, e * (d / 2 + 3.1), 12.6), 0., 2.6) for x in np.linspace(-w * .54, w * .54, 13)]
    gable(b, k, (0, -d * .39 - 3.4, z + 9.6), 0., 13., 5.6, 6., T, GILT); n = 9; [k.box((x, -d / 2 - 2.4, 12.1), (.09, .1, 1.5), GILT, kind="metal") for x in np.linspace(-6, 6, n)]; k.box((0, -d / 2 - 2.6, 12.2), (7.2, .22, 2.), INK, kind="lacquer"); write(k, "大蔵", (0, -d / 2 - 2.76, 12.2), 1.6, GILT, 0., "metal", down=False); stairs(k, np.array([(0, -d / 2 - 11., 0.), (0, -d / 2 - 4.4, 3.3)]), 14., "#77717a"); return fuse(name, [b.done(name + " roofs", None), k.done(name + " body")])
def teahouse(name, W_=13., D=13., seed=0):
    """Three tall floors of guest rooms standing with their feet in the canal. Front faces -y; z = 0 is the water. Its eave is at 18."""
    b, k = Build(), Works(seed + 21); r = np.random.default_rng(seed + 5); b.pitch = .33; y0 = -D / 2; H = (4.9, 4.9, 4.6); z = 3.; n = 6; g = W_ / n; X = (np.arange(n) + .5) * g - W_ / 2; lights = []
    for x in np.linspace(-W_ / 2 + .4, W_ / 2 - .4, 5): masonry(k, np.stack([[(x - .62, y0 - .3, q), (x + .62, y0 - .3, q)] for q in (-1.2, 1.4)]), .7, .1, "#5d5860", int(x * 3) % 9); k.box((x, y0 + 1., .2), (1.3, 2.5, 2.6), "#5d5860", kind="stone"); k.pole((x, y0 - .3, 1.4), (x, y0 - .3, 3.), .2, CEDAR, .18, 10); k.pole((x, y0 - 1.7, -1.4), (x, y0 - 1.7, 2.9), .15, OLD, .13, 9)
    for fl, h in enumerate(H):
        deep = (2.3, 1.45, 1.45)[fl]; k.beam((-W_ / 2 - .3, y0 - deep / 2, z - .1), (W_ / 2 + .3, y0 - deep / 2, z - .1), deep + .1, .1, "#6d5238", kind="planks"); k.beam((-W_ / 2 - .5, y0 - deep, z - .2), (W_ / 2 + .5, y0 - deep, z - .2), .2, .3, CEDAR); k.beam(np.column_stack([np.linspace(-W_ / 2, W_ / 2, 2 * n + 1), np.full(2 * n + 1, y0 + .4), np.full(2 * n + 1, z - .24)]), np.column_stack([np.linspace(-W_ / 2, W_ / 2, 2 * n + 1), np.full(2 * n + 1, y0 - deep - .25), np.full(2 * n + 1, z - .24)]), .13, .2, CEDAR); k.box((0, y0 + 4.4, z + h / 2), (W_ - .2, 7.6, h), SMOKED, kind="planks")
        rail_(k, [(-W_ / 2 - .3, y0 - deep + .06, z), (W_ / 2 + .3, y0 - deep + .06, z)], .92, LACQ, 2.35, BRONZE, .62); [rail_(k, [(e * (W_ / 2 + .3), y0 - deep + .06, z), (e * (W_ / 2 + .3), y0, z)], .92, LACQ, 1.4, BRONZE, .62) for e in (-1, 1)]; P = np.column_stack([np.linspace(-W_ / 2, W_ / 2, n + 1), np.full(n + 1, y0), np.full(n + 1, z)]); k.pole(P, P + UP * h, .11, CEDAR, .1, 4); [k.beam((-W_ / 2 - .2, y0, z + q), (W_ / 2 + .2, y0, z + q), .19, t, CEDAR, kind="wood") for q, t in ((.02, .16), (h * .7, .16), (h - .2, .28))]
        for i in range(n):
            w_ = Wall(k, (X[i], y0, z), (1, 0, 0), (0, -1, 0)); q = r.random(); hh = h * .7
            w_.box(0, h * .84, g * .92, h * .2, .04, "#8d7a68", -.02, kind="plaster"); [w_.up(np.linspace(-.4, .4, 9) * g, h * .75, h * .93, .02, .02, CEDAR, .04)]
            if (i + fl) % 3 == 1: room(w_, g * .95, hh, 3.2, r, None, 1.3); lights.append((X[i], y0 + 1.3, z + 1.9)); (blind(w_, g * .9, hh * r.uniform(.15, .4), r, hh, .1) if q < .6 else None)
            else: shoji(w_, g * .95, hh, r, 3.2 if q < .85 else .1, .6 * (q > .5) * r.random(), 3, 6, CEDAR)
            if fl and r.random() < .3: washing(k, (X[i] - g * .4, y0 - deep + .1, z + 1.02), (X[i] + g * .4, y0 - deep + .1, z + 1.02), r, .75, tints=("#a5341f", "#23407a", "#d8cfbd"))
        z += h; o_ = y0 - deep
        if fl < 2: pent(k, W_ + .6, z - .75, y0, deep + .95, .62, "#2b2840"); L_ = np.arange(-W_ / 2 + .9, W_ / 2, 1.75); [add(k, ("lamp_red", "lamp_tea", "lamp_red", "lamp_amber")[j % 4], (x, y0 - deep - .7, z - .84), 0., r.uniform(.95, 1.1)) for j, x in enumerate(L_)]
    for e in (-1, 1):                                                                      # end walls: lime and timber, a lattice window on each floor
        for fl, zz in enumerate((3., 7.9, 12.8)): w_ = Wall(k, (e * W_ / 2, .3, zz), (0, e, 0), (e, 0, 0)); w_.box(0, 2.4, D - .6, 4.8, .12, "#8d7a68", 0., kind="plaster"); w_.box(0, .7, D - .5, 1.4, .16, SMOKED, 0., kind="planks"); w_.up(np.linspace(-D / 2 + .3, D / 2 - .3, 7), 0, 4.7, .16, .12, CEDAR, .07); w_.along(-D / 2 + .3, D / 2 - .3, np.array((1.45, 3.4, 4.5)), .12, .16, CEDAR, .08); w2 = Wall(k, (e * (W_ / 2 + .09), -D * .22, zz + 1.5), (0, e, 0), (e, 0, 0)); lattice(w2, 2.6, 1.8, r, 2.4)
    for i in (1, 3, 5): x = X[i]; add(k, "table", (x, y0 - 1.25, 2.98), 0., .95); add(k, "teaset", (x + .15, y0 - 1.2, 3.3), .5); [add(k, "cushion", (x + e * .82, y0 - 1.25, 2.98), 0., .7) for e in (-1, 1)]
    for o, a, L, D_, yaw in sides(W_ + 4.3, D + 4.3):                                      # under the great eave: a valance of dyed cloth, and lanterns all round
        w_ = Wall(k, o * D_ + UP * (z - .12), a, o); m = int(2 * L / .82); [curtain(Wall(k, w_.p(-L + 2 * L * (i + .5) / m, 0), a, o), .84, .62, r, 0., ("#1d2f66", "#1d2f66", "#8f2a22")[i % 3], "", 0., n=1) for i in range(m)]; [write(k, "月", w_.p(-L + 2 * L * (i + .5) / m, -.3, .05), .36, "#d9cfba", yaw, "cloth") for i in range(m) if i % 3 != 2]
        L2 = L - .3; j_ = np.linspace(-L2, L2, int(2 * L2 / 1.55) + 1); [add(k, ("lamp_red", "lamp_tea", "lamp_red")[j % 3], w_.p(x, -.12, .22), 0., 1.05, j % 3) for j, x in enumerate(j_)]; k.path([w_.p(-L, -.1, .22), w_.p(L, -.1, .22)], .03, INK, 5)
    for fl, zz in enumerate((7.9, 12.8)): add(k, "table", (X[4], y0 - .8, zz), 0., .72); add(k, "teaset", (X[4], y0 - .78, zz + .24), .3); add(k, "cushion", (X[4] + .7, y0 - .8, zz), 0., .62); add(k, "andon", (X[2], y0 - .5, zz), 0., 1.1)
    top = b.roof((0, 0, z - .1), W_, D, 5.2, 2.55, None, (.036, .033, .05), .5, .55, .16); signboard(Wall(k, (0, y0, 0), (1, 0, 0), (0, -1, 0)), "月見亭", 0, 12.4, .95, 1.9)
    return fuse(name, [b.done(name + " roof", None), k.done(name + " body")]), lights, top
