# The castles of Valdoria and Kessaria, joined the way a real keep is: lapped boards below and plaster above, barred windows and shutters propped open,
# gables with carved pendants, brackets and two tiers of rafters under every eave, a railed gallery at the top. gp_... come from the tower kit (part_site.py).
CKCUBE = (np.array([(x, y, z) for z in (-.5, .5) for x, y in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]), np.array([(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]))
CKLAP = (CKCUBE[0] * (1, 1, 1) + (0, -.5, 0), CKCUBE[1]); CKLAP[0][4:6, 1] = -.3          # a weatherboard: thick at its lower edge, where it laps over the next
CKRED = dict(name="Valdoria", board="#d23320", batten="#7f1a10", post="#4a1510", rail="#b52a19", wall="#fbead0", frame="#24120e", tile="#22364f", rafter="#bf3220", paint="#6a170e")
CKBLUE = dict(name="Kessaria", board="#2c4470", batten="#141e33", post="#141a28", rail="#35538a", wall="#dbe5f0", frame="#0d1018", tile="#16304e", rafter="#3c62a0", paint="#101d42")
def ck_shade(c, a): return tuple(float(v) * a for v in C_(c))
def ck_hip(k, C, size, tint, lean, kind="wood"): k.stamp(*CKCUBE, C, size, tint, 0., 0., lean, kind, False)

# ---------------------------------------------------------------- what fills a bay; x is its middle, y the face of the wall, front to -y
def ck_bars(k, x, w, z0, z1, y, pal, glow, gap=.27, thick=.13, tint=None, hood=False, sill=True):
    """A window with bars as thick as a wrist before lit paper."""
    r = k.r; lit = glow * (r.uniform(.55, 1.25) if r.random() < .8 else .06); k.box((x, y - .02, (z0 + z1) / 2), (w, .05, z1 - z0), "#ffb45e", 0., lit, "paper", r.uniform(.2, .8)); n = max(int(w / gap), 2); X = x - w / 2 + w * (np.arange(n) + .5) / n
    k.beam(np.column_stack([X, 0 * X + y - .13, 0 * X + z0]), np.column_stack([X, 0 * X + y - .13, 0 * X + z1]), thick, thick, tint or pal["frame"], kind="plaster" if tint else "lacquer"); gp_frame(k, x - w / 2 - .06, x + w / 2 + .06, z0 - .06, z1 + .06, y - .13, .15, .26, pal["frame"])
    if sill: k.box((x, y - .24, z0 - .2), (w + .55, .42, .13), pal["rail"], kind="lacquer"); k.box([(x + e * w * .38, y - .15, z0 - .4) for e in (-1, 1)], (.15, .26, .3), pal["post"], kind="lacquer")
    if hood:
        ck_hip(k, (x, y - .46, z1 + .34), (w + .95, .95, .07), pal["tile"], .5, "tile"); m = int((w + .95) / .3); X = x - (w + .95) / 2 + (w + .95) * (np.arange(m) + .5) / m; k.pole(np.column_stack([X, 0 * X - .03 + y, 0 * X + z1 + .62]), np.column_stack([X, 0 * X + y - .95, 0 * X + z1 + .12]), .062, pal["tile"], m=6, kind="tile"); k.box([(x + e * (w / 2 + .2), y - .36, z1 + .14) for e in (-1, 1)], (.12, .6, .12), pal["post"], kind="lacquer")
def ck_prop(k, x, w, z0, z1, y, pal, glow, lean=.95):
    """A shutter hung from its top edge and held out with a stick, lamplight behind it."""
    r = k.r; H = z1 - z0; a = lean * r.uniform(.8, 1.12); k.box((x, y - .02, (z0 + z1) / 2), (w, .05, H), "#ff9d45", 0., glow * r.uniform(.9, 1.7), "paper", r.uniform(.2, .8)); k.box((x + r.uniform(-.25, .25) * w, y - .06, z0 + H * .3), (w * .2, .06, H * .6), "#22130d", kind="wood"); gp_frame(k, x - w / 2 - .06, x + w / 2 + .06, z0 - .06, z1 + .06, y - .13, .15, .26, pal["frame"])
    X = x + w * np.array((-.3, -.1, .1, .3)); k.beam(np.column_stack([X, 0 * X + y - .1, 0 * X + z0]), np.column_stack([X, 0 * X + y - .1, 0 * X + z0 + H * .34]), .09, .09, pal["frame"], kind="lacquer"); L = H * 1.04; c = (x, y - .2 - math.sin(a) * L / 2, z1 + .05 - math.cos(a) * L / 2); ck_hip(k, c, (w + .16, .07, L), ck_shade(pal["board"], r.uniform(.7, 1.05)), -a)
    for q in (-.42, 0, .42): ck_hip(k, (x, c[1] + math.sin(a) * q * L - .055 * math.cos(a), c[2] + math.cos(a) * q * L - .055 * math.sin(a) * -1), (w + .2, .06, .12), pal["batten"], -a, "lacquer")
    E = np.array([(x + e * w * .42, y - .2 - math.sin(a) * L * .94, z1 + .05 - math.cos(a) * L * .94) for e in (-1, 1)]); k.pole(E, np.array([(x + e * w * .42, y - .2, z0 + .05) for e in (-1, 1)]), .035, "#8a6a45", m=6, kind="wood"); k.box((x, y - .24, z0 - .2), (w + .55, .42, .13), pal["rail"], kind="lacquer")
def ck_slot(k, x, z0, z1, y, pal, w=.24):
    """An arrow slit: tall and narrow, with a rim of plaster and a splayed sill."""
    k.box((x, y - .015, (z0 + z1) / 2), (w, .03, z1 - z0), "#120c0b", kind="wood"); gp_frame(k, x - w / 2 - .05, x + w / 2 + .05, z0 - .05, z1 + .05, y - .06, .12, .14, pal["wall"], "plaster"); k.box((x, y - .12, z0 - .14), (w + .34, .24, .1), pal["rail"], kind="lacquer")
def ck_drop(k, h, y, z0, z1, pal, wide=2.9, out=1.):
    """The boarded skirt that flares from a corner, for dropping stones on whoever climbs the wall."""
    t = np.linspace(0, 1, 9); d = out * (1 - t) ** 1.5; z = z0 + (z1 - z0) * t
    for s in (-1, 1):
        a = np.column_stack([np.full(9, s * (h - wide)), y - .2 - d, z]); b = np.column_stack([s * (h + d + .16), y - .2 - d, z]); k.sheet(np.stack([a, b], 1) if s > 0 else np.stack([b, a], 1), ck_shade(pal["board"], .8), 0., True, "planks"); k.sheet(np.stack([np.column_stack([np.full(9, s * (h - wide)), np.full(9, y), z]), a], 1), ck_shade(pal["board"], .6), 0., True, "planks")
        for u in np.linspace(.02, .98, 6): P = a + (b - a) * u - (0, .05, 0); k.beam(P[:-1], P[1:] + (P[1:] - P[:-1]) * .06, .11, .08, pal["batten"], kind="lacquer")
        for i in (2, 5): k.beam(a[i] - (0, .05, 0), b[i] - (0, .05, 0), .08, .1, pal["batten"], kind="lacquer")
        k.beam(a[0] - (0, .02, 0), b[0] - (0, .02, 0), .3, .26, pal["post"], kind="lacquer"); k.beam(a[0] - (0, .18, 0), b[0] - (0, .18, 0), .03, .1, GOLD, kind="gilt"); k.beam(a[-1] - (0, .05, 0), b[-1] - (0, .05, 0), .34, .2, pal["rail"], kind="lacquer")

# ---------------------------------------------------------------- one side of a storey
def ck_wall(k, f, pal, low, high, glow=2.6, drop=False):
    """Posts and rails, lapped boards to half its height, plaster above. low and high: what fills the bays, from the middle outwards."""
    r, h, K, z, zt, n = k.r, f["half"], f["k"], f["z"], f["top"], f["n"]; H = zt - z; y = -h; X = np.linspace(-h, h, n + 1); g = X[1] - X[0]; C = (X[1:] + X[:-1]) / 2; q = lambda a: z + H * a; m = .49; mid = (n - 1) / 2; L = h + .32
    k.box((0, y + .5, z + H / 2), (2 * h - .06, 1., H), pal["wall"], kind="plaster")
    # boards, each course pieced together at the battens, some of them newer or more faded than the rest
    B = np.linspace(-h, h, 4 * n + 1); rows = max(int(round(H * (m - .05) / .36)), 3); dz = H * (m - .05) / rows
    for j in range(rows):
        cut = np.unique(np.r_[0, np.sort(r.choice(np.arange(1, 4 * n), max(int(n * .8), 1), replace=False)), 4 * n]); a, b = B[cut[:-1]], B[cut[1:]]; old = r.random(len(a)); tint = np.array(C_(pal["board"]))[None] * r.uniform(.66, 1.2, len(a))[:, None]; tint = np.where((old < .1)[:, None], tint * .5 + np.array(C_("#6b5048")) * .5, tint); k.stamp(*CKLAP, np.column_stack([(a + b) / 2, np.full(len(a), y), np.full(len(a), q(.05) + dz * (j + .5))]), np.column_stack([b - a - .02, np.full(len(a), .12), np.full(len(a), dz * 1.12)]), tint, kind="wood", soft=False)
    k.beam(np.column_stack([B, 0 * B + y - .13, 0 * B + q(.05)]), np.column_stack([B, 0 * B + y - .13, 0 * B + q(m)]), .09, .07, pal["batten"], kind="lacquer"); nail = np.array([(x, y - .175, q(.05) + dz * (j + .5)) for x in B for j in range(0, rows, 2)]); k.box(nail, (.055, .03, .055), "#120d0c", kind="metal")
    if drop: ck_drop(k, h, y, z - .9, q(m) - .1, pal)
    # posts, shoes and rails with their gold covers
    k.beam(np.column_stack([X, 0 * X + y - .07, 0 * X + z]), np.column_stack([X, 0 * X + y - .07, 0 * X + zt]), np.where(np.abs(X) > h - .1, .52, .34), np.where(np.abs(X) > h - .1, .5, .36), pal["post"], kind="lacquer"); k.box(np.column_stack([X, 0 * X + y - .1, 0 * X + z + .2]), (.5, .5, .4), GOLD, kind="gilt"); [k.box(np.column_stack([X, 0 * X + y - .1, 0 * X + q(a)]), (.43, .43, t), GOLD, kind="gilt") for a, t in ((m - .06, .1), (.835, .1))]
    k.beam((-L, y - .16, z + .1), (L, y - .16, z + .1), .36, .36, pal["post"], kind="lacquer"); k.beam((-L - .1, y - .42, z - .1), (L + .1, y - .42, z - .1), .8, .2, pal["tile"], kind="tile"); k.beam((-L - .1, y - .3, z + .03), (L + .1, y - .3, z + .03), .5, .08, "#e6dcc8", kind="plaster")
    for a, hh, d in ((m, .36, .34), (m + .075, .17, .2), (.855, .34, .34)):
        k.beam((-L, y - .1 - d / 2, q(a)), (L, y - .1 - d / 2, q(a)), d, hh, pal["rail"], kind="lacquer"); s = np.column_stack([X, 0 * X + y - .1 - d, 0 * X + q(a)])
        if hh > .2: k.pole(s + (0, .01, 0), s - (0, .06, 0), .19, GOLD, .14, 6, kind="gilt"); k.blob(s - (0, .05, 0), .13, GOLD, kind="gilt"); [k.beam((-L, y - .11 - d, q(a) + e * hh * .4), (L, y - .11 - d, q(a) + e * hh * .4), .03, .045, GOLD, kind="gilt") for e in (-1, 1)]
    # the bays
    for i, c in enumerate(C):
        j = int(round(abs(i - mid))); a, b = low[j % len(low)], high[j % len(high)]; w = g * .62; dropped = drop and (i == 0 or i == n - 1)
        if not dropped:
            if a == "bars": ck_bars(k, c, w, q(.15), q(.375), y - .12, pal, glow, hood=True)
            elif a == "prop": ck_prop(k, c, w, q(.14), q(.4), y - .12, pal, glow)
            elif a == "crest": k.pole((c, y - .1, q(.27)), (c, y - .2, q(.27)), .8, pal["post"], .76, 28, kind="lacquer"); th_crest(k, (c, y - .215, q(.27)), .7, GOLD, "gilt"); k.path(np.column_stack([c + .77 * np.cos(np.linspace(0, math.tau, 29)), np.full(29, y - .2), q(.27) + .77 * np.sin(np.linspace(0, math.tau, 29))]), .05, GOLD, 6, kind="gilt")
            elif a == "lamp": add(k, "lamp_plain", (c, y - .75, q(.36)), size=1.9); k.beam((c, y - .1, q(.37)), (c, y - .95, q(.4)), .1, .12, pal["post"], kind="lacquer")
        if b == "slits": [ck_bars(k, c + e * g * .215, g * .28, q(.6), q(.8), y, pal, glow, .24, .12, pal["wall"], sill=False) for e in (-1, 1)]
        elif b == "holes": [ck_slot(k, c + e * g * .23, q(.6), q(.78), y, pal) for e in (-1, 0, 1)]
        elif b == "prop": ck_prop(k, c, g * .5, q(.6), q(.81), y, pal, glow, 1.05)
        elif b == "kato": gp_kato(k, c, g - .4, q(.585), q(.82), y - .02, K, glow * 1.2, GOLD, pal["frame"], pal["wall"])
    # the painted frieze under the brackets
    zp = zt - 1.02 * K; k.beam((-h - 1.05 * K, y, zp), (h + 1.05 * K, y, zp), .8 * K, .86 * K, pal["paint"], kind="paint", own=.4); k.beam((-h - .8 * K, y, zt - .2 * K), (h + .8 * K, y, zt - .2 * K), 1.35 * K, .4 * K, pal["rail"], kind="lacquer"); k.beam((-h - .81 * K, y - .68 * K, zt - .2 * K), (h + .81 * K, y - .68 * K, zt - .2 * K), .06 * K, .18 * K, GOLD, kind="gilt")

# ---------------------------------------------------------------- gables
def ck_gable(k, wide, high, deep, pal, bell=False, leaf=False, seed=0):
    """A gable that stands on a roof: its foot at the origin, its front to -y, running back by deep. bell: the swelling Chinese curve instead of the straight peak."""
    r = np.random.default_rng(seed); a = wide / 2; t = np.linspace(0, 1, 15); over = .62; tile = np.asarray(C_(pal["tile"]), float)
    if bell: Z = lambda u: high * ((.5 + .5 * np.cos(np.pi * np.clip(np.abs(u), 0, 1.02) ** .94)) * .93 + .07 * np.abs(u) ** 7)
    else: Z = lambda u: high * ((1 - np.abs(u)) - .12 * np.sin(np.pi * np.clip(np.abs(u), 0, 1)) + .05 * np.abs(u) ** 6)
    P = lambda s, u, y, up=0.: np.stack(np.broadcast_arrays(s * a * np.asarray(u, float), np.asarray(y, float), Z(np.asarray(u, float)) + up), -1); Y = np.arange(-over + .2, deep, .4)
    for s in (-1, 1):
        k.sheet(np.stack([P(s, t, -over), P(s, t, deep)], 1)[:, ::s], tile * .7, 0., True, "tile"); k.sheet(np.stack([P(s, t, -over + .03, -.13), P(s, t, deep, -.13)], 1)[:, ::-s], "#c9b48c", 0., True, "planks"); A = np.concatenate([P(s, t[:-1], y, .05) for y in Y]); B = np.concatenate([P(s, t[1:], y, .07) for y in Y]); k.pole(B, A - (B - A) * .06, .1, tile[None] * r.uniform(.8, 1.35, len(A))[:, None], .082, 7, kind="tile")
        E = P(s, 1., Y, .05); k.stamp(*GPDISC, E + (s * .05, 0, 0), .15, tile * 1.3, 0. if s > 0 else math.pi, kind="tile", soft=False)
        for y, up, rad in ((-over, .11, .13), (-over + .22, .08, .1)): A, B = P(s, t[:-1], y, up), P(s, t[1:], y, up); k.pole(A - (B - A) * .05, B, rad, tile * 1.1, m=8, kind="tile")
        A, B = P(s, t[:-1], -over + .02, -.06), P(s, t[1:], -over + .02, -.06); k.beam(A, B + (B - A) * .04, .12, .15, "#eadfca", kind="plaster")
        # the bargeboard, its gold edges and plates
        x = a * t * s; o = slice(None, None, s); top, bot = Z(t) - .15, Z(t) - .15 - (.62 - .1 * t) * min(1., high / 3.4); gp_rib(k, x[o], top[o], bot[o], .17, pal["rail"], (0, -over + .16, 0), 0., None, "lacquer")
        for e, up in ((bot, .03), (top, -.05)): Q = np.column_stack([x, np.full(15, -over + .06), e + up]); k.beam(Q[:-1], Q[1:] + (Q[1:] - Q[:-1]) * .05, .04, .07, GOLD, kind="gilt")
        for u0, u1 in ((0., .13), (.44, .56), (.88, 1.)): u = np.linspace(u0, u1, 6); xx = s * a * u; gp_rib(k, xx[o], np.interp(u, t, top)[o] - .02, np.interp(u, t, bot)[o] + .02, .22, GOLD, (0, -over + .15, 0), 0., None, "gilt")
        u = np.linspace(.1, .95, max(int(a / .55), 4)); A = P(s, u, .5, -.32); B = P(s, u, -over + .3, -.32); k.beam(A, B, .1, .14, pal["rafter"], kind="lacquer"); k.beam(B, B - (0, .02, 0), .085, .12, "#efe6d2", kind="plaster")
    ridge_(k, [(0, -over - .06, high + .04), (0, deep, high + .04)], .5, .6, tile * .85, 4); oni(k, (0, -over - .1, high + .02), -math.pi / 2, 1.05, GOLD if leaf else tile * 1.1); s_ = min(1.25, wide * .13); gegyo(k, (0, -over - .02, Z(np.array(0.)) - .5 - .25 * s_), -math.pi / 2, s_ * 1.25, GOLD, "#8c2116"); [gegyo(k, (*P(e, .55, -over - .02, -.62)[:2], P(e, .55, 0, -.72)[2]), -math.pi / 2, s_ * .62, GOLD, "#8c2116") for e in (-1, 1)]
    # behind it: gold leaf or plaster, a lattice, a window, a beam with bosses
    x = np.linspace(-a * .95, a * .95, 41); z1 = np.maximum(Z(np.abs(x) / a) - .4, 0.); k.sheet(np.stack([np.column_stack([x, 0 * x + .5, 0 * x - .4]), np.column_stack([x, 0 * x + .5, z1])], 0)[::-1], "#e9b85c" if leaf else pal["wall"], 0., False, "gilt" if leaf else "plaster"); G = .42; X = np.arange(-int(a / G), int(a / G) + 1) * G; top = np.interp(X, x, z1); ok = top > .35; win = wide > 7.; w = wide * .15; hw = high * .4
    free = lambda v: ~((np.abs(v) < w * .5 + .1) & win); ok &= free(X); k.beam(np.column_stack([X, 0 * X + .38, 0 * X])[ok], np.column_stack([X, 0 * X + .38, top])[ok], .1, .1, pal["frame"], kind="lacquer")
    for zz in np.arange(G, high, G):
        on = z1 > zz
        if on.sum() < 2: break
        e = np.abs(x[on]).max(); [k.beam((q0, .37, zz), (q1, .37, zz), .1, .1, pal["frame"], kind="lacquer") for q0, q1 in (((-e, -w / 2 - .1), (w / 2 + .1, e)) if win and zz < hw + .3 and e > w / 2 + .2 else ((-e, e),))]
    if win: ck_bars(k, 0., w, .55, hw, .42, pal, 2.6, .24, .1, None, False, False)
    k.beam((-a * .97, .22, .12), (a * .97, .22, .12), .46, .38, pal["rail"], kind="lacquer"); q = np.linspace(-a * .85, a * .85, max(int(wide / 1.5), 3)); k.pole(np.column_stack([q, 0 * q + .0, 0 * q + .12]), np.column_stack([q, 0 * q - .06, 0 * q + .12]), .15, GOLD, .11, 6, kind="gilt")

# ---------------------------------------------------------------- the whole keep
def ck_plan(w, d, step, floors, tall0, tall1, base, over, K, bay):
    """Every storey as two records in the manner of gp_plan: one for its long sides, one for its short ones."""
    out, z = [], base
    for i in range(floors):
        tall = tall0 + (tall1 - tall0) * i / max(floors - 1, 1); g = 3.45 * K; e = g + .58 * (over - g); zg = z + tall + 3.6 * K; zf = zg + .5 * K - .24 * (e - g); ze = zf - .1 * (over - e) + .55 * K; rise = .52 * (over + step - .3); last = i == floors - 1
        out.append([dict(z=z, top=z + tall, half=h, eave=h + over, tall=tall, built=1., k=K, hg=h + g, zg=zg, deck=1.5 * K / .6, i=i, last=last, n=max(int(round(2 * h / bay)) | 1, 3), W1=h + e, zf=zf, ze=ze, T=h - step + .3, rise=rise, lift=2.3 * K) for h in (w / 2 - step * i, d / 2 - step * i)]); z = ze + rise + .5 * K
    return out
CKLOW = (("bars", "crest", "bars", "plain", "prop", "bars"), ("crest", "bars", "prop", "bars", "plain"), ("bars", "plain", "bars", "crest", "bars"), ("prop", "bars", "crest", "bars")); CKHIGH = (("slits", "holes", "slits", "slits", "holes"), ("prop", "slits", "slits", "holes"), ("slits", "slits", "prop", "slits"), ("kato", "slits", "kato", "slits"))
def stronghold(i, pal, w, d, floors, step, tall0, tall1, base, over, K, bay, seed=0, tiles=.5, gables=(), glow=2.6, lit=1., skirt=True, ground=-1.):
    """Returns an empty that carries every part, and the height of the ridge."""
    plan = ck_plan(w, d, step, floors, tall0, tall1, base, over, K, bay); name = f"{pal['name']} {i}"; root = bpy.data.objects.new(name + " keep", None); S.collection.objects.link(root); cl = gp_once(("ck clusters", pal["name"]), lambda: ck_clusters(pal)); r = np.random.default_rng(seed)
    def put_up(o, yaw): o.rotation_euler = (0, 0, yaw); gp_under(root, o); gp_under(root, copy(o, (0, 0, 0), yaw + math.pi))
    b = Build(); (stonebase(b, w + .9, d + .9, ground, base - .1, .27, size=1.15, seed=seed) if skirt else b.box((0, 0, base / 2), (w + .8, d + .8, base), C_("#6b6770"))); gp_under(root, b.done(name + " foot"))
    for j, (A, B) in enumerate(plan):
        pts, yaws, kinds, tips, lamps_ = [], [], [], [], []
        for side, (f, dist) in enumerate(((A, B["half"]), (B, A["half"]))):
            k = Works(seed * 17 + j * 5 + side); h = f["half"]; shift = h - dist; yaw = side * math.pi / 2
            if f["last"]:
                gp_deck(k, f, pal["post"], pal["rail"]); sc = gp_wall(k, f, ("room", "kato", "shoji", "kato", "shoji"), glow * 1.3, pal["rail"], pal["post"], pal["wall"], pal["frame"], (pal["paint"],) * 3); [gp_under(root, stand(f"{name} scrolls {side}{e}", [gp_turn((x, -dist - .02, v), yaw + e * math.pi) for x, v, _ in sc], gp_scrolls(), yaw + e * math.pi, [q for *_, q in sc], seed=seed)) for e in (0, 1)] if sc else None
            else:
                gp_tiles(k, f, pal["tile"], tiles); beast = gp_hip(k, f, pal["tile"]); tip = gp_rafters(k, f, pal["rafter"], gap=.62); ck_wall(k, f, pal, CKLOW[j % 4], CKHIGH[j % 4], glow, j == 0); tips += [(gp_turn(np.array(tip) + (0, shift, 0), yaw + e * math.pi), yaw + e * math.pi) for e in (0, 1)]
                Sf, half, top, Wf = gp_slope(f)
                for gj, x, wide, high, bell_, leaf in [g_[1:] for g_ in gables if g_[0] == j and g_[1] == side]:
                    v = .13; p = Sf(np.array(float(x)), np.array(v)); q = Works(gj + 3); deep = (half(v) - f["T"]) + 1.; ck_gable(q, wide, high, deep, pal, bell_, leaf, seed + j); k.put(q, (float(x), p[1], p[2] - .25))
            gp_ties(k, f, pal["rafter"]); k.v = [v + (0., shift, 0.) for v in k.v]; put_up(k.done(f"{name} {j} {'ab'[side]}"), yaw)
            x = np.linspace(-h, h, f["n"] + 1)[1:-1]
            for e in (0, 1): a = yaw + e * math.pi; pts += [gp_turn(np.column_stack([x, 0 * x - dist, 0 * x + f["top"]]), a), gp_turn(np.array([(h, -dist, f["top"])]), a)]; yaws += [np.full(len(x), a), [a]]; kinds += [np.zeros(len(x), int), [1]]; lamps_.append(gp_turn(np.column_stack([x[1::2], 0 * x[1::2] - dist - over * .62, 0 * x[1::2] + f["top"] + .1]), a))
        gp_under(root, stand(f"{name} brackets {j}", np.concatenate(pts), cl, np.concatenate(yaws), K, np.concatenate(kinds)))
        if tips: at = np.array([p for p, _ in tips]); gp_under(root, stand(f"{name} beasts {j}", at, gp_heads(), [a - math.pi / 4 for _, a in tips], .95 * K / .6, 0), stand(f"{name} bells {j}", at - UP * .5 * K / .6 - np.array([gp_turn((.3, -.3, 0), a) for _, a in tips]), gp_bells(), 0., 1.1 * K / .6))
        if lit: at = np.concatenate(lamps_); c_ = Works(3); c_.pole(at + UP * .1, at + UP * 1.1 * K / .6, .025, "#2a2320", m=4, kind="rope"); gp_under(root, c_.done(f"{name} cords {j}")); gp_lamps(f"{name} lamps {j}", at, "amber", 1.35 * K / .6, 46. * lit, root, seed + j)
        body = Works(1); body.box((0, 0, (A["z"] + A["top"]) / 2 + 1.), (2 * A["half"] - 7.4 if A["last"] else 2 * A["half"] - 1.6, 2 * B["half"] - 7.4 if A["last"] else 2 * B["half"] - 1.6, A["tall"] + 2.2), "#1b1210", kind="wood"); body.box([(0, 0, A["z"] - .1), (0, 0, A["top"] + 3.2 * K)], [(2 * A["half"], 2 * B["half"], .2), (2 * A["half"] + 5. * K, 2 * B["half"] + 5. * K, .2)], "#3a271c", kind="planks"); gp_under(root, body.done(f"{name} core {j}"))
    A, B = plan[-1]; b = Build(); b.fish, b.bells, b.pitch = 1.9 * K / .6, 1.4, tiles; W, D = 2 * A["half"], 2 * B["half"]; z = A["top"] + 3.55 * K; ridge = b.roof((0, 0, z), W, D, (D / 2 + over) * .72, over * .96, W * .5 - .6, C_(pal["tile"]), .5, 1.5 * K / .6, .42, 1); gp_under(root, b.done(name + " crown")); k = Works(5)
    if W > 12:          # a gold ridge, and the swelling gable of a lord's house over the gallery, front and back
        e = W * .5 - 1.1; k.beam((-e, 0, ridge - .1), (e, 0, ridge - .1), .5, .16, GOLD, kind="gilt"); x = np.linspace(-e * .85, e * .85, 7); [k.pole(np.column_stack([x, 0 * x + s * .3, 0 * x + ridge - .55]), np.column_stack([x, 0 * x + s * .42, 0 * x + ridge - .55]), .34, GOLD, .3, 16, kind="gilt") for s in (-1, 1)]; q = Works(2); ck_gable(q, W * .4, 2.7, over + 1.4, pal, True, True, 3); [k.put(q, gp_turn((0, -B["half"] - over * .86, z + .55), a), a) for a in (0., math.pi)]
        gp_under(root, k.done(name + " gold"))
    said(name, "keep:", sum(len(o.data.polygons) for o in root.children_recursive if o.type == "MESH"), "faces, ridge at", round(float(ridge), 1)); return root, float(ridge)
def ck_clusters(pal):
    """Collection: 0 bracket cluster, 1 the one for corners, in the castle's own colours."""
    c = collection("ck clusters " + pal["name"])
    for i in (0, 1): w = Works(i + 2); w.even = True; gp_cluster(w, pal["rafter"], GPGOLD, pal["post"], "lacquer", corner=bool(i)); w.done(f"{pal['name']} cluster {i}", c)
    return c
# which gable stands where: storey, side (0 long, 1 short), along, width, height, bell-shaped, gold leaf
CKGABLES = ((0, 0, 0., 12.5, 3.5, True, True), (0, 1, 0., 9.4, 4.7, False, False), (1, 0, -8.6, 7.6, 4., False, False), (1, 0, 8.6, 7.6, 4., False, False), (2, 0, 0., 11.6, 5.4, False, True), (2, 1, 0., 8.4, 4.2, False, True), (3, 0, 0., 7.6, 2.6, True, True), (3, 1, 0., 6., 3.2, False, False))
CKGABLES2 = ((0, 0, 0., 9.4, 4.4, False, True), (0, 1, 0., 8., 4., False, False), (1, 0, 0., 8.4, 2.7, True, True), (1, 1, 0., 7.2, 3.6, False, False), (2, 0, 0., 7.6, 3.7, False, True))
CKSMALL = ((0, 0, 0., 5., 2.5, False, False), (1, 0, 0., 4.6, 1.7, True, True), (0, 1, 0., 4.6, 2.3, False, False))
