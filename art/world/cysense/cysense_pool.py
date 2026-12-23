# The gorge below the falls: a tarn between its walls, a gate standing in the water before the falling water, and the small things people carry down to such a place.
# The camera comes up out of this water (joins.py, dive) and climbs beside the falls to the red bridge.
TARN = -45.06                                                                                  # level with the churn under the falls
SHORE = np.array([(15.6, -16.5, 9.5), (20., -25., 14.), (27.5, -37., 17.5), (37., -50., 19.5), (47., -64., 20.), (57., -79., 17.), (66., -93., 11.)], float)      # its middle line and half its width

def tarn_edge(x, y):
    """How far outside the water a place lies, in metres; negative on the water."""
    x, y = np.asarray(x, float), np.asarray(y, float); best = np.full(np.broadcast(x, y).shape, 1e9)
    for a, b in zip(SHORE, SHORE[1:]):
        d = b[:2] - a[:2]; u = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1); best = np.minimum(best, np.hypot(x - a[0] - d[0] * u, y - a[1] - d[1] * u) - (a[2] + (b[2] - a[2]) * u))
    return best + fbm2(x / 9., y / 9., 4, 61) * 7.
def basin(x, y, z):
    """Presses the tarn into the floor of the valley: rock all round it, higher where the walls are."""
    d = tarn_edge(x, y); bed = TARN - 4.2 * ss(0., -7., d) - .35 + fbm2(x / 3.1, y / 3.1, 4, 62) * .9
    ledge_ = np.floor(d / 3.4 + fbm2(x / 7., y / 7., 3, 64)) * 1.35; rim_ = TARN + .55 + ledge_ * .8 + (ridge3(x / 5.2, y / 5.2, 0 * x + .3, 4, 63) - .55) * 3.4 * ss(0., 5., d) + .15 * np.maximum(d, 0); shore = np.where(d < 0, bed, np.maximum(rim_, TARN + .3)); k = ss(30., 9., d); return z * (1 - k) + shore * k

import re
def borrow(path, *names):
    """Parts that another place already has, taken from its script by name."""
    text = open(f"{FORGE}/crew/{path}").read()
    for n in names: exec(re.search(rf"^(?:class|def) {n}\b.*?(?=^\S|\Z)", text, re.M | re.S).group(0), globals())
SMOKED, WARM, LACQ, BRONZE = "#211712", ["#ffae52", "#ff9438", "#ffc47c", "#ff7c34", "#ffb968"], globals().get("LACQ", "#a02c18"), globals().get("BRONZE", "#8a6a3a"); borrow("jane/jane_town.py", "pane_", "Wall", "shoji", "lattice"); SKINS["pane"] = material("Skin pane", pane_); KINDS.append("pane") if "pane" not in KINDS else None; borrow("jane/jane_make.py", "rail_")
def wallhall(name, W_=8.7, D=4.8, seed=0):
    """A small hall that hangs in a cliff: three bays of lit paper, a gallery round it on brackets, bark roof. Front faces -y; z = 0 is its floor."""
    b, k = Build(), Works(seed + 5); r = np.random.default_rng(seed); red, dark, raw = "#a02c18", "#2a1a12", "#6d5238"; n = 3; g = W_ / n; X = (np.arange(n) + .5) * g - W_ / 2; y0 = -D / 2; h = 3.3; out = 1.5
    k.beam((-W_ / 2 - out, y0 - out / 2, -.05), (W_ / 2 + out, y0 - out / 2, -.05), out + .1, .09, raw, kind="planks"); [k.beam((e * (W_ / 2 + out / 2), y0 - out, -.05), (e * (W_ / 2 + out / 2), D / 2, -.05), out, .09, raw, kind="planks") for e in (-1, 1)]; k.beam((-W_ / 2, 0, -.05), (W_ / 2, 0, -.05), D, .1, raw, kind="planks")
    x = np.linspace(-W_ / 2 - out, W_ / 2 + out, 15); k.beam(np.column_stack([x, 0 * x + D / 2, 0 * x - .2]), np.column_stack([x, 0 * x + y0 - out - .22, 0 * x - .2]), .12, .2, dark); [k.beam((-W_ / 2 - out - .3, y, -.4), (W_ / 2 + out + .3, y, -.4), .2, .26, dark) for y in (y0 - out + .1, y0 + .3, D / 2 - .5)]
    q = [(-W_ / 2 - out + .06, D / 2, 0), (-W_ / 2 - out + .06, y0 - out + .06, 0), (W_ / 2 + out - .06, y0 - out + .06, 0), (W_ / 2 + out - .06, D / 2, 0)]
    for A, B in zip(q, q[1:]): rail_(k, [A, B], .92, red, 1.7, "#c49a4a", .62)
    P = np.column_stack([np.linspace(-W_ / 2, W_ / 2, n + 1), np.full(n + 1, y0), np.zeros(n + 1)]); k.pole(P, P + UP * h, .13, red, .12, 12); [k.beam((-W_ / 2 - .25, y0, q_), (W_ / 2 + .25, y0, q_), .2, t, red if q_ > 1 else dark) for q_, t in ((.05, .16), (h * .76, .16), (h - .14, .26))]
    for i in range(n): w_ = Wall(k, (X[i], y0, 0), (1, 0, 0), (0, -1, 0)); w_.box(0, h * .87, g * .92, h * .2, .05, "#d9d0bc", -.02, kind="plaster"); shoji(w_, g * .94, h * .74, r, 3.4, .5 * (i == 1), 3, 6, dark)
    for e in (-1, 1): w_ = Wall(k, (e * W_ / 2, 0, 0), (0, e, 0), (e, 0, 0)); w_.box(0, h / 2, D, h, .1, "#d9d0bc", -.03, kind="plaster"); w_.box(0, .5, D, 1., .13, dark, 0., kind="planks"); w_.up(np.linspace(-D / 2, D / 2, 4), 0, h, .17, .14, red, .05); w_.along(-D / 2, D / 2, np.array((1.05, h * .76, h - .1)), .13, .16, red, .06); lattice(Wall(k, (e * (W_ / 2 + .1), -D * .16, 1.75), (0, e, 0), (e, 0, 0)), 1.5, 1.1, r, 2.6)
    k.box((0, .2, h / 2), (W_ - .3, D - .7, h - .1), "#3a2415", kind="planks"); top = b.roof((0, 0, h - .02), W_, D, 3.1, 2.5, None, (.075, .05, .034), .55, .62, .26); bell(k, (W_ / 2 + 2.1, y0 - 2.1, h - .5), .9); bell(k, (-W_ / 2 - 2.1, y0 - 2.1, h - .5), .9)
    return fuse(name, [b.done(name + " roof", None), k.done(name + " body")]), [(x_, y0 - out - .15, h - .75) for x_ in np.linspace(-W_ / 2 - out, W_ / 2 + out, 8)]
def cling(P, r):
    """The hall on the wall, the posts it stands on, and the stair people come up by."""
    m = P.shape[1] // 2; reach = lambda y, z: float(np.interp(z, *(P[int(np.argmin(np.abs(P[: int(len(P) * .82), m, 1] - y))), :, i] for i in (2, 0)))); F = TARN + 16.; y0 = -59.; back = max(reach(y, F + z) for y in (y0 - 3, y0, y0 + 3) for z in (0, 2.)); at = np.array((back + 1.9, y0, F)); o, hooks = wallhall("Hall in the cliff"); o.location = at; o.rotation_euler = (0, 0, math.pi / 2); turn = lambda p: at + np.array((-p[1], p[0], p[2])); gp_lamps("Lanterns of the hall in the cliff", [turn(p) for p in hooks], "amber", 1.15, 80.); glowball("Light from the hall in the cliff", turn((0, -3.6, 1.6)), 900., "#ffa04e", .5)
    k = Works(111); dark = "#3a2618"
    def foot(x, y, z):
        for q in np.arange(z, TARN - 1.4, -.25):
            if reach(y, q) > x: return q - .5
        return TARN - 1.4
    feet = {}
    for i, x in enumerate((at[0] - .7, at[0] + 1.7, at[0] + 3.75)):
        for j, y in enumerate(np.linspace(y0 - 5.4, y0 + 5.4, 5)): z = foot(x, y, F - .5); feet[i, j] = np.array((x, y, z)); k.pole((x, y, z), (x, y, F - .5), .2, "#7a4a2c" if i else dark, .17, 12)
    for i in range(3):
        for z in np.arange(F - 3.4, TARN, -3.1): k.beam((feet[i, 0][0], y0 - 5.8, z), (feet[i, 0][0], y0 + 5.8, z), .13, .24, dark)
    for j in range(5):
        for z in np.arange(F - 3.1, TARN, -3.1): k.beam((at[0] - 1.6, feet[0, j][1], z), (at[0] + 4.15, feet[0, j][1], z), .13, .22, dark); [k.box((at[0] + 4.05, feet[0, j][1], z + s_ * .02), (.12, .3, .1), "#c0301e") for s_ in (1,)]
    # the stair: two flights along the rock, on brackets, with a lamp at every fourth post
    lamps = []; n1, n2 = 40, 42; Y = np.r_[np.linspace(y0 - 7.5, y0 - 23., n1), np.linspace(y0 - 23., y0 - 6.2, n2)]; Z = np.r_[np.linspace(TARN + .5, TARN + 8., n1), np.linspace(TARN + 8., F, n2)]; X = np.array([max(reach(y, z + q) for q in (0., 1.2)) for y, z in zip(Y, Z)]); X[:n1] += 2.1; X[n1:] += .75; X = glide.iron(X[:, None], 5, 2)[:, 0]
    for lo_, hi_ in ((0, n1), (n1, n1 + n2)):
        C = np.column_stack([X, Y, Z])[lo_:hi_]; k.box(C, (1.25, .4, .06), "#6d5238", kind="planks")
        for e in (-.6, .6): k.beam(C[:-1] + (e, 0, -.12), C[1:] + (e, 0, -.12), .08, .26, dark)
        S_ = C[::5]; k.beam(S_ + (.6, 0, -.2), S_ + (.6, 0, 1.05), .09, .09, "#a02c18"); [k.beam(S_[:-1] + (.6, 0, h_), S_[1:] + (.6, 0, h_), .06, .07, "#a02c18") for h_ in (.5, 1.)]; k.beam(S_ + (.55, 0, -.2), S_ + (-1.1, 0, -1.5), .1, .13, dark); lamps += [p + np.array((.6, 0, 1.75)) for p in S_[::2]]; k.beam(S_[::2] + (.6, 0, 1.), S_[::2] + (.6, 0, 1.95), .05, .05, dark)
    k.done("Stair up the cliff"); gp_lamps("Lamps of the cliff stair", np.array(lamps) + (.12, 0, .1), "amber", .72, 45.)
def gorge():
    r = np.random.default_rng(404)
    # The west wall carries the old road; it turns into the corner behind the falls and meets the buttresses there.
    Y = np.linspace(-150., -22., 60); west = np.column_stack([edge(Y) + 6.2, Y]); turn = np.array([(16.6, -19.6), (12.9, -16.4), (10.6, -14.6), (10.8, -12.9), (13.2, -12.1), (16.8, -12.), (20.4, -12.6), (23.4, -11.6)]); path_ = np.vstack([west, turn]); top = lambda u: np.interp(u, np.linspace(0, 1, 400), np.interp(np.linspace(0, 1, 400), np.r_[np.linspace(0, .86, 60), np.linspace(.875, 1, len(turn))], np.r_[bank.at(edge(Y) - 1.2, Y) - .35, np.array([-6., -7., -7.4, -4.6, -1.3, -1.1, -1.1, -2.])]))
    _, P, N = cliff("West wall of the gorge", path_, TARN - 6., top, rock_cut, 520 if QUICK else 1150, 90 if QUICK else 210, 87, 1, (2.6, 21.), (.8, 4.4), (.6, 8.5), .6)
    q = P[:, 3:-2].reshape(-1, 3); n_ = N[:, 3:-2].reshape(-1, 3); flat_ = (n_[:, 2] > .5) & (q[:, 2] > TARN + 3); a = np.flatnonzero(flat_)
    # what holds on in the cracks: ferns by the water, small pines higher up, beards of moss under every step
    if len(a):
        p = q[r.choice(a, min(900 if QUICK else 2600, len(a)))]; grow("Ferns in the spray", p - UP * .12, bushes, ["#4f6e34", "#3f5a2c", "#6d7d38"], size=(.4, 1.35), seed=88)
        p = q[r.choice(a, 34)]; p = p[p[:, 2] > -34]; stand("Pines on the wall", p - UP * .4, pines, r.uniform(0, 6.28, len(p)), r.uniform(.14, .34, len(p)), tip=C_("#48623a"), root=C_("#122219"))
    steep_ = np.flatnonzero((n_[:, 2] < .1) & (q[:, 2] > TARN + 5)); p = q[r.choice(steep_, min(700 if QUICK else 1900, len(steep_)))]; m = n_[r.choice(steep_, 1)]; k = Works(89)
    for i in range(0, len(p), 1):
        l = r.uniform(.5, 2.6); w = r.uniform(.05, .16); d = np.array((r.normal(0, .06), r.normal(0, .06), -1.)); u = np.linspace(0, 1, 5)[:, None]; k.path(p[i] + d * l * u + np.array((.08, -.05, 0)), w, "#2f4220", 4, r1=.01, kind="wood")
    k.done("Beards of moss")
    cling(P, r)
    # the water: rain on all of it, white where the falls come down and in the tongues that run out from there
    s = .5 if QUICK else .26; x, y = np.meshgrid(np.arange(2., 82., s), np.arange(-108., -11., s)); d = tarn_edge(x, y); feet = np.array([(14.8, -17.9), (18.2, -17.9)]); near = np.min([np.hypot(x - a_, (y - b_) * .8) for a_, b_ in feet], 0); run = np.array((.5, -.86)); X, Y_ = x - 16.5, y + 18.; along = X * run[0] + Y_ * run[1]; over = X * run[1] - Y_ * run[0]; streak = fbm2(over / 1.5 + fbm2(x / 8, y / 8, 3, 5) * 4., along / 13., 4, 91); lace = fbm2(x / 1.1, y / 1.1, 4, 92)
    foam = np.clip(1.25 * np.exp(-near / 4.5) + ss(.02, .3, streak * .75 + lace * .25) * np.exp(-np.maximum(along, 0) / 26.) * .8 + ss(1.2, -.3, -d) * .35 * ss(-.05, .3, lace), 0, 1); heave = fbm2(x / 2.6, y / 2.6, 3, 93) * (.05 + .55 * np.exp(-near / 9.))
    skin("The tarn", np.stack([x, y, TARN + heave], -1), water("Water of the tarn", "#0b3336", .55, .8, (.35, -.6), .04, "#d3e6e2", glint=.35, rainfall=1.), {"foam": foam}, True)
    # boulders along the shore, split and rounded by floods, some of them standing in the water
    blocks = collection("Water-worn blocks")
    for i in range(6):
        V, F_ = ball_(26, 38); V = np.asarray(V); c_ = fbm3(*(V.T * 1.4), 4, 300 + i); e = ridge3(*(V.T * 2.6), 3, 320 + i); V = V * (1 + c_ * .8 + (e - .62) * .24)[:, None]; V[:, 2] *= .66; f_ = V @ np.array((.4, .3, .86)); V = V - np.maximum(f_ - .58, 0)[:, None] * np.array((.4, .3, .86)) * .8; mesh(f"0{i} block", V, F_, rock_cut, True, where=blocks)
    def drop(n, a, b, lo, hi, seed, sink):
        q = np.random.default_rng(seed); X, Y_ = scatter(n, (0, 80, -108, -12), lambda x, y: (tarn_edge(x, y) > a) & (tarn_edge(x, y) < b) & (np.hypot(x - 46, y + 66) > 7.) & (np.hypot(x - 35, y + 48) > 4.5), seed); size = q.uniform(0, 1, len(X)) ** 2.4 * (hi - lo) + lo; z = np.where(tarn_edge(X, Y_) < 0, TARN - size * .2, VALLEY.at(X, Y_)); return np.column_stack([X, Y_, z - size * sink]), size
    for name, (p, z_) in dict(shore=drop(620, -.6, 9., .3, 3.6, 95, .15), standing=drop(60, -7., -.5, .4, 2.3, 96, .1)).items():
        stand("Boulders, " + name, p, blocks, r.uniform(0, 6.28, len(p)), z_, tilt=r.normal(0, .2, (len(p), 3)))
        if name == "shore": big = p[z_ > 1.1] + UP * (z_[z_ > 1.1] * .5)[:, None]; grow("Ferns between the boulders", np.concatenate([p + np.column_stack([r.normal(0, 1, (len(p), 2)) * (z_ * .8)[:, None], 0 * z_]), big])[:900], bushes, ["#4f6e34", "#5d7a36", "#3a5428"], size=(.45, 1.3), seed=97)
    X, Y_ = scatter(420, (0, 90, -115, -12), lambda x, y: ss(6., 16., tarn_edge(x, y)) * (tarn_edge(x, y) < 40) * (x > np.interp(y, *path_.T[::-1]) + 3.), 98); stand("Firs of the gorge", VALLEY.points(X, Y_, -.5), greenfirs, size=r.uniform(.3, .95, len(X)), tip=C_("#2c4d38"), root=C_("#081b1b"))
    # the gate in the water, square to whoever looks at the falls through it, with a new straw rope
    G_ = np.array((35.4, -48.6, TARN)); yaw = math.atan2(-(16.5 - 46.), 48.); g = torii("Gate before the falls", 5.6, 5.9, "#c0301e"); g.location = G_; g.rotation_euler = (0, 0, yaw); right_, ahead_ = np.array((math.cos(yaw), math.sin(yaw), 0)), np.array((-math.sin(yaw), math.cos(yaw), 0)); k = Works(99); A, B = G_ - right_ * 2.75 + UP * 4.15 - ahead_ * .3, G_ + right_ * 2.75 + UP * 4.15 - ahead_ * .3; rope = sag(A, B, .42, 60); u = np.linspace(-1, 1, 60)
    th_twist(k, rope, .035 + .1 * (1 - u ** 2) ** .8, "#d9bd7c", 3, 3.2)
    for v in (-.62, -.22, .22, .62):                                                                 # paper zigzags and straw tassels
        c = rope[int((v + 1) / 2 * 59)] - UP * .1; w = .15
        for j in range(4): o_ = right_ * (.06 if j % 2 else -.06); k.sheet(np.array([[c + o_ - right_ * w / 2 - UP * j * .19, c + o_ + right_ * w / 2 - UP * j * .19], [c + o_ - right_ * w / 2 - UP * (j * .19 + .22) + ahead_ * .02 * j, c + o_ + right_ * w / 2 - UP * (j * .19 + .22) + ahead_ * .02 * j]]), "#f4f1e6", kind="paper")
    for v in (-.42, 0., .42):
        c = rope[int((v + 1) / 2 * 59)]
        for j in range(26): d = r.normal(0, .05, 3) * (1, 1, 0); k.path([c, c + d * .6 - UP * .25, c + d * 1.6 - UP * r.uniform(.5, .62)], .009, "#cdb06d", 3, r1=.004, kind="straw")
    k.done("Rope on the gate")
    # a lamp on either side of it on its own rock, a flat stone with what was brought, and a mooring post
    k = Works(100); at_ = [G_ - right_ * 4.7 - ahead_ * 1.1, G_ + right_ * 4.9 + ahead_ * .8, G_ + right_ * 10.4 + ahead_ * 6., G_ - right_ * 9.6 + ahead_ * 7.5]
    for i, p in enumerate(at_): toro(k, p + UP * (.5 + .12 * i), 1.02 + .1 * (i % 2), 10., "#77796f"); glowball(f"Lamp by the gate {i}", p + UP * 2.4, 260., "#ff9a4c", .16)
    k.done("Lamps by the gate"); stand("Rocks under the lamps", np.array(at_) - UP * .25, blocks, np.arange(4) * 1.7, np.full(4, 1.45), kind=np.arange(4) % 6)
    s_ = G_ + right_ * 3.1 - ahead_ * 5.2; k = Works(101); k.box(s_ + UP * .1, (2.3, 1.5, .5), "#6d7069", yaw, kind="stone"); k.box(s_ + UP * .38, (2.05, 1.25, .1), "#7f8279", yaw, kind="stone")
    for i, (a_, b_) in enumerate(((-.62, .1), (-.4, -.22), (.5, .24), (.72, -.1))): c = s_ + right_ * a_ + ahead_ * b_ + UP * .43; k.turned([(0, 0), (.06, 0), (.085, .05), (.08, .13), (.035, .19), (.03, .26), (.045, .28), (0, .28)], c, ("#e8e2d2", "#8aa0a4", "#e8e2d2", "#b98a5a")[i], 14, kind="glaze")
    for i in range(7): c = s_ + right_ * (.05 + .1 * (i % 3)) + ahead_ * (.1 * (i // 3) - .1) + UP * (.47 + .07 * (i > 5)); k.blob(c, (.055, .055, .05), "#e07a1e", kind="glaze")          # mandarins
    for i in range(5): c = s_ + right_ * (-.1 + .05 * i) - ahead_ * .42 + UP * .43; k.pole(c, c + UP * .16, .004, "#7a3a26", .003, 5); k.blob(c + UP * .165, (.007, .007, .007), "#ffb060", glow=9.)
    k.done("What was brought to the falls")
    # lanterns that came down with the water
    n = 34; X, Y_ = scatter(n, (16, 62, -88, -26), lambda x, y: (tarn_edge(x, y) < -2.) & (np.hypot(x - 46, y + 66) > 2.6) & (np.hypot(x - G_[0], y - G_[1]) > 1.8), 102); floatlamps("Lanterns on the tarn", np.column_stack([X, Y_, 0 * X + TARN + .02]), 1.5, power=9.)
    # spray over the foot of the falls and mist lying on the water
    air_ = bare("Spray in the gorge", veil_("#7fa6a8", "#c4e0de", .11, 2.2)); veils("Breath of the falls", [((16., -20.5, TARN + 6.), 22., 16., .72), ((18.5, -25., TARN + 3.), 28., 9., .55), ((22., -31., TARN + 1.8), 30., 5., .3)], air_, (46, -66)); veils("Mist on the tarn", [((27., -40., TARN + 1.2), 44., 3.4, .3), ((36., -56., TARN + .9), 50., 2.4, .2), ((44., -34., TARN + 7.), 60., 14., .22)], bare("Low mist in the gorge", veil_("#48696c", "#7fa09f", .4, 1.1)), (46, -70))
    # the break in the cloud finds the falling water; the lamps warm what is near
    spot("Falls, from the break in the cloud", (44., -62., 26.), (16., -15., -20.), 150000., "#d9eff5", 6., 46).visible_glossy = False; spot("Falls, edge", (34., -8., 14.), (15.5, -15., -24.), 40000., "#b9e2ec", 4., 50).visible_glossy = False; spot("West wall, from the open side", (82., -92., 14.), (24., -56., -26.), 190000., "#8fc3d2", 16., 60).visible_glossy = False; spot("East wall, from the open side", (78., -60., 6.), (30., 4., -22.), 90000., "#8fc3d2", 14., 62).visible_glossy = False; spot("Gate, warm", G_ - ahead_ * 6. + UP * 1.2 + right_ * 2., G_ + UP * 4., 420., "#ffb070", 1., 70).visible_glossy = False
    said("the gorge under the falls")
