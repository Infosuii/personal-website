# The way in: out of a cherry's crown, over the roofs of a fishing village at dawn, past its carp streamers, low across the bay and through the gate.
def ab_south(X, Y):
    X, Y = np.broadcast_arrays(np.asarray(X, float), np.asarray(Y, float)); d = -150. + 6.5 * fbm2(X / 36, 0 * X + 1.3, 3, 4) + 1.5 * fbm2(X / 7, Y / 7, 3, 6) - Y; w, f = fbm2(X / 27, Y / 27, 4, 12), fbm2(X / 3.4, Y / 3.4, 4, 13)
    z = 1.7 * ss(0, 11, d) + 3. * ss(29, 37, d + 2 * w) + 3.6 * ss(63, 73, d + 4 * w) + 24. * ss(78, 170, d) ** 1.25 + 17 * ss(34, 88, abs(X) + 5 * w) * ss(6, 60, d); z = z + w * 1.7 * ss(12, 40, d) + f * .16 * ss(2, 12, d)
    return np.where(d > 0, z, np.maximum(d * .13, -3.4)) + .02 * f
LANE = bend_(np.array([(-15., -262, 0), (-11.5, -241, 0), (-6.5, -221, 0), (-1.5, -203, 0), (1.6, -186, 0), (2.8, -169, 0), (2.3, -152.5, 0)]), 260)
def off_lane(x, y):
    i = np.abs(np.asarray(y)[..., None] - LANE[None, ::4, 1]).argmin(-1); return np.asarray(x) - LANE[::4, 0][i]

def village():
    global SOUTH
    SOUTH = Land((-96., 96., -336., -134.), .95 if QUICK else .48, ab_south); SOUTH.build("South shore", rock("South shore turf", "#1b1a16", "#4a4034", "#8d7d62", "#7f9a3e", .82, "#4a6a2c", wet=.1, scale=2.2, soil="#6b5238"))
    at = lambda x, y, h=0.: np.stack([np.asarray(x, float), np.asarray(y, float), np.asarray(SOUTH.at(np.asarray(x, float), np.asarray(y, float)), float) + h], -1)
    r = np.random.default_rng(5)
    # the lane: trodden earth with flat stones, steps where the ground does
    u = np.linspace(-1, 1, 13); e = np.gradient(LANE[:, :2], axis=0); e /= np.linalg.norm(e, axis=1)[:, None]; e = np.stack([e[:, 1], -e[:, 0]], 1); L2 = LANE[:, None, :2] + e[:, None] * (u * 1.75)[None, :, None]
    def earth_(t): P, up = where_(t); a, b = noise(t, P, 1.1, 5, .65), noise(t, P, 14., 4, .7); return pbr(t, mix(t, a * .6 + b * .4, C_("#5a4430"), C_("#b0906a")), .9, a * .03 + b * .008, spec=.2)
    skin("Lane", np.concatenate([L2, (SOUTH.at(L2[..., 0], L2[..., 1]) + .05 - .16 * abs(u) ** 6)[..., None]], -1), material("Trodden earth", earth_), {}, True)
    k = Works(31); P = steps_(at(LANE[:, 0], LANE[:, 1], .02), .92)
    for i, p in enumerate(P[4:]): th_stone(k, p + (r.uniform(-.5, .5), 0, .03), (r.uniform(.7, 1.2), r.uniform(.5, .74), .16), "#8f8b80", r.uniform(-.4, .4), .3, 8, .06, i % 30)
    k.done("Lane stones")
    # houses either side, fronts to the lane; the same few seen from different sides
    col = collection("Village"); kinds = (("fish", 7.2, 1), ("tea", 7.4, 2), ("lanterns", 6.8, 1), ("sake", 7.8, 2), ("greens", 6.6, 1))
    for i, (t, w, f) in enumerate(kinds): shop(f"V{i} {t}", t, w=w, floors=f, seed=40 + i, d=7.2, lit=.8, col=col)
    spots = [(-1, -163.5, 0), (1, -166., 1), (-1, -173.2, 2), (1, -176.4, 4), (-1, -183.4, 3), (1, -187., 0), (-1, -194., 4), (1, -198., 2), (-1, -205.5, 1), (1, -209.5, 3)]; H = []
    for s_, y, q in spots: x = float(np.interp(y, LANE[:, 1], LANE[:, 0])) + s_ * 4.3; a = math.pi / 2 if s_ < 0 else -math.pi / 2; H.append((*at(x, y)[:2], float(at(x + s_ * 1.5, y)[2]) + .02, a, q))
    H = np.array(H); stand("Houses by the lane", H[:, :3], col, yaw=H[:, 3], size=1., kind=H[:, 4].astype(int))
    B = [(-24, -171, .5, 1), (-27, -189, 1.2, 0), (24, -172, -.7, 3), (27, -193, -1.4, 2), (-22, -207, 1.9, 2), (22, -214, -2., 1), (-41, -178, .9, 4), (43, -181, -1., 0), (39, -205, -1.8, 3), (-40, -202, 1.5, 3)]; B = np.array(B, float); stand("Houses on the hill", at(B[:, 0], B[:, 1], -.12), col, yaw=B[:, 2], size=.97, kind=B[:, 3].astype(int))
    for x, y, p in ((.4, -166, 120), (1.4, -178, 120), (-.4, -192, 120), (-3., -205, 120)): glowball("Doorway light", at(x, y, 2.2), p, "#ffb061", .3)
    hearth = bpy.data.objects.new("Hearths", None); S.collection.objects.link(hearth); [bt_smoke(hearth, f"Breakfast fire {i}", tuple(at(x, y, 7.6)), h=h, w=1.5, thick=.26, drift=.3, seed=i) for i, (x, y, h) in enumerate(((-9, -174, 13.), (11, -188, 15.), (-26, -190, 14.), (25, -173, 12.)))]
    # carp streamers for the children's day, on poles taller than the roofs
    SCALE = lambda ground_, edge, belly="#fbf3e4": (lambda t: koi_cloth(t, C_(ground_), C_(edge), C_(belly)))
    for j, (x, y, h) in enumerate(((-6.2, -170.5, 13.), (9.4, -181., 14.), (-10.6, -191., 13.5), (10.8, -160.5, 12.5), (-13.2, -157.5, 12.), (17., -198., 14.))):
        b = at(x, y, -.4); m = Works(50 + j); m.pole(b, b + UP * (h + .4), .085, "#a07a4c", .05, 12, kind="wood"); c = b + UP * (h + .4); a = np.linspace(0, math.tau, 13)[:-1]
        m.path([c, c + UP * .5], .03, "#d9a441", 8, kind="metal"); [m.beam(c + UP * .12, c + UP * .12 + np.array((0, math.cos(q), math.sin(q))) * .46, .05, .012, "#d9a441", kind="metal") for q in a]; ring(m, c + UP * .12, .3, .016, "#c5301c", 28, "metal", tilt=math.pi / 2, yaw=math.pi / 2); m.done("Streamer pole")
        for q, (dz, L, g_, e_) in enumerate(((.35, 4.4, None, None), (1.75, 5.4, "#1c2333", "#8fa3c4"), (3.3, 4.6, "#c9281c", "#f3b0a0"), (4.7, 3.8, "#2560b8", "#a9cdf2"), (5.9, 3., "#2e8a56", "#b6e6c0"))[: 5 if j % 2 == 0 else 4]):
            streamer(f"Carp {j}{q}", c - UP * dz + np.array((-.12, .06, 0)), L * (.92 + .1 * (j % 3)), None if g_ is None else material("Carp " + g_, SCALE(g_, e_)), j * 1.7 + q * .9)
    # the beach: boats drawn up and afloat, racks of fish, nets hung to dry, a fire of driftwood
    f = fisher("Night's catch", 3, True, True); f.location = (17.5, -141.5, .0); f.rotation_euler[2] = 2.2
    for n_, (x, y, a, z, l) in enumerate(((-8.5, -140.5, 1.2, .02, "traps"), (9.4, -136.5, .9, .02, "market"), (-14.5, -152.6, 1.75, .28, "wood"))): b = sampan(f"Beach boat {n_}", 20 + n_, n_ < 2, l); b.location = (x, y, z if z < .1 else float(SOUTH.at(x, y)) + .12); b.rotation_euler = (0 if z < .1 else .06, 0, a)
    k = Twn(33); put_ = lambda n, x, y, yaw=0., size=1., seed=1: k.set(n, tuple(at(x, y, .0)), yaw, size, seed)
    for n, x, y, a in (("fishrack", 7.6, -156.2, .2), ("fishrack", 10.4, -157., .1), ("netpoles", -6.4, -157.4, .1), ("netpoles", -9.8, -158.4, -.1), ("bt_netpile", 5.4, -153.6, .6), ("cartload", -2.4, -158.6, 1.8), ("bt_trap", 5., -155.4, .2), ("eeltraps", 6.1, -154.8, 1.1), ("casks", 6.6, -160.4, .4), ("crate", -3.6, -156.6, .3), ("bt_basketiwashi", 4.9, -157.6, 0), ("bt_pailsaba", 4.3, -156.9, .5), ("barrel", -4.4, -160.6, 0), ("firebasket", -4.6, -154.6, 0), ("twn_shrine", 7.2, -203.5, -1.4), ("bt_anchor", 1.0, -152.2, .8), ("umbrellabarrel", -2.9, -176.8, 1.5), ("twn_firewood", 6.1, -193, -1.5)): put_(n, x, y, a)
    for i in range(70): x, y = r.uniform(-26, 26), r.uniform(-157, -149.5); q = r.uniform(.12, .7) ** 1.2; th_stone(k, tuple(at(x, y, q * .08)), (q * 1.4, q, q * .6), r.choice(["#8a857a", "#6f6e6a", "#9b9484"]), r.uniform(0, 6), .55, 7, .08, i % 40)
    k.done("Things on the beach")
    m = Works(34)
    for s_ in (-1, 1):
        for i, y in enumerate(np.arange(-156., -214, -9.5)): x = float(np.interp(y, LANE[:, 1], LANE[:, 0])) + s_ * 2.35; toro(m, at(x, y, -.04), .82, 5.); (i % 2 == 0) and glowball("Lane lantern", at(x, y, 1.25), 24, "#ffb060", .1)
    m.done("Lane lanterns")
    # a jetty with lamps, the flight passes beside it
    j_ = Works(35)
    for i in range(34): j_.box((6.2, -150.5 + i * .46, .62), (1.9, .43, .05), np.array(C_("#8f7d68")) * r.uniform(.75, 1.15), r.normal(0, .01), kind="planks")
    for i in range(7):
        for s_ in (-1, 1): th_pole(j_, (6.2 + s_ * .98, -150.3 + i * 2.55, -2.4), (6.2 + s_ * .98, -150.3 + i * 2.55, 1.0 + .5 * (i % 2)), .09, "#4d3b2a", .08, "bark", .003)
    j_.done("Jetty"); string_of("Jetty lamps", [np.array([(5.1, -149.6, 2.1), (5.1, -142.4, 1.9), (5.1, -135.4, 2.1)])], lamps("Paper lamps", "round", "#ff9a4a", "#ffe0a4", 6.), 1.15, .62)
    # cherry trees behind everything, a few between the houses, and the one we come out of
    trees = treecol('sakura', 'forest', 3, 11); x, y = scatter(620, (-92., 92., -332., -160.), lambda x, y: (abs(off_lane(x, y)) > 14.) & (np.min([np.hypot(x - a, y - b) for a, b in B[:, :2]], 0) > 8.5) & (ab_south(x, y) > 3.), 41); n = min(150, len(x)); x, y = x[:n], y[:n]
    t = np.array([C_(c) for c in ("#ffd9e2", "#ffc2d2", "#fff1f2", "#f9b4c8")])[r.integers(0, 4, n)]; plant("Cherries on the hill", at(x, y, -.2), trees, np.column_stack([r.normal(0, .03, (n, 2)), r.uniform(0, 6.28, n)]), r.uniform(.7, 1.2, n), .012, .012, seed=3, tip=t, root=t * .7)
    q = np.array([(-7.8, -167.5), (8.4, -171.6), (-6.9, -178.2), (9.6, -192.6), (-9.4, -199.6), (6.2, -204.2), (-12., -212.), (4.6, -218.)]); t = np.tile(np.array(C_("#ffdbe3")), (len(q), 1)); plant("Cherries by the lane", at(q[:, 0], q[:, 1], -.15), treecol('sakura', 'hero', 2, 11), np.column_stack([0 * q, r.uniform(0, 6, len(q))]), r.uniform(.62, .82, len(q)), .012, .012, seed=4, tip=t, root=t * .7)
    c = cherry("Cradle", 14., 11., None, 3); c.location = tuple(at(-13.2, -247., -.2)); x, y = scatter(3800, (-60, 60, -300, -156), lambda x, y: (abs(off_lane(x, y)) > 2.6), 43)
    x, y = x[:2600], y[:2600]; grow("Grass by the lane", at(x, y, -.05), tufts, ["#8fae4a", "#a9bf5e", "#6f9440"], "#2f4a24", size=(.8, 1.7), seed=44); near_ = abs(off_lane(x, y)) < 9; grow("Flowers by the lane", at(x[near_], y[near_], -.03), plants("clover", 3, 7), ["#fff3da", "#ffc7d6", "#ffe06a"], "#476a2c", size=(1.1, 2.), seed=45)
    return at

def koi_cloth(t, ground_, edge, belly):
    """Dyed scales in rows, a pale belly, a round eye, stripes toward the tail; light comes through the cotton."""
    uv = node(t, "ShaderNodeUVMap", 0, True); u, v, _ = uv.split(); q = u * 17.; f = q.fract(); row = q - f; w = (v * 13. + (row * .5).fract()).fract() - .5; d = (f * f + w * w * 2.6) ** .5; arc = 1. - smooth(t, .04, .15, (d - .74).abs()); side_ = (v * math.tau).sin()
    c = mix(t, arc * .85, ground_, edge); c = mix(t, smooth(t, -.42, -.62, side_), c, belly); stripes = smooth(t, .3, .5, ((v * math.tau * 9.).sin() * .5 + .5)); c = mix(t, smooth(t, .84, .88, u) * stripes, c, edge); c = mix(t, smooth(t, .165, .15, u), c, tuple(a_ * .96 for a_ in belly)); c = mix(t, smooth(t, .035, .028, u), c, tuple(a_ * .7 for a_ in ground_))
    for a in (.09, .41): e = ((u - .085) * (u - .085) * 46. + (v - a) * (v - a) * 46.) ** .5; c = mix(t, smooth(t, .34, .31, e), c, C_("#fdfaf2")); c = mix(t, smooth(t, .2, .17, e), c, C_("#0e0d12"))
    return surface(t, c, .8, spec=.1, through=.45, emit=c * .05)
def bands_(t):
    uv = node(t, "ShaderNodeUVMap", 0, True); u, v, _ = uv.split(); q = v * 5.; k = q - q.fract(); c = C_("#c9281c")
    for i, h in enumerate(("#f5efe2", "#e0a92f", "#2560b8", "#2e8a56")): c = mix(t, smooth(t, i + .5, i + .52, k), c, C_(h))
    return surface(t, c, .8, spec=.1, through=.45, emit=c * .05)
def streamer(name, at, L, mat, seed):
    """An open-mouthed tube of cotton that swims in the wind. Without a material it is the five-coloured streamer that flies on top."""
    n, m = 46, 25; u, a = np.linspace(0, 1, n), np.linspace(0, math.tau, m); D = np.array((WIND[0], WIND[1], 0.)); D /= np.linalg.norm(D); e = np.array((D[1], -D[0], 0.)); fish = mat is not None
    R = L * (.092 * (.74 + .44 * np.sin(np.clip(u * 1.5, 0, 1) * math.pi * .72)) * (1 - .52 * ss(.5, .86, u)) + (.05 * ss(.86, 1., u) if fish else 0)) if fish else L * np.full(n, .05); flat = 1 - (.62 * ss(.6, .95, u) if fish else 0 * u)
    P = np.asarray(at, float) + D * (L * u)[:, None, None] + e * (np.cos(a)[None] * (R * flat)[:, None])[..., None] + UP * (np.sin(a)[None] * R[:, None] * (1 + (.5 * ss(.86, 1., u) if fish else 0 * u))[:, None] - (L * .11 * u ** 1.7)[:, None])[..., None]
    uv = np.stack(np.broadcast_arrays(u[:, None], (a / math.tau)[None]), -1).reshape(-1, 2); f = grid(n, m)
    if not fish: j = f[:, 0] % m; f = f[~((j % 5 == 4) & (f[:, 0] // m > 5))]
    o = mesh(name, P.reshape(-1, 3), f, mat or material("Five colours", bands_), True, uv, {"u": np.repeat(u, m)}); g = Geo(name); T, w = g.T, g.at("u"); ph = w * 7.4 - T * 6.2 + seed * 1.9; s_ = (ph.sin() * .62 + (ph * 1.83 + .7).sin() * .27) * w * (L * .085); z = ((ph * .8 + 1.2).sin() * .5 + (T * .9 + seed).sin() * .5) * w * (L * .05)
    g.move(offset=vec(g.t, s_ * float(e[0]), s_ * float(e[1]), z)); g.on(o); k = Works(1); [k.path([np.asarray(at) + np.array((.12, -.06, 0)), np.asarray(at) + D * .06 + e * math.cos(b) * R[0] + UP * math.sin(b) * R[0]], .008, "#efe6d2", 4, kind="rope") for b in (.5, 2.6, 4.7)]; k.done(name + " strings")

at_south = village(); g = torii("Village gate", 15., 14., seed=3); g.location = (-2., -80., 0.)
string_of("Gate lamps", [np.array([(-8.2, -80.6, 9.4), (-2., -80.8, 8.2), (4.2, -80.6, 9.4)])], lamps("Gate paper", "round", "#ff7a34", "#ffd890", 9.), 1.7, 1.1); said("village")

def come_home():
    G = lambda x, y, h: (x, y, float(SOUTH.at(x, y)) + h); v = lambda f, p, az, el, lens=24., roll=0.: (f, p, tuple(np.array(p) + heading(az, el) * 60.), lens, roll); rest_ = tuple(EYE + (0, 100, 100 * TILT))
    flight([v(1, G(-13.6, -246.4, 9.2), 13, -9, 24, -3), v(10, G(-12.4, -239, 9.6), 17, -11, 24, -4), v(24, G(-8.2, -221, 9.4), 20, -12.5, 23, -2.4), v(40, (-1.6, -199, 12.2), -5, -9.5, 22, 4.2), v(56, (1.9, -177, 9.6), -13, -7.2, 22, 4.6), v(70, (2.6, -157, 5.6), 5, -4.6, 22, -2.6),
            v(83, (1.8, -137, 2.5), 4, -1.2, 22, -4.2), v(96, (-.4, -111, 1.75), -10, .5, 22, -2.2), v(109, (-2., -84, 2.), -4., 1.6, 22.4, 1.6), v(121, (-2.1, -58, 2.35), 8, 1.8, 23, 3.4), v(133, (-1.3, -28, 2.7), 6.4, 1.7, 23.6, 1.8), v(143, (-.35, -7.4, 2.88), 1.5, 1.6, 24, .3), (150, tuple(EYE), rest_, LENS, 0.),
            (240, tuple(EYE), rest_, LENS, 0.), (330, tuple(EYE), rest_, LENS, 0.), v(350, (-.6, -5.5, 4.6), -.3, .6, 24), v(380, (-3.2, -24, 13.), -1.4, -1.8, 23.4), v(420, (-8., -58, 30.), -3., -3.6, 22.6), v(455, (-13., -96, 50.), -4., -3., 22.), v(480, (-16., -122, 64.), -4.4, -.6, 22.)], every=2, marks=[("arrive", 1), ("rest", 150), ("leave", 330)])
    # soft pink at the very beginning, clear air from there on
    u = dial["haze"].outputs[0]
    for f, d in ((1, .1), (9, .05), (20, .006), (34, .0006), (60, 0.), (470, 0.), (480, 0.)): u.default_value = d; u.keyframe_insert("default_value", frame=f)
come_home(); said("the way in")
