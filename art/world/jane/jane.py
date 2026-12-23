REGION = "jane"; WIND = (.2, .98, 0.); import os, sys
FORGE = os.environ["FORGE"]; sys.path.insert(0, FORGE)
__file__ = FORGE + "/forge.py"; exec(compile(open(FORGE + "/forge.py").read(), "forge.py", "exec"))
QUICK = "QUICK" in os.environ or "--quick" in args
def part(f): exec(compile(open(f"{SHOP}/{f}").read(), f, "exec"), globals())
part("jane_make.py"); part("jane_town.py"); part("jane_boats.py"); said("kit")

# ---------------------------------------------------------------- the plan: y runs down the canal to the sea
QUAY, MOUTH, DOCK = 2.4, 268., (22., 76., 43.)
REST = (3., 8., 14.3)
BRIDGES = [(0., 32., 4.8, 5.), (80., 46., 8.2, 6.4), (128., 56., 11.6, 7.8), (186., 72., 18., 9.6), (256., 94., 25.6, 13.)]     # y, span, rise, width
half = lambda y: np.where(np.asarray(y, float) > -4, 14 + .058 * np.maximum(y, 0) + .00026 * np.maximum(y, 0) ** 2, 6.5 + 7.5 * ss(-26, -4, y))
mid = lambda y: -.0022 * np.minimum(np.asarray(y, float) + 20, 0) ** 2
def bank(y, e): x = mid(y) + e * half(y); return np.where((e > 0) & (np.asarray(y) > DOCK[0]) & (np.asarray(y) < DOCK[1]), DOCK[2], x)

# ---------------------------------------------------------------- hour: violet dusk, a huge moon half behind the volcano
MOON, R_MOON, VOLC = (4., 7.9), .15, 11.2                                                  # azimuth and height of the moon, its radius, azimuth of the summit
light(MOON, "#cdb0ff", 1.3, "#1d1656", "#7a2f92", "#ff7a62", "#6250b8", "#2a1638", "#3a2058", "#e87aa8", "#1d123c", (-.01, "#ff9a78", .9), (1.7, 8., .72), (.0011, .018, 0.), (.2, .5, .0), exposure=.84, stars=1.2, lamps=1., soft=18.); weather(moss=.25)
MOON_ON = []
def heavens():
    """The moon with its seas, reddened where it sinks into the haze, and long torn bands of cloud in front of it."""
    t = W.node_tree; c = E(t, seen.inputs[0].links[0].from_socket, True); q = now(t); d = node(t, "ShaderNodeTexCoord", "Generated", True).unit(); m = heading(*MOON); right = np.array((m[1], -m[0], 0.)); right /= np.linalg.norm(right); up = np.cross(right, m); v3 = lambda a: tuple(float(x) for x in a); x, y = d.dot(v3(right)) * (1 / R_MOON), d.dot(v3(up)) * (1 / R_MOON); on_ = t.nodes.new("ShaderNodeValue"); on_.outputs[0].default_value = 1.; MOON_ON.append(on_.outputs[0]); seen_ = E(t, on_.outputs[0]); front = d.dot(v3(m)).gt(0.) * seen_; rr = (x * x + y * y) ** .5
    p = vec(t, x, y, 3.7); w = noise(t, p, 1.6, 4, .6, 1); n1, n2 = noise(t, p + (w - .5) * .55, 1.35, 6, .56), noise(t, p + (w - .5) * .3, 5.2, 6, .66); sea = smooth(t, .49, .6, n1) * (.75 + .5 * n2); pit = cellular(t, p + (w - .5) * .1, 5.5); ray = (1. - smooth(t, .03, .12, pit)) * .22
    face = mix(t, (sea * .62).sat(), (1.25, .97, .7), (.82, .55, .43)) * (.8 + .4 * n2) + vec(t, ray, ray * .9, ray * .75); face = face * mix(t, smooth(t, -1.05, .75, y), (1.02, .47, .34), (1., .98, .95)) * (1. - .22 * rr ** 5.); glossy = node(t, "ShaderNodeLightPath", "Is Glossy Ray"); c = mix(t, (1. - smooth(t, .992, 1.004, rr)) * front, c, face * mix(t, glossy, (1., 1., 1.), (.5, .3, .34)))
    ax, az_, el = d.split(); A = ax * (1. / az_.max(.05)); T = q["time"] * .004; s = vec(t, A * 1.5 + T, el * 13., 0.); warp = noise(t, s, .9, 4, .6, 1); b1 = noise(t, s + (warp - .5) * .7, 1.25, 9, .64); b2 = noise(t, s + (warp - .5) * .7 + (0., .16, 0.), 1.25, 6, .6)
    where = smooth(t, .02, .07, el) * (1. - smooth(t, .34, .62, el)) * seen_; body = smooth(t, .52, .72, b1) * where; near = (1. - smooth(t, .6, 3.4, rr)) * front; rim = smooth(t, .0, .1, b1 - b2 + .015); lit = mix(t, near, mix(t, rim, (.045, .022, .1), (.2, .055, .2)), mix(t, rim, (.3, .07, .16), (1.5, .52, .34))); c = mix(t, body * mix(t, near, (.62, .62, .62), (.8, .8, .8)).split()[0] * az_.gt(0.), c, lit); put(t, seen.inputs[0], c)
heavens()
mass("Volcano", "volcano", (9000 * math.sin(math.radians(VOLC)), 9000 * math.cos(math.radians(VOLC)), -80), 1500, 2250, massif("Vol", "#1a102e", "#2b1842", "#a77fb4", line=.62, blend=.16, blush="#ffb0a0", side=(-.6, .7, .3)), 0., 2)

# ---------------------------------------------------------------- water and quays
mesh("Water", [(-9000, -600, 0), (9000, -600, 0), (9000, 12000, 0), (-9000, 12000, 0)], [(0, 1, 2, 3)], water("Canal", "#05040c", .42, 1.1, (.05, .3), .045, calm=.55, glint=.5, kind="canal"))
def paving_(t):
    """Stone and trodden earth, damp, warm where the shops spill their light."""
    P, up = where_(t); g = noise(t, P, .35, 5, .6); f = noise(t, P, 5., 4, .65); d = cellular(t, P * (1., .55, 1.), 1.1, "DISTANCE_TO_EDGE"); j = smooth(t, .0, .05, d); c = mix(t, g, (.05, .042, .045), (.13, .11, .105)) * (.55 + .45 * j) * (.7 + .6 * f); return pbr(t, c, .5 + .35 * g, f * .01 + j * .015, spec=.4)
paving = material("Paving", paving_)
for e in (-1, 1): y = np.unique(np.r_[np.linspace(-420, MOUTH, 300), DOCK[0] - .01, DOCK[0] + .01, DOCK[1] - .01, DOCK[1] + .01]); x = bank(y, e); skin(f"Ground{e}", np.stack([np.stack([x + e * u, y, y * 0 + QUAY + .02 * u / 900], -1) for u in (0, 6., 40., 206.)], 1), paving, {}, e < 0, smooth_=False)
def quays():
    """Fitted stone from the mud to the kerb, a course of long blocks on top."""
    k = Works(8)
    for e, ys in ((-1, [(-96, 0), (0, 268)]), (1, [(-96, 0), (0, 22), (22, 22.01), (22.01, 75.99), (75.99, 76), (76, 268)])):
        for y0, y1 in ys:
            y = np.linspace(y0, y1, max(int((y1 - y0) / 3), 2)); P = np.column_stack([bank(y + (1e-3 if y1 - y0 < .1 else 0) * np.linspace(-9, 9, len(y)), e), y]); P = np.array([(float(bank(21.9, 1)), 22.), (43., 22.)]) if y1 == 22.01 else np.array([(43., 76.), (float(bank(76.1, 1)), 76.)]) if y1 == 76 and y0 > 75 else P; L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; near = y0 < 100
            S_ = [np.column_stack([P, np.full(len(P), z)]) for z in (-1.4, .4, QUAY - .26)]; masonry(k, np.stack(S_ if e > 0 else [q[::-1] for q in S_]), 1.15, .2, "#5d5860", 3 + int(y0), fine=9. if near else 5., moss=.8); x = np.arange(0, L[-1], 1.62); q = np.column_stack([np.interp(x, L, P[:, i]) for i in (0, 1)]); q2 = np.column_stack([np.interp(np.minimum(x + 1.58, L[-1]), L, P[:, i]) for i in (0, 1)]); ok = np.hypot(*(q2 - q).T) > .3; k.beam(np.c_[q, 0 * x + QUAY - .1][ok], np.c_[q2, 0 * x + QUAY - .1][ok], .75, .34, "#77717a", kind="stone")
    return k.done("Quays")
quays(); said("quays")

# ---------------------------------------------------------------- five bridges, five years
for i, ((y, L, rise, w), n) in enumerate(zip(BRIDGES, "一二三四五")): o, z = drum(f"Bridge {i + 1}", L, w, rise, i + 1, OLD if i < 1 else LACQ, i, mark=f"第{n}年"); o.location = (0, y, QUAY + .2)
gate = gatehouse("Gate"); gate.location = (0, 256, QUAY + 26.6); said("bridges", len(gate.data.polygons))

# ---------------------------------------------------------------- two thousand lanterns: one line that opens into a fan
def lanternfan(n=2000, seed=1):
    """Everyone sets out on one line. Each lantern keeps its own share of the spread, so the crowd opens like a forecast."""
    r = np.random.default_rng(seed); s = np.linspace(-14, 1500, 6000); want = np.where(s < 44, 3.6, np.where(s < 126, 7.6, np.where(s < 268, 5.7, 5.7 * np.exp(-(s - 268) / 80.)))); c = np.cumsum(want); s0 = np.interp((np.arange(n) + r.random(n)) / n, c / c[-1], s); q = r.normal(0, 1, n) / 1.96 * np.where(r.random(n) < .3, .3, 1.); o = dots("Fan", np.column_stack([q, s0, 0 * q])); a = np.clip(np.abs(q) * 1.1, 0, 1)[:, None]
    gold, amber, ember = (np.array(C_(c)) for c in ("#ffc069", "#ff8a2c", "#ff4a1c")); tip = gold * (1 - a) ** 2 + amber * 2 * a * (1 - a) + ember * a ** 2
    for k, v, ty in (("q", q, "FLOAT"), ("s0", s0, "FLOAT"), ("ph", r.uniform(0, math.tau, n), "FLOAT"), ("go", r.uniform(.45, .7, n), "FLOAT"), ("yaw", r.uniform(0, 6.3, n), "FLOAT"), ("size", r.uniform(.8, 1.1, n) * (1 + .7 * ss(60, 260, s0)), "FLOAT"), ("kind", r.integers(0, 99, n), "INT"), ("tip", tip * r.uniform(.8, 1.2, (n, 1)), "FLOAT_COLOR"), ("light", r.uniform(1.3, 2.7, n) * (1 + 1.1 * ss(60, 300, s0)), "FLOAT")): tag(o, k, v, ty)
    g = Geo("Fan"); T = g.T; s, ph = g.at("s0") + g.at("go") * T, g.at("ph"); up = s.max(0.); half_ = up * .058 + (up * up).min(268. ** 2) * .00026 + 14.; X = (up - 42.).max(0.) ** 1.25 * .0926 + .26; lim = half_ * .93 + (up - 268.).max(0.) * .7; X = (X ** -4. + lim ** -4.) ** -.25; room = half_ - 1.2 - ph * .12 + smooth(g.t, 264., 306., s) * 5000.
    x = (s * .05 + 1.).sin() * 1.7 - 1.2 + g.at("q") * X + (s * .13 + ph).sin() * (X * .16).min(1.5); x = x.max(room * -1.).min(room); g.move(position=vec(g.t, x, s, (T * 1.3 + ph).sin() * .012 + .02))
    g.dress(lightboxes(), g.at("kind", "INT"), vec(g.t, (T * 1.1 + ph).sin() * .07, (T * 1.4 + ph * 1.7).sin() * .07, g.at("yaw") + (T * .23 + ph).sin() * .5), g.at("size") * smooth(g.t, 0., .5, s)); return g.on(o)
lanternfan()
def nearlights(P, when, seed=5):
    """Lanterns set out by hand where the camera goes under (crew/passage/plunge.py): each is at its place at the time `when` and drifts on with the others."""
    r = np.random.default_rng(seed); P = np.asarray(P, float); n = len(P); o = dots("Near lanterns", np.column_stack([P[:, 0], P[:, 1], 0 * P[:, 0]])); gold, amber = (np.array(C_(c)) for c in ("#ffc069", "#ff8a2c")); u = r.random((n, 1))
    for k, v, ty in (("ph", r.uniform(0, math.tau, n), "FLOAT"), ("go", r.uniform(.45, .62, n), "FLOAT"), ("yaw", r.uniform(0, 6.3, n), "FLOAT"), ("size", r.uniform(1.35, 1.75, n), "FLOAT"), ("kind", np.arange(n) * 5 % 6, "INT"), ("tip", gold * (1 - u) + amber * u, "FLOAT_COLOR"), ("light", r.uniform(2.6, 4.2, n), "FLOAT")): tag(o, k, v, ty)
    g = Geo("Near"); T = g.T; ph = g.at("ph"); g.move(offset=vec(g.t, (T * .3 + ph).sin() * .05, g.at("go") * (T - when), (T * 1.3 + ph).sin() * .012 + .02)); g.dress(lightboxes(), g.at("kind", "INT"), vec(g.t, (T * 1.1 + ph).sin() * .07, (T * 1.4 + ph * 1.7).sin() * .07, g.at("yaw") + (T * .23 + ph).sin() * .5), g.at("size")); return g.on(o)
nearlights([(-24.35, 370.7), (-19.55, 372.3), (-23.1, 374.4), (-17.9, 375.), (-26.6, 376.1), (-20.6, 377.6), (-24.2, 380.2), (-15.2, 379.), (-29., 381.5), (-18.8, 384.)], 23.2)

# ---------------------------------------------------------------- the town: rows of merchants' houses back to back, bending with the canal
ROWS = [("sake", 10.5, 2), ("lamps", 8., 2), ("fruit", 9., 2), ("tea", 8.5, 3), ("rice", 10., 2), ("fish", 9., 2), ("dyes", 8.4, 2), ("coin", 7.6, 2), ("greens", 8., 2), ("tea", 12., 3), ("sake", 11., 3), ("lamps", 9., 2)]
town = collection("town"); wide_ = [w for _, w, _ in ROWS] + [9.4, 10.4]
for i, (trade, w, f) in enumerate(ROWS): machi(f"H{i:02d}", town, w, 9., f, trade, i, lit=.75, wall=(LIME, "#8d7a68", "#6d5a55")[i % 3])
[store(f"H{12 + i}", town, w, 11., 7.4 + i, i) for i, w in enumerate((9.4, 10.4))]
SHOPS = ("fish", "sake", "tea", "lanterns", "umbrellas", "cloth", "pottery", "noodles", "greens", "tools"); wide_ += [7.7] * len(SHOPS)
[shop(f"H{14 + i}", t, floors=2 + (i % 4 == 2), seed=60 + i, col=town) for i, t in enumerate(SHOPS)]; said("houses", sum(len(o.data.polygons) for o in town.objects))
def streets(seed=4):
    """Where every house stands: rows facing the water, then rows facing the streets behind."""
    r = np.random.default_rng(seed); out = []
    for e in (-1, 1):
        for row, (off, face) in enumerate([(9.2, 1), (19.6, -1), (34., 1), (44.4, -1), (59., 1), (69.4, -1), (84., 1), (94.4, -1), (110., 1), (120.4, -1), (136., 1), (146.4, -1), (163., 1), (173.4, -1), (190., 1), (200.4, -1)]):
            y = -340. + r.uniform(0, 8)
            while y < MOUTH - 12:
                quiet = e < 0 and row < 1 and 4 < y < 100; i = int(r.choice([12, 13, 7, 4, 12, 13])) if quiet else 14 + int(r.integers(len(SHOPS))) if row < 1 and -112 < y < 250 else int(r.integers(0, 14 if row else 12)); y += wide_[i] / 2; b = float(mid(y)) + e * float(half(y)); t_ = math.atan((float(mid(y + 1)) + e * float(half(y + 1))) - b); x = b + e * (off - 4.2 * (i > 13) + r.uniform(-.25, .25)); yy = y; y += wide_[i] / 2 + r.choice([.25, .5, 1.6], p=[.6, .25, .15])
                if e > 0 and (12 < yy < 82 and x < DOCK[2] + 5 or yy <= 12 and yy > -16 and x < 30 or abs(x - 67) < 34 and abs(yy - 170) < 36): continue
                if row and r.random() < .05: continue
                out.append((x, yy, QUAY + .1, -e * math.pi / 2 * face - t_ + (0 if face > 0 else 0), i, r.uniform(.96, 1.08)))
    return np.array(out)
H = streets(); stand("Town", H[:, :3], town, yaw=H[:, 3], size=H[:, 5], kind=H[:, 4].astype(int)); said("town", len(H))
part("jane_fields.py")
for i, (x, y) in enumerate([(bank(y, e) + e * 2.6, y) for e in (-1, 1) for y in (np.arange(-92, 250, 10.) if e > 0 else np.r_[np.arange(-92, 4, 10.), np.arange(104, 250, 14.)])]): glowball(f"Street {i}", (float(x), float(y), QUAY + 2.7), 150, "#ff9a4c", .3)

# ---------------------------------------------------------------- the great roof on the right, the tea house over our heads
hall = treasury("Treasury", 48., 28.); hall.location = (67, 172, QUAY); hall.rotation_euler = (0, 0, math.radians(-60))
tea, lit_, _ = teahouse("Tea house"); tea.rotation_euler = (0, 0, -math.pi / 2); tea.location = (16.05, 10.7, 0); [glowball(f"Room {i}", (16.05 + p[1], 10.7 - p[0], p[2]), 26, "#ffb060", .2) for i, p in enumerate(lit_)]; said("tea house")

# ---------------------------------------------------------------- boats
ricebarge("Rice barge", at=(20.5, 58., 0), foot=4.9); [spot(f"Sail light {i}", (20.5 + x, 51.5, 1.8), (20.5 + x * .8, 57, 12.), 420, "#ffb070", 1.2) for i, x in enumerate((-4.6, 0, 4.6))]
partyboat("Party boat", at=(19.2, 45., 0), yaw=math.radians(-10), pics=(("jane-1", "jane-1.webp", -3.5, 7.5),), tall=4.9); said("boats")

part("jane_quay.py")
# Lamps hung under the first bridge show its carpentry as the camera slips beneath.
gp_lamps("Under the first bridge", [(x, y, QUAY + z) for x, z in ((-8.6, 2.5), (8.6, 2.5), (-4.6, 3.7), (4.6, 3.7)) for y in (-1.5, 1.5)], "amber", .8, 70.)
for o in S.objects:                                                                           # lamps light things; what glows is modelled
    if o.type == "LIGHT": o.visible_camera = o.visible_glossy = False
def aim(at, az, pitch, lens, roll=0.): d = heading(az, pitch); look(at, tuple(np.array(at) + d * 100), lens, roll)
V = lambda at, az, pitch, far=60.: tuple(np.array(at, float) + heading(az, pitch) * far)
shot = opt("--shot", "fly")
if shot == "fly":
    v = lambda f, p, az, el, lens=24., roll=0.: (f, p, V(p, az, el), lens, roll); rest_ = V(REST, -4, -2.8)
    flight([v(1, (-168, -300, 158), 52, -19, 24, 2), v(20, (-138, -262, 140), 44, -23, 23.6, -1.5), v(33, (-101, -221, 104), 24, -22.5, 23, -5.5), v(46, (-60, -176, 62), 8, -17, 22.6, -3.5), v(57, (-31, -133, 28), 14, -11, 22.4, 2.5), v(68, (-19, -100, 11.6), 25, -4, 22, 5.),
            v(80, (-9.8, -73, 5.4), 14, .5, 22, -2.5), v(91, (-4.6, -52, 4.), 0, 1.8, 22, -4.), v(103, (-1.6, -30, 3.7), 7, 1.6, 22, 2.5), v(116, (.2, -9.4, 3.5), 5, 3.4, 22, 2.), v(127, (1.1, 1.2, 4.), -3.4, 3.2, 22.6, -1.6), v(138, (2.4, 5.6, 9.2), -6.4, -.2, 24.4, -1.), (150, REST, rest_, 26, 0),
            (240, REST, rest_, 26, 0), (330, REST, rest_, 26, 0),
            v(345, (3., 14, 13.), -2, -4.5, 25.4, .6), v(360, (2.2, 34, 7.6), 4, -3, 24, 2.4), v(374, (.6, 60, 4.3), 7, 0, 23, 2.), v(388, (-2., 92, 4.2), -5, 3, 22.4, -3.4), v(402, (-9, 126, 7.), -15, 6.5, 22, -4.4), v(415, (-19, 160, 17.), -5, 6, 22, 3.), v(428, (-25, 196, 33), 13, 1.5, 22.6, 6.),
            v(441, (-28, 236, 47), 19, -3, 23, 2.4), v(454, (-22, 284, 53), 6, -3.6, 23.6, -4.), v(467, (-8, 332, 52), -1, -1.6, 24, -2.), v(480, (-2, 380, 50), 1, -.6, 24, 0)], every=3, marks=[("arrive", 1), ("rest", 150), ("leave", 330)])
# no mist at either end: the first picture is the wooden town on GAMBIT's table (joins.py, model) and the last one goes under water (dive)
if shot == "b": aim(REST, -4., -2.8, 26.)
if "carve" in args: part("jane_carve.py"); carve()
finish("jane")
