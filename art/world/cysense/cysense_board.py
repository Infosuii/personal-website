# The roofed board at the fork: two sheets kept dry, a lantern at each post, and what people leave underneath.
# Local places: x along the board to the viewer's right, y into it, z up from the road.
BOARD = pt(3.55, -5.4); pitch = -.4
across = xy(pitch); front = xy(pitch - math.pi / 2)
def by_board(x, y, z=0.): return BOARD + across * x - front * y + UP * z
def under(x, y): p = by_board(x, y); return float(bank.at(p[0], p[1])) - RZ
BRONZE = "#9a6b34"
SHEETS = ((-.39, 1.96, 1.307), (1.03, .6, 1.304)); MID = 1.27
KIT.update(cys_dry=bt_lamp("", "#ff9440", "#ffe2a8", R=.145, h=.4, ribs=12, band="#1d120d", glow=3.4, shape=2.7))

def ring_loop(at, r, n=17): a = np.linspace(0, math.tau, n); return np.asarray(at, float) + np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a], 1)

def rain_doll(k, at, s=1.):
    """The little cloth doll hung out to make the rain stop."""
    a = np.linspace(0, math.tau, 25); q = np.linspace(0, 1, 9); R = np.r_[.012, .034, .036, .02, .03, .044, .058, .07, .078] * s; z = np.r_[0, -.012, -.036, -.066, -.082, -.1, -.13, -.16, -.182] * s
    f = 1 + .13 * np.sin(a * 7)[None] * ss(.35, 1., q)[:, None]
    P = np.asarray(at, float) + np.stack([np.cos(a)[None] * R[:, None] * f, np.sin(a)[None] * R[:, None] * f, np.broadcast_to(z[:, None], (9, 25))], -1)
    k.sheet(P, "#f2ead8", kind="cloth"); at = np.asarray(at, float)
    k.path(ring_loop(at - UP * .066 * s, .022 * s), .0035 * s, "#b3241c", 4, kind="rope"); k.path([at + UP * .13, at], .0022, "#b3241c", 4, kind="rope")

def notice():
    k = Twn(71); r = k.r
    POST, RAIL, PLANK, DARK = "#573620", "#442b1a", "#75563a", "#2c1c12"
    with k.here(BOARD, pitch):
        feet = {-1: .0, 1: max(under(1.52, 0.), -.1)}
        for e in (-1, 1):
            x, z = e * 1.52, feet[e]
            th_stone(k, (x, 0, z + .06), (.46, .44, .34), "#85847a", .1 * e, .16, 10, .05, 8 + e)
            th_beam(k, (x, 0, z + .16), (x, 0, 2.09), .15, .15, POST, .02)
            k.box([(x + s * .079, y, z + .32) for s in (-1, 1) for y in (-.05, .05)], (.012, .03, .03), BRONZE, kind="metal")
            for h in (.27, .37): th_box(k, (x, 0, z + h), (.166, .166, .028), IRON, kind="metal")
            # the arm that carries the roof, its struts, and the pegs that hold it
            th_beam(k, (x, -.62, 2.0), (x, .62, 2.0), .084, .115, POST, .012)
            for s in (-1, 1):
                th_beam(k, (x, s * .07, 1.64), (x, s * .45, 1.955), .058, .07, RAIL, .008)
                th_box(k, (x, s * .625, 2.0), (.09, .012, .12), "#d9d0bb", kind="paint")
                th_box(k, (x + s * .056, 0, 1.985), (.03, .036, .05), "#9b7750")
            th_beam(k, (x, 0, 2.05), (x, 0, 2.36), .09, .09, RAIL, .01)
            b = under(e * 1.52, .95) if e > 0 else 0.
            th_beam(k, (x, .07, 1.34), (x, .98, b + .05), .085, .085, RAIL, .012); th_stone(k, (x, 1.0, b + .02), (.3, .3, .2), "#77766a", .4, .3, 7, .07, 28 + e)
        # purlins, ridge, rafters come with the slopes
        for y, z in ((-.5, 2.085), (.5, 2.085)): th_beam(k, (-1.98, y, z), (1.98, y, z), .075, .085, POST, .01)
        th_beam(k, (-2.0, 0, 2.365), (2.0, 0, 2.365), .08, .09, POST, .01)
        for s, yaw in ((-1, 0.), (1, math.pi)):
            with k.here((0, s * .8, 2.04), yaw):
                S_ = twn_slope(.8, .385, 2.03, hollow=.05, sag_=.02, seed=4 + s)
                twn_shakes(k, S_, "#8b7a66", wide=.13, e=.17, stones=.46, battens=.3); twn_under(k, S_, 1., RAIL, gap=.29, t=.042, every=True)
        for s in (-1, 1):
            k.slab([(x, s * .075, 2.482) for x in (-1.03, 1.03)], (2.08, 0, 0), (0, .19, -s * .085), (0, 0, .024), "#5b4836")
        th_cane(k, (-2.13, 0, 2.535), (2.13, 0, 2.535), .035, "#a58a4c", .03)
        for x in np.linspace(-1.7, 1.7, 6): th_tube(k, (x, 0, 2.475) + np.stack([0 * np.linspace(0, 9.6, 46) + np.linspace(-.016, .016, 46), np.cos(np.linspace(0, 9.6, 46)) * .062, np.sin(np.linspace(0, 9.6, 46)) * .072 + .02], 1), .0075, ROPE, 5, "rope")
        # frame, boards and rails
        n = 13; X = np.linspace(-1.42, 1.42, n + 1) + np.r_[0, r.uniform(-.03, .03, n - 1), 0]; c, w = (X[1:] + X[:-1]) / 2, np.diff(X) - .007
        k.box(np.column_stack([c, r.uniform(-.004, .004, n), 0 * c + 1.235]), np.column_stack([w, 0 * c + .03, 0 * c + 1.5]), np.array(C_(PLANK)) * r.uniform(.72, 1.15, (n, 1)), kind="planks")
        for z in (.72, 1.75): th_beam(k, (-1.42, .04, z), (1.42, .04, z), .05, .07, RAIL, .006)
        for z, h in ((.545, .11), (1.955, .1)): th_beam(k, (-1.45, -.025, z), (1.45, -.025, z), .1, h, RAIL, .014)
        for x, w_ in ((-1.42, .075), (1.42, .075), (.66, .036)): th_beam(k, (x, -.032, .59), (x, -.032, 1.915), w_, .07, RAIL, .009)
        for z in (.545, 1.955):
            for x in np.linspace(-1.3, 1.3, 9): k.blob((x, -.082, z), (.021, .013, .021), IRON, kind="metal")
        for x in (-1.42, 1.42):
            for z in (.545, 1.955):
                th_box(k, (x, -.08, z), (.12, .009, .13), BRONZE, bev=.003, kind="metal"); [k.blob((x + a * .04, -.088, z + b * .045), .011, "#d9b36a", kind="metal") for a in (-1, 1) for b in (-1, 1)]
        # each sheet is pasted on heavy paper, its corners lifting a little; brass pins and a loop of red cord
        with k.indoors():
            for d, w, h in SHEETS:
                u, v = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(1, -1, 19)); curl = (abs(u) ** 9 * abs(v) ** 9) * .018 + .003 * np.sin(u * 5 + v * 3)
                k.sheet(np.stack([d + u * (w / 2 + .035), -.053 - curl, MID + v * (h / 2 + .035)], -1), "#eadcbb", kind="paper")
                for a in (-1, 1):
                    for b in (-1, 1): th_lathe(k, [(.0, -.012), (.011, -.01), (.0135, 0.), (.009, .005), (.0, .008)], (d + a * (w / 2 + .012), -.092, MID + b * (h / 2 + .012)), "#e2b65e", 12, "metal", tilt=math.pi / 2)
        # the ledge: ink stone, brush, a tin of pins, folded slips under a pebble
        th_box(k, (0, -.17, .5), (2.88, .25, .03), "#6b4c30", bev=.006)
        for x in (-1.25, -.42, .42, 1.25): th_cut(k, [(0, 0), (.2, 0), (.2, -.03), (.03, -.2), (0, -.2)], .035, RAIL, at=(x, -.05, .485), yaw=-math.pi / 2)
        th_box(k, (-1.2, -.18, .527), (.11, .075, .022), "#15181c", bev=.006, kind="stone"); th_rod(k, [(-1.1, -.2, .528), (-.93, -.165, .53)], .0055, "#b58a4a", 7)
        th_lathe(k, [(0, 0), (.032, 0), (.034, .035), (.03, .036), (.028, .006), (0, .006)], (-.8, -.2, .516), "#b8902f", 18, "metal")
        for i, (x, a) in enumerate(((.95, .1), (1.1, -.22), (.98, .3))): th_box(k, (x, -.18, .519 + i * .004), (.16, .08, .004), ("#efe3c6", "#e7d3b0", "#d8e2d8")[i], a, kind="paper", bev=.001)
        th_stone(k, (1.0, -.18, .543), (.07, .05, .036), "#6c7378", .3, .9, 6, .06, 3)
        rain_doll(k, (.662, -.47, 1.93)); rain_doll(k, (.82, -.485, 1.955), .8)
        # lanterns in front of the posts
        for x, y in ((-1.68, -.5), (1.5, -.5)):
            k.path([(x, y, 2.05), (x, y, 1.965)], .004, IRON, 5, kind="metal"); k.set("cys_dry", (x, y, 1.97), .3 * x, 1., 1, swing=.06); k.lamp((x, y - .03, 1.76), 26., "#ffb060", .13)
        # along the foot: a barrel of umbrellas anyone may borrow, and a basket of dry straw sandals
        k.set("umbrellabarrel", (-2.2, .42, 0.), 2.2, .82, 2)
    k.done("Roofed board")
    for i, (d, w, h) in enumerate(SHEETS): picture("cysense-" + str(i), f"cysense-{i}.webp", by_board(d, -.082, MID), pitch, w, glow=.3, frame=None)
    # dry light under the roof, so the sheets read from the road
    spot("Under the eaves", by_board(-.2, -1.5, 2.35), by_board(-.05, 0, 1.15), 34, "#ffd9a6", .5, 74).visible_glossy = False

def verge():
    """Stone lids over the gutter, then moss, ferns and hostas up to the board's feet."""
    k = Works(73)
    for i, y in enumerate((-7.62, -7.03, -6.42, -5.83, -5.3)):
        th_stone(k, road(3.08, y, .0), (.92, .56, .15), "#7b7d74", .03 * (-1) ** i, .16, 11, .035, 40 + i)
    r = k.r; P = np.column_stack([r.uniform(3.35, 5.9, 60), r.uniform(-7.2, -4.1, 60)]); s = r.uniform(.05, .24, 60) ** 1.2
    for (x, y), z in zip(P, s): th_stone(k, (x, y, float(bank.at(x, y)) + z * .12), (z * 1.4, z, z * .7), r.choice(["#6d7168", "#575e5c", "#807f70"]), r.uniform(0, 6), .5, 6, .09, int(r.integers(1, 99)))
    k.done("Gutter lids and verge stones")
    ok = lambda x, y: (x - rx(y) > 3.52) & (x < edge(y) - .1)
    carpet("Verge", bank, 'moss', seed=5, box=(3.1, 6.3, -8.4, -3.9), density=1.5, ok=ok, step=.05, tip="#7f9a45", root="#26351c")
    r = np.random.default_rng(6)
    for kind, n, lo, hi, tip, root in (("fern", 26, .55, .95, "#5f8a3c", "#1c2f18"), ("hosta", 9, .5, .8, "#6c9356", "#1d3420"), ("hydrangea", 4, .55, .8, "#6f86d8", "#22381f")):
        x, y = scatter(n * 5, (3.15, 6.2, -8.2, -3.9), lambda x, y: ok(x, y) & (np.hypot(x - 3.6, y + 5.4) > .75), 12 + n); x, y = x[:n], y[:n]
        if len(x): grow("Verge " + kind, bank.points(x, y, -.02), plants(kind, 3, 4), tip, root, size=(lo, hi), seed=n)

notice()
verge()
said("The roofed board")
