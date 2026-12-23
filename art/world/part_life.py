
# ================================================================ geometry nodes in few words
def tag(o, name, a, kind="FLOAT", where="POINT"):
    a = np.asarray(a); x = o.data.attributes.new(name, kind, where); f = {"FLOAT": "value", "INT": "value", "FLOAT_VECTOR": "vector", "FLOAT_COLOR": "color"}[kind]
    if kind == "FLOAT_COLOR" and a.shape[-1] == 3: a = np.concatenate([a, np.ones((*a.shape[:-1], 1))], -1)
    x.data.foreach_set(f, a.astype("i4" if kind == "INT" else "f4").ravel())
class Geo:
    def __init__(s, name):
        s.t = bpy.data.node_groups.new(name, "GeometryNodeTree"); s.t.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); s.t.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); s.i, s.o = s.t.nodes.new("NodeGroupInput"), s.t.nodes.new("NodeGroupOutput"); s.geo = s.i.outputs[0]
    def n(s, kind, ins={}, **props):
        x = s.t.nodes.new(kind); [setattr(x, k, v) for k, v in props.items()]
        for k, v in ins.items():
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, x.inputs[k])
            else: put(s.t, x.inputs[k], v)
        return x
    def at(s, name, kind="FLOAT"): x = s.n("GeometryNodeInputNamedAttribute", data_type=kind); x.inputs["Name"].default_value = name; return E(s.t, next(o for o in x.outputs if o.enabled and o.name == "Attribute"), kind == "FLOAT_VECTOR")
    @property
    def T(s): return E(s.t, s.n("GeometryNodeInputSceneTime").outputs["Seconds"])
    @property
    def pos(s): return E(s.t, s.n("GeometryNodeInputPosition").outputs[0], True)
    def move(s, position=None, offset=None):
        x = s.n("GeometryNodeSetPosition", {"Geometry": s.geo, **({"Position": position} if position is not None else {}), **({"Offset": offset} if offset is not None else {})}); s.geo = x.outputs[0]
    def dress(s, col, kind, rot, size):
        c = s.n("GeometryNodeCollectionInfo"); c.inputs["Collection"].default_value = col; c.inputs["Separate Children"].default_value = True; c.inputs["Reset Children"].default_value = True
        x = s.n("GeometryNodeInstanceOnPoints", {"Points": s.geo, "Instance": c.outputs[0], "Rotation": rot, "Scale": size}); x.inputs["Pick Instance"].default_value = True; s.t.links.new(kind.k, x.inputs["Instance Index"]); s.geo = x.outputs[0]
    def on(s, o): s.t.links.new(s.geo, s.o.inputs[0]); m = o.modifiers.new("Nodes", "NODES"); m.node_group = s.t; return o
def dots(name, at): d = bpy.data.meshes.new(name); at = np.asarray(at, float).reshape(-1, 3); d.vertices.add(len(at)); d.vertices.foreach_set("co", at.astype("f4").ravel()); o = bpy.data.objects.new(name, d); S.collection.objects.link(o); return o
stands = {}
def stand(name, at, col, yaw=None, size=None, kind=None, to=None, pace=None, tilt=None, tip=None, root=None, light_=None, seed=0):
    """Copies of things from a collection set down on the ground; given somewhere to go and a pace, they walk there."""
    at = np.asarray(at, float).reshape(-1, 3); n = len(at); r = np.random.default_rng(seed + n)
    if not n: return None
    o = dots(name, at); full = lambda v, d: np.broadcast_to(np.asarray(d if v is None else v, float), (n,)); tag(o, "yaw", full(yaw, 0.) if yaw is not None else r.uniform(0, math.tau, n)); tag(o, "size", full(size, 1.)); tag(o, "kind", r.integers(0, 9999, n) if kind is None else np.broadcast_to(kind, (n,)), "INT"); tag(o, "tilt", np.zeros((n, 3)) if tilt is None else tilt, "FLOAT_VECTOR"); tag(o, "tip", np.broadcast_to((.5, .5, .5) if tip is None else tip, (n, 3)), "FLOAT_COLOR"); tag(o, "root", np.broadcast_to((.3, .3, .3) if root is None else root, (n, 3)), "FLOAT_COLOR"); tag(o, "light", full(light_, 1.))
    go = to is not None
    if go: tag(o, "to", np.asarray(to, float), "FLOAT_VECTOR"); tag(o, "pace", full(pace, .05)); tag(o, "phase", r.uniform(0, 1, n))
    if (col.name, go) not in stands:
        g = Geo("Stand " + col.name + (" walking" if go else ""))
        if go: k = (g.T * g.at("pace") + g.at("phase")).fract(); d = g.at("to", "FLOAT_VECTOR") - g.pos; g.move(offset=d * k + vec(g.t, 0., 0., (g.T * 5.2 + g.at("phase") * 40.).sin().abs() * .035))
        g.dress(col, g.at("kind", "INT"), vec(g.t, 0., 0., g.at("yaw")) + g.at("tilt", "FLOAT_VECTOR"), g.at("size")); g.t.links.new(g.geo, g.o.inputs[0]); stands[col.name, go] = g.t
    m = o.modifiers.new("Nodes", "NODES"); m.node_group = stands[col.name, go]; return o
def copy(ob, at, yaw=0., k=1., name=None):
    c = bpy.data.objects.new(name or ob.name, ob.data); S.collection.objects.link(c); c.location = at; c.rotation_euler = (0, 0, yaw) if np.ndim(yaw) == 0 else yaw; c.scale = (k,) * 3 if np.ndim(k) == 0 else k; return c

class Cards(Heap):
    """A heap whose number per point is called a, and which needs no picture coordinates."""
    def add(s, v, f, uv, a): super().add(v, f, np.zeros((len(v), 2)) if uv is None else uv, a)
    def done(s, name, mat, col=None, smooth_=True): return mesh(name, np.concatenate(s.v), np.concatenate(s.f), mat, smooth_, np.concatenate(s.uv), {"a": np.concatenate(s.a)}, col)

# ================================================================ water
def water(name, deep="#0b2a30", ripple=.5, size=1., flow=(0., 0.), rough=.05, foam="#cfe0dc", calm=0., glint=.5):
    deep = C_(deep)
    def make(t):
        q = now(t); T = q["time"]; p = node(t, "ShaderNodeNewGeometry", "Position", True); m = vec(t, T * flow[0], T * flow[1], T * .12); far = node(t, "ShaderNodeCameraData", "View Distance")
        a = noise(t, (p - m) * (.16 / size, .3 / size, .16 / size), 1., 4, .55); b = noise(t, (p - m * 1.6) * (.9 / size, 1.5 / size, .9 / size), 1., 4, .6); c = noise(t, (p + m) * (4.2 / size), 1., 3, .6); gust_ = smooth(t, .42, .66, noise(t, p * .012 - m * .02, 1., 4, .6)); near = 1. - smooth(t, 60. * size, 420. * size, far) * .72
        h = a * 1.1 + b * .34 + c * .07; f = attr(t, "foam", out="Fac"); w = smooth(t, .5, .62, f * .55 + noise(t, (p - m * 2.) * (1.4 / size), 1., 6, .7) * .55 - .12) * smooth(t, .02, .2, f)
        return surface(t, mix(t, w * .9, deep, C_(foam)), mix(t, w, rough, .7), h * (mix(t, gust_, .45 + .55 * (1 - calm), 1.) * near), ripple, .3 * size, glint)
    return material(name, make)
def fall(name, lip, down, width, out=(0, -1), seed=0, throw=6., layers=3, strength=1.):
    """A waterfall: from its lip it leaps outward, breaks into strands and drops, with mist where it lands."""
    r = np.random.default_rng(seed); hp = Cards(); o_ = np.array((*out, 0.)); o_ /= np.linalg.norm(o_); s_ = np.array((-o_[1], o_[0], 0.)); H = lip[2] - down
    for k in range(layers):
        n, m = 90, 26; v = np.linspace(0, 1, n)[:, None]; u = np.linspace(-1, 1, m)[None]; drop = v ** 1.3; w = width * (1 - .12 * k) * (1 + .35 * drop); ph = r.uniform(0, 9); P = np.array(lip) + s_ * ((u * w / 2)[..., None]) + o_ * ((throw * np.sqrt(drop) * (1 + .12 * k) + fbm2(u * 2.2 + ph, v * 5., 3, seed + k) * width * .1 * np.minimum(v * 6, 1) + k * .5)[..., None] + 0) - UP * (drop * H)[..., None]
        fade = (1 - np.abs(u) ** 3) * ss(0, .03, v) * (1 - .55 * v); hp.add(P.reshape(-1, 3), grid(n, m), np.stack([np.broadcast_to(u * w / 2 + ph * 9, (n, m)), np.broadcast_to(drop * H, (n, m))], -1).reshape(-1, 2), np.broadcast_to(fade * strength, (n, m)).ravel())
    return hp.done(name, cascade, None, True)
def cascade_(t):
    q = now(t); u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); f = attr(t, "a", out="Fac"); run = v - q["time"] * 16.; a = noise(t, vec(t, u * 1.5, run * .055, 0.), 1., 5, .62); b = noise(t, vec(t, u * 5.5, run * .16, 4.), 1., 4, .65); al = smooth(t, .34, .62, (a * .62 + b * .38) * (.45 + f * .75)) * smooth(t, 0., .14, f)
    b_ = t.nodes.new("ShaderNodeBsdfDiffuse"); put(t, b_.inputs[0], (.86, .92, .95)); l = t.nodes.new("ShaderNodeBsdfTranslucent"); put(t, l.inputs[0], (.8, .9, .95)); x = t.nodes.new("ShaderNodeMixShader"); x.inputs[0].default_value = .5; t.links.new(b_.outputs[0], x.inputs[1]); t.links.new(l.outputs[0], x.inputs[2]); g = t.nodes.new("ShaderNodeBsdfTransparent"); y = t.nodes.new("ShaderNodeMixShader"); put(t, y.inputs[0], al); t.links.new(g.outputs[0], y.inputs[1]); t.links.new(x.outputs[0], y.inputs[2]); return y.outputs[0]

cascade = material("Cascade", cascade_)

# ================================================================ mist, cloud and light you can see
def seen_only(t, alpha, color, power=1., add=False):
    """Light in the air: the eye sees it, nothing is lit or shaded by it."""
    e = emit(t, color, power); g = t.nodes.new("ShaderNodeBsdfTransparent"); a = (alpha * node(t, "ShaderNodeLightPath", "Is Camera Ray")).sat()
    if add: e = emit(t, color, a * power); x = t.nodes.new("ShaderNodeAddShader"); t.links.new(e, x.inputs[0]); t.links.new(g.outputs[0], x.inputs[1]); return x.outputs[0]
    x = t.nodes.new("ShaderNodeMixShader"); put(t, x.inputs[0], a); t.links.new(g.outputs[0], x.inputs[1]); t.links.new(e, x.inputs[2]); return x.outputs[0]
def bare(name, make):
    """A material without air in front of it, for the air itself."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(make(t), out.inputs[0]); m.cycles.emission_sampling = "NONE"; return m
def veil_(color=None, lit=None, scale=1., drift=.35):
    def make(t):
        q = now(t); p = node(t, "ShaderNodeNewGeometry", "Position", True); w = tuple(float(v) * drift for v in WIND); m = vec(t, q["time"] * w[0], q["time"] * w[1], q["time"] * -.05); f = attr(t, "a", out="Fac"); x = (p - m) * (.014 / scale, .014 / scale, .034 / scale); n = noise(t, x, 1., 6, .58); n2 = noise(t, x * 2.7 + 5., 1., 5, .6)
        al = smooth(t, .34, .74, n * .7 + n2 * .3 + (f - .5) * .32) * smooth(t, 0., .55, f); c = q["fog"] if color is None else C_(color); return seen_only(t, al * attr(t, "k", out="Fac"), mix(t, smooth(t, .4, .7, n2), c, C_(lit) if lit else c * 1.25), 1.)
    return make
def veils(name, cards, mat, eye=(0, 0)):
    """cards: (centre, width, height, strength). Sheets of mist that face the eye, one behind the other."""
    V, F, A, K = [], [], [], []; n, m = 9, 15; c = 0
    for at, w, h, k in cards:
        d = np.array((at[0] - eye[0], at[1] - eye[1], 0.)); d /= np.linalg.norm(d); s_ = np.array((d[1], -d[0], 0.)); u, v = np.meshgrid(np.linspace(-1, 1, m), np.linspace(-1, 1, n)); bow = (u * u) * -w * .06; P = np.array(at) + s_ * (u * w / 2)[..., None] + d * bow[..., None] + UP * (v * h / 2)[..., None]; V.append(P.reshape(-1, 3)); F.append(grid(n, m) + c); c += n * m; A.append(((1 - np.abs(u) ** 2.2) * (1 - np.abs(v) ** 2) ).ravel()); K.append(np.full(n * m, k))
    return mesh(name, np.concatenate(V), np.concatenate(F), mat, True, None, {"a": np.concatenate(A), "k": np.concatenate(K)})
def cloudsea(name, box, step, z, high, mat, holes=(), seed=0, size=240.):
    """A floor of cloud: heaped, rounded, bright on its crests, thinning to nothing round whatever stands up through it."""
    def f(X, Y):
        w1, w2 = fbm2(X / size * .9, Y / size * .9, 3, seed), fbm2(X / size * .9, Y / size * .9, 3, seed + 8); x, y = X / size + w1 * .5, Y / size + w2 * .5; h = 0; a = 1.; k = 0
        for o in range(6): h = h + (1 - np.minimum(cells2(x, y, seed + o, .95)[0] * 1.15, 1.) ** 2) * a; k += a; a *= .5; x, y = x * 2.05 + 3.1, y * 2.05 - 1.7
        return h / k + fbm2(X / size / 3, Y / size / 3, 3, seed + 30) * .5
    L = Land(box, step, f); h = np.clip(L.Z, 0, 1.3); L.Z = z + h * high; e = np.ones_like(h)
    for hx, hy, hr in holes: d = np.hypot(L.X - hx, L.Y - hy); e = np.minimum(e, ss(hr * .8, hr * 1.5, d + fbm2(L.X / 30, L.Y / 30, 3, seed + 40) * hr * .5)); L.Z += -high * .5 * (1 - ss(hr, hr * 2.2, d))
    P = np.stack([L.X, L.Y, L.Z], -1); return skin(name, P, mat, {"tall": h, "edge": e}, True), L
def cloud_(lit="#fff2df", dark="#8d95c0", glow=.25):
    def make(t):
        p = node(t, "ShaderNodeNewGeometry", "Position", True); h, e = attr(t, "tall", out="Fac"), attr(t, "edge", out="Fac"); n = noise(t, p, .02, 7, .62); c = mix(t, smooth(t, .25, .8, h + (n - .5) * .3), C_(dark), C_(lit)); b = surface(t, c, 1., n + noise(t, p, .11, 5, .6) * .3, .8, 6., 0., .45, c * glow); g = t.nodes.new("ShaderNodeBsdfTransparent"); x = t.nodes.new("ShaderNodeMixShader"); put(t, x.inputs[0], smooth(t, .1, .8, e + (n - .5) * .7)); t.links.new(g.outputs[0], x.inputs[1]); t.links.new(b, x.inputs[2]); return x.outputs[0]
    return make
def shafts(name, spots, down, length, width, color="#ffe9b8", power=.22, eye=(0, 0, 0), seed=0):
    """Beams of sun falling through leaves or cloud. down is the way the light travels."""
    r = np.random.default_rng(seed); d = np.array(down, float); d /= np.linalg.norm(d); hp = Cards()
    for at in spots:
        c = np.array(at, float); s_ = np.cross(d, c - np.array(eye)); s_ /= np.linalg.norm(s_); L, w = length * r.uniform(.7, 1.2), width * r.uniform(.4, 1.5); n, m = 14, 9; v, u = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]; P = c + d * (v * L)[..., None] + s_ * (u * w / 2 * (1 + v * .5))[..., None]; hp.add(P.reshape(-1, 3), grid(n, m), None, ((1 - u * u) ** 2 * ss(0, .12, v) * ss(1, .45, v) * r.uniform(.35, 1.)).ravel())
    def make(t): q = now(t); p = node(t, "ShaderNodeNewGeometry", "Position", True); f = attr(t, "a", out="Fac"); n_ = noise(t, p * .05 + vec(t, q["time"] * .06, 0., q["time"] * .03), 1., 4, .6); return seen_only(t, f * smooth(t, .25, .75, n_), C_(color), power, True)
    return hp.done(name, bare(name, make), None, True)
def cone_of_light(name, at, to, r0, r1, color, power):
    """What a lamp looks like in rain or mist: brightest along its middle, gone before it lands."""
    a, b = np.array(at, float), np.array(to, float); d = (b - a) / np.linalg.norm(b - a); s_ = np.cross(d, UP); s_ /= np.linalg.norm(s_); u_ = np.cross(s_, d); n, m = 24, 40; v, u = np.linspace(0, 1, n)[:, None], np.linspace(0, math.tau, m)[None]; r = r0 + (r1 - r0) * v; P = a + (b - a) * v[..., None] + s_ * (np.cos(u) * r)[..., None] + u_ * (np.sin(u) * r)[..., None]
    def make(t): q = now(t); p = node(t, "ShaderNodeNewGeometry", "Position", True); f = attr(t, "a", out="Fac"); face = node(t, "ShaderNodeLayerWeight", "Facing"); n_ = noise(t, p * .5 + vec(t, 0., q["time"] * .3, q["time"] * -1.4), 1., 4, .6); return seen_only(t, f * (1. - face) ** 2.2 * smooth(t, .2, .8, n_), C_(color), power, True)
    return skin(name, P, bare(name, make), {"a": np.broadcast_to((1 - v) ** 1.6 * ss(0, .02, v), (n, m))})
def gusts(name, paths, width=.5, speed=.16, color="#ffffff", power=1.1, alpha=.55, window=.34, seed=0):
    """The wind, painted: long tapering strokes, each of which shows only while a gust runs along it."""
    r = np.random.default_rng(seed); V, F, U, A, K, c = [], [], [], [], [], 0
    for p in paths:
        p = np.asarray(p, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = 140; u = np.linspace(0, 1, n); q_ = np.column_stack([np.interp(u * l[-1], l, p[:, i]) for i in range(3)]); d = np.gradient(q_, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); s_ = np.cross(d, UP); s_ /= np.linalg.norm(s_, axis=1, keepdims=True); up_ = np.cross(s_, d); tw = np.sin(u * 7 + r.uniform(0, 6)) * .9; w = width * r.uniform(.6, 1.4); side = s_ * np.cos(tw)[:, None] + up_ * np.sin(tw)[:, None]; k = np.array([-1, -.5, 0, .5, 1])
        P = q_[:, None] + side[:, None] * (k * w / 2)[None, :, None]; V.append(P.reshape(-1, 3)); F.append(grid(n, 5) + c); c += n * 5; U.append(np.stack([np.repeat(u[:, None], 5, 1), np.repeat(k[None], n, 0)], -1).reshape(-1, 2)); A.append(np.full(n * 5, r.uniform(0, 1))); K.append(np.full(n * 5, r.uniform(.8, 1.25)))
    def make(t):
        q = now(t); u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); ph, k = attr(t, "phase", out="Fac"), attr(t, "k", out="Fac"); h = (q["time"] * speed * k + ph).fract() * (1. + window * 1.4) - window * .2; b = h - u; body = smooth(t, 0., window * .12, b) * (1. - smooth(t, window * .25, window, b)); hair = noise(t, vec(t, u * 5., v * 2.6, ph * 9.), 1., 5, .7); edge = 1. - smooth(t, .15, 1., v.abs() + (hair - .5) * .9)
        return seen_only(t, body * edge * alpha * smooth(t, 0., .06, u) * (1. - smooth(t, .9, 1., u)), C_(color), power)
    return mesh(name, np.concatenate(V), np.concatenate(F), bare(name, make), True, np.concatenate(U), {"phase": np.concatenate(A), "k": np.concatenate(K)})

# ================================================================ small things on the wind
def fluff_(name, glow=.7, edge=1.):
    """Snow in the air: bright, and soft at its edges. edge: 2 for a clump that is only a breath at its rim, however long one looks at it."""
    def make(t):
        n, i = node(t, "ShaderNodeNewGeometry", "Normal", True), node(t, "ShaderNodeNewGeometry", "Incoming", True); x = t.nodes.new("ShaderNodeMixShader"); put(t, x.inputs[0], smooth(t, .1, .85 if edge == 1. else .98, n.dot(i).abs()) ** float(edge) * .92); t.links.new(t.nodes.new("ShaderNodeBsdfTransparent").outputs[0], x.inputs[1]); t.links.new(emit(t, inst(t, "tip"), glow), x.inputs[2]); return x.outputs[0]
    return material(name, make)
mote_ = lambda name, glow=0.: material(name, lambda t: surface(t, inst(t, "tip") * (.7 + .5 * rnd(t)), .6, spec=.2, through=.45) if not glow else emit(t, inst(t, "tip"), glow))
bits = {}
def bit(kind, mat, size=1.):
    """Shapes light enough to be carried: petal, leaf, fan (ginkgo), flake, clump (snow one can look at closely), streak (rain), spark."""
    c = collection("bits " + kind + mat.name); r = np.random.default_rng(5)
    for i in range(4):
        if kind == "streak": w = .0028 * size; v = np.array([(-w, 0, -.5), (w, 0, -.5), (w * .4, 0, .5), (-w * .4, 0, .5), (0, -w, -.5), (0, w, -.5), (0, w * .4, .5), (0, -w * .4, .5)]) * (1, 1, r.uniform(.35, .9)); f = np.array([(0, 1, 2, 3), (4, 5, 6, 7)])
        elif kind == "clump": b_, f = ball_(9, 12); k_ = r.normal(0, 1, (5, 3)); k_ /= np.linalg.norm(k_, axis=1)[:, None]; v = b_ * (1 + .34 * (np.exp(-((1 - b_ @ k_.T) / .3) ** 2) * r.uniform(-.6, 1., 5)).sum(1))[:, None] * r.uniform(.72, 1.15, 3) * size
        elif kind in ("flake", "spark"): a = np.linspace(0, math.tau, 7)[:-1]; v = np.vstack([np.column_stack([np.cos(a), np.sin(a), 0 * a]), (0, 0, .7), (0, 0, -.7)]) * size * r.uniform(.6, 1.3); f = np.array([(j, (j + 1) % 6, k) for j in range(6) for k in (6, 7)])
        else:
            k = {"petal": (.55, .1), "leaf": (.42, 0.), "fan": (.95, .22)}[kind]; a = np.linspace(-1, 1, 7); top = [(x * k[0] * math.cos(x * .9), .55 + .45 * math.cos(x * 1.2) - k[1] * (abs(x) < .1), .22 * x * x + r.uniform(-.1, .1)) for x in a]; v = np.array([(0, 0, 0)] + top) * size; f = np.array([(0, j + 1, j + 2) for j in range(6)])
        mesh(f"{kind}{i}{mat.name}", v, f, mat, True, np.zeros((len(v), 2)), where=c)
    return c
def drifting(name, n, col, velocity, box=(60, 60, 36), tints=((1, 1, 1),), size=(.6, 1.3), wobble=.5, spin=1.6, near=(1.2, 3.), seed=0, floor=None, ahead=.35, follow=None):
    """Petals, leaves, snow, rain or sparks, filling a box that goes wherever the camera goes without ever jumping."""
    r = np.random.default_rng(seed); o = dots(name, r.uniform(0, 1, (n, 3))); tag(o, "size", r.uniform(*size, n)); tag(o, "phase", r.uniform(0, math.tau, n)); tag(o, "kind", r.integers(0, 999, n), "INT"); tag(o, "slow", r.uniform(.75, 1.2, n)); tag(o, "turn", r.uniform(-1, 1, (n, 3)) if spin else np.zeros((n, 3)), "FLOAT_VECTOR"); tag(o, "tip", np.array([C_(c) for c in tints])[r.integers(0, len(tints), n)], "FLOAT_COLOR"); g = Geo(name); T, ph = g.T, g.at("phase"); L = tuple(float(v) for v in box)
    if follow is None: x = g.n("GeometryNodeObjectInfo", transform_space="RELATIVE"); x.inputs["Object"].default_value = cam; eye = E(g.t, x.outputs["Location"], True)
    else: eye = vec(g.t, *map(float, follow))
    c = eye + (0., L[1] * ahead, 0.); v = tuple(float(a) for a in velocity); inv = tuple(1. / a for a in L); w = g.pos * L + vec(g.t, *v) * (T * g.at("slow")) - c; f = w._v("MULTIPLY", inv)._v("FRACTION"); p = c + (f - .5) * L + vec(g.t, (T * 1.1 + ph).sin(), (T * .9 + ph * 1.7).sin(), (T * 1.4 + ph * 2.3).sin() * .5) * wobble; g.move(position=p); k = g.at("size") * smooth(g.t, near[0], near[1], (g.pos - eye).len())      # g.pos: where they are after the move
    if floor is not None: k = k * smooth(g.t, floor, floor + .3, g.pos.split()[2])
    if spin: turn = g.at("turn", "FLOAT_VECTOR") * (T * spin + ph)
    else: q_ = Vector(velocity).to_track_quat("-Z", "Y").to_euler(); turn = vec(g.t, *q_)
    g.dress(col, g.at("kind", "INT"), turn, k); o["passing"] = 1; return g.on(o)

# ================================================================ birds
def birds(name, n, at, heading_, speed=9., span=1.1, form="vee", color="#e9e6df", dark="#1c1c22", beat=9., seed=0, spread=(14, 5, 5), lap=60., glide=.0):
    """A flock that beats its wings and crosses the sky over and over. One mesh; the nodes do the flying."""
    r = np.random.default_rng(seed); q = np.array([(0, .55, 0), (.07, .1, 0), (0, -.55, 0), (-.07, .1, 0), (0, .1, .06), (0, .1, -.06), (.45, .18, 0), (.42, -.08, 0), (1., -.02, 0), (.8, -.16, 0), (-.45, .18, 0), (-.42, -.08, 0), (-1., -.02, 0), (-.8, -.16, 0), (.08, -.72, 0), (-.08, -.72, 0)]); f = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5), (1, 6, 7, 2), (6, 8, 9, 7), (10, 3, 2, 11), (12, 10, 11, 13), (2, 14, 15)]
    a = math.radians(heading_); fw, rt = np.array((math.sin(a), math.cos(a), 0)), np.array((math.cos(a), -math.sin(a), 0)); V, F, W, Pn, Ti = [], [], [], [], []
    for i in range(n):
        k = span * r.uniform(.85, 1.15); s_ = (i + 1) // 2 * (1 if i % 2 else -1); c = (rt * s_ * span * 1.9 - fw * abs(s_) * span * 1.6 + r.uniform(-.4, .4, 3) * span) if form == "vee" else r.normal(0, 1, 3) * spread; c = np.array(at) + c; V.append(c + (np.outer(q[:, 0], rt) + np.outer(q[:, 1], fw) + np.outer(q[:, 2], UP)) * k); F += [tuple(v + i * len(q) for v in g) for g in f]; W.append(np.abs(q[:, 0]) * k); Pn.append(np.full(len(q), r.uniform(0, math.tau))); Ti.append(np.abs(q[:, 0]))
    d = bpy.data.meshes.new(name); d.from_pydata(np.concatenate(V).tolist(), [], F); d.materials.append(material(name, lambda t: surface(t, mix(t, smooth(t, .55, .8, attr(t, "tipness", out="Fac")), C_(color), C_(dark)), .7, spec=.2, through=.3))); o = bpy.data.objects.new(name, d); S.collection.objects.link(o); tag(o, "wing", np.concatenate(W)); tag(o, "phase", np.concatenate(Pn)); tag(o, "tipness", np.concatenate(Ti)); g = Geo(name); T, w, ph = g.T, g.at("wing"), g.at("phase"); fl = (T * beat + ph - w * (1.1 / span)).sin(); go = ((T * speed) * (1. / lap)).fract() * lap - lap / 2
    g.move(offset=vec(g.t, *(float(v) for v in fw)) * go + vec(g.t, 0., 0., fl * w * .62 * (1. - glide) + w * .12 + (T * beat + ph + 1.57).sin() * -.05 * span)); o["passing"] = 1; return g.on(o)
