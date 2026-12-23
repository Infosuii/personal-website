# Where the cliff path runs into a headland, somebody cut a tunnel through it by hand. On its other side it is winter: the flight leaves through it (joins.py, tunnel).
import openvdb
IN_, OUT_ = 41.4, 62.6                                                                          # along the path, metres (shelf(v, s) in cysense_pass.py)
def along_shelf(x, y):
    """Where a place lies along the path and how far to its left."""
    x, y = np.asarray(x, "f8").ravel(), np.asarray(y, "f8").ravel(); best = np.full(len(x), 1e9); s, v = np.zeros(len(x)), np.zeros(len(x)); P = SHELF[:, :2]
    for i in range(len(P) - 1):
        a, d = P[i], P[i + 1] - P[i]; L_ = np.hypot(*d); u = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / L_ ** 2, 0, 1); dx, dy = x - a[0] - d[0] * u, y - a[1] - d[1] * u; r = np.hypot(dx, dy); k = r < best; best[k] = r[k]; s[k] = arc[i] + u[k] * L_; v[k] = (r * np.sign(d[0] * dy - d[1] * dx))[k]
    return s, v
def bore(v, z):
    """Distance to the hollow: a floor, two walls and a round crown; negative inside."""
    side_ = np.abs(v) - 2.8; low = np.maximum(np.maximum(side_, z - 2.2), -.17 - z); crown_ = np.maximum(np.hypot(v, z - 1.7) - 2.8, .9 - z); return np.minimum(low, crown_)
def softmax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)
def headland():
    st = .3 if QUICK else .15; X, Y_, Z_ = np.arange(13., 47., st), np.arange(37., 72., st), np.arange(-13., 29., st); x, y = np.meshgrid(X, Y_, indexing="ij"); s, v = (q.reshape(x.shape).astype("f4") for q in along_shelf(x, y)); floor_ = np.interp(s, arc, SHELF[:, 2]).astype("f4")
    # The rock: two faces across the path, a back that falls towards the valley, a foot that spreads out into the wall below.
    mid, half = (IN_ + OUT_) / 2, (OUT_ - IN_) / 2; wob = fbm2(x / 7., y / 7., 4, 901).astype("f4"); top_ = 9.6 + 3.4 * ss(-6., 6., v) + 1.6 * wob - 3.2 * (np.abs(s - mid) / half) ** 4; col_ = cells2(x / 2.7 + wob, y / 2.7, 905); block = (col_[2] - .5).astype("f4"); f = np.empty((len(X), len(Y_), len(Z_)), "f4")
    for i, z in enumerate(Z_):
        h = z - floor_; out_ = 5.6 + .16 * np.maximum(-h, 0) - .22 * np.maximum(h - 3., 0); face = np.abs(s - mid) - half - .35 * np.maximum(3. - h, 0) * .3 + .1 * np.maximum(h - 4., 0); a = softmax(face, h - top_ - block * 1.5, 1.5); a = softmax(a, -v - out_ - block * .9, 1.6); a = np.maximum(a, v - 17.); f[:, :, i] = a
    # noise only where the surface is: strata, joints, chisel marks
    near = np.argwhere(np.abs(f) < 1.7); q = 400000
    for a in range(0, len(near), q):
        n = near[a:a + q]; px, py, pz = X[n[:, 0]], Y_[n[:, 1]], Z_[n[:, 2]]; w = fbm3(px / 6., py / 6., pz / 6., 3, 911); bed = pz / 1.9 + w * .8; step_ = np.floor(bed) + ss(.72, 1., bed - np.floor(bed)); f[n[:, 0], n[:, 1], n[:, 2]] += (w * .9 + fbm3(px / 1.7, py / 1.7, pz / 1.1, 4, 912) * .5 + (np.sin(step_ * 2.4) * .28) + block[n[:, 0], n[:, 1]] * .7).astype("f4")
    s3, v3 = s[:, :, None], v[:, :, None]; hz = Z_[None, None, :].astype("f4") - floor_[:, :, None]; inside = bore(v3, hz); near = np.argwhere(np.abs(inside) < .9); chip = np.zeros(len(near), "f4")
    for a in range(0, len(near), q): n = near[a:a + q]; px, py, pz = X[n[:, 0]], Y_[n[:, 1]], Z_[n[:, 2]]; c_ = cells2(s[n[:, 0], n[:, 1]] / .62, (np.arctan2(pz - floor_[n[:, 0], n[:, 1]] - 1.7, v[n[:, 0], n[:, 1]]) * 2.8) / .5, 921); chip[a:a + q] = (c_[0] - .4) * .16 + fbm3(px / 1.2, py / 1.2, pz / 1.2, 3, 922) * .2
    inside[near[:, 0], near[:, 1], near[:, 2]] += chip * (hz[near[:, 0], near[:, 1], near[:, 2]] > .05); f = np.maximum(f, -inside)
    g = openvdb.FloatGrid(background=2.); g.copyFromArray(np.clip(f, -2, 2)); P, F_ = g.convertToQuads(0.)[:2]; P = P * st + (X[0], Y_[0], Z_[0]); s1, v1 = along_shelf(P[:, 0], P[:, 1]); h1 = P[:, 2] - np.interp(s1, arc, SHELF[:, 2]); dark = (bore(v1, h1) < .5) & (s1 > IN_ + .3) & (s1 < OUT_ - .3)
    o = mesh("Headland with the tunnel", P, F_[:, ::-1], rock_cut, True, None, {"cav": np.where(dark, .32, .5 + .3 * fbm3(P[:, 0] / 2., P[:, 1] / 2., P[:, 2] / 2., 3, 931))}); said("the headland", len(P), "points"); return P, h1, s1, v1
def in_tunnel(p, side=1.): return (p > IN_ - 1.6 * side) & (p < OUT_ + 1.6 * side)
def tunnel():
    r = np.random.default_rng(77); P, h, s, v = headland(); ahead = lambda s_: (lambda d: d / np.linalg.norm(d))((shelf(0., s_ + .4) - shelf(0., s_ - .4)) * (1, 1, 0)); left = lambda s_: np.array((-ahead(s_)[1], ahead(s_)[0], 0.)); old, dark, iron_ = "#6a4a30", "#3a281b", "#2c2d30"
    # what grows on it
    up_ = np.flatnonzero((h > 7.) & (r.random(len(P)) < .5)); a = up_[r.choice(len(up_), 260)]; grow("Grass on the headland", P[a] - UP * .15, bushes, ["#4f6a34", "#3d5529", "#69702e"], size=(.4, 1.3), seed=78); a = up_[r.choice(len(up_), 7)]; stand("Pines on the headland", P[a] - UP * .5, pines, r.uniform(0, 6.28, 7), r.uniform(.3, .62, 7), tip=C_("#455d3b"), root=C_("#0d1f18"))
    # the portal: two hewn posts, a lintel with its name, a roof of split boards, a lamp on either side
    k = Works(79); s0 = IN_ - .95; c = shelf(0., s0); L_, A = left(s0), ahead(s0); yaw = math.atan2(-L_[1], -L_[0]); right = -L_
    for e in (-1, 1): p = c + right * e * 2.62; th_beam(k, p - UP * .2, p + UP * 3.55, .38, .38, old, .03); th_stone(k, p + UP * .06, (.72, .72, .36), "#77786d", .2, .3, 10, .06, 95 + e); th_beam(k, p + UP * 2.6 + A * .02, p - right * e * .95 + UP * 3.5 + A * .02, .2, .2, old, .02)
    th_beam(k, c - right * 3.5 + UP * 3.72, c + right * 3.5 + UP * 3.72, .36, .44, old, .03); th_beam(k, c - right * 3.1 + UP * 4.62, c + right * 3.1 + UP * 4.62, .24, .26, dark, .02); [th_beam(k, c + right * x + UP * 3.9, c + right * x + UP * 4.55, .16, .16, dark, .01) for x in (-2.6, -1.3, 1.3, 2.6)]
    for x in np.arange(-3.6, 3.65, .3): q = c + right * x; k.beam(q + UP * 5.05 + A * .7, q + UP * 4.5 - A * 1.25, .27, .035, np.array(C_("#5b4a3c")) * r.uniform(.7, 1.2), kind="wood"); k.beam(q + UP * (5.0) + A * .7, q + UP * 5.0 + A * .74, .25, .03, dark)
    for q_, z_ in ((-.15, 4.98), (-.8, 4.78)): k.pole(c - right * 3.7 + A * q_ + UP * z_, c + right * 3.7 + A * q_ + UP * z_, .045, "#8a7a50", None, 8, kind="bamboo")
    [k.blob(c + right * x - A * r.uniform(.1, .9) + UP * r.uniform(4.86, 5.0), (.16, .13, .1), "#6d7069", r.uniform(0, 3), kind="stone") for x in np.linspace(-3.3, 3.3, 11)]
    b = c - A * .24 + UP * 4.18; k.box(b, (2.3, .09, .66), "#20150f", yaw, kind="lacquer"); [k.box(b + UP * z_ , (2.42, .12, .06), "#b98a35", yaw, kind="metal") for z_ in (-.35, .35)]; write(k, "国雪", b - A * .075, .56, "#ffe2a0", yaw, "paper", glow=1.1, down=False)
    k.done("Portal of the tunnel"); hooks = [c - A * .95 + right * e * 2.35 + UP * 3.62 for e in (-1, 1)]; gp_lamps("Lamps of the portal", hooks, "amber", 1.35, 130.); spot("Light on the name", c - A * 2.6 + UP * 3.2, c + UP * 4.2, 90., "#ffc27a", .3, 60)
    # a boundary stone: north of here, the snow country
    k = Works(80); m = c - A * 1.7 + right * 2.9; k.box(m + UP * .75, (.42, .3, 1.75), "#83857c", yaw, kind="stone"); k.box(m + UP * .02, (.8, .62, .26), "#6d7069", yaw, kind="stone"); write(k, "是より北雪国", m - A * .16 + UP * .86, .2, "#211d1a", yaw, "stone"); k.done("Boundary stone")
    # inside: timber sets, boards behind them where the rock is loose, a cord of lamps along the crown
    k = Works(81); S_ = np.arange(IN_ + 1.8, OUT_ - 1., 2.9)
    for i, q in enumerate(S_):
        c, R_ = shelf(0., q), -left(q); [th_beam(k, c + R_ * e * 2.5 - UP * .15, c + R_ * e * 2.32 + UP * 2.95, .26, .26, old, .025) for e in (-1, 1)]; th_beam(k, c - R_ * 2.62 + UP * 3.08, c + R_ * 2.62 + UP * 3.08, .3, .3, old, .03); [th_beam(k, c + R_ * e * 2.34 + UP * 2.2, c + R_ * e * 1.5 + UP * 2.98, .16, .16, dark, .015) for e in (-1, 1)]; [k.box(c + R_ * e * 2.42 + UP * 2.92, (.34, .34, .05), iron_, math.atan2(R_[1], R_[0]), kind="metal") for e in (-1, 1)]
        if i:
            c0, R0 = shelf(0., S_[i - 1]), -left(S_[i - 1])
            for e in (-1, 1):
                for z_ in (.5, 1.15, 1.8) if (i + e) % 3 else (1.8,): k.beam(c0 + R0 * e * 2.62 + UP * z_, c + R_ * e * 2.62 + UP * z_, .3, .05, np.array(C_(old)) * r.uniform(.6, 1.), kind="planks")
            for x in (-1.6, -.8, 0., .8, 1.6): k.beam(c0 + R0 * x + UP * 3.26, c + R_ * x + UP * 3.26, .34, .05, np.array(C_(old)) * r.uniform(.5, .95), kind="planks") if (i + int(x * 5)) % 4 else None
    k.done("Timbers in the tunnel"); gp_lamps("Lamps in the tunnel", [shelf(0., q) - left(q) * (.9 if i % 2 else -.9) + UP * 2.86 for i, q in enumerate(S_)], "amber", 1., 95.)
    # what is kept here for the other side: shovels, straw boots, snowshoes, capes, a sledge with sacks, brooms of twigs
    k = Works(82)
    for i, q in enumerate((OUT_ - 6.6, OUT_ - 6.1, OUT_ - 5.7)): p = shelf(-2.25, q); d = left(q) * -.18; k.pole(p, p + d + UP * 1.55, .022, "#a88450", .02, 8); k.box(p + UP * .12, (.3, .04, .4), "#8a6a40", yaw + .2, kind="wood")
    for i, q in enumerate(np.arange(OUT_ - 9., OUT_ - 7.2, .34)): p = shelf(2.3, q); k.turned([(0, 0), (.1, 0), (.12, .05), (.1, .16), (.11, .34), (.095, .36), (.085, .34), (.085, .1), (0, .08)], p, "#c9a868", 12, kind="straw"); k.blob(p + ahead(q) * .0 - left(q) * .1 + UP * .06, (.13, .08, .065), "#c0a060", yaw, kind="straw")
    for i, q in enumerate((OUT_ - 9.6, OUT_ - 9.1)): ring(k, shelf(2.5, q) + UP * 1.5, .2, .016, "#a88450", 18, "wood", 1.6, yaw + 1.57, 1.45); [k.path([shelf(2.48, q + e * .16) + UP * 1.3, shelf(2.48, q - e * .16) + UP * 1.7], .008, "#c9a868", 4, kind="rope") for e in (-1, 1)]
    p = shelf(1.95, OUT_ - 11.6); y_ = math.atan2(ahead(OUT_ - 11.6)[1], ahead(OUT_ - 11.6)[0]); f_ = ahead(OUT_ - 11.6); g_ = left(OUT_ - 11.6)
    for e in (-.32, .32): k.path([p + g_ * e - f_ * 1.1 + UP * .06, p + g_ * e + f_ * .8 + UP * .06, p + g_ * e + f_ * 1.15 + UP * .22, p + g_ * e + f_ * 1.3 + UP * .5], .035, "#8a5f38", 6, kind="wood")
    for a_ in np.arange(-.9, .9, .3): k.beam(p + f_ * a_ - g_ * .42 + UP * .2, p + f_ * a_ + g_ * .42 + UP * .2, .12, .04, "#7a5232", kind="planks")
    for a_, b_, z_ in ((-.5, -.12, .42), (.12, .1, .44), (-.2, .02, .74)): k.blob(p + f_ * a_ + g_ * b_ + UP * z_, (.36, .26, .2), "#b79a68", y_ + .2 * a_, kind="cloth")
    k.done("Kept for the winter"); p = shelf(-2.3, OUT_ - 9.4); k = Works(83); [k.path([p + np.array((r.normal(0, .02), r.normal(0, .02), .55)), p + np.array((r.normal(0, .12), r.normal(0, .12), 0))], .006, "#7a5a34", 3, kind="straw") for _ in range(60)]; k.pole(p + UP * .5, p + UP * 1.5 + left(OUT_) * -.1, .02, "#9a7a48", .018, 8); k.done("Broom of twigs")
    # snow that the wind has carried in, icicles round the far mouth, and the light of the other side. The eye sees nothing there: joins.py puts the other place in
    q, x = np.meshgrid(np.linspace(OUT_ - 7., OUT_ + 1.5, 90), np.linspace(-2.95, 2.95, 60), indexing="ij"); near = ss(OUT_ - 6.6, OUT_ - .8, q + 1.6 * fbm2(q / 2., x / 1.2, 3, 941)); heap = near * (.1 + .5 * (np.abs(x) / 2.8) ** 3 + .13 * fbm2(q / .9, x / .9, 4, 942)) - .05 * (1 - near) * (1 + 3 * (near < .02)); G = shelf(x.ravel(), q.ravel()).reshape(*q.shape, 3) + UP * heap[..., None]
    def drift_(t): p_ = where_(t)[0]; n1 = noise(t, p_, 9., 5, .6); n2 = noise(t, p_, 160., 2); return pbr(t, mix(t, n1, (.72, .82, .96), (.92, .95, 1.)), .5, n1 * .012 + n2 * .0012, spec=.4, emit=vec(t, .02, .03, .05))
    skin("Snow blown into the tunnel", G, material("Snow in the tunnel", drift_), flip=True)
    def ice_(t): p_ = where_(t)[0]; b_ = t.nodes.new("ShaderNodeBsdfPrincipled"); put(t, b_.inputs["Base Color"], (.8, .92, 1.)); put(t, b_.inputs["Roughness"], .08); put(t, b_.inputs["Transmission Weight"], .85); b_.inputs["IOR"].default_value = 1.31; return b_.outputs[0]
    ice = material("Icicle", ice_); k = Works(84)
    for a_ in np.linspace(.12, math.pi - .12, 46): c = shelf(-math.cos(a_) * 2.7, OUT_ - r.uniform(.15, 1.1)) + UP * (1.7 + math.sin(a_) * 2.72); l = r.uniform(.12, 1.) ** 1.7 * 1.15 + .08; w = .018 + .045 * l; k.turned([(0, -l), (w * .3, -l * .7), (w * .62, -l * .35), (w, 0), (w * 1.5, .1), (0, .14)], c, "#dff2ff", 9, kind="glaze")
    o = k.done("Icicles"); [o.data.materials.__setitem__(i, ice) for i in range(len(o.data.materials))]
    a = np.linspace(0, math.pi, 25); ring_ = np.concatenate([np.column_stack([-np.cos(a) * 3.05, 1.7 + np.sin(a) * 3.05]), [(3.05, -.5), (-3.05, -.5)]]); W_ = shelf(ring_[:, 0], np.full(len(ring_), OUT_ + .1)); W_[:, 2] = np.interp(OUT_ + .1, arc, SHELF[:, 2]) + ring_[:, 1]
    def beyond_(t): e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (.66, .82, 1., 1); see = node(t, "ShaderNodeLightPath", "Is Camera Ray"); put(t, e.inputs[1], (1. - see) * 9.); return e.outputs[0]
    m_ = bare("Snow light", beyond_); m_.cycles.emission_sampling = "FRONT_BACK"; o = mesh("The other side", W_, [tuple(range(len(W_)))], m_, False); o["window"] = 1
    said("the tunnel into winter")
