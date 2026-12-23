# Runs inside intro.py. The valley's nine farmhouses: deep thatch, paper screens with somebody home behind them, and the harvest hung up to dry.
# Models face -y and stand on z = 0. t_farm.py draws them on their own.
FPINE, FDARK, FEARTH, FWHITE = "#7d5f42", "#3a2a20", "#b08a5c", "#e6dcc6"

# ---------------------------------------------------------------- what hangs from the eaves
def strung(k, a, b, what, gap=.34, long=1.1, seed=0):
    """Persimmons, maize or radishes on cords from a bamboo pole between a and b."""
    r = np.random.default_rng(seed); a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); d = (b - a) / L; n = max(2, int(L / gap)); k.pole(a - d * .3, b + d * .3, .034, BAMB, m=8, kind="bamboo")
    for p in a + d * ((np.arange(n) + .5) / n * L)[:, None] + r.normal(0, .02, (n, 3)) * (1, 1, 0):
        l = long * r.uniform(.72, 1.1); foot = p - UP * l; k.pole(p + UP * .03, foot, .007, ROPE)
        if what == "persimmons":
            m = int(l / .118); z = p[2] - .1 - np.arange(m) * (l - .1) / m; q = np.column_stack([np.full(m, p[0]), np.full(m, p[1]), z]) + r.normal(0, .014, (m, 3)); k.blob(q, r.uniform(.098, .122, (m, 1)) * (1, 1, .86), np.array(C_("#ee5a10")) * r.uniform(.7, 1.25, (m, 1)), kind="glaze"); k.pole(q + UP * .04, q + UP * .062, .03, "#6b7a35", m=5)
        elif what == "maize":
            m = int(l / .19)
            for j in range(m):
                c = p - UP * (.14 + j * l / m); t = np.arange(6) * math.tau / 6 + r.uniform(0, 1); o = np.column_stack([np.cos(t), np.sin(t), 0 * t]); k.pole(c + o * .035, c + o * .115 - UP * .23, .034, np.array(C_("#f0a81c")) * r.uniform(.8, 1.2, (6, 1)), r1=.018, m=7, kind="glaze"); k.beam(c + UP * .03, c + o * .06 - UP * .05, .05, .01, "#d9cc98", kind="straw")
        else:
            m = int(l / .3)
            for j in range(m):
                c = p - UP * (.06 + j * l / m); e = r.choice((-1, 1)) * .05; k.pole(c + (e, 0, -.04), c + (e * 1.3, r.normal(0, .02), -.46), .046, "#f2ecdc", r1=.012, m=8, kind="glaze"); t = r.uniform(-1, 1, (7, 2)); k.beam(np.tile(c + (e, 0, -.05), (7, 1)), c + np.column_stack([e + t[:, 0] * .12, t[:, 1] * .1, r.uniform(.02, .13, 7)]), .035, .008, "#6d8a2e", kind="bamboo")

# ---------------------------------------------------------------- the house
def fa_bay(glow, open_=0., tint=FPINE):
    """A bay of paper screens to the veranda, with a lit fanlight over them."""
    def f(k, w, h):
        twn_shoji(k, w, 1.88, glow, 2, open_, (3, 6), .42, tint); k.beam((-w / 2, 0, 1.95), (w / 2, 0, 1.95), .12, .1, tint)
        with k.here((0, 0, 2.02)): twn_lattice(k, w, h - 2.02, "family", tint, 0.); twn_paper_behind(k, w, h - 2.02, glow * .7)
    return f
def fa_door(wall, tint=FPINE):
    """The way in to the earthen floor: a heavy plank door pushed half aside, the hearth's light behind it."""
    def f(k, w, h):
        with k.here((-w * .22, -.05, 0)): twn_planks(k, w * .62, 2.05, "#6a4c33", .17)
        k.beam((-w / 2, 0, 2.12), (w / 2, 0, 2.12), .16, .18, tint); k.sheet([[(-w / 2, .02, h), (w / 2, .02, h)], [(-w / 2, .02, 2.2), (w / 2, .02, 2.2)]], wall, 0., False, "plaster")
        k.sheet([[(-w / 2, 1.5, 2.1), (w / 2, 1.5, 2.1)], [(-w / 2, 1.5, 0), (w / 2, 1.5, 0)]], "#c4702c", .55, False, "townlit")
    return f
def fa_roof(w, d, z, rise, over, g, hipped=.72, thick=.66, moss=.3, seed=0):
    """Thatch, darker where rain runs, green where it stays, paler where it was mended."""
    b = Build(); b.roof((0, 0, z), w, d, rise, over, g, STRAW, hipped, .12, thick, 5); o = b.done("Farm thatch"); me = o.data; n = len(me.vertices); P = np.empty(n * 3, "f4"); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3)
    a = me.attributes["tint"]; key = "color" if a.data_type in ("FLOAT_COLOR", "BYTE_COLOR") else "vector"; m = 4 if key == "color" else 3; c = np.empty(len(a.data) * m, "f4"); a.data.foreach_get(key, c); c = c.reshape(-1, m)
    if len(c) == n:
        up = np.clip((P[:, 2] - z) / rise, 0, 1); f = lambda s, q, k=4: np.asarray(fbm2((P[:, 0] + P[:, 2] * .3) / s, (P[:, 1] + P[:, 2] * .6) / s, k, seed + q), float)
        dark = np.clip(.5 + f(2.6, 1) * 1.6, 0, 1); green = np.clip((f(3.4, 5) * 1.7 + .12 + (1 - up) * .55 - (P[:, 0] / w) * .3) * 2.2 - .75, 0, 1) * moss; new = np.clip((f(4.6, 9, 2) - .2) * 9, 0, 1) * .55
        t = c[:, :3] * (.5 + .46 * dark)[:, None] * np.array((.84, .74, .92)); t = t * (1 - green[:, None]) + np.array(C_("#56642e")) * green[:, None] * (.7 + .5 * dark)[:, None]; t = t * (1 - new[:, None]) + t * new[:, None] * np.array((1.5, 1.35, 1.05)); c[:, :3] = t; a.data.foreach_set(key, c.ravel())
    return o
def farmhouse(name, w=12., d=8., seed=0, wall=FEARTH, hang=("persimmons", "radishes"), wing=0, lean=0):
    """A farmhouse seven bays long. wing: a second roof running forward at that end (-1 left, 1 right); lean: a boarded lean-to on that flank."""
    k = Twn(seed * 17 + 5); r = k.r; tint = (FPINE, "#6c4e36", "#8a6b4a")[seed % 3]; fl, H = .52, 2.62; yF, yB = -d / 2 + 1.15, d / 2 - .1; D = yB - yF; X = w / 2 - .12; n = max(4, int(round(w / 1.95))); xs = np.linspace(-X, X, n + 1); g = xs[1] - xs[0]; door = 1 if wing != -1 else n - 2; zt = fl + H
    # a level terrace edged with field stones; then footing, floor and veranda
    tw, td = w + 2.2, d + 2.8; k.box((0, -.3, -.88), (tw, td, 1.8), "#7a6248", kind="stone"); q = np.concatenate([np.column_stack([np.arange(-tw / 2, tw / 2, .55), np.full(len(np.arange(-tw / 2, tw / 2, .55)), e * td / 2 - .3)]) for e in (-1, 1)] + [np.column_stack([np.full(len(np.arange(-td / 2, td / 2, .55)), e * tw / 2), np.arange(-td / 2, td / 2, .55) - .3]) for e in (-1, 1)]); [twn_stones(k, np.column_stack([q + r.normal(0, .05, q.shape), np.full(len(q), z)]), np.column_stack([r.uniform(.4, .72, len(q)), r.uniform(.34, .56, len(q)), r.uniform(.28, .44, len(q))]), "#8b877d", r.uniform(0, 3, len(q)), e=3., bump=.13) for z in (-.08, -.42, -.78)]
    for p, L, a in (((0, yF, 0), w, 0), ((0, yB, 0), w, math.pi), ((-X, (yF + yB) / 2, 0), D, -math.pi / 2), ((X, (yF + yB) / 2, 0), D, math.pi / 2)):
        with k.here(p, a): twn_footing(k, L + .1, fl - .06)
    k.box((0, (yF + yB) / 2, fl - .1), (w - .3, D - .1, .1), "#5a4532", kind="planks"); x0, x1 = xs[door + 1] + .05, X; x0, x1 = (x0, x1) if door == 1 else (-X, xs[door] - .05); m = 6; vy = np.linspace(-d / 2 + .16, yF - .1, m)
    k.box(np.column_stack([np.full(m, (x0 + x1) / 2), vy, fl - .03 + r.normal(0, .004, m)]), (x1 - x0, .148, .042), np.array(C_("#a5835a")) * r.uniform(.8, 1.15, (m, 1)), kind="planks"); k.beam((x0, -d / 2 + .1, fl - .13), (x1, -d / 2 + .1, fl - .13), .1, .16, tint)
    px = xs[::1]; k.beam(np.column_stack([px, 0 * px - d / 2 + .12, 0 * px + .1]), np.column_stack([px, 0 * px - d / 2 + .12, 0 * px + zt + .1]), .15, .15, tint); twn_stones(k, np.column_stack([px, 0 * px - d / 2 + .12, 0 * px + .02]), (.42, .42, .2), "#85817a", r.uniform(0, 3, len(px)), e=4.); k.beam((-X - .3, -d / 2 + .12, zt + .1), (X + .3, -d / 2 + .12, zt + .1), .2, .24, tint)
    k.box(((x0 + x1) / 2, -d / 2 - .34, .13), (1.5, .5, .26), "#8d897f", kind="stone"); [k.set("bt_sandals", ((x0 + x1) / 2 + e * .25, -d / 2 - .34, .27), math.pi / 2 + r.normal(0, .2)) for e in (-1, 1)]
    # the front: a door to the earthen floor, then screens with the lamps on behind them, shutters pushed to one end
    fills = [(lambda lw: twn_half(1.3, FDARK, wall, lw))(r.uniform(.5, 1.) if r.random() < .6 else None) if i == 0 and door == 1 or i == n - 1 and door != 1 else fa_door(wall, tint) if i == door else fa_bay(r.uniform(.75, 1.25) if r.random() < .8 else .2, r.choice((0., 0., .7, -.6)), tint) for i in range(n)]
    with k.here((0, yF, fl - .06)): twn_storey(k, xs, H, fills, tint, pads=False, head=.2)
    k.sheet([[(x0, yF + 2.2, zt), (x1, yF + 2.2, zt)], [(x0, yF + 2.2, fl), (x1, yF + 2.2, fl)]], "#d99a55", .4, False, "townlit"); s = 1 if door == 1 else -1
    with k.here((s * (X - .55), yF - .06, fl)): twn_shutterbox(k, .9, 1.9)
    for e in (-1, 1):
        with k.here((e * X, (yF + yB) / 2, fl - .06), e * math.pi / 2): twn_side(k, D, [0., H], tint, wall, seed=seed + e, windows=.5, base=.02)
    with k.here((0, yB, fl - .06), math.pi): twn_side(k, w - .24, [0., H], tint, wall, seed=seed + 7, windows=.35, base=.02)
    # rafters of round logs under the thatch
    for e in (-1, 1): q = np.arange(-X, X + .1, .62); k.pole(np.column_stack([q, 0 * q + e * (d / 2 - .5), 0 * q + zt + .32]), np.column_stack([q + r.normal(0, .02, len(q)), 0 * q + e * (d / 2 + 1.), 0 * q + zt - .06]), .055, "#6e5236", m=7, kind="bark")
    # the household: harvest under the eave, wood for the winter, tools by the door
    ye, ze, dx = -d / 2 - .12, zt - .02, (xs[door] + xs[door + 1]) / 2; a, b = (x0 + .2, x1 - .2); c = a + (b - a) * r.uniform(.42, .6)
    strung(k, (a, ye, ze), (c - .5, ye, ze), hang[0], .3, 1.15, seed); strung(k, (c + .4, ye, ze), (b, ye, ze), hang[1], .3, 1.1, seed + 3)
    k.set("twn_hoes", (dx - s * g * .95, -d / 2 - .15, 0), r.normal(0, .3)); k.set("twn_rainbarrels", (dx + s * g * .66, -d / 2 + .5, 0)); k.set("twn_broom", (dx + s * g * .36, yF - .2, 0), .1); k.set("twn_raincoat", (dx - s * g * .72, yF - .12, 1.9)); k.set("bt_fruit", (c + .1, -d / 2 + .6, fl)); k.set("bt_bale", [(b - .9, -d / 2 + .62, fl), (b - .9, -d / 2 + .62, fl + .4)], [.05, -.04])
    twn_hung(k, "round" if "twn_lamp_round" in KIT else "tea", (dx, -d / 2 - .2, zt - .05), 26., 1.1, .06) if FA_LAMP else None
    side = -lean if lean else -s
    for i in range(3): k.set("twn_firewood", (side * (X + .3), yF + 1.1 + i * 1.75, .02), side * math.pi / 2 + r.normal(0, .02), 1., i % 3)
    k.set("twn_ladder", (side * (X + 1.35), yF + .3, 0), side * math.pi / 2, 1.05, 0, -.28)
    if lean:                                                 # a lean-to of old boards, held down with stones
        W, L = 2.3, D * .82; q = lean
        with k.here((q * X, (yF + yB) / 2, 0), q * math.pi / 2):
            lx = np.linspace(-L / 2 + .1, L / 2 - .1, 4); k.pole(np.column_stack([lx, 0 * lx - W, 0 * lx]), np.column_stack([lx, 0 * lx - W, 0 * lx + 2.06]), .075, "#6e5236", m=7, kind="bark"); k.beam((-L / 2, -W, 2.1), (L / 2, -W, 2.1), .12, .14, tint); m = int(L / .24)
            for j in range(4): v0, v1 = j / 4, (j + 1.22) / 4; bx = (np.arange(m) + .5) / m * L * 1.06 - L * .53 + r.normal(0, .012, m); f = lambda v: np.column_stack([bx, 0 * bx - (W + .35) * v, 0 * bx + 2.98 - .78 * v + .02 * (v == v0) + r.normal(0, .008, m)]); k.beam(f(v0), f(min(v1, 1.05)), .225, .026, np.array(C_("#8a7a66")) * r.uniform(.62, 1.2, (m, 1)), kind="planks")
            for v in (.2, .52, .84): k.pole((-L * .52, -(W + .35) * v, 3.06 - .78 * v), (L * .52, -(W + .35) * v, 3.06 - .78 * v), .035, BAMB, m=7, kind="bamboo"); sx = r.uniform(-L / 2, L / 2, 6); twn_stones(k, np.column_stack([sx, 0 * sx - (W + .35) * v + .09, 0 * sx + 3.15 - .78 * v]), np.column_stack([r.uniform(.24, .42, 6), r.uniform(.2, .32, 6), r.uniform(.14, .2, 6)]), "#8b877d", r.uniform(0, 3, 6), e=3., bump=.14)
            for i in range(2): k.set("twn_firewood", (-L * .26 + i * 1.75, -.35, .02), 0, 1., i + 3)
            k.set("twn_handcart", (L * .1, -W - 1.1, 0), .25)
    parts = [k.done(name + " walls")]; roofs = [fa_roof(w - .5, d - .3, zt + .1, d * .76, 1.12, w * .3, seed=seed)]
    if wing:                                                  # the stable's old wing: its ridge runs forward
        ww, wd = 5.6, 6.4; q = Twn(seed * 19 + 3); wx = np.linspace(-ww / 2 + .1, ww / 2 - .1, 4)
        with q.here((0, -wd, .1)): twn_storey(q, wx, H + .3, [twn_half(1.4, FDARK, wall, .8), fa_door(wall, tint), twn_half(1.4, FDARK, wall, None)], tint, pads=False, head=.2)
        for e in (-1, 1):
            with q.here((e * (ww / 2 - .1), -wd / 2, .1), e * math.pi / 2): twn_side(q, wd, [0., H + .3], tint, wall, seed=seed + 30 + e, windows=.4, base=.02)
        strung(q, (-ww / 2 + .3, -wd - .35, H + .25), (-.6, -wd - .35, H + .25), "maize", .28, 1.1, seed + 9); strung(q, (.7, -wd - .35, H + .25), (ww / 2 - .3, -wd - .35, H + .25), "maize", .28, 1., seed + 10); q.set("twn_handcart", (0, -wd - 2.6, 0), .5); at = (wing * (X - ww / 2 + .1), -d / 2 + .9, 0)
        o = q.done(name + " wing"); o.location = at; parts.append(o); t = fa_roof(wd + 1.6, ww - .3, H + .42, ww * .78, 1.02, (wd + 1.6) * .34, seed=seed + 4); t.rotation_euler = (0, 0, math.pi / 2); t.location = (at[0], at[1] - wd / 2 + .8, 0); roofs.append(t)
    house_ = parts[0]
    for o in parts[1:] + roofs: o.parent = house_
    return house_
FA_LAMP = True

# ---------------------------------------------------------------- the yard
def fa_sheaf(seed=0):
    """A handful of rice tied near its top and split over a pole."""
    k = Works(seed); r = np.random.default_rng(seed); n = 64; e = np.where(np.arange(n) % 2, 1., -1.); a = r.uniform(-1, 1, (n, 2)); A = np.column_stack([a[:, 0] * .035, e * .02, np.full(n, .05)]); B = np.column_stack([a[:, 0] * .11, e * r.uniform(.1, .25, n), -r.uniform(.62, .86, n)]); M = np.column_stack([a[:, 0] * .06, e * .1, np.full(n, -.22)]); c = np.array(C_("#ab956c")) * r.uniform(.55, 1.3, (n, 1)); k.beam(A, M, .017, .012, c, kind="straw"); k.beam(M, B, .02, .012, c * (1, .94, .8), kind="straw"); k.path([(.05 * math.cos(t), .05 * math.sin(t), -.02) for t in np.linspace(0, math.tau, 8)], .014, "#b98f46", 5, kind="straw"); return k
def racks(name, rows, high, seed=0):
    """Rice drying on racks. rows: (from, to) in the plan; high(x, y) gives the ground."""
    k = Works(seed); r = np.random.default_rng(seed); one = [fa_sheaf(seed + i) for i in range(4)]
    for a, b in rows:
        a, b = np.array(a, float), np.array(b, float); L = float(np.linalg.norm(b - a)); d = (b - a) / L; s = np.array((-d[1], d[0])); m = max(2, int(L / 2.1)) + 1; Q = a + d * np.linspace(0, L, m)[:, None]; z = np.asarray(high(Q[:, 0], Q[:, 1]), float); top = np.column_stack([Q, z + 2.15]); yaw = math.atan2(d[1], d[0])
        for e in (-1, 1): k.pole(np.column_stack([Q + s * e * .62, z - .2]), np.column_stack([Q - s * e * .12, z + 2.42]), .042, "#7a5c3c", m=7, kind="bark")
        for h in (0., -.92):
            P = top + UP * h; k.path(P, .036, BAMB, 7, kind="bamboo"); n = int(L / .125); t = np.linspace(.06, L - .06, n) + r.normal(0, .018, n); t = t[r.random(n) > .06]; n = len(t); C = np.column_stack([np.interp(t, np.linspace(0, L, m), P[:, i]) for i in range(3)]); j = r.integers(0, 4, n)
            for i in range(4): i in j and k.put(one[i], C[j == i], yaw + r.normal(0, .09, int((j == i).sum())), r.uniform(.88, 1.1, int((j == i).sum())))
    return k.done(name)
def plots(name, at, yaw, high, seed=0):
    """A kitchen garden: earthed-up rows of radish and cabbage, with a bamboo fence round two sides."""
    k = Works(seed); r = np.random.default_rng(seed); c, s = math.cos(yaw), math.sin(yaw); w_ = lambda x, y: (at[0] + x * c - y * s, at[1] + x * s + y * c)
    for j in range(5):
        y = j * .82 - 1.6; x = np.linspace(-3.2, 3.2, 40); X, Y = w_(x, y + 0 * x); z = np.asarray(high(X, Y), float); a = np.linspace(-1, 1, 7); G = np.stack([np.stack([*w_(x, y + q * .36), z + .05 + .2 * (1 - q * q) + np.asarray(fbm2(x * 3, q + j * 7. + 0 * x, 3, seed), float) * .05], -1) for q in a]); k.sheet(G, "#4f3a28", 0., True, "straw")
        n = 15; x = np.linspace(-3., 3., n) + r.normal(0, .05, n); X, Y = w_(x, y + r.normal(0, .04, n)); z = np.asarray(high(X, Y), float) + .26
        for i in range(n):
            m = 13; t = np.arange(m) * 2.4; l = r.uniform(.2, .34) if j % 2 else r.uniform(.3, .46); o = np.column_stack([np.cos(t), np.sin(t), np.full(m, .35 if j % 2 else 1.1)]); k.beam(np.tile((X[i], Y[i], z[i]), (m, 1)), (X[i], Y[i], z[i]) + o * l * (.5 + .5 * np.arange(m) / m)[:, None], .13 if j % 2 else .07, .012, np.array(C_("#7fa83a" if j % 2 else "#5c8a2a")) * r.uniform(.7, 1.3, (m, 1)), kind="bamboo")
    return k.done(name)

# ---------------------------------------------------------------- the valley
def settle():
    """The old houses go, and new ones stand on their spots, turned so that the passing eye sees their fronts."""
    drop("Village"); P = np.array([(x, -z) for x, z in O["vill"]], float); eye_ = np.array([e[:2] for e in eyes[112:200:4]]); near = np.min(np.linalg.norm(P[:, None] - eye_[None], axis=2), 1); order = np.argsort(near); r = np.random.default_rng(77)
    make = [lambda: farmhouse("Farm A", 12., 8., 1, FEARTH, ("persimmons", "radishes")), lambda: farmhouse("Farm C", 14., 8.4, 3, FEARTH, ("persimmons", "maize"), wing=1), lambda: farmhouse("Farm B", 10.4, 7.4, 2, FWHITE, ("maize", "persimmons"), lean=1)]; done_, homes = [], []
    for n, i in enumerate(order):
        x, y = P[i]; d = eye_[np.argmin(np.linalg.norm(eye_ - P[i], axis=1))] - P[i] if n < 4 else eye_.mean(0) - P[i]; yaw = math.atan2(d[0], -d[1]) + (.42, -.5, .3, -.35, .6, -.2, .15, -.6, .35)[n % 9]; c, s = math.cos(yaw), math.sin(yaw); q = np.array([(a * 6.6 * c - b * 5. * s, a * 6.6 * s + b * 5. * c) for a in (-1, 0, 1) for b in (-1, 0, 1)]) + (x, y); z = float(np.quantile(hz(q[:, 0], q[:, 1]), .8)) + .06
        if n < 3: o = make[n](); o.location = (x, y, z); o.rotation_euler = (0, 0, yaw); done_.append(o)
        else: o = twn_again(done_[(n + 1) % 3], (x, y, z), yaw, r.uniform(.94, 1.06))
        homes.append((x, y, z, yaw)); print(f"farm {n}: at {x:.0f},{y:.0f}, {near[i]:.0f} m from the eye, ground {np.ptp(hz(q[:, 0], q[:, 1])):.1f} m uneven")
    homes = np.array(homes); free = lambda a, k, m=10.5: all(np.hypot(*(homes[j, :2] - a)) > m for j in range(len(homes)) if j != k); rows, trees = [], []
    for n in range(5):                                       # rice on racks before the nearest houses, a persimmon tree beside each
        x, y, z, yaw = homes[n]; c, s = math.cos(yaw), math.sin(yaw); w_ = lambda a, b: np.array((x + a * c - b * s, y + a * s + b * c))
        for b in (-8.4, -11.4):
            e = 1 if n % 2 else -1; a0, a1 = w_(e * 6.6, b), w_(e * 15.4, b - .5)
            if n < 4 and free((a0 + a1) / 2, n) and float(hz((a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2)) < 10: rows.append((a0, a1))
        for a in (-9.6, 9.8):
            t = w_(a, -3.5 + n)
            if free(t, n, 8.): trees.append((*t, float(hz(*t)) - .1)); break
    rows and racks("Rice racks", rows, hz, 3); x, y, z, yaw = homes[0]; c, s = math.cos(yaw), math.sin(yaw); g = np.array((x + 8.6 * c + 7.4 * s, y + 8.6 * s - 7.4 * c)); free(g, 0, 9.) and plots("Kitchen garden", g, yaw + .1, hz, 4)
    trees and stand("Persimmon trees", np.array(trees), treecol("persimmon", "hero", 2), yaw=r.uniform(0, 6.28, len(trees)), size=r.uniform(.9, 1.15, len(trees))); print("racks", len(rows), "trees", len(trees))
if "old" in globals(): settle()
