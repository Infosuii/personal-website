# What the road gang left standing: the red lamp, a barrier, a saw in its cut, a ladder, and the post that sends people round.
KIT.update(cys_warn=bt_lamp("止", "#ff2410", "#ff9a5a", R=.19, h=.54, ribs=14, ink="#170607", band="#120909", glow=4.4, shape=2.9))
WARN = pt(-1.24, -4.1, 1.25)

def zigzag(k, at, s=1., yaw=0., tint="#f6f1e4"):
    """Folded white paper, as it hangs from a rope that must not be crossed."""
    at = np.asarray(at, float); d = xy(yaw); x, z = 0., 0.; w, h = .05 * s, .072 * s
    for i in range(4):
        e = (-1) ** i; a = np.array([[x - w, z], [x + w, z]]); b = a + (e * w * .62, -h)
        P = np.array([[at + d * p[0] + UP * p[1] + xy(yaw - 1.57) * (.012 * s * (j + (i % 2)) - .01) for p in q] for j, q in enumerate((a, b))])
        k.sheet(P, tint, soft=False, kind="paper"); x, z = x + e * w * 1.45, z - h * .93

def trestle(k, at, yaw, seed=0):
    r = np.random.default_rng(seed)
    with k.here(at, yaw):
        for e in (-.3, .3):
            for s in (-1, 1):
                th_pole(k, (e, s * .47, -.03), (e + r.normal(0, .02), -s * .2, 1.27 + r.uniform(-.05, .06)), .036, r.choice(["#7a5a3c", "#6a4c33"]), .028, "bark", .006)
            th_lash(k, (e, 0, .9), (0, .47, -.9), (0, -.47, -.9), .036, ROPE, .0085, 5)
        for s in (-1, 1): th_pole(k, (-.5, s * .335, .27), (.5, s * .335, .29), .024, "#7d6043", .02, "bark", .01); [th_lash(k, (e, s * .34, .27), (1, 0, 0), (0, -s * .47, .9), .027, ROPE, .006, 3) for e in (-.3, .3)]
        for s in (-1, 1): th_stone(k, (r.uniform(-.2, .2), s * .54, .07), (.32, .24, .2), "#6f736d", r.uniform(0, 3), .45, 8, .07, seed + s)

def barrier():
    k = Twn(75); r = k.r; a, b = pt(-2.62, -3.86), pt(2.02, -3.5); d = (b - a) / np.linalg.norm(b - a); yaw = math.atan2(d[1], d[0]); L = np.linalg.norm(b - a)
    for i, t in enumerate((.1, .87)): trestle(k, a + (b - a) * t, yaw, 5 + i)
    # one long bamboo in the crotches, banded white and vermilion
    A, B_ = a + UP * 1.005, b + UP * 1.0; P = A + (B_ - A) * np.linspace(0, 1, 60)[:, None] - UP * (.045 * np.sin(np.linspace(0, math.pi, 60)))[:, None]
    th_tube(k, P, np.linspace(.047, .04, 60), "#b59b57", 12, "bamboo")
    for i, t in enumerate(np.linspace(.03, .97, 17)):
        c = np.linspace(t - .021, t + .021, 5); Q = np.stack([np.interp(c, np.linspace(0, 1, 60), P[:, j]) for j in range(3)], 1); th_tube(k, Q, .0492 - .006 * t, ("#c5281b", "#efe6d2")[i % 2], 14, "paint", cap=0.)
    # the rope below it, laid by hand, with its papers
    for (p, q, drop) in ((.1, .46, .1), (.46, .87, .13)):
        R = sag(a + (b - a) * p + UP * .66, a + (b - a) * q + UP * .66, drop, 24); th_twist(k, R, .0125, "#cfae6c")
        for u in (.2, .5, .8): c = R[int(u * 23)]; zigzag(k, c - UP * .015, 1.02, yaw); th_strips(k, np.stack([np.linspace(c - UP * .01 + d * x, c - UP * .19 + d * x * 1.5, 5) for x in (-.09, -.082, -.075, .075, .082, .09)]), .006, "#d9bb74")
    m = a + (b - a) * .46
    th_pole(k, m - UP * .02 + xy(yaw + 1.57) * .05, m + UP * 1.02 + xy(yaw + 1.57) * .05, .03, "#6f5137", .026, "bark")
    # closed: the painted board
    with k.here(a + (b - a) * .455 + xy(yaw - 1.57) * .085, yaw):
        twn_board(k, "通行止", w=.84, h=.31, tint="#a3271a", ink="#fff2d8", roof=False, at=(0, 0, .5))
        for e in (-1, 1): th_twist(k, np.linspace((e * .33, .0, .84), (e * .33, .075, 1.03), 5), .007, ROPE)
    k.done("Barrier")

def red_lamp():
    k = Twn(76); c = WARN * (1, 1, 0) + UP * RZ; top = c + UP * 2.32
    for i in range(3):
        a = math.pi / 2 + i * math.tau / 3; f = c + xy(a) * .74 - UP * .03; e = top + (top - f) / np.linalg.norm(top - f) * .2; th_pole(k, f, e, .029, "#7a5b3d", .02, "bark", .005)
        th_stone(k, c + xy(a) * .8 + UP * .05, (.22, .17, .14), "#6b706b", a, .5, 7, .08, 60 + i)
    for i in range(3): th_lash(k, top - UP * .01 * i, xy(i * 2.1) * .32 + UP, xy(i * 2.1 + 2.1) * .32 + UP, .035, ROPE, .008, 3)
    th_twist(k, np.linspace(top - UP * .02, WARN + UP * .37, 24), .0065, "#cfae6c"); th_ring = np.linspace(0, 5.2, 20)
    th_tube(k, WARN + UP * .33 + np.stack([np.sin(th_ring) * .022, 0 * th_ring, np.cos(th_ring) * .022], 1), .0045, IRON, 5, "metal")
    k.set("cys_warn", WARN + UP * .315, .12, 1., 3, swing=.05); add(k, "bt_kasa", top + UP * .3, .4, 1.25)
    k.done("Red lamp on three poles")

def signpost():
    k = Twn(77); at = np.array((1.2, -2.62)); z = .0; toward = .36
    with k.here(pt(*at, z)):
        th_stone(k, (0, 0, .04), (.56, .54, .3), "#7c7d72", .2, .28, 11, .06, 5); [th_stone(k, (*p, .02), (s, s * .8, s * .6), "#666b66", s * 9, .5, 7, .09, int(s * 100)) for p, s in (((.36, -.16), .24), ((-.33, -.2), .28), ((.1, -.4), .2), ((-.38, .16), .3))]
        th_beam(k, (0, 0, .06), (0, 0, 2.22), .17, .17, "#604129", .022); th_lathe(k, [(0, 0), (.15, 0), (.155, .03), (.03, .16), (0, .2)], (0, 0, 2.22), "#4d6f63", 4, "metal", yaw=math.pi / 4)
        for h in (.42, 2.1): th_box(k, (0, 0, h), (.182, .182, .035), IRON, kind="metal")
        th_text(k, "右迂回路", (0, -.0875, 1.17), .165, "#f5e6bd", "paint", down=True)
        # to the bridge
        O = [(-.5, -.135), (.44, -.135), (.66, 0), (.44, .135), (-.5, .135)]
        with k.here((0, 0, 1.79), toward):
            th_cut(k, O, .045, "#8a6440", at=(.3, -.12, 0), bev=.008); th_cut(k, np.array(O) * (.95, .84), .012, "#efe0b8", kind="paint", at=(.295, -.146, 0), bev=.003)
            th_word(k, "迂回", (.12, -.156, 0), .2, "#17120f", "paint")
            for A, B_ in (((.36, 0), (.76, 0)), ((.66, .06), (.76, 0)), ((.66, -.06), (.76, 0))): k.beam((A[0], -.155, A[1]), (B_[0], -.155, B_[1]), .006, .026, "#b5261a", kind="paint")
            for x in (-.13, .13): k.blob((x, -.158, .0), (.022, .014, .022), IRON, kind="metal")
        # the old way, closed: its board is older, greener and has a red paper strip across it
        with k.here((0, 0, 1.42), .1):
            th_cut(k, np.array(O) * (-.78, .82), .04, "#5a4a34", at=(-.26, -.11, 0), bev=.008); th_word(k, "旧道", (-.3, -.134, 0), .15, "#cfc09a", "paint"); k.beam((-.52, -.139, -.07), (-.06, -.139, .07), .004, .045, "#b5261a", kind="paper")
        # its own lamp, the first of the line that leads away
        t = np.linspace(0, math.pi, 22); th_tube(k, np.stack([-.08 - .16 * (1 - np.cos(t)), 0 * t - .02, 2.08 + .1 * np.sin(t)], 1), .009, IRON, 7, "metal"); k.set("cys_dry", (-.4, -.02, 2.08), .4, .92, 2, swing=.06); k.lamp((-.4, -.1, 1.87), 30., "#ffb060", .12)
        th_twist(k, ring_loop((0, 0, .98), .128, 25), .017, "#cfae6c"); [zigzag(k, (x, -.128, .97), .62) for x in (-.05, .05)]
    k.done("Signpost at the fork")

def sawyers():
    """Work broken off for the night: the cut started, wedges in it, a ladder against the bark, rounds and tools on the stones."""
    k = Twn(78); r = k.r; u = shaft_u; X, N = shaft_skin, shaft_normals; m = X.shape[1]; ang = np.linspace(-1.45, math.tau - 1.45, m)
    i = np.searchsorted(u, 2.45); j = np.flatnonzero((ang > -.05) & (ang < 2.0)); P, V = X[i, j], N[i, j]
    for s, w, tint in ((0, .02, "#070504"), (-1, .045, "#d69a55"), (1, .05, "#c98a49")): k.sheet(np.stack([P + V * (.055 if s else .075) + AX * (s * .03 - w), P + V * (.09 if s else .08) + AX * s * .03, P + V * (.05 if s else .075) + AX * (s * .03 + w)], 1), tint, kind="wood")
    q = j[int(len(j) * .52)]; c, n = X[i, q], N[i, q]; side = np.cross(AX, n)
    with k.here(c + n * .1 - side * .2, math.atan2(-side[1], -side[0]), 0.):
        gp_blade(k, 1.05, .3, 40, .5, at=(-.2, 0, .16), yaw=0., pitch=-.42)
    for a in (.36, .66, .8): p = X[i, j[int(len(j) * a)]]; v = N[i, j[int(len(j) * a)]]; k.beam(p - v * .05, p + v * .2, .075, .034, "#a8adb0", kind="metal")
    D = r.normal(0, 1, (620, 2)) * (.16, .5); p = c + D[:, :1] * AX + D[:, 1:] * side; p = p + n * (.03 + .12 * np.exp(-(D[:, 1:] / .45) ** 2)); k.box(p, r.uniform(.008, .05, (620, 3)), np.array(C_("#f2c987")) * r.uniform(.6, 1.1, (620, 1)), r.uniform(0, 3, 620), kind="wood")
    # ladder
    foot, head = pt(.02, -2.78, .0), pt(-.3, -.62, 4.35); d = (head - foot) / np.linalg.norm(head - foot); e = np.cross(d, UP); e /= np.linalg.norm(e)
    for s in (-1, 1): th_pole(k, foot + e * s * .25, head + e * s * .19, .036, "#a58455", .027, "bamboo", .003)
    for t in np.linspace(.07, .95, 13):
        c = foot + (head - foot) * t; w = .25 - .06 * t + .05; th_pole(k, c - e * w, c + e * w, .021, "#9a7848", .02, "bamboo", .004)
        for s in (-1, 1): th_lash(k, c + e * s * (w - .05), d, e, .032, ROPE, .0055, 3)
    th_twist(k, sag(head - d * .3 - e * .2, pt(-.95, 1.2, 4.3), .12, 14), .012, ROPE)
    # rounds sawn off the first limb, the axe left standing in one
    for i, (x, y, R, h) in enumerate(((-2.42, -4.78, .3, .42), (-2.02, -4.42, .22, .3), (-1.98, -4.95, .2, .15))):
        a = np.linspace(0, math.tau, 41); f = 1 + .05 * np.sin(a * 5 + i) + .03 * np.sin(a * 11); f[-1] = f[0]; ring_ = np.stack([np.cos(a) * R * f, np.sin(a) * R * f], 1); c = pt(x, y)
        k.sheet(np.stack([c + np.column_stack([ring_ * s, 0 * a + z]) for z, s in ((-.02, 1.08), (.05, 1.02), (h * .5, 1.), (h - .025, 1.01), (h, .97))]), "#6d4a33", kind="bark"); th_grain(k, c + np.column_stack([ring_ * .97, 0 * a + h]), "#e2b06d")
    bt_axe(k, pt(-2.44, -4.8, .42), .5); bt_coil(k, pt(-2.62, -4.25, .012), .2, 6, 3, .013, "#cfae6c", None, 4)
    gp_curls(k, pt(-2.2, -5.0, .012), 34, .42, "#e4b87a", .05, 3); gp_chips(k, pt(-2.15, -4.7, .012), 160, .55, "#e6b673", .05, 5)
    for i, (x, y, a) in enumerate(((-1.95, -3.25, .4), (-2.2, -3.05, .9))): th_pole(k, pt(x, y, .05), pt(x + math.cos(a) * 1.25, y + math.sin(a) * .5, .42), .02, "#50555a", .016, "metal", .0)
    k.done("Sawyers' things")

barrier()
red_lamp()
signpost()
sawyers()
said("The road gang")
