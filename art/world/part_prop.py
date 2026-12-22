
# ================================================================ small things, each modelled once and set down everywhere
KIT, KEPT = {}, {}
def prop(f): KIT[f.__name__.strip("_")] = f; return f
def got(name, seed=0):
    if (name, seed) not in KEPT: k = Works(seed * 7 + 11); KIT[name](k, np.random.default_rng(seed * 13 + 5)); KEPT[name, seed] = k
    return KEPT[name, seed]
def add(k, name, at, yaw=0., size=1., seed=0, tilt=0., roll=0.): k.put(got(name, seed), at, yaw, size, tilt, roll)
def kitcol(name, seeds=3):
    c = bpy.data.collections.get("kit " + name)
    if c is None: c = collection("kit " + name); [got(name, i).done(f"{name}.{i}", c) for i in range(seeds)]
    return c
GLYPH = {}
def glyph(text):
    """Real type as a mesh: triangles cut into quads."""
    if text not in GLYPH:
        import glob; f = next((x for x in glob.glob("/usr/share/fonts/noto-cjk/NotoSerifCJK-B*.ttc")), None) or glob.glob("/usr/share/fonts/noto-cjk/*.ttc")[0]; font = next((x for x in bpy.data.fonts if x.filepath == f), None) or bpy.data.fonts.load(f); c = bpy.data.curves.new("glyph", "FONT"); c.body, c.font, c.resolution_u, c.align_x = text, font, 4, "CENTER"; o = bpy.data.objects.new("glyph", c); bpy.context.scene.collection.objects.link(o); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); m.calc_loop_triangles(); V = np.zeros(len(m.vertices) * 3, "f4"); m.vertices.foreach_get("co", V); V = V.reshape(-1, 3).astype(float); T = np.zeros(len(m.loop_triangles) * 3, "i4"); m.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3); bpy.data.objects.remove(o); bpy.data.curves.remove(c); bpy.data.meshes.remove(m)
        a, b, c_ = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; Q = np.stack([a, (a + b) / 2, b, (b + c_) / 2, c_, (c_ + a) / 2, (a + b + c_) / 3], 1); n = len(T); q = (np.array([(0, 1, 6, 5), (2, 3, 6, 1), (4, 5, 6, 3)])[None] + (np.arange(n) * 7)[:, None, None]).reshape(-1, 4); Q = Q.reshape(-1, 3)[:, :2]; GLYPH[text] = (Q - (Q.min(0) + Q.max(0)) / 2 if len(Q) else Q, q)
    return GLYPH[text]
def write(k, text, at, size, tint="#1a1412", yaw=0., kind="lacquer", bend=0., glow=0., down=True, gap=1.08):
    """Lettering, top to bottom, facing a viewer who looks along +y; bend wraps it round a cylinder of that radius."""
    for i, ch in enumerate(text):
        V, q = glyph(ch); x, z = V[:, 0] * size + (0 if down else (i - (len(text) - 1) / 2) * size * gap), V[:, 1] * size - (i * size * gap if down else 0); y = 0 * x
        if bend: x, y = bend * np.sin(x / bend), -bend * np.cos(x / bend)
        P = np.stack([x * math.cos(yaw) - y * math.sin(yaw), x * math.sin(yaw) + y * math.cos(yaw), z], -1) + np.asarray(at, float); k._add(P[None], q, tint, glow, False, None, (9., 9., 9.), kind)
def ring(k, C, r, thick, tint, m=16, kind=None, sy=1., yaw=0., tilt=0.): a = np.linspace(0, math.tau, m + 1); x, y = r * np.cos(a), r * sy * np.sin(a); P = np.stack([x * math.cos(tilt), y, -x * math.sin(tilt)], -1); k.path(np.stack([P[:, 0] * math.cos(yaw) - P[:, 1] * math.sin(yaw), P[:, 0] * math.sin(yaw) + P[:, 1] * math.cos(yaw), P[:, 2]], -1) + np.asarray(C, float), thick, tint, 5, kind=kind)
def loft(k, rings, tint, m=12, kind="cloth", soft=True, fold=0., n=5, seed=0, glow=0., close=True):
    """A skin over ellipses [(centre, rx, ry)…], creased lengthwise by fold."""
    a = np.linspace(0, math.tau, m + 1); r = np.random.default_rng(seed); f = 1 + fold * sum(np.sin(a * j + r.random() * 7) / (1 + .25 * j) for j in (n, n + 2, n * 2 + 1)); P = np.stack([np.stack([c[0] + rx * np.cos(a) * f, c[1] + ry * np.sin(a) * f, np.full(m + 1, c[2])], -1) for c, rx, ry in rings]); P = np.concatenate([P[:1] * 0 + P[:1].mean(1, keepdims=True), P, P[-1:] * 0 + P[-1:].mean(1, keepdims=True)]) if close else P; k.sheet(P, tint, glow, soft, kind)
def tub(k, at, r0, r1, h, tint=PINE_, hoops=(.2, .8), t=.018, hoop=BAMB, sy=1., fill=None): k.turned([(0, .01), (r0, .01), (r0, 0), (r1, h), (r1 - t, h), (r0 - t, t * 1.5), (0, t * 1.5)], at, tint, 18, 0., sy, "planks"); [ring(k, np.asarray(at, float) + (0, 0, h * q), r0 + (r1 - r0) * q + .006, .009, hoop, 18, "rope", sy) for q in hoops]; (k.turned([(0, h * fill[0]), (r0 + (r1 - r0) * fill[0] - t, h * fill[0])], at, fill[1], 14, 0., sy, "glaze") if fill else None)
def weave(k, at, prof, tint=BAMB, rows=9, m=22, sy=1.):
    """Basketwork: splints wound in and out of upright ribs."""
    p = np.asarray(prof, float); z = np.linspace(p[0, 1], p[-1, 1], rows); R = np.interp(z, p[:, 1], p[:, 0]); a = np.arange(m) / m * math.tau
    for j in range(rows): q = np.arange(m + 1); r = R[j] + .008 * np.where((q + j) % 2, 1, -1); k.path(np.stack([r * np.cos(q / m * math.tau), r * np.sin(q / m * math.tau) * sy, np.full(m + 1, z[j])], -1) + np.asarray(at, float), (p[-1, 1] - p[0, 1]) / rows * .34, tint, 4, kind="bamboo")
    P = np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)) * sy, np.repeat(p[:, 1:], m, 1)], -1) + np.asarray(at, float); [k.path(P[:, i], .006, tint, 4, kind="bamboo") for i in range(0, m, 2)]; k.turned([(0, p[0, 1]), (p[0, 0], p[0, 1])], at, tint, 14, 0., sy, "bamboo"); ring(k, np.asarray(at, float) + (0, 0, p[-1, 1]), p[-1, 0], .014, tint, m, "bamboo", sy)
def strew(r, n, rx, ry=None): a, q = r.uniform(0, math.tau, n), np.sqrt(r.random(n)); return np.stack([q * rx * np.cos(a), q * (ry or rx) * np.sin(a)], -1)
def fishy(k, tint="#9fb3bd", belly="#e6e4da", L=.3):
    f = L; t = np.linspace(0, 1, 9); h = np.interp(t, (0, .12, .35, .7, .9, 1), (.03, .1, .15, .08, .035, .03)) * f; loft(k, [((0, 0, 0), 1, 1)] * 2, tint) if False else None; a = np.linspace(0, math.tau, 11); P = np.stack([np.stack([np.full(11, (.5 - q) * f), .55 * hh * np.cos(a), hh * np.sin(a)], -1) for q, hh in zip(t, h)]); col = np.where(P[..., 2:].repeat(3, 2) > -.02 * f, np.array(C_(tint)), np.array(C_(belly))); k.sheet(P, col.reshape(-1, 3), 0., True, "glaze")
    k.sheet(np.array([[(-.49 * f, 0, .02 * f), (-.49 * f, 0, -.02 * f)], [(-.64 * f, .01, .13 * f), (-.64 * f, -.01, -.13 * f)]]), tint, 0., False, "glaze"); k.sheet(np.array([[(.1 * f, 0, .14 * f), (-.2 * f, 0, .09 * f)], [(.0 * f, 0, .22 * f), (-.24 * f, 0, .13 * f)]]), tint, 0., False, "glaze"); k.blob([(.38 * f, .042 * f, .03 * f), (.38 * f, -.042 * f, .03 * f)], .03 * f, "#0c0c0c")
@prop
def silver(k, r): fishy(k)
@prop
def bream(k, r): fishy(k, "#c9503a", "#f0c9b4", .36)
@prop
def mackerel(k, r): fishy(k, "#2f5a72", "#dfe6e2", .34)
@prop
def bucket(k, r): tub(k, (0, 0, 0), .15, .18, .27, fill=(.72, "#33545a")); k.box([(-.172, 0, .33), (.172, 0, .33)], (.022, .05, .2), PINE_); k.beam((-.2, 0, .42), (.2, 0, .42), .03, .03, PINE_)
@prop
def fishpail(k, r):
    tub(k, (0, 0, 0), .19, .23, .3, fill=(.6, "#27434a")); p = strew(r, 9, .13); [add(k, ("silver", "mackerel", "bream")[int(r.integers(3))], (*q, r.uniform(.24, .34)), r.uniform(0, 6.3), r.uniform(.85, 1.1), 0, r.uniform(-1.3, -.2)) for q in p]
@prop
def fishtray(k, r): k.box((0, 0, .03), (.8, .5, .03), PINE_); k.box([(0, -.25, .07), (0, .25, .07), (-.4, 0, .07), (.4, 0, .07)], [(.8, .02, .1), (.8, .02, .1), (.02, .5, .1), (.02, .5, .1)], PINE_); n = 10; [add(k, ("silver", "bream", "mackerel")[int(r.integers(3))], (-.32 + .072 * i, r.normal(0, .02), .075), math.pi / 2 + r.normal(0, .12), .95, 0, 0., 1.4) for i in range(n)]
@prop
def basket(k, r): weave(k, (0, 0, 0), [(.15, 0), (.21, .12), (.22, .28)])
@prop
def creel(k, r): weave(k, (0, 0, 0), [(.12, 0), (.19, .1), (.16, .24), (.09, .32)], sy=.7); k.path([(-.12, .06, .3), (-.2, .3, .5), (.2, .3, .5), (.12, .06, .3)], .008, ROPE, 5)
def heapof(tint, size, n=26, kind="glaze", stalk=None):
    def make(k, r): weave(k, (0, 0, 0), [(.18, 0), (.26, .1), (.27, .2)]); p = strew(r, n, .21); z = .2 + .1 * (1 - (np.linalg.norm(p, axis=1) / .23) ** 2) + r.uniform(-.02, .02, n); s = np.asarray(size) * r.uniform(.85, 1.15, (n, 1)); k.blob(np.column_stack([p, z]), s, np.array(C_(tint)) * r.uniform(.75, 1.25, (n, 1)), r.uniform(0, 6.3, n), r.normal(0, .3, n), 0., kind); (k.beam(np.column_stack([p, z + s[:, 2] * .45]), np.column_stack([p + r.normal(0, .02, (n, 2)), z + s[:, 2] * .45 + .05]), .02, .006, stalk, kind="bamboo") if stalk else None)
    return make
KIT.update(persimmons=heapof("#e0691c", (.09, .09, .075), stalk="#4d6b2a"), mandarins=heapof("#f08a1c", (.07, .07, .062), 36), cabbages=heapof("#7fa04a", (.17, .17, .15), 9, "cloth"), aubergines=heapof("#3a2352", (.07, .16, .07), 20, stalk="#4d6b2a"), radishes=heapof("#efeadb", (.075, .34, .075), 11, stalk="#5d8433"), chestnuts=heapof("#5e2f16", (.045, .045, .04), 60), dyes=heapof("#2b4c9a", (.13, .13, .1), 14, "cloth"), peaches=heapof("#f0a08c", (.08, .08, .078), 26))
@prop
def crate(k, r): w, d, h = .6, .42, .34; k.box([(0, 0, .02)], (w, d, .025), PINE_); [k.box([(0, s * d / 2, z), ], (w, .02, .085), PINE_) for s in (-1, 1) for z in (.07, .18, .29)]; [k.box([(s * w / 2, 0, z)], (.02, d, .085), PINE_) for s in (-1, 1) for z in (.07, .18, .29)]; k.box([(a * w / 2.12, b * d / 2.18, h / 2) for a in (-1, 1) for b in (-1, 1)], (.045, .045, h), OLD)
@prop
def chest(k, r): k.box((0, 0, .24), (.9, .48, .44), "#5a2c18", kind="lacquer"); k.box((0, 0, .5), (.94, .52, .07), "#5a2c18", kind="lacquer"); k.box([(x, y, .26) for x in (-.44, .44) for y in (-.235, .235)], (.07, .03, .48), IRON); k.box([(0, -.25, .4), (-.2, -.25, .24), (.2, -.25, .24)], [(.14, .02, .16), (.09, .02, .06), (.09, .02, .06)], "#a8803a", kind="metal")
@prop
def barrel(k, r): h = .62; k.turned([(0, 0), (.25, 0), (.29, h * .3), (.3, h * .6), (.27, h), (.24, h), (.24, h - .04), (0, h - .04)], (0, 0, 0), PINE_, 20, kind="planks"); [ring(k, (0, 0, h * q), .28 + .02 * math.sin(q * 3), .013, BAMB, 20, "rope") for q in (.1, .17, .74, .83)]
def cask(mark, tint):
    def make(k, r):
        h = .58; k.turned([(0, 0), (.27, 0), (.3, .06), (.31, h * .5), (.3, h - .06), (.27, h), (0, h)], (0, 0, 0), "#e3d8bb", 22, kind="straw"); [ring(k, (0, 0, h * q), .315, .012, ROPE, 22, "rope") for q in (.1, .16, .84, .9)]; a = np.arange(8) / 8 * math.tau; [k.path([(.3 * math.cos(x), .3 * math.sin(x), h * .9), (.12 * math.cos(x + .5), .12 * math.sin(x + .5), h + .015), (0, 0, h + .02)], .01, ROPE, 5) for x in a]; write(k, mark, (0, 0, h * .52), .3, tint, 0., "lacquer", .318); ring(k, (0, -.02, h * .52), .0, .0, tint, 4) if False else None
    return make
KIT.update(cask=cask("酒", "#1a1412"), cask2=cask("寿", "#a3221a"), cask3=cask("福", "#1a1412"))
@prop
def casks(k, r):
    """Sake casks stacked for a festival."""
    k.box((0, .1, .06), (2.9, .8, .12), OLD); [add(k, ("cask", "cask2", "cask3")[(i + 2 * j) % 3], ((i - (3 - j) / 2) * .66 , .1, .12 + j * .6), r.normal(0, .06)) for j in range(3) for i in range(4 - j)]
@prop
def bale(k, r): R, L = .2, .74; x = np.linspace(-L / 2, L / 2, 13); P = np.stack([np.stack([np.full(15, q), (R + .012 * math.sin(i * 2.4)) * np.cos(np.linspace(0, math.tau, 15)), (R + .012 * math.sin(i * 2.4)) * np.sin(np.linspace(0, math.tau, 15)) + R], -1) for i, q in enumerate(x)]); k.sheet(np.concatenate([P[:1] * 0 + (-L / 2 - .02, 0, R), P, P[-1:] * 0 + (L / 2 + .02, 0, R)]), "#c4ab6c", 0., True, "straw"); [k.path(np.stack([np.full(13, q), (R + .015) * np.cos(np.linspace(0, math.tau, 13)), (R + .015) * np.sin(np.linspace(0, math.tau, 13)) + R], -1), .013, ROPE, 5) for q in (-.27, -.24, 0, .03, .24, .27)]
@prop
def bales(k, r): [add(k, "bale", (r.normal(0, .02), (i - (3 - j) / 2) * .41, j * .35), r.normal(0, .04)) for j in range(4) for i in range(4 - j)]
@prop
def coil(k, r): t = np.linspace(0, 5, 100); a = t * math.tau; R = .2 - .012 * np.sin(t * 9); k.path(np.stack([R * np.cos(a), R * np.sin(a), .02 + t * .035], -1), .02, ROPE, 6); k.path([(.2, 0, .19), (.34, .05, .05), (.46, .2, .02), (.62, .18, .02)], .02, ROPE, 6)
@prop
def net(k, r):
    """A heap of fishing net with its floats and sinkers."""
    n = 26; u = np.linspace(-1, 1, n); X, Y = np.meshgrid(u, u, indexing="ij"); q = np.sqrt(X * X + Y * Y); x = X * .62 + .1 * np.asarray(fbm2(X * 3, Y * 3, 3, 1)); y = Y * .48 + .1 * np.asarray(fbm2(X * 3, Y * 3, 3, 2)); z = np.clip(.36 * np.exp(-q ** 2 * 2.2) + .12 * np.asarray(fbm2(X * 4, Y * 4, 3, 5)), .012, 1); P = np.stack([x, y, z], -1); [k.path(P[i], .0045, "#6b7a63", 3, kind="rope") for i in range(n)]; [k.path(P[:, i], .0045, "#6b7a63", 3, kind="rope") for i in range(n)]; k.sheet(P - (0, 0, .02), "#3f4a3b", 0., True, "rope"); i = r.integers(0, n, (16, 2)); k.blob(P[i[:, 0], i[:, 1]] + (0, 0, .02), (.1, .055, .055), "#a8653a", r.uniform(0, 6, 16), kind="wood")
def netted(k, P, gap=.12, tint="#7a8570", sag_=.0):
    """An open net over a sheet of points."""
    L, H = np.linalg.norm(np.diff(P[0], axis=0), axis=1).sum(), np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1).sum(); Q = finer(P, max(3, int(H / gap)), max(3, int(L / gap))); [k.path(x, .005, tint, 3, kind="rope") for x in Q]; [k.path(Q[:, i], .005, tint, 3, kind="rope") for i in range(Q.shape[1])]
@prop
def rod(k, r):
    """A bamboo fishing rod, cast out over the water: it points along +x."""
    t = np.linspace(0, 1, 14); P = np.stack([3.6 * t, 0 * t, .15 + 1.5 * t - .62 * t ** 2.6], -1); k.path(P, .017, BAMB, 6, r1=.004, kind="bamboo"); k.path([P[-1], P[-1] + (.12, 0, -.7), P[-1] + (.2, 0, -1.55)], .002, "#e8e4d6", 3, kind="rope"); k.blob(P[-1] + (.2, 0, -1.5), (.04, .04, .09), "#d8402a"); k.path(P[:3] + (0, 0, .001), .022, "#2a1a14", 6, kind="rope")
@prop
def oar(k, r): k.path([(0, 0, 0), (1.5, 0, .1), (3.1, 0, 0)], .032, PINE_, 7); k.box((3.7, 0, -.05), (1.35, .17, .035), PINE_); k.pole((-.02, -.12, .02), (-.02, .12, .02), .018, PINE_)
@prop
def anchor(k, r): k.path([(0, 0, 0), (0, 0, .75)], .022, IRON, 6); [k.path([(0, 0, .04), (.13 * math.cos(a), .13 * math.sin(a), .0), (.25 * math.cos(a), .25 * math.sin(a), .1), (.29 * math.cos(a), .29 * math.sin(a), .25)], .02, IRON, 5, r1=.007) for a in (0, 1.57, 3.14, 4.71)]; ring(k, (0, 0, .8), .06, .012, IRON, 10, tilt=1.57)
@prop
def fishtrap(k, r): P = np.stack([np.linspace(-.5, .5, 10)] * 1, -1); R = np.interp(P[:, 0], (-.5, -.3, .3, .5), (.2, .17, .13, .05)); a = np.arange(14) / 14 * math.tau; [k.path(np.stack([P[:, 0], R * math.cos(q), .2 + R * math.sin(q)], -1), .006, BAMB, 4, kind="bamboo") for q in a]; [ring(k, (x, 0, .2), q, .009, BAMB, 14, "bamboo", tilt=math.pi / 2) for x, q in zip(P[:, 0], R)]
@prop
def fishrack(k, r):
    """Split fish and squid drying in the sun."""
    L = 2.6; [k.path([(x, -.5, 0), (x, 0, 1.75)], .03, BAMB, 6) for x in (-L / 2, L / 2)]; [k.path([(x, .5, 0), (x, 0, 1.75)], .03, BAMB, 6) for x in (-L / 2, L / 2)]
    for y, z in ((0, 1.72), (-.22, 1.02), (.22, 1.02)): k.path([(-L / 2 - .15, y, z), (L / 2 + .15, y, z)], .022, BAMB, 6); n = 13; x = np.linspace(-L / 2 + .1, L / 2 - .1, n); [add(k, "silver" if i % 3 else "bream", (x[i], y, z - .2), r.normal(0, .3), .95, 0, math.pi / 2) for i in range(n)]
@prop
def firebasket(k, r):
    """The iron cradle of burning pine that a cormorant boat carries over its bow."""
    [k.path([(.05 * math.cos(a), .05 * math.sin(a), 0), (.2 * math.cos(a), .2 * math.sin(a), .1), (.26 * math.cos(a), .26 * math.sin(a), .34)], .01, IRON, 5) for a in np.arange(10) / 10 * math.tau]; [ring(k, (0, 0, z), q, .011, IRON, 16) for z, q in ((.1, .2), (.22, .235), (.34, .26))]; k.pole(np.column_stack([strew(r, 9, .12), r.uniform(.06, .2, 9)]), np.column_stack([strew(r, 9, .16), r.uniform(.24, .42, 9)]), .032, "#2a1710", None, 6, 0., "bark"); k.blob(np.column_stack([strew(r, 16, .16), r.uniform(.08, .26, 16)]), .085, "#ff6a18", kind="paper", glow=16.)
@prop
def brazier(k, r): k.turned([(0, .02), (.16, .02), (.21, .1), (.23, .3), (.2, .31), (.18, .22), (0, .22)], (0, 0, 0), "#6b4a3a", 16, kind="glaze"); k.blob(np.column_stack([strew(r, 14, .14), np.full(14, .24)]), .06, "#ff5a14", kind="paper", glow=9.); add(k, "kettle", (0, 0, .31), .6)
@prop
def kettle(k, r): k.turned([(0, 0), (.09, 0), (.13, .05), (.12, .12), (.05, .16), (.045, .175), (0, .18)], (0, 0, 0), IRON, 16, kind="metal"); k.blob((0, 0, .19), .03, IRON, kind="metal"); k.path([(.11, 0, .08), (.17, 0, .11), (.19, 0, .15)], .016, IRON, 6, r1=.01); a = np.linspace(0, math.pi, 9); k.path(np.stack([.1 * np.cos(a), 0 * a, .13 + .13 * np.sin(a)], -1), .008, IRON, 5)
@prop
def teaset(k, r): k.box((0, 0, .015), (.46, .3, .02), "#7a1d14", kind="lacquer"); k.turned([(0, .02), (.05, .02), (.085, .06), (.075, .12), (.03, .145), (0, .15)], (-.1, 0, .01), "#6d7f6a", 14, kind="glaze"); k.path([(-.02, 0, .08), (.03, 0, .1), (.045, 0, .135)], .012, "#6d7f6a", 6, kind="glaze"); [k.turned([(0, .005), (.024, .005), (.036, .06), (.031, .06), (.02, .015), (0, .015)], (.1 + .08 * (i % 2), -.08 + .08 * (i // 2 * 2 - 1) * .8 + .06 * (i % 2), .025), "#dcd6c4", 10, kind="glaze") for i in range(3)]
@prop
def table(k, r): k.box((0, 0, .3), (1.2, .7, .05), "#5b2f1a", kind="wood"); k.box([(a * .52, b * .28, .14) for a in (-1, 1) for b in (-1, 1)], (.07, .07, .28), "#5b2f1a", kind="wood"); add(k, "teaset", (-.15, 0, .325), .3)
@prop
def cushion(k, r): t = "#a33a2a"; k.blob((0, 0, .05), (.6, .6, .15), t, .78, kind="cloth"); k.box((0, 0, .045), (.56, .56, .07), t, kind="cloth")
@prop
def bench(k, r):
    """A teahouse bench under red felt and a paper parasol."""
    k.box((0, 0, .4), (1.9, .95, .06), PINE_, kind="planks"); k.box([(a * .85, b * .4, .19) for a in (-1, 1) for b in (-1, 1)], (.08, .08, .38), PINE_); k.box((0, 0, .438), (1.7, .97, .015), "#a81f1c", kind="cloth"); k.box([(0, -.49, .33), (0, .49, .33)], (1.7, .012, .22), "#a81f1c", kind="cloth"); add(k, "teaset", (.4, 0, .45), .4); add(k, "cushion", (-.45, 0, .44), 0, .85)
@prop
def parasol(k, r):
    m = 28; a = np.linspace(0, math.tau, m + 1); q = np.linspace(.02, 1, 7); P = np.stack([np.outer(q, np.cos(a)) * 1.55, np.outer(q, np.sin(a)) * 1.55, (2.55 - .62 * q ** 1.25)[:, None] - .018 * (np.arange(m + 1) % 2) * q[:, None]], -1); col = np.where(((q > .62) & (q < .8))[:, None, None], np.array(C_("#e9dfc6")), np.array(C_("#b3241c"))); k.sheet(P, np.broadcast_to(col, P.shape).reshape(-1, 3), 0., False, "cloth"); [k.path([(0, 0, 2.15), (1.5 * math.cos(x), 1.5 * math.sin(x), 1.95)], .008, BAMB, 4) for x in a[:-1:2]]; k.path([(0, 0, 0), (0, 0, 2.62)], .032, BAMB, 8); k.box((0, 0, .06), (.42, .42, .12), "#7f7a6e"); k.turned([(.05, 2.5), (.06, 2.58), (.02, 2.68), (0, 2.68)], (0, 0, 0), "#1a1412", 10)
@prop
def andon(k, r): k.box([(a * .13, b * .13, .38) for a in (-1, 1) for b in (-1, 1)], (.025, .025, .76), "#1d1210"); k.box([(0, 0, .2), (0, 0, .72), (0, 0, .03)], [(.3, .3, .025), (.3, .3, .025), (.34, .34, .05)], "#1d1210"); k.box((0, 0, .46), (.245, .245, .5), "#ffc57a", glow=4.5, kind="paper"); k.box([(0, -.127, z) for z in (.34, .46, .58)] + [(0, .127, z) for z in (.34, .46, .58)], (.24, .008, .01), "#1d1210")
def paperlamp(mark="祭", tint="#ff7a2c", ink="#1a0f0c", band="#1a0f0c", R=.2, h=.52, glow=6.):
    """A ribbed paper lantern with its mark, caps and tassel; it hangs from its own top at z = 0."""
    def make(k, r):
        n = 17; q = np.linspace(-1, 1, n); rr = R * (1 - .42 * np.abs(q) ** 3.2) * (1 + .022 * (np.arange(n) % 2)); z = -.11 - h / 2 - q * h / 2; k.turned(list(zip(rr, z)), (0, 0, 0), tint, 20, glow, kind="lantern"); [k.turned([(0, y), (R * .62, y), (R * .62, y - .035), (0, y - .035)], (0, 0, 0), band, 16, kind="lacquer") for y in (-.085, -.1 - h)]; ring(k, (0, 0, -.045), .045, .006, IRON, 10, tilt=1.57); [k.path([(.028 * math.cos(a), .028 * math.sin(a), -.13 - h), (.034 * math.cos(a), .034 * math.sin(a), -.36 - h)], .005, "#a3221a", 3, kind="rope") for a in np.arange(9) / 9 * math.tau]; k.blob((0, 0, -.15 - h), .05, "#a3221a", kind="cloth")
        for y in ((0, math.pi) if mark else ()): write(k, mark, (0, 0, -.11 - h / 2 + (len(mark) - 1) * R * .5), R * 1.05 / (1 if len(mark) == 1 else 1.25), ink, y, "lacquer", R * 1.035)
    return make
KIT.update(lamp_red=paperlamp("祭", "#ff5a24"), lamp_amber=paperlamp("匠", "#ffb35a"), lamp_sake=paperlamp("酒", "#ff6a2a", R=.24, h=.62), lamp_white=paperlamp("風", "#ffe2ac"), lamp_tall=paperlamp("御神燈", "#ffd49a", R=.2, h=.86), lamp_plain=paperlamp("", "#ff8f3c", R=.17, h=.4), lamp_tea=paperlamp("茶", "#ffc070"))
@prop
def lamppost(k, r): k.box((0, 0, 1.5), (.13, .13, 3.), "#2a1a12", kind="wood"); k.beam((-.1, 0, 2.86), (.72, 0, 2.86), .09, .1, "#2a1a12", kind="wood"); k.beam((0, 0, 2.5), (.42, 0, 2.82), .06, .06, "#2a1a12", kind="wood"); k.box((0, 0, .12), (.3, .3, .24), "#7f7a6e"); kb = Works(1); add(k, "lamp_red" if r.random() < .5 else "lamp_white", (.56, 0, 2.8)); k.box((0, 0, 3.03), (.2, .2, .06), "#8f6a2c", kind="metal")
