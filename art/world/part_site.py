"""The great pagoda, its scaffolding, cranes, ramps, craft decks and building site."""
# ================================================================ the great pagoda and the people who build it: skins and small shapes
def gp_paint_(t):
    """Beams painted in graded bands: scalloped clouds on a coloured ground, striped ends, a gold line above and below."""
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); h = attr(t, "half", out="Vector").split()[2]; q = b / h; u = x / h / 3.1 + o * 7.; p = (u.fract() - .5) * 3.1; d = val(t, 9.)
    for i, (cx, cz, r) in enumerate(((-.78, -.42, .36), (-.36, .02, .44), (.16, .3, .46), (.62, -.1, .42), (1.02, -.46, .3), (.1, -.42, .5))): d = d.min(((p - cx) ** 2. + (q - cz) ** 2.) ** .5 - r)
    n = noise(t, P, 7., 3, .6); d = d + (n - .5) * .05; cool = (u - u.fract() + o * 3.).sin().gt(0.); k = mix(t, cool, (.03, .15, .1), (.03, .075, .2)); col = c * (.75 + .5 * n)
    for lim, v in ((.03, (.74, .66, .5)), (-.015, 2.), (-.09, 1.1), (-.17, .55), (-.26, .2)): col = mix(t, 1. - smooth(t, lim - .01, lim + .014, d), col, v if isinstance(v, tuple) else k * v + .03 * v)
    col = mix(t, smooth(t, .8, .83, q.abs()), col, (.72, .4, .07)); w = end / h
    for lim, v in ((1.5, (.8, .76, .64)), (1.36, (.03, .2, .13)), (.95, (.8, .76, .64)), (.86, (.5, .04, .02)), (.46, (.8, .76, .64)), (.36, (.7, .4, .07))): col = mix(t, 1. - smooth(t, lim - .02, lim + .02, w), col, v)
    chip = smooth(t, .6, .64, noise(t, vec(t, x * 2.4 + o * 40., a * 9., b * 9.), 1., 5, .7)); col = mix(t, chip * .8, col, (.12, .07, .035)); c, k_, h_ = aged(t, col, .48 + n * .2, chip * -.002, .3, .8, .5); return pbr(t, c, k_, h_, spec=.4)
def gp_gilt_(t):
    """Gold leaf over lacquer, rubbed through to the red ground on edges and in patches."""
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); g, f = noise(t, P, 2.3, 5, .66), noise(t, P, 27., 3, .7); worn = smooth(t, .6, .7, g + (f - .5) * .22); c = mix(t, worn * .75, c * (.62 + .7 * g), (.11, .028, .014)); c, k, h = aged(t, c, .2 + f * .22 + worn * .35, f * .0012 - worn * .0008, .15, .7, .2); return pbr(t, c, k, h, metal=1. - worn * .85, spec=.5)
def gp_fresh_(t):
    """Cypress straight from the plane: pale, straight-grained, a little pink at the heart, no moss yet."""
    x, a, b, end, e, o, c = edges(t); s = o * 97.3; w1 = noise(t, vec(t, x * .7 + s, a * 1.6 + s, b * 1.6), 1., 2, .5); long = noise(t, vec(t, x * .22 + s, a * 15. + s, b * 15.), 1., 4, .66); fib = noise(t, vec(t, x * 3. + s, a * 120., b * 120.), 1., 2, .6); u, v = a + (o - .5) * .7, b + ((o * 7.31).fract() - .5) * .5
    g = (((u * u + v * v) ** .5 + w1 * .09) * 36.).fract(); late = smooth(t, .5, .94, g) * (1. - smooth(t, .94, 1., g)); crack = (1. - smooth(t, 0., .012, (noise(t, vec(t, x * .4 + s * 2., a * 5. + s, b * 5.), 1., 3, .55) - .5).abs())) * smooth(t, .54, .64, w1); K = vec(t, x * .8 + s, a * 2.4 + s, b * 2.4); knot = (1. - smooth(t, .03, .12, cellular(t, K))) * smooth(t, .7, .74, cellular(t, K, out="Color").split()[0])
    c = c * ((.76 + .34 * o) * (.78 + .44 * long) * (1. - late * .26) * (.92 + .16 * fib)); c = mix(t, smooth(t, .42, .68, w1) * .45, c, c * vec(t, 1.06, .84, .66)); c = mix(t, knot * .75, c, c * vec(t, .4, .26, .18)) * (1. - crack * .7) * (.7 + .3 * smooth(t, 0., .22, end)); c, k, h = aged(t, c, .56 - late * .1, long * .003 + fib * .0008 - late * .0009 - crack * .005 - rounded(e, .012), .0, .45); return pbr(t, c, k, h, spec=.35)
for n_, m_ in (("paint", gp_paint_), ("gilt", gp_gilt_), ("fresh", gp_fresh_)):
    if n_ not in SKINS: SKINS[n_] = material("Skin " + n_, m_); KINDS.append(n_)
GPRED, GPDARK, GPRAW, GPGOLD, GPLEAF, GPWHITE, GPBLACK, GPCEDAR = "#8e2415", "#5c2417", "#d3ab74", "#d79a33", "#2f7350", "#e6dcc4", "#17110f", "#8a5a3c"
GPBAMB, GPSTRAW, GPSHAVE = "#b39c70", "#c0a878", "#e8cd9c"
GPMADE = {}
def gp_once(key, make):
    """Builds a thing the first time it is asked for and remembers it."""
    if key not in GPMADE: GPMADE[key] = make()
    return GPMADE[key]
def gp_turn(P, yaw): c, s = math.cos(yaw), math.sin(yaw); P = np.asarray(P, float); return np.stack([P[..., 0] * c - P[..., 1] * s, P[..., 0] * s + P[..., 1] * c, P[..., 2]], -1)
def gp_under(root, *obs):
    for o in obs:
        if o is not None: o.parent = root
    return root
# A timber cut to a pattern: stations x along it, its upper and lower edge there and its thickness. It runs along +x at yaw 0; ends paints its two end faces.
def gp_rib(k, x, top, bot, wide, tint, at=(0, 0, 0), yaw=0., ends=None, kind="lacquer", own=None):
    x, top, bot = (np.array(v, float) for v in np.broadcast_arrays(x, top, bot)); n = len(x); w = wide / 2; V = np.stack([np.stack([x, np.full(n, s * w), z], -1) for s, z in ((-1, bot), (1, bot), (1, top), (-1, top))], 1).reshape(-1, 3); i = np.arange(n - 1)[:, None] * 4; j = np.arange(4); q = np.stack([i + j, i + 4 + j, i + 4 + (j + 1) % 4, i + (j + 1) % 4], -1).reshape(-1, 4)
    c = (V.min(0) + V.max(0)) / 2; k._add((gp_turn(V, yaw) + np.asarray(at, float))[None], np.concatenate([q[:, ::-1], [(3, 2, 1, 0), (4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1)]])[:, ::-1], tint, 0., False, (V - c)[None], np.maximum((V.max(0) - V.min(0)) / 2, .01), kind, own)
    if ends:
        for j, s in ((0, -1), (n - 1, 1)): z0, z1 = bot[j], top[j]; m = min(.03, w * .25); E_ = np.array([(x[j] + s * .006, y, z) for y, z in ((-w + m, z0 + m), (w - m, z0 + m), (w - m, z1 - m), (-w + m, z1 - m))]); k._add((gp_turn(E_, yaw) + np.asarray(at, float))[None], np.array([(0, 1, 2, 3)] if s > 0 else [(3, 2, 1, 0)]), ends, 0., False, E_[None] * 0, (9., 9., 9.), "plaster")
# The bracket arm: a short beam whose lower corners are rounded off. It reaches from -a to b along x.
def gp_arm(k, a, b, h, wide, tint, at=(0, 0, 0), yaw=0., ends=GPGOLD, kind="lacquer", r=None):
    r = r or h * .9; u = np.linspace(0, 1, 6); f = h * .62 * (1 - np.sqrt(np.maximum(1 - u ** 2, 0))); x = np.r_[-a + r * (1 - u[::-1]), b - r * (1 - u)]; gp_rib(k, x, h, np.r_[f[::-1], f] if a > 0 else np.r_[f * 0, f], wide, tint, at, yaw, ends, kind)
GPMASU = (np.array([(x * w, y * w, z) for w, z in ((.34, 0), (.355, .1), (.4, .24), (.5, .4), (.5, 1.)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), np.array([(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(4) for j in range(4)] + [(3, 2, 1, 0), (16, 17, 18, 19)]))
# Bearing blocks: square, their lower half cut away in a hollow curve. C is where each one's foot stands.
def gp_masu(k, C, a, h, tint, yaw=0., kind="lacquer"): k.stamp(*GPMASU, C, (a, a, h), tint, yaw, kind=kind, soft=False)
# Clay first: melts a heap of blobs and tubes into one skin, as a carver would see it, and adds it to k. round_ smooths it, facet leaves the marks of the tool.
def gp_melt(k, clay, voxel, tint, kind="wood", round_=3, facet=False, own=None):
    o = clay.done("clay"); m = o.modifiers.new("R", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel
    if round_: s = o.modifiers.new("S", "SMOOTH"); s.factor, s.iterations = .5, round_
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); d = e.to_mesh(); V, F, T = np.empty(len(d.vertices) * 3, "f4"), np.empty(len(d.loops), "i4"), np.empty(len(d.polygons), "i4"); d.vertices.foreach_get("co", V); d.loops.foreach_get("vertex_index", F); d.polygons.foreach_get("loop_total", T); e.to_mesh_clear(); m_ = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m_)
    V = V.reshape(-1, 3).astype(float); F = F.reshape(-1, 4) if (T == 4).all() else None; t = tint(V) if callable(tint) else tint; k._add(V[None], F, t, 0., not facet, None, (99., 9., 9.), kind, own); return V
# A lock of mane or a scroll of cloud: a tapering tube that ends in a curl. d is where it heads, n the side it curls to.
def gp_curl(k, at, d, n, L, r, tint=GPGOLD, turns=1.1, kind="wood", m=7, steps=22):
    d, n = (np.asarray(v, float) / np.linalg.norm(v) for v in (d, n)); n = n - d * (n @ d); n /= np.linalg.norm(n) + 1e-9; t = np.linspace(0, 1, steps); s = np.clip((t - .42) / .58, 0, 1); R = L * .24 * (1 - .72 * s); a = s * turns * math.tau; c = np.asarray(at, float) + d * L * .62; P = np.where(t[:, None] < .42, np.asarray(at, float) + d * (L * .62 * t / .42)[:, None] - n * (.06 * L * np.sin(t / .42 * math.pi))[:, None], c + n * (R[:, None] * 0 + L * .24) + d * (R * np.sin(a))[:, None] - n * (R * np.cos(a))[:, None]); k.tube(P, np.linspace(r, r * .42, steps), tint, m, kind=kind)


# ================================================================ carvings, bells and boards
def gp_eyes(k, at, r, gold=GPGOLD):
    for q in (-1, 1): p = np.array(at) * (1, q, 1); k.blob(p, r * 2, gold, kind="gilt"); k.blob(p + np.array((.55, q * .62, .12)) * r, r * .95, "#0b0706", kind="glaze")
# A dragon's head as carved on a beam end: it looks along +x, its neck fills a beam .42 wide and .5 high that ends at x = 0. About 1.5 m from horn to nose.
def gp_dragon(k, tint=GPGOLD, mane=GPLEAF, mouth="#a5210f", kind="gilt", voxel=.026):
    c = Works(5); c.box((-.2, 0, .02), (.44, .42, .5), "#ffffff"); c.blob([(.12, 0, .12), (.34, 0, .16), (.02, 0, -.06)], [(.62, .56, .52), (.5, .4, .36), (.5, .5, .4)], "#ffffff")
    c.tube(bend_([(.2, 0, .14), (.46, 0, .15), (.7, 0, .1), (.92, 0, .12)], 12), np.interp(np.linspace(0, 1, 12), (0, .35, .8, 1), (.2, .15, .125, .14)), "#ffffff", 14); c.blob([(.96, 0, .17), (.99, .085, .2), (.99, -.085, .2), (1.02, 0, .08)], [(.24, .3, .2), (.15, .13, .13), (.15, .13, .13), (.14, .24, .12)], "#ffffff")
    for q in (-1, 1):
        c.tube(bend_([(.16, q * .2, .0), (.42, q * .17, .015), (.7, q * .13, -.02), (.96, q * .1, .03)], 10), np.linspace(.085, .05, 10), "#ffffff", 9); c.tube(bend_([(.12, q * .13, .3), (.3, q * .19, .36), (.47, q * .15, .32), (.56, q * .1, .24)], 9), np.array((.05, .085, .1, .1, .09, .08, .07, .055, .04)), "#ffffff", 9); c.blob((.2, q * .25, .02), (.3, .16, .26), "#ffffff", q * .2)
        c.tube(bend_([(.02, q * .25, .2), (-.14, q * .4, .3), (-.3, q * .46, .3)], 8), np.array((.05, .085, .1, .1, .085, .06, .035, .012)), "#ffffff", 8)
    c.tube(bend_([(.05, 0, -.17), (.32, 0, -.25), (.58, 0, -.3), (.8, 0, -.27)], 12), np.interp(np.linspace(0, 1, 12), (0, .4, .85, 1), (.17, .12, .095, .07)), "#ffffff", 12); c.blob([(.06, 0, -.16), (.8, 0, -.25)], [(.4, .46, .3), (.16, .2, .11)], "#ffffff"); [c.tube(bend_([(.14, q * .16, -.17), (.44, q * .11, -.21), (.76, q * .07, -.2)], 8), .04, "#ffffff", 7) for q in (-1, 1)]
    for x, z, s in ((.5, .3, .07), (.62, .25, .055), (.74, .22, .05), (.36, .36, .07)): c.blob((x, 0, z), (s * 2.2, s * 1.5, s * 2), "#ffffff")
    gp_melt(k, c, voxel, tint, kind, 4); gp_eyes(k, (.4, .17, .235), .058, "#f3e2b0")
    for q in (-1, 1):
        k.tube(bend_([(.02, q * .11, .34), (-.22, q * .17, .56), (-.52, q * .2, .62), (-.8, q * .25, .78)], 14), np.linspace(.06, .014, 14), mane if kind == "fresh" else "#d8c9a0", 8, kind=kind if kind == "fresh" else "lacquer"); k.tube(bend_([(-.3, q * .18, .59), (-.36, q * .27, .74), (-.5, q * .31, .84)], 8), np.linspace(.036, .01, 8), mane if kind == "fresh" else "#d8c9a0", 7, kind=kind if kind == "fresh" else "lacquer")
        k.tube(bend_([(.95, q * .13, .12), (1.12, q * .3, .16), (1.0, q * .5, .02), (.72, q * .58, -.06), (.56, q * .66, .08)], 20), np.linspace(.018, .005, 20), tint, 6, kind=kind)
        for i, (x, z, d, L) in enumerate(((.02, .3, (-.75, .35, .5), .5), (-.02, .16, (-.8, .6, .2), .56), (-.03, .0, (-.85, .55, -.05), .6), (.0, -.14, (-.8, .5, -.35), .54), (.06, -.26, (-.55, .4, -.7), .44), (.3, -.3, (-.3, .3, -.85), .3))): gp_curl(k, (x, q * .24, z), (d[0], q * d[1], d[2]), (0, q * .2, 1 if i % 2 else -1), L, .05, mane, 1.15, "lacquer" if kind != "fresh" else "wood", 7, 20)
        T = np.array([(.9, .07, -.02), (.78, .1, -.05), (.66, .115, -.06), (.54, .125, -.055), (.42, .135, -.05)]) * (1, q, 1); L = np.array((.15, .06, .055, .055, .05)); k.pole(T, T + np.column_stack([0 * L - .01, 0 * L, -L]), .024, "#efe6cf", .004, 6, kind="glaze"); T = np.array([(.8, .055, -.2), (.68, .075, -.2), (.56, .09, -.19), (.44, .1, -.18)]) * (1, q, 1); L = np.array((.12, .05, .05, .045)); k.pole(T, T + np.column_stack([0 * L + .01, 0 * L, L]), .02, "#efe6cf", .004, 6, kind="glaze")
    k.path(bend_([(.2, 0, -.12), (.5, 0, -.15), (.74, 0, -.12), (.86, 0, -.03)], 12), .05, mouth, 8, r1=.02, kind="lacquer"); k.blob((.22, 0, -.08), (.4, .24, .16), mouth, kind="lacquer"); [gp_curl(k, (.72, q * .04, -.33), (-.25, q * .3, -.9), (1, 0, 0), .26, .026, mane, 1., "lacquer" if kind != "fresh" else "wood", 6, 14) for q in (-1, 1)]
# A temple bell for the wind, hung by its loop from z = 0; .95 m to the end of its tail plate.
def gp_bell(k, at=(0, 0, 0), s=1., tint="#7c8f6c"):
    f = Works(4); ring(f, (0, 0, -.05), .05, .014, tint, 12, "metal", tilt=1.57); f.turned([(0, -.09), (.05, -.09), (.09, -.105), (.135, -.14), (.155, -.2), (.16, -.3), (.172, -.42), (.2, -.52), (.225, -.56), (.225, -.585), (.2, -.585), (.18, -.52), (.15, -.42), (.14, -.2), (0, -.13)], (0, 0, 0), tint, 24, kind="metal")
    for z, r in ((-.205, .16), (-.315, .165), (-.47, .188)): ring(f, (0, 0, z), r, .008, tint, 24, "metal")
    a = (np.arange(16) + .5) / 16 * math.tau; f.blob(np.concatenate([np.column_stack([.163 * np.cos(a), .163 * np.sin(a), 0 * a + z]) for z in (-.235, -.262, -.288)]), .022, tint, kind="metal"); b = np.arange(4) / 4 * math.tau; f.pole(np.column_stack([.162 * np.cos(b), .162 * np.sin(b), 0 * b - .32]), np.column_stack([.19 * np.cos(b), .19 * np.sin(b), 0 * b - .48]), .008, tint, m=5, kind="metal")
    f.path([(0, 0, -.14), (0, 0, -.66)], .008, "#2a2320", 5, kind="metal"); f.blob((0, 0, -.5), (.07, .07, .09), tint, kind="metal"); u = np.linspace(-1, 1, 9); y = np.abs(u); f.sheet(np.stack([np.column_stack([.1 * u, 0 * u, -.68 - .03 * (1 - y)]), np.column_stack([.17 * u, 0 * u, -.86 - .05 * np.cos(u * 4.7) - .03 * (1 - y)])]), "#c98f35", 0., False, "gilt"); k.put(f, at, 0., s)
# A name board in a frame of carved cloud, leaning out over the reader; 2 m wide, 2.6 m high at s = 1, facing -y, centred on at.
def gp_board(k, text, at, s=1., yaw=0., lean=.26, ground="#101a30", gold=GPGOLD):
    f = Works(6); f.box((0, 0, 0), (1.5, .1, 2.1), ground, kind="lacquer"); [f.beam(a, b, .16, .13, "#7d1e12", kind="lacquer") for a, b in (((-.8, -.04, -1.12), (-.8, -.04, 1.12)), ((.8, -.04, -1.12), (.8, -.04, 1.12)), ((-.88, -.04, 1.1), (.88, -.04, 1.1)), ((-.88, -.04, -1.1), (.88, -.04, -1.1)))]; [f.beam(a, b, .05, .05, gold, kind="gilt") for a, b in (((-.7, -.09, -1.), (-.7, -.09, 1.)), ((.7, -.09, -1.), (.7, -.09, 1.)), ((-.7, -.09, 1.), (.7, -.09, 1.)), ((-.7, -.09, -1.), (.7, -.09, -1.)))]
    r = f.r
    for i, (x, z, d, q) in enumerate([(-.86, z, -1, (z > 0) * 2 - 1) for z in (-.9, -.3, .3, .9)] + [(.86, z, 1, (z > 0) * 2 - 1) for z in (-.9, -.3, .3, .9)]): [gp_curl(f, (x, -.05, z), (d * .55, -.05, q * .8 * e), (d, 0, -.2 * q * e), .56, .06, gold, 1.2, "gilt", 7, 18) for e in (1, -.55)]
    for x in (-.5, 0, .5): [gp_curl(f, (x, -.05, z * 1.16), (e * .8, -.05, z * .5), (0, 0, z), .52, .06, gold, 1.2, "gilt", 7, 18) for z in (-1, 1) for e in (-1, 1)]
    n = len(text)
    for i, ch in enumerate(text): V, q = glyph(ch); e = np.ptp(V, axis=0).max(); V = V * min(1.24, 1.84 / n) / e; f._add(np.stack([V[:, 0], 0 * V[:, 0] - .075, V[:, 1] + ((n - 1) / 2 - i) * 1.9 / n], -1)[None], q, gold, 0., False, None, (9., 9., 9.), "gilt")
    f.box([(x, .1, z) for x in (-.5, .5) for z in (-.7, .7)], (.12, .16, .12), "#2a1a12", kind="wood"); k.put(f, at, yaw, s, 0., lean)


# ================================================================ the tower: one side at a time, front to -y, set down four times
# Where everything is. One entry per storey: z floor, top of its posts, half its width, eave (half the roof), ze (tiles at the middle of the eave), and the measures the parts below share.
def gp_plan(w0, w1, floors, built, tall0, tall1, over, base, bay):
    H = [(w0 + (w1 - w0) * min(i / max(floors - 1, 1), 1.) ** .92) / 2 for i in range(floors)]; out = []; z = base
    for i, h in enumerate(H):
        u = i / max(floors - 1, 1); tall = tall0 + (tall1 - tall0) * u; k = tall / 9.; last = i == floors - 1; W = h + over * (.45 + .55 * tall / tall0); f = dict(z=z, top=z + tall, half=h, eave=W, tall=tall, built=1. if i < built else .6 if i == built else 0. if last else .3, k=k, hg=h + 3.45 * k, zg=z + tall + 3.6 * k, deck=1.95 * k, i=i, last=last)
        n = int(round(2 * h / (bay * (1 - .2 * u)))); f["n"] = max(n + 1 - n % 2, 3); f["W1"] = f["hg"] + .58 * (W - f["hg"]); f["zf"] = f["zg"] + .5 * k - .24 * (f["W1"] - f["hg"]); f["ze"] = f["zf"] - .1 * (W - f["W1"]) + .55 * k; f["T"] = 1.5 if last else H[i + 1] + .3; f["rise"] = (.66 if last else .53) * (W - f["T"]); f["lift"] = 2.5 * k; z = f["ze"] + f["rise"] + .4 * k; out.append(f)
    return out
# The hang of an eave: a point x along and R out from the middle, raised by z and by the sweep that lifts and draws out the corners.
def gp_hang(f, x, R, z, tiles=False):
    q = np.clip((R - f["hg"]) / (f["eave"] - f["hg"]), 0, 1.1); u = np.clip(np.abs(x) / R, 0, 1); p = .75 * f["k"] * q ** 2 * u ** 6; return np.stack(np.broadcast_arrays(x + np.sign(x) * p, -(R + p), z + f["lift"] * q ** 1.5 * u ** 3), -1)
# The tiled surface of one side: S(x, v) with v from eave (0) to wall (1), half its width there, and how far up it reaches at x.
def gp_slope(f):
    W, T = f["eave"] + .28 * f["k"], f["T"]; half = lambda v: W + (T - W) * v
    def S(x, v): x, v = np.broadcast_arrays(np.asarray(x, float), np.asarray(v, float)); H = half(v); u = np.clip(np.abs(x) / H, 0, 1.02); e = (1 - v) ** 2; p = .78 * f["k"] * e * u ** 6; return np.stack([x + np.sign(x) * p, -(H + p), f["ze"] + f["rise"] * (.6 * v + .4 * np.maximum(v, 0) ** 2) + f["lift"] * e * u ** 3], -1)
    return S, half, lambda x: np.clip((W - np.abs(x)) / (W - T), 0, 1), W
# Tiles laid one by one: pans, round covers over their joints, and at the eave a drooping lip and a disc with three commas. laid(x, v) says how far the tilers have come.
def gp_tiles(k, f, tint, p=.44, laid=None):
    S, half, top, W = gp_slope(f); rn = k.r; tile = np.asarray(C_(tint), float) * 1.15; metres = math.hypot(W - f["T"], f["rise"]); n = int(round(2 * W / p)); st = 2 * W / n; m = max(3, int(round(metres / (p * .98)))); r = st * .27; q_ = p / .3
    def lay(X, a, h, lip, flare, back):
        x, j = (g.ravel() for g in np.meshgrid(X, np.arange(m), indexing="ij")); vm = top(x); v0 = j / m; ok = v0 < vm - .3 / m
        if laid is not None: ok &= laid(x, v0)
        x, j, v0, vm = x[ok], j[ok], v0[ok], vm[ok]; v1 = np.minimum((j + 1.16) / m, vm); N = facing(S, x, v0 * .98 + .004); V, H_ = [], []; w = rn.normal(0, .012, len(x)) * p; t = rn.normal(0, .004, len(x))
        for v, hh, g in ((v0, 0 * h + np.where(j == 0, lip * 3, lip)[:, None], 1.), (v0, np.broadcast_to(h + flare, (len(x), len(a))), 1.), (v1, np.broadcast_to(h * back, (len(x), len(a))), .93)): V.append(S((x + w)[:, None] + a[None] * g, np.broadcast_to(v[:, None], (len(x), len(a)))) + N[:, None] * (hh + t[:, None])[..., None]); H_.append(np.broadcast_to(hh, (len(x), len(a))))
        k._add(np.concatenate(V, 1), grid(3, len(a)), tile * rn.uniform(.62, 1.38, len(x))[:, None], 0., True, np.stack([np.tile(np.repeat((0, 0, p), len(a))[None], (len(x), 1)), np.tile(np.tile(a, 3)[None], (len(x), 1)), np.concatenate(H_, 1)], -1), (99., 9., 9.), "tile")
    X = -W + st * (np.arange(n) + .5); lay(X, np.array((-.4, -.2, 0, .2, .4)) * st, np.array((.05, .018, .006, .018, .05)) * q_, -.012 * q_, .022 * q_, .7); XB = -W + st * np.arange(1, n); th = np.linspace(math.pi, 0, 7); lay(XB, r * np.cos(th), r * np.sin(th) * 1.15 + .03 * q_, 0., .014 * q_, .86)
    X, XB = ((x if laid is None else x[laid(x, 0 * x)]) for x in (X, XB)); o = 0 * XB; N = facing(S, XB, o + .004); D = S(XB, o) - S(XB, o + .02); D /= np.linalg.norm(D, axis=1)[:, None]; C = S(XB, o) + N * r * .7 + D * .03; y = np.arctan2(D[:, 1], D[:, 0]); k.stamp(*GPDISC, C, r * 1.5, tile * 1.3, y, kind="tile", soft=False)
    u = np.linspace(-1, 1, 5) * st * .4; V = np.stack([S(X[:, None] + u, 0 * X[:, None]) + UP * (.05 * q_ * (u / st / .4) ** 2)[None, :, None] + D.mean(0) * .02, S(X[:, None] + u, 0 * X[:, None]) + UP * (-.07 * q_ * (1 - .6 * (u / st / .4) ** 2) - .03)[None, :, None] + D.mean(0) * .05], 1).reshape(len(X), 10, 3); k._add(V, grid(2, 5), tile * 1.2, 0., False, None, (9., 9., 9.), "tile")
def gp_disc_():
    """The round end tile: rim, a ring of beads, three commas chasing each other. It faces +x."""
    w = Works(1); a = np.linspace(0, math.tau, 17); p = np.array([(-.5, 1.), (.1, 1.), (.1, .82), (.02, .78), (.02, 0)]); V = [np.stack([np.repeat(p[:, :1], 17, 1), np.outer(p[:, 1], np.cos(a)), np.outer(p[:, 1], np.sin(a))], -1).reshape(-1, 3)]; F = [grid(5, 17)]; n = 85
    for i in range(3): t = np.linspace(0, 1, 6); b = i / 3 * math.tau + t * 2.3; R = .3 + .26 * t; h = .15 * (1 - t) ** .7; c = np.column_stack([R * np.cos(b), R * np.sin(b)]); d = np.column_stack([np.cos(b), np.sin(b)]); V.append(np.stack([np.column_stack([0 * t + x, c + d * h[:, None] * s]) for x, s in ((.02, -1), (.13, -.6), (.13, .6), (.02, 1))], 1).reshape(-1, 3)); F.append(grid(6, 4) + n); n += 24
    return np.concatenate(V), np.concatenate(F)
GPDISC = gp_disc_()
# A hip ridge from the wall down to the lifted corner (x > 0): courses of flat tile, a second shorter ridge, demon faces at both ends, an upswept tip.
def gp_hip(k, f, tint, part=1.):
    S, half, top, W = gp_slope(f); K = f["k"]; dark = np.asarray(C_(tint), float) * .85; L = lambda a, b, up, n=12: S(half(np.linspace(a, b, n)), np.linspace(a, b, n)) + UP * up; w, h = .62 * K, .74 * K; ridge_(k, L(.1, part, .02), w, h, dark, 5); ridge_(k, np.concatenate([L(0., .11, .02, 6)]), w * .8, h * .5, dark, 3); a = -math.pi / 4
    oni(k, L(.098, .1, .0, 2)[0] + UP * h * .25, a, 1.15 * K, dark); P = L(0, .1, 0., 2)[0]; oni(k, P + (0, 0, .02), a, .8 * K, dark); d = np.array((.7071, -.7071, 0.)); k.tube(P + d * (np.linspace(-.7, .75, 9) * K)[:, None] + UP * (h * .62 + .5 * K * np.linspace(0, 1, 9) ** 2.2)[:, None], np.linspace(.17, .1, 9) * K, dark, 9, kind="tile"); return L(.13, .15, h * 1.12, 2)[0]
# Everything under the tiles on one side: two tiers of rafters fanning toward the corner with pale painted ends, boards over them, the eave beams, the great corner rafter.
def gp_rafters(k, f, tint, ends=GPWHITE, soffit="#cdb892", gap=.56, on1=None, on2=None, boards=None, kind="lacquer", corner=True, rin=None):
    h, K, W, W1, hg = (f[n] for n in ("half", "k", "eave", "W1", "hg")); r = k.r; n = int(2 * W / gap) | 1; s = np.linspace(-1, 1, n + 2)[1:-1]; X = s * W; c = .5 * h; xi = np.where(np.abs(X) < c, X, np.sign(X) * (c + (np.abs(X) - c) * (h - c) / (W - c))); at = lambda R, i=slice(None): xi[i] + (X[i] - xi[i]) * (R - h) / (W - h); zb = lambda R: f["zg"] + .2 * K - .24 * (R - hg); zf = lambda R: f["zf"] - .1 * (R - W1)
    rin = rin or h - .5; i = np.flatnonzero(on1(X)) if on1 else np.arange(n); A, B = gp_hang(f, at(rin, i), rin, zb(rin)), gp_hang(f, at(W1, i), W1, zb(W1)); k.pole(A, B, .1 * K, tint, m=8, kind=kind); d = (B - A) / np.linalg.norm(B - A, axis=1)[:, None]; k.pole(B - d * .01, B + d * .014, .09 * K, ends, m=8, kind="plaster")
    i = np.flatnonzero(on2(X)) if on2 else np.arange(n); A, B = gp_hang(f, at(W1 - 1.3 * K, i), W1 - 1.3 * K, zf(W1 - 1.3 * K) + .02), gp_hang(f, at(W - .06, i), W - .06, zf(W - .06)); k.beam(A, B, .16 * K, .19 * K, tint, kind=kind); d = (B - A) / np.linalg.norm(B - A, axis=1)[:, None]; k.beam(B - d * .01, B + d * .014, .135 * K, .165 * K, ends, kind="plaster")
    u = np.linspace(-1, 1, 61)
    if boards is None:
        for R0, R1, z, up in ((h - .5, W1 - .1, zb, .1 * K), (W1 - .2, W - .1, zf, .105 * K)): R = np.linspace(R0, R1, 6)[:, None]; k.sheet(gp_hang(f, u[None] * R, R, z(R) + up)[:, ::-1], soffit, 0., True, "planks")
    whole = on2 is None; q = u if whole else u[(on2(u * W))]
    for R, z, w_, t_, c_ in ((W1 - .12 * K, zb(W1) + .21 * K, .26 * K, .2 * K, tint), (W - .14 * K, zf(W) + .22 * K, .3 * K, .26 * K, tint), (W - .02 * K, zf(W) + .4 * K, .4 * K, .1 * K, GPGOLD if whole else tint)):
        P = gp_hang(f, q * R, R, z)
        if len(P) > 1: k.beam(P[:-1], P[1:] + (P[1:] - P[:-1]) * .04, w_, t_, c_, kind="gilt" if c_ == GPGOLD else kind)
    if corner: a = max(rin - .3, h - .8); A = gp_hang(f, a, a, zb(a) + .1 * K); M, B = gp_hang(f, W1 + .1, W1 + .1, zb(W1) - .02 * K), gp_hang(f, W + .1, W + .1, zf(W) + .02 * K); k.beam([A, M - (B - M) * .3], [M, B], [.42 * K, .4 * K], [.5 * K, .46 * K], tint, kind=kind); return B
# One cluster of brackets, 1 : 1 at k = 1: great block, three steps outward, two tail rafters. Its foot stands on the plate at the origin and it reaches 3.45 m out to -y, 3.6 m up.
def gp_cluster(k, red, gold, dark, kind="lacquer", corner=False):
    st, p, aw, ah = 1.15, .84, .3, .48; o = -math.pi / 2; lv = lambda j: .42 + p * j; gp_masu(k, (0, 0, 0), 1.1, .62, red, kind=kind); arm = lambda a, b, j, at=(0, 0), yaw=0., q=1.: gp_arm(k, a, b, ah, aw * q, red, (*at, lv(j)), yaw, gold, kind); blocks = []
    for j in range(3):
        yaws = ((o, 1.), (0., 1.)) if corner else ((o, 1.),)
        for yw, g in yaws: arm(.7, st * (j + 1) + (.2 if j < 2 else -.3), j, (0, 0), yw); (blocks.append((*gp_turn((st * (j + 1), 0, 0), yw)[:2], j)) if j < 2 else None)
        for s in range(j + 1):
            a = (1.12, 1.62, 1.12)[j - s] if j - s < 3 else 1.
            if not corner: arm(a, a, j, (0, -st * s)); blocks += [(x, -st * s, j) for x in (-a + .22, 0, a - .22)]
            else: [(arm(a, a if s == 0 else a * .6, j, (0, -st * s)), arm(a if s == 0 else a * .6, a, j, (st * s, 0), math.pi / 2), blocks.extend([(-a + .22, -st * s, j), (st * s, a - .22, j)]))]
    q = -math.pi / 4
    if corner: [arm(.8, 1.414 * st * (j + 1) + .25, j, (0, 0), q, 1.25) for j in range(3)]; blocks += [(st * (j + 1), -st * (j + 1), j) for j in range(2)]
    for yw, L in (((o, 1.), (q, 1.414), (0., 1.)) if corner else ((o, 1.),)):
        x = np.linspace(-1.2, 3.45 * L + .75, 9); z = lv(2) + .72 - .27 / L * x; cut = np.where(x > 3.45 * L + .3, .12, 0.); gp_rib(k, x, z + .17, z - .17 + cut, .27, dark, (0, 0, 0), yw, gold, kind); x = np.linspace(.6, 3.45 * L + .35, 8); z = lv(2) + .34 - .27 / L * x; gp_rib(k, x, z + .15, z - .15, .24, red, (0, 0, 0), yw, gold, kind); d = gp_turn((3.45 * L, 0, 0), yw); blocks.append((d[0], d[1], None))
    for yw in ((0., math.pi / 2) if corner else (0.,)): c = gp_turn((0, -3.45, 0), yw); a = 1.12; gp_arm(k, a, a, .4, aw, red, (c[0], c[1], 2.55), yw, gold, kind); gp_masu(k, [c + gp_turn((x, 0, 2.95), yw) for x in (-a + .22, 0, a - .22)], .46, .32, red, kind=kind)
    B = np.array([(x, y, lv(j) + ah - .02 if j is not None else 2.22) for x, y, j in blocks]); gp_masu(k, B, .47, .38, red, kind=kind)
    if not corner: gp_curl(k, (0, -st * 1 - .3, .55), (0, -1, -.15), (0, 0, 1), .75, .085, gold, 1.05, "gilt" if kind == "lacquer" else "wood", 7, 18)
def gp_clusters(raw=False):
    """Collection: 0 cluster, 1 corner cluster, both looking to -y."""
    def make():
        c = collection("gp clusters" + " raw" * raw); a = (GPRAW, "#d8b27c", "#b98850", "fresh") if raw else (GPRED, GPGOLD, GPDARK, "lacquer")
        for i in (0, 1): w = Works(i + 2); w.even = True; gp_cluster(w, *a, corner=bool(i)); w.done(f"cluster {i}{raw}", c)
        return c
    return gp_once(("clusters", raw), make)
# The long beams that tie the clusters of one side together, one at the wall and one at each step, with gold ends past the corner.
def gp_ties(k, f, tint, part=(-1, 1), kind="lacquer", ends=GPGOLD):
    h, K, zt = f["half"], f["k"], f["top"]
    for R, z, w, t in ((h, 1.62, .3, .34), (h, 2.46, .3, .34), (h, 3.3, .34, .4), (h + 1.15 * K, 2.46, .28, .3), (h + 2.3 * K, 3.3, .28, .3), (h + 3.45 * K, 3.44, .36, .42)):
        L = R + .75 * K; a, b = L * part[0], L * part[1]; k.beam((a, -R, zt + z * K), (b, -R, zt + z * K), w * K, t * K, tint, kind=kind); k.beam([(a - .012, -R, zt + z * K), (b, -R, zt + z * K)], [(a, -R, zt + z * K), (b + .012, -R, zt + z * K)], w * K * .8, t * K * .8, ends, kind="plaster")
    if part == (-1, 1): R = np.array((h + .1, h + 1.15 * K, h + 2.3 * K, h + 3.4 * K)); z = zt + np.array((3.5, 3.52, 3.55, 3.62)) * K; k.sheet(np.stack([np.column_stack([-R, -R, z]), np.column_stack([R, -R, z])], 1)[:, ::-1], "#c9b48c", 0., True, "planks")
# A balcony railing along one side: posts with gilt caps, three rails, the round top rail crossing its neighbour and curling up.
def gp_railing(k, half, z, tint=GPRED, tall=1.15, gap=2.2, gold=GPGOLD, kind="lacquer"):
    n = max(int(round(2 * half / gap)), 2); X = np.linspace(-half, half, n + 1); A = np.column_stack([X, 0 * X - half, 0 * X + z]); k.beam(A[:-1], A[:-1] + UP * tall * .93, .13, .13, tint, kind=kind); m = X[:-1] + (X[1] - X[0]) * np.array([[.33], [.67]]); m = m.ravel(); B = np.column_stack([m, 0 * m - half, 0 * m + z]); k.beam(B, B + UP * tall * .62, .08, .08, tint, kind=kind)
    for q, w, t, e in ((.09, .17, .14, .25), (.62, .15, .07, .45)): k.beam((-half - e, -half, z + tall * q), (half + e, -half, z + tall * q), w, t, tint, kind=kind)
    u = np.r_[np.linspace(-1, -.93, 7), np.linspace(-.9, .9, 5), np.linspace(.93, 1, 7)]; e = half + .85; x = u * e; P = np.column_stack([x, 0 * x - half, z + tall + .3 * np.clip((np.abs(x) - half + .3) / 1.15, 0, 1) ** 2]); k.tube(P, .062, tint, 8, kind=kind); [k.tube(P[s], .072, gold, 8, kind="gilt") for s in (slice(0, 3), slice(-3, None))]; k.box(A[:-1] + UP * tall * .92, (.16, .17, .1), gold, kind="gilt"); C = np.array([(-half, -half, z)]); k.beam(C, C + UP * tall * 1.12, .2, .2, tint, kind=kind); k.turned([(.13, 0), (.14, .06), (.09, .1), (.13, .2), (.12, .3), (.05, .38), (0, .46)], C[0] + UP * tall * 1.1, gold, 12, kind="gilt")
# The balcony of one side: boards on joists, an edge beam, and small stepped brackets standing in the lee of the roof below.
def gp_deck(k, f, tint, rail, plank="#8a6446", kind="lacquer"):
    h, K, z, d = f["half"], f["k"], f["z"], f["deck"]; R = h + d; n = f["n"]; g = 2 * h / n; k.beam((-R, -R + .16 * K, z - .24 * K), (R, -R + .16 * K, z - .24 * K), .3 * K, .4 * K, tint, kind=kind); X = np.arange(-R + .2, R - .1, .31); y = np.minimum(h - .1, np.abs(X)); y = np.where(np.abs(X) > h - .1, np.abs(X), h - .1); k.beam(np.column_stack([X, 0 * X - R - .1, 0 * X + z - .02]), np.column_stack([X, -y, 0 * X + z - .02]), .295, .08, np.array(C_(plank)) * k.r.uniform(.7, 1.25, (len(X), 1)), kind="wood")
    J = np.linspace(-h, h, 2 * n + 1); k.beam(np.column_stack([J, 0 * J - R + .3 * K, 0 * J + z - .16]), np.column_stack([J, 0 * J - h, 0 * J + z - .16]), .16 * K, .2 * K, tint, kind=kind); w = Works(1); w.even = True; gp_arm(w, .1, 1.5, .36, .28, tint, (0, 0, -.8), -math.pi / 2, GPGOLD, kind); gp_arm(w, .7, .7, .3, .24, tint, (0, -1.22, -.44 - .3), 0., GPGOLD, kind); gp_masu(w, [(-.5, -1.22, -.46), (.5, -1.22, -.46), (0, -.1, -1.2)], .36, .3, tint, kind=kind); k.put(w, np.column_stack([J[::2], 0 * J[::2] - h, 0 * J[::2] + z - .02]), 0., K); gp_railing(k, R - .12, z + .02, rail)


# ================================================================ walls: every bay between two posts is filled in one of six ways; x is the middle of the bay, y the wall line, front to -y
def gp_grid(k, x0, x1, z0, z1, y, nx, nz, t, tint, kind="lacquer", deep=None):
    """Bars across an opening, with a frame."""
    X, Z = np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1); d = deep or t; k.beam(np.column_stack([X, 0 * X + y, 0 * X + z0]), np.column_stack([X, 0 * X + y, 0 * X + z1]), t, d, tint, kind=kind); k.beam(np.column_stack([0 * Z + x0, 0 * Z + y, Z]), np.column_stack([0 * Z + x1, 0 * Z + y, Z]), d * .9, t, tint, kind=kind)
def gp_frame(k, x0, x1, z0, z1, y, t, d, tint, kind="lacquer"): k.beam([(x0, y, z0), (x1, y, z0), (x0, y, z0), (x0, y, z1)], [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x1, y, z1)], [t, t, d, d], [d, d, t, t], tint, kind=kind)
def gp_light(k, x0, x1, z0, z1, y, glow, tint="#ffb45e"): k.box(((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, .04, z1 - z0), tint, 0., glow, "paper", k.r.uniform(.2, .8))
def gp_lattice(k, x, w, z0, z1, y, K, glow, red, green):
    """Green upright bars, close together, before a lit paper screen."""
    n = int(w / .17); X = x - w / 2 + w * (np.arange(n) + .5) / n; gp_light(k, x - w / 2, x + w / 2, z0, z1, y + .3, glow); k.beam(np.column_stack([X, 0 * X + y, 0 * X + z0]), np.column_stack([X, 0 * X + y, 0 * X + z1]), .078, .078, green, kind="lacquer"); k.beam([(x - w / 2, y + .02, z0 + (z1 - z0) * q) for q in (.33, .67)], [(x + w / 2, y + .02, z0 + (z1 - z0) * q) for q in (.33, .67)], .07, .1, green, kind="lacquer"); gp_frame(k, x - w / 2, x + w / 2, z0, z1, y - .02, .17, .2, red)
def gp_shoji(k, x, w, z0, z1, y, K, glow, red, green):
    """Four sliding paper screens on two tracks, one pushed aside so that the lamp behind shows."""
    m = 4; a = w / m; r = k.r; shut = r.integers(0, m); gp_light(k, x - w / 2, x + w / 2, z0, z1, y + .75, glow * 1.9, "#ff9d45"); [k.box((x + q * w, y + .62, z0 + (z1 - z0) * .36), (w * .16, .1, (z1 - z0) * .72), "#22130d", kind="wood") for q in r.uniform(-.4, .4, 2)]
    for i in range(m):
        if i == shut: continue
        c = x - w / 2 + a * (i + .5) + (a * .0); yy = y + .1 + .09 * (i % 2); gp_light(k, c - a / 2, c + a / 2, z0 + .75, z1, yy + .03, glow * r.uniform(.55, 1.1), "#ffc27a"); gp_grid(k, c - a / 2 + .03, c + a / 2 - .03, z0 + .75, z1 - .03, yy, 3, 7, .035, "#3a2016", "wood"); k.box((c, yy, z0 + .37), (a, .05, .74), "#7a4a2c", kind="wood"); gp_frame(k, c - a / 2 + .03, c + a / 2 - .03, z0, z1, yy - .01, .07, .07, "#3a2016", "wood")
    gp_frame(k, x - w / 2, x + w / 2, z0, z1, y - .02, .17, .2, red)
def gp_flame(w, h, n=22):
    """Outline of the bell-shaped window of a Zen hall, from its left foot over the point to its right foot."""
    P = bend_([(-.5, 0), (-.46, .3), (-.42, .58), (-.36, .74), (-.24, .82), (-.13, .86), (-.05, .94), (0, 1.02)], n); P = np.concatenate([P, P[::-1][1:] * (-1, 1)]); return P * (w, h)
def gp_kato(k, x, w, z0, z1, y, K, glow, red, green, white="#d8cfba"):
    """White plaster with a flame-shaped window."""
    P = gp_flame(w * .5, (z1 - z0) * .74); P = P + (x, z0 + (z1 - z0) * .1); n = len(P); lo, hi = np.full(n, z0), np.full(n, z1); ex = np.linspace(x - w / 2, x + w / 2, n); k.sheet(np.stack([np.column_stack([P[:, 0], 0 * P[:, 0] + y, P[:, 1]]), np.column_stack([ex, 0 * ex + y, hi])]), white, 0., False, "plaster"); [k.box((x + s * w * .3825, y, z0 + (z1 - z0) * .5), (w * .235, .02, z1 - z0), white, kind="plaster") for s in (-1, 1)]; k.box((x, y, z0 + (z1 - z0) * .05), (w, .02, (z1 - z0) * .1), white, kind="plaster")
    Q = np.column_stack([P[:, 0], 0 * P[:, 0] + y - .06, P[:, 1]]); k.beam(Q[:-1], Q[1:] + (Q[1:] - Q[:-1]) * .12, .16, .15, red, kind="lacquer"); k.beam(Q[0] - (.12, 0, 0), Q[-1] + (.12, 0, 0), .24, .16, red, kind="lacquer"); L = np.stack([np.column_stack([P[:, 0], 0 * P[:, 0] + y + .32, P[:, 1]]), np.column_stack([P[:, 0], 0 * P[:, 0] + y + .32, 0 * P[:, 0] + P[0, 1]])]); k.sheet(L, "#ffb45e", glow, False, "paper", k.r.uniform(.4, .8)); X = np.linspace(P[0, 0], P[-1, 0], 9)[1:-1]; top = np.interp(X, P[:, 0], P[:, 1]); k.beam(np.column_stack([X, 0 * X + y + .1, 0 * X + P[0, 1]]), np.column_stack([X, 0 * X + y + .1, top]), .06, .06, green, kind="lacquer"); [k.beam((np.interp(z, P[:n // 2, 1], P[:n // 2, 0]), y + .1, z), (2 * x - np.interp(z, P[:n // 2, 1], P[:n // 2, 0]), y + .1, z), .05, .06, green, kind="lacquer") for z in z0 + (z1 - z0) * np.array((.3, .52))]
def gp_room(k, x, w, z0, z1, y, K, glow, red, green):
    """Shutters hooked up under the beam: a lit room with a shelf, a scroll, chests and a hanging lamp."""
    r = k.r; D = 3.4; k.box([(x, y + D / 2, z0 - .06), (x, y + D / 2, z1 + .06), (x, y + D, (z0 + z1) / 2), (x - w / 2, y + D / 2, (z0 + z1) / 2), (x + w / 2, y + D / 2, (z0 + z1) / 2)], [(w, D, .12), (w, D, .12), (w, .1, z1 - z0), (.1, D, z1 - z0), (.1, D, z1 - z0)], np.array([C_(c) for c in ("#8a6a45", "#5a3c26", "#d6b680", "#b98f5c", "#b98f5c")]), kind="wood")
    gp_light(k, x - w * .2, x + w * .2, z0 + (z1 - z0) * .3, z0 + (z1 - z0) * .92, y + D - .1, glow * .9, "#ffc98a"); gp_grid(k, x - w * .2, x + w * .2, z0 + (z1 - z0) * .3, z0 + (z1 - z0) * .92, y + D - .16, 4, 5, .05, "#3a2016", "wood"); s = r.choice((-1, 1)); c = x + s * w * .34; k.box([(c, y + D - .5, z0 + q) for q in (.05, .75, 1.45, 2.1)], (w * .26, .7, .06), "#4a2a1a", kind="wood"); m = 9; k.box(np.column_stack([c + r.uniform(-w * .1, w * .1, m), np.full(m, y + D - .5), z0 + r.choice((.24, .95, 1.62), m)]), np.column_stack([r.uniform(.15, .4, m), np.full(m, .4), np.full(m, .3)]), np.array([C_(q) for q in ("#8b2c1d", "#c9a24a", "#2d4a6b", "#d8cfba")])[r.integers(0, 4, m)], kind="lacquer")
    add(k, "andon", (x - s * w * .3, y + 1.2, z0), 0., 1.5); k.turned([(.02, 0), (.3, .06), (.36, .3), (.3, .56), (.02, .62)], (x + s * .2, y + 1.5, z1 - 1.15), "#ffb050", 14, glow * 2.2, kind="lantern"); k.pole((x + s * .2, y + 1.5, z1 - .53), (x + s * .2, y + 1.5, z1), .012, "#2a2320", kind="metal")
    gp_frame(k, x - w / 2, x + w / 2, z0, z1, y - .02, .17, .2, red); q = Works(3); gp_grid(q, -w * .48, w * .48, -(z1 - z0) * .5, 0, 0, 9, 7, .06, green, "lacquer"); q.box((0, .04, -(z1 - z0) * .25), (w * .96, .03, (z1 - z0) * .5), "#4c2a1c", kind="wood"); k.put(q, (x, y - .16, z1 - .05), 0., 1., 0., -1.38); [k.pole((x + e * w * .4, y - .12, z1 + .5), (x + e * w * .4, y - (z1 - z0) * .44, z1 + .02), .014, IRON, kind="metal") for e in (-1, 1)]
def gp_door(k, x, w, z0, z1, y, K, glow, red, green, ajar=.5):
    """Panelled double doors on bronze hinges, one leaf standing open; a man-high wicket is cut into the other."""
    H = z1 - z0; a = w / 2; gp_light(k, x - a, x + a, z0, z1, y + 1.6, glow * 1.15, "#ffa650"); k.box([(x - a - .05, y + .8, z0 + H / 2), (x + a + .05, y + .8, z0 + H / 2)], (.1, 1.6, H), "#8a5a34", kind="wood")
    for s in (-1, 1):
        q = Works(4); q.box((a / 2, 0, H / 2), (a, .1, H), "#5e1a10", kind="lacquer"); [q.beam((u, -.08, .06), (u, -.08, H - .06), .2, .1, red, kind="lacquer") for u in (.1, a / 2, a - .1)]; Z = np.linspace(.1, H - .1, 6); q.beam(np.column_stack([0 * Z, 0 * Z - .08, Z]), np.column_stack([0 * Z + a, 0 * Z - .08, Z]), .09, .2, red, kind="lacquer"); X, Y = np.meshgrid((.1, a / 2, a - .1), Z); q.blob(np.column_stack([X.ravel(), 0 * X.ravel() - .14, Y.ravel()]), (.17, .09, .17), GPGOLD, kind="gilt"); q.box([(.32, -.145, z) for z in (H * .14, H * .5, H * .86)], (.62, .03, .15), GPGOLD, kind="gilt"); ring(q, (a - .28, -.17, H * .42), .13, .022, GPGOLD, 14, "gilt", tilt=0.)
        if s > 0: q.box((a * .52, -.06, .98), (.86, .16, 1.86), "#73200f", kind="lacquer"); gp_frame(q, a * .52 - .45, a * .52 + .45, .06, 1.92, -.15, .08, .06, GPGOLD, "gilt"); q.blob((a * .52 - .3, -.17, .95), .09, GPGOLD, kind="gilt")
        k.put(q if s < 0 else gp_mirror(q), (x + s * a, y, z0), ajar if s < 0 else 0.)
    gp_frame(k, x - a, x + a, z0, z1, y - .02, .22, .26, red)
def gp_mirror(w):
    """The same parts seen in a mirror across x = 0."""
    m = Works(1); m.v, m.f, m.c, m.g, m.o, m.sm, m.l, m.h, m.k, m.n = [v * (-1, 1, 1) for v in w.v], [f[:, ::-1] for f in w.f], w.c, w.g, w.o, w.sm, w.l, w.h, w.k, w.n; return m
def gp_plain(k, x, w, z0, z1, y, K, glow, red, green, white="#d8cfba"): k.box((x, y + .02, (z0 + z1) / 2), (w, .1, z1 - z0), white, kind="plaster"); k.beam([(x, y - .04, z0), (x - w / 2, y - .04, (z0 + z1) / 2)], [(x, y - .04, z1), (x + w / 2, y - .04, (z0 + z1) / 2)], .16, .16, red, kind="lacquer"); k.blob((x, y - .13, (z0 + z1) / 2), (.26, .1, .26), GPGOLD, kind="gilt")
GPBAYS = dict(lattice=gp_lattice, shoji=gp_shoji, kato=gp_kato, room=gp_room, door=gp_door, plain=gp_plain)
GPFLOORS = (("lattice", "plain", "lattice", "room", "door"), ("lattice", "lattice", "kato", "lattice", "room"), ("shoji", "room", "shoji", "shoji", "door"), ("kato", "lattice", "kato", "room", "kato"), ("lattice", "shoji", "room", "lattice", "door"), ("shoji", "kato", "lattice", "kato", "room"))
# Cloud scrolls cut through a board, for the band above the windows: 1 wide, .3 high, centred, facing -y.
def gp_scrolls():
    def make():
        c = collection("gp scrolls")
        for i in range(2):
            w = Works(i); w.even = True
            for s in (-1, 1): [gp_curl(w, (s * x, 0, z), (s * d, 0, e), (0, 0, n), L, .016, GPGOLD, 1.25, "gilt", 5, 16) for x, z, d, e, n, L in (((.02, -.1, 1, .35, 1, .3), (.2, .1, 1, -.3, -1, .26), (.27, -.1, 1, .3, 1, .22), (.03, .1, 1, -.1, -1, .2)) if i == 0 else ((.0, .0, 1, .5, -1, .26), (.0, -.02, 1, -.5, 1, .26), (.22, .02, 1, .4, -1, .24), (.22, -.03, 1, -.4, 1, .24)))]
            w.done(f"scroll {i}", c)
        return c
    return gp_once("scrolls", make)
# The whole wall of one side. Returns where the scroll panels go as (x, z, width).
def gp_wall(k, f, kinds, glow=2.4, red=GPRED, dark=GPDARK, white="#d8cfba", green=GPLEAF, paint=("#5a140d", "#0f2c24", "#101d42")):
    h, K, z, zt, n = f["half"], f["k"], f["z"], f["top"], f["n"]; X = np.linspace(-h, h, n + 1); g = X[1] - X[0]; C = (X[1:] + X[:-1]) / 2; q = lambda a: z + (zt - z) * a; r = .45 * K; A = np.column_stack([X, 0 * X - h, 0 * X + z])[:-1]
    zz = np.array((0, .3, .7, 1.)); R = r * np.array((1., 1., .97, .9)); [k.pole(A + UP * (zt - z) * a, A + UP * (zt - z) * b, ra, red, rb, 20, kind="lacquer") for a, b, ra, rb in zip(zz[:-1], zz[1:], R[:-1], R[1:])]; [k.pole(A + UP * (q(a) - z), A + UP * (q(a) - z + t * K), r * 1.035, GPGOLD, m=20, kind="gilt") for a, t in ((.0, .3), (.745, .12), (.805, .1))]
    for a, t, d in ((.022, .4, .5), (.245, .34, .4), (.675, .34, .4)): y = -h - r * .72; L = h + r * 1.3; k.beam((-L, y, q(a)), (L, y, q(a)), d * K, t * K, red, kind="lacquer"); s = np.column_stack([X, 0 * X + y - d * K / 2, 0 * X + q(a)]); k.pole(s + (0, .02, 0), s - (0, .05, 0), .17 * K, GPGOLD, .13 * K, 6, kind="gilt"); k.blob(s - (0, .05, 0), .13 * K, GPGOLD, kind="gilt")
    zp = zt - 1.02 * K; k.beam((-h - 1.05 * K, -h, zp), (h + 1.05 * K, -h, zp), .6 * K, .8 * K, paint[f["i"] % 3], kind="paint", own=.4); k.beam((-h - .75 * K, -h, zt - .2 * K), (h + .75 * K, -h, zt - .2 * K), 1.15 * K, .4 * K, red, kind="lacquer"); k.beam((-h - .76 * K, -h - .56 * K, zt - .2 * K), (h + .76 * K, -h - .56 * K, zt - .2 * K), .06 * K, .16 * K, GPGOLD, kind="gilt"); y = -h + .04; w = g - 2 * r + .06; out = []
    for i, c in enumerate(C):
        j = min(i, n - 1 - i); m = n // 2; kind = kinds[(4 - (m - j)) % 5]; lo, hi = q(.262), q(.655)
        if kind == "door": lo = q(.045)
        else: k.box((c, y + .06, (q(.045) + q(.23)) / 2), (w, .1, q(.23) - q(.045)), dark, kind="lacquer"); gp_grid(k, c - w / 2 + .06, c + w / 2 - .06, q(.05), q(.222), y - .02, 4, 1, .12, red, "lacquer", .1); e = w / 4 - .3; k.box([(c - w / 2 + w * (u + .5) / 4, y - .01, (q(.05) + q(.222)) / 2) for u in range(4)], (e, .06, (q(.17)) - q(.045)), white, kind="plaster")
        GPBAYS[kind](k, c, w, lo, hi, y, K, glow * (k.r.uniform(.6, 1.2) if k.r.random() < .88 else .12), red, green); zc = (q(.7) + zp - .4 * K) / 2; H_ = zp - .4 * K - q(.7)
        if i % 2 == m % 2: k.box((c, y + .05, zc), (w, .1, H_), white, kind="plaster"); gp_rib(k, np.linspace(-.42, .42, 13) * w, np.array((.1, .16, .24, .38, .6, .86, .98, .86, .6, .38, .24, .16, .1)) * H_, np.array((0, 0, 0, .06, .2, .36, .44, .36, .2, .06, 0, 0, 0)) * H_, .18, red, (c, y - .02, q(.7)), 0., None, "lacquer"); gp_masu(k, (c, y - .02, q(.7) + H_ * .9), .4 * K, .22 * K, red)
        else: gp_light(k, c - w / 2, c + w / 2, zc - H_ / 2, zc + H_ / 2, y + .3, glow * .5, "#ff9a40"); gp_frame(k, c - w / 2, c + w / 2, zc - H_ / 2, zc + H_ / 2, y, .14, .14, red); out.append((c, zc, w))
    return out


# ================================================================ the storeys still being built: raw timber with its joints open
# A round post with its head cut crosswise to take the beams that will drop in from above, and mortises lower down. slots: (height, high) of the mortises, open to the four sides.
def gp_post(k, A, z1, r, tint=GPRAW, slot=.26, deep=.75, slots=(), whole=False, m=20):
    A = np.asarray(A, float); z = z1 if whole else z1 - deep; k.pole(A, (A[0], A[1], z), r * 1.02, tint, r * .96, m, kind="fresh"); r = r * .96
    if not whole:
        a = slot / 2; t0 = math.asin(a / r); t = np.linspace(t0, math.pi / 2 - t0, 7); arc = np.column_stack([np.cos(t), np.sin(t)]) * r; loop = np.concatenate([arc, [(a, a)]]); own_ = k.r.random()
        for q in range(4): L = gp_turn(np.column_stack([loop, 0 * loop[:, 0]]), q * math.pi / 2) + (A[0], A[1], 0); n = len(L); V = np.concatenate([L + (0, 0, z), L + (0, 0, z1)]); i = np.arange(n); inner = gp_turn(np.column_stack([np.interp(np.linspace(0, 1, 7), (0, .5, 1), (arc[0, 0] - .01, a + .004, a + .004)), np.interp(np.linspace(0, 1, 7), (0, .5, 1), (a + .004, a + .004, arc[-1, 1] - .01)), 0 * t]), q * math.pi / 2) + (A[0], A[1], z1); k._add(V[None], np.stack([i, (i + 1) % n, (i + 1) % n + n, i + n], 1), tint, 0., False, V[None] - (A[0], A[1], z1), (9., r, r), "fresh", own_); k._add(np.concatenate([L[:7] + (0, 0, z1), inner])[None], np.stack([np.arange(6), np.arange(1, 7), np.arange(8, 14), np.arange(7, 13)], 1), tint, 0., False, None, (9., 9., 9.), "fresh", own_)
        k.box((A[0], A[1], z + .004), (r * 1.3, r * 1.3, .008), "#2a1a10", kind="fresh")
    for h_, t_ in slots: k.box([(A[0] + dx * (r - .05), A[1] + dy * (r - .05), h_) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))], [(.13, .17, t_), (.13, .17, t_), (.17, .13, t_), (.17, .13, t_)], "#120b07", kind="fresh")
# A squared beam with notches along its top (metres from A, width) and a tenon or a stepped lap at its ends.
def gp_beam(k, A, B, w, h, tint=GPRAW, notch=(), ends=("tenon", "tenon"), kind="fresh"):
    A, B = np.asarray(A, float), np.asarray(B, float); L = np.linalg.norm(B - A); d = (B - A) / L; own_ = k.r.random(); low = h * .72; k.beam(A - UP * (h - low) / 2, B - UP * (h - low) / 2, w, low, tint, kind=kind, own=own_); e = [0.] + sorted([v for p, q in notch for v in (p - q / 2, p + q / 2)]) + [L]; s = [(a, b) for a, b in zip(e[::2], e[1::2]) if b - a > .02]; k.beam([A + d * a + UP * low / 2 for a, b in s], [A + d * b + UP * low / 2 for a, b in s], w, h - low, tint, kind=kind, own=own_)
    for P, q, e_ in ((A, -1, ends[0]), (B, 1, ends[1])):
        if e_ == "tenon": k.beam(P, P + d * q * .34, w * .34, h * .62, tint, kind=kind, own=own_)
        elif e_ == "lap": k.beam(P - UP * h * .25, P + d * q * .8 - UP * h * .25, w, h * .5, tint, kind=kind, own=own_); k.beam(P + d * q * .72, P + d * q * .8, w, h * .3, tint, kind=kind, own=own_)
# The bones of one unfinished storey. stage .6: framed, bracketed, half roofed; .3: framed, brackets begun; 0: posts and the first beams. Returns bracket feet as (x, y, z, yaw, kind).
def gp_bones(k, f, stage, seed=0):
    r = np.random.default_rng(seed); h, K, z, zt, n = f["half"], f["k"], f["z"], f["top"], f["n"]; X = np.linspace(-h, h, n + 1); R = .43 * K; g = X[1] - X[0]; feet = []; zp = zt - .42 * K - .38 * K; inner = h * .46; ho = 2.3
    # which bays of each side already have their tie beam
    tied = [np.ones(n, bool) if stage > 0 else r.random(n) < p for p in (.55, .9, .35, .0)]
    for s in range(4):
        q = Works(seed * 5 + s); a = s * math.pi / 2
        for i in range(n):
            left, here = tied[s][i - 1] if i else tied[s - 1][-1], tied[s][i]; gp_post(q, (X[i], -h, z), zt - (.42 * K if stage > 0 else -.0), R, slots=[(z + (zt - z) * .25, .42 * K), (z + (zt - z) * .68, .42 * K)] if stage < .6 else (), whole=stage > 0)
            if here: gp_beam(q, (X[i] + (R * .8 if stage > 0 else -.0), -h, zp), (X[i + 1] - (R * .8 if stage > 0 else -.0), -h, zp), .3 * K, .74 * K, notch=[(g * .5 - R, .22)] if stage < .6 else (), ends=("", ""))
            for lv, p in ((.25, .8 if stage > .1 else .45), (.68, .85 if stage > .1 else .15)):
                if stage >= .6 or r.random() < p: gp_beam(q, (X[i] + R * .9, -h, z + (zt - z) * lv), (X[i + 1] - R * .9, -h, z + (zt - z) * lv), .22 * K, .38 * K, ends=("", ""))
            if stage < .6 and r.random() < (.35 if stage > 0 else .6): e = 1 if r.random() < .5 else -1; m = (X[i] + X[i + 1]) / 2; q.pole((m - e * g * .46, -h - R - .1, z + .3), (m + e * g * .46, -h - R - .1, z + (zt - z) * .8), .075, GPCEDAR, m=7, kind="bark"); gp_lash(q, [(m - e * g * .44, -h - R - .06, z + .5), (m + e * g * .44, -h - R - .06, z + (zt - z) * .77)], .13)
        if stage > 0:
            j = np.linspace(-1, 1, n + 1); part = (-1, 1) if stage >= .6 else ((-1, .12), (-1, 1), (-1, -.3), (-1, 1))[s]; q.beam((part[0] * (h + .75 * K), -h, zt - .2 * K), (part[1] * (h + .75 * K), -h, zt - .2 * K), 1.1 * K, .4 * K, GPRAW, kind="fresh"); P = np.linspace(-h, h, 2 * n + 1)[1:-1]; P = P if stage >= .6 else P[(P > part[0] * h) & (P < part[1] * h - .5) & ((s != 3) | (P < h * .3))]
            for x in P: feet.append((*gp_turn((x, -h, zt), a), a, 0))
            if stage >= .6 or s in (0, 3): feet.append((*gp_turn((h, -h, zt), a), a, 1)) if stage >= .6 or s == 3 else None
        k.put(q, (0, 0, 0), a)
    # the ring of inner posts round the great pillar, and the beams that tie it to the outer frame
    J = [(x, y) for x in (-inner, 0, inner) for y in (-inner, 0, inner) if x or y]; [gp_post(k, (x, y, z), zt - .1, R * 1.05, whole=stage > 0, slots=[(z + (zt - z) * .68, .4 * K)]) for x, y in J]
    if stage > 0:
        for e in (-inner, 0, inner): [gp_beam(k, a, b, .34 * K, .62 * K, notch=[(v, .2) for v in np.arange(1.2, 2 * h - 1, 1.6)] if abs(e) else (), ends=("", "")) for a, b in ((((-h, e, zp - .5 * K), (h, e, zp - .5 * K)), ((e, -h, zp - .1 * K), (e, h, zp - .1 * K))) if e else (((-h, e, zp - .5 * K), (-ho, e, zp - .5 * K)), ((ho, e, zp - .5 * K), (h, e, zp - .5 * K)), ((e, -h, zp - .1 * K), (e, -ho, zp - .1 * K)), ((e, ho, zp - .1 * K), (e, h, zp - .1 * K))))]
    # floor: joists everywhere, boards where they have been nailed
    Y = np.arange(-h, h + .1, 1.15); k.beam(np.column_stack([Y, 0 * Y - h, 0 * Y + z - .2]), np.column_stack([Y, 0 * Y + h, 0 * Y + z - .2]), .2, .26, GPRAW, kind="fresh"); f_ = {.6: 1.1, .3: .5, 0.: .12}[stage]; w_ = .34; yy = np.arange(-h, h, w_); L = np.where(np.abs(yy) < ho, h - ho, 2 * h)
    for s in (-1, 1):
        for i, y in enumerate(yy):
            x0, x1 = (ho, h) if abs(y) < ho else (0, h); c = f_ * (1.3 if s < 0 else .8) + r.normal(0, .1); e = x0 + (x1 - x0) * min(max(c, 0), 1)
            if e > x0 + .5: k.beam((s * x0, y, z - .03), (s * (e + (r.uniform(0, .5) if e < x1 else 0)), y, z - .03), w_ * .96, .07, np.array(C_(GPRAW)) * r.uniform(.6, 1.15), kind="fresh")
    return np.array(feet)
# Between two unfinished storeys: short posts from the plates below to the sill of the next floor, braced crosswise. a is the storey below, b the one it carries.
def gp_stubs(k, a, b):
    h, n, z0, z1 = b["half"], b["n"], a["top"] - .1, b["z"] - .34; X = np.linspace(-h, h, n + 1); A = np.concatenate([gp_turn(np.column_stack([X[:-1], 0 * X[:-1] - h, 0 * X[:-1] + z0]), s * math.pi / 2) for s in range(4)]); H = UP * (z1 - z0); k.beam(A, A + H, .4, .4, GPRAW, kind="fresh")
    for s in range(4):
        q = Works(s); [gp_beam(q, (-h - .5, -h, z), (h + .5, -h, z), .42, .46, ends=("", "")) for z in (z1 - .1,)]; gp_beam(q, (-h, -h + .02, z0 + (z1 - z0) * .5), (h, -h + .02, z0 + (z1 - z0) * .5), .2, .3, ends=("", "")); i = np.arange(0, n - 1, 2) + s % 2; i = i[i < n]; q.beam(np.column_stack([X[i], 0 * i - h - .22, 0 * i + z0 + .3]), np.column_stack([X[i + 1], 0 * i - h - .22, 0 * i + z1 - .4]), .12, .2, GPRAW, kind="fresh"); q.beam(np.column_stack([X[i + 1], 0 * i - h + .22, 0 * i + z0 + .3]), np.column_stack([X[i], 0 * i - h + .22, 0 * i + z1 - .4]), .12, .2, GPRAW, kind="fresh"); k.put(q, (0, 0, 0), s * math.pi / 2)
    i = h * .46; k.beam([(x, y, z0) for x in (-i, 0, i) for y in (-i, 0, i) if x or y], [(x, y, z1 + .1) for x in (-i, 0, i) for y in (-i, 0, i) if x or y], .5, .5, GPRAW, kind="fresh")
# Rope wound round a crossing of two poles: a few turns each way and the tucked end. C are the crossings, r how thick the bundle is.
def gp_lash(k, C, r=.12, yaw=0., tint=ROPE):
    C = np.asarray(C, float).reshape(-1, 3); k.stamp(*GPLASH, C, np.asarray(r) * (np.ones(len(C)) if np.ndim(r) == 0 else 1), tint, np.asarray(yaw) + k.r.normal(0, .1, len(C)), k.r.normal(0, .12, len(C)), kind="rope")
def gp_lash_():
    V, F, n = [], [], 0; a = np.linspace(0, math.tau, 9)
    for t in (.72, -.72):
        for o in (-.42, 0, .42): R, w = 1.12 + .1 * (o == 0), .23; P = np.stack([np.stack([0 * a + o + x, R * h * np.cos(a), R * h * np.sin(a)], -1) for x, h in ((-w, .92), (0, 1.12), (w, .92))]); P = np.stack([P[..., 0] * math.cos(t) - P[..., 2] * math.sin(t), P[..., 1], P[..., 0] * math.sin(t) + P[..., 2] * math.cos(t)], -1); V.append(P.reshape(-1, 3)); F.append(grid(3, 9) + n); n += 27
    return np.concatenate(V), np.concatenate(F)
GPLASH = gp_lash_()
# The great pillar at the heart: cedar logs scarfed end to end and hooped with iron, standing free of every floor. At its head the fans and five-coloured streamers of the ridge-raising.
def gp_heart(k, z0, z1, r0=1.45, r1=1.05, fans=True):
    Z = np.r_[np.arange(z0, z1 - 6, 11.), z1]; R = np.interp(Z, (z0, z1), (r0, r1))
    for a, b, ra, rb in zip(Z[:-1], Z[1:], R[:-1], R[1:]):
        k.pole((0, 0, a), (0, 0, b), ra, GPRAW, rb, 28, kind="fresh"); [k.pole((0, 0, a + q), (0, 0, a + q + .22), ra * 1.025, IRON, m=28, kind="metal") for q in (.25, 1.5, 2.75) if a > z0]
        if a > z0: k.box([(0, s * ra * .985, a + 1.55) for s in (-1, 1)] + [(s * ra * .985, 0, a + 1.55) for s in (-1, 1)], [(.05, .06, 2.2), (.05, .06, 2.2), (.06, .05, 2.2), (.06, .05, 2.2)], "#2a1a10", kind="wood"); k.box([(0, s * ra * .99, a + 1.6) for s in (-1, 1)], (.34, .2, .34), "#7a4a2a", kind="wood")
    k.turned([(0, 0), (r1 * .55, 0), (r1 * .5, 1.5), (r1 * .42, 1.6), (0, 1.6)], (0, 0, z1), GPRAW, 16, kind="fresh")
    if fans:
        k.beam((0, 0, z1 + 1.2), (0, 0, z1 + 6.2), .2, .2, "#e3c793", kind="fresh"); k.beam((-1.5, 0, z1 + 3.1), (1.5, 0, z1 + 3.1), .12, .16, "#e3c793", kind="fresh")
        for x, z, a0, q in ((0, z1 + 5.4, 0, 1.), (-1.15, z1 + 3.7, .5, .8), (1.15, z1 + 3.7, -.5, .8)):
            m = 15; a = np.linspace(-1.15, 1.15, m) + a0; u = np.array((.22, .72, 1.))[:, None] * 1.25 * q; P = np.stack([x + u * np.sin(a), .035 * (np.arange(m) % 2)[None] - .12 + 0 * u, z + u * np.cos(a)], -1); col = np.where((np.arange(3)[:, None] > 0) & (np.abs(np.arange(m) - 7) < 9)[None], 1., .75)[..., None] * np.array(C_("#efe4cc")); k.sheet(P, col.reshape(-1, 3), 0., False, "cloth"); k.turned([(0, 0), (.36 * q, 0), (.36 * q, .02), (0, .02)], (0, 0, 0), "#c02a18", 16) if False else None; b = np.linspace(0, math.tau, 13); D = np.stack([np.column_stack([x + .75 * q * math.sin(a0) + v * np.cos(b), 0 * b - .16, z + .78 * q * math.cos(a0) + v * np.sin(b)]) for v in (.01, .33 * q)]); k.sheet(D, "#c02a18", 0., False, "cloth")
        for i, c in enumerate(("#2f5f9a", "#c9a02c", "#b52a1c", "#e8e0cc", "#4a2f6a")): t = np.linspace(0, 1, 16); w = np.array(WIND); P = np.array((-.36 + .18 * i, -.1, z1 + 2.95)) - UP * (4.2 * t)[:, None] + w * (1.5 * t ** 1.6 + .22 * np.sin(t * 9 + i) * t)[:, None]; k.sheet(np.stack([P - (.07, 0, 0), P + (.07, 0, 0)], 1), c, 0., True, "cloth")


# ================================================================ lamps that light
# A collection of three lit lanterns: paper, mark and a real light inside each, so that copies shine on whatever hangs near them.
def gp_lit(kind="amber", power=60.):
    def make():
        c = collection(f"gp lit {kind} {power:.0f}"); spec = dict(amber=("匠", "#ff9f3d", .2, .52), red=("祭", "#ff5522", .2, .5), white=("風", "#ffc77a", .19, .56), plain=("", "#ff8f34", .18, .42), tea=("茶", "#ffb052", .2, .5), tall=("御神燈", "#ffa648", .2, .86), dot=("", "#ff9a40", .1, .22))[kind]
        for i, q in enumerate((.7, 1., 1.35)):
            b = bpy.data.collections.new(f"lit {kind} {i}"); c.children.link(b); w = Works(i); paperlamp(spec[0], spec[1], R=spec[2], h=spec[3], glow=2.6 * (.8 + .25 * i))(w, w.r); o = w.done(f"lit {kind} paper {i}", b); o.visible_shadow = False
            l = bpy.data.lights.new(f"lit {kind} {power:.0f} {i}", "POINT"); l.energy = power * q; l.color = tuple(C_("#ff8a35") if kind == "red" else C_("#ffa552")); l.shadow_soft_size = .16; p = bpy.data.objects.new(l.name, l); b.objects.link(p); p.location = (0, 0, -.12 - spec[3] / 2)
        return c
    return gp_once(("lit", kind, power), make)
def gp_lamps(name, at, kind="amber", size=1., power=60., root=None, seed=0):
    """Lit lanterns hung from the points at."""
    at = np.asarray(at, float).reshape(-1, 3)
    if len(at): r = np.random.default_rng(seed + len(at)); o = stand(name, at, gp_lit(kind, power), None, np.asarray(size) * r.uniform(.9, 1.12, len(at)), tilt=r.normal(0, .04, (len(at), 3)), seed=seed); root and gp_under(root, o); return o
def gp_wash(name, at, to, size, tall, power, color="#ff9548", root=None):
    """A wide soft lamp nobody sees: the light a row of windows or lanterns throws."""
    o = spot(name, at, to, power, color, size, None, tall); o.visible_camera = False; root and gp_under(root, o); return o

# ================================================================ the tower itself
def gp_podium(name, half, base, rail, skirt=14., lamps_=True):
    """Fitted stone with a moulded cap, stairs on all four sides, stone lanterns at their feet. Returns the object and where its lamps burn."""
    k = Works(9); t = np.linspace(0, 1, 8); R = half + 2.2 * (1 - t) ** 1.7; z = -1.5 + (base - .9 + 1.5) * t; P = np.stack([np.stack([-R, -R, z], -1), np.stack([R, -R, z], -1)], 1)
    for s in range(4): masonry(k, gp_turn(P, s * math.pi / 2), 1.15, .22, "#7d766a", seed=s, fine=9.)
    k.box([(0, s * (half + 1.), -skirt / 2 - 1) for s in (-1, 1)] + [(s * (half + 1.), 0, -skirt / 2 - 1) for s in (-1, 1)], [(2 * half + 4, 2.2, skirt)] * 2 + [(2.2, 2 * half + 4, skirt)] * 2, "#6a645a", kind="stone"); n = int(2 * half / 2.6); x = (np.arange(n) + .5) / n * 2 * half - half
    for s in range(4):
        a = s * math.pi / 2; k.box(gp_turn(np.column_stack([x, 0 * x - half + .5, 0 * x + base - .62]), a), (2 * half / n - .03, 1.7, .5), "#8d8576", a, kind="stone"); k.box(gp_turn(np.column_stack([x, 0 * x - half + .35, 0 * x + base - .2]), a), (2 * half / n - .02, 2.1, .4), "#9a9282", a, kind="stone")
        q = Works(s); m = int(round((base + .3) / .19)); y = -half - .4 - np.arange(m) * .34; zz = base - .1 - np.arange(m) * base / m; q.box(np.column_stack([0 * y, y - 1.2, zz - .3]), (7.2, 3., .6), "#8b8374", kind="stone"); [q.beam((e * 4.1, -half - .2, base + .15), (e * 4.1, -half - m * .34 - 1., .35), .9, .8, "#948c7c", kind="stone") for e in (-1, 1)]; [q.box((e * 4.1, -half - m * .34 - 1.6, .6), (1.2, 1.3, 1.3), "#8d8576", kind="stone") for e in (-1, 1)]; lamps_ and [toro(q, (e * 6.6, -half - m * .34 - 1.4, 0), 1.35, 3.2) for e in (-1, 1)]; k.put(q, (0, 0, 0), a)
        for e in (-1, 1): u = np.linspace(e * 4.4, e * (half - .5), max(int(half / 2.4), 3)); A = gp_turn(np.column_stack([u, 0 * u - half + .1, 0 * u + base]), a); k.beam(A, A + UP * 1.15, .22, .22, rail, kind="lacquer"); k.turned([(.13, 0), (.16, .08), (.1, .16), (.16, .3), (.12, .42), (0, .56)], A[0] + UP * 1.12, GPGOLD, 12, kind="gilt"); [k.beam(A[0] + UP * v, A[-1] + UP * v, .15, .13, rail, kind="lacquer") for v in (.42, 1.)]
    v = np.arange(-half + 1.4, half - 1., 1.5); g = np.stack(np.meshgrid(v, v), -1).reshape(-1, 2); g = g[np.abs(g).max(1) > half * .55]; k.box(np.column_stack([g, np.full(len(g), base - .1)]), (1.47, 1.47, .22), "#8f8879", kind="stone"); return k.done(name)
def gp_storey(root, name, f, kinds, glow, tile, red, dark, white, rail, seed=0, lit=1., board="匠"):
    """A finished storey: one side of roof, eaves and balcony set down four times, walls that differ all round, and everything that is hung or carved as instances."""
    h, K, z, zt = (f[n] for n in ("half", "k", "z", "top")); w = Works(seed); gp_tiles(w, f, tile); beast = gp_hip(w, f, tile); w.r = np.random.default_rng(seed); tip = gp_rafters(w, f, red); gp_ties(w, f, red); gp_deck(w, f, dark, rail) if f["i"] or f["z"] > 1 else None; o = w.done(name + " side"); gp_under(root, o); [gp_under(root, copy(o, (0, 0, 0), s * math.pi / 2)) for s in (1, 2, 3)]
    k = Works(seed + 50); sc = []
    for s in range(4): q = Works(seed * 9 + s); a = s * math.pi / 2; sc += [(*gp_turn((x, -h - .02, v), a), a, w_) for x, v, w_ in gp_wall(q, f, kinds, glow, red, dark, white)]; k.put(q, (0, 0, 0), a); gp_board(k, board, gp_turn((0, -h - 2.75 * K, zt + 1.35 * K), a), 1.15 * K, a) if board else None
    k.box((0, 0, (z + zt) / 2), (2 * h - 7.6, 2 * h - 7.6, zt - z), "#2a1810", kind="wood"); k.box([(0, 0, z - .12), (0, 0, zt - .05)], [(2 * h, 2 * h, .2)] * 2, "#6b4a30", kind="planks"); H = f["T"]; k.box((0, 0, f["ze"] + f["rise"] - .6 * K), (2 * H - .5, 2 * H - .5, 2.2 * K), dark, kind="wood"); gp_under(root, k.done(name + " walls"))
    a4 = np.arange(4) * math.pi / 2; X = np.linspace(-h, h, 2 * f["n"] + 1)[1:-1]; P = np.concatenate([gp_turn(np.column_stack([X, 0 * X - h, 0 * X + zt]), a) for a in a4]); C = np.stack([gp_turn((h, -h, zt), a) for a in a4]); ka = np.repeat(a4, len(X)); at = lambda x, y, v: np.stack([gp_turn((x, y, v), a) for a in a4]); q = -math.pi / 4
    gp_under(root, stand(name + " brackets", np.concatenate([P, C]), gp_clusters(), np.r_[ka, a4], K, np.r_[0 * ka, 0 * a4 + 1].astype(int)), stand(name + " scrolls", [v[:3] for v in sc], gp_scrolls(), [v[3] for v in sc], [v[4] for v in sc], seed=seed) if sc else None)
    zp = zt - 1.02 * K; d = np.array((.7071, -.7071, 0.)); D = np.concatenate([at(*tip), at(h + 1.05 * K, -h, zp), at(h, -h - 1.05 * K, zp)]); gp_under(root, stand(name + " dragons", D, gp_heads(), np.r_[a4 + q, a4, a4 - math.pi / 2], np.r_[np.full(4, 1.15 * K), np.full(8, 1.25 * K)], 0), stand(name + " bells", at(*(tip + d * .42 * K - UP * .42 * K)), gp_bells(), a4, 1.35 * K), stand(name + " beasts", at(*beast), gp_heads(), a4 + q, 1.1 * K, 1))
    if lit:
        x = np.linspace(-h, h, f["n"] + 1); x = (x[1:] + x[:-1])[::2] / 2; L = np.concatenate([gp_turn(np.column_stack([x, 0 * x - h - 2.3 * K, 0 * x + zt + .55 * K]), a) for a in a4]); L = L[np.abs(L).min(1) > .6] if board else L; f["lamps"] = L; k = Works(1); k.pole(L, L + UP * .72 * K, .02, "#2a2320", m=4, kind="rope"); gp_under(root, k.done(name + " cords")); gp_lamps(name + " lamps", L, "amber", 1.5, 90. * lit, root, seed)
        for s in range(4): gp_wash(f"{name} wash {s}", gp_turn((0, -h - 2.4 * K, zt - 1.6 * K), s * math.pi / 2), gp_turn((0, -h - 3.4 * K, zt + 6), s * math.pi / 2), 2 * h, 1.2, 420. * lit * K, "#ff9548", root); gp_wash(f"{name} glow {s}", gp_turn((0, -h - .25, z + 3.6 * K), s * math.pi / 2), gp_turn((0, -h - 6, z + 2.4 * K), s * math.pi / 2), 2 * h * .9, 2.4 * K, 260. * lit * K, "#ffa050", root)
    return tip
def gp_heads():
    """Collection: 0 gilt dragon, 1 tile-grey dragon for ridges, 2 raw wood."""
    def make():
        c = collection("gp heads"); w = Works(1); gp_dragon(w); w.done("head 0", c); w = Works(1); gp_dragon(w, "#23282f", "#2c333c", "#23282f", "tile", .034); w.done("head 1", c); w = Works(1); gp_dragon(w, GPRAW, GPRAW, GPRAW, "fresh"); w.done("head 2", c); return c
    return gp_once("heads", make)
def gp_bells():
    def make(): c = collection("gp bells"); w = Works(1); gp_bell(w); w.done("wind bell", c); return c
    return gp_once("bells", make)
def gp_rawstorey(root, name, f, stage, seed=0, lit=1., above=None):
    """An unfinished storey: its bones, then brackets, rafters, boards and first tiles as far as the crews have got."""
    k = Works(seed + 70); feet = gp_bones(k, f, stage, seed); above and gp_stubs(k, f, above); h, K, zt, W = f["half"], f["k"], f["top"], f["eave"]
    if stage >= .6:
        S, half, top, Wt = gp_slope(f); far = {0: (lambda x: x < .62 * W, lambda x: x < .3 * W), 1: (lambda x: x > -.45 * W, lambda x: x > .1 * W), 2: (lambda x: x < 2 * W, lambda x: x < .55 * W), 3: (lambda x: x < 2 * W, lambda x: x < 2 * W)}
        for s in range(4):
            q = Works(seed + s); gp_ties(q, f, GPRAW, kind="fresh", ends="#e3c793"); gp_rafters(q, f, GPRAW, "#ead6b0", on1=far[s][0], on2=far[s][1], boards=False, kind="fresh", corner=s in (1, 2, 3)); ex, vy = {0: (-.12, .72), 1: (.55, .4), 2: (-.45, .6), 3: (.7, .9)}[s]; m = int(math.hypot(Wt - f["T"], f["rise"]) / .3); r = q.r
            for j in range(m):
                v = (j + .5) / m
                if v > vy + .05 or s == 1: continue
                e = half(v) * .985; x1 = min(e, ex * Wt + (vy - v) * 5 + r.normal(0, .5) - (j % 3) * .7); x = -e
                while x < x1 - .6: b = min(x + r.uniform(3.4, 4.6), x1); u = np.linspace(x, b - .02, 5); P = S(u, 0 * u + v) - UP * .09; k_ = np.array(C_("#c9a067")) * r.uniform(.65, 1.15); q.beam(P[:-1], P[1:], .285, .045, k_, kind="fresh", own=r.random()); x = b
            if s == 3: gp_tiles(q, f, "#39424c", laid=lambda x, v: (x < .34 * Wt - v * 9) & (v < .8) & (x > -2 * Wt)); 
            if s in (0, 3, 2): gp_stacks(q, S, Wt, r, (-.7, -.2) if s == 0 else (.36, .6) if s == 3 else (-.75, -.5), .2, .55, 9 if s else 14)
            k.put(q, (0, 0, 0), s * math.pi / 2)
    elif stage > 0:
        for s, part in ((0, (-1, .1)), (3, (-1, .3)), (1, (-1, .95))): q = Works(seed + s); gp_ties(q, f, GPRAW, part, "fresh", "#e3c793"); k.put(q, (0, 0, 0), s * math.pi / 2)
    o = k.done(name); gp_under(root, o)
    if len(feet): gp_under(root, stand(name + " brackets", feet[:, :3], gp_clusters(True), feet[:, 3], K, feet[:, 4].astype(int)))
    if lit:
        z = f["z"]; i = h * .46; L = [(x, y, zt - 2.2 * K) for x in (-h * .75, -i * .5, i * .5, h * .75) for y in (-h * .75, -i * .5, i * .5, h * .75)]; f["lamps"] = np.array(L); w = Works(1); w.pole(L, np.array(L) + UP * 1.1 * K, .015, "#2a2320", m=4, kind="rope"); gp_under(root, w.done(name + " cords")); gp_lamps(name + " lamps", L, "plain", 1.5, 150. * lit, root, seed)
# Tiles waiting on the roof boards: pans packed on edge in short rows, held by a batten.
def gp_stacks(k, S, W, r, across, v0, v1, n):
    for i in range(n):
        x, v = r.uniform(*across) * W, r.uniform(v0, v1); p = S(np.array([x]), np.array([v]))[0]; m = int(r.integers(9, 16)); X = x + (np.arange(m) - m / 2) * .075; P = S(X, 0 * X + v) + UP * .17; k.box(P, (.05, .36, .34), np.array(C_("#38424d")) * r.uniform(.7, 1.3, (m, 1)), r.normal(0, .06, m), kind="tile"); k.beam(p + (-m * .042, -.24, .03), p + (m * .042, -.24, .03), .06, .09, GPRAW, kind="fresh")
def pagoda(name, w0=40., w1=23., floors=9, built=6, tall0=8.4, tall1=6., over=9.5, seed=0, spire=1., glow=2.4, tile="#323b46", dark=GPDARK, base=5., wall="#d8cfba", rail=GPRED, bay=4.4, post=GPRED, lit=1., fans=True):
    """The great tower. Storeys below built are finished and lit, the ones above are raw timber round a free centre pillar; built = floors gives it a roof and a bronze spire.
    Returns an object that carries all its parts, and a record of every storey for hanging scaffold, ramps and lamps on."""
    log = gp_plan(w0, w1, floors, built, tall0, tall1, over, base, bay); half = w0 / 2 + 7.4; k = Works(seed)
    if base: root = gp_podium(name, half, base, rail)
    else: k.box((0, 0, .1), (w0, w0, .2), dark, kind="wood"); root = k.done(name); k = Works(seed)
    for i, f in enumerate(log):
        if f["built"] >= 1: gp_storey(root, f"{name} {i + 1}", f, GPFLOORS[i % len(GPFLOORS)], glow, tile, post, dark, wall, rail, seed * 31 + i, lit, "石木水火風空光星天"[i % 9])
        else: gp_rawstorey(root, f"{name} {i + 1}", f, f["built"], seed * 31 + i, lit, log[i + 1] if i + 1 < floors else None)
    if built >= floors: gp_spire(k, (0, 0, log[-1]["ze"] + log[-1]["rise"] - .3), spire); gp_under(root, k.done(name + " spire"))
    else: gp_heart(k, log[max(built - 1, 0)]["top"], log[-1]["top"] + 12., fans=fans); gp_under(root, k.done(name + " heart"))
    return root, log
# The bronze spire: dew basin, inverted bowl, lotus, nine rings hung with bells, water flame, dragon wheel and jewel; 34 m at s = 1.
def gp_spire(k, at, s=1., tint="#b98a3c", kind="metal"):
    f = Works(7); f.box([(0, 0, .5), (0, 0, 1.6), (0, 0, 2.6)], [(4.2, 4.2, 1.), (3.6, 3.6, 1.3), (4.4, 4.4, .5)], tint, kind=kind); f.turned([(1.9, 2.8), (1.85, 3.4), (1.5, 4.1), (.9, 4.5), (.5, 4.6)], (0, 0, 0), tint, 28, kind=kind); f.pole((0, 0, 0), (0, 0, 31), .42, tint, .16, 14, kind=kind); a = np.arange(8) / 8 * math.tau; u = np.linspace(-1, 1, 7)
    for q in a: w = np.cos(u * 1.3) ** .6; P = np.stack([np.stack([.5 + v * 1.5 + 0 * u, u * (.42 + .5 * v) * (1 - v ** 4 * .98), 4.7 + 1.1 * v ** 1.6 + .12 * u * u], -1) for v in np.linspace(0, 1, 7)]); f.sheet(gp_turn(P, q), tint, 0., True, kind)
    for j, r_ in enumerate(np.linspace(2.45, 1.4, 9)):
        z = 7. + 1.95 * j; f.turned([(r_ * .86, 0), (r_, .05), (r_ * 1.03, .28), (r_, .5), (r_ * .86, .55), (r_ * .84, .28), (r_ * .86, 0)], (0, 0, z), tint, 36, kind=kind); f.turned([(.3, -.1), (.55, 0), (.55, .55), (.3, .65)], (0, 0, z), tint, 16, kind=kind); f.beam([(0, 0, z + .28)] * 8, np.column_stack([np.cos(a), np.sin(a), 0 * a]) * r_ * .88 + (0, 0, z + .28), .1, .3, tint, kind=kind); [gp_bell(f, (1.02 * r_ * math.cos(b), 1.02 * r_ * math.sin(b), z + .02), .55, tint) for b in a + .39]
    for q in range(4): o = Works(q); [gp_curl(o, (.2, 0, z), (d, 0, 1.), (1, 0, -.4 * e), L, .055, tint, 1.2, kind, 6, 18) for z, d, e, L in ((25., .8, 1, 1.7), (26.2, .55, 1, 1.5), (27.2, .35, 1, 1.2), (24.6, 1.2, -1, 1.3), (25.8, 1., -1, 1.2))]; f.put(o, (0, 0, 0), q * math.pi / 2)
    f.turned([(0, 29.), (.5, 29.2), (.75, 29.8), (.5, 30.4), (.15, 30.6)], (0, 0, 0), tint, 18, kind=kind); f.turned([(.1, 31.), (.6, 31.5), (.78, 32.2), (.55, 32.9), (.2, 33.5), (0, 34.3)], (0, 0, 0), "#e0ac46", 20, kind="gilt"); k.put(f, at, 0., s)


# ================================================================ poles and rope: the scaffold and the ramp
# Poles tied end to end into one crooked line through the points P, with a binding at each splice.
def gp_mast(k, P, r, tint=GPCEDAR, r1=None, over=.9, kind="bark", lash=True):
    P = np.asarray(P, float); n = len(P) - 1; R = np.linspace(r, r1 or r * .8, n + 1); d = P[1:] - P[:-1]; d /= np.linalg.norm(d, axis=1)[:, None]; o = np.zeros((n, 3)); o[1::2, :2] = R[0] * .75; k.pole(P[:-1] - d * over * .5 + o, P[1:] + d * over * .5 + o, R[:-1], tint, R[1:] * .92, 8, kind=kind)
    if lash and n > 1: C = P[1:-1] + np.array((R[0] * .37, R[0] * .37, 0)); [k.pole(C + UP * z, C + UP * (z + .16), R[1:-1] * 1.75, ROPE, m=8, kind="rope") for z in (-.34, .2)]
# A ladder from A up to B, its rungs bound to two poles; side is the way its width runs.
def gp_ladder(k, A, B, side=(1, 0, 0), wide=.5, tint=GPBAMB):
    A, B, s = (np.asarray(v, float) for v in (A, B, side)); s = s / np.linalg.norm(s) * wide / 2; k.pole([A - s, A + s], [B - s * .85, B + s * .85], .045, tint, .036, 7, kind="bamboo"); n = max(int(np.linalg.norm(B - A) / .33), 2); t = (np.arange(1, n) / n)[:, None]; C = A + (B - A) * t; k.pole(C - s * 1.16, C + s * 1.16, .026, tint, m=6, kind="bamboo"); k.pole(np.concatenate([C - s * .95 - (B - A) * .004, C + s * .95 - (B - A) * .004]), np.concatenate([C - s * .95 + (B - A) * .004, C + s * .95 + (B - A) * .004]), .058, ROPE, m=6, kind="rope")
# A straw mat hung from a pole to keep the wind off; P is its top edge from left to right, it hangs down by h and belly out along o.
def gp_mat(k, A, B, h, o, tint="#b79a5c", belly=.25, kind="straw"):
    A, B, o = (np.asarray(v, float) for v in (A, B, o)); r = k.r; u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 7)); b = belly * r.uniform(.5, 1.3) * np.sin(v * math.pi * .8) * (1 - .5 * (2 * u - 1) ** 2) + .05 * np.sin(u * 19 + r.uniform(0, 6)); P = A + (B - A) * u[..., None] - UP * (h * v * (1 + .03 * np.sin(u * 9)))[..., None] + o * b[..., None]; k.sheet(P, np.array(C_(tint)) * r.uniform(.7, 1.2), 0., True, kind); n = 5; k.pole(P[0, ::2] - UP * .02, P[0, ::2] + UP * .16 - o * .03, .02, ROPE, m=4, kind="rope"); k.pole(P[-1, 0], P[-1, -1], .03, GPBAMB, m=6, kind="bamboo")
def scaffold(w, half, z0, z1, gap=3.4, lift=4.2, deep=2.4, sides=(0, 1, 2, 3), seed=0, tint=GPBAMB, plank="#a5814f", cover=1., mats=.12, open_=None):
    """Cedar and bamboo lashed into bays round a square tower: uprights spliced and a little crooked, cross poles, plank walks, rails, ladders, wind mats, rope at every crossing.
    half is a number, or a rule giving half the width at any height. open_(side, x, z) keeps a stretch free of rails and mats. Returns places to stand."""
    r = np.random.default_rng(seed); hw = half if callable(half) else (lambda z: half); lv = np.arange(z0, z1 + .1, lift); spots = []; free = open_ or (lambda s, x, z: False); keep_r, w.r = w.r, r
    for s in sides:
        o, r_ = OUT4[s], RUN4[s]; n = max(int(2 * hw(z0) / gap), 2) + 1; u = np.linspace(-1, 1, n) + r.normal(0, .008, n); at = lambda x, z, lay: o * (hw(z) + lay) + r_ * x + UP * z; yaw = s * math.pi / 2; cedar_ = r.random(n) < .4; X = lambda z, lay: u * (hw(z) + lay)
        for lay in (0., deep):
            N = np.stack([np.stack([at(x, c, lay) for x in X(c, lay)]) + r.normal(0, .045, (n, 3)) * (1, 1, 0) for c in lv])           # nodes: level, column
            for j in range(n):
                top = len(lv) if r.random() < .7 else len(lv) - 1; top = min([top] + [i for i, c in enumerate(lv) if free(s, X(c, lay)[j], c)]); P = N[:top, j]
                if top < 2: continue
                P = np.vstack([P, P[-1] + UP * r.uniform(.4, 2.2)]); gp_mast(w, P, .1 if cedar_[j] else .075, GPCEDAR if cedar_[j] else tint, .075 if cedar_[j] else .06, 1., "bark" if cedar_[j] else "bamboo", False)
            for i, c in enumerate(lv):
                for q in ((0., .27) if lay else (0.,)):
                    if q and i == len(lv) - 1: continue
                    x0 = -hw(c) - lay - 1.1
                    while x0 < hw(c) + lay:
                        x1 = min(x0 + r.uniform(1.8, 3.2) * gap, hw(c) + lay + r.uniform(.6, 1.4)); m = (x0 + x1) / 2; z = c + q * lift
                        if not free(s, m, c + q * lift): a, b = at(x0, z, lay + .1), at(x1, z + r.uniform(-.09, .09), lay + .1); w.pole(a, b, .062, tint, .05, 6, kind="bamboo")
                        x0 = x1 - r.uniform(.4, .9)
            i, j = np.meshgrid(np.arange(len(lv)), np.arange(n), indexing="ij"); ok = (r.random(i.shape) < .94) & ~np.array([[free(s, x, c) for x in X(c, lay)] for c in lv]); gp_lash(w, N[i[ok], j[ok]] + o * .05, .13, yaw)
        for i, c in enumerate(lv):
            H = hw(c); j = np.array([not free(s, x, c) for x in X(c, deep)]); w.pole((at(0, c, -.5) + r_ * X(c, 0.)[:, None] - UP * .11)[j], (at(0, c, deep + .55) + r_ * X(c, deep)[:, None] - UP * r.uniform(.05, .16, n)[:, None])[j], .06, tint, .05, 6, kind="bamboo")
            for y in np.linspace(.3, deep - .3, 5):
                x = -H - deep * .6 + r.uniform(0, 1.5)
                while x < H + deep * .6:
                    L = r.uniform(3.2, 5.2)
                    if r.random() < cover * .92 and not free(s, x + L / 2, c): w.beam(at(x, c + .02 + r.uniform(0, .03), y), at(min(x + L, H + deep * .8), c + .02 + r.uniform(0, .05), y + r.normal(0, .03)), .4, .055, np.array(C_(plank)) * r.uniform(.6, 1.25), kind="wood")
                    x += L - .15
            if i < len(lv) - 1:
                for _ in range(max(int(2 * H / 22), 1)):
                    x = r.uniform(-H * .85, H * .85); e = r.choice((-1, 1)); (gp_ladder(w, at(x, c + .05, deep * .72), at(x + e * 1.5, lv[i + 1] + 1., deep * .72), o) if not free(s, x, c) else None)
                for j in range(0, n - 2, 3): e = (i + j) % 2; free(s, X(c, deep)[j + 1], lv[i + 1]) or w.pole(at(X(c, deep)[j + (2 if e else 0)], c - .3, deep + .16), at(X(lv[i + 1], deep)[j + (0 if e else 2)], lv[i + 1] + .3, deep + .16), .06, tint, .05, 6, kind="bamboo")
                for j in range(n - 1):
                    if r.random() < mats and not free(s, X(c, deep)[j], c): g = .97 if r.random() < .75 else r.uniform(.5, .8); a, b = at(X(c, deep)[j] + .1, c + lift * g, deep + .2), at(X(c, deep)[j + 1] - .1, c + lift * g, deep + .2); gp_mat(w, a, b, lift * r.uniform(.45, .85), o, "#b79a5c" if r.random() < .8 else "#8c6f3e")
            k_ = max(int(2 * H / 2.6), 1); x = (np.arange(k_) + .5) / k_ * 2 * H - H; x = x[(r.random(k_) < cover) & ~np.array([free(s, v, c) for v in x], bool)]; spots.append(o * (H + deep * .5) + r_ * (x + r.uniform(-1, 1, len(x)))[:, None] + UP * (c + .1))
    w.r = keep_r; return np.concatenate(spots)
def gp_line(log):
    """How far out the eaves reach at any height, as a straight rule fitted to the roofs."""
    z, W = np.array([f["ze"] for f in log]), np.array([f["eave"] for f in log]); a, b = np.polyfit(z, W, 1); return lambda h: a * np.asarray(h, float) + b
# The way of the ramp round the tower: rows of (x, y, z, outward x, outward y) about .4 m apart. Every full turn climbs two storeys, so that on the front and the back it runs before walls and leaves the eaves in view.
def gp_way(log, upto, wide, clear, bend_r=5., foot=-.8, widen=1.7, landing=8.):
    E_ = gp_line(log); zs = np.array([f["z"] for f in log]); T = np.arange(foot, upto * 2 + landing / 58, .4 / 60); Z = np.where(T < 0, (zs[0] + .8) * (1 - T / foot), np.interp(np.minimum(T / 2, upto), np.arange(len(zs)), zs - .35)); Z = Z + .8 * np.clip(1 - T / 2, 0, 1) * (T >= 0) + .35 * ss(upto * 2 - 1.5, upto * 2, T); out = []
    for t, z in zip(T, Z):
        D = float(E_(z)) + clear + wide / 2 + widen * float(ss(upto * 2 - 1.6, upto * 2 - .8, t)); s = math.floor(t); q = t - s; l, a = 2 * (D - bend_r), math.pi / 2 * bend_r; p = q * (l + a); m = D - bend_r
        P, N = ((p - m, -D), (0., -1.)) if p < l else ((m + bend_r * math.sin((p - l) / bend_r), -m - bend_r * math.cos((p - l) / bend_r)), (math.sin((p - l) / bend_r), -math.cos((p - l) / bend_r))); a_ = s * math.pi / 2; out.append((*gp_turn((*P, z), a_), *gp_turn((*N, 0), a_)[:2]))
    return np.array(out)
def rampway(name, log, upto=None, wide=4.2, clear=2.1, seed=0, lit=1., bents=(-.9, -.32, .32, .9), root=None, widen=1.7, landing=8.):
    """A broad timber ramp that winds round the tower outside its eaves, on leaning log trestles, with cleats against slipping, rails and a lantern every few metres.
    upto is the storey (counted from 0) whose floor it reaches. Returns the object and its way: rows of (x, y, z, outward x, outward y)."""
    upto = upto or next((i for i, f in enumerate(log) if f["built"] < 1), len(log) - 1); W = gp_way(log, upto, wide, clear, widen=widen, landing=landing); k = Works(seed); r = k.r; P, N = W[:, :3], np.column_stack([W[:, 3:], 0 * W[:, 0]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at = lambda x, out=0., up=0.: (np.column_stack([np.interp(x, L, P[:, i]) for i in range(3)]) + np.column_stack([np.interp(x, L, N[:, i]) for i in range(3)]) * np.asarray(out)[..., None] + UP * np.asarray(up)[..., None]); h = wide / 2; E_ = gp_line(log)
    x = np.arange(.2, L[-1], .32); k.beam(at(x, -h - r.uniform(0, .25, len(x)), r.uniform(-.02, .02, len(x))), at(x, h + r.uniform(0, .3, len(x)), r.uniform(-.02, .02, len(x))), .305, .075, np.array(C_("#9a7550")) * r.uniform(.55, 1.2, (len(x), 1)), kind="wood"); c = np.arange(.6, L[-1], 1.25); k.beam(at(c, -h * .8, .07), at(c, h * .8, .07), .09, .06, "#7a5636", kind="wood")
    g = np.arange(0, L[-1] - 1.7, 3.4); [k.pole(at(g - .25, y, -.24), at(np.minimum(g + 3.65, L[-1]), y, -.24), .17, GPCEDAR, .14, 9, kind="bark") for y in (-h * .82, -h * .28, h * .28, h * .82)]; k.pole(at(g, -h - .7, -.52), at(g, h + .7, -.52), .15, GPCEDAR, .13, 8, kind="bark"); gp_lash(k, np.concatenate([at(g, y, -.4) for y in (-h * .82, h * .82)]), .21); [k.pole(at(g, y, .14), at(np.minimum(g + 3.5, L[-1]), y, .14), .1, GPCEDAR, .085, 8, kind="bark") for y in (-h + .05, h - .05)]
    p = np.arange(.4, L[-1], 2.27); B = np.concatenate([at(p, y, -.6) for y in (-h - .12, h + .12)]); k.pole(B, B + UP * 1.95 + r.normal(0, .03, B.shape), .062, GPBAMB, .052, 7, kind="bamboo")
    for up in (.62, 1.18): q = np.arange(0, L[-1] - 3, 4.3); [k.pole(at(q - .4, y, up), at(np.minimum(q + 4.8, L[-1]), y, up + r.uniform(-.05, .05, len(q))), .048, GPBAMB, .038, 6, kind="bamboo") for y in (-h - .04, h + .04)]; gp_lash(k, np.concatenate([at(p, y, up) for y in (-h - .08, h + .08)]), .085)
    # the leaning trestles: two masts per bent, tied and braced, a bearer wherever the ramp passes
    top = log[upto]["z"] - 3.; T = [np.arctan2(gp_turn((b * 30, -31, 0), s * math.pi / 2)[1], gp_turn((b * 30, -31, 0), s * math.pi / 2)[0]) for s in range(4) for b in bents]
    for s in range(4):
        o, r_ = OUT4[s], RUN4[s]; run = P @ r_; out = P @ o; mine = out > np.abs(run) + .5
        for b in bents:
            hit = np.flatnonzero(mine[:-1] & ((run[:-1] - b * out[:-1]) * (run[1:] - b * out[1:]) <= 0)); zz = P[hit, 2]; zt = max(top, zz.max() + 1.6 if len(zz) else 0); lv = np.r_[-1.2, np.arange(8.5, zt - 4, 9.5), zt]; spot_ = lambda z, y: o * (float(E_(z)) + clear + y) + r_ * (b * (float(E_(z)) + clear + h)) + UP * z
            for y in (-.35, wide + .35): gp_mast(k, np.array([spot_(z, y) for z in lv]) + r.normal(0, .07, (len(lv), 3)) * (1, 1, 0), .23, GPCEDAR, .15)
            for z in zz: a, c_ = spot_(z - .8, -1.1), spot_(z - .8, wide + 1.1); k.pole(a + r_ * .24, c_ + r_ * .24, .17, GPCEDAR, .15, 9, kind="bark"); gp_lash(k, [spot_(z - .8, y) + r_ * .12 for y in (-.35, wide + .35)], .3, s * math.pi / 2 + 1.57); K_ = [(spot_(z - 3.6, y), spot_(z - .7, y) + r_ * e * 3.1 + UP * 0) for y in (-.35, wide + .35) for e in (-1, 1)]; k.pole([u for u, _ in K_], [v for _, v in K_], .1, GPCEDAR, .09, 7, kind="bark"); gp_lash(k, [u for u, _ in K_[::2]], .26)
            for i, z in enumerate(np.arange(4., zt - 2, 6.4)):
                if len(zz) and np.abs(zz - z).min() < 2.2: continue
                a, c_ = spot_(z, -.8), spot_(z, wide + .8); k.pole(a - r_ * .2, c_ - r_ * .2, .11, GPCEDAR, .09, 7, kind="bark"); gp_lash(k, [spot_(z, y) for y in (-.35, wide + .35)], .27, s * math.pi / 2 + 1.57)
                if not len(zz) or np.abs(zz - z - 3.2).min() > 3.6: e = 1 if i % 2 else -1; k.pole(spot_(z + .3, -.35 if e > 0 else wide + .35) - r_ * .12, spot_(z + 6., wide + .35 if e > 0 else -.35) - r_ * .12, .085, GPCEDAR, .07, 7, kind="bark")
    ob = k.done(name); root and gp_under(root, ob)
    if lit:
        l = np.arange(3., L[-1] - 1, 7.4); q = Works(seed + 1); A = at(l, h + .16, -.6); tip = at(l, h - .5, 3.25); q.pole(A, A + UP * 4.2, .07, GPCEDAR, .055, 7, kind="bark"); q.pole(at(l, h + .16, 3.4), at(l, h - .75, 3.5), .045, GPBAMB, m=6, kind="bamboo"); q.pole(at(l, h + .16, 2.7), at(l, h - .25, 3.42), .03, GPBAMB, m=5, kind="bamboo"); q.pole(tip + UP * .2, tip, .012, "#2a2320", m=4, kind="rope"); gp_lash(q, at(l, h + .14, 3.4), .09); gp_under(root or ob, q.done(name + " lamp posts")); gp_lamps(name + " lamps", tip, "amber", 1.55, 130. * lit, root or ob, seed)
    return ob, W


# ================================================================ tools, timber, clay and paint: what each crew has lying about. All stand on z = 0 round the origin, front to -y
def gp_prop(f): KIT["gp_" + f.__name__[3:]] = f; return f
def gp_heap(k, at, R, h, tint, kind="plaster", seed=0, sy=1.):
    """A loose mound."""
    a, u = np.linspace(0, math.tau, 25), np.linspace(1, 0, 8); X, Y = u[:, None] * np.cos(a), u[:, None] * np.sin(a); n = fbm2(X * 2.2 + seed, Y * 2.2, 3, seed); k.sheet(np.stack([X * R * (1 + n * .5), Y * R * sy * (1 + n * .5), h * (1 - u[:, None]) ** .8 * (1 + n * .8) * (u[:, None] < .99) - .01], -1) + np.asarray(at, float), tint, 0., True, kind)
def gp_curls(k, at, n, R, tint=GPSHAVE, big=1., seed=0):
    """Plane shavings: thin ribbons rolled into loose curls."""
    r = np.random.default_rng(seed + n); m = 15; t = np.linspace(0, 1, m); C = np.column_stack([strew(r, n, R), r.uniform(.02, .16, n) * (1 + .6 * R)]); C[:, 2] *= np.exp(-(np.linalg.norm(C[:, :2], axis=1) / R) ** 2) * 1.6 + .25; q = r.uniform(.022, .05, n) * big; turns = r.uniform(1.2, 3.2, n); a = t[None] * turns[:, None] * math.tau; rr = q[:, None] * (.55 + .6 * t[None]); w = r.uniform(.03, .065, n) * big; L = r.uniform(.0, .12, n) * big
    P = np.stack([np.stack([(t[None] - .5) * L[:, None] + s * w[:, None] / 2, rr * np.cos(a), rr * np.sin(a) + q[:, None] * .5], -1) for s in (-1, 1)], 2); y, p = r.uniform(0, math.tau, n), r.normal(0, .5, n); x, z = P[..., 0] * np.cos(p)[:, None, None] + P[..., 2] * np.sin(p)[:, None, None], P[..., 2] * np.cos(p)[:, None, None] - P[..., 0] * np.sin(p)[:, None, None]; Q = np.stack([x * np.cos(y)[:, None, None] - P[..., 1] * np.sin(y)[:, None, None], x * np.sin(y)[:, None, None] + P[..., 1] * np.cos(y)[:, None, None], np.maximum(z, -C[:, 2][:, None, None])], -1) + C[:, None, None]
    k._add((Q + np.asarray(at, float)).reshape(n, m * 2, 3), grid(m, 2), np.array(C_(tint)) * r.uniform(.7, 1.15, (n, 1)), 0., True, None, (9., 9., 9.), "wood")
def gp_chips(k, at, n, R, tint=GPSHAVE, size=.07, seed=0): r = np.random.default_rng(seed + 3); p = strew(r, n, R); k.box(np.column_stack([p, 0 * p[:, 0] + .008]) + np.asarray(at, float), np.column_stack([r.uniform(.5, 1.5, n) * size, r.uniform(.3, .8, n) * size, r.uniform(.06, .2, n) * size]), np.array(C_(tint)) * r.uniform(.6, 1.15, (n, 1)), r.uniform(0, 6.3, n), kind="wood")
def gp_blade(k, L=.62, w=.2, teeth=24, handle=.42, at=(0, 0, 0), yaw=0., pitch=0.):
    """A pull saw: the blade widens away from the hand, teeth down, handle toward -x."""
    f = Works(1); x = np.linspace(0, L, teeth * 2 + 1); v = x / L; gp_rib(f, x, w * (.3 + .2 * v), -w * (.3 + .2 * v) - .02 * (np.arange(len(x)) % 2), .005, "#8f9296", kind="metal"); f.pole((.03, 0, 0), (-handle, 0, .015), .019, "#b98d5c", .024, 8, kind="wood"); f.pole([(-.02 - .05 * i, 0, 0) for i in range(4)], [(-.045 - .05 * i, 0, .001) for i in range(4)], .025, ROPE, m=8, kind="rope"); k.put(f, at, yaw, 1., pitch)
@gp_prop
def gp_horse(k, r, L=1.3, h=.72):
    k.beam((-L / 2, 0, h), (L / 2, 0, h), .13, .15, GPRAW, kind="fresh"); [k.beam((x, y * .05, h), (x * 1.12, y * .34, 0), .075, .085, "#b08a5a", kind="wood") for x in (-L * .36, L * .36) for y in (-1, 1)]; [k.beam((x * 1.05, -.2, h * .42), (x * 1.05, .2, h * .42), .05, .07, "#b08a5a", kind="wood") for x in (-L * .36, L * .36)]; k.beam((-L * .38, 0, h * .42), (L * .38, 0, h * .42), .05, .07, "#b08a5a", kind="wood")
@gp_prop
def gp_halfcut(k, r):
    """A beam on two horses, sawn half through; the saw waits in the kerf, dust lies under it, ink lines mark the next cuts."""
    [add(k, "gp_horse", (x, 0, 0), math.pi / 2, 1.05) for x in (-1.7, 1.5)]; z, L, w, h = .98, 2.9, .36, .42; c = .62; own_ = .4; k.beam([(-L, 0, z), (c + .012, 0, z)], [(c - .012, 0, z), (L, 0, z)], w, h, GPRAW, kind="fresh", own=own_); k.beam((c - .02, 0, z - h * .28), (c + .02, 0, z - h * .28), w * .995, h * .42, GPRAW, kind="fresh", own=own_); f = Works(1); gp_blade(f, .95, .3, 34, .62); k.put(f, (c + .001, -.38, z + .1), math.pi / 2 + .0, 1., -.36)
    X = np.array((-2.4, -1.3, -.5, 1.5, 2.3)); k.box(np.concatenate([np.column_stack([X, 0 * X, 0 * X + z + h / 2 + .001]), np.column_stack([X, 0 * X - w / 2 - .001, 0 * X + z])]), np.concatenate([np.tile((.008, w, .002), (5, 1)), np.tile((.008, .002, h), (5, 1))]), "#15100d", kind="lacquer"); k.box([(0, -w / 2 - .001, z + .06), (0, 0, z + h / 2 + .001)], [(2 * L, .002, .006), (2 * L, .006, .002)], "#15100d", kind="lacquer"); [k.box((x, .02, z + h / 2 + .001), (.14, .1, .002), "#15100d", .7, kind="lacquer") for x in (-1.9, 1.9)]
    gp_heap(k, (c, .05, 0), .42, .13, "#dcb67c"); gp_chips(k, (c, 0, 0), 60, .8, "#dcb67c", .03, 2); gp_square(k, (-.9, .02, z + h / 2 + .004), .5); k.turned([(0, 0), (.05, 0), (.055, .1), (0, .1)], (1.9, .02, z + h / 2), "#7a1d14", 12, kind="lacquer")
def gp_square(k, at, s=.5, yaw=.3): f = Works(1); f.box([(s / 2, 0, .002), (0, s * .27, .002)], [(s, .025, .004), (.025, s * .55, .004)], "#9a9c98", kind="metal"); k.put(f, at, yaw)
@gp_prop
def gp_adze(k, r): P = bend_([(0, 0, .05), (.1, 0, .32), (.09, 0, .62), (-.05, 0, .86)], 10); k.tube(P, .019, "#a87c4c", 8, kind="wood"); k.box((.02, 0, .87), (.16, .07, .06), "#6b4a2e", kind="wood"); gp_rib(k, [0, .1, .2, .28], np.array((.02, .02, .008, .0)), np.array((-.02, -.02, -.016, -.006)), .1, IRON, (-.09, 0, .86), math.pi, kind="metal")
@gp_prop
def gp_hewn(k, r):
    """A log on low chocks, bark still on one end, the rest squared with the adze in shallow scoops."""
    n, m = 60, 33; L = 5.2; x = np.linspace(-L / 2, L / 2, n); a = np.linspace(0, math.tau, m); c, s = np.cos(a), np.sin(a); sq = .235 / np.maximum(np.abs(c), np.abs(s)); q = ss(-.1, .35, x)[:, None]; circ = .3 * (1 + .05 * np.asarray(fbm2(c[None] * 3 + x[:, None] * .3, s[None] * 3, 3, 4))); d1, d2, i = cells2(x[:, None] / .16 + 0 * a[None], (a[None] * .3 / .11), 5, .8); R = circ * (1 - q) + np.minimum(sq, .315) * (1 - .055 * np.clip(d1, 0, .8)) * q; P = np.stack([np.repeat(x[:, None], m, 1), R * c, R * s + .42], -1); j = np.searchsorted(x, .12); k.sheet(P[:j + 1], "#5a4030", 0., True, "bark"); k.sheet(P[j:], GPRAW, 0., False, "fresh")
    for e, P_ in ((-1, P[0]), (1, P[-1])): k.sheet(np.stack([P_, P_ * (1, .02, .02) + (0, 0, .42 * .98)]), "#d9b078", 0., False, "wood")
    k.box([(x_, 0, .09) for x_ in (-1.7, 1.7)], (.24, .8, .18), OLD, kind="wood"); k.beam([(x_ + q_ * .0, y, .2) for x_ in (-1.7, 1.7) for y in (-.3, .3) for q_ in (0,)], [(x_, y * .72, .3) for x_ in (-1.7, 1.7) for y in (-.3, .3)], .16, .1, OLD, kind="wood"); gp_chips(k, (1.1, -.1, 0), 170, 1.3, "#dcb882", .12, 3); gp_chips(k, (-.2, .1, 0), 40, .7, "#5a4030", .14, 8); add(k, "gp_adze", (.9, -.52, .02), 1.9, 1.1, 0, -.35)
@gp_prop
def gp_planing(k, r):
    """A board on a sloping bench, the plane halfway down it, a long curl rolling out of its throat."""
    [add(k, "gp_horse", (x, 0, 0), math.pi / 2, h) for x, h in ((-1.3, 1.1), (1.3, .8))]; sl = -.085; z = lambda x: .8 + sl * x; k.beam((-2., 0, z(-2.)), (2., 0, z(2.)), .3, .13, "#a57f52", kind="wood"); k.beam((-1.8, 0, z(-1.8) + .1), (1.8, 0, z(1.8) + .1), .2, .07, "#e2c190", kind="fresh"); f = Works(1); f.box((0, 0, .035), (.3, .09, .07), "#8a5c36", kind="wood"); f.box((.02, 0, .085), (.012, .07, .09), "#8f9296", .0, kind="metal"); f.box((.035, 0, .075), (.012, .066, .06), "#8f9296", kind="metal"); k.put(f, (-.2, 0, z(-.2) + .137), 0., 1., .085)
    t = np.linspace(0, 1, 60); a = t * 19; R = .11 * (1 - t) + .035; c = np.array((-.1, 0, z(-.1) + .3)); P = np.column_stack([c[0] + R * np.cos(a - 1.7) + .28 * t, .1 * t ** 2 + 0 * t, c[2] + R * np.sin(a - 1.7) + .03]); k.sheet(np.stack([P - (0, .03, 0), P + (0, .03, 0)], 1), GPSHAVE, 0., True, "wood"); gp_curls(k, (.2, -.45, 0), 90, .62, seed=3); gp_curls(k, (-.7, .4, 0), 40, .45, seed=5)
@gp_prop
def gp_curlheap(k, r): gp_curls(k, (0, 0, 0), 120, .6, seed=1); gp_chips(k, (0, 0, 0), 40, .9, seed=1)
@gp_prop
def gp_toolchest(k, r):
    """The carpenter's box with its lid leaning behind it: saws, chisels, mallets, the ink-line pot."""
    w, d, h = .95, .46, .3; k.box([(0, 0, .02), (0, -d / 2, h / 2), (0, d / 2, h / 2), (-w / 2, 0, h / 2), (w / 2, 0, h / 2)], [(w, d, .03), (w, .025, h), (w, .025, h), (.025, d, h), (.025, d, h)], "#9a6f45", kind="planks"); k.beam((-w / 2, 0, h + .05), (w / 2, 0, h + .05), .035, .05, "#7a5232", kind="wood"); k.put(gp_lid(), (0, d / 2 + .1, 0), 0., 1., 0., -.25); [gp_blade(k, .45 + .06 * i, .13, 20, .36, (-.18 + .05 * i, -.12 + .08 * i, h * .8 + .03 * i), .12 * i, -.12) for i in range(3)]
    n = 7; x = np.linspace(-.36, .36, n); k.pole(np.column_stack([x, 0 * x - .32, 0 * x + .02]), np.column_stack([x + .01, 0 * x - .52, 0 * x + .02]), .013, "#b98d5c", .016, 7, kind="wood"); k.box(np.column_stack([x, 0 * x - .26, 0 * x + .012]), np.column_stack([np.linspace(.012, .042, n), 0 * x + .13, 0 * x + .006]), "#90949a", kind="metal"); k.box((0, -.42, .004), (.95, .42, .006), "#2b3f66", kind="cloth"); add(k, "gp_mallet", (.62, -.2, .0), .6); add(k, "gp_inkpot", (-.72, -.3, 0), .4)
def gp_lid(): f = Works(2); f.box((0, 0, .24), (.97, .022, .48), "#9a6f45", kind="planks"); f.box([(x, -.02, .24) for x in (-.34, .34)], (.06, .02, .46), "#7a5232", kind="wood"); return f
@gp_prop
def gp_mallet(k, r): k.pole((0, 0, .05), (.34, 0, .02), .014, "#b98d5c", .017, 7, kind="wood"); k.pole((0, -.075, .055), (0, .075, .055), .046, "#7a4d2c", m=12, kind="wood")
@gp_prop
def gp_inkpot(k, r):
    """The ink-line: a hollowed ladle for soaked silk, a reel, and the line running out to its pin."""
    k.blob((0, 0, .05), (.17, .1, .09), "#6b2f1c", kind="lacquer"); k.blob((0, 0, .085), (.11, .065, .03), "#0f0c0b", kind="glaze"); [k.box((.15, y, .055), (.17, .014, .07), "#6b2f1c", kind="lacquer") for y in (-.042, .042)]; k.pole((.16, -.035, .07), (.16, .035, .07), .045, "#1a1412", m=14, kind="lacquer"); k.pole((.16, -.06, .07), (.16, .06, .07), .008, "#a8803a", m=6, kind="metal"); k.path([(-.08, 0, .08), (-.5, -.04, .012), (-.95, -.05, .01)], .003, "#1a1412", 4, kind="rope"); k.pole((-.95, -.05, 0), (-.95, -.05, .05), .006, IRON, m=5, kind="metal")
@gp_prop
def gp_plumb(k, r):
    """Three poles and a brass bob over a mark on the floor."""
    a = np.arange(3) / 3 * math.tau + .5; k.pole(np.column_stack([.75 * np.cos(a), .75 * np.sin(a), 0 * a]), np.column_stack([-.05 * np.cos(a), -.05 * np.sin(a), 0 * a + 2.05]), .03, GPBAMB, .022, 7, kind="bamboo"); gp_lash(k, (0, 0, 1.94), .07); k.pole((0, 0, 1.9), (0, 0, .3), .004, "#e8e0cc", m=4, kind="rope"); k.turned([(0, .1), (.035, .2), (.04, .26), (.015, .3), (.012, .33), (0, .33)], (0, 0, 0), "#c9973a", 14, kind="gilt"); k.box((0, 0, .02), (.3, .3, .04), "#d6b27c", kind="wood"); k.box([(0, 0, .042)] * 2, [(.26, .006, .002), (.006, .26, .002)], "#15100d", kind="lacquer")
@gp_prop
def gp_parts(k, r):
    """Bracket parts ready to go up: bearing blocks in a pyramid, arms laid crosswise, each with its painted number."""
    w = Works(1); gp_masu(w, (0, 0, 0), .46, .34, GPRAW, kind="fresh"); [k.put(w, [((i - (3 - j) / 2) * .5 - 1., (e - (1 - j // 2) / 2) * .5, j * .345) for i in range(4 - j) for e in range(2 - j // 2)], r.normal(0, .06)) for j in range(4)]
    for j in range(5):
        for i in range(4): q = (i - 1.5) * .36; a = Works(j * 7 + i); gp_arm(a, .92, .92, .32, .24, GPRAW, ends="#e3c793", kind="fresh"); k.put(a, (1.1 + (q if j % 2 else 0), 0 if j % 2 else q, .05 + j * .33), (math.pi / 2 if j % 2 else 0.) + r.normal(0, .03))
    k.beam([(.4, -.6, .025), (1.8, -.6, .025), (.4, .6, .025)], [(.4, .6, .025), (1.8, .6, .025), (1.8, .6, .025)], .08, .05, OLD, kind="wood")
@gp_prop
def gp_scarf(k, r):
    """Two beams meeting in a hooked scarf, drawn a hand apart, with the wedges and a mallet beside."""
    [add(k, "gp_horse", (x, 0, 0), math.pi / 2, .92) for x in (-1.35, 1.35)]; z, w, h = .85, .3, .36
    for s, g in ((-1, 0.), (1, .13)): c = lambda x: x * s + g * (s > 0); lo = -s; k.beam((c(.42), 0, z), (c(2.2), 0, z), w, h, GPRAW, kind="fresh", own=.3); k.beam((c(-.36), 0, z + lo * h * .25), (c(.42), 0, z + lo * h * .25), w, h * .5, GPRAW, kind="fresh", own=.3); k.beam((c(-.36), 0, z + lo * h * .05), (c(-.26), 0, z + lo * h * .05), w, h * .22, GPRAW, kind="fresh", own=.3); k.beam((c(-.44), 0, z + lo * h * .3), (c(-.36), 0, z + lo * h * .3), w * .32, h * .26, GPRAW, kind="fresh", own=.3)
    k.box([(-.1, -.28, z - .13), (0, -.33, z - .13)], (.05, .34, .05), "#6b3f22", .2, kind="wood"); k.beam((-.3, -.3, z - .18), (.4, -.3, z - .18), .3, .04, "#a57f52", kind="wood"); add(k, "gp_mallet", (.2, -.3, z - .16), .4)
def gp_stock(k, at, L, n, m, w, h, tint=GPRAW, yaw=0., seed=0, gap=.06, mark=True):
    """Squared timber stacked in layers with spacers, ends numbered in red."""
    f = Works(seed); r = f.r; f.beam([(x, -n * (w + gap) / 2 - .1, .08) for x in np.linspace(-L * .38, L * .38, 3)], [(x, n * (w + gap) / 2 + .1, .08) for x in np.linspace(-L * .38, L * .38, 3)], .16, .16, OLD, kind="wood")
    for j in range(m):
        q = n if j < m - 1 else max(int(n * r.uniform(.3, .9)), 1); y = (np.arange(q) - (n - 1) / 2) * (w + gap) + r.normal(0, .012, q); e = r.uniform(-.25, .25, q); z = .16 + h / 2 + j * (h + .04); f.beam(np.column_stack([-L / 2 + e, y, 0 * y + z]), np.column_stack([L / 2 + e, y, 0 * y + z]), w, h, np.array(C_(tint)) * r.uniform(.75, 1.15, (q, 1)), kind="fresh"); f.beam([(x, -n * (w + gap) / 2, z + h / 2 + .02) for x in np.linspace(-L * .38, L * .38, 3)], [(x, n * (w + gap) / 2, z + h / 2 + .02) for x in np.linspace(-L * .38, L * .38, 3)], .05, .04, "#9a7448", kind="wood") if j < m - 1 else None; mark and f.box(np.column_stack([-L / 2 + e - .002, y, 0 * y + z]), (.004, w * .4, h * .12), "#a3221a", kind="lacquer")
    k.put(f, at, yaw)
@gp_prop
def gp_pans(k, r):
    """Pan tiles packed on edge with straw between them."""
    n = 14; u = np.linspace(-1, 1, 5); P = np.stack([np.stack([0 * u + x, u * .15, .035 * u * u + z], -1) for x, z in ((-.17, 0), (.17, 0), (.17, .022), (-.17, .022))]); 
    for j, y in enumerate((-.2, .2)):
        for i in range(n + int(r.integers(-3, 3))): f = P[:, :, [2, 1, 0]] * (1, 1, 1); q = f + (i * .046 - .33, y, .175) + r.normal(0, .004, 3); k.sheet(np.concatenate([q, q[:1]]), np.array(C_("#3f4a55")) * r.uniform(.6, 1.35), 0., False, "tile")
    k.box([(-.36, 0, .13), (.4, 0, .13)], [(.03, .72, .26)] * 2, "#8a6a45", kind="wood"); gp_curls(k, (0, 0, .33), 16, .3, "#c2a86a", .8, 2)
@gp_prop
def gp_covers(k, r):
    """Round cover tiles stacked in a pyramid."""
    a = np.linspace(0, math.pi, 8)
    for j in range(4):
        for i in range(5 - j): R = .085; c = np.array(((i - (4 - j) / 2) * .175 + r.normal(0, .004), 0, j * .098)); P = np.stack([np.column_stack([q * np.cos(a), 0 * a + y, q * np.sin(a)]) for y, q in ((-.2, R * .8), (-.2, R), (.2, R * .92), (.2, R * .72))]) + c; k.sheet(P, np.array(C_("#3f4a55")) * r.uniform(.6, 1.35), 0., True, "tile")
@gp_prop
def gp_discs(k, r):
    """End tiles with their three commas, set out in a row against a rail."""
    k.beam((-.8, .1, .1), (.8, .1, .1), .06, .08, OLD, kind="wood"); n = 6; k.stamp(*GPDISC, np.column_stack([np.linspace(-.7, .7, n), np.full(n, -.02), np.full(n, .13)]), .13, np.array(C_("#46525e")) * r.uniform(.7, 1.3, (n, 1)), -math.pi / 2, -.25, kind="tile", soft=False)
@gp_prop
def gp_claytub(k, r): tub(k, (0, 0, 0), .34, .4, .4, "#a07a50", fill=(.78, "#7a5a3c")); gp_heap(k, (.02, .03, .3), .3, .16, "#7d5c3e", "plaster", 4); k.box((.12, -.1, .44), (.26, .11, .006), "#8d9094", .5, kind="metal"); k.path([(.06, -.07, .45), (.1, -.09, .5), (0., -.14, .52)], .013, "#a87c4c", 6, kind="wood"); k.pole((-.12, .1, .3), (-.3, .3, 1.25), .02, GPBAMB, m=7, kind="bamboo")
@gp_prop
def gp_carry(k, r):
    """The frame a tiler wears on his back, loaded and leaning on its prop."""
    f = Works(2); f.beam([(-.24, 0, 0), (.24, 0, 0)], [(-.17, 0, 1.5), (.17, 0, 1.5)], .05, .06, "#8a6240", kind="wood"); f.beam([(-.23, 0, z) for z in (.3, .75, 1.25)], [(.23, 0, z) for z in (.3, .75, 1.25)], .04, .05, "#8a6240", kind="wood"); f.beam([(-.22, 0, .32), (.22, 0, .32)], [(-.22, -.42, .36), (.22, -.42, .36)], .04, .05, "#8a6240", kind="wood"); add(f, "gp_pans", (0, -.22, .38), 0., .62); add(f, "gp_pans", (0, -.22, .6), 0., .62, 1); f.path([(-.2, .03, 1.3), (-.24, .2, 1.), (-.2, .05, .55)], .014, ROPE, 5); f.path([(.2, .03, 1.3), (.24, .2, 1.), (.2, .05, .55)], .014, ROPE, 5); k.put(f, (0, 0, 0), 0., 1., 0., -.2); k.pole((0, .72, 0), (0, .24, 1.12), .024, GPBAMB, m=7, kind="bamboo")
def gp_ink(k, lines, at, w=.006, tint="#15100d", yaw=0., stand_=False, s=1.):
    """Drawn lines: each a row of (x, y) on a sheet lying at at, or standing and facing -y."""
    A, B = [], []
    for q in lines: q = np.asarray(q, float) * s; p = np.column_stack([q[:, 0], 0 * q[:, 0], q[:, 1]]) if stand_ else np.column_stack([q, 0 * q[:, 0]]); A.append(p[:-1]); B.append(p[1:])
    A, B = np.concatenate(A), np.concatenate(B); d = (B - A) / (np.linalg.norm(B - A, axis=1)[:, None] + 1e-9); A, B = A - d * w * .3, B + d * w * .3; n = np.cross(d, (0, 1., 0)) if stand_ else np.cross(d, UP); V = np.stack([A - n * w / 2, B - n * w / 2, B + n * w / 2, A + n * w / 2], 1); k._add(gp_turn(V, yaw) + np.asarray(at, float), np.array([(0, 1, 2, 3)]), tint, 0., False, None, (9., 9., 9.), "lacquer")
def gp_dragonlines():
    """The carver's drawing: the same head, in profile."""
    b = lambda *p, n=14: bend_([(x, z, 0) for x, z in p], n)[:, :2]; t = np.linspace(0, 1, 26); curl = lambda x, z, dx, dz, L: np.column_stack([x + dx * L * t + L * .24 * np.sin(t * 7) * t, z + dz * L * t + L * .24 * np.cos(t * 7) * t])
    return [b((-.3, .3), (.05, .42), (.3, .42), (.5, .32), (.75, .22), (.95, .28), (1.05, .15), (.98, 0.)), b((.98, 0), (.7, -.05), (.4, -.03), (.15, -.1)), b((.15, -.1), (.4, -.2), (.7, -.2), (.85, -.2), (.8, -.32), (.4, -.4), (.05, -.38), (-.3, -.3)), b((.3, .3), (.42, .36), (.52, .28), (.4, .22), (.3, .3)), b((.02, .4), (-.22, .62), (-.52, .68), (-.8, .84)), b((-.3, .64), (-.38, .8), (-.52, .9)), b((.95, .12), (1.15, .2), (1.2, 0), (1.05, -.15)), *[curl(-.05, z, -.7, dz, .6) for z, dz in ((.3, .3), (.1, .05), (-.1, -.2), (-.3, -.5))], np.column_stack([.4 + .03 * np.cos(t * 6.3), .3 + .03 * np.sin(t * 6.3)])]
@gp_prop
def gp_sketch(k, r):
    """A drawing pinned to a board on an easel."""
    f = Works(1); f.box((0, 0, .75), (1.5, .03, 1.1), "#8f6a44", kind="planks"); f.box((0, -.018, .77), (1.36, .004, .96), "#e9dfc4", kind="paper"); gp_ink(f, gp_dragonlines(), (-.08, -.022, .74), .011, stand_=True, s=.52); gp_ink(f, [[(-.62, y), (.62, y)] for y in (-.42, .42)] + [[(x, -.42), (x, .42)] for x in (-.62, .62)], (0, -.0215, .77), .004, "#a3221a", stand_=True); f.blob([(x, -.024, z) for x in (-.64, .64) for z in (.32, 1.22)], .022, "#a8803a", kind="metal"); k.put(f, (0, 0, .28), 0., 1., 0., -.2); [k.pole((x * .62, -.12, 0), (x * .4, .32, 1.75), .026, GPBAMB, m=7, kind="bamboo") for x in (-1, 1)]; k.pole((0, .85, 0), (0, .3, 1.6), .024, GPBAMB, m=7, kind="bamboo"); k.beam((-.75, -.1, .34), (.75, -.1, .34), .07, .05, "#8f6a44", kind="wood")
@gp_prop
def gp_chisels(k, r):
    """A cloth roll opened out, a dozen gouges in its pockets."""
    k.box((0, 0, .008), (.95, .5, .012), "#7a2b1a", kind="cloth"); k.box((0, .08, .018), (.95, .2, .012), "#8d3a24", kind="cloth"); n = 12; x = np.linspace(-.42, .42, n); k.pole(np.column_stack([x, 0 * x - .02, 0 * x + .03]), np.column_stack([x, 0 * x - .2, 0 * x + .032]), .012, "#c09a64", .016, 7, kind="wood"); k.box(np.column_stack([x, 0 * x + .1, 0 * x + .028]), np.column_stack([np.tile((.01, .02, .032), 4), 0 * x + .2, 0 * x + .006]), "#90949a", kind="metal"); add(k, "gp_mallet", (.65, -.1, 0), 1.2, .9)
@gp_prop
def gp_beast(k, r):
    """A ridge beast half out of its block: the head finished, the shoulders still in planes left by the gouge, the rest square with the outline inked on its side."""
    k.box((-.55, 0, .07), (2.3, 1.25, .14), OLD, kind="wood"); [k.pole((x, -.7, .05), (x, .7, .05), .05, GPCEDAR, m=8, kind="bark") for x in (-1.3, .2)]; h = Works(1); gp_dragon(h, "#d6ae78", "#d6ae78", "#d6ae78", "fresh", .024); k.put(h, (.3, 0, 1.12), 0., 1.25); c = Works(2); c.box((-1.12, 0, .78), (1.1, 1.06, 1.26), "#ffffff"); c.box((-.7, 0, .7), (.5, .94, 1.1), "#ffffff"); c.tube(bend_([(-.75, 0, .75), (-.35, 0, .82), (0, 0, 1.0), (.38, 0, 1.12)], 12), np.array((.56, .55, .54, .52, .5, .48, .45, .42, .4, .37, .34, .32)), "#ffffff", 14)
    for q in (-1, 1): c.tube(bend_([(-.45, q * .38, .75), (-.1, q * .5, .6), (.2, q * .46, .38), (.42, q * .4, .24)], 10), np.linspace(.26, .13, 10), "#ffffff", 10); c.blob([(.5, q * .4 + e, .2) for e in (-.11, 0, .11)], (.34, .11, .13), "#ffffff"); [c.tube(bend_([(-.3 - .16 * i, q * .3, 1.18 - .1 * i), (-.5 - .16 * i, q * .52, 1.3 - .12 * i), (-.72 - .12 * i, q * .55, 1.22 - .12 * i)], 8), np.linspace(.13, .05, 8), "#ffffff", 8) for i in range(3)]
    gp_melt(k, c, .062, "#cda36a", "fresh", 1, True, .4)
    for q in (-1, 1): gp_ink(k, [np.array(l) * (.62, .62) for l in gp_dragonlines()[:6]] + [np.column_stack([.5 * np.cos(t0 + np.linspace(0, 2.4, 9)) * (.4 + .2 * i), .5 * np.sin(t0 + np.linspace(0, 2.4, 9)) * (.4 + .2 * i)]) for i, t0 in enumerate((.3, .5, .8))], (-1.12, q * .546, .85), .012, "#1a1412", stand_=True)
    gp_chips(k, (.3, 0, 0), 220, 1.5, "#dcb882", .085, 6); gp_curls(k, (.6, -.7, 0), 40, .5, "#e2c18c", .8, 9); add(k, "gp_mallet", (-1.1, -.1, 1.41), .7, 1.1); k.box((-1.35, .2, 1.425), (.03, .26, .02), "#90949a", .5, kind="metal"); k.pole((-1.44, .08, 1.425), (-1.36, .19, 1.425), .014, "#c09a64", m=7, kind="wood")
GPPIG = ("#1f4f9a", "#2f7d5a", "#c23a1e", "#e0a52e", "#efe6d2", "#6a2f7a", "#17324a", "#d8703a", "#7a1a14")
@gp_prop
def gp_pots(k, r):
    """A tray of ground colours in bowls, brushes across a rest, drips where they stood."""
    k.box((0, 0, .02), (1.1, .62, .035), "#5e4028", kind="planks"); x, y = np.meshgrid(np.linspace(-.42, .42, 5), (-.16, .1)); C = np.column_stack([x.ravel(), y.ravel()])
    for i, (a, b) in enumerate(C[:9]): R = r.uniform(.065, .088); k.turned([(0, 0), (R * .6, 0), (R, .075), (R * .92, .078), (R * .75, .03), (0, .03)], (a, b, .04), "#d8d2c2", 14, kind="glaze"); k.turned([(0, .062), (R * .88, .062)], (a, b, .04), GPPIG[i], 12, kind="glaze"); k.blob((a + R, b - .03, .045), (.03, .05, .01), GPPIG[i], kind="glaze")
    k.box((0, .27, .06), (.9, .03, .04), "#8a6240", kind="wood"); n = 7; X = np.linspace(-.38, .38, n); k.pole(np.column_stack([X, 0 * X + .1, 0 * X + .1]), np.column_stack([X + .02, 0 * X + .42, 0 * X + .075]), .008, "#c9a466", m=6, kind="bamboo"); k.pole(np.column_stack([X - .003, 0 * X + .05, 0 * X + .104]), np.column_stack([X, 0 * X + .1, 0 * X + .1]), .003, np.array([C_(c) for c in GPPIG[:7]]), .013, 7, kind="cloth")
@gp_prop
def gp_ends(k, r):
    """A frame of beam ends, each painted by a different hand: clouds, bands and flowers, some still bare wood."""
    for x in (-1.35, 1.35): k.beam((x, .1, 0), (x, .1, 2.25), .1, .12, "#7a5232", kind="wood"); k.beam((x, -.45, .03), (x, .7, .03), .1, .08, "#7a5232", kind="wood"); k.beam((x, .62, .06), (x, .13, 1.2), .07, .07, "#7a5232", kind="wood")
    for z in (.42, 1.02, 1.62, 2.2): k.beam((-1.45, .1, z - .04), (1.45, .1, z - .04), .3, .06, "#7a5232", kind="wood")
    for j in range(3):
        for i in range(5):
            c = np.array(((i - 2) * .54, 0, .7 + j * .6)); g = GPPIG[int(r.integers(0, 9))]; raw = r.random() < .2; k.beam(c + (0, -.1, 0), c + (0, .45, 0), .4, .4, GPRAW, kind="fresh"); 
            if raw: continue
            k.box(c + (0, -.103, 0), (.385, .012, .385), GPWHITE, kind="plaster"); k.box(c + (0, -.107, 0), (.335, .012, .335), g, kind="lacquer"); h = GPPIG[int(r.integers(0, 5))]; m = int(r.integers(5, 9)); a = np.arange(m) / m * math.tau; p = np.column_stack([.095 * np.cos(a), 0 * a - .116, .095 * np.sin(a)]) + c; k.blob(p, (.09, .014, .09), h, kind="lacquer"); k.blob(p, (.05, .02, .05), GPWHITE, kind="plaster"); k.blob(c + (0, -.118, 0), (.1, .024, .1), GPGOLD, kind="gilt")
@gp_prop
def gp_panel(k, r):
    """A carved cloud panel lying on two horses, one half painted, the other still pale wood."""
    [add(k, "gp_horse", (x, 0, 0), math.pi / 2, .85) for x in (-.9, .9)]; k.box((0, 0, .72), (2.8, 1., .06), GPRAW, kind="planks"); k.box((-.72, 0, .753), (1.34, .96, .006), "#123a2c", kind="lacquer")
    for i, (x, y, a, L) in enumerate(((-1.2, -.2, .6, .7), (-.75, .2, -.5, .7), (-.4, -.25, .9, .6), (-1.1, .3, -.2, .5), (.25, .1, .5, .7), (.7, -.2, -.6, .7), (1.05, .2, .3, .6), (.4, -.3, .1, .5))): [gp_curl(k, (x, y, .77), (math.cos(a) * e, math.sin(a), 0), (0, e, 0), L, .036, (GPPIG[(i * 2 + (e > 0)) % 4] if x < 0 else "#d8b27c"), 1.25, "lacquer" if x < 0 else "fresh", 7, 18) for e in (-1, 1)]
    add(k, "gp_pots", (.0, -.95, 0), .2, .9); k.pole((-.05, -.1, .8), (.12, -.4, .84), .008, "#c9a466", m=6, kind="bamboo")
@gp_prop
def gp_pigments(k, r): k.box([(i * .36 - .54, .03 * (i % 2), .004) for i in range(4)], (.3, .3, .004), "#e9dfc4", .1, kind="paper"); [gp_heap(k, (i * .36 - .54, .03 * (i % 2), .005), .11, .075, GPPIG[i], "plaster", i) for i in range(4)]; k.turned([(0, 0), (.09, 0), (.13, .12), (.11, .12), (.07, .03), (0, .03)], (1., 0, 0), "#8a8578", 16, kind="stone"); k.pole((1.02, .02, .05), (1.1, .1, .26), .022, "#8a8578", m=9, kind="stone")
@gp_prop
def gp_stool(k, r): k.turned([(0, .4), (.17, .4), (.17, .44), (0, .44)], (0, 0, 0), "#a57f52", 16, kind="wood"); a = np.arange(3) / 3 * math.tau; k.pole(np.column_stack([.17 * np.cos(a), .17 * np.sin(a), 0 * a]), np.column_stack([.09 * np.cos(a), .09 * np.sin(a), 0 * a + .4]), .02, "#8a6240", m=7, kind="wood")
def gp_stone(k, C, s=.11, tint="#6f6b64", seed=0): r = np.random.default_rng(seed); C = np.asarray(C, float).reshape(-1, 3); V, q = BALL; n = np.asarray(fbm3(V[:, 0] * 3 + seed, V[:, 1] * 3, V[:, 2] * 3, 3, seed)); k.stamp(V * (1 + n[:, None] * .5), q, C + UP * s * .32, np.array((1.2, .9, .7)) * s * r.uniform(.8, 1.2, (len(C), 1)), tint, r.uniform(0, 6.3, len(C)), kind="stone")
def gp_towerlines(s=1.):
    """The master's elevation of the whole tower, 1 high."""
    L = []; f = gp_plan(40., 23., 9, 9, 8.4, 6., 9.5, 5., 4.4); H = 175.
    for g in f: h, W, z, zt, ze, T = g["half"], g["eave"], g["z"], g["top"], g["ze"], g["T"]; u = np.linspace(-1, 1, 25); L += [np.column_stack([u * W, ze + g["lift"] * np.abs(u) ** 3]), [(-h, z), (h, z)], [(-h, zt), (h, zt)]] + [np.column_stack([e * (W + (T - W) * np.linspace(0, 1, 8)), ze + g["rise"] * (.6 * np.linspace(0, 1, 8) + .4 * np.linspace(0, 1, 8) ** 2) + g["lift"] * (1 - np.linspace(0, 1, 8)) ** 2]) for e in (-1, 1)] + [[(x, z), (x, zt)] for x in np.linspace(-h, h, g["n"] + 1)]
    L += [[(0, 5), (0, 172)], [(-34, 0), (34, 0)], [(-28, 0), (-28, 5), (28, 5), (28, 0)]] + [np.column_stack([r_ * np.linspace(-1, 1, 5), 0 * np.linspace(-1, 1, 5) + 145 + 2.2 * i]) for i, r_ in enumerate(np.linspace(2.6, 1.4, 9))]; return [np.asarray(q, float) / H * s for q in L]
@gp_prop
def gp_plans(k, r):
    """The master's table: the tower drawn on a sheet as long as a man, a floor plan over it, stones on the corners, brush and ink, a rule."""
    k.box((0, 0, .74), (2.9, 1.5, .06), "#9a6f45", kind="planks"); [k.beam((x, y, 0), (x * .96, y * .96, .72), .1, .1, "#7a5232", kind="wood") for x in (-1.25, 1.25) for y in (-.6, .6)]; k.beam([(-1.22, 0, .2), (-1.22, -.6, .24), (1.22, -.6, .24)], [(1.22, 0, .2), (-1.22, .6, .24), (1.22, .6, .24)], .06, .09, "#7a5232", kind="wood")
    def sheet(c, w, h, yaw, z, tint="#efe5c9"): u, v = np.meshgrid(np.linspace(-1, 1, 13), np.linspace(-1, 1, 9)); q = np.stack([u * w / 2, v * h / 2, .05 * np.maximum(np.abs(u) - .86, 0) ** 1.4 * 9 + .004 * np.sin(u * 5 + v * 3)], -1); k.sheet(gp_turn(q, yaw) + (*c, z), tint, 0., True, "paper")
    sheet((-.35, .05), 2.05, 1.2, .03, .776); L = [q[:, ::-1] * (1, -1) for q in gp_towerlines(1.85)]; gp_ink(k, L, (-1.27, .05, .786), .0055, yaw=.03); gp_ink(k, [[(0, -.45), (1.85, -.45)], [(.0, .48), (1.85, .48)]], (-1.27, .05, .786), .004, "#a3221a", yaw=.03)
    sheet((.92, -.12), .82, .82, -.16, .792, "#e6dabc"); g = np.linspace(-.3, .3, 10); G = [[(a, -.3), (a, .3)] for a in g[[0, -1]]] + [[(-.3, a), (.3, a)] for a in g[[0, -1]]] + [np.column_stack([q * np.cos(np.linspace(0, 6.3, 14)), q * np.sin(np.linspace(0, 6.3, 14))]) for q in (.03, .05)] + [[(-.36, -.36), (.36, .36)], [(-.36, .36), (.36, -.36)]]; gp_ink(k, G, (.92, -.12, .8), .005, yaw=-.16); p = np.array([(a, b) for a in g for b in g if max(abs(a), abs(b)) > .29 or (abs(a) < .11 and abs(b) < .11 and max(abs(a), abs(b)) > .05)]); k.box(gp_turn(np.column_stack([p, 0 * p[:, 0]]), -.16) + (.92, -.12, .801), (.022, .022, .003), "#15100d", -.16, kind="lacquer")
    gp_stone(k, [(-1.3, -.48, .78), (-1.28, .58, .78), (.55, .6, .78), (.6, -.48, .79), (1.27, -.45, .79), (1.24, .26, .79)], .13, seed=2); k.box((.98, .5, .785), (.24, .15, .035), "#2a2a2e", .2, kind="stone"); k.box((.98, .5, .804), (.12, .09, .004), "#050505", .2, kind="glaze"); k.pole((.72, .5, .8), (1.02, .68, .82), .009, "#8a2417", .006, 7, kind="lacquer"); k.box((-.3, -.66, .782), (1.3, .045, .012), "#d9b36a", .02, kind="wood"); [k.pole((-.7 + .1 * i, .56 + .04 * (i % 2), .81 + .0), (-.1 + .1 * i, .66 + .03 * (i % 2), .81), .034, "#e2d6b4", m=12, kind="paper") for i in range(3)]; gp_square(k, (.2, -.35, .795), .42, 2.6)
@gp_prop
def gp_jar(k, r): k.turned([(0, 0), (.16, 0), (.22, .2), (.2, .42), (.16, .48), (.14, .48), (.17, .4), (0, .4)], (0, 0, 0), "#3a5a4c", 18, kind="glaze"); a = r.uniform(0, 6.3, 7); k.pole(np.column_stack([.06 * np.cos(a), .06 * np.sin(a), 0 * a + .1]), np.column_stack([.15 * np.cos(a), .15 * np.sin(a), r.uniform(.8, 1.15, 7)]), .032, np.array(C_("#e2d6b4")) * r.uniform(.8, 1.1, (7, 1)), m=10, kind="paper"); 
GPCREWS = (("大工", "#1f3d78"), ("瓦師", "#1d5a45"), ("彫師", "#c08a1e"), ("塗師", "#b32c1a"), ("棟梁", "#54286b"), ("鳶", "#d8d2c0"), ("茶", "#d0702a"))
@gp_prop
def gp_duty(k, r):
    """The duty board: one column and one colour for every crew, a wooden tag for each hand at work."""
    n = 7; w = 2.5; [k.beam((x, 0, 0), (x, 0, 2.35), .1, .1, "#5a3826", kind="wood") for x in (-w / 2 - .05, w / 2 + .05)]; k.box((0, .02, 1.35), (w, .05, 1.5), "#7d5838", kind="planks"); k.beam((-w / 2 - .3, -.12, 2.3), (w / 2 + .3, -.12, 2.3), .5, .05, "#4a2f20", kind="planks"); k.beam((-w / 2 - .3, .1, 2.42), (w / 2 + .3, .1, 2.42), .14, .12, "#4a2f20", kind="wood"); g = w / n
    for i, (t, c) in enumerate(GPCREWS):
        x = -w / 2 + g * (i + .5); k.box((x, -.02, 1.9), (g * .86, .03, .34), c, kind="lacquer"); write(k, t[:1], (x, -.04, 1.9), .3, "#f0e6cc" if i != 5 else "#1a1412"); k.beam([(x - g * .42, -.02, z) for z in (1.6, 1.22)], [(x + g * .42, -.02, z) for z in (1.6, 1.22)], .02, .02, "#4a2f20", kind="wood")
        for j, z in enumerate((1.58, 1.2)): m = int(r.integers(1, 4)); X = x + (np.arange(m) - 1) * g * .28; k.box(np.column_stack([X, 0 * X - .035, 0 * X + z - .15]), (g * .23, .014, .27), "#dcc08e", kind="wood"); k.box(np.column_stack([X, 0 * X - .044, 0 * X + z - .14]), (.012, .003, .17), "#15100d", kind="lacquer"); k.box(np.column_stack([X, 0 * X - .044, 0 * X + z - .05]), (g * .16, .003, .014), c, kind="lacquer")
@gp_prop
def gp_stove(k, r):
    """A clay range with two fires: kettle on one, steamers on the other."""
    c = Works(1); c.box((0, 0, .3), (1.5, .72, .56), "#ffffff"); c.blob([(-.36, 0, .52), (.36, 0, .52)], (.72, .72, .3), "#ffffff"); gp_melt(k, c, .045, "#9a7a58", "plaster", 6)
    for x in (-.36, .36): k.sheet(np.stack([np.column_stack([x + .15 * np.cos(np.linspace(0, math.pi, 11)), np.full(11, -.352 - .012), .1 + .22 * np.sin(np.linspace(0, math.pi, 11))]), np.column_stack([x + .15 * np.cos(np.linspace(0, math.pi, 11)), np.full(11, -.364), np.full(11, .1)])]), "#0d0806", 0., False, "lacquer"); k.blob([(x - .05, -.36, .14), (x + .06, -.36, .13), (x, -.365, .18)], [(.13, .03, .09), (.11, .03, .08), (.08, .03, .12)], "#ff6a1c", kind="paper", glow=11.); k.pole((x - .02, -.3, .1), (x + .05, -.75, .05), .03, "#3a2418", m=7, kind="bark"); ring(k, (x, 0, .67), .2, .025, "#2c2a2c", 18, "metal")
    add(k, "kettle", (-.36, 0, .68), .8, 2.1); [k.turned([(0, 0), (.2, 0), (.21, .14), (.19, .14), (.19, .02), (0, .02)], (.36, 0, .69 + .145 * i), "#c9a66a", 20, kind="bamboo") for i in range(3)]; k.turned([(.21, 0), (.16, .05), (0, .08)], (.36, 0, 1.13), "#c9a66a", 20, kind="straw"); k.box((.95, -.2, .12), (.32, .4, .24), "#6a4a30", kind="wood")
@gp_prop
def gp_rice(k, r): k.box((0, 0, .02), (.62, .4, .03), "#7a1d14", kind="lacquer"); [k.blob(((i - 1.5) * .13, (j - .5) * .15, .07), (.12, .1, .1), "#f0ead8", kind="plaster") for i in range(4) for j in range(2)]; [k.box(((i - 1.5) * .13, (j - .5) * .15 - .035, .06), (.05, .05, .06), "#16241a", kind="cloth") for i in range(4) for j in range(2)]
@gp_prop
def gp_butt(k, r): tub(k, (0, 0, 0), .36, .42, .75, "#8a6240", (.12, .5, .88), .03, fill=(.86, "#1f3a42")); k.beam((-.5, 0, .775), (.2, .05, .775), .14, .02, "#a57f52", kind="wood"); k.turned([(0, 0), (.06, 0), (.065, .09), (.058, .09), (.054, .012), (0, .012)], (-.2, 0, .79), GPBAMB, 12, kind="bamboo"); k.pole((-.14, 0, .85), (.28, .1, .88), .009, GPBAMB, m=6, kind="bamboo")
@gp_prop
def gp_block(k, r):
    """A pulley block: two oak cheeks, bronze sheave, iron strap and hook. It hangs from z = 0."""
    a = np.linspace(0, math.tau, 17); p = np.column_stack([.13 * np.cos(a), .2 * np.sin(a)]); [k.sheet(np.stack([np.column_stack([p[:, 0] * q, 0 * a + y, p[:, 1] * q - .3]) for y, q in ((s * .055, .02), (s * .055, 1.), (s * .085, .94), (s * .085, .02))]), "#7a5232", 0., False, "wood") for s in (-1, 1)]; k.pole((0, -.05, -.3), (0, .05, -.3), .115, "#a8803a", m=18, kind="metal"); k.pole((0, -.1, -.3), (0, .1, -.3), .02, IRON, m=8, kind="metal"); [k.beam((0, y, -.02), (0, y, -.54), .035, .012, IRON, kind="metal") for y in (-.09, .09)]; ring(k, (0, 0, 0), .05, .012, IRON, 10, "metal", tilt=1.57); k.tube(bend_([(0, 0, -.52), (0, 0, -.62), (.07, 0, -.72), (0, 0, -.8), (-.08, 0, -.72)], 14), np.linspace(.02, .01, 14), IRON, 7, kind="metal")
@gp_prop
def gp_ropes(k, r):
    """Coils on a rack of pegs, blocks hanging between them."""
    [k.pole((x, .1, 0), (x, 0, 1.75), .045, GPCEDAR, m=8, kind="bark") for x in (-1.2, 1.2)]; k.pole((-1.35, 0, 1.68), (1.35, 0, 1.68), .045, GPCEDAR, m=8, kind="bark"); gp_lash(k, [(-1.2, 0, 1.66), (1.2, 0, 1.66)], .09)
    for i, x in enumerate((-.92, -.42, .12, .66)): [ring(k, (x, -.05 - .03 * j, 1.28 - .02 * j), .3 + r.normal(0, .015), .019, ROPE if i % 2 else "#a98d5c", 20, "rope", 1.3, math.pi / 2, math.pi / 2) for j in range(5)]; k.path([(x, -.08, 1.6), (x + .02, -.14, 1.5), (x - .03, -.12, 1.32)], .02, ROPE, 5)
    add(k, "gp_block", (.98, -.06, 1.62), .4, 1.); add(k, "gp_block", (-.66, -.08, 1.62), 1.2, .8); add(k, "coil", (-.4, -.35, 0), .4, 1.3); add(k, "coil", (.5, -.4, 0), 2.4, 1.5, 1)
@gp_prop
def gp_sledge(k, r):
    """A timber sledge with two great beams chained down on it, runners along x."""
    for y in (-.6, .6): gp_rib(k, [-2.4, -2.1, 1.9, 2.25, 2.5], .24, [.0, .0, .0, .08, .2], .16, "#7a5232", (0, y, 0), 0., None, "wood")
    k.beam([(x, -.85, .3) for x in (-1.8, 0, 1.7)], [(x, .85, .3) for x in (-1.8, 0, 1.7)], .16, .14, "#7a5232", kind="wood"); k.beam([(-3.2, -.32, .62), (-3., .3, .62), (-2.8, 0, 1.06)], [(3., -.32, .62), (3.3, .3, .62), (3., 0, 1.06)], .5, .46, GPRAW, kind="fresh"); [k.path([(x, -.66, .3), (x, -.6, .9), (x, -.27, 1.31), (x, .27, 1.31), (x, .58, .9), (x, .66, .3)], .025, ROPE, 6) for x in (-1.7, 1.6)]; [k.path(bend_([(2.4, y, .25), (3.4, y * .7, .2), (4.4, y * .5 + .2, .03), (5.2, y * .4 + .5, .03)], 12), .022, ROPE, 6) for y in (-.6, .6)]; k.beam((-2., -.95, .02), (-1.6, -.75, .2), .12, .1, OLD, kind="wood")
@gp_prop
def gp_cart(k, r):
    """A two-wheeled handcart loaded with tiles, propped on its shafts along x."""
    f = Works(1)
    for y in (-.62, .62):
        c = np.array((0, y, .52)); a = np.linspace(0, math.tau, 25); f.tube(c + np.column_stack([.5 * np.cos(a), 0 * a, .5 * np.sin(a)]), .045, "#6a4630", 8, kind="wood"); b = np.arange(10) / 10 * math.tau; f.beam(np.tile(c, (10, 1)), c + np.column_stack([.48 * np.cos(b), 0 * b, .48 * np.sin(b)]), .035, .05, "#8a6240", kind="wood"); f.pole(c - (0, .09, 0), c + (0, .09, 0), .085, "#5a3826", m=12, kind="wood")
    f.pole((0, -.72, .52), (0, .72, .52), .035, IRON, m=8, kind="metal"); f.beam([(-1.2, y, .62) for y in (-.42, .42)], [(2.3, y * .8, .62) for y in (-.42, .42)], .08, .1, "#8a6240", kind="wood"); f.beam([(x, -.5, .68) for x in np.linspace(-1.15, 1.05, 9)], [(x, .5, .68) for x in np.linspace(-1.15, 1.05, 9)], .2, .035, "#a57f52", kind="wood"); f.beam((2.2, -.42, .62), (2.2, .42, .62), .05, .05, "#8a6240", kind="wood"); [add(f, "gp_pans", (x, y, .7), .05 * x, .95, i) for i, (x, y) in enumerate(((-.7, -.02), (.12, .02)))]; f.path([(-1.1, -.5, .7), (-.3, -.42, 1.12), (.3, .42, 1.12), (.9, .5, .7)], .016, ROPE, 5); k.put(f, (0, 0, -.02), 0., 1., .1)


# ================================================================ lifting gear
def gp_wheel(k, c, R, wide, tint=GPRAW, dark="#7a5232", turn=.3):
    """A treadwheel seen from the side along x: double rims of sawn segments, clasped arms, tread boards worn pale, an axle with the rope wound on it."""
    c = np.asarray(c, float); g = np.linspace(0, math.tau, 33) + turn; rim = lambda q, y: c + np.column_stack([np.cos(g) * q, 0 * g + y, np.sin(g) * q])
    for s in (-1, 1):
        y = s * wide / 2
        for q, w, t in ((R, .14, .3), (R - .24, .12, .16)): P = rim(q, y); Q = rim(q - t, y); V = np.stack([np.stack([P[:-1] + (0, e, 0), P[1:] + (0, e, 0), Q[1:] + (0, e, 0), Q[:-1] + (0, e, 0)], 1) for e in (-w / 2, w / 2)], 1).reshape(32, 8, 3); k._add(V, np.array([(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]), np.array(C_(tint)) * k.r.uniform(.75, 1.1, (32, 1)), 0., False, None, (9., 9., 9.), "fresh")
        for i in range(4): a = turn + i * math.pi / 4; d, n = np.array((math.cos(a), 0, math.sin(a))), np.array((-math.sin(a), 0, math.cos(a))); k.beam([c + n * e * .32 - d * (R - .2) + (0, y - s * .02 + .06 * (i % 2), 0) for e in (-1, 1)], [c + n * e * .32 + d * (R - .2) + (0, y - s * .02 + .06 * (i % 2), 0) for e in (-1, 1)], .11, .13, dark, kind="wood")
        k.pole(c + (0, y - .12, 0), c + (0, y + .12, 0), .42, dark, m=16, kind="wood")
    a = np.linspace(0, math.tau, 57)[:-1]; P = c + np.column_stack([np.cos(a), 0 * a, np.sin(a)]) * (R - .32); d = np.column_stack([-np.sin(a), 0 * a, np.cos(a)]); V = np.stack([np.stack([P + d * u * (R * math.pi / 56 * .92) + (0, y, 0) - np.column_stack([np.cos(a), 0 * a, np.sin(a)]) * t for u, y in ((-1, -wide / 2), (1, -wide / 2), (1, wide / 2), (-1, wide / 2))], 1) for t in (0, .05)], 1).reshape(56, 8, 3); k._add(V, np.array([(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]), np.array(C_("#b98d5c")) * k.r.uniform(.6, 1.15, (56, 1)), 0., False, None, (9., 9., 9.), "wood")
    k.pole(c - (0, wide / 2 + 1.1, 0), c + (0, wide / 2 + .5, 0), .2, dark, m=14, kind="wood"); t = np.linspace(0, 9, 150); k.path(c + np.column_stack([.235 * np.cos(t * math.tau), -wide / 2 - .25 - t * .062, .235 * np.sin(t * math.tau)]), .032, ROPE, 6)
def gp_sheave(k, c, r, yaw=0., tint="#a8803a", wide=.12):
    """A pulley wheel with a groove and spokes; its axle lies across x."""
    f = Works(1); p = np.array([(r * .2, -.5), (r, -.5), (r * .84, -.1), (r * .84, .1), (r, .5), (r * .2, .5)]); a = np.linspace(0, math.tau, 21); f.sheet(np.stack([np.stack([q * np.cos(a), 0 * a + y * wide, q * np.sin(a)], -1) for q, y in p]), tint, 0., False, "metal"); f.pole((0, -wide * 1.3, 0), (0, wide * 1.3, 0), r * .16, IRON, m=10, kind="metal"); k.put(f, c, yaw)
def gp_corner(k, f, cut=.66, tile="#323b46"):
    """One corner of a roof finished on the ground: rafters, boards, tiles, ridge, dragon and bell, on a cradle of beams. Its middle is the origin."""
    q = Works(5); W = f["eave"]; x0 = cut * W; S, half, top, Wt = gp_slope(f); v1 = (Wt - x0) / (Wt - f["T"])
    for s in (0, 1):
        e = Works(s + 3); on = (lambda X: X > x0) if s == 0 else (lambda X: X < -x0); gp_tiles(e, f, tile, laid=lambda x, v: (x > x0 if s == 0 else x < -x0) & (v < v1)); tip = gp_rafters(e, f, GPRED, on1=on, on2=on, boards=False, corner=s == 0, rin=x0 - .5); u = np.linspace(x0 / W, 1, 14) * (1 if s == 0 else -1)
        zb, zf, h, K, W1 = (lambda R: f["zg"] + .2 * f["k"] - .24 * (R - f["hg"])), (lambda R: f["zf"] - .1 * (R - f["W1"])), f["half"], f["k"], f["W1"]
        for R0, R1, z, up in ((x0, W1 - .1, zb, .1 * K), (W1 - .2, W - .1, zf, .105 * K)): R = np.linspace(R0, R1, 5)[:, None]; e.sheet(gp_hang(f, u[None] * R, R, z(R) + up), "#cdb892", 0., True, "planks")
        if s == 0: gp_hip(e, f, tile, v1 * .96); keep_ = tip
        P = gp_hang(f, np.array([x0, W * .98]) * (1 if s == 0 else -1), np.array([W1 - 1.4, W1 - 1.4]), zb(W1 - 1.4) - .3); e.beam(P[0], P[1], .3, .36, GPRAW, kind="fresh"); q.put(e, (0, 0, 0), s * math.pi / 2)
    d = np.array((.7071, -.7071, 0.)); c = np.array((x0 + (W - x0) * .52, -(x0 + (W - x0) * .52), f["ze"] + .8)); h = Works(1); h.put(q, -c); [h.beam(a, b, .34, .36, GPRAW, kind="fresh") for a, b in (((x0 - .6 - c[0], -x0 + .3 - c[1], -.6), (x0 - .6 - c[0], -W + .8 - c[1], -1.1)), ((x0 - .3 - c[0], -x0 + .6 - c[1], -.6), (W - .8 - c[0], -x0 + .6 - c[1], -1.1)))]
    g = Works(1); gp_dragon(g); h.put(g, keep_ - c, -math.pi / 4, 1.15 * f["k"]); gp_bell(h, keep_ - c + d * .42 * f["k"] - UP * .42 * f["k"], 1.35 * f["k"]); k.put(h, (0, 0, 0)); a = W - x0; return [np.array(p) for p in ((-a * .3, a * .3, .9), (a * .34, a * .3, .2), (-a * .3, -a * .34, .2), (a * .26, -a * .26, 1.1))]
def gp_rings(k, C, r, tint="#b98a3c"):
    """One of the nine bronze rings of the spire, with its spokes and bells."""
    a = np.arange(8) / 8 * math.tau; k.turned([(r * .86, 0), (r, .05), (r * 1.03, .28), (r, .5), (r * .86, .55), (r * .84, .28), (r * .86, 0)], C, tint, 40, kind="metal"); k.turned([(.3, -.1), (.55, 0), (.55, .55), (.3, .65), (.3, -.1)], C, tint, 20, kind="metal"); k.beam(np.tile(np.asarray(C, float) + (0, 0, .28), (8, 1)) + np.column_stack([np.cos(a), np.sin(a), 0 * a]) * .4, np.asarray(C, float) + (0, 0, .28) + np.column_stack([np.cos(a), np.sin(a), 0 * a]) * r * .88, .1, .3, tint, kind="metal"); [gp_bell(k, np.asarray(C, float) + (1.02 * r * math.cos(b), 1.02 * r * math.sin(b), .02), .55, tint) for b in a + .39]
def crane(name, mast=15., reach=17., pitch=48., wheel=3.6, line=14., load="beams", tint=GPRAW, seed=0, lit=1., f=None, root=None, hood=True):
    """A treadwheel crane: sleepers, a pivoting mast in its frame, a braced jib with a bronze sheave, a wheel two men could walk in under a board roof, stone ballast, taut ropes and a tackle.
    It points along +x and stands on z = 0. load: beams, ring, corner (a finished roof corner of storey f), tiles, none. Returns the object and where the load hangs; the load swings gently by itself."""
    w = Works(seed); r = w.r; a = math.radians(pitch); foot, tip = np.array((0, 0, mast * .42)), np.array((reach * math.cos(a), 0, mast * .42 + reach * math.sin(a))); top = np.array((-1.2, 0, mast)); d = (tip - foot) / reach; up_ = np.array((-d[2], 0, d[0])); dark = "#7a5232"
    w.beam([(-6.6, y, .3) for y in (-2.6, 2.6)], [(4.4, y, .3) for y in (-2.6, 2.6)], .55, .6, tint, kind="fresh"); w.beam([(x, -3.2, .78) for x in (-6., -1.2, 3.6)], [(x, 3.2, .78) for x in (-6., -1.2, 3.6)], .46, .4, tint, kind="fresh"); w.beam([(x, -2.2, .99) for x in np.arange(-.9, 3.4, .36)], [(x, 2.2, .99) for x in np.arange(-.9, 3.4, .36)], .34, .07, "#9a7550", kind="wood"); [w.pole((x, y, .5), (x, y, 1.12), .07, IRON, m=8, kind="metal") for x in (-6., -1.2, 3.6) for y in (-2.6, 2.6)]
    w.beam((0, 0, .6), (0, 0, mast * .52), .62, .62, tint, kind="fresh"); w.box([(0, 0, 1.15), (0, 0, mast * .5)], (.72, .72, .26), IRON, kind="metal")
    for s in (-1, 1):
        w.pole([(-5.6, 2.5 * s, .9), (3.3, 2.5 * s, .9), (-1.2, 2.6 * s, .9)], [top + (0, .1 * s, -.1), top + (.1, .12 * s, -.3), top + (0, .3 * s, -.8)], .25, tint, .17, 10, kind="fresh"); q = .42; L = lambda x0, z: np.array((x0 + (-1.2 - x0) * (z - .9) / (mast - .9), 2.5 * s * (1 - (z - .9) / (mast - .9)), z)); w.beam(L(-5.6, mast * q), L(3.3, mast * q), .24, .28, tint, kind="fresh"); w.beam(L(-5.6, mast * .72), L(3.3, mast * .72), .18, .22, tint, kind="fresh"); gp_lash(w, [L(x, mast * z) for x in (-5.6, 3.3) for z in (q, .72)], .3)
        w.beam(foot + (0, .95 * s, 0), tip + (0, .17 * s, 0), .24, .3, tint, kind="fresh"); w.beam(foot + (0, .5 * s, 0) - (0, 0, .1), foot + (0, 1.05 * s, .1), .4, .4, dark, kind="wood")
    w.beam([L_ for L_ in ((-3.6, -1.7, mast * .42), (1.6, -1.7, mast * .42))], [(-3.6, 1.7, mast * .42), (1.6, 1.7, mast * .42)], .22, .26, tint, kind="fresh"); w.turned([(0, -.3), (.34, -.3), (.36, .1), (.2, .3), (0, .34)], top, IRON, 14, kind="metal"); t = np.linspace(.08, .94, 11); y = .95 - .78 * t; A, B = foot + (tip - foot) * t[:, None] + np.column_stack([0 * t, y, 0 * t]), foot + (tip - foot) * t[:, None] - np.column_stack([0 * t, y, 0 * t]); w.beam(A, B, .13, .16, tint, kind="fresh"); w.beam(A[:-1:2], B[1::2], .09, .1, tint, kind="fresh"); w.beam(B[1:-1:2], A[2::2], .09, .1, tint, kind="fresh"); m = foot + (tip - foot) * .5; w.beam([m + (0, .55 * s, 0) for s in (-1, 1)], [m + up_ * 1.5] * 2, .14, .14, tint, kind="fresh")
    gp_sheave(w, tip + up_ * .1, .42); [w.box(tip + (0, s * .2, .02), (.9, .07, .7), IRON, kind="metal") for s in (-1, 1)]; gp_sheave(w, foot + up_ * .55 + d * .6, .34); gp_sheave(w, m + up_ * 1.55, .2); h_ = top + (0, 0, .1); [w.pole(h_ + (0, y, 0), m + up_ * 1.75 + (0, y, 0), .034, ROPE, m=6, kind="rope") for y in (-.1, .1)]; [w.pole(m + up_ * 1.75 + (0, y, 0), tip + up_ * .4 + (0, y, 0), .034, ROPE, m=6, kind="rope") for y in (-.1, .1)]; w.pole([h_] * 4, [(-6., -2.6, 1.), (-6., 2.6, 1.), (-6.3, -1., 1.), (-6.3, 1., 1.)], .036, ROPE, m=6, kind="rope")
    c = np.array((-2.7 - (wheel - 3.) * .5, 0, wheel + 1.35)); gp_wheel(w, c, wheel, 1.7, tint, dark); [w.beam([(c[0] + e * 1.5, s * 1.45, 1.) for e in (-1, 1)], [(c[0] + e * .12, s * 1.45, c[2] + .3) for e in (-1, 1)], .22, .24, dark, kind="wood") for s in (-1, 1)]; w.box([c + (0, s * 1.45, -.05) for s in (-1, 1)], (.7, .3, .6), dark, kind="wood"); run = [c + (.2, -1.35, .2), foot + up_ * .9 + d * .6 + (0, -.05, 0), tip + up_ * .52]; w.pole(run[:-1], run[1:], .04, ROPE, m=6, kind="rope")
    w.path([c + (wheel + .35, 1.2, -wheel * .2), c + (wheel * .8, 1.25, -wheel * .75), (c[0] + 1.2, 1.3, 1.2)], .06, dark, 7, kind="wood"); w.box([(-6.1, 0, 1.9), (-6.1, -1.9, 1.9), (-6.1, 1.9, 1.9), (-6.95, 0, 1.9), (-5.25, 0, 1.9)], [(1.7, 3.8, .1), (1.7, .1, 1.7), (1.7, .1, 1.7), (.1, 3.8, 1.7), (.1, 3.8, 1.7)], dark, kind="planks"); gp_stone(w, np.column_stack([r.uniform(-6.8, -5.4, 60), r.uniform(-1.7, 1.7, 60), r.uniform(1.95, 2.75, 60)]), .4, seed=seed)
    if hood:
        z0, z1 = c[2] + wheel + .55, c[2] + wheel + 1.75; P = [(c[0] + e * (wheel + .5), s * 1.75) for e in (-1, 1) for s in (-1, 1)]; w.pole([(x, y, .9) for x, y in P], [(x, y, z0 + .1) for x, y in P], .1, GPCEDAR, .08, 8, kind="bark"); w.pole((c[0] - wheel - .9, 0, z1), (c[0] + wheel + .9, 0, z1), .1, GPCEDAR, m=8, kind="bark"); n = int((2 * wheel + 1.8) / .36); x = c[0] - wheel - .9 + (np.arange(n) + .5) * .36
        for s in (-1, 1): e = r.uniform(-.12, .2, n); w.beam(np.column_stack([x, 0 * x, 0 * x + z1 + .09]), np.column_stack([x, s * (2.35 + e), 0 * x + z0 - .3]), .35, .05, np.array(C_("#6f5138")) * r.uniform(.6, 1.2, (n, 1)), kind="bark"); w.pole((c[0] - wheel - .9, s * 1.2, (z0 + z1) / 2 - .02 + .2), (c[0] + wheel + .9, s * 1.2, (z0 + z1) / 2 + .2), .045, GPBAMB, m=7, kind="bamboo"); gp_stone(w, [(q, s * 1.1, (z0 + z1) / 2 + .28) for q in np.linspace(c[0] - wheel, c[0] + wheel, 5)], .17, seed=seed + 5)
    ob = w.done(name); root and gp_under(root, ob); end = tip - UP * line
    # what hangs on the hook is its own object, pivoted at the sheave, so that the wind can move it
    q = Works(seed + 1); e = -UP * line; hook = e + UP * (3.4 if load == "corner" else 2.6); q.pole([(.42, s * .035, 0) for s in (-1, 1)] + [(-.42 + .2, s * .035, -.1) for s in (-1, 1)], [hook + (.11, s * .035, .1) for s in (-1, 1)] + [hook + (-.11, s * .035, .1) for s in (-1, 1)], .024, ROPE, m=6, kind="rope"); add(q, "gp_block", hook + UP * .18, 0., 1.7); H = hook - UP * 1.1; P = []
    if load == "beams":
        g = r.uniform(-.04, .04, (12, 2)); C = np.array([((i - 1.5) * .47, (j - 1) * .45) for j in range(3) for i in range(4)]) + g; L = r.uniform(3.9, 5.4, 12); q.beam(np.column_stack([e[0] + C[:, 0], -L, e[2] + C[:, 1]]), np.column_stack([e[0] + C[:, 0], L[::-1], e[2] + C[:, 1]]), .42, .4, tint, kind="fresh"); P = [e + (x, y, .72) for x in (-.8, .8) for y in (-2.6, 2.6)]; [q.path([e + (-1., y, .7), e + (1., y, .7), e + (1., y, -.72), e + (-1., y, -.72), e + (-1., y, .7)], .045, ROPE, 6) for y in (-2.6, -2.5, 2.5, 2.6)]; q.path(bend_([e + (.6, 5., -.6), e + (.7, 5.2, -2.), e + (.5, 5.1, -4.5), e + (.9, 5., -7.)], 14), .02, ROPE, 5)
    elif load == "ring": gp_rings(q, e - UP * .2, 2.3); P = [e + (1.9 * math.cos(b), 1.9 * math.sin(b), .3) for b in np.arange(4) * math.pi / 2]
    elif load == "tiles": q.box(e - UP * .5, (2.4, 1.6, .12), dark, kind="planks"); [q.box(e + (x, y, -.1), s, dark, kind="wood") for x, y, s in ((0, .8, (2.4, .06, .7)), (0, -.8, (2.4, .06, .7)), (1.2, 0, (.06, 1.6, .7)), (-1.2, 0, (.06, 1.6, .7)))]; [add(q, "gp_pans", e + (x, y, -.44 + z), math.pi / 2, .95, i) for i, (x, y, z) in enumerate([(x, y, z) for x in (-.8, 0, .8) for y in (-.36, .36) for z in (0, .36)])]; P = [e + (x, y, .25) for x in (-1.2, 1.2) for y in (-.8, .8)]
    elif load == "corner": g = Works(3); P = gp_corner(g, f or gp_plan(40., 23., 9, 6, 8.4, 6., 9.5, 5., 4.4)[6]); q.put(g, e, math.pi / 4); P = [e + gp_turn(p, math.pi / 4) for p in P]
    if len(P): q.pole([H] * len(P), P, .036, ROPE, m=6, kind="rope"); gp_lash(q, P, .1)
    o = q.done(name + " load"); o.location = tip; gp_under(root or ob, o); v = o.driver_add("rotation_euler", 1).driver; v.expression = f".012*sin(frame/{31 + seed % 5}+{seed})"; v = o.driver_add("rotation_euler", 0).driver; v.expression = f".016*sin(frame/{37 + seed % 7}+{seed * 2})"
    if lit: L = np.array([tip + (-.3, 0, -.45), top + (.4, 0, -1.2), c + (wheel * .5, -1.3, wheel * .55), (3.2, -2., 4.2), (-5.8, 2.6, 4.6)]); k = Works(1); k.pole([(3.2, -2., 1.), (-5.8, 2.6, 1.)], [(3.2, -2., 4.4), (-5.8, 2.6, 4.8)], .05, GPBAMB, m=6, kind="bamboo"); gp_under(root or ob, k.done(name + " lamp poles")); gp_lamps(name + " lamps", L, "plain", 1.5, 150. * lit, root or ob, seed)
    return ob, end
# A windlass at the edge of a floor, a gallows arm over the drop and a basket on its rope. Origin at the edge, the arm reaches to -y; drop is how far down the basket hangs.
def gp_hoist(name, drop=12., load="tiles", seed=0, lit=1., root=None):
    w = Works(seed); r = w.r; [w.pole((x, .9, 0), (x, -.1, 3.5), .085, GPCEDAR, .07, 8, kind="bark") for x in (-.95, .95)]; [w.pole((x * .97, 1.9, 0), (x, .1, 3.1), .06, GPCEDAR, m=7, kind="bark") for x in (-.95, .95)]; w.pole((-1.3, -.08, 3.4), (1.3, -.08, 3.4), .08, GPCEDAR, m=8, kind="bark"); w.pole((0, 1.7, 3.05), (0, -1.75, 3.75), .1, GPCEDAR, .08, 9, kind="bark"); gp_lash(w, [(-.95, -.08, 3.42), (.95, -.08, 3.42), (0, -.08, 3.46)], .16); w.pole((0, 1.6, 3.05), (0, 1.9, .1), .025, ROPE, m=6, kind="rope")
    c = np.array((0, .95, .95)); w.pole(c - (1.25, 0, 0), c + (1.25, 0, 0), .14, "#8a6240", m=14, kind="wood"); t = np.linspace(0, 8, 110); w.path(c + np.column_stack([-.3 + t * .06, .16 * np.cos(t * math.tau), .16 * np.sin(t * math.tau)]), .024, ROPE, 6); [w.beam(c + (s * 1.15, 0, 0) - np.array((0, math.cos(b), math.sin(b))) * .62, c + (s * 1.15, 0, 0) + np.array((0, math.cos(b), math.sin(b))) * .62, .06, .07, "#a57f52", kind="wood") for s in (-1, 1) for b in (.4, 1.97)]; [w.beam((s * .98, .95, 0), (s * .98, .95, 1.1), .14, .16, "#7a5232", kind="wood") for s in (-1, 1)]
    tip = np.array((0, -1.6, 3.55)); add(w, "gp_block", tip + (0, 0, .08), math.pi / 2, 1.1); w.pole(c + (0, -.16, .05), tip + (0, .12, -.25), .024, ROPE, m=6, kind="rope"); ob = w.done(name); root and gp_under(root, ob); q = Works(seed + 2); e = np.array((0, 0, -drop - 3.)); q.pole((0, -.12, -.25), e + (0, 0, 1.5), .024, ROPE, m=6, kind="rope")
    if load == "tiles": weave(q, e, [(.4, 0), (.55, .25), (.6, .6)], GPBAMB); [add(q, "gp_pans", e + (0, y, .12), .1, .75, i) for i, y in enumerate((-.2, .2))]
    elif load == "clay": add(q, "gp_claytub", e, .4, 1.2)
    elif load == "wood": [q.beam(e + (x, 0, z), e + (x + .05, .1, z + 3.4), .16, .18, GPRAW, kind="fresh") for x, z in ((-.12, -1.2), (.1, -1.), (0, -1.4))]
    else: add(q, "crate", e, .3, 1.5); add(q, "basket", e + (0, 0, .5), 0., 1.2)
    m = (0, 0, 1.5) if load != "wood" else (0, 0, 2.2); q.pole([e + m] * 4, [e + (.55 * math.cos(b), .55 * math.sin(b), .6) for b in np.arange(4) * 1.571 + .5] if load != "wood" else [e + (x, y, 1.4) for x in (-.15, .15) for y in (-.1, .15)], .014, ROPE, m=5, kind="rope"); o = q.done(name + " basket"); o.location = tip; gp_under(root or ob, o); v = o.driver_add("rotation_euler", 1).driver; v.expression = f".02*sin(frame/{23 + seed % 9}+{seed})"
    if lit: gp_lamps(name + " lamp", [(1.05, -.1, 3.2)], "plain", 1.2, 90. * lit, root or ob, seed)
    return ob


# ================================================================ cloth that the wind moves: banners, awnings, curtains, all of a site in one object
class GpCloth(Works):
    """A heap of sheets and lettering that ripples as one. fly gives each new part how loose it is, the way it moves and its own rhythm."""
    def __init__(s, seed=3): super().__init__(seed); s.meta, s.seen = [], 0
    def fly(s, loose, side, beat):
        V = np.concatenate(s.v[s.seen:]); s.seen = len(s.v); l = loose(V) if callable(loose) else np.full(len(V), float(loose)); s.meta.append(np.column_stack([l, np.tile(np.asarray(side, float), (len(V), 1)), np.full(len(V), beat)]))
    def up(s, name, root=None):
        if not s.v: return None
        o = s.done(name); m = np.concatenate(s.meta); tag(o, "loose", m[:, 0]); tag(o, "side", m[:, 1:4], "FLOAT_VECTOR"); tag(o, "beat", m[:, 4]); n = o.modifiers.new("Wind", "NODES"); n.node_group = gp_once("wind", gp_wind); root and gp_under(root, o); return o
def gp_wind():
    g = Geo("Gp wind"); T, l, b, p = g.T, g.at("loose"), g.at("beat"), g.pos; x = p.split(); ph = x[0] * .9 + x[1] * .9 + x[2] * .55 + b * 9.; k = ((ph * 1.5 - T * 4.6).sin() * .5 + (ph * 3.1 - T * 7.3 + b * 3.).sin() * .22 + (T * 1.3 + b * 7.).sin() * .35) * l; g.move(offset=g.at("side", "FLOAT_VECTOR") * k + vec(g.t, 0., 0., (ph * 2.2 - T * 5.).sin() * .08) * l); g.t.links.new(g.geo, g.o.inputs[0]); return g.t
# A tall banner laced to its pole: at is the foot of the pole, the cloth hangs to the right of it as seen by someone facing yaw. The pole goes into k, the cloth into c.
def gp_nobori(k, c, at, h=6., w=.95, tint="#1f3d78", text="", ink=GPWHITE, yaw=0., seed=0, gap=.35, mark=True):
    r = np.random.default_rng(seed); at = np.asarray(at, float); R = lambda P: gp_turn(P, yaw) + at; T = h + gap + .5; k.pole(at, at + UP * T, .055, GPBAMB, .035, 8, kind="bamboo"); k.pole(R((-.1, 0, T - .25)), R((w + .12, 0, T - .2)), .025, GPBAMB, m=6, kind="bamboo"); k.blob(at + UP * (T + .06), (.12, .12, .16), GPGOLD, kind="gilt"); u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 26)); P = np.stack([.09 + u * w, .03 * np.sin(v * 9 + seed) * u, T - .3 - v * h - .02 * u], -1); a = R(P); n = gp_turn((0, 1., 0), yaw); loose = lambda V: np.clip(((V - at) @ gp_turn((1., 0, 0), yaw)) / w, 0, 1) ** 1.3 * (.12 + .5 * np.clip((at[2] + T - V[:, 2]) / h, 0, 1)) * w
    band = np.where(((v > .035) & (v < .1)) | (v > .955), 1., 0.)[..., None]; col = np.array(C_(tint)) * (1 - band) + np.array(C_(ink)) * band; c.sheet(a, col.reshape(-1, 3), 0., True, "cloth"); m = len(text); s_ = min(w * .82, h * .66 / max(m, 1) / 1.06)
    for i, ch in enumerate(text):
        V, q = glyph(ch); e = np.ptp(V, axis=0).max(); V = V / e * s_ * .92; z = T - .3 - h * .24 - (i + .5) * s_ * 1.12
        for sd in (-1, 1): c._add(R(np.column_stack([.09 + w / 2 + V[:, 0], 0 * V[:, 0] - sd * .012, V[:, 1] + z]))[None], q, ink, 0., False, None, (9., 9., 9.), "cloth")
    if mark: t = np.linspace(0, math.tau, 25); [[c.sheet(R(np.stack([np.column_stack([.09 + w / 2 + q * w * np.cos(t), 0 * t - sd * .013, T - .3 - h * .165 + q * w * np.sin(t)]) for q in (r0, r1)])), ink, 0., False, "cloth") for r0, r1 in ((.29, .35), (.02, .15))] for sd in (-1, 1)]
    c.fly(loose, n, r.uniform(0, 1)); zz = T - .3 - np.linspace(.03, .97, 9) * h; k.pole(np.column_stack([0 * zz - .05, 0 * zz, zz]) @ np.array([(math.cos(yaw), math.sin(yaw), 0), (-math.sin(yaw), math.cos(yaw), 0), (0, 0, 1)]) + at, R(np.column_stack([0 * zz + .1, 0 * zz, zz])), .016, ink, m=5, kind="cloth")
# An awning on four poles, its cloth sagging between them, with a cut fringe along the front. x0..x1 by y0..y1, front edge lower.
def gp_awning(k, c, x0, x1, y0, y1, z0, z1, tint, tint2=None, stripes=8, seed=0, poles=True, fringe=.42, text=""):
    n, m = 17, stripes * 4 + 1; u, v = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n)); bay = np.abs(np.sin(u * math.pi * 2)) * .16 + .22 * np.sin(v * math.pi); z = z1 + (z0 - z1) * v - bay * (.6 + .4 * np.sin(v * math.pi)); P = np.stack([x0 + (x1 - x0) * u, y1 + (y0 - y1) * v, z], -1); s = np.floor(np.minimum(u, .999) * stripes) % 2; col = np.where(s[..., None] > 0, np.array(C_(tint2 or tint)), np.array(C_(tint)))
    for i in range(stripes): j = slice(i * 4, i * 4 + 5); t = (tint2 or tint) if i % 2 else tint; Q = P[:, j]; c.sheet(Q, t, 0., True, "cloth"); E_ = P[-1, j]; w = np.array((1., 1., .82, 1., 1.)); c.sheet(np.stack([E_ - UP * .02, E_ - UP * (fringe * .5), E_ - UP * (fringe * w)[:, None]]) - (0, .02, 0), t, 0., True, "cloth")
    for i, ch in enumerate(text): V, q = glyph(ch); V = V / np.ptp(V, axis=0).max() * fringe * .8; x = (x0 + x1) / 2 + (i - (len(text) - 1) / 2) * fringe * 1.6; c._add(np.column_stack([V[:, 0] + x, 0 * V[:, 0] + y0 - .045, V[:, 1] + z0 - fringe * .52])[None], q, GPWHITE, 0., False, None, (9., 9., 9.), "cloth")
    zz = lambda V: .05 + .16 * np.clip((z0 + .1 - V[:, 2]) / fringe, 0, 1); c.fly(zz, (0, 1., .35), (seed * .37) % 1.)
    if poles: C = [(x, y, z) for x in (x0 + .1, x1 - .1) for y, z in ((y0 + .1, z0), (y1 - .1, z1))]; k.pole([(x, y, 0) for x, y, _ in C], [(x, y, z + .25) for x, y, z in C], .06, GPBAMB, .05, 8, kind="bamboo"); k.pole([(x0 - .2, y0 + .1, z0 - .02), (x0 - .2, y1 - .1, z1 - .02)], [(x1 + .2, y0 + .1, z0 - .02), (x1 + .2, y1 - .1, z1 - .02)], .045, GPBAMB, m=7, kind="bamboo"); gp_lash(k, [(x, y, z) for x, y, z in C], .09)

# ================================================================ the stages: each crew's own floor hung on the outside of the scaffold
def gp_floor(k, w, d, tint="#a07a52", r=None):
    """Boards of uneven length on joists, w wide and d deep, from y = 0 out to -d, with a kerb at the edge."""
    r = r or k.r; y = -.16
    while y > -d - .1:
        x = -w / 2 - r.uniform(0, .5)
        while x < w / 2: L = r.uniform(2.6, 5.4); e = min(x + L, w / 2 + r.uniform(.05, .45)); k.beam((x + .01, y, -.03 + r.uniform(-.008, .012)), (e, y, -.03 + r.uniform(-.008, .012)), .29, .06, np.array(C_(tint)) * r.uniform(.55, 1.25), kind="wood"); x = e + .005 if e < w / 2 else 1e9
        y -= .3
def stage(name, craft="carpenters", w=11., d=7.2, seed=0, lit=1., reach=4.5, root=None):
    """A crew's platform: a boarded floor on cantilevered logs with raking struts, lashed rails, ladder, lamps and banner, and everything that crew works with left lying where they stopped.
    craft: carpenters, tilers, carvers, painters, master, tea, riggers. Origin at the middle of its inner edge, floor at z = 0, it reaches out to -y; the struts come down reach metres. Returns the object."""
    k, c = Works(seed * 3 + 1), GpCloth(seed); r = np.random.default_rng(seed + 40); k.r = r; gp_floor(k, w, d); text, tint = dict(carpenters=GPCREWS[0], tilers=GPCREWS[1], carvers=GPCREWS[2], painters=GPCREWS[3], master=GPCREWS[4], riggers=GPCREWS[5], tea=GPCREWS[6])[craft]; ink = GPWHITE if craft != "riggers" else "#1a1a22"
    J = np.linspace(-w / 2 + .5, w / 2 - .5, 5); k.pole(np.column_stack([J, 0 * J + 3.2, 0 * J - .34]), np.column_stack([J + r.normal(0, .05, 5), 0 * J - d - .45, 0 * J - .3]), .19, GPCEDAR, .15, 10, kind="bark"); Y = np.arange(-.3, -d - .1, -1.15); k.pole(np.column_stack([0 * Y - w / 2 - .35, Y, 0 * Y - .13]), np.column_stack([0 * Y + w / 2 + .35, Y, 0 * Y - .13]), .075, GPCEDAR, .06, 7, kind="bark"); k.pole((-w / 2 - .5, -d * .72, -.62), (w / 2 + .5, -d * .72, -.62), .17, GPCEDAR, .15, 9, kind="bark"); q = J[::2] if w < 9 else J; k.pole(np.column_stack([q, 0 * q + .4, 0 * q - reach - .4]), np.column_stack([q, 0 * q - d * .78, 0 * q - .5]), .14, GPCEDAR, .11, 9, kind="bark"); k.pole(np.column_stack([q, 0 * q + .3, 0 * q - reach * .55]), np.column_stack([q, 0 * q - d * .36, 0 * q - reach * .5]), .08, GPCEDAR, m=7, kind="bark"); gp_lash(k, np.concatenate([np.column_stack([q, 0 * q - d * .72, 0 * q - .5]), np.column_stack([q, 0 * q - d * .36, 0 * q - reach * .52])]), .23, 1.57)
    k.pole((-w / 2 - .3, .3, -reach), (w / 2 + .3, .3, -reach), .13, GPCEDAR, m=8, kind="bark"); k.pole([(J[i], 0.35, -reach + .1) for i in (0, 3)], [(J[i + 1], -d * .7, -.75) for i in (0, 3)], .06, GPCEDAR, m=7, kind="bark")
    # rails on three sides with a gap where the hoist comes up
    edge = [((-w / 2 - .1, -.2), (-w / 2 - .1, -d)), ((-w / 2 - .1, -d), (w / 2 + .1, -d)), ((w / 2 + .1, -d), (w / 2 + .1, -.2))]
    for a, b in edge:
        a, b = np.array((*a, 0.)), np.array((*b, 0.)); n = max(int(np.linalg.norm(b - a) / 1.7), 2); t = np.linspace(0, 1, n + 1)[:, None]; P = a + (b - a) * t; k.pole(P - UP * .45, P + UP * r.uniform(1.12, 1.3, (n + 1, 1)) + r.normal(0, .02, P.shape), .055, GPCEDAR, .045, 7, kind="bark"); u = (b - a) / np.linalg.norm(b - a); [k.pole(a - u * .4 + UP * (z + r.normal(0, .02)), b + u * .4 + UP * (z + r.normal(0, .02)), .042, GPBAMB, .034, 7, kind="bamboo") for z in (.58, 1.05)]; gp_lash(k, np.concatenate([P + UP * z for z in (.58, 1.05)]), .075, math.atan2(u[1], u[0])); k.beam(a - UP * .0 + UP * .1, b + UP * .1, .05, .2, "#8a6446", kind="wood")
    L = GPCRAFTS[craft](k, c, r, w, d) or []; gp_nobori(k, c, (-w / 2 - .25, -d + .1, -.4), 5.6, .95, tint, text, ink, 0., seed, 1.4); gp_nobori(k, c, (w / 2 + .3, -d + .3, -.4), 4.8, .85, tint, text, ink, .2, seed + 5, 1.2, r.random() < .5)
    ob = k.done(name); root and gp_under(root, ob); c.up(name + " cloth", root or ob); L = np.array(L, float)
    if lit and len(L):
        q = Works(seed); H = L[L[:, 2] < 2.95]; hung = L[L[:, 2] >= 2.95]
        for p in H: s = 1 if p[0] < 0 else -1; q.pole((p[0] - .35 * s, p[1], 0), (p[0] - .35 * s, p[1], p[2] + .3), .04, GPCEDAR, .032, 7, kind="bark"); q.pole((p[0] - .5 * s, p[1], p[2] + .17), (p[0] + .12 * s, p[1], p[2] + .2), .024, GPBAMB, m=6, kind="bamboo"); q.pole(p + UP * .19, p, .008, "#2a2320", m=4, kind="rope")
        len(hung) and q.pole(hung + UP * .35, hung, .008, "#2a2320", m=4, kind="rope"); gp_under(root or ob, q.done(name + " lamp poles")); gp_lamps(name + " lamps", L, "tea" if craft == "tea" else "amber" if craft in ("carpenters", "master", "carvers") else "plain", 1.12, 85. * lit, root or ob, seed)
    return ob
def gp_carpenters(k, c, r, w, d):
    add(k, "gp_halfcut", (-.6, -d + 1.5, 0), .1); add(k, "gp_hewn", (.9, -d * .5, 0), -.05); add(k, "gp_planing", (-w * .28, -d * .36, 0), 1.35); add(k, "gp_parts", (w * .3, -d + 1.5, 0), .5); add(k, "gp_toolchest", (-w * .42, -d + 1.3, 0), 1.1); add(k, "gp_plumb", (w * .42, -d * .52, 0), .3); gp_stock(k, (1.6, -1.1, 0), 5.6, 6, 4, .26, .24, seed=2); add(k, "gp_scarf", (-3.1, -.8, 0), 0.); add(k, "gp_curlheap", (-w * .12, -d * .62, 0), 1.); add(k, "gp_curlheap", (w * .16, -d + .6, 0), 2., .8); add(k, "gp_horse", (w * .43, -d * .25, 0), 1.4); gp_chips(k, (0, -d * .5, 0), 260, 3.4, GPSHAVE, .07, 5)
    for i in range(4): gp_blade(k, .5, .15, 20, .36, (-w / 2 + .1, -1.2 - .5 * i, 1.04), math.pi / 2, 1.45)
    add(k, "bucket", (w * .22, -d * .3, 0)); add(k, "gp_stool", (-w * .2, -d + .9, 0)); return [(-w * .4, -d + .6, 2.2), (w * .12, -d + .4, 2.35), (w * .44, -d + .5, 2.2), (-w * .2, -d * .45, 2.5), (w * .33, -d * .4, 2.3)]
def gp_tilers(k, c, r, w, d):
    for i in range(4):
        for j in range(3): [add(k, "gp_pans", (-w * .4 + i * .92, -.7 - j * .86, z), r.normal(0, .04), 1., int(r.integers(0, 3))) for z in (0, .36, .72)[: 3 - (i + j) % 3]]
    [add(k, "gp_covers", (w * .02 + (i % 3) * 1.15, -d + 1. + (i // 3) * .75, 0), r.normal(0, .05), 1., i % 3) for i in range(5)]; add(k, "gp_discs", (w * .3, -d * .4, 0), -.2, 1.2); add(k, "gp_discs", (w * .3, -d * .4 + .45, 0), -.25, 1.2, 1); add(k, "gp_claytub", (-w * .1, -d * .55, 0), .4); add(k, "gp_claytub", (-w * .2, -d * .66, 0), 2.); gp_heap(k, (-w * .32, -d + 1.5, 0), .95, .62, "#7d5a3c", seed=3); k.box((-w * .32, -d + 1.5, .005), (2.4, 2., .01), "#a88d58", .2, kind="straw"); k.pole((-w * .32 + .2, -d + 1.3, .35), (-w * .32 + 1.1, -d + .8, 1.35), .02, GPBAMB, m=7, kind="bamboo"); add(k, "gp_carry", (w * .42, -d * .3, 0), .5); add(k, "gp_carry", (w * .42, -d * .3 + 1., 0), .3, 1., 1); add(k, "gp_butt", (w * .42, -d * .72, 0)); add(k, "bucket", (w * .34, -d * .75, 0)); add(k, "bucket", (-w * .05, -d * .72, 0), 1.)
    oni(k, (w * .13, -d * .36, .02), -math.pi / 2, .95, "#39444f"); oni(k, (w * .02, -d * .33, .02), -math.pi / 2 + .2, .95, "#39444f"); f = Works(2); [f.beam((x, 0, 0), (x, 0, 1.6), .07, .09, OLD, kind="wood") for x in (-1., 1.)]; f.box((0, .02, .8), (2.1, .03, 1.5), "#8a6a45", kind="planks"); th = np.linspace(math.pi, 0, 7); [f.sheet(np.stack([np.column_stack([-.82 + i * .27 + .075 * np.cos(th), -.02 - .08 * np.sin(th), 0 * th + z]) for z in (.06 + .3 * j, .4 + .3 * j)]), np.array(C_("#3f4a55")) * r.uniform(.7, 1.3), 0., True, "tile") for i in range(7) for j in range(4 if i < 4 else 6 - i)]; k.put(f, (w * .22, -.9, .02), 0., 1., 0., -.5); k.pole([(w * .22 - .9, .2, 0), (w * .22 + .9, .2, 0)], [(w * .22 - .9, -.2, 1.3), (w * .22 + .9, -.2, 1.3)], .035, GPBAMB, m=6, kind="bamboo"); return [(-w * .42, -d + .5, 2.2), (w * .1, -d * .5, 2.4), (w * .44, -d + .5, 2.2), (-w * .18, -d * .4, 2.5)]
def gp_carvers(k, c, r, w, d):
    add(k, "gp_beast", (-.4, -d + 1.9, 0), -.5, 1.15); add(k, "gp_sketch", (-w * .36, -d * .42, 0), .35, 1.1); add(k, "gp_chisels", (1.6, -d + .9, 0), .2); h = Works(3); gp_dragon(h, GPRAW, GPRAW, GPRAW, "fresh"); [(k.put(h, (x, y, 1.12), a, 1.1), k.beam((x, y, 0), (x, y, .9), .3, .3, OLD, kind="wood"), k.beam((x - .4, y, .06), (x + .4, y, .06), .3, .12, OLD, kind="wood")) for x, y, a in ((w * .34, -d * .45, -1.9), (w * .2, -d * .28, -1.4))]; [k.beam((w * .42 - 1.1 * (i % 2), -1.2 - .62 * j, .24 + .5 * i), (w * .42 + 1.2 - 1.1 * (i % 2), -1.2 - .62 * j, .24 + .5 * i), .5, .46, GPRAW, kind="fresh") for i in range(2) for j in range(3 - i)]
    f = Works(4); f.box((0, 0, .6), (2.6, .06, .95), GPRAW, kind="fresh"); [gp_curl(f, (x, -.05, .6 + z), (e, 0, q * .5), (0, 0, q), .6, .045, GPRAW, 1.25, "fresh", 7, 18) for x in (-.65, .65) for e in (-1, 1) for z, q in ((-.1, 1), (.1, -1))]; k.put(f, (-w * .05, -.75, .05), .05, 1., 0., -.22); add(k, "gp_mallet", (.8, -d + 1.1, 0), 2.); gp_chips(k, (0, -d * .55, 0), 420, 2.9, "#dcb882", .09, 11); add(k, "gp_stool", (-1.9, -d + 1., 0)); add(k, "gp_stool", (w * .25, -d * .62, 0)); add(k, "chest", (-w * .42, -.6, 0), 0., 1.1); add(k, "brazier", (-w * .2, -d * .3, 0)); add(k, "gp_curlheap", (w * .1, -d * .5, 0), 1.); return [(-1.6, -d + .7, 1.9), (1.9, -d + 1.9, 2.1), (-w * .42, -d * .5, 2.3), (w * .44, -d + .6, 2.2), (w * .1, -d * .3, 2.4)]
def gp_painters(k, c, r, w, d):
    add(k, "gp_ends", (-w * .22, -.8, 0), 0., 1.15); add(k, "gp_ends", (w * .24, -d * .32, 0), -.35, 1., 1); add(k, "gp_panel", (-.4, -d + 1.7, 0), .08, 1.1); add(k, "gp_pots", (-w * .32, -d + 1.2, 0), .4); add(k, "gp_pots", (w * .2, -d + .9, 0), -.3, 1., 1); add(k, "gp_pigments", (w * .1, -d * .5, 0), .2, 1.2); [add(k, "gp_horse", (w * .36, -d + 1. + 1.5 * i, 0), math.pi / 2, 1.) for i in range(2)]; f = Works(5); gp_arm(f, 1.1, 1.1, .44, .3, GPRED, ends=GPGOLD); k.put(f, [(w * .36 - .2, -d + 1.75, .8), (w * .36 + .2, -d + 1.75, .8)], math.pi / 2); add(k, "gp_stool", (w * .24, -d + 1.6, 0)); add(k, "bucket", (-w * .12, -d + .8, 0)); add(k, "gp_jar", (-w * .43, -d * .55, 0)); [k.blob((*p, .003), (*(r.uniform(.05, .2, 2)), .004), GPPIG[int(r.integers(0, 9))], kind="lacquer") for p in np.column_stack([r.uniform(-w * .4, w * .4, 40), r.uniform(-d + .4, -.6, 40)])]
    for i, x in enumerate(np.linspace(-w * .42, w * .42, 9)): a = GPPIG[(i * 4 + 1) % 9]; P = np.stack([np.column_stack([x + np.array((-.2, 0, .2)), np.full(3, -d * .5), np.full(3, 2.75 - v * 1.1) - .02 * np.array((0, 1, 0))]) for v in np.linspace(0, 1, 6)]); i % 3 == 2 or c.sheet(P, a, 0., True, "cloth"); i % 3 == 2 or c.fly(lambda V: .16 * np.clip(2.75 - V[:, 2], 0, 1), (0, 1., 0), r.random())
    k.pole((-w * .5, -d * .5, 2.78), (w * .5, -d * .5, 2.78), .03, GPBAMB, m=6, kind="bamboo"); k.pole([(x, -d * .5, 0) for x in (-w * .47, w * .47)], [(x, -d * .5, 2.95) for x in (-w * .47, w * .47)], .05, GPCEDAR, m=7, kind="bark"); return [(-w * .42, -d + .5, 2.2), (w * .06, -d + .5, 2.2), (w * .45, -d + .4, 2.2), (-w * .1, -d * .4, 2.35), (w * .4, -d * .5, 2.4)]
def gp_master(k, c, r, w, d):
    add(k, "gp_plans", (-.7, -d + 2.3, 0), .06, 1.1); add(k, "gp_duty", (-w * .28, -.55, 0), .0, 1.1); gp_awning(k, c, -w * .44, w * .3, -d + .5, -.3, 3.1, 4.1, "#54286b", "#d9cfb8", 8, 3, text="棟梁"); add(k, "gp_jar", (1.6, -d + 1.8, 0), 0., 1.3); add(k, "gp_jar", (-2.9, -d + 1.5, 0), 1., 1.2, 1); [add(k, "gp_stool", p, 0., 1.1) for p in ((-1.3, -d + 1.1, 0), (.2, -d + 1.05, 0), (.6, -d + 3.4, 0))]; k.box((w * .37, -d * .45, .36), (1.5, 1.5, .72), "#7a4a2c", kind="planks"); m = Works(1); gp_small(m, gp_plan(40., 23., 9, 9, 8.4, 6., 9.5, 5., 4.4)); k.put(m, (w * .37, -d * .45, .72), .0, .0135); add(k, "chest", (w * .1, -.7, 0), .1, 1.2); add(k, "gp_ropes", (w * .33, -.6, 0), 0., .9) if False else None; add(k, "table", (-w * .36, -d * .5, 0), 1.5); add(k, "cushion", (-w * .36 + .8, -d * .5, 0), .2); k.pole([(w * .3 + .08 * i, -.4, 0) for i in range(5)], [(w * .3 + .3 * i - .4, -.05, 2.6 + .2 * (i % 2)) for i in range(5)], .02, GPRED, m=6, kind="lacquer"); return [(-1.9, -d + 1.7, 3.0), (.6, -d + 1.7, 3.0), (-.8, -d + 3.4, 3.35), (w * .44, -d + .5, 2.3), (-w * .47, -d + .5, 2.1), (w * .37, -d * .24, 2.6)]
def gp_teacrew(k, c, r, w, d):
    add(k, "gp_stove", (-w * .24, -1.4, 0), .1, 1.15); add(k, "gp_butt", (-w * .42, -1.1, 0)); add(k, "bench", (w * .12, -d + 1.5, 0), .05); add(k, "bench", (w * .3, -d * .42, 0), math.pi / 2 + .1, 1., 1); add(k, "bench", (-w * .24, -d + 1.4, 0), -.1, 1., 2); add(k, "gp_rice", (w * .12, -d + 1.5, .45), .2, .9); add(k, "gp_rice", (-w * .3, -d * .45, .33), .2, .9); add(k, "table", (-w * .3, -d * .45, 0), .2); [add(k, n, (w * .06 + .62 * i, -.6, 0), .3 * i, 1.15) for i, n in enumerate(("persimmons", "cabbages", "chestnuts", "radishes"))]; [add(k, "bale", (w * .36, -.6 - .45 * (i % 2), .36 * (i // 2)), 0.) for i in range(3)]; gp_awning(k, c, -w * .46, w * .02, -d * .52, -.15, 2.75, 3.5, "#c96a2c", "#e6dcc2", 6, 5, text="茶"); [k.pole(np.column_stack([-w * .44 + r.uniform(0, .5, 5), np.full(5, -.3 - .12 * j), np.full(5, .06 + .11 * j)]), np.column_stack([-w * .44 + r.uniform(.7, .9, 5), np.full(5, -.3 - .12 * j), np.full(5, .06 + .11 * j)]), .05, "#5a4030", m=7, kind="bark") for j in range(4)]
    x = np.linspace(w * .06, w * .46, 7); k.path(sag((w * .04, -.25, 2.6), (w * .48, -.25, 2.6), .12, 12), .012, ROPE, 5); [k.blob(np.column_stack([np.full(6, a), np.full(6, -.25), 2.42 - .13 * np.arange(6)]), .1, "#d8601c", kind="glaze") for a in x[::2]]; k.path([(x[0], -.25, 2.5), (x[0], -.25, 1.8)], .006, ROPE, 4); [k.path([(a, -.25, 2.52), (a, -.25, 1.75)], .006, ROPE, 4) for a in x[2::2]]; return [(-w * .36, -d * .5, 2.5), (-w * .1, -d * .5, 2.5), (w * .2, -d + .6, 2.2), (w * .45, -d * .5, 2.2), (-w * .42, -d + .6, 2.2)]
def gp_riggers(k, c, r, w, d):
    add(k, "gp_ropes", (-w * .28, -.8, 0), 0., 1.15); add(k, "gp_ropes", (w * .3, -d * .35, 0), -.9, 1., 1); [add(k, "coil", (r.uniform(-w * .4, w * .4), r.uniform(-d + .8, -d * .4), 0), r.uniform(0, 6), r.uniform(1.2, 2.), int(r.integers(0, 3))) for _ in range(7)]; [add(k, "gp_block", (x, y, .16), a, 1.4, 0, 1.5) for x, y, a in ((-.6, -d + 1.2, .3), (.4, -d + 1.5, 1.7), (w * .3, -d + 1.1, .8))]; gp_stock(k, (.6, -1., 0), 5., 5, 3, .2, .2, seed=4); add(k, "gp_sledge", (.2, -d * .52, 0), .06, .85); add(k, "barrel", (w * .43, -d + 1., 0)); add(k, "crate", (-w * .42, -d + 1., 0), .3, 1.4); add(k, "bucket", (-w * .36, -d * .5, 0)); add(k, "brazier", (w * .42, -d * .6, 0)); return [(-w * .42, -d + .5, 2.2), (0, -d + .5, 2.2), (w * .43, -d + .5, 2.2), (-w * .1, -d * .3, 2.6)]
GPCRAFTS = dict(carpenters=gp_carpenters, tilers=gp_tilers, carvers=gp_carvers, painters=gp_painters, master=gp_master, tea=gp_teacrew, riggers=gp_riggers)


# ================================================================ the tower seen from far away, or as a model on a table: under 60 thousand faces, one mesh
def gp_small(k, log, tile="#323b46", red=GPRED, dark=GPDARK, white="#d8cfba", glow=2.4, base=True, spire=True):
    r = k.r; u = np.linspace(-1, 1, 25)
    if base: h = log[0]["half"] + 7.4; z = log[0]["z"]; [k.sheet(gp_turn(np.array([[(-h - 2.4, -h - 2.4, -2.), (h + 2.4, -h - 2.4, -2.)], [(-h, -h, z - .5), (h, -h, z - .5)]]), s * math.pi / 2), "#6f695e", 0., False, "stone") for s in range(4)]; k.box((0, 0, z - .25), (2 * h + .6, 2 * h + .6, .5), "#8d8576", kind="stone")
    for f in log:
        h, K, z, zt, W, n = (f[q] for q in ("half", "k", "z", "top", "eave", "n")); S, half, top, Wt = gp_slope(f); X = np.linspace(-h, h, n + 1); C = (X[1:] + X[:-1]) / 2; g = X[1] - X[0]
        for s in range(4):
            q = Works(int(r.integers(0, 9999))); v = np.linspace(0, 1, 7)[:, None]; m = 72; t = np.linspace(-1, 1, 2 * m + 1); P = S(t[None] * half(v), v) + UP * (.16 * K * (np.arange(2 * m + 1) % 2))[None, :, None]; q.sheet(P, np.array(C_(tile)) * 1.1, 0., False, "tile"); E_ = P[0]; q.sheet(np.stack([E_ - UP * .55 * K, E_]), GPGOLD, 0., False, "gilt"); R = np.array((h, f["hg"], W)); zz = np.array((zt + 3.3 * K, f["zg"], f["ze"] - .5 * K)); U = np.stack([gp_hang(f, u * a, a, b) for a, b in zip(R, zz)]); q.sheet(U[:, ::-1], "#7d3a22", 0., False, "planks"); p = np.linspace(-1, 1, 41); A, B = gp_hang(f, p * h, h, zz[0] - .15), gp_hang(f, p * W * .99, W * .99, zz[2] - .1); q.beam(A, B, .28 * K, .3 * K, red, kind="lacquer"); q.beam(B, B + (B - A) * .004, .3 * K, .3 * K, GPWHITE, kind="plaster")
            L = S(half(v[:, 0]), v[:, 0]) + UP * .3 * K; q.beam(L[:-1], L[1:], .62 * K, .8 * K, np.array(C_(tile)) * .85, kind="tile"); q.beam(L[0], L[0] + np.array((.8, -.8, .7)) * K, .5 * K, .6 * K, GPGOLD, kind="gilt")
            for j, a in enumerate((1.1, 2.2, 3.3)): c = np.linspace(-h - a * K * .9, h + a * K * .9, 2 * n + 1); q.box(np.column_stack([c, 0 * c - h - a * .55 * K, 0 * c + zt + (.55 + .95 * j) * K]), (1.5 * K, a * 1.1 * K, .55 * K), red, kind="lacquer")
            q.pole(np.column_stack([X, 0 * X - h, 0 * X + z])[:-1], np.column_stack([X, 0 * X - h, 0 * X + zt])[:-1], .42 * K, red, m=6, kind="lacquer"); lit = np.where(r.random(n) < .85, r.uniform(.5, 1.2, n), .1) * glow; q.box(np.column_stack([C, 0 * C - h + .15, 0 * C + z + (zt - z) * .46]), (g - .9 * K, .1, (zt - z) * .4), "#ffae58", 0., lit, "paper"); q.box(np.column_stack([C, 0 * C - h + .15, 0 * C + z + (zt - z) * .76]), (g - .9 * K, .1, (zt - z) * .12), "#ff9a40", 0., lit * .5, "paper"); q.box([(0, -h + .3, z + (zt - z) * .13), (0, -h + .3, z + (zt - z) * .69), (0, -h, zt - .9 * K)], [(2 * h, .2, (zt - z) * .26), (2 * h, .2, (zt - z) * .06), (2 * h, .5 * K, .8 * K)], np.array([C_(white), C_(red), C_("#16382e")]), kind="lacquer"); b = C[:, None] + np.linspace(-.3, .3, 4) * g; b = b.ravel(); q.beam(np.column_stack([b, 0 * b - h + .05, 0 * b + z + (zt - z) * .26]), np.column_stack([b, 0 * b - h + .05, 0 * b + z + (zt - z) * .66]), .12, .12, GPLEAF, kind="lacquer")
            D = h + f["deck"]; q.box((0, -D + f["deck"] / 2, z - .15), (2 * D, f["deck"], .3), dark, kind="wood"); q.beam([(-D - .6, -D + .1, z + a) for a in (.5, 1.1)], [(D + .6, -D + .1, z + a) for a in (.5, 1.1)], .13, .13, red, kind="lacquer"); c = np.linspace(-D, D, 12); q.beam(np.column_stack([c, 0 * c - D + .1, 0 * c + z]), np.column_stack([c, 0 * c - D + .1, 0 * c + z + 1.2]), .14, .14, red, kind="lacquer"); k.put(q, (0, 0, 0), s * math.pi / 2)
    if spire: z = log[-1]["ze"] + log[-1]["rise"]; k.box((0, 0, z + .6), (4.2, 4.2, 2.4), "#b98a3c", kind="metal"); k.pole((0, 0, z), (0, 0, z + 31), .5, "#b98a3c", .2, 8, kind="metal"); [k.turned([(a * .5, 0), (a, .1), (a, .6), (a * .5, .7)], (0, 0, z + 7 + 1.95 * i), "#b98a3c", 14, kind="metal") for i, a in enumerate(np.linspace(2.45, 1.4, 9))]; k.turned([(0, 30.6), (.8, 31.6), (.5, 32.8), (0, 34)], (0, 0, z), "#e0ac46", 10, kind="gilt")
def finished(name, w0=40., w1=23., floors=9, tall0=8.4, tall1=6., over=9.5, seed=0, far=False, glow=2.4, tile="#323b46", base=5., bay=4.4, lit=1., spire=1.):
    """The same tower on the day it is done, with its bronze spire. far=True gives one light mesh for a distant ridge. Returns the object and the record of its storeys."""
    if not far: return pagoda(name, w0, w1, floors, floors, tall0, tall1, over, seed, spire, glow, tile, base=base, bay=bay, lit=lit)
    log = gp_plan(w0, w1, floors, floors, tall0, tall1, over, base, bay); k = Works(seed); gp_small(k, log, tile, glow=glow, base=bool(base)); return k.done(name), log


# ================================================================ everything together
# A braced timber pier with a deck on top at z = 0 and legs going down h; w along x, d along y.
def gp_pier(k, w, d, h, tint=GPRAW, step=5.2):
    C = [(x, y) for x in (-w / 2 + .5, w / 2 - .5) for y in (-d / 2 + .5, d / 2 - .5)]; k.beam([(x, y, -h) for x, y in C], [(x, y, -.3) for x, y in C], .46, .46, tint, kind="fresh"); n = max(int(round(h / step)), 1); Z = -.62 - np.arange(n + 1) * (h - .62) / n; q = list(zip((0, 1, 3, 2), (1, 3, 2, 0)))
    for z in Z[:-1]: k.beam([(*C[a], z) for a, b in q], [(*C[b], z) for a, b in q], .3, .38, tint, kind="fresh")
    for z0, z1 in zip(Z[:-1], Z[1:]): o = [np.array((C[a][0] + C[b][0], C[a][1] + C[b][1], 0.)) for a, b in q]; o = [v / (np.linalg.norm(v) + 1e-9) * .28 for v in o]; k.beam([np.array((*C[a], z0)) + v for (a, b), v in zip(q, o)], [np.array((*C[b], z1)) + v for (a, b), v in zip(q, o)], .14, .22, tint, kind="fresh"); k.beam([np.array((*C[b], z0)) - v for (a, b), v in zip(q, o)], [np.array((*C[a], z1)) - v for (a, b), v in zip(q, o)], .14, .22, tint, kind="fresh")
    f = Works(3); gp_floor(f, w + 1.4, d + 1.4); k.put(f, (0, d / 2 + .7, 0)); X = np.arange(-w / 2, w / 2 + .1, 1.2); k.beam(np.column_stack([X, 0 * X - d / 2 - .7, 0 * X - .2]), np.column_stack([X, 0 * X + d / 2 + .7, 0 * X - .2]), .16, .26, tint, kind="fresh")
# A painters' cradle on four ropes: at is the middle of its floor, the ropes go up h, its long side runs along x.
def gp_cradle(k, at, h, yaw=0., seed=0):
    f = Works(seed); r = f.r; f.beam([(-1.9, y, 0) for y in (-.32, 0, .32)], [(1.9, y, 0) for y in (-.32, 0, .32)], .29, .05, "#a57f52", kind="wood"); f.pole([(x, -.65, -.07) for x in (-1.6, 1.6)], [(x, .65, -.07) for x in (-1.6, 1.6)], .05, GPCEDAR, m=7, kind="bark"); f.pole([(-1.9, y, .95) for y in (-.52, .52)], [(1.9, y, .95) for y in (-.52, .52)], .032, GPBAMB, m=6, kind="bamboo"); f.pole([(x, y, -.05) for x in (-1.6, 1.6) for y in (-.52, .52)], [(x * .98, y * .5, h) for x in (-1.6, 1.6) for y in (-.52, .52)], .018, ROPE, m=5, kind="rope"); add(f, "gp_pots", (-.5, 0, .03), .1, .9); add(f, "bucket", (.8, .1, .03)); f.pole((.2, -.1, .06), (1.3, .2, .1), .014, GPBAMB, m=6, kind="bamboo"); f.sheet(np.stack([np.column_stack([np.linspace(-1.3, -.4, 7), 0 * np.linspace(0, 1, 7) - .55 - .03 * np.sin(np.linspace(0, 9, 7)), np.full(7, z)]) for z in (.97, .6, .28)]), "#d8d0bc", 0., True, "cloth"); k.put(f, at, yaw)
# A gangway from the ramp across a roof to a balcony, from A to B, with rails and a sag it has had from the start.
def gp_gangway(k, A, B, wide=1.5, seed=0):
    A, B = np.asarray(A, float), np.asarray(B, float); r = np.random.default_rng(seed); L = np.linalg.norm(B - A); P = sag(A, B, -.35, max(int(L / .31), 4)); d = (B - A) / L; s = np.cross(d, UP); s /= np.linalg.norm(s); k.beam(P - s * wide / 2, P + s * (wide / 2 + r.uniform(0, .14, (len(P), 1))), .295, .06, np.array(C_("#9a7550")) * r.uniform(.6, 1.2, (len(P), 1)), kind="wood"); [k.tube(P + s * y - UP * .19, .13, GPCEDAR, 9, kind="bark") for y in (-wide * .36, wide * .36)]; q = P[2::5]
    for e in (-1, 1): o = s * e * wide * .5; k.pole(q + o - UP * .2, q + o + UP * 1.12, .05, GPBAMB, .042, 6, kind="bamboo"); [k.tube(P[::3] + o + UP * z, .036, GPBAMB, 6, kind="bamboo") for z in (.55, 1.04)]; gp_lash(k, np.concatenate([q + o + UP * z for z in (.55, 1.04)]), .07, math.atan2(d[1], d[0]))
def greatwork(name="Great work", seed=0, lit=1., ground=True, **plan):
    """The whole landmark: tower, ramp, scaffold, stages for seven crews, three cranes, hoists, cradles, banners and some 350 lanterns. Stands on z = 0 round the origin, front to -y; it needs level ground 84 m square.
    plan goes to pagoda (w0, built, tile...). Returns the object that carries it all, the storeys, and named places: ramp, stages, loads, top."""
    root, log = pagoda(name, seed=seed, lit=lit, **plan); b = next(i for i, f in enumerate(log) if f["built"] < 1); E_ = gp_line(log); r = np.random.default_rng(seed + 9); z7, z8, z9 = (log[min(b + i, len(log) - 1)]["z"] for i in range(3)); top = log[-1]["top"]; place = {}
    ramp, way = rampway(name + " ramp", log, seed=seed, lit=lit, root=root); place["ramp"] = way; k, c = Works(seed + 3), GpCloth(seed); gap_ = lambda s, x, z: z > z7 + 5.5 and ((s == 0 and x > 5.5) or (s == 1 and x < -5.5))
    w = Works(seed + 1); half = lambda z: float(E_(z)) + .9; [scaffold(w, half, z7 - 3.4, z1, 3.5, 4.5, sides=(s,), seed=seed + s, cover=.86, mats=m, open_=gap_) for s, z1, m in ((0, top - 1, .07), (1, top + 3, .1), (2, top + 6, .16), (3, top + 5, .2))]
    for s in range(4): R = half(z7 - 4) + .3; w.pole([gp_turn((-R - 5, -R - y, z7 - 3.75), s * math.pi / 2) for y in (0, 2.2)], [gp_turn((R + 5, -R - y, z7 - 3.7), s * math.pi / 2) for y in (0, 2.2)], .19, GPCEDAR, .17, 9, kind="bark")
    gp_under(root, w.done(name + " scaffold")); face = lambda s, x, z, out=0.: gp_turn((x, -(half(z) + 2.5 + out), z), s * math.pi / 2)
    # the crews, each on its own stage
    for craft, s, x, z, W_, D_ in (("carpenters", 0, -7.5, z7 + .05, 15., 8.4), ("master", 0, -4., z8 + 2.2, 11.5, 7.), ("tilers", 1, 5., z7 + 1.4, 12., 7.6), ("riggers", 1, 4.5, z8 + 6., 10., 6.4), ("painters", 2, -5., z7 + 1., 12.5, 7.4), ("tea", 2, 6., z8 + 3., 11., 7.), ("carvers", 3, 5.5, z7 + 6.8, 12., 7.8)):
        o = stage(f"{name} {craft}", craft, W_, D_, seed + len(craft), lit, 4.5, root); o.location = face(s, x, z); o.rotation_euler[2] = s * math.pi / 2; place[craft] = tuple(o.location)
    # cranes: one over the open corner with the finished piece of roof, one on the left with beams, one on the ground with a ring of the spire
    a = -math.pi / 4; h0 = top + 1.6; g = Works(5); gp_pier(g, 12.6, 7.4, h0 - z8 + .2); o = g.done(name + " pier"); q = 5.2; o.location = (q, -q, h0); o.rotation_euler[2] = a; gp_under(root, o); C, e = crane(name + " crane 1", 15., 27., 47., 3.6, 27., "corner", seed=seed, lit=lit, f=log[b]); C.location = (q, -q, h0); C.rotation_euler[2] = a; gp_under(root, C); place["roof corner"] = tuple(gp_turn(e, a) + (q, -q, h0))
    zc = z8 + 3.4; g = Works(6); gp_floor(g, 9., 14.4); f = Works(7); f.put(g, (0, 0, 0)); J = np.linspace(-3.6, 3.6, 4); f.pole(np.column_stack([J, 0 * J + 6., 0 * J - .42]), np.column_stack([J, 0 * J - 14.8, 0 * J - .36]), .27, GPCEDAR, .22, 11, kind="bark"); f.pole(np.column_stack([J, 0 * J - .3, 0 * J - 12.5]), np.column_stack([J, 0 * J - 12.2, 0 * J - .7]), .22, GPCEDAR, .18, 10, kind="bark"); f.pole(np.column_stack([J, 0 * J - .1, 0 * J - 7.]), np.column_stack([J, 0 * J - 6.6, 0 * J - .7]), .16, GPCEDAR, m=9, kind="bark"); f.pole([(-4.6, -12, -.75), (-4.6, -6.4, -.75), (-4.4, -6.6, -6.4)], [(4.6, -12, -.75), (4.6, -6.4, -.75), (4.4, -6.6, -6.4)], .18, GPCEDAR, m=9, kind="bark"); gp_lash(f, np.concatenate([np.column_stack([J, 0 * J - 12, 0 * J - .7]), np.column_stack([J, 0 * J - 6.6, 0 * J - 6.4])]), .33, 1.57); add(f, "coil", (3.4, -2., 0), 0., 1.6); add(f, "gp_ropes", (-3., -1., 0), .2); add(f, "crate", (3.3, -12.5, 0), .4, 1.3); add(f, "coil", (-3.5, -12.8, 0), 2., 1.6); o = f.done(name + " crane deck"); o.location = face(3, -8., zc); o.rotation_euler[2] = 1.5 * math.pi; gp_under(root, o)
    C, e = crane(name + " crane 2", 14., 19., 52., 3.4, 21., "beams", seed=seed + 4, lit=lit); p = face(3, -8., zc, 8.4); C.location = p; C.rotation_euler[2] = math.pi; gp_under(root, C); place["beams"] = tuple(gp_turn(e, math.pi) + p)
    if ground: C, e = crane(name + " crane 3", 13., 15., 50., 3.2, 12., "ring", seed=seed + 8, lit=lit, hood=False); C.location = (38., -33., 0); C.rotation_euler[2] = 1.9; gp_under(root, C)
    for i, (s, x, z, drop, load) in enumerate(((0, 12.5, z7 + 1.1, 24., "tiles"), (0, 3.4, z7 + 1.1, 47., "clay"), (1, -10.5, z7 + 1.1, 33., "wood"), (2, 13., z7 + 1.1, 40., "tiles"), (3, 13.5, z8 + 1., 58., "crate"), (3, -1.5, z7 + 1.1, 15., "clay"))): o = gp_hoist(f"{name} hoist {i}", drop, load, seed + i, lit, root); o.location = face(s, x, z); o.rotation_euler[2] = s * math.pi / 2
    # painters' cradles before the finished walls, gangways from the ramp to the balconies it passes
    for i, (s, x) in enumerate(((0, 9.), (0, -11.), (1, 6.), (3, 8.), (2, -9.))): f = log[(b - 1 - i) % b]; y = f["hg"] + .6; h_ = f["zg"] - f["z"] - 3.2; gp_cradle(k, gp_turn((x, -y, f["z"] + 3.2), s * math.pi / 2), h_, s * math.pi / 2, i); f["lamps"] is not None and gp_lamps(f"{name} cradle lamp {i}", gp_turn((x - 1.7, -y, f["z"] + 4.9), s * math.pi / 2), "dot", 1.6, 60. * lit, root) if lit else None
    P, out = way[:, :3], np.column_stack([way[:, 3:], 0 * way[:, 0]])
    for i in range(1, b):
        f = log[i]; j = np.flatnonzero((np.abs(P[:, 2] - f["z"] - .35) < .35) & (np.abs(np.abs(P[:, 0]) - np.abs(P[:, 1])) > 9))
        for m in ([j[0]] if len(j) else []): n_ = np.round(out[m]); A = P[m] - out[m] * 2.05 + UP * .05; B = A - n_ * ((P[m] - out[m] * 2.05) @ n_ - f["half"] - f["deck"] + .3); B[2] = f["z"] + 1.25; gp_gangway(k, A, B, 1.6, i)
    # wind sails, streamers and swags of lamps
    for i, (s, x, z, W_, H_, t) in enumerate(((3, -2., z9 + 4., 9., 7.5, "#cbbd9a"), (2, 4., z9 + 5., 11., 8., "#c9a45a"), (0, -11., z8 + 13.5, 7., 6., "#d8ccb0"), (1, 8., z9 + 3., 8., 6.5, "#b7a88a"))): u, v = np.meshgrid(np.linspace(0, 1, 25), np.linspace(0, 1, 19)); R = lambda q: gp_turn(q, s * math.pi / 2); Y = -(half(z) + 2.75) + 0 * u; c.sheet(R(np.stack([x + (u - .5) * W_, Y - .5 * np.sin(v * math.pi) * np.sin(u * math.pi) - .3 * v, z - v * H_ + .16 * np.sin(u * math.pi * 6) * (1 - v) * .5], -1)), t, 0., True, "cloth"); c.fly(lambda V: .55 * np.clip((z - V[:, 2]) / H_, 0, 1), R((0, -1., 0)), i * .3); k.pole(R((x - W_ / 2 - .5, -(half(z) + 2.7), z + .1)), R((x + W_ / 2 + .5, -(half(z) + 2.7), z + .1)), .06, GPBAMB, m=7, kind="bamboo")
    for i, (s, x, z) in enumerate(((0, -17., z7 + 2), (0, 15., z7 + 2.), (1, 17., z8), (3, 16., z8 + 2.), (2, -16., z8), (0, -15.5, z9 + 1.), (3, -16.5, z9 + 2.))): t, col = GPCREWS[(i * 2 + 1) % 7]; gp_nobori(k, c, face(s, x, z, .3), 7.5, 1.15, col, t, GPWHITE if col != "#d8d2c0" else "#1a1a22", s * math.pi / 2, i, .8)
    gp_under(root, k.done(name + " fittings")); c.up(name + " cloth", root)
    if lit:
        L, Q = [], Works(8)
        for s in range(4):
            for z, m in ((z7 + 5.2, 6), (z8 - .8, 7), (z8 + 7.6, 6), (z9 + 4., 5)): x = np.linspace(-1, 1, m) * (half(z) - 1.) + r.normal(0, .5, m); p = np.array([face(s, v, z, -.05) for v in x if not gap_(s, v, z)]); L.append(p)
        L = np.concatenate(L); Q.pole(L + UP * .4, L, .01, "#2a2320", m=4, kind="rope"); gp_under(root, Q.done(name + " cords")); gp_lamps(name + " scaffold lamps", L, "plain", 1.35, 110. * lit, root, seed); swag = [[face(s, a, za, .5), face(s, b_, zb, .5), 1.6] for s, a, za, b_, zb in ((0, -13., z8 + 8.5, 4.5, z8 + 9.5), (3, -13., z9 + 4., 13., z9 + 4.5), (1, 0., z8 + 9., 14., z8 + 8.))]; o, p = string_of(name + " swags", swag, gp_lit("dot", 26.), 1.7, 1.2, .018, seed=seed); gp_under(root, o, bpy.data.objects[name + " swags rope"])
    place["top"] = (0, 0, top); return root, log, place

