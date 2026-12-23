# Beyond the last street: flooded paddies that hold the sky, wooded hills, farmhouses with a light on, and a shore with a shape of its own.
TOWN = 212.                                                                              # how far the streets reach from the water
edge_ = lambda x, y: np.abs(np.asarray(x, float) - mid(y)) - half(y)
def coast(x):
    """How far out the land goes. Straight in front of the town, then bays and headlands."""
    a = np.abs(np.asarray(x, float)); k = ss(250, 420, a); return MOUTH + k * (fbm2(x / 260. + 3.1, a * 0 + 1.7, 4, 5) * 210 + 34 * np.sin(x / 74.) + 90 * ss(500, 900, a))
def lie(x, y):
    """The height of the ground outside the town: flat where rice grows, then hills."""
    a = np.abs(x); u = edge_(x, y); hill = ss(560, 1050, a + fbm2(x / 170., y / 170., 4, 9) * 260) + .7 * ss(.62, 1., fbm2(x / 210. + 7, y / 210., 3, 4) + ss(260, 640, a) * .62)
    z = QUAY - .5 + hill * (34 + 62 * fbm2(x / 210., y / 210., 5, 2).clip(-.35, 1)); out = coast(x) - y; z = np.where(out < 46, -2.4 + (z + 2.4) * ss(-6, 46, out), z); return np.where(u < TOWN + 8, np.minimum(z, QUAY - .4) - 4.2 * (1 - ss(TOWN - 14, TOWN + 8, u)), z)
def soil_(t):
    P, up = where_(t); g, f = noise(t, P, .03, 5, .6), noise(t, P, .6, 5, .66); c = mix(t, g, (.03, .034, .03), (.075, .07, .05)) * (.6 + .8 * f); return pbr(t, c, .82, f * .05, spec=.25)
def fields():
    r = np.random.default_rng(31); g = Land((-1500, 1500, -900, 900), 26. if QUICK else 13., lie); g.build("Outskirts", material("Field soil", soil_))
    # paddies: strips along the contour, each a sheet of still water with a low bank round it
    V_, F_, K_ = [], [], []; n = 0
    for e in (-1, 1):
        for i in range(34):
            u0 = TOWN + 12 + i * 17.5; y = -560. + r.uniform(0, 30)
            while y < 700:
                L = r.uniform(26, 58); c = np.array([(u0, y), (u0 + 16.4, y), (u0 + 16.4, y + L - 1.3), (u0, y + L - 1.3)]); y += L; w = lambda q: np.column_stack([mid(q[:, 1]) + e * (half(np.clip(q[:, 1], -400, 268)) + q[:, 0] + fbm2(q[:, 0] / 130., q[:, 1] / 130., 3, 12) * 46), q[:, 1] + fbm2(q[:, 0] / 150. + 4, q[:, 1] / 150., 3, 13) * 40]); q = w(c)
                if (coast(q[:, 0]) - q[:, 1]).min() < 60 or r.random() < .1: continue
                h = lie(q[:, 0], q[:, 1])
                if h.max() - h.min() > .7 or h.max() > 12: continue
                m = 5; a, b = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, m)); p = w(np.column_stack([(c[0, 0] + a * 16.4).ravel(), (c[0, 1] + b * (L - 1.3)).ravel()])); V_.append(np.column_stack([p, np.full(m * m, h.max() + .22)])); f = grid(m, m); F_.append((f[:, ::-1] if e < 0 else f) + n); n += m * m; K_.append(np.full(m * m, r.random()))
    def paddy_(t):
        """Water a hand deep. Some fields are bare mirrors, some are full of young rice in rows."""
        P, up = where_(t); k = attr(t, "k", out="Fac"); s = noise(t, P, .9, 3, .6); rows = smooth(t, .3, .6, ((P.split()[0] * .55 + P.split()[1] * 2.6 + s * 1.4).sin() * .5 + .5)); rice = smooth(t, .42, .5, k) * (.35 + .65 * rows) * smooth(t, .3, .55, s); c = mix(t, rice, (.012, .012, .02), (.05, .085, .035)); return pbr(t, c, mix(t, rice, .035, .7), noise(t, P, 1.6, 3, .5) * .004 + rice * .03, spec=.6)
    if n: mesh("Paddies", np.concatenate(V_), np.concatenate(F_), material("Paddy", paddy_), False, None, {"k": np.concatenate(K_)})
    # woods on the hills and along the shore, a few pines on the banks between the fields
    def wood(x, y): a = np.abs(x); u, h, o = edge_(x, y), lie(x, y), coast(x) - y; return np.where((u > TOWN + 14) & (o > 12), ss(3, 12, h) + .8 * (o < 74) * (h > .5) + .05 * (u < 560) + .8 * (u < TOWN + 40) * (fbm2(x / 50., y / 50., 3, 8) > .12), 0.)
    x, y = scatter(4200 if QUICK else 21000, (-1100, 1100, -520, 760), wood, 77); at = np.column_stack([x, y, lie(x, y) - .4]); k = r.random(len(at)) < .82
    for j, (kind, q) in enumerate((("matsu", at[k]), ("sugi", at[~k]))): stand("Outer " + kind, q, treecol(kind, "far", 3, 7 + j), yaw=r.uniform(0, 6.28, len(q)), size=r.uniform(.42, .8, len(q)), seed=j)
    # farmhouses among the paddies, each with somebody still up
    x, y = scatter(90, (-900, 900, -480, 420), lambda x, y: (edge_(x, y) > TOWN + 30) & (lie(x, y) < 5) & (coast(x) - y > 70), 41); p = np.column_stack([x, y, lie(x, y) + .1]); near = np.argsort(np.hypot(x - 200, y + 100) + r.uniform(0, 240, len(x)))[:58]; p = p[near]
    stand("Farms", p, town, yaw=r.uniform(0, 6.28, len(p)), size=r.uniform(.85, 1.1, len(p)), kind=r.integers(0, 12, len(p)))
    q = np.concatenate([p + np.column_stack([r.normal(0, 9, len(p)), r.normal(0, 9, len(p)), np.zeros(len(p))]) for _ in range(3)]); q[:, 2] = lie(q[:, 0], q[:, 1]) - .2; stand("Farm trees", q, treecol("matsu", "far", 3, 7), yaw=r.uniform(0, 6.28, len(q)), size=r.uniform(.6, 1., len(q)), seed=5)
    said("fields", len(V_), "paddies", len(at), "trees", len(p), "farms")
fields()
