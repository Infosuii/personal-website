"""plunge.py -- A B [--step 1 --w 1280 --s 40 --out plunge --only F,F]: from Jane's lake down through its surface, under the lanterns, and up into the pool below Cysense's falls (joins.py, dive).
Jane's own lake: her sky, moon, mountain and two thousand lanterns, a surface that really moves and real water below it. The camera looks through a wide front glass (its near plane), so the waterline climbs the picture the way it does on a split shot.
Under water the lanterns light the way. They float in both places; in between, violet water turns into the dark green of the gorge, and the feet of its red gate come out of the murk."""
REGION = "jane"; WIND = (.2, .98, 0.); import os, sys
FORGE = os.environ["FORGE"]; sys.path.insert(0, FORGE); __file__ = FORGE + "/forge.py"; exec(compile(open(__file__).read(), "forge.py", "exec"))
import glide, bmesh; QUICK = False; HOME = FORGE + "/crew/jane/"; src = open(HOME + "jane.py").read(); exec(compile(open(HOME + "jane_make.py").read(), "jane_make.py", "exec"))
def piece(a, b): exec(compile(src[src.index(a):src.index(b)], "jane.py", "exec"), globals())
piece("QUAY, MOUTH", "# ---------------------------------------------------------------- water and quays"); piece("# ---------------------------------------------------------------- two thousand lanterns", "# ---------------------------------------------------------------- the town"); said("the lake")
JOIN = glide.plans()["JOINS"]["jane-cysense"]; N, F0 = JOIN["under"], 841 - JOIN["a"] + 1 + JOIN["down"]; JW = glide.ways("jane")["out"]; CW = glide.ways("cysense")["in"]; soft = glide.soft; r_ = np.random.default_rng(4); NEAR = opt("--near", .42); w_of = lambda i: 330.2 + (F0 + i - 2) * .4          # passage frame 1 is Jane's film frame F0
was_ = set(S.objects); gd_guides_("jane", {"out": JW}, {"out": 330.2}); GUIDE = [o for o in S.objects if o not in was_]
def dark(o): o.visible_camera = o.visible_glossy = o.visible_transmission = False; return o
for o in S.objects:
    if o.type == "LIGHT": dark(o)

# ---------------------------------------------------------------- where the camera is: Jane's own line at first, then down, held by the water, and up again backwards, the way Cysense's film begins
t = np.arange(N) / 60; own = JW[F0 - 1:]; m = min(len(own), N); v0 = np.linalg.norm(np.diff(own[:9, :3], axis=0), axis=1).mean() * 60; IN = .84; END = (N - 1) / 60          # IN: the second in which the lens meets the lake
z = np.interp(t, [0, .13, .3, .5, .68, IN, .97, 1.13, 1.38, 1.75, 2.15, 2.6, 2.95, 3.2, 3.38, END], [own[0, 2], own[8, 2], 1.36, .88, .42, 0., -.33, -.66, -1.02, -1.32, -1.42, -1.28, -.95, -.52, -.14, .52]); z = glide.iron(z, 9, 3)
v = glide.iron(np.interp(t, [0, .5, IN, IN + .14, IN + .4, IN + .85, IN + 1.5, IN + 2.1, 3.3, END], [v0, v0 * .88, v0 * .74, v0 * .5, 5.4, 3.2, 1.9, .7, -.7, -1.5]), 9, 3)
az = own[0, 3] + (4. - own[0, 3]) * soft(0, .9, t) + 3.4 * np.sin(np.clip(t - 1.1, 0, 9) * 1.7) * (1 - soft(2.4, 3.3, t)); el = glide.iron(np.interp(t, [0, .2, .55, IN, IN + .25, 1.6, 2.1, 2.6, 3.1, END], [own[0, 4], -3., -5.5, -6.5, -2.5, 9., 17., 19.5, 16., 14.]), 13, 3); roll = own[0, 5] + -4.5 * np.sin(np.clip((t - .35) / 1.5, 0, 1) * math.pi) + 2.8 * np.sin(np.clip((t - 1.5) / 1.6, 0, 1) * math.pi)
d_ = np.stack([np.sin(np.radians(az)), np.cos(np.radians(az))], -1); xy = own[0, :2] + np.concatenate([[(0, 0)], np.cumsum(d_[:-1] * v[:-1, None], 0) / 60]); rows = np.column_stack([xy, z, az, el, roll, np.interp(t, [0, .6, 2.5], [own[0, 6], 22.4, 21.])]); k = 1 - soft(6 / 60, 22 / 60, t[:m]); rows[:m] = rows[:m] * (1 - k[:, None]) + own[:m] * k[:, None]; M, _ = glide.turned(rows)
IC = int(np.argmax(rows[:, 2] < 0)); UPAT = IC + int(np.argmax(rows[IC:, 2] > 0)); O = rows[IC, :3] * (1, 1, 0); hz = heading(4., 0); side = np.array((hz[1], -hz[0], 0.)); L2W = lambda p: O + np.asarray(p, float) @ np.stack([side, hz, UP]); W2L = lambda p: (np.asarray(p, float) - O) @ np.stack([side, hz, UP]).T; vel = np.gradient(rows[:, :3], axis=0) * 60
EXIT = W2L(rows[UPAT - 6, :3]); said("goes under in frame", IC + 1, "and comes up in", UPAT + 1, "of", N, "speed", round(float(v[IC]), 1), "down", round(float(-vel[IC, 2]), 2), "up", round(float(vel[UPAT, 2]), 2), "m/s; there", np.round(EXIT, 2).tolist())
cam.animation_data_clear(); cam.data.animation_data_clear(); cam.data.clip_start = NEAR; cam.data.clip_end = 40000.; last = None
for i in range(N):
    q = Matrix(M[i].tolist()).to_quaternion(); last and q.dot(last) < 0 and q.negate(); last = q.copy(); cam.rotation_mode = "QUATERNION"; cam.location = rows[i, :3].tolist(); cam.rotation_quaternion = q; cam.data.lens = float(rows[i, 6]); [cam.keyframe_insert(p, frame=w_of(i + 1)) for p in ("location", "rotation_quaternion")]; cam.data.keyframe_insert("lens", frame=w_of(i + 1))
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8
for s_, f_ in ((0, 12.), (IN - .15, 6.), (IN + .12, 2.4), (IN + .7, 4.), (END, 6.)): cam.data.dof.focus_distance = f_; cam.data.dof.keyframe_insert("focus_distance", frame=w_of(1 + s_ * 60))
TURN = (1.55, 2.5); green = lambda i: float(soft(TURN[0], TURN[1], (i - 1) / 60.)); under = lambda i: float(soft(IC - 5, IC + 10, i - 1.))          # the seconds in which violet water becomes Cysense's
def keyed(sock, f, step=3): [(setattr(sock, "default_value", float(f(i))), sock.keyframe_insert("default_value", frame=w_of(i))) for i in range(1, N + 1, step)]

# ---------------------------------------------------------------- a few words for shader nodes, and the grass, from the first version (dive.py)
old = open(f"{SHOP}/dive.py").read(); ns = dict(bpy=bpy, math=math, os=os, sys=sys, np=np, Matrix=Matrix, Vector=Vector, bmesh=bmesh, S=S, N=N, T=(N - 1) / 60, r_=np.random.default_rng(4), soft=soft, glide=glide); slice_ = lambda a, b: exec(compile(old[old.index(a):old.index(b)], "dive.py", "exec"), ns); slice_("col = lambda", "TURN = ("); slice_("def plain(", "paper, timber ="); slice_("def leafy(", "V, F_ = [], []; tufts"); Tree, col, leafy = ns["Tree"], ns["col"], ns["leafy"]
def turning_(k): v_ = k.t.nodes.new("ShaderNodeValue"); keyed(v_.outputs[0], green); return v_.outputs[0]
def weeds(n=240, seed=9):
    """Eelgrass from the bottom, in tufts to either side of the way."""
    r = np.random.default_rng(seed); V, F = [], []; tufts = [(e * r.uniform(2.2, 9.), r.uniform(4., 24.)) for e in (-1, 1) for _ in range(17)]
    for i in range(n):
        x0, y0 = np.array(tufts[r.integers(len(tufts))]) + r.normal(0, .2, 2); tall = r.uniform(1.6, 3.9); u = np.linspace(0, 1, 26); ph = r.uniform(0, 6.28, 2); lx, ly = r.normal(0, .3), r.uniform(-.2, .6); q = np.column_stack([x0 + lx * u ** 2 * tall * .4 + .09 * np.sin(u * 6 + ph[0]) * u, y0 + ly * u ** 2 * tall * .35 + .08 * np.sin(u * 5 + ph[1]) * u, -5. + tall * u]); a = r.uniform(0, 6.28); w = np.array((math.cos(a), math.sin(a), 0)) * .0085; wide = np.minimum(1, (1 - u) * 5)[:, None]; b = sum(len(x) for x in V); V.append(np.stack([q - w * wide, q + w * wide], 1).reshape(-1, 3)); F += [(b + 2 * j, b + 2 * j + 1, b + 2 * j + 3, b + 2 * j + 2) for j in range(25)]
    return mesh("Eelgrass", L2W(np.concatenate(V)), F, leafy("Eelgrass", (.03, .10, .035)))
weeds()

# ---------------------------------------------------------------- the surface: a fan of water from the lens to the horizon, its waves worked out for every frame, and climbing the glass a little where it touches it
WAVES = [(3.1, .013, 10., .3), (1.9, .010, -38., 2.1), (1.15, .0078, 52., 4.), (.72, .0052, -15., 1.2), (.46, .0034, 80., 5.2), (.29, .002, -64., .7), (.19, .0011, 28., 3.3)]
vv = [-.6]
while vv[-1] < 12000: vv.append(vv[-1] + (.0035 if .33 < vv[-1] < .56 else .009 + .02 * (vv[-1] + .6) if vv[-1] < 70 else .16 * vv[-1]))
vv = np.array(vv); uu = np.linspace(-1, 1, 361); uu = np.sign(uu) * np.abs(uu) ** 1.25; VV, UU = np.meshgrid(vv, uu, indexing="ij"); UU = UU * (1.15 + 1.4 * np.maximum(VV, 0)); near_ = 1 - ss(22., 60., VV)
FLIP = 1 if "--flip" in args else -1          # its faces look up: from below, light only comes in overhead, and everywhere else the surface is a mirror
def chop(x, y, T): return fbm2(x * 2.6 + T * .9, y * 2.6 - T * 1.3, 4, 71) + .6 * fbm2(x * 6.1 - T * 1.7, y * 6.1 + T * 1.1, 3, 72)
def level(x, y, i, u=None, v=None):
    """How high the water stands at a place: the lake's own waves, small at first as in Jane's film, and what the lens pushes up in front of it."""
    T = w_of(i) / 24; h = 0 * x; much_ = float(soft(14, IC - 2, i))
    for L_, a_, dir_, ph in WAVES: k_ = math.tau / L_; q = (x * math.sin(math.radians(dir_)) + y * math.cos(math.radians(dir_))) * k_ - math.sqrt(9.81 * k_) * T + ph; s_ = np.sin(q); h = h + much_ * a_ * (s_ + .22 * s_ * s_)
    if u is None: p = np.stack([x, y], -1) - rows[i - 1, :2]; a = math.radians(rows[i - 1, 3]); v = p[..., 0] * math.sin(a) + p[..., 1] * math.cos(a); u = p[..., 0] * math.cos(a) - p[..., 1] * math.sin(a)
    push = float(np.interp(i - 1 - IC, [-14, -5, 2, 9, 22], [0, .55, 1., .55, 0])) + .8 * float(np.interp(i - 1 - UPAT, [-16, -5, 4, 14], [0, .8, 1., .3]))
    if push <= 0: return h
    bow = np.exp(-((v - .95) / .55) ** 2 - (u / .95) ** 2); F_ = M[i - 1][:, 2] * -1; away = (np.stack([x, y, h], -1) - rows[i - 1, :3]) @ F_ - NEAR; return h + push * bow * (.07 + .05 * fbm2(u * 3.1 + 5, v * 3.1 + T * 2., 3, 77)) + push * .022 * chop(x, y, T) * np.exp(-(np.maximum(v, 0) / 2.4) ** 2) + min(push * 2, 1) * .011 * np.exp(-np.abs(away) / .012)
q_ = np.asarray(grid(len(vv), 361))[:, ::FLIP]; lake = mesh("Lake", np.zeros((len(vv) * 361, 3)), q_, bpy.data.materials.new("later"), True); lake.visible_shadow = False
wm = water("Canal", "#05040c", .42, 1.1, (.05, .3), .045, calm=.55, glint=.5, kind="canal"); t_ = wm.node_tree; o_ = next(n for n in t_.nodes if n.type == "OUTPUT_MATERIAL"); far_ = o_.inputs[0].links[0].from_socket; P_ = node(t_, "ShaderNodeNewGeometry", "Position", True); T_ = now(t_)["time"]; b_ = t_.nodes.new("ShaderNodeBump"); b_.inputs["Strength"].default_value = 1.; b_.inputs["Distance"].default_value = 1.
rainy = t_.nodes.new("ShaderNodeValue"); keyed(rainy.outputs[0], green); rainy = E(t_, rainy.outputs[0]); x_, y_, _z = P_.split(); rings = 0.
for size, dx, dy, pace in ((1.6, 0., 0., 1.9), (2.4, 9.3, 4.1, 2.3), (3.3, 4.7, 7.7, 2.9)):          # rain on the pool: every cell of a net has one drop, each in its own time
    v_ = t_.nodes.new("ShaderNodeTexVoronoi"); v_.voronoi_dimensions = "2D"; v_.inputs["Scale"].default_value = size; put(t_, v_.inputs["Vector"], vec(t_, x_ + dx, y_ + dy, 0.)); far__ = E(t_, v_.outputs["Distance"]); seed_ = E(t_, v_.outputs["Color"], True).split()[0]; age = (T_ * pace + seed_ * 7.).fract(); d__ = far__ - age * .42; rings = rings + (d__ * 52.).sin() * (d__ * d__ * -330.).exp() * (1. - age) * (1. - age)
put(t_, b_.inputs["Height"], noise(t_, P_ + vec(t_, T_ * .3, T_ * -.4, T_ * .5), 5.5, 3, .55) * .0085 + noise(t_, P_ + vec(t_, T_ * -.5, T_ * .3, T_ * .9), 19., 3, .5) * .0014 + rings * rainy * .0042); g_ = t_.nodes.new("ShaderNodeBsdfGlass"); g_.inputs["IOR"].default_value = 1.333; g_.inputs["Roughness"].default_value = 0.; g_.inputs["Color"].default_value = (.95, .97, 1., 1.); t_.links.new(b_.outputs[0], g_.inputs["Normal"])
back = node(t_, "ShaderNodeNewGeometry", "Backfacing"); away = node(t_, "ShaderNodeCameraData", "View Distance"); clear = t_.nodes.new("ShaderNodeValue"); keyed(clear.outputs[0], lambda i: soft(16, 40, i)); x_ = t_.nodes.new("ShaderNodeMixShader"); put(t_, x_.inputs[0], back.max(smooth(t_, 7., 2.2, away) * E(t_, clear.outputs[0]))); t_.links.new(far_, x_.inputs[1]); t_.links.new(g_.outputs[0], x_.inputs[2]); t_.links.new(x_.outputs[0], o_.inputs[0]); lake.data.materials[0] = wm
def settle(i):
    a = math.radians(rows[i - 1, 3]); X, Y = rows[i - 1, 0] + VV * math.sin(a) + UU * math.cos(a), rows[i - 1, 1] + VV * math.cos(a) - UU * math.sin(a); n = int(np.argmax(vv > 62)); Z = np.zeros_like(X); Z[:n] = level(X[:n], Y[:n], i, UU[:n], VV[:n]) * near_[:n]; lake.data.vertices.foreach_set("co", np.stack([X, Y, Z], -1).astype("f4").ravel()); lake.data.update(); i in (1, IC) and said("the surface faces", "up" if lake.data.polygons[len(q_) // 2].normal.z > 0 else "down")

# ---------------------------------------------------------------- the water itself: it takes the red out of everything, more so in the gorge; and the air that the lens drags under
k = Tree("Water"); p = k.n("ShaderNodeNewGeometry").outputs["Position"]; clock = k.t.nodes.new("ShaderNodeValue"); clock.outputs[0].driver_add("default_value").driver.expression = "frame/24"; t = clock.outputs[0]; turn = turning_(k)
drift = k.n("ShaderNodeCombineXYZ", {0: k.m_("MULTIPLY", t, .1), 1: k.m_("MULTIPLY", t, -.25), 2: k.m_("MULTIPLY", t, .15)}).outputs[0]; q = k.n("ShaderNodeVectorMath", {0: p, 1: drift}, operation="ADD").outputs[0]; silt = k.rng(k.noise(q, .55, 5., .6), .3, .75, .55, 1.6)
def path_(f): c = k.t.nodes.new("ShaderNodeCombineXYZ"); [(setattr(c.inputs[a], "default_value", float(f(i)[a])), c.inputs[a].keyframe_insert("default_value", frame=w_of(i))) for i in range(1, N + 1, 2) for a in range(3)]; return c.outputs[0]
air_at = lambda i: rows[min(IC + int(9 * (1 - math.exp(-max(i - 1 - IC, 0) / 9))), N - 1), :3] + hz * .55 + (0, 0, -.1); far = k.n("ShaderNodeVectorMath", {0: p, 1: path_(air_at)}, operation="DISTANCE").outputs["Value"]; much = k.t.nodes.new("ShaderNodeValue"); keyed(much.outputs[0], lambda i: np.interp(i - 1 - IC, [-5, 0, 5, 13, 27], [0, .75, 1., .4, 0]), 1)
curl = k.n("ShaderNodeVectorMath", {0: p, 1: k.n("ShaderNodeCombineXYZ", {0: k.m_("MULTIPLY", t, .8), 1: k.m_("MULTIPLY", t, -2.6), 2: k.m_("MULTIPLY", t, -1.4)}).outputs[0]}, operation="ADD").outputs[0]; froth = k.m_("MULTIPLY", k.m_("MULTIPLY", k.rng(k.noise(curl, 6.5, 8., .7), .5, .66), k.rng(far, 1.25, .1)), much.outputs[0])
dens = k.m_("ADD", k.m_("MULTIPLY", silt, opt("--murk", .03)), k.m_("MULTIPLY", froth, opt("--froth", 1.3))); hue = k.mix(k.m_("MINIMUM", k.m_("MULTIPLY", froth, 4.), 1.), k.mix(turn, (.64, .60, .86), (.80, .87, .88)), (.97, .96, 1.))
a_ = k.n("ShaderNodeVolumeScatter", {"Color": hue, "Density": dens, "Anisotropy": .5}); b_ = k.n("ShaderNodeVolumeAbsorption", {"Color": k.mix(turn, (.36, .36, .56), (.44, .60, .63)), "Density": opt("--ink", .13)}); mw = k.to(k.n("ShaderNodeAddShader", {0: a_.outputs[0], 1: b_.outputs[0]}).outputs[0], "Volume"); c8 = np.array([(x, y, z) for z in (-6.5, -.055) for x, y in ((-44, -8), (44, -8), (44, 72), (-44, 72))], float); body = mesh("Body of water", L2W(c8), [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mw, False)
b2 = mesh("Bed", L2W(np.array([(-44, -8, -5.4), (44, -8, -5.4), (44, 72, -5.4), (-44, 72, -5.4)], float)), [(0, 1, 2, 3)], material("Lake silt", lambda t: pbr(t, vec(t, .02, .024, .02) * (.5 + noise(t, where_(t)[0], .9, 5, .6)), .9)))

# light falls through a moving net of waves, so it comes down in shafts
k = Tree("Gaps"); p = k.n("ShaderNodeNewGeometry").outputs["Position"]; c_ = k.t.nodes.new("ShaderNodeValue"); c_.outputs[0].driver_add("default_value").driver.expression = "frame/24"; n1 = k.noise(p, 1.5, 2.5, .5, k.m_("MULTIPLY", c_.outputs[0], .8)); gap = k.rng(k.m_("ABSOLUTE", k.m_("SUBTRACT", n1, .5)), .012, .11, 1., .06); x = k.n("ShaderNodeMixShader", {0: gap, 1: k.n("ShaderNodeBsdfDiffuse", {0: (0, 0, 0, 1)}).outputs[0], 2: k.n("ShaderNodeBsdfTransparent").outputs[0]}); s_ = mesh("Gaps", L2W(np.array([(-44, -8, -.06), (44, -8, -.06), (44, 72, -.06), (-44, 72, -.06)], float)), [(0, 1, 2, 3)], k.to(x.outputs[0])); s_.visible_camera = s_.visible_glossy = s_.visible_transmission = s_.visible_diffuse = s_.visible_volume_scatter = False
l = bpy.data.lights.new("From above", "SUN"); l.angle = .012; o = dark(bpy.data.objects.new("From above", l)); S.collection.objects.link(o); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(heading(12., 52.).tolist()).to_track_quat("Z", "Y")
for i in range(1, N + 1, 2): c = green(i); l.color = [(1 - c) * a + c * b for a, b in zip(col("#c89cff"), col("#a9dfe2"))]; l.energy = under(i) * (opt("--moon", 6.) * (1 - c) + opt("--cloud", 2.6) * c); l.keyframe_insert("color", frame=w_of(i)); l.keyframe_insert("energy", frame=w_of(i))

# ---------------------------------------------------------------- lanterns: Jane's near the way get a wet raft and a light that reaches down past it; the last ones float where Cysense's do
def lanterns(i): moment_(w_of(i)); return np.array([np.array(x.matrix_world) for x in bpy.context.evaluated_depsgraph_get().object_instances if x.is_instance and x.object.name.startswith("light ")])
wood_ = material("Wet raft", lambda t: pbr(t, vec(t, .05, .028, .018) * (.6 + .8 * noise(t, where_(t)[0] * (3., 30., 3.), 2., 4, .6)), .35, spec=.6)); red_ = material("Red raft", lambda t: pbr(t, vec(t, .30, .035, .02) * (.6 + .8 * noise(t, where_(t)[0] * (3., 30., 3.), 2., 4, .6)), .35, spec=.6))
def hull(mat):
    c = np.array([(x, y, z) for z in (-.5, .5) for x, y in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]); f = np.array([(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); B_ = [((x, 0, -.022), (.104, .56, .034)) for x in (-.224, -.112, 0, .112, .224)] + [((0, y, -.052), (.5, .06, .03)) for y in (-.17, .17)] + [((0, y, .0), (.6, .035, .05)) for y in (-.275, .275)]
    return np.concatenate([c * s + p for p, s in B_]), np.concatenate([f + 8 * j for j in range(len(B_))]), mat
rafts = [bpy.data.meshes.new("Raft") for _ in range(2)]
for me, mat in zip(rafts, (wood_, red_)): V, F, mt = hull(mat); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(mt)
TIMES = [1, IC - 14, IC, IC + 20, IC + 45, IC + 75, IC + 110, N]; W_ = np.stack([lanterns(i) for i in TIMES]); loc = W2L(W_[TIMES.index(IC)][:, :3, 3]); ok = np.flatnonzero((np.abs(loc[:, 0]) < 11) & (loc[:, 1] > -3) & (loc[:, 1] < 30)); said("lanterns near the way", len(ok), np.round(loc[ok][np.argsort(loc[ok, 1])][:12, :2], 1).tolist())
POWER = opt("--lamp", 460.)
def reach(l, d):
    """Lets a light die away within about d metres, as it does in water that is not quite clear."""
    l.use_nodes = True; t = l.node_tree; e = next(n for n in t.nodes if n.type == "EMISSION"); p = t.nodes.new("ShaderNodeLightPath"); m = [t.nodes.new("ShaderNodeMath") for _ in range(3)]; m[0].operation, m[1].operation, m[2].operation = "DIVIDE", "POWER", "EXPONENT"; t.links.new(p.outputs["Ray Length"], m[0].inputs[0]); m[0].inputs[1].default_value = d; t.links.new(m[0].outputs[0], m[1].inputs[0]); m[1].inputs[1].default_value = 1.6; x = t.nodes.new("ShaderNodeMath"); x.operation = "MULTIPLY"; x.inputs[1].default_value = -1.; t.links.new(m[1].outputs[0], x.inputs[0]); t.links.new(x.outputs[0], m[2].inputs[0]); t.links.new(m[2].outputs[0], e.inputs["Strength"])
def shine(name, keys, size, power, mesh_, yaw, tint=(1., .46, .13)):
    """The raft, and the lamplight in the water. keys: (world frame, place)."""
    a = bpy.data.objects.new(name, mesh_); a.scale = (size,) * 3; a.rotation_euler = (0, 0, yaw); out_ = [a]
    for what, w, r in (("haze", power, .25 * size), ("lit", power * .05, .1)): g = bpy.data.lights.new(name + " " + what, "POINT"); g.color = tint; g.energy = w; g.shadow_soft_size = r; what == "haze" and reach(g, .95 * size); o = dark(bpy.data.objects.new(g.name, g)); o.visible_diffuse = what == "lit"; o.visible_volume_scatter = what == "haze"; out_.append(o)
    for o, dz in zip(out_, (0., -.13 * size, .24 * size)):
        S.collection.objects.link(o)
        for w_, p_ in keys: o.location = np.asarray(p_, float) + (0, 0, dz); o.keyframe_insert("location", frame=w_)
    return out_
for j in ok: m4 = W_[TIMES.index(IC), j]; size = float(np.linalg.norm(m4[:3, 0])); shine(f"Lantern {j}", [(w_of(i), W_[n_, j, :3, 3] * (1, 1, 0)) for n_, i in enumerate(TIMES)], size, POWER * r_.uniform(.7, 1.3), rafts[0], math.atan2(m4[1, 0], m4[0, 0]))
for o in [o for o in S.objects if o.type == "LIGHT" and o.name.startswith("Lantern ")]: [(setattr(o.data, "color", (1., .46 - .12 * green(i), .13 - .07 * green(i))), o.data.keyframe_insert("color", frame=w_of(i))) for i in range(1, N + 1, 6)]
for o in [o for o in S.objects if o.type == "LIGHT" and o.name.startswith("Lantern ") and o.name.endswith("haze")]: e1 = o.data.energy; [(setattr(o.data, "energy", e1 * (1 - .62 * green(i))), o.data.keyframe_insert("energy", frame=w_of(i))) for i in range(1, N + 1, 6)]
papers = [o for o in bpy.data.objects if o.name.startswith("light ") and o.type == "MESH"]; GATE = [(-3.52, 5.0, 1.5), (-3.77, 12.3, 1.4), (2.39, 11.55, 1.4), (5.75, 14.1, 1.5), (1.5, 3.4, 1.35), (-1.6, 8.4, 1.4), (4.4, 7.6, 1.45), (-6.4, 9., 1.4), (7.6, 18., 1.4), (-1.2, 21., 1.3)]          # across, ahead of where the camera comes up, size: read from the first frame of Cysense's film
for n_, (x, y, size) in enumerate(GATE):
    at = L2W((EXIT[0] + x, EXIT[1] + y, 0.)); grown = lambda i: float(soft(TURN[0] - .45 + .05 * n_, TURN[0] + .35 + .05 * n_, (i - 1) / 60.)); parts_ = shine(f"Gate lantern {n_}", [(w_of(1), at)], size, POWER * .5, rafts[1], .4 + n_ * 1.3, (1., .33, .06))
    for o in parts_[1:]:
        e0 = o.data.energy; [(setattr(o.data, "energy", e0 * grown(i)), o.data.keyframe_insert("energy", frame=w_of(i))) for i in range(1, N + 1, 4)]
    o = parts_[0]; [(setattr(o, "scale", (size * max(grown(i), .001),) * 3), o.keyframe_insert("scale", frame=w_of(i))) for i in range(1, N + 1, 4)]
# the lantern that leads us flies on above the surface; from below it is a light that goes ahead
g = bpy.data.lights.new("Guide above", "POINT"); g.color = (1., .5, .16); g.shadow_soft_size = .16; reach(g, 2.6); o = dark(bpy.data.objects.new("Guide above", g)); S.collection.objects.link(o); o.visible_diffuse = False
for i in range(1, N + 1, 3): o.location = rows[i - 1, :3] * (1, 1, 0) + hz * float(np.interp((i - 1) / 60 - IN, [0, .6, 1.6, 2.6], [5.5, 4.6, 4.4, 6.])) + side * -.8 + (0, 0, .75); o.keyframe_insert("location", frame=w_of(i)); g.energy = under(i) * opt("--guide", 520.) * (1 - .85 * green(i)); g.keyframe_insert("energy", frame=w_of(i))
for o in GUIDE: [(setattr(o, "hide_render", h), o.keyframe_insert("hide_render", frame=f)) for f, h in ((w_of(1), False), (w_of(IC + 9), True))]          # it is out of sight by then, and Cysense has a lantern of its own to go on with
for o in [o for o in S.objects if o.name.startswith("Volcano")]: [(setattr(o, "hide_render", h), o.keyframe_insert("hide_render", frame=f)) for f, h in ((w_of(1), False), (w_of(118), True))]
# the feet of the gate, and light on the white water far behind it
def feet():
    V, F = [], []; a = np.arange(28) / 28 * math.tau
    for e in (-1, 1): u = np.linspace(0, 1, 12)[:, None]; c = np.array((EXIT[0] + e * 3.05, EXIT[1] + 17., -5.6)) + np.array((-e * .08, 0, 7.6)) * u; R = (.3 - .05 * u)[:, :, None]; q = c[:, None] + np.stack([np.cos(a), np.sin(a), 0 * a], -1)[None] * R; b = sum(len(x) for x in V); V.append(q.reshape(-1, 3)); F += [(b + i * 28 + j, b + i * 28 + (j + 1) % 28, b + (i + 1) * 28 + (j + 1) % 28, b + (i + 1) * 28 + j) for i in range(11) for j in range(28)]
    return mesh("Feet of the gate", L2W(np.concatenate(V)), F, material("Red under water", lambda t: pbr(t, vec(t, .42, .035, .02) * (.45 + .9 * noise(t, where_(t)[0] * (2., 2., .6), 1.6, 5, .62)), .5)))
gate_ = feet(); gate_.visible_shadow = False; t_ = gate_.data.materials[0].node_tree; o_ = next(n for n in t_.nodes if n.type == "OUTPUT_MATERIAL"); was = o_.inputs[0].links[0].from_socket; x = t_.nodes.new("ShaderNodeMixShader"); keyed(x.inputs[0], lambda i: soft(TURN[0] + .25, TURN[1] - .1, (i - 1) / 60.)); t_.links.new(t_.nodes.new("ShaderNodeBsdfTransparent").outputs[0], x.inputs[1]); t_.links.new(was, x.inputs[2]); t_.links.new(x.outputs[0], o_.inputs[0])          # they come out of the murk with the green
g = bpy.data.lights.new("Falls", "AREA"); g.shape = "RECTANGLE"; g.size, g.size_y = 9., 5.; g.color = col("#bfe8ee"); o = dark(bpy.data.objects.new("Falls", g)); S.collection.objects.link(o); o.location = L2W((EXIT[0] + .6, EXIT[1] + 25., 2.)).tolist(); o.visible_diffuse = False; [(setattr(g, "energy", green(i) * opt("--falls", 2600.)), g.keyframe_insert("energy", frame=w_of(i))) for i in range(1, N + 1, 3)]

# ---------------------------------------------------------------- the sky over the second half is Cysense's night of rain
t_ = S.world.node_tree; o_ = next(n for n in t_.nodes if n.type == "OUTPUT_WORLD"); was = o_.inputs[0].links[0].from_socket; g = t_.nodes.new("ShaderNodeTexCoord"); s = t_.nodes.new("ShaderNodeSeparateXYZ"); t_.links.new(g.outputs["Generated"], s.inputs[0]); r = t_.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (*col("#0a1416"), 1); r.color_ramp.elements[1].color = (*col("#4f7378"), 1); r.color_ramp.elements[1].position = .85; t_.links.new(s.outputs[2], r.inputs[0]); bg = t_.nodes.new("ShaderNodeBackground"); bg.inputs[1].default_value = .5; t_.links.new(r.outputs[0], bg.inputs[0]); x = t_.nodes.new("ShaderNodeMixShader"); keyed(x.inputs[0], green); t_.links.new(was, x.inputs[1]); t_.links.new(bg.outputs[0], x.inputs[2]); t_.links.new(x.outputs[0], o_.inputs[0]); e0 = sun.data.energy; [(setattr(sun.data, "energy", e0 * (1 - green(i))), sun.data.keyframe_insert("energy", frame=w_of(i))) for i in range(1, N + 1, 3)]

# ---------------------------------------------------------------- bubbles and drops: thousands, each on its own way, blurred by its own speed
def ball(n): b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=n, radius=1.); v_ = np.array([x.co[:] for x in b.verts]); f_ = np.array([[l_.vert.index for l_ in x.loops] for x in b.faces]); b.free(); return v_, f_
class Swarm:
    """Spheres in one mesh. where(i) gives place, speed and size of each in a frame."""
    def __init__(s, name, n, sub, mat, where): s.b, f = ball(sub); s.n, s.where = n, where; me = bpy.data.meshes.new(name); m = len(s.b); me.vertices.add(n * m); F = (f[None] + np.arange(n)[:, None, None] * m).reshape(-1, 3); me.loops.add(F.size); me.polygons.add(len(F)); me.loops.foreach_set("vertex_index", F.ravel().astype("i4")); me.polygons.foreach_set("loop_start", np.arange(len(F), dtype="i4") * 3); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.materials.append(mat); me.attributes.new("velocity", "FLOAT_VECTOR", "POINT"); me.update(); s.me = me; s.o = bpy.data.objects.new(name, me); S.collection.objects.link(s.o); s.o.visible_shadow = False
    def settle(s, i): c, v_, r = s.where(i); V = (c[:, None] + s.b[None] * (r[:, None] if r.ndim == 2 else r[:, None, None])).reshape(-1, 3); s.me.vertices.foreach_set("co", V.astype("f4").ravel()); s.me.attributes["velocity"].data.foreach_set("vector", np.repeat(v_ / 24., len(s.b), 0).astype("f4").ravel()); s.me.update()
def glassy(name, ior, milk=0.):
    k = Tree(name); g = k.n("ShaderNodeBsdfGlass", {"Color": (1, 1, 1, 1), "IOR": ior, "Roughness": 0.}).outputs[0]
    if milk: g = k.n("ShaderNodeMixShader", {0: milk, 1: g, 2: k.n("ShaderNodeMixShader", {0: .5, 1: k.n("ShaderNodeBsdfDiffuse", {0: (.95, .95, 1., 1)}).outputs[0], 2: k.n("ShaderNodeBsdfTranslucent", {0: (.95, .95, 1., 1)}).outputs[0]}).outputs[0]}).outputs[0]
    return k.to(g)
air_, fine_, drop_ = glassy("Air in water", .752, .28), glassy("Fine air", .752, .55), glassy("Drop", 1.333)
def cloud_of_air(n, seed, big):
    """What the lens drags down with it: it starts as fast as the camera, is held by the water within a quarter of a second, spreads, rises and is gone."""
    r = np.random.default_rng(seed); e = IC + (r.integers(-3, 26, n) * r.random(n) ** .6).astype(int); e = np.clip(e, 0, N - 1); c = rows[e, :3] + hz * (NEAR + .08 + np.abs(r.normal(0, .8, n)))[:, None] + side * r.normal(0, .6, n)[:, None]; heart = r.integers(0, 60, n); c += r.normal(0, .2, (60, 3))[heart]; c[:, 2] = np.minimum(rows[e, 2] + r.normal(-.02, .24, n), -.03 - .1 * r.random(n)); born = e - r.uniform(0, 3, n); v1 = vel[e] * r.uniform(.45, 1.02, n)[:, None] + r.normal(0, 1., (n, 3)) * (1., 1., .7); size = (.004 + .009 * r.random(n) ** 3) if big else (.0006 + .0026 * r.random(n) ** 2.4); rise = .1 + 26. * np.minimum(size, .006) + r.uniform(0, .1, n); live = r.uniform(.25, 1.3, n) ** 1.4; ph = r.uniform(0, 6.28, (n, 2)); tau = .13 + .1 * r.random(n)
    def where(i): a = (i - 1 - born) / 60.; b = np.maximum(a, 0); f = np.exp(-b / tau); p = c + v1 * (tau * (1 - f))[:, None] + UP * (rise * b)[:, None] + np.stack([np.sin(b * 11 + ph[:, 0]), np.sin(b * 9 + ph[:, 1]), 0 * b], -1) * (size * 1.6)[:, None]; u = v1 * f[:, None] + UP * rise[:, None]; k = (a >= 0) * soft(live, live * .8, b) * soft(-.006, -.03, p[:, 2]); return p, u, (size * k)[:, None] * (1.06, 1.06, .9 if big else 1.)
    return where
def strings_(n=700, seed=8):
    """Air that trickles up from the bottom, and what the rain beats in."""
    r = np.random.default_rng(seed); s = np.column_stack([EXIT[0] + r.uniform(-5, 5, 30), r.uniform(4.5, EXIT[1] + 9., 30)]); j = r.integers(0, 30, n); z0 = r.uniform(-4.4, -.3, n); size = .001 + .0042 * r.random(n) ** 2.6; rise = .3 + 40 * np.minimum(size, .005); ph = r.uniform(0, 6.28, (n, 2)); at = np.column_stack([s[j] + r.normal(0, .05, (n, 2)) * (1.5 + 4.4 + z0)[:, None] * .5, z0])
    def where(i): a = (i - 1) / 60.; q = at.copy(); q[:, 2] = -.03 - np.mod(-(at[:, 2] + rise * a), 4.4); q[:, 0] += .03 * np.sin(a * 8 + ph[:, 0] + q[:, 2] * 5); q[:, 1] += .03 * np.sin(a * 7 + ph[:, 1] + q[:, 2] * 4); return L2W(q), UP * rise[:, None], size * float(soft(1.2, 1.7, a))
    return where
def motes_(n=2600, seed=5):
    r = np.random.default_rng(seed); at = np.column_stack([r.uniform(-4, 4, n), r.uniform(-.5, EXIT[1] + 7., n), r.uniform(-3.6, -.05, n)]); size = r.uniform(.0005, .0017, n); w = r.normal(0, .02, (n, 3)); at = L2W(at); keep = np.min(np.linalg.norm(rows[IC::4, None, :3] - at[None], axis=2), 0) > .35; at, size, w = at[keep], size[keep], w[keep]
    return len(at), lambda i: (at + w * (i / 60.), w, size)
def spray(n=1100, seed=12):
    """Thrown up in front of the lens as it breaks the surface."""
    r = np.random.default_rng(seed); e = np.clip(IC + r.integers(-7, 5, n), 0, N - 1); u = r.normal(0, .42, n); c = rows[e, :3] * (1, 1, 0) + hz * (NEAR + .15 + np.abs(r.normal(0, .5, n)))[:, None] + side * u[:, None]; v1 = vel[e] * (1, 1, 0) * r.uniform(.72, 1.3, n)[:, None] + side * (u * 2.4 + r.normal(0, .7, n))[:, None] + UP * (r.uniform(.5, 1., n) ** 2 * 3.4)[:, None]; size = .0009 + .0046 * r.random(n) ** 3.2
    def where(i): b = np.maximum((i - 1 - e) / 60., 0); p = c + v1 * b[:, None] - UP * (4.905 * b * b)[:, None]; q = v1 - UP * (9.81 * b)[:, None]; return p, q, size * (i - 1 >= e) * (p[:, 2] > -.02)
    return where
nm, motes = motes_(); mote_ = ns["plain"]("Mote", (.72, .70, .78), .02); swarms = [Swarm("Fine air", 21000, 1, fine_, cloud_of_air(21000, 5, False)), Swarm("Air", 900, 3, air_, cloud_of_air(900, 6, True)), Swarm("Strings of air", 700, 2, air_, strings_()), Swarm("Motes", nm, 1, mote_, motes), Swarm("Spray", 1100, 2, drop_, spray())]

# ---------------------------------------------------------------- picture
exec(compile(open(f"{FORGE}/forge_picture.py").read(), "forge_picture.py", "exec")); c = S.cycles; c.samples = opt("--s", 40); c.max_bounces, c.transmission_bounces, c.glossy_bounces, c.volume_bounces, c.transparent_max_bounces = 9, 8, 4, 1, 24; c.volume_biased = True; c.volume_step_rate = opt("--rate", 1.); c.volume_max_steps = 160; c.adaptive_threshold = .02; S.render.motion_blur_shutter = opt("--blur", .25) * .4; W_ = opt("--w", 1280); S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W_, W_ * 9 // 16, 100; im = S.render.image_settings; im.file_format = "PNG"; im.color_mode = "RGB"; im.color_depth = "8"; im.compression = 20
for o in bpy.data.objects: o.cycles.use_motion_blur = o.type == "CAMERA" or bool(o.get("guide")) or o in [s.o for s in swarms]
nums = [int(a) for a in args if a.isdigit()]; out = f"{SHOP}/" + opt("--out", "plunge"); os.makedirs(out + "-line", exist_ok=True); os.makedirs(out, exist_ok=True); only = [int(k_) for k_ in opt("--only", "").split(",") if k_]; said("ready")
def line(i):
    """Which part of the front glass is under water, 640 pixels wide: joins.py lays Cysense's film above it."""
    X, Y = np.meshgrid((np.arange(640) + .5) / 320 - 1, 1 - (np.arange(360) + .5) / 180); f = 18 / rows[i - 1, 6]; P = rows[i - 1, :3] + (np.stack([X * f, Y * f * 9 / 16, -np.ones_like(X)], -1) * NEAR) @ M[i - 1].T; h = level(P[..., 0], P[..., 1], i) - P[..., 2]; g = np.gradient(P[..., 2], axis=0).mean(); np.save(f"{out}-line/{i:04d}.npy", (h / abs(g)).astype("f4"))          # in pixels, above zero under water
for i in only or range(nums[0], nums[1] + 1, opt("--step", 1)):
    path = f"{out}/{i:04d}.png"
    if os.path.exists(path): continue
    settle(i); [s.settle(i) for s in swarms]; line(i); moment_(w_of(i)); S.render.filepath = f"{out}/part-{i:04d}.png"; door = open(os.environ["GPU_LOCK"]) if "GPU_LOCK" in os.environ else None
    if door: fcntl.flock(door, fcntl.LOCK_EX)
    a = time.time(); bpy.ops.render.render(write_still=True); os.replace(S.render.filepath, path); said("plunge", i, f"{time.time() - a:.1f}s"); door and door.close()
