# Everything beyond the point: the sky, the mountain, the shores of the lake and the places of the journey standing on them.

# ---------------------------------------------------------------- colours as they will be seen
def ab_view(c, ev, sat=1.1):
    """What the finished picture shows of a colour in the scene: exposure, a little more saturation, then the film's own curve."""
    m = c.max(-1, keepdims=True); c = np.maximum(m - (m - c) * sat, 0) * 2. ** ev; return np.array(AB_FILM.applyRGB(c.astype("f4").ravel().tolist())).reshape(c.shape)
def ab_seen(*hexes, ev=None):
    """The other way round: colours to put in the scene so that these come out."""
    ev = S.view_settings.exposure if ev is None else ev; T = np.array([[int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)] for h in hexes]); x = np.log(T ** 2.2 * 1.6 + .004)
    for _ in range(60):
        f = ab_view(np.exp(x), ev); J = np.stack([(ab_view(np.exp(x + np.eye(3)[i] * .01), ev) - f) / .01 for i in range(3)], -1); A = np.swapaxes(J, 1, 2) @ J + np.eye(3) * 2e-4; x = np.clip(x + .7 * np.linalg.solve(A, (np.swapaxes(J, 1, 2) @ (T - f)[..., None]))[..., 0], -9, 2.6)
    return [tuple(float(v) for v in c) for c in np.exp(x)]
def ab_film():
    import PyOpenColorIO as O
    t = O.DisplayViewTransform(); t.setSrc("Linear Rec.709"); t.setDisplay("sRGB"); t.setView("ACES 1.3"); return O.Config.CreateFromFile(bpy.utils.resource_path("LOCAL") + "/datafiles/colormanagement/config.ocio").getProcessor(t).getDefaultCPUProcessor()
AB_FILM = ab_film()

# ---------------------------------------------------------------- sky
def ab_sky(low=("#e3a3ae", "#ffb98f"), mid=("#f4bfb6", "#ffd0a8"), pale=("#ecd9cb", "#f8e3c6"), high="#93c9bf", top="#3f8f97", lit=("#ffd9cf", "#ffe9c9"), shade="#c79fb4", clouds=.8):
    """Rebuilds the kit's sky for this one morning. Colours are as seen; pairs run from the side away from the sun to the side of the sun."""
    two_ = lambda c: ab_seen(*c); low, mid, pale, lit = map(two_, (low, mid, pale, lit)); high, top, shade = ab_seen(high, top, shade)
    t = sky; t.nodes.clear(); i, o = t.nodes.new("NodeGroupInput"), t.nodes.new("NodeGroupOutput"); q = now(t); d = E(t, i.outputs[0], True).unit(); x, y, z = d.split(); s = q["sun"].split(); side = ((x * s[0] + y * s[1]) * (1. / 1.) / ((x * x + y * y) ** .5 + 1e-4) * .5 + .5).sat() ** 3.4; h = z.max(0.); two = lambda c: mix(t, side, c[0], c[1])
    c = mix(t, smooth(t, 0., .1, h), two(low), two(mid)); c = mix(t, smooth(t, .05, .16, h), c, two(pale)); c = mix(t, smooth(t, .12, .33, h), c, high); c = mix(t, smooth(t, .3, .8, h), c, top)
    a = x._m("ARCTAN2", y); T = q["time"]; p = vec(t, a * 1.5 + T * .0016, h * 9., 3.7); w = noise(t, p * (.8, .6, 1.), 1.3, 4, .55, 1); p = p + (w - .5) * (1.1, .9, 0.)
    n = noise(t, p * (.55, 1.15, 1.), 1.25, 8, .6); fine = noise(t, p * (1.1, 5.5, 1.), 1.7, 6, .62); body = smooth(t, .5, .68, n * .78 + fine * .26 - (h - .17).abs() * .5) * smooth(t, .035, .1, h) * (1. - smooth(t, .42, .62, h))     # long brushed streaks
    r = noise(t, vec(t, a * 5. + h * 7. + T * .003, h * 26. - a * 2., 1.) + (w - .5) * 1.4, 1.2, 6, .6); rip = smooth(t, .55, .76, r) * smooth(t, .47, .62, noise(t, p * (.45, .5, 1.), 1.9, 3, .5)) * smooth(t, .2, .34, h) * (1. - smooth(t, .6, .8, h)) * .55      # mackerel sky above
    u = noise(t, p * (.55, 1.15, 1.) + (0., .22, 0.), 1.25, 5, .6); edge = smooth(t, -.02, .13, n - u + .035); cc = mix(t, (edge * .75 + side * .35).sat(), shade, two(lit)); c = mix(t, (body * clouds).sat(), c, cc); c = mix(t, rip * clouds, c, two(lit))
    g = d.dot(q["sun"]).max(0.); c = c + q["glow"] * (g ** 26. * .34 + g ** 180. * .5); t.links.new(c.k, o.inputs[0])

def ab_air(deep="#6f7fae", blue="#a7a2c8", gold="#e9b7a4", rose="#efc3c4", warm="#ffdcbc", clear=24000., ceiling=1100.):
    """Rebuilds the kit's air: low mist that takes the colour of the sunrise, and behind it a lavender distance that thins out with height."""
    deep, blue, gold, rose, warm = ab_seen(deep, blue, gold, rose, warm); t = air; t.nodes.clear(); i, o = t.nodes.new("NodeGroupInput"), t.nodes.new("NodeGroupOutput"); q = now(t); eye = node(t, "ShaderNodeNewGeometry", "Incoming", True) * -1.; far = node(t, "ShaderNodeCameraData", "View Distance"); z = node(t, "ShaderNodeNewGeometry", "Position", True).split()[2]; e = eye.split(); s = q["sun"].split(); side = ((e[0] * s[0] + e[1] * s[1]) * .5 + .5).sat() ** 3.
    m = q["mist"].split(); k = e[2] * far * m[1]; k = k + (k.abs() * -1. + .003).max(0.); low = m[0] * ((z - e[2] * far - m[2]).max(-2.) * m[1] * -1.).exp() * far * ((1. - (k * -1.).exp()) / k); j = z.max(1.) * (1. / ceiling); high = far * (1. / clear) * ((1. - (j * -1.).exp()) / j); tau = low.min(14.) + high + q["haze"] * far
    thick = 1. - (tau * -1.).exp(); tint = mix(t, low / (tau + 1e-5), mix(t, side, blue, gold), mix(t, side, rose, warm)); tint = mix(t, smooth(t, .05, .8, thick), mix(t, side * .6, deep, gold), tint); x = t.nodes.new("ShaderNodeMixShader"); put(t, x.inputs[0], (thick * (node(t, "ShaderNodeLightPath", "Is Camera Ray") + node(t, "ShaderNodeLightPath", "Is Glossy Ray")).sat()).sat()); t.links.new(i.outputs[0], x.inputs[1]); t.links.new(emit(t, tint, 1.), x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0])

# ---------------------------------------------------------------- the mountain
def ab_cone(n=1150, half=3900., back=900., seed=2):
    """A lone volcano one unit high, seen from the south: concave flanks, a level, chipped rim, and ribs that run from it and divide on their way down."""
    x = np.linspace(-half, half, n, dtype="f4"); m = int(n * (half + back) / (2 * half)); y = np.linspace(-half, back, m, dtype="f4"); X, Y = np.meshgrid(x / 1000., y / 1000.); st = float(X[0, 1] - X[0, 0]); w1, w2 = fbm2(X * .8, Y * .8, 4, 3), fbm2(X * .8, Y * .8, 4, 9); r = np.hypot(X + w1 * .12, Y + w2 * .12); an = np.arctan2(Y + w2 * .12, X + w1 * .12); r0 = .27 + .02 * np.sin(an * 2 + .5); s = np.maximum(r - r0, 0)
    Z = .85 * np.exp(-s / 1.55) + .15 * np.exp(-s / 4.4); Z += (.013 * np.sin(an * 2 + 2.6) + .007 * np.sin(an * 5 - .4) + .007 * perlin2(np.cos(an) * 5, np.sin(an) * 5, 5)) * np.exp(-(s / .34) ** 2) - .06 * np.clip(1 - (r / r0) ** 2, 0, 1)
    rib = np.zeros_like(Z); wt = 1e-6; th = an + .16 * w1 + .1 * fbm2(X * 2.3, Y * 2.3, 3, 31); c, s_ = np.cos(th), np.sin(th)
    for i, (k, a, r1) in enumerate(((3.2, 1., 0.), (6.4, .7, .1), (12.5, .5, .3), (25., .34, .75), (50., .22, 1.5))): v = 1 - np.abs(perlin3(c * k, s_ * k, np.log(r + .3) * 1.7 + i * 5.3, seed + i)) * 2.6; g = a * ss(r1 * .6, r1 + .25, r); rib = rib + v * g; wt = wt + g
    rib = rib / wt; amp = .046 * ss(.12, 1.1, s) * (.28 + .72 * ss(3.4, .9, s)); Z = Z + (rib - .55) * amp; Z2, f = erode(X, Y, Z, st, 5.2, .0065, 3.2, .9, 4, .55, ss(.1, .9, s) * ss(3.8, 1.2, s), seed + 40); e = ss(.0, .16, 1 - np.abs(X) / X.max()) * ss(0., .12, (Y - Y.min()) / -Y.min()); return X * 1000, Y * 1000, Z2 * e - .012 * (1 - e), np.clip(rib, 0, 1), st * 1000
def ab_volcano(at, sun_, H=2150., seed=2, line=.25):
    X, Y, Z, rib, st = ab_cone(seed=seed); P = np.stack([X + at[0], Y + at[1], Z * H + at[2]], -1); cav = np.clip((Z - blur(Z, 3)) * 260 + .5, 0, 1); snow = (.72, .6, .6)
    def make(t):
        q = now(t); p, up = where_(t); n = node(t, "ShaderNodeNewGeometry", "Normal", True); h, f, c1 = (attr(t, a, out="Fac") for a in ("tall", "flow", "cav")); a = noise(t, p, .0032, 6, .62); b = noise(t, p, .021, 7, .68)
        lay = smooth(t, line - .05, line + .07, h - (f - .45) * .3 + (a - .5) * .16 + (b - .5) * .07); rock_ = smooth(t, .62, .86, f * .6 + (1. - up) * .55 + (b - .5) * .5 + (a - .5) * .4 - smooth(t, .3, .85, h) * .24); trees = 1. - smooth(t, line * .5, line * .95, h + (a - .5) * .16 + (b - .5) * .06)
        c = mix(t, trees, mix(t, b, (.06, .045, .06), (.17, .125, .13)), mix(t, noise(t, p, .045, 5, .75), (.012, .03, .038), (.045, .08, .075))); c = mix(t, lay * (1. - rock_ * .85), c, mix(t, smooth(t, .25, .75, c1), tuple(v * .82 for v in snow), snow))
        day = smooth(t, -.045, .045, h - (.52 - q["time"] * .021) + (a - .5) * .09); return surface(t, c * mix(t, day, (.42, .5, .92), (1.12, .98, .96)), .85, b * .7 + a, .3, 6., .15)          # the edge of the sunlight is on its way down
    o = skin("Volcano", P, material("Volcano", make), {"tall": Z, "flow": rib, "cav": cav}, True); said("volcano", Z.shape); return o
def ab_dawn(far_, sky_, color, power):
    """A sun of its own for everything beyond the water, further round to the side, so that the far world is rosy while the cherry is lit from behind."""
    own_, rest_ = bpy.data.collections.new("Far things"), bpy.data.collections.new("All but far things"); [(own_.objects.link(o), rest_.objects.link(o)) for o in far_]; l = bpy.data.lights.new("Dawn", "SUN"); l.angle = math.radians(1.2); l.energy = power; l.color = C_(color); s = bpy.data.objects.new("Dawn", l); S.collection.objects.link(s); s.rotation_mode = "QUATERNION"; s.rotation_quaternion = Vector(heading(*sky_)).to_track_quat("Z", "Y")
    s.light_linking.receiver_collection = own_; sun.light_linking.receiver_collection = rest_
    for c in rest_.collection_objects: c.light_linking.link_state = "EXCLUDE"
    return s

# ---------------------------------------------------------------- the shores of the lake, seen from the point: every place by its bearing and distance
AB_RING = np.array([(-86, 640, 40, 210), (-60, 1050, 60, 340), (-44, 1250, 50, 300), (-34, 1360, 34, 230), (-27, 1120, 24, 170), (-21, 1010, 18, 150), (-16, 1220, 14, 90), (-12, 1330, 10, 70), (-7, 1500, 8, 60), (-2, 1640, 8, 50), (3, 1580, 9, 60), (7, 1120, 12, 110), (10, 560, 14, 150), (15, 500, 14, 170), (21, 760, 12, 120), (28, 980, 16, 150), (38, 860, 30, 260), (52, 620, 40, 300), (70, 420, 40, 240), (86, 330, 30, 180), (93, 390, 30, 190), (101, 490, 34, 230), (111, 640, 36, 250), (122, 820, 40, 240), (134, 1000, 40, 220)], float)      # bearing, where the shore is, height of the bank, height of the hills. What lies beyond 84 is only seen on the way in
def ab_polar(b, r): b = np.radians(b); return np.sin(b) * r, np.cos(b) * r
def ab_rise(b, r):
    """Height of the far land at a bearing and distance."""
    x, y = ab_polar(b, r); R, bank, hills = (np.interp(b, AB_RING[:, 0], AB_RING[:, i]) for i in (1, 2, 3)); d = r - R - fbm2(b / 3.4, r / 700., 5, 21) * 150 - fbm2(b / .8, r / 160., 4, 25) * 34; w = fbm2(x / 900, y / 900, 3, 41); n = 1 - np.abs(fbm2(x / 620 + w * .4, y / 620, 5, 43)) * 1.9; m = np.clip(fbm2(x / 1500, y / 1500, 3, 47) * .8 + .62, .1, 1.3)
    h = np.clip(d, 0, 14) * .16 + bank * ss(20, 240, d) * (.55 + .45 * n) + hills * m * ss(90, 1000, d) * (.35 + .65 * np.clip(n, 0, 1) ** 1.4) + fbm2(x / 130, y / 130, 5, 51) * 16 * ss(40, 400, d)
    for b0, r0, wide, high in AB_KNOLLS: x0, y0 = ab_polar(b0, r0); g = np.exp(-(((x - x0) ** 2 + (y - y0) ** 2) / wide ** 2) ** 1.4); h = h * (1 - g) + (h * .2 + high * .9 * ss(0, 85, d)) * g
    return np.where(d > 0, h, np.maximum(d * .1, -4.)) , d
AB_KNOLLS = [(-13.6, 1450, 130, 46), (-17.8, 1230, 100, 62)]                                               # flat-topped rises that carry the pagoda and the beacon
def ab_soil_(t):
    p, up = where_(t); a, b, c = noise(t, p, .006, 5, .6), noise(t, p, .05, 6, .7), noise(t, p, .4, 4, .7); z = p.split()[2]; wood = mix(t, b, (.012, .03, .03), (.05, .085, .06)); field = mix(t, smooth(t, .4, .6, a), (.13, .2, .08), (.2, .25, .1)); c_ = mix(t, smooth(t, .93, .985, up) * smooth(t, .44, .56, a), wood, field) * (.7 + .6 * c); return surface(t, mix(t, smooth(t, 0., 2.6, z), (.16, .13, .11), c_), .95, b + c * .3, .5, 2., .1)
def ab_farland(quick=False):
    n, m = (150, 620) if quick else (300, 1500); b = np.r_[np.linspace(-84, 84, m), np.linspace(84, 130, m * 46 // 168)[1:]]; r = np.geomspace(300, 6200, n); B, R_ = np.meshgrid(b, r); h, d = ab_rise(B, R_); x, y = ab_polar(B, R_); o = skin("Far land", np.stack([x, y, h], -1), material("Far soil", ab_soil_), {}, True); return o

# ---------------------------------------------------------------- trees for the distance: few leaves, right outline
def ab_tuft(name, col, kind, seed):
    r = np.random.default_rng(seed); w = Works(seed)
    if kind == "cedar":
        Q, Z = [], []
        for i in range(13): t = i / 13; m = int(9 - 5 * t); a = np.arange(m) / m * math.tau + r.uniform(0, 6); L = (3.1 * (1 - t) ** .8 + .35) * r.uniform(.8, 1.15, m); c = np.column_stack([0 * a, 0 * a, np.full(m, 3. + 15.5 * t)]); d = np.column_stack([np.cos(a), np.sin(a), np.full(m, -.42)]); Q.append(leaves_(c, d, np.tile(UP, (m, 1)) + r.normal(0, .3, (m, 3)), L, L * .72)); Z.append(np.full(m, .3 + .6 * t))
        w.pole((0, 0, -1), (0, 0, 18.4), .32, BARK, .04, 5)
    else:
        n, wide, high = {"cherry": (150, 4.4, 3.), "broad": (150, 4.8, 3.6), "bamboo": (130, 2.6, 5.4)}[kind]; lumps = r.normal(0, 1, (9, 3)) * (wide * .42, wide * .42, high * .32); c = lumps[r.integers(0, 9, n)] + ball(n, r) * r.uniform(.6, 1.1, n)[:, None] * wide * .4; c[:, 2] = c[:, 2] * .8 + (high * 1.45 if kind != "bamboo" else 7.5); N = c - c.mean(0) + r.normal(0, 1.4, (n, 3)); Q = [leaves_(c, np.cross(N, ball(n, r)), N, wide * .36, wide * .3)]; Z = [np.clip(.45 + (c[:, 2] - c[:, 2].mean()) / high * .5, 0, 1)]
        w.pole((0, 0, -1), (.2, 0, high * 1.3), .26, BARK, .12, 5)
    return fuse(name, [w.done(name + "w"), leafmesh(name + "l", np.concatenate(Q), np.concatenate(Z), blossom if kind == "cherry" else leafage, seed)], col)
def ab_tufts(kind):
    c = bpy.data.collections.get("ab far " + kind)
    if c is None: c = collection("ab far " + kind); [ab_tuft(f"ab {kind} {i}", c, kind, i * 7 + len(kind)) for i in range(5)]
    return c
def ab_woods(quick=False, eye=(0, 0)):
    """Cedar on the heights, bamboo in one valley, and cherries wherever people would have planted them: along the water, up the streams."""
    for seed, much, lo, hi in ((5, 1., -62, 62), (57, .45, 62, 118)): ab_wood(quick, seed, much, lo, hi)          # the second stretch is only seen on the way in
def ab_wood(quick, seed, much, lo, hi):
    r = np.random.default_rng(seed); n = int((90000 if quick else 260000) * much); b = r.uniform(lo, hi, n); q = np.sqrt(r.uniform(350. ** 2, 3300. ** 2, n)); h, d = ab_rise(b, q); x, y = ab_polar(b, q); a = fbm2(x / 260, y / 260, 4, 71); v = fbm2(x / 420, y / 420, 4, 77); keep = (d > 5) & (r.random(n) < np.clip(.95 - q / 5200, .2, 1)); near = np.exp(-d / 60.); gully = np.exp(-(v / .07) ** 2)
    pink = r.random(n) < np.clip(.85 * near + .8 * gully * ss(1100, 200, d) + .5 * ss(.1, .3, a) * ss(700, 80, d) + .03, 0, 1); bam = (np.exp(-((b + 24.5) / 3.6) ** 2 - ((q - 1250) / 420) ** 2) + a * .3 > .38) & ~pink; open_ = (a > .16) & (d < 420) & ~pink & ~bam; keep &= ~open_ | (r.random(n) < .1)
    for b0, r0, wide, _ in AB_KNOLLS: x0, y0 = ab_polar(b0, r0); keep &= np.hypot(x - x0, y - y0) > wide * .34
    P = np.column_stack([x, y, h - .4])
    for kind, m, tip, root, size in (("cedar", ~pink & ~bam, ("#3b5f52", "#2f5049", "#4a6a4e"), "#1a2f30", (.7, 1.45)), ("cherry", pink, ("#fbd7da", "#f7c2cb", "#fde6e4"), "#d998aa", (.75, 1.5)), ("bamboo", bam, ("#a9c87a", "#93b867"), "#4d6f3f", (.8, 1.3))): i = keep & m; j = np.where(i)[0]; T = np.array([C_(c) for c in tip])[r.integers(0, len(tip), len(j))] * r.uniform(.8, 1.15, (len(j), 1)); stand("Far " + kind + ("" if lo < 0 else " to the south"), P[j], ab_tufts(kind), size=r.uniform(*size, len(j)), tip=T, root=np.broadcast_to(C_(root), T.shape), seed=3); said(kind, len(j))

# ---------------------------------------------------------------- the places of the journey, small on the horizon
def ab_plain(make):
    """Runs a maker of big buildings with the plain roofs meant for a distance."""
    keep_ = Build.roof; Build.roof = Build.roof_
    try: return make()
    finally: Build.roof = keep_
def ab_on(b, r): x, y = ab_polar(b, r); return np.array((float(x), float(y), float(ab_rise(b, r)[0])))
def ab_smoke(name, columns, seed=0):
    """Smoke on a still morning: thin threads that go straight up, waver, then lie down in a flat layer. columns: (foot, height, width, strength)."""
    r = np.random.default_rng(seed); V, F, U, A, c = [], [], [], [], 0
    for at, h, w, k in columns:
        at = np.asarray(at, float); d = np.array((at[0], at[1], 0.)); d /= np.linalg.norm(d); s_ = np.array((d[1], -d[0], 0.)); n, m = 60, 7; v = np.linspace(0, 1, n); u = np.linspace(-1, 1, m); lay = ss(.72, 1., v); p = r.uniform(0, 6); mid = at + UP * (h * (v - lay * (v - .86) * .75))[:, None] + s_ * (np.sin(v * 7 + p) * w * .5 * v ** 1.6 - lay ** 1.5 * h * .55)[:, None]; W_ = w * (.35 + 1.5 * v ** .8); V.append((mid[:, None] + (s_ * (u[:, None] * (1 - .5 * 0)))[None] * (W_ * .5)[:, None, None] * (1 - .6 * lay)[:, None, None] + UP * (u[None, :, None] * (W_ * .4 * lay)[:, None, None])).reshape(-1, 3)); F.append(grid(n, m) + c); c += n * m; U.append(np.stack(np.broadcast_arrays(u[None] * .5 + .5 + at[0] * .37 % 5, v[:, None] * h / w / 3), -1).reshape(-1, 2)); A.append(((1 - np.abs(u) ** 2)[None] * (ss(0, .03, v) * (1 - ss(.8, 1., v)) * (1 - .55 * v) * k)[:, None]).ravel())
    lit_, dim = ab_seen("#fff0e4", "#c9b3c6")
    def make(t): q = now(t); u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); a = attr(t, "a", out="Fac"); n = noise(t, vec(t, u * 1.6, v * 1.1 - q["time"] * .16, q["time"] * .05), 1.4, 5, .6); return seen_only(t, a * smooth(t, .3, .62, n) * 1.2, mix(t, smooth(t, .4, .62, n), dim, lit_))
    return mesh(name, np.concatenate(V), np.concatenate(F), bare(name, make), True, np.concatenate(U), {"a": np.concatenate(A)})
def ab_places(quick=False):
    pag, _ = ab_plain(lambda: pagoda("The finished pagoda", 30, 17, 9, 9, 7.4, 5.4, 5., 3, glow=1.4, base=3.)); pag.location = ab_on(-13.6, 1450) - UP * 1.; pag.rotation_euler = (0, 0, .35)
    b = ab_on(-17.8, 1230); k = Works(4); h = 34.; [k.beam((x * 5.4, y * 5.4, -4), (x * 2.6, y * 2.6, h), .7, .7, "#33251f") for x in (-1, 1) for y in (-1, 1)]                                   # the beacon
    for z in np.linspace(3, h - 4, 5): q = 5.4 - 2.8 * z / h; [k.beam((-q * c, -q * s, z), (q * c * (1 if s else -1) * (1 if c else 1), q * s, z + 5.4), .36, .36, "#33251f") for c, s in ((1, 0), (0, 1))]; ring_beam(k, q, z, .4, .5, "#33251f", .4)
    k.box((0, 0, h), (9, 9, .6), "#3b2a22"); railing(k, 4.4, h + .3, 1.6, 2., "#3b2a22"); k.turned([(.4, 0), (1.5, .6), (1.9, 2.2), (1.7, 2.2), (0, 1.)], (0, 0, h + .8), "#201c1e", 12); k.blob(np.column_stack([strew(k.r, 12, 1.1), np.full(12, h + 2.6)]), 1., "#ff7a2a", kind="paper", glow=9.); [k.sheet([[(x * 6.2, y * 6.2, h + 5.4), (0, 0, h + 9.)], [(x2 * 6.2, y2 * 6.2, h + 5.4), (0, 0, h + 9.)]], "#4a3b36") for (x, y), (x2, y2) in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), ((1, -1), (1, 1), (-1, 1), (-1, -1)))]; [k.beam((x * 4, y * 4, h), (x * 4, y * 4, h + 6.4), .4, .4, "#33251f") for x in (-1, 1) for y in (-1, 1)]; k.done("The last beacon", at=b - UP * .5)
    # the castle on its needle, standing in the lake
    c = np.array((22., 1260., 0.)); a = np.linspace(0, math.tau, 60)[:-1]; m = rock("Needle", "#3a3440", "#6a5d66", "#a08c8c", "#56663a", grow=.62, moss="#475a33", scale=.5); o, P, N = cliff("Needle", np.column_stack([c[0] + 40 * np.cos(a), c[1] + 34 * np.sin(a)]), -4, 118, m, 300 if quick else 620, 110 if quick else 240, 3, 1, (13., 46.), (3.4, 13.), (4.2, 25.), closed=True); _, Q = cap("Needle top", P, m, 5., 40, 3, .9)
    kp, _ = ab_plain(lambda: keep("Needle castle", 26, 22, 5, 10., 6.2, .82, C_("#efe6df"), (.07, .085, .11), glow=1.2, seed=2)); kp.location = (c[0] + 1, c[1], 121.); kp.rotation_euler = (0, 0, .5)
    r = np.random.default_rng(8); f = N[..., 2] > .55; i = np.argwhere(f & (P[..., 2] > 14)); i = i[r.permutation(len(i))[:120]]; stand("Needle pines", P[i[:, 0], i[:, 1]] - UP * .3, pines, size=r.uniform(.5, 1.15, len(i)), tip=C_("#4d6b4a"), root=C_("#1e2f2c"), seed=2)
    # five bridges from islet to islet, each a little longer
    x, y = -92., 742.; A = 0.; isl = [(x, y, 13.)]; run = np.linspace(26, 38, 5)
    for j, L in enumerate(run): d = np.array((math.cos(.2 - j * .03), math.sin(.2 - j * .03))); e = np.array((x, y)) + d * (L / 2 + 4); o, z = arch(f"Bridge {j}", L + 6, 5.2, 4.4 + j * .7, "#cf3a22", 4, tall=1.5, foot=5., seed=j); o.location = (*e, 1.6); o.rotation_euler = (0, 0, math.atan2(d[1], d[0])); x, y = np.array((x, y)) + d * (L + 8); isl.append((x, y, 9. + 3 * (j % 2)))
    AB_STAND["islets"] = isl
    P = np.array([(q[0], q[1], 4.6) for q in isl]); string_of("Bridge lanterns", [(P[i] + UP * 3, P[i + 1] + UP * 3, 3.) for i in range(5)], lamps("far amber", "round", "#ff9a3c", "#ffe0a0", 9.), 6.4, 2.6)
    # cedars with an amber light at their feet
    s = [ab_on(b_, r_) for b_, r_ in ((7.7, 556), (8.3, 590), (8.9, 548), (9.6, 602), (10.2, 566), (11., 590), (11.9, 640), (7.9, 640), (9.2, 660), (12.8, 590), (13.6, 560))]; sugi("Old cedars", np.array(s) - UP, np.linspace(.62, .98, len(s))[[3, 7, 5, 9, 6, 10, 4, 2, 8, 1, 0]], 4, .34, "#3f6150", "#16292a", each=36 if quick else 60)
    q = ab_on(8.6, 540) + UP * 2.4; k = Works(); k.blob(q, (2.6, 2.6, 3.2), "#ffab4e", kind="paper", glow=26.); k.done("Amber light"); glowball("Amber glow", q - (0, 3, 0), 9e4, "#ff9d45", 2.)
    said("places")
AB_STAND = {}
