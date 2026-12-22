# Somebody was here a moment ago: the bench under its red umbrella, tea still steaming, a letter half written, the pier and the boat.
from mathutils import Matrix
gz = lambda x, y: float(ground.at(x, y))
def lie(x, y, h=0.): return np.stack([np.asarray(x, float), np.asarray(y, float), np.asarray(ground.at(np.asarray(x, float), np.asarray(y, float)), float) + h], -1)
def turn(a): return np.array([math.cos(a), math.sin(a), 0.])

def felt(k, w, d, z, tint="#c3271b", over=.24, seed=0):
    """A felt rug laid over a bench: flat on top, falling in soft folds on every side, with a gold line woven near its hem."""
    u, v = np.meshgrid(np.linspace(-1, 1, 91), np.linspace(-1, 1, 61)); W, D = w / 2 + over, d / 2 + over; x, y = u * W, v * D
    ox, oy = np.maximum(abs(x) - w / 2, 0), np.maximum(abs(y) - d / 2, 0); drop = np.maximum(ox, oy); r_ = .028; fold = np.sin(x * 17 + 1.3 * np.sin(y * 5)) * (oy > 0) + np.sin(y * 19 + seed) * (ox > 0)
    X = np.clip(x, -w / 2, w / 2) + np.sign(x) * np.minimum(ox, r_) + np.sign(x) * (ox > 0) * fold * .011 * np.clip(ox / over, 0, 1) * 1.6; Y = np.clip(y, -d / 2, d / 2) + np.sign(y) * np.minimum(oy, r_) + np.sign(y) * (oy > 0) * fold * .011 * np.clip(oy / over, 0, 1) * 1.6
    Z = z - np.maximum(drop - r_ * .6, 0) + .003 * np.asarray(fbm2(x * 6, y * 6, 3, seed)); hem = (abs(drop - over * .8) < .012) & (drop > 0)
    k.sheet(np.stack([X, Y, Z], -1), np.where(hem[..., None], C_("#e0b24a"), C_(tint)).reshape(-1, 3), kind="cloth")

def paper_crane(k, at, s=.12, yaw=0.):
    """One folded paper crane."""
    q = lambda *p: np.array(p) * s @ np.array([[math.cos(yaw), math.sin(yaw), 0], [-math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]]) + at
    for P in ([q(-.2, 0, .12), q(.2, 0, .12), q(0, 0, .42)], [q(-.2, 0, .12), q(0, .06, 0), q(.2, 0, .12)], [q(-.2, 0, .12), q(0, -.06, 0), q(.2, 0, .12)], [q(0, .03, .3), q(.12, .1, .2), q(-.08, .95, .62)], [q(0, .03, .3), q(-.12, .1, .2), q(-.08, .95, .62)],
              [q(0, -.03, .3), q(.12, -.1, .2), q(-.08, -.95, .62)], [q(0, -.03, .3), q(-.12, -.1, .2), q(-.08, -.95, .62)], [q(.12, .03, .14), q(.12, -.03, .14), q(.62, 0, .72)], [q(.6, .012, .72), q(.6, -.012, .72), q(.8, 0, .56)], [q(-.12, .03, .14), q(-.12, -.03, .14), q(-.78, 0, .7)]):
        k.sheet(np.array([[P[0], P[1]], [P[2], P[2]]]), "#fbf3ea", soft=False, kind="paper")

def home_bench():
    x, y, yaw = 4.55, 9.75, -.2; at = np.array((x, y, gz(x, y))); k = Twn(21); r = k.r
    with k.here(at, yaw):
        for a in (-1, 1):
            for b in (-1, 1): th_beam(k, (a * .86, b * .36, -.06), (a * .82, b * .34, .37), .075, .075, "#6d4426", .008)
            th_beam(k, (a * .83, -.38, .2), (a * .83, .38, .2), .04, .06, "#6d4426", .005)
        th_beam(k, (-.83, 0, .2), (.83, 0, .2), .04, .06, "#6d4426", .005); k.box([(0, y_, .385) for y_ in np.linspace(-.37, .37, 5)], (1.86, .172, .035), "#8a5a34", kind="planks"); felt(k, 1.9, .92, .412)
        # tea: a black tray, an iron pot on its stand, two bowls, sweets on a leaf
        k.box((-.42, -.05, .43), (.52, .36, .016), "#17110f", kind="lacquer"); [k.beam(a, b, .014, .03, "#17110f", kind="lacquer") for a, b in (((-.68, -.23, .44), (-.16, -.23, .44)), ((-.68, .13, .44), (-.16, .13, .44)), ((-.68, -.23, .44), (-.68, .13, .44)), ((-.16, -.23, .44), (-.16, .13, .44)))]
        k.set("bt_kettle", (-.55, .02, .438), .6, .62)
        for q, (u, v) in enumerate(((-.32, -.12), (-.26, .04))):
            th_lathe(k, [(0, 0), (.026, 0), (.028, .008), (.045, .028), (.05, .06), (.0475, .061), (.041, .03), (0, .016)], (u, v, .44), ("#7a4a3a", "#4d6b66")[q], 26, "glaze"); th_lathe(k, [(0, 0), (.0445, 0)], (u, v, .488), "#8fae3e", 22, "gloss"); twn_steam(k, (u, v, .5), .42, .1, .55, "#fff4e4")
        th_lathe(k, [(0, 0), (.05, 0), (.085, .016), (.086, .02), (.05, .008), (0, .006)], (-.52, -.16, .439), "#3e6b78", 28, "glaze")
        for q, c in enumerate(("#f2a7b6", "#f7efe0", "#9fbf62")): k.blob((-.555 + .035 * q, -.16 + .008 * (q % 2), .468), (.034, .034, .03), c, kind="gloss")
        # the letter, a brush across the ink stone, a crane folded from the first draft
        th_box(k, (.28, -.08, .4245), (.3, .4, .0022), "#f7ecd4", .12, kind="paper", bev=.0006); th_box(k, (.28, -.02, .43), (.3, .22, .003), "#f3e6ca", .12, kind="paper", bev=.0006)
        for c in range(6): k.box((.17 + .042 * c + .02, -.21 + .012 * (c % 2), .4262), (.008, .1 + .02 * (c % 3), .0008), "#1b1613", .12, kind="paint")
        th_box(k, (.6, .02, .434), (.12, .19, .028), "#1c1f24", -.1, bev=.007, kind="stone"); th_box(k, (.6, .045, .4485), (.088, .1, .002), "#05060a", -.1, kind="gloss", bev=.0008); th_rod(k, [(.55, -.14, .45), (.67, .14, .457)], .0062, "#a7803f", 8); th_lathe(k, [(0, 0), (.0065, .01), (.007, .03), (.004, .044), (0, .046)], (.55, -.145, .443), "#1b1512", 10, "cloth", tilt=1.4, yaw=-.4)
        paper_crane(k, np.array((.12, .22, .424)), .15, .7); th_stone(k, (.4, .1, .443), (.07, .05, .036), "#6a7074", .4, .9, 6, .05, 4)
        # a straw hat and a scarf left at the end
        k.set("strawhat", (.78, -.2, .43), .4, .9)
        k.set("bt_cushion", (0., .3, .418), .1, .9)
        # sandals on a flat stone in front
        th_stone(k, (-.1, -.92, .02), (.86, .5, .16), "#8a8a80", .08, .3, 11, .05, 8); k.set("twn_sandals", (-.1, -.9, .1), .05, .9)
    k.done("Bench with tea")
    p = lie(5.55, 10.75); o = Works(22); add(o, "parasol", (0, 0, 0), .3, 1.12); o.done("Red umbrella", at=p - UP * .1, yaw=.2).rotation_euler = (.11, .16, .2)

def plaque():
    """The picture of the maker, as a votive board under a small shingled roof."""
    x, y, yaw = 4.28, 7.2, -.42; at = np.array((x, y, gz(x, y))); w = 1.28; h = w * 863 / 1220; k = Twn(23)
    with k.here(at, yaw):
        for e in (-1, 1):
            X = e * (w / 2 + .15); th_stone(k, (X, 0, .02), (.27, .26, .22), "#85867c", .2, .3, 8, .06, 30 + e); th_beam(k, (X, 0, .04), (X, 0, 1.92), .085, .085, "#6b4327", .012); th_beam(k, (X, -.24, 1.86), (X, .24, 1.86), .05, .07, "#5b3820", .007)
            th_box(k, (X, 0, .17), (.096, .096, .05), "#8a6a34", bev=.003, kind="metal")
        for z in (.56, 1.78): th_beam(k, (-w / 2 - .3, 0, z), (w / 2 + .3, 0, z), .055, .085, "#5b3820", .009)
        c = np.linspace(-w / 2, w / 2, 7); k.box(np.column_stack([(c[1:] + c[:-1]) / 2, 0 * c[1:] + .02, 0 * c[1:] + 1.17]), (w / 6 - .004, .022, 1.14), "#9a6f47", kind="planks")
        for (a, b, ww, hh) in ((0, 1.17 + h / 2 + .035, w + .12, .05), (0, 1.17 - h / 2 - .035, w + .12, .05)): th_box(k, (a, -.022, b), (ww, .04, hh), "#3a2115", bev=.006, kind="lacquer")
        for s in (-1, 1): th_box(k, (s * (w / 2 + .035), -.022, 1.17), (.05, .04, h + .07), "#3a2115", bev=.006, kind="lacquer"); [th_box(k, (s * (w / 2 + .035), -.044, 1.17 + t * (h / 2 + .035)), (.07, .006, .07), "#d1a24a", bev=.002, kind="metal") for t in (-1, 1)]
        for s, a in ((-1, 0.), (1, math.pi)):
            with k.here((0, s * .36, 1.92), a): S_ = twn_slope(.36, .2, w / 2 + .42, hollow=.05, sag_=.01, seed=3 + s, uneven=.004); twn_shakes(k, S_, "#8d6e55", .1, .11, .38, .16); twn_under(k, S_, 1., "#5b3820", .2, .03, True)
        th_cane(k, (-w / 2 - .47, 0, 2.15), (w / 2 + .47, 0, 2.15), .024, "#b49a58", .021)
        # small bells and wish papers tied along the lower rail
        for i, x_ in enumerate(np.linspace(-w / 2 + .06, w / 2 - .06, 7)):
            c_ = ("#c9281c", "#f4ead6", "#e6b34a", "#f2b7c4")[i % 4]; k.path([(x_, -.03, .53), (x_ + .004, -.036, .48)], .003, "#c9281c", 5, kind="rope"); th_box(k, (x_ + .004, -.036, .42 - .008 * (i % 3)), (.034, .003, .1), c_, .1 * (-1) ** i, kind="paper", bev=.0006)
    k.done("Plaque under its roof"); f = turn(yaw - math.pi / 2); picture("bio-0", "bio-0.webp", at + UP * 1.17 + f * .012, yaw, w, glow=.16, frame=None)

def pier():
    """Planks worn silver, posts with rope round them, and everything a fisherman leaves lying."""
    A, B = np.array((3.05, 10.5, .56)), np.array((1.55, 18.6, .56)); d = (B - A) / np.linalg.norm(B - A); e = np.array((d[1], -d[0], 0.)); L = np.linalg.norm(B - A); yaw = math.atan2(d[1], d[0]); k = Twn(24); r = k.r
    n = 44; t = (np.arange(n) + .5) / n * L; w = np.full(n, L / n - .012); jut = r.uniform(-.05, .05, (n, 2)); C = A + d * t[:, None] + e * ((jut[:, :1] + jut[:, 1:]) / 2) + UP * r.normal(0, .004, (n, 1))
    k.box(C, np.column_stack([w, 1.34 + jut[:, 0] - jut[:, 1], np.full(n, .045)]), np.array(C_("#9a8a78")) * r.uniform(.7, 1.15, (n, 1)), yaw + r.normal(0, .006, n), kind="planks")
    for s in (-1, 1): th_beam(k, A + e * s * .5 - UP * .1, B + e * s * .5 - UP * .1, .1, .15, "#5c4630", .01); [k.blob(C[i] + e * s * .5 + UP * .024, (.014, .014, .008), IRON, kind="metal") for i in range(n)]
    for i, u in enumerate(np.linspace(.4, L - .15, 6)):
        for s in (-1, 1):
            p = A + d * u + e * s * .74; high = (.52, .3, .75, .3, .55, .95)[i] + (.1 if s > 0 else 0); th_pole(k, p - UP * 2.6, p + UP * high, .078, "#4d3b2a", .07, "bark", .003, 12); th_lathe(k, [(0, 0), (.082, 0), (.086, .012), (.05, .045), (0, .055)], p + UP * high, "#6c8a78", 14, "metal")
            if (i + (s > 0)) % 2: q = np.linspace(0, math.tau * 4, 90); k.path(p + np.stack([np.cos(q) * .088, np.sin(q) * .088, .12 + q * .0042], 1), .0125, "#c9ab6c", 6, kind="rope")
        th_beam(k, A + d * u - e * .8 - UP * .2, A + d * u + e * .8 - UP * .2, .09, .12, "#4d3b2a", .008)
    P = lambda a, b, h=0.: A + d * a + e * b + UP * (.025 + h)
    # a lamp that nobody has put out yet, on the last post
    p = P(L - .15, .74, .95 + .1); th_tube(k, p + np.stack([np.linspace(0, .0, 3) * 0, 0 * np.zeros(3), np.linspace(-.02, .62, 3)], 1), .022, IRON, 8, "metal"); g = np.linspace(0, math.pi * .62, 14); th_tube(k, p + UP * .6 - e * (.2 * (1 - np.cos(g)))[:, None] + UP * (.12 * np.sin(g))[:, None], .013, IRON, 7, "metal"); q = p + UP * .69 - e * .26
    k.set("bt_lamp_white", q, .3, 1.05, 2, swing=.05); k.lamp(q - UP * .25, 40., "#ffb765", .12)
    # rod in its rest, bucket, creel, net over the rail, coat and hat on a peg, coil, crab trap, a book face down
    k.set("rod", P(L - .5, .4, .02), yaw + .5, 1.); k.set("bucket", P(L - 1.05, .36), .4, 1., 1); k.set("creel", P(L - 1.5, .42), 1.1, 1., 1); k.set("bt_tackle", P(L - 1.15, -.35), yaw + .2, 1., 1); k.set("coil", P(3.6, -.42), .4, 1., 2); k.set("bt_float2", P(2.7, .5), .2, 1.); k.set("eeltraps", P(2.1, -.38), yaw, .8, 1); k.set("bt_glassfloats", P(4.7, .46), .5, .9, 1)
    k.set("landingnet", P(5.2, -.42), yaw + .1, .8, 1); k.set("bt_mino", P(.42, .74, .42) + e * -.13, yaw + math.pi / 2, .78, 1); k.set("bt_kasa", P(.42, .74, .72), .4, 1., 1)
    a, b = P(L * .48, -.74, .7), P(L * .78, -.74, .25); netted(k, np.stack([np.stack([a + (b - a) * u + UP * (-.16 * math.sin(u * math.pi)) - UP * v * .62 + e * (-.05 * math.sin(v * 2.4)) for u in np.linspace(0, 1, 26)]) for v in np.linspace(0, 1, 14)]), .06, "#8d9a80")
    for u in np.linspace(.05, .95, 9): k.blob(a + (b - a) * u + UP * (-.16 * math.sin(u * math.pi)) - UP * .03, (.05, .05, .035), "#a5673a", kind="wood")
    k.done("Pier")
    # the boat, loaded with cut branches of blossom, on a slack line
    boat = sampan("Boat home", 4, True, "flowers"); boat.location = (.75, 20.9, .02); boat.rotation_euler = (0, 0, .5)
    for a_, amp, sp in ((0, .012, 1.1), (1, .009, .83)): boat.driver_add("rotation_euler", a_).driver.expression = f"{amp}*sin(frame/24*{sp})"
    boat.driver_add("location", 2).driver.expression = ".02+.018*sin(frame/24*.95)"
    m = Works(25); th_twist(m, sag(P(L - .15, -.74, .45), np.array((-.9, 20.1, .62)), .34, 22), .016, "#c9ab6c"); m.done("Mooring line")

def stone_things():
    """The path up from where we stand, the old lantern still lit, a basin with a ladle, stones along the cut bank."""
    k = Works(26); r = k.r; S_ = np.array([(1.55, 3.3), (2.05, 4.35), (2.75, 5.3), (3.1, 6.45), (3.05, 7.65), (3.35, 8.75), (2.95, 9.75)])
    for i, (x, y) in enumerate(S_): th_stone(k, lie(x, y, .035), (r.uniform(.62, .84), r.uniform(.46, .62), .16), "#8b8b80", r.uniform(-.6, .6), .32, 11, .05, i)
    x, y = 6.75, 13.2; toro(k, lie(x, y, -.05), 1.12, 6.); k.done("Stepping stones and lantern"); glowball("Lantern still lit", lie(6.75, 13.2, 1.62) + (-.32, -.42, 0), 34, "#ffb060", .12)
    k = Works(27); c = lie(7.1, 8.3)
    th_stone(k, c + UP * .24, (.74, .66, .56), "#7c7f78", .5, .5, 14, .06, 40); th_lathe(k, [(0, -.12), (.2, -.09), (.235, .0), (.25, .012), (.22, .02)], c + UP * .52, "#6c706a", 30, "stone"); th_lathe(k, [(0, 0), (.232, 0)], c + UP * .505, "#2f6f74", 30, "gloss")
    th_cane(k, c + (-.36, -.05, .56), c + (.38, .06, .56), .014, "#b9a05c"); th_lathe(k, [(0, 0), (.045, 0), (.048, .07), (.043, .07), (.04, .008), (0, .008)], c + (-.02, .0, .575), "#b9a05c", 20, "bamboo"); th_cane(k, c + (.02, .03, .61), c + (.5, .3, .74), .009, "#b9a05c")
    for i in range(46):
        a = r.uniform(0, 1); x, y = r.uniform(.6, 9.5), r.uniform(1.5, 17.); s_ = float(ab_shore(x, y))
        if -.5 < s_ < 1.15: s = r.uniform(.14, .62) ** 1.1; th_stone(k, lie(x, y, s * .06), (s * 1.3, s, s * .62), r.choice(["#7d7f78", "#6a6f6e", "#94907f"]), r.uniform(0, 6), .55, 8, .09, i)
    k.done("Basin and shore stones")

def spring():
    """Grass with flowers in it, irises at the water, and pink drifts of petals under the tree."""
    r = np.random.default_rng(28); near_path = lambda x, y: np.min([np.hypot(x - a, y - b) for a, b in ((1.55, 3.3), (2.05, 4.35), (2.75, 5.3), (3.1, 6.45), (3.05, 7.65), (3.35, 8.75), (2.95, 9.75))], 0)
    busy = lambda x, y: (near_path(x, y) < .5) | ((abs(x - 4.55) < 1.15) & (abs(y - 9.75) < .75)) | (np.hypot(x - 4.28, y - 7.2) < .22) | (np.hypot(x - AB_TREE[0], y - AB_TREE[1]) < 1.9) | (np.hypot(x - 7.1, y - 8.3) < .55)
    ok = lambda x, y: (ab_shore(x, y) > 1.12) & ~busy(x, y)
    carpet("Bank", ground, 'meadow', seed=9, box=(.4, 11.5, 1.2, 14.5), density=1.6, ok=ok, step=.055, litter=None, tip="#a9c052", root="#33502a")
    carpet("Bank we land on", ground, 'meadow', seed=12, box=(-6.5, 13., -13., 1.4), density=.8, ok=ok, step=.075, tip="#a9c052", root="#33502a")
    x, y = scatter(1500, (-6., 13., -12.5, 1.5), lambda x, y: (ab_shore(x, y) > -.4) & (ab_shore(x, y) < .8) & (fbm2(x / 1.4, y / 1.4, 3, 8) > -.02), 75); grow("Irises where we land", lie(x[:240], y[:240], -.06), plants("iris", 3, 8), ["#6d4be0", "#8f6cf4", "#f2ecff"], "#35602f", size=(.6, 1.), seed=76)
    x, y = scatter(900, (-5., 12., -12., 1.5), ok, 77); grow("Flowers where we land", lie(x[:320], y[:320], -.02), plants("clover", 3, 7), ["#fff6ea", "#ffd0dc", "#ffe27a"], "#3a5a2a", size=(.9, 1.6), seed=78)
    carpet("Bank behind", ground, 'meadow', seed=10, box=(1.5, 24., 14.5, 34.), density=.55, ok=ok, cover=False, tip="#a3b954", root="#33502a")
    for kind, n, box, size, tip in (("weed", 120, (.6, 14, 1.5, 24), (.6, 1.), ["#8f7cf2", "#b79cf6", "#f4ecff"]), ("clover", 380, (.6, 16, 1.2, 26), (.9, 1.5), ["#fff6ea", "#ffd0dc", "#ffe27a"]), ("lily", 0, (0, 1, 0, 1), (1, 1), ["#ffffff"])):
        if n: x, y = scatter(n * 3, box, ok, 60 + n); x, y = x[:n], y[:n]; grow("Bank " + kind, lie(x, y, -.02), plants(kind, 3, 7), tip, "#3a5a2a", size=size, seed=n)
    x, y = scatter(900, (-.5, 12., 1., 20.), lambda x, y: (ab_shore(x, y) > -.55) & (ab_shore(x, y) < .75) & (fbm2(x / 1.4, y / 1.4, 3, 8) > .02) & (np.hypot(x - 2.9, y - 10.6) > 1.2), 71); grow("Irises at the water", lie(x[:260], y[:260], -.06), plants("iris", 3, 8), ["#6d4be0", "#8f6cf4", "#f2ecff"], "#35602f", size=(.7, 1.1), seed=72)
    # what the tree has let fall
    lying = bit("petal", material("Blossom lying", lambda t: surface(t, inst(t, "tip") * (.8 + .4 * rnd(t)), .6, spec=.2, through=.35)), .021); n = 5200 if QUICK else 15000
    x = AB_TREE[0] - .4 + r.normal(0, 5.6, n); y = AB_TREE[1] - 3.4 + r.normal(0, 7.2, n); q = (ab_shore(x, y) > 1.) & (fbm2(x / .8, y / .8, 3, 77) > -.16 + .012 * np.hypot(x - AB_TREE[0], y - AB_TREE[1])); x, y = x[q], y[q]
    c = np.array([C_(h) for h in ("#ffe3e6", "#ffc9d4", "#fff4f0")])[r.integers(0, 3, len(x))]; stand("Petals on the grass", lie(x, y, .03), lying, r.uniform(0, 6.28, len(x)), r.uniform(.7, 1.3, len(x)), tilt=np.column_stack([r.normal(0, .5, (len(x), 2)), 0 * x]), tip=c, root=c)
    drifting("Blossom falling", 900 if QUICK else 2100, bit("petal", mote_("Blossom in the air"), .026), (-1.0, .55, -.62), box=(34, 40, 14), tints=[C_("#ffe6ea"), C_("#ffccd8"), C_("#fff6f2")], size=(.7, 1.35), wobble=.6, spin=2.4, near=(1.4, 3.2), seed=14, floor=0., ahead=.42)

def white_bird(name, at, yaw, s=1., bow=0.):
    """A crane at the water's edge: white body, black tail plumes, black throat, a red cap."""
    k = Works(7); a = np.linspace(0, math.tau, 25); u = np.linspace(0, 1, 16); mid = np.stack([-.34 + .66 * u, 0 * u, .92 + .1 * np.sin(u * 2.6) - .05 * u], 1); R = np.r_[.02, .055, .09, .122, .145, .16, .168, .17, .168, .16, .148, .13, .108, .082, .055, .03]
    k.sheet(np.stack([mid + np.stack([0 * R, np.cos(q) * R * .82, np.sin(q) * R], 1) for q in a], 1), "#fbf9f4", kind="cloth")
    n0 = mid[-1]; neck = bend_(np.array([n0, n0 + (.1, 0, .12), n0 + (.12, 0, .32), n0 + (.06, 0, .5), n0 + (.16, 0, .6)]) if not bow else np.array([n0, n0 + (.17, 0, .02), n0 + (.34, 0, -.2), n0 + (.4, 0, -.52), n0 + (.5, 0, -.72)]), 26); v = np.linspace(0, 1, 26)
    k.tube(neck, .042 - .02 * v, "#fbf9f4", 12, kind="cloth"); k.tube(neck[7:22], .0385 - .016 * v[7:22], "#17161a", 12, kind="cloth"); hd = neck[-1]; d = neck[-1] - neck[-3]; d /= np.linalg.norm(d); f = turn(0) if not bow else d
    k.blob(hd + f * .02, (.085, .055, .06), "#fbf9f4", kind="cloth"); k.blob(hd + f * .015 + UP * .024, (.05, .04, .022), "#d1281e", kind="cloth"); k.pole(hd + f * .045, hd + f * .21 - UP * .02, .012, "#6f7a63", .002, 7, kind="gloss")
    for i in range(16): q = (i / 15 - .5); k.path(bend_(np.array([mid[3] + (0, q * .14, .06), mid[1] + (-.08, q * .2, .03), mid[0] + (-.16 - .03 * (i % 3), q * .22, -.14 - .05 * abs(q))]), 9), .017, "#19181c", 5, r1=.004, kind="cloth")
    for s_ in (-1, 1): hip = np.array((-.03, s_ * .055, .82)); kn = hip + (.03, 0, -.38); ft = kn + (-.02 + .06 * s_, 0, -.5); k.pole(hip, kn, .016, "#2a2b2a", .011, 7, kind="gloss"); k.pole(kn, ft, .011, "#2a2b2a", .009, 7, kind="gloss"); k.blob(kn, .017, "#2a2b2a", kind="gloss")
    o = k.done(name, at=at, yaw=yaw); o.scale = (s,) * 3; return o
def birds_home():
    white_bird("Crane drinking", (-6.9, 33.0, -.03), 2.6, 1.15, 1.); white_bird("Crane watching", (-5.3, 33.5, -.02), -2.7, 1.2); white_bird("Crane far out", (-8.2, 34.4, -.05), .5, 1.1)
    birds("Cranes over the lake", 5, (-62, 210, 34), 74., 7.5, 2.3, "vee", color="#fbf7f2", dark="#26242a", beat=1.5, spread=5., lap=80)
    birds("Swallows by the cherry", 9, (4, 30, 9), 250., 9., .34, "flock", color="#2a2f45", dark="#11131d", beat=6., spread=7., lap=22)

home_bench(); plaque(); pier(); stone_things(); said("home"); spring(); birds_home(); said("spring")
