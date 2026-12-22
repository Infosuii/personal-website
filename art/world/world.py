"""The site's first flight, opening to DOOMSDAY, built from geometry and lit by path tracing.
blender -b --factory-startup -P world.py -- save|still F [F...]|film A B  [--w 1920] [--s 48]"""
import bpy, sys, json, gzip, math, os, struct, time
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from nodes import *
from mem import mem
D, ROOT = HERE + "/data/", os.path.dirname(os.path.dirname(HERE))
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["save"]
opt = lambda k, d: type(d)(args[args.index(k) + 1]) if k in args else d
rng = np.random.default_rng(7)
flight = json.load(open(D + "flight.json")); F = flight["frames"]
FPS = 24; exec(compile(open(HERE + "/rest.py").read(), HERE + "/rest.py", "exec")); N = len(F)
C = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])       # three's axes to Blender's
conv = lambda m: C @ np.array(m, float).reshape(-1, 4, 4).transpose(0, 2, 1)     # a list of three matrices, still y-up inside
up = lambda p: np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)
WIND = np.array([-.94, -.34, 0.])
lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5))

bpy.ops.wm.read_factory_settings(use_empty=True)
RATE = opt("--fps", 24); S = bpy.context.scene; S.render.fps = RATE; S.frame_start, S.frame_end = 1, math.ceil(N * RATE / FPS)     # --fps: how many frames a second to draw
kit = bpy.data.collections.new("Kit"); S.collection.children.link(kit); kit.hide_render = kit.hide_viewport = True

# ---------------------------------------------------------------- data
res, size = flight["res"], flight["size"]
H = np.fromfile(D + "heights.f32", "f4").reshape(res, res)
cover = {n: np.fromfile(D + n + ".u8", "u1").reshape(1024, 1024, 4)[..., :].astype("f4") / 255 for n in ("tip", "root", "soil", "kind")}
def field(a, x, z, s=size):
    n = a.shape[0]; u = np.clip((x / s + .5) * n - .5, 0, n - 1.001); v = np.clip((z / s + .5) * n - .5, 0, n - 1.001)
    i, j = u.astype(int), v.astype(int); f, g = u - i, v - j
    if a.ndim > 2: f, g = f[..., None], g[..., None]
    return (a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g

# ---------------------------------------------------------------- the hour: everything that changes with the light
def tree(name, ins, outs, kind="ShaderNodeTree"):
    t = bpy.data.node_groups.new(name, kind)
    for n, ty in ins: t.interface.new_socket(n, in_out="INPUT", socket_type=ty)
    for n, ty in outs: t.interface.new_socket(n, in_out="OUTPUT", socket_type=ty)
    return t, t.nodes.new("NodeGroupInput"), t.nodes.new("NodeGroupOutput")
names = ["above", "below", "zenith", "horizon", "glow", "fog", "cloudLit", "cloudDark", "discColor", "sun", "shape", "mist", "cloud", "disc"]
hour, _, o = tree("Hour", [], [(n, "NodeSocketVector") for n in names] + [("haze", "NodeSocketFloat"), ("time", "NodeSocketFloat")])
dial = {}
for i, n in enumerate(names):
    dial[n] = hour.nodes.new("ShaderNodeCombineXYZ"); hour.links.new(dial[n].outputs[0], o.inputs[i])
for i, n in enumerate(("haze", "time")):
    dial[n] = hour.nodes.new("ShaderNodeValue"); hour.links.new(dial[n].outputs[0], o.inputs[len(names) + i])
def now(t):
    g = group(t, hour); return {s.name: E(t, s, s.type == "VECTOR") for s in g.outputs}

sky, i_, o_ = tree("Sky", [("Dir", "NodeSocketVector")], [("Color", "NodeSocketVector")])
q = now(sky); d = E(sky, i_.outputs[0], True); dz = d.split()[2]
h = (dz + .015).sat(); sh = q["shape"].split(); s = d.dot(q["sun"]).max(0.)
flat = lambda v: (v * (1., 1., 0.)).unit()
c = mix(sky, 1. - (1. - h) ** sh[0], q["horizon"], q["zenith"])
side = (flat(d).dot(flat(q["sun"])) * .5 + .5).sat()
c = mix(sky, (sh[2] * ((h * -5.2).exp() * side ** sh[1] * .9 + .45 * s ** 26.)).sat(), c, q["glow"])
sky.links.new(c.k, o_.inputs[0])
skyat = lambda t, v: E(t, group(t, sky, v).outputs[0], True)

air, i_, o_ = tree("Air", [("Shader", "NodeSocketShader")], [("Shader", "NodeSocketShader")])
q = now(air); eye = node(air, "ShaderNodeNewGeometry", "Incoming", True) * -1.; far = node(air, "ShaderNodeCameraData", "View Distance")
pz = node(air, "ShaderNodeNewGeometry", "Position", True).split()[2]; ez = eye.split()
m = q["mist"].split(); k = (ez[2] * far * m[1]); k = k + (k.abs() * -1. + .003).max(0.)
eyez = pz - ez[2] * far
mist = m[0] * ((eyez - m[2]).max(-2.) * m[1] * -1.).exp() * far * ((1. - (k * -1.).exp()) / k)
depth = 1. - ((mist.min(14.) + q["haze"] * far) * -1.).exp()
depth = depth.max(smooth(air, 900., 3000., far) * (1. - smooth(air, 4., 40., pz)))
tint = mix(air, (1. - smooth(air, 500., 2600., far)) * .35, skyat(air, vec(air, ez[0], ez[1], ez[2].max(0.) * .35 + .015).unit()), q["fog"])
em = air.nodes.new("ShaderNodeEmission"); put(air, em.inputs[0], tint)
ms = air.nodes.new("ShaderNodeMixShader"); put(air, ms.inputs[0], (depth * node(air, "ShaderNodeLightPath", "Is Camera Ray")).sat())
air.links.new(i_.outputs[0], ms.inputs[1]); air.links.new(em.outputs[0], ms.inputs[2]); air.links.new(ms.outputs[0], o_.inputs[0])

def material(name, make):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
    out = t.nodes.new("ShaderNodeOutputMaterial"); g = group(t, air); sh = make(t)
    t.links.new(sh, g.inputs[0]); t.links.new(g.outputs[0], out.inputs[0]); return m
def surface(t, color, rough=.8, bump=None, strength=.5, dist=.05, spec=.3, through=0., emit=None, thin=None):
    b = t.nodes.new("ShaderNodeBsdfPrincipled"); put(t, b.inputs["Base Color"], color); put(t, b.inputs["Roughness"], rough); put(t, b.inputs["Specular IOR Level"], spec)
    if bump is not None:
        n = t.nodes.new("ShaderNodeBump"); put(t, n.inputs["Height"], bump); n.inputs["Strength"].default_value = strength; n.inputs["Distance"].default_value = dist; t.links.new(n.outputs[0], b.inputs["Normal"])
    if emit is not None: put(t, b.inputs["Emission Color"], emit); b.inputs["Emission Strength"].default_value = 1
    if not through: return b.outputs[0]
    # A leaf lets the light through and comes out warmer on the far side.
    l = t.nodes.new("ShaderNodeBsdfTranslucent"); put(t, l.inputs[0], color * (thin or 1.25))
    x = t.nodes.new("ShaderNodeMixShader"); x.inputs[0].default_value = through; t.links.new(b.outputs[0], x.inputs[1]); t.links.new(l.outputs[0], x.inputs[2]); return x.outputs[0]

# ---------------------------------------------------------------- the sky you see
W = bpy.data.worlds.new("Sky"); S.world = W; W.use_nodes = True; t = W.node_tree; t.nodes.clear()
q = now(t); d = node(t, "ShaderNodeTexCoord", "Generated", True).unit(); dx, dy, dz = d.split(); base = skyat(t, d)
over = 1. / (dz.max(0.) + .11); drift = q["time"] * .012
pl = vec(t, dx * over * .62 + drift, dy * over * .62, q["time"] * .006)
warp = noise(t, pl, .8, 3, .5, 1); w2 = pl + (warp - .5) * .9
dense = noise(t, w2 * (1., 1.55, 1.), 1.15, 9, .62); wisp = noise(t, w2 * (.55, 2.6, 1.), 2.4, 7, .66)
cl = q["cloud"].split(); body = dense * .72 + wisp * .33
shape_ = smooth(t, .99 - cl[0], .99 - cl[0] + cl[1] * .6 + .08, body)
toward = smooth(t, .0, .32, noise(t, w2 * (1., 1.55, 1.) + q["sun"] * .22, 1.15, 5, .6) * -1. + dense + .1)
s = d.dot(q["sun"]).max(0.)
lit = mix(t, toward, q["cloudDark"], q["cloudLit"]) * (.8 + .5 * s ** 8.) + q["discColor"] * (s ** 40. * .5)
c = mix(t, (shape_ * cl[2] * smooth(t, .0, .12, dz)).sat(), base, lit)
ds = q["disc"].split(); ang = (1. - s).max(0.) ** .5 * 1.41421
disc = 1. - smooth(t, ds[0] - .0015, ds[0] + .002, ang)
face = noise(t, d, 9., 5, .6)
c = c + q["discColor"] * (disc * ds[2] * .55 * (.86 + .24 * face) * (1. - .55 * shape_) + (ang * -16.).exp() * .55 + (ang * -5.).exp() * .12)
seen = t.nodes.new("ShaderNodeBackground"); put(t, seen.inputs[0], c)
felt = t.nodes.new("ShaderNodeBackground"); put(t, felt.inputs[0], base * .55 + mix(t, dz * .5 + .5, q["below"], q["above"]) * 1.25); felt.inputs[1].default_value = 1.
pick = t.nodes.new("ShaderNodeMixShader"); put(t, pick.inputs[0], node(t, "ShaderNodeLightPath", "Is Camera Ray"))
t.links.new(felt.outputs[0], pick.inputs[1]); t.links.new(seen.outputs[0], pick.inputs[2])
o = t.nodes.new("ShaderNodeOutputWorld"); t.links.new(pick.outputs[0], o.inputs[0])
W.cycles.sampling_method = "MANUAL"; W.cycles.sample_map_resolution = 512
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sun.data.angle = math.radians(.9); S.collection.objects.link(sun)

# ---------------------------------------------------------------- meshes
def mesh(name, v, f, mat, smooth_=True, uv=None, attrs={}, where=None, corner=None):
    me = bpy.data.meshes.new(name); v = np.asarray(v, "f4"); f = np.asarray(f, "i4")
    me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel())
    if f.size:
        k = f.shape[1]; me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.add(len(f))
        me.polygons.foreach_set("loop_start", np.arange(0, f.size, k, dtype="i4"))
        if uv is not None: me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(uv, "f4")[f.ravel()].ravel())
    for n, a in attrs.items():
        a = np.asarray(a, "f4"); kind = "FLOAT" if a.ndim == 1 else "FLOAT_VECTOR"
        me.attributes.new(n, kind, "POINT").data.foreach_set("value" if a.ndim == 1 else "vector", a.ravel())
    me.update(calc_edges=True)
    if f.size: me.polygons.foreach_set("use_smooth", np.full(len(f), smooth_))
    if mat: me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); (where or S.collection).objects.link(ob); return ob
class Heap:
    """Collects triangles from many small parts."""
    def __init__(s): s.v, s.f, s.uv, s.a, s.n = [], [], [], [], 0
    def add(s, v, f, uv, a):
        s.v.append(v); s.f.append(np.asarray(f) + s.n); s.uv.append(uv); s.a.append(np.full(len(v), a) if np.isscalar(a) else a); s.n += len(v)
    def done(s, name, mat, col, smooth_=True): return mesh(name, np.concatenate(s.v), np.concatenate(s.f), mat, smooth_, np.concatenate(s.uv), {"own": np.concatenate(s.a)}, col)
def ribbon(path, width, side, fold=0.):
    """A strip along a path: two rails, or three with a crease."""
    path = np.asarray(path); n = len(path); w = np.asarray(width)[:, None] * .5; up_ = np.cross(np.gradient(path, axis=0), side); up_ /= np.linalg.norm(up_, axis=1)[:, None] + 1e-9
    y = np.linspace(0, 1, n)
    if fold:
        v = np.concatenate([path - side * w + up_ * w * fold, path, path + side * w + up_ * w * fold]); uv = np.concatenate([np.stack([np.full(n, x), y], 1) for x in (0, .5, 1)]); rails = 3
    else: v = np.concatenate([path - side * w, path + side * w]); uv = np.concatenate([np.stack([np.full(n, x), y], 1) for x in (0, 1)]); rails = 2
    f = []
    for r in range(rails - 1):
        a = np.arange(n - 1) + r * n; b = a + n; f += [np.stack([a, b, b + 1], 1), np.stack([a, b + 1, a + 1], 1)]
    return v, np.concatenate(f), uv
def collection(name): c = bpy.data.collections.new(name); kit.children.link(c); return c

# ---------------------------------------------------------------- plants
inst = lambda t, n: attr(t, n, "INSTANCER", "Vector")
own = lambda t: attr(t, "own", out="Fac")
uvy = lambda t: node(t, "ShaderNodeUVMap", 0, True).split()[1]
rnd = lambda t: node(t, "ShaderNodeObjectInfo", "Random")
def grass_(t):
    y = uvy(t); a, b = inst(t, "root"), inst(t, "tip"); o = own(t)
    c = mix(t, y ** 1.3, a * .75, b) * (.68 + .62 * o); c = mix(t, smooth(t, .82, 1., o) * y * .7, c, (.42, .3, .13))
    return surface(t, c, .55, spec=.35, through=.45)
grass = material("Grass", grass_)
plume = material("Plume", lambda t: surface(t, mix(t, uvy(t), (.62, .36, .1), (1., .8, .46)) * (.72 + .35 * own(t)), .7, spec=.25, through=.6, thin=1.1))
stalk = material("Stalk", lambda t: surface(t, mix(t, uvy(t), (.1, .13, .035), (.36, .29, .13)), .5, through=.2))
def petal_(t):
    o = own(t); u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); r = rnd(t); rim = smooth(t, .1, .5, (u - .5).abs()); vein = noise(t, vec(t, u * 26., v * 2.2, r * 9.), 1., 3)
    c = mix(t, o, (.42, .004, .01), (.92, .035, .018)); c = c * mix(t, smooth(t, .0, .45, v), (.45, .4, .5), (1., 1., 1.)); c = c * (.72 + .5 * vein); c = mix(t, rim * smooth(t, .2, .9, v) * .55, c, (1., .16, .07))
    return surface(t, c * (.62 + .5 * r), .34, spec=.5, through=.4, thin=(1.25, 1.3, 1.1))
petal = material("Petal", petal_)
anther = material("Anther", lambda t: surface(t, (.95, .5, .12), .5))
green = material("Green", lambda t: surface(t, mix(t, uvy(t), (.05, .09, .02), (.17, .24, .06)), .45, through=.15))

def clump(name, col, n, spread, h, wide, rows=5):
    k = Heap()
    for i in range(n):
        r = spread * math.sqrt(rng.random()); a, yaw = rng.random(2) * math.tau; hh = h * (.5 + .6 * rng.random() ** .7); lean = .1 + .5 * rng.random() ** 1.5; bend = .15 + .75 * rng.random() ** 1.6
        y = np.linspace(0, 1, rows); out = np.array([math.cos(yaw), math.sin(yaw), 0]) + WIND * .35; out /= np.linalg.norm(out); side = np.cross(out, (0, 0, 1.)); side /= np.linalg.norm(side)
        reach = hh * (lean * y + bend * y ** 2.4); path = np.array([math.cos(a) * r, math.sin(a) * r, 0]) + out * reach[:, None] * .75 + np.array([0, 0, 1.]) * (hh * (y - .28 * bend * y ** 3))[:, None]
        k.add(*ribbon(path, wide * (.7 + .6 * rng.random()) * np.maximum(.04, 1 - y ** 2.2) * (.75 + .5 * np.sin(y * 2.6)), side, .35), rng.random())
    return k.done(name, grass, col)
near, mid, away = collection("grass near"), collection("grass mid"), collection("grass far")
for i in range(5): clump(f"g{i}", near, 46, .3, 1., .013)
for i in range(4): clump(f"m{i}", mid, 60, .8, 1., .03, 4)
for i in range(4): clump(f"f{i}", away, 60, 2.1, 1., .1, 3)

def susuki(name, col, racemes, hairs, wide=.004, hair=.02):
    st, pl_ = Heap(), Heap(); y = np.linspace(0, 1, 7); lean = .06 + .1 * rng.random(); side = np.array([0, 1., 0])
    path = np.stack([lean * y ** 2.2, .02 * np.sin(y * 3), y * .74], 1); st.add(*ribbon(path, np.full(7, .009 if racemes > 9 else .02), side, .8), .5); top = path[-1]
    for i in range(5 if racemes > 9 else 0):
        a = rng.random() * math.tau; o = np.array([math.cos(a), math.sin(a), 0]); hh = .3 + .4 * rng.random(); p = o * .02 + o * (.32 * y ** 2)[:, None] * hh * 1.6 + np.array([0, 0, 1.]) * (hh * (y - .3 * y ** 3))[:, None]
        st.add(*ribbon(p, .013 * (1 - y ** 2 * .95), np.cross(o, (0, 0, 1.)), .4), .5)
    for i in range(racemes):
        u = i / racemes; a = rng.normal(0, .6); o = np.array([math.cos(a), math.sin(a) * .8, 0]); l = .36 * (1 - .35 * u) * (.8 + .4 * rng.random()); z0 = top + np.array([lean * .1, 0, .16 * u]); yy = np.linspace(0, 1, 6)
        p = z0 + o * (l * (.16 * yy + .52 * yy ** 2.2))[:, None] + np.array([0, 0, 1.]) * (l * (1.02 * yy - .4 * yy ** 2.6))[:, None]
        pl_.add(*ribbon(p, np.full(6, wide), np.cross(o, (0, 0, 1.)) + 1e-6, 0), rng.random())
        for j in range(hairs):
            v = (j + rng.random()) / hairs; c = np.array([np.interp(v, yy, p[:, m]) for m in range(3)]); di = np.array([np.interp(min(1, v + .12), yy, p[:, m]) for m in range(3)]) - c + 1e-5; di /= np.linalg.norm(di)
            sp = rng.normal(size=3); sp -= di * (sp @ di); sp /= np.linalg.norm(sp); tip = c + (di * .8 + sp * .55) * hair * (1.15 - .5 * v) * (.8 + .5 * rng.random()); sd = np.cross(di, sp) * hair * .12
            pl_.add(np.array([c, (c + tip) / 2 + sd, tip, (c + tip) / 2 - sd]), [[0, 1, 2], [0, 2, 3]], np.array([[.5, .4 + .4 * v], [0, .8], [.5, 1], [1, .8]]), rng.random())
    a = st.done(name, stalk, col); b = pl_.done(name + "p", plume, None); join(a, b)
def join(a, b):
    n = len(a.data.materials); 
    for o in bpy.context.selected_objects: o.select_set(False)
    # Merged by hand: operators want a visible layer, and the kit is hidden.
    va, vb = [np.empty(len(o.data.vertices) * 3, "f4") for o in (a, b)]; a.data.vertices.foreach_get("co", va); b.data.vertices.foreach_get("co", vb)
    fa, fb = [np.empty(len(o.data.loops), "i4") for o in (a, b)]; a.data.loops.foreach_get("vertex_index", fa); b.data.loops.foreach_get("vertex_index", fb)
    ua, ub = [np.empty(len(o.data.loops) * 2, "f4") for o in (a, b)]; a.data.uv_layers[0].data.foreach_get("uv", ua); b.data.uv_layers[0].data.foreach_get("uv", ub)
    ia, ib = [np.empty(len(o.data.polygons), "i4") for o in (a, b)]; a.data.polygons.foreach_get("material_index", ia); b.data.polygons.foreach_get("material_index", ib)
    oa, ob = [np.empty(len(o.data.vertices), "f4") for o in (a, b)]; a.data.attributes["own"].data.foreach_get("value", oa); b.data.attributes["own"].data.foreach_get("value", ob)
    name, col, mats = a.name, a.users_collection[0], list(a.data.materials) + list(b.data.materials)
    bpy.data.objects.remove(a); bpy.data.objects.remove(b)
    o = mesh(name, np.concatenate([va, vb]).reshape(-1, 3), np.concatenate([fa, fb + len(va) // 3]).reshape(-1, 3), None, True, None, {"own": np.concatenate([oa, ob])}, col)
    o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate([ua, ub])); [o.data.materials.append(m) for m in mats]
    o.data.polygons.foreach_set("material_index", np.concatenate([ia, ib + n])); o.name = name; return o
plumes, plumesfar = collection("susuki"), collection("susuki far")
for i in range(5): susuki(f"s{i}", plumes, 26, 34, .003, .017)
for i in range(4): susuki(f"t{i}", plumesfar, 7, 5, .022, .1)

def lily(name, col, full=2, open_=1.):
    """Lycoris radiata: a bare stalk, a ring of florets, petals rolled right back, stamens arching far past them.  2 stands right in front of you, 1 is nearby, 0 far."""
    st, pe, an = Heap(), Heap(), Heap(); ys = 9 if full > 1 else 5; y = np.linspace(0, 1, ys); bow = rng.normal(0, .035, 2); tall = .56; top = np.array([*bow, tall]); stem = np.stack([bow[0] * y ** 2, bow[1] * y ** 2, tall * y], 1)
    if full > 1:
        ang = np.arange(8) / 8 * math.tau; ring = np.stack([np.cos(ang), np.sin(ang), 0 * ang], 1); v = np.concatenate([p + ring * (.0052 - .0016 * u) for p, u in zip(stem, y)]); f = np.concatenate([np.concatenate([np.stack([i * 8 + np.arange(8), i * 8 + (np.arange(8) + 1) % 8, i * 8 + 8 + (np.arange(8) + 1) % 8], 1), np.stack([i * 8 + np.arange(8), i * 8 + 8 + (np.arange(8) + 1) % 8, i * 8 + 8 + np.arange(8)], 1)]) for i in range(ys - 1)]); st.add(v, f, np.repeat(np.stack([y * 0 + .5, y], 1), 8, 0), .5)
    else:
        for s_ in ((1., 0, 0), (0, 1., 0)): st.add(*ribbon(stem, np.full(ys, .01 if full else .02), np.array(s_)), .5)
    nf = 7 if full else 5; tone = rng.random() * .35
    for f in range(nf):
        a = f / nf * math.tau + rng.normal(0, .1); ri = rng.normal(.3, .13); out = np.array([math.cos(a), math.sin(a), 0]); axis = out * math.cos(ri) + np.array([0, 0, math.sin(ri)]); u1 = np.cross(axis, (0, 0, 1.)); u1 /= np.linalg.norm(u1); u2 = np.cross(u1, axis); heart = top + axis * .034; bl = open_ * rng.uniform(.85, 1.1)
        if full: st.add(*ribbon(np.array([top, top + axis * .018, heart + axis * .012]), np.array([.004, .0045, .007]), u1, .7), .5); st.add(*ribbon(np.array([top, top + axis * .018, heart + axis * .012]), np.array([.004, .0045, .007]), u2, .7), .5)
        np_ = 6 if full else 4; m_ = (15, 5, 4)[2 - full] if full != 1 else 8
        for p in range(np_):
            b = p / np_ * math.tau + .3; r = u1 * math.cos(b) + u2 * math.sin(b); v = np.linspace(0, 1, m_); L = .075 * rng.uniform(.88, 1.1); ph = rng.random() * 6.28
            # Integrate the turn of the petal: straight at the throat, then it rolls over and back under itself.
            th = .25 + 4.3 * bl * v ** 1.25; st_ = np.gradient(v) * L; pa = heart + np.cumsum(axis * (np.cos(th) * st_)[:, None] + r * (np.sin(th) * st_)[:, None], 0); wav = np.cross(axis, r); pa = pa + wav * (.0032 * np.sin(v * 9 + ph) * v)[:, None]
            w = (.0098 if full else .02) * np.sin(np.pi * np.clip(v * .93 + .07, 0, 1)) ** .7 * (1 + .16 * np.sin(v * 27 + ph)); pe.add(*ribbon(pa, w, wav, .55), np.clip(tone + rng.uniform(.1, .6), 0, 1))
        ns = 7 if full else 3
        for s_ in range(ns):
            b = math.pi / 2 + (s_ / (ns - 1) - .5) * 2.1 + rng.normal(0, .12); r = u1 * math.cos(b) * .8 + u2 * (.25 + .75 * abs(math.sin(b))); v = np.linspace(0, 1, (12, 7, 3)[2 - full]); L = rng.uniform(.135, .175) * (.55 + .45 * open_)
            pa = heart + axis * (L * .92 * v)[:, None] + r * (L * (.16 * v + .2 * v ** 2))[:, None] + np.array([0, 0, 1.]) * (L * (.42 * v ** 2.4 - .16 * v))[:, None]; w = np.full(len(v), (.0016, .002, .005)[2 - full]) * (1.15 - .4 * v)
            pe.add(*ribbon(pa, w, np.cross(axis, (0, 0, 1.))), .9)
            if full > 1: pe.add(*ribbon(pa, w, np.cross(np.cross(axis, (0, 0, 1.)), axis)), .9)
            if full: 
                e = pa[-1]; w = u1 * .0052; h_ = np.array([0, 0, .0021]); k_ = axis * .0018; an.add(np.array([e - w, e + h_, e + w, e - h_, e + k_, e - k_]), [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5], [0, 3, 5]], np.zeros((6, 2)), .5)
    o = join(st.done(name, green, col), pe.done(name + "p", petal, None))
    if full: o = join(o, an.done(name + "a", anther, None))
    return o
lilies, liliesfar, heroes = collection("lily"), collection("lily far"), collection("lily hero")
for i in range(6): lily(f"l{i}", lilies, 1, (1., 1., .95, 1.05, .8, .45)[i])
for i in range(4): lily(f"k{i}", liliesfar, 0)
for i in range(6): lily(f"h{i}", heroes, 2, (1., 1.05, .96, 1., .88, .5)[i])

# ---------------------------------------------------------------- leaves
def maple_(t):
    l = attr(t, "light", "INSTANCER", "Fac"); o = own(t); c = mix(t, (l * .75 + o * .4 - .1).sat(), (.6, .014, .01), (1., .09, .02)); c = mix(t, smooth(t, .86, 1.05, o * .5 + l * .55) * .6, c, (.95, .2, .02))
    return surface(t, c, .42, spec=.4, through=.6, thin=(1.6, 2.2, 1.6))
maple = material("Maple", maple_)
needle = material("Needle", lambda t: surface(t, mix(t, own(t) * .7 + .3 * uvy(t), (.008, .016, .009), (.06, .1, .035)), .5, spec=.4, through=.12))
def cedar_(t): return surface(t, mix(t, own(t), (.006, .014, .01), (.055, .085, .035)) * (.7 + .7 * rnd(t)), .65, through=.15)
cedar = material("Cedar", cedar_)
def scrub_(t):
    o = own(t); return surface(t, mix(t, (o * 1.1 - .1).sat(), inst(t, "root") * .5, inst(t, "tip") * (.7 + .6 * rnd(t))), .6, through=.4)
scrub = material("Scrub", scrub_)
def bark_(t):
    p = node(t, "ShaderNodeUVMap", 0, True); g = noise(t, p * (1.3, .5, 1.), 2.2, 8, .7); r = noise(t, p * (6., .9, 1.), 1.6, 6, .65); P = node(t, "ShaderNodeNewGeometry", "Position", True); up_ = node(t, "ShaderNodeNewGeometry", "Normal", True).split()[2]
    c = mix(t, r, (.018, .011, .009), (.13, .088, .066)); c = mix(t, smooth(t, .45, .65, noise(t, P, 1.7, 5)) * smooth(t, .1, .8, up_) * .7, c, (.06, .08, .025))
    return surface(t, c, .85, r * .8 + g * .3, .9, .05)
bark = material("Bark", bark_)
def leaf7():
    """A Japanese maple leaf: seven lobes with a crease in each, cupped a little."""
    lobes = [(0, 1.), (.62, .94), (-.62, .94), (1.22, .76), (-1.22, .76), (1.95, .44), (-1.95, .44)]; lobes.sort(); v, f, uv = [(0, 0, 0)], [], [(.5, 0)]
    for i, (a, l) in enumerate(lobes):
        b = len(v)
        for da, r, z in ((-.2, .52 * l, .03), (0, l, -.16 * l), (.2, .52 * l, .03), (0, .5 * l, -.045)): v.append((math.sin(a + da) * r, math.cos(a + da) * r, z)); uv.append((.5, r))
        f += [(0, b, b + 3), (0, b + 3, b + 2), (b, b + 1, b + 3), (b + 3, b + 1, b + 2)]
        if i: f.append((0, b - 2, b))
    return np.array(v), np.array(f), np.array(uv)
LV, LF, LU = leaf7()
def frame(z, spin):
    z = z / np.linalg.norm(z); a = np.cross(z, (0, 1., 0) if abs(z[1]) < .9 else (1., 0, 0)); a /= np.linalg.norm(a); b = np.cross(z, a); return np.stack([a * math.cos(spin) + b * math.sin(spin), b * math.cos(spin) - a * math.sin(spin), z], 1)
sprays, tufts, crowns, bushes = [collection(n) for n in ("maple spray", "pine tuft", "cedar", "scrub")]
for i in range(7):
    k = Heap()
    for j in range(30):
        r = math.sqrt((j + .5) / 30) * .98; a = j * 2.4 + rng.normal(0, .3); p = np.array([math.cos(a) * r, math.sin(a) * r, rng.normal(0, .13) - .22 * r * r]); z = np.array([math.cos(a) * r * .5, math.sin(a) * r * .5, 1.]) + rng.normal(0, .33, 3)
        k.add(p + (LV * (.17 + .09 * rng.random())) @ frame(z, -a + math.pi / 2 + rng.normal(0, .5)).T, LF, LU, rng.random())
    k.done(f"sp{i}", maple, sprays, False)
def needles(name, col, tuft_n, n, reach, mat):
    k = Heap()
    for j in range(tuft_n):
        r = math.sqrt((j + .3) / tuft_n) * .72; a = j * 2.4 + rng.random(); c = np.array([math.cos(a) * r, math.sin(a) * r, .1 - .25 * r * r + rng.normal(0, .05)])
        for q_ in range(n):
            d_ = rng.normal(size=3); d_[2] = abs(d_[2]) * .9 + .1; d_ += np.array([math.cos(a), math.sin(a), 0]) * r * .6; d_ /= np.linalg.norm(d_); s_ = np.cross(d_, rng.normal(size=3)); s_ /= np.linalg.norm(s_); l = reach * (.75 + .4 * rng.random())
            k.add(np.array([c - s_ * .0045, c + s_ * .0045, c + d_ * l - np.array([0, 0, .03])]), [[0, 1, 2]], np.array([[0, 0], [1, 0], [.5, 1]]), rng.random())
    k.done(name, mat, col, False)
for i in range(5): needles(f"pn{i}", tufts, 11, 70, .34, needle)
def conifer(name, h, wide, open_):
    """A sugi: a straight mast, boughs in loose whorls that dip and lift again, each one shelved with foliage."""
    k = Heap(); y = np.linspace(0, 1, 6)
    for s_ in ((1., 0, 0), (0, 1., 0)): k.add(*ribbon(np.stack([y * 0, y * 0, y * h], 1), .55 * (1 - y * .93), np.array(s_)), 0.)
    z = h * .16; turn = 0
    while z < h * .985:
        u = z / h; r = wide * (1 - u) ** .72 * (.78 + .4 * rng.random()) * min(1, .45 + (u - .1) * 3) + .12
        for b in range(5 if u < .8 else 4):
            turn += 2.4 + rng.normal(0, .2); o = np.array([math.cos(turn), math.sin(turn), 0]); rr = r * (.65 + .5 * rng.random()); m_ = int(9 + rr * 11 * open_)
            for j in range(m_):
                v = ((j + rng.random()) / m_) ** .75; p = o * rr * v + np.array([0, 0, z - rr * (.42 * v - .3 * v * v) + rng.normal(0, .07)]); sd = np.cross(o, (0, 0, 1.)); p = p + sd * rng.normal(0, .23 * rr * (1.1 - v * .6)); l = .3 + .22 * rng.random()
                d_ = o * .8 + sd * rng.normal(0, .6) + np.array([0, 0, -.35 + rng.normal(0, .25)]); d_ /= np.linalg.norm(d_); w = np.cross(d_, rng.normal(size=3) * .5 + np.array([0, 0, 1.])); w /= np.linalg.norm(w)
                k.add(np.array([p, p + d_ * l * .4 + w * l * .24, p + d_ * l * 1.2, p + d_ * l * .4 - w * l * .24]), [[0, 1, 2], [0, 2, 3]], np.array([[.5, 0], [0, .5], [.5, 1], [1, .5]]), min(1., .15 + .75 * v * rng.random() + .25 * u))
        z += h * (.021 + .012 * (1 - u))
    k.done(name, cedar, crowns, False)
for i, (h_, w_) in enumerate(((20.6, 2.7), (19.4, 3.1), (20., 2.3), (18.6, 3.4))): conifer(f"c{i}", h_, w_, 1.)
for i in range(5):
    k = Heap(); lumps = [(rng.normal(0, .42, 2), .42 + .25 * rng.random(), .32 + .16 * rng.random()) for _ in range(8)]
    for (xy, zc, r) in lumps:
        for j in range(330):
            d_ = rng.normal(size=3); d_ /= np.linalg.norm(d_); d_[2] = abs(d_[2]) if rng.random() < .75 else d_[2]; p = np.array([*xy, zc]) + d_ * r * (.72 + .33 * rng.random()) * np.array([1.15, 1.15, .85])
            if p[2] < .02: continue
            e = d_ + rng.normal(0, .55, 3); fr = frame(e, rng.random() * 6.28); l = .05 + .03 * rng.random()
            k.add(p + np.array([[0, -l, 0], [l * .62, 0, .012], [0, l, 0], [-l * .62, 0, .012]]) @ fr.T, [[0, 1, 2], [0, 2, 3]], np.array([[.5, 0], [0, .5], [.5, 1], [1, .5]]), min(1., .12 + .55 * p[2] + .35 * rng.random()))
    k.done(f"b{i}", scrub, bushes, False)

# ---------------------------------------------------------------- one way to plant anything, all of it in the wind
G, gi, go = tree("Plant", [("Geometry", "NodeSocketGeometry"), ("Kind", "NodeSocketCollection"), ("Lean", "NodeSocketFloat"), ("Shiver", "NodeSocketFloat")], [("Geometry", "NodeSocketGeometry")], "GeometryNodeTree")
def g_(kind, **kw):
    n = G.nodes.new(kind); [setattr(n, a, b) for a, b in kw.items()]; return n
def named(n, ty): x = g_("GeometryNodeInputNamedAttribute", data_type=ty); x.inputs[0].default_value = n; return x.outputs[0]
info = g_("GeometryNodeCollectionInfo"); G.links.new(gi.outputs[1], info.inputs[0]); info.inputs[1].default_value = info.inputs[2].default_value = True
tm = g_("GeometryNodeInputSceneTime").outputs[0]; T = E(G, tm); P = E(G, g_("GeometryNodeInputPosition").outputs[0], True); ph = E(G, named("phase", "FLOAT"))
flow = P * (1., 1., .3) - T * vec(G, float(WIND[0]) * 11, float(WIND[1]) * 11, 0.)
big = noise(G, flow, .035, 2, .5); small = noise(G, flow + T * vec(G, -4., -3., 0.), .21, 1, .5)
gust = smooth(G, .36, .72, big * .75 + small * .3)
lean = E(G, gi.outputs[2]) * (.25 + 1.15 * gust); shiver = E(G, gi.outputs[3]) * (.3 + gust) * ((T * (5. + 2. * ph) + ph * 40.).sin() + .5 * (T * 9.7 + ph * 71.).sin())
def turn_(axis, ang):
    n = g_("FunctionNodeAxisAngleToRotation"); n.inputs[0].default_value = axis; G.links.new(ang.k, n.inputs[1]); return n.outputs[0]
def then(a, b): n = g_("FunctionNodeRotateRotation", rotation_space="GLOBAL"); G.links.new(a, n.inputs[0]); G.links.new(b, n.inputs[1]); return n.outputs[0]
e2r = g_("FunctionNodeEulerToRotation"); G.links.new(named("rot", "FLOAT_VECTOR"), e2r.inputs[0])
axis = tuple(np.cross((0, 0, 1.), WIND / np.linalg.norm(WIND))); rot = then(then(e2r.outputs[0], turn_(axis, lean + shiver * .6)), turn_(tuple(WIND / np.linalg.norm(WIND)), shiver))
iop = g_("GeometryNodeInstanceOnPoints"); 
for a, b in ((gi.outputs[0], "Points"), (info.outputs[0], "Instance"), (named("pick", "INT"), "Instance Index"), (rot, "Rotation"), (named("scale", "FLOAT_VECTOR"), "Scale")): G.links.new(a, iop.inputs[b])
iop.inputs["Pick Instance"].default_value = True; G.links.new(iop.outputs[0], go.inputs[0])
idents = {s.name: s.identifier for s in G.interface.items_tree if s.in_out == "INPUT"}
tally = {}
def plant(name, at, kind, rot, scale, lean=.12, shiver=.03, **attrs):
    n = len(at); 
    if not n: return
    scale = np.asarray(scale, "f4"); scale = np.repeat(scale[:, None], 3, 1) if scale.ndim == 1 else scale
    ob = mesh(name, at, np.zeros((0, 3)), None, attrs={"rot": rot, "scale": scale, "phase": rng.random(n), **attrs})
    ob.data.attributes.new("pick", "INT", "POINT").data.foreach_set("value", rng.integers(0, len(kind.objects), n).astype("i4"))
    m = ob.modifiers.new("Plant", "NODES"); m.node_group = G; [setattr(getattr(m.properties.inputs, idents[k]), "value", v) for k, v in (("Kind", kind), ("Lean", lean), ("Shiver", shiver))]; tally[name] = n; return ob

# ---------------------------------------------------------------- where things grow
def course(G):
    """Where the camera goes. The world grows around the whole flight, FILM, even when only a resting view of it is drawn."""
    global cams, eyes, axes, proj, shift
    cams = conv([f["cam"] for f in G]); eyes = cams[:, :3, 3]; axes = np.stack([cams[:, :3, 0], cams[:, :3, 1], -cams[:, :3, 2]], 1); proj = np.array([(f["proj"][0], f["proj"][5]) for f in G]); shift = np.array([(f["proj"][8], f["proj"][9]) for f in G])
course(FILM)
def seen_(p, margin, step=6):
    """How near the camera ever gets to each spot while it is in the picture."""
    best = np.full(len(p), 1e9, "f4")
    for i in range(0, len(eyes), step):
        r = p - eyes[i]; x, y, z = (r @ axes[i].T).T; dist = np.linalg.norm(r, axis=1); ok = (z > -margin) & (np.abs(x) < z / proj[i, 0] * 1.18 + margin) & (np.abs(y) < z / proj[i, 1] * 1.25 + margin); best[ok] = np.minimum(best[ok], dist[ok])
    return best
def scatter(per, lo, hi, margin):
    """Even, jittered spots that the camera passes between lo and hi metres away."""
    step = per ** -.5; a, b = eyes.min(0)[:2] - hi, eyes.max(0)[:2] + hi; gx, gy = np.meshgrid(np.arange(a[0], b[0], step), np.arange(a[1], b[1], step)); p = np.stack([gx.ravel(), gy.ravel()], 1) + rng.random((gx.size, 2)) * step
    coarse = np.min([np.hypot(*(p - e[:2]).T) for e in eyes[::14]], 0); p = p[coarse < hi + 6]
    z = field(H, p[:, 0], -p[:, 1]); q_ = np.column_stack([p, z]).astype("f4"); d_ = seen_(q_, margin); near_ = np.min([np.linalg.norm(q_ - e, axis=1) for e in eyes[::3]], 0); ok = (d_ >= lo) & (d_ < hi) & (z > .4) & (near_ > 1.45); return q_[ok], d_[ok]
def ground(p):
    x, z = p[:, 0], -p[:, 1]; c_ = {n: field(a, x, z) for n, a in cover.items()}; g = [field(H, x + dx, z + dz) for dx, dz in ((1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5))]; slope = np.hypot((g[0] - g[1]) / 3, (g[2] - g[3]) / 3)
    free = clear_(p); red = hill_(p); tip_, root_ = shade_(p, c_["tip"][:, :3] ** 2, c_["root"][:, :3] ** 2); return tip_, root_, c_["tip"][:, 3] * 2, c_["root"][:, 3] * free, np.maximum(c_["soil"][:, 3], red) * free, np.maximum(c_["kind"][:, 2], red), c_["kind"][:, 3] * (1 - red * .75), slope
def sow(name, per, lo, hi, kind, grow, base=1.):
    p, d_ = scatter(per, lo, hi, 3.); tip, root, tall, dense, flora, lil, sus, slope = ground(p); ok = (rng.random(len(p)) < dense) & (tall > .06); p, tip, root, tall = p[ok], tip[ok], root[ok], tall[ok]; n = len(p)
    s = tall * (.8 + .45 * rng.random(n)); wide = grow * (.85 + .3 * rng.random(n)); plant(name, p - (0, 0, .03), kind, np.column_stack([rng.normal(0, .05, (n, 2)), rng.normal(0, .5, n)]), np.column_stack([wide, wide, s]), .1, .025, tip=tip, root=root)
def patches(p, scale, seed=0.):
    """Smooth random 0..1 over the ground, for drifts of flowers with gaps between."""
    from mathutils import noise as mn; return np.array([mn.noise((float(a) * scale + seed, float(b) * scale, seed)) for a, b in p[:, :2]]) * .5 + .5
def bloom(name, per, lo, hi, kind, which, size_, lean, shiver, drift=0.):
    p, d_ = scatter(per, lo, hi, 2.); g = ground(p); chance = g[4] * g[5 + which] * (1.15 if which else 1.7)
    if drift: k = patches(p, .16) * .65 + patches(p, .55, 7.) * .35; chance = np.minimum(chance, 1.) * (1 - drift + drift * np.clip((k - .4) * 7, 0, 1.25))
    ok = rng.random(len(p)) < chance; p = p[ok]; n = len(p); yaw = math.atan2(WIND[1], WIND[0]) + rng.normal(0, .55, n) if which else rng.random(n) * math.tau
    plant(name, p - (0, 0, .03), kind, np.column_stack([rng.normal(0, .07, (n, 2)), yaw]), size_ * (.72 + .5 * rng.random(n)), lean, shiver)
q_ = opt("--thin", 1.)
if "print" in args: [print("L", i, [[round(v, 3) for v in F[i]["light"][a:a + 3]] for a in (16, 19, 3, 6, 9, 22, 29, 33, 36, 12, 39, 43)], [round(F[i]["light"][a], 2) for a in (41, 46)]) for i in (29, 150, 179, 210, 344)]
exec(compile(open(HERE + "/ways.py").read(), "ways.py", "exec"))
sow("Grass near", 9 * q_, 0, 20, near, 1.); sow("Grass mid", 2.6 * q_, 20, 62, mid, 1.); sow("Grass far", .42 * q_, 62, 260, away, 1.)
bloom("Plumes", 5.2 * q_, 0, 30, plumes, 1, 1.42, .13, .03); bloom("Plumes far", 2.4 * q_, 30, 110, plumesfar, 1, 1.55, .13, .02); bloom("Plumes farther", .5 * q_, 110, 260, plumesfar, 1, 2.6, .1, .0)
bloom("Lilies", 8.5 * q_, 0, 22, lilies, 0, 1., .1, .03, .8); bloom("Lilies far", 4.6 * q_, 22, 75, liliesfar, 0, 1.3, .1, .02, .72); bloom("Lilies farther", 1.05 * q_, 75, 260, liliesfar, 0, 2.3, .06, .0, .6)
def bouquet():
    """The flowers the flight ends among: placed by hand round the last view, tallest at the edges, low before the fire."""
    e, (r_, u_, f_) = eyes[345], axes[345]; f_ = f_ * (1, 1, 0); f_ /= np.linalg.norm(f_); r_ = r_ * (1, 1, 0); r_ /= np.linalg.norm(r_); out = []
    for d_, x, k in ((1.5, -.92, 1.16), (1.75, -.62, 1.02), (1.5, .74, 1.12), (1.95, .98, 1.2), (2.1, -1.32, 1.24), (2.3, -.3, .96), (2.15, .34, .93), (2.6, -.9, 1.14), (2.7, .78, 1.08), (2.9, 1.4, 1.22), (3.1, -1.7, 1.2), (3.2, .08, .95), (3.3, -.62, 1.06), (3.5, 1.05, 1.1), (3.7, -1.2, 1.12), (3.9, .5, 1.), (4.2, -.2, 1.), (4.4, 1.9, 1.2), (4.5, -2.1, 1.22), (4.8, -.95, 1.1), (5., .95, 1.1), (5.4, .2, 1.02)): out.append((*(e + f_ * d_ + r_ * x * 1.05)[:2], k))
    p = np.array(out); z = field(H, p[:, 0], -p[:, 1]); n = len(p); plant("Lily heroes", np.column_stack([p[:, :2], z - .03]), heroes, np.column_stack([rng.normal(0, .06, (n, 2)), rng.random(n) * 6.28]), p[:, 2] * rng.uniform(.95, 1.08, n), .09, .02)
bouquet()

# ---------------------------------------------------------------- the land and the mountains
def image(name, a):
    im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True, float_buffer=False, is_data=True); im.pixels.foreach_set(a.astype("f4").ravel()); im.update(); im.pack(); return im
maps = {n: image(n, a) for n, a in cover.items()}
def land_(t):
    P = node(t, "ShaderNodeNewGeometry", "Position", True); x, y, z = P.split(); uv = vec(t, x / size + .5, y / -size + .5, 0.); nz = node(t, "ShaderNodeNewGeometry", "Normal", True).split()[2]
    def img(n):
        i = t.nodes.new("ShaderNodeTexImage"); i.image = maps[n]; i.extension = "EXTEND"; i.interpolation = "Linear"; i.image.alpha_mode = "CHANNEL_PACKED"; put(t, i.inputs[0], uv); c = E(t, i.outputs[0], True); return c * c, E(t, i.outputs[1])
    (tip, ta), (root, ra), (soil, _) = img("tip"), img("root"), img("soil"); g1, g2, g3 = noise(t, P, .16, 6, .6), noise(t, P, 1.4, 7, .65), noise(t, P, .02, 3)
    turf = (ta * 3.4).sat() * (ra * 1.4).sat(); steep = 1. - smooth(t, .62, .84, nz + .3 * (g1 - .5)); rock = mix(t, g2, (.05, .052, .05), (.22, .21, .19)); earth = soil * (.55 + .8 * g2)
    dist = node(t, "ShaderNodeCameraData", "View Distance"); blade = mix(t, (.5 + 1.2 * (g2 - .5) + .5 * (g3 - .5)).sat(), root, tip) * .8
    c = mix(t, turf * .8, earth, mix(t, .35, root, tip) * .7); c = mix(t, turf * smooth(t, 90., 240., dist), c, blade); c = mix(t, steep * (1. - turf * .55), c, rock); c = mix(t, smooth(t, 44., 72., z + 25. * (g1 - .5)) * smooth(t, .42, .74, nz), c, (.78, .82, .88)); c = mix(t, (1. - smooth(t, .8, 2.2, z)) * (1. - turf), c, (.2, .18, .14))
    return surface(t, c, .9, g2 * .7 + g1, .6, .25)
ii = np.arange(res); co = (ii + .5) / res * size - size / 2; X, Z = np.meshgrid(co, co); grid = lambda n, m: np.stack([a.ravel() for a in (lambda k: (k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]))(np.arange(n * m).reshape(n, m))], 1)
mesh("Land", np.stack([X.ravel(), -Z.ravel(), H.ravel()], 1), grid(res, res), material("Land", land_))
R = np.fromfile(D + "range.f32", "f4").reshape(1024, 1024)
def range_(t):
    P = node(t, "ShaderNodeNewGeometry", "Position", True); z = P.split()[2]; nz = node(t, "ShaderNodeNewGeometry", "Normal", True).split()[2]; g, f_, s_ = noise(t, P, .006, 6), noise(t, P, .03, 8, .68), noise(t, P * (1., 1., .35), .011, 5)
    c = mix(t, (1. - smooth(t, .62, .86, nz + .4 * (f_ - .5))) * smooth(t, 20., 120., z), mix(t, g, (.028, .042, .036), (.072, .088, .058)), mix(t, f_, (.055, .058, .062), (.23, .225, .225)))
    c = mix(t, smooth(t, 150., 262., z + 190. * (g - .5) + 80. * (f_ - .5)) * smooth(t, .42, .74, nz + .35 * (f_ - .5)), c, (.84, .87, .93)); return surface(t, c, .85, f_ * .8 + s_, 1., 14.)
aa = np.linspace(0, math.tau, 2201); rr = 685 + 2370 * np.linspace(0, 1, 330) ** 1.22; A, RR = np.meshgrid(aa, rr); X, Z = np.cos(A) * RR, np.sin(A) * RR
mesh("Mountains", np.stack([X.ravel(), -Z.ravel(), field(R, X, Z, 6400).ravel()], 1), grid(330, 2201), material("Mountains", range_))
def sea_(t): P = node(t, "ShaderNodeNewGeometry", "Position", True); return surface(t, (.01, .03, .038), .08, noise(t, P * (1., 2., 1.), .35, 6, .6), .25, .4, spec=.5)
mesh("Sea", [(-3400, -3400, 0), (3400, -3400, 0), (3400, 3400, 0), (-3400, 3400, 0)], [[0, 1, 2, 3]], material("Sea", sea_))

# ---------------------------------------------------------------- trees
form = lambda k, w, ty="f4", ext="f32": np.fromfile(D + f"form{k}.{ext}", ty).reshape(-1, w)
ZUP = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])
def eulers(zs, spin): return np.array([Matrix(frame(z, s_).tolist()).to_euler() for z, s_ in zip(zs, spin)])
for tr in flight["trees"]:
    if tr["from"] == "wood": continue
    M = conv(tr["mats"])[0]
    if not tr["leaf"]:
        v = form(tr["form"], 3); ob = mesh(f"Tree {tr['form']}", v, form(tr["form"], 3, "u4", "u32"), bark, True, form(tr["form"], 2, "f4", "uv")); ob.matrix_world = Matrix(M.tolist()); ob.modifiers.new("Round", "SUBSURF").render_levels = 1
    else:
        a = form(tr["form"], 8); at = a[:, :3] @ M[:3, :3].T + M[:3, 3]; nn = a[:, 3:6] @ M[:3, :3].T; grown = np.linalg.norm(M[:3, 1]); n = len(a); red = tr["row"] == 0
        plant(f"Leaves {tr['form']}", at, sprays if red else tufts, eulers(nn + rng.normal(0, .15 if red else .1, (n, 3)) * np.linalg.norm(nn[0]), rng.random(n) * 6.28), a[:, 6] * grown * (1.12 if red else 1.15), .07, .07 if red else .025, light=a[:, 7])
wood = {k: np.concatenate([conv(tr["mats"]) for tr in flight["trees"] if tr["form"] == k and tr["from"] == "wood"]) for k in (12, 14, 16)}
mast = np.concatenate([wood[12], wood[14]]); at = mast[:, :3, 3]; s = np.linalg.norm(mast[:, :3, 1], axis=1); n = len(at)
plant("Cedars", at, crowns, np.column_stack([np.zeros((n, 2)), rng.random(n) * 6.28]), np.column_stack([s * 1.15, s * 1.15, s]), .012, .004)
at = wood[16][:, :3, 3]; s = np.linalg.norm(wood[16][:, :3, 1], axis=1); n = len(at); g = ground(at)
plant("Scrub", at, bushes, np.column_stack([np.zeros((n, 2)), rng.random(n) * 6.28]), s, .02, .012, tip=g[0], root=g[1])

# ---------------------------------------------------------------- things people made
def model(name):
    raw = gzip.decompress(open(f"{ROOT}/src/island/files/kit/{name}.bin", "rb").read()); n_ = struct.unpack("<I", raw[:4])[0]; m = json.loads(raw[4:4 + n_]); b = 4 + n_; n = m["count"]
    p = np.frombuffer(raw, "<u2", n * 3, b + m["p"]).reshape(-1, 3) / 65535 * np.array(m["span"]) + np.array(m["lo"]); c = np.frombuffer(raw, "u1", n * 4, b + m["c"]).reshape(-1, 4) / 255; uv = np.frombuffer(raw, "<i2", n * 2, b + m["uv"]).reshape(-1, 2) / 256
    k = np.frombuffer(raw, "u1", n * 2, b + m["k"]).reshape(-1, 2)[:, 0]; f = np.frombuffer(raw, "<u4" if m["wide"] else "<u2", m["index"], b + m["i"]).reshape(-1, 3); return p, f, uv, c, k
def made_(t):
    c = attr(t, "tone", out="Vector"); c = c * c; ao = attr(t, "ao", out="Fac"); wood_ = attr(t, "wood", out="Fac"); P = node(t, "ShaderNodeNewGeometry", "Position", True); uv = node(t, "ShaderNodeUVMap", 0, True)
    gr = noise(t, uv * (22., 1.1, 1.), 1., 7, .7); st = noise(t, P, 5., 8, .7); big = noise(t, P, .7, 5); up_ = node(t, "ShaderNodeNewGeometry", "Normal", True).split()[2]; h_ = mix(t, wood_, st, gr).split()[0]
    c = c * (.35 + 1.25 * h_) * (.75 + .5 * big) * (.5 + .5 * ao); c = mix(t, smooth(t, .5, .7, big + .2 * (st - .5)) * smooth(t, .3, .9, up_) * (1. - wood_ * .7), c, (.05, .07, .022)); return surface(t, c, .8, h_, .8, .03)
made = material("Made", made_)
def attrs_(c, k): return {"tone": c[:, :3], "ao": c[:, 3], "wood": (k == 3).astype("f4")}
models = {}
def shape(ob, levels, rough):
    """Rounds and roughens a rock once. Every copy then shares it: 32 private copies cost 4 GB."""
    w = ob.modifiers.new("Weld", "WELD"); w.merge_threshold = .002; m = ob.modifiers.new("Smooth", "SUBSURF"); m.levels = m.render_levels = levels
    tx = bpy.data.textures.get("Rock") or bpy.data.textures.new("Rock", "CLOUDS"); tx.noise_scale = .38; tx.noise_depth = 4; d_ = ob.modifiers.new("Break", "DISPLACE"); d_.texture = tx; d_.strength = rough; d_.mid_level = .5
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get()); me.name = ob.name; ob.modifiers.clear(); ob.data = me
def place(name, m3, matrix, mat=made, levels=0, rough=0.):
    if name not in models:
        p, f, uv, c, k = model(name); ob = mesh(name, p, f, mat, name.startswith("rock"), uv, attrs_(c, k)); models[name] = ob.data
        ob["first"] = 1
        if levels: shape(ob, levels, rough); models[name] = ob.data
    else: ob = bpy.data.objects.new(name, models[name]); S.collection.objects.link(ob)
    ob.matrix_world = Matrix(matrix.tolist()); 
    return ob
by = {}
for p in flight["props"]: by.setdefault((p["site"], p["verts"]), []).append(p)
counts = {n: len(model(n)[0]) for n in ("rock0", "rock1", "rock2", "rock3", "rock4", "watchtower", "brazier", "arrow")}
for (site, verts), ps in by.items():
    for n, c_ in counts.items():
        if c_ == verts and not (n == "brazier" and verts != counts["brazier"]):
            for p in ps:
                for M in conv(p["mats"]):
                    if n == "arrow": M = M.copy(); M[2, 3] -= .22
                    place(n, None, M, levels=2 if n.startswith("rock") else 0, rough=.16)
            break
towers = [conv(p["mats"])[0][:3, 3] for p in by[(1, counts["watchtower"])]]

# Banners: real cloth. The sheet hangs from the arm and is laced to its pole.
bm = conv(by[(1, 533)][0]["mats"]); dyes = [0] * 4 + [1] * 3 + [2] * 3 + [3] * 3 + [1, 2, 3, 1, 2]; BW, BH, bx, by_ = .78, 3.5, 13, 57
gx, gy = np.meshgrid(np.linspace(0, 1, bx), np.linspace(0, 1, by_)); bv, bf, buv, dye, mark = [], [], [], [], []
for i, M in enumerate(bm):
    v = np.stack([gx.ravel() * BW + .03, BH * 1.08 - gy.ravel() * BH, 0 * gx.ravel()], 1); bv.append(v @ M[:3, :3].T + M[:3, 3]); bf.append(grid(by_, bx) + i * bx * by_); buv.append(np.stack([gx.ravel(), 1 - gy.ravel()], 1)); dye.append(np.tile(lin(["#a5150f", "#1b181f", "#d6c7ae", "#1b181f"][dyes[i]]), (bx * by_, 1))); mark.append(np.full(bx * by_, 1. if dyes[i] else 0.))
BV = np.concatenate(bv)
def cloth_(t):
    uv = node(t, "ShaderNodeUVMap", 0, True).split(); m_ = attr(t, "mark", out="Fac"); base_ = attr(t, "dye", out="Vector"); x, y = uv[0] - .5, (uv[1] - .72) * (BH / BW); r = (x * x + y * y) ** .5; di = x.abs() + y.abs()
    ring = smooth(t, .165, .175, r) * (1. - smooth(t, .3, .31, r)) + (1. - smooth(t, .07, .08, r)); dia = smooth(t, .1, .11, di) * (1. - smooth(t, .235, .245, di)); print_ = (ring * (1. - m_) + dia * m_).sat()
    light = base_.split()[0].gt(.45); wv = noise(t, node(t, "ShaderNodeUVMap", 0, True) * (260., 1100., 1.), 1., 1); age = noise(t, node(t, "ShaderNodeNewGeometry", "Position", True), 1.6, 7, .65)
    c = mix(t, print_, base_, mix(t, light, (.85, .74, .55), (.03, .027, .035))) * (.6 + .7 * age); return surface(t, c, .85, wv, .25, .002, through=.32)
cloth = mesh("Banners", BV, np.concatenate(bf), material("Cloth", cloth_), True, np.concatenate(buv), {"dye": np.concatenate(dye), "mark": np.concatenate(mark)})
pin = cloth.vertex_groups.new(name="Pin"); g_all = np.arange(len(BV)).reshape(len(bm), by_, bx); pin.add([int(x) for x in np.concatenate([g_all[:, 0].ravel(), g_all[:, ::8, 0].ravel()])], 1., "REPLACE")
pole = Heap()
for M in bm:
    def rod(a, b, r):
        a, b = np.array(a, float), np.array(b, float); d_ = (b - a) / np.linalg.norm(b - a); f_ = frame(d_, 0); an_ = np.arange(10) / 10 * math.tau; ring = np.stack([np.cos(an_), np.sin(an_), 0 * an_], 1) @ f_.T * r; v = np.concatenate([a + ring, b + ring * .8]) @ M[:3, :3].T + M[:3, 3]; j = np.arange(10); k_ = (j + 1) % 10; pole.add(v, np.concatenate([np.stack([j, k_, k_ + 10], 1), np.stack([j, k_ + 10, j + 10], 1)]), np.zeros((20, 2)), .5)
    rod((0, -.2, 0), (0, BH * 1.13, 0), .034); rod((-.05, BH * 1.08 + .01, 0), (BW + .08, BH * 1.08 + .01, 0), .02)
pole.done("Poles", material("Lacquer", lambda t: surface(t, (.022, .016, .013), .35, spec=.5)), S.collection)
hang = np.load(D + "cloth.npy") if os.path.exists(D + "cloth.npy") else None
if REST and hang is not None: hang = rehang(hang)
def flutter(h):
    """The wind gets up as the towers light: waves run off each pole to the free edge. They come round every 10 s (8 s at home)."""
    n_, m_ = len(bm), bx * by_; x, y = np.tile(gx.ravel(), n_), np.tile(gy.ravel(), n_); out_ = np.concatenate([np.tile(M[:3, 2] / np.linalg.norm(M[:3, 2]), (m_, 1)) for M in bm]); along = np.concatenate([np.tile(M[:3, 0] / np.linalg.norm(M[:3, 0]), (m_, 1)) for M in bm]); ph = np.repeat(np.random.default_rng(4).random(n_) * math.tau, m_)
    f1, f2, f3 = (.875, 1.5, .25) if REST == "home" else (.9, 1.6, .2); reach = np.clip(y * 5, 0, 1) * x ** .8 * (.35 + .65 * y); h = h.copy()
    for i in range(len(h)):
        k = .7 if REST == "home" else float(ease((i - 330) / 42))
        if not k: continue
        t = i / FPS * math.tau; gust = .75 + .35 * np.sin(f3 * t + ph * .3); a = k * gust * reach; w = .1 * np.sin(6.6 * x + 3.4 * y - f1 * t + ph) + .042 * np.sin(11. * x + 8. * y - f2 * t + ph * 2.1) + .05 * np.sin(f3 * t + ph)
        h[i] += (out_ * (a * w)[:, None] - along * (a * x * .05)[:, None]).astype("f4")
    return h
if hang is not None: hang = flutter(hang)

# ---------------------------------------------------------------- the eagle
ep, ef, euv, ec, ek = model("eagle")
def eagle_(t): c = attr(t, "tone", out="Vector"); uv = node(t, "ShaderNodeUVMap", 0, True); g = mix(t, .62, c * c * 4., (.62, .36, .1)) * (.65 + .7 * noise(t, uv * (90., 14., 1.), 1., 4)); gild = t.nodes.new("ShaderNodeValue"); gild.label = "gild"; k = E(t, gild.outputs[0]); shade = t.nodes.new("ShaderNodeValue"); shade.label = "shade"; g = g * E(t, shade.outputs[0]); return surface(t, g * mix(t, k, (1., 1., 1.), (1., .62, .5)), .55, through=.4, spec=.35, emit=g * .25 + g * (1.6, .77, .42) * (k * opt("--gild", .36)))
eagle = mesh("Eagle", up(ep) * 0 + ep, ef, material("Eagle", eagle_), True, euv, {"tone": ec[:, :3]})
ss = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
def pose(w, tl):
    p = ep.copy(); s_ = np.where(p[:, 0] < 0, -1., 1.); x = np.abs(p[:, 0]); tail = (p[:, 2] < -.27) & (x < .32); q_ = p[tail]; k = ss(-.27, -.36, q_[:, 2]) if False else 1 - ss(-.36, -.27, q_[:, 2]); d_ = -.3 - q_[:, 2]; q_[:, 0] *= 1 + tl[2] * k * d_ * 1.6; q_[:, 1] += np.sin(tl[0]) * d_ * k + q_[:, 0] * np.sin(tl[1]) * k * 1.3
    arm, hand, tip = ss(.06, .24, x), ss(.48, .76, x), ss(.78, 1.4, x); a = np.stack([x, p[:, 1] + w[3] * tip * tip * .34, p[:, 2]], 1)
    def spin(a, i, j, ang, o_): 
        a = a - o_; c, s1 = np.cos(ang), np.sin(ang); u, v = a[:, i] * c - a[:, j] * s1, a[:, i] * s1 + a[:, j] * c; a[:, i], a[:, j] = u, v; return a + o_
    j1, j2 = np.array([.62, .1, .27]), np.array([.07, .05, .12]); a = spin(a, 0, 2, w[2] * hand, j1); a = spin(a, 0, 1, w[1] * hand, j1); a = spin(a, 0, 2, -w[2] * .36 * arm, j2); a = spin(a, 0, 1, w[0] * arm, j2); a[:, 0] *= s_; a[tail] = q_; return a

# ---------------------------------------------------------------- fire, and what the wind carries
emit = lambda t, c, k: (lambda e: (put(t, e.inputs[0], c), put(t, e.inputs[1], k), e.outputs[0])[2])(t.nodes.new("ShaderNodeEmission"))
def flame_(m):
    m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); v = t.nodes.new("ShaderNodeVolumePrincipled"); fl = attr(t, "flame", out="Fac"); te = smooth(t, .02, .75, fl)
    c = mix(t, smooth(t, .0, .5, te), (1., .09, .006), (1., .38, .07)); c = mix(t, smooth(t, .5, 1., te), c, (1., .78, .38)); put(t, v.inputs["Density"], attr(t, "density", out="Fac") * .35); put(t, v.inputs["Color"], (.02, .018, .02)); put(t, v.inputs["Emission Color"], c); put(t, v.inputs["Emission Strength"], te * 13. * node(t, "ShaderNodeObjectInfo", "Alpha")); t.links.new(v.outputs[0], o.inputs[1]); return m
vdb = D + "fire/data/fluid_data_0001.vdb"; hearth = up(np.array(flight["lamps"][1][0]["at"])); tops = [up(np.array(l["at"])) for l in flight["lamps"][1][1:]]; blaze = []
spots = [(hearth - (0, 0, .75), 1.7)] + [(p - (0, 0, .95), 1.75 + i * .5) for i, p in enumerate(tops)]
flame = flame_(bpy.data.materials.new("Flame"))
def stand(fo, k):
    """The simulation's origin is the corner of its box, so step back half its width."""
    a = fo.rotation_euler.z; h_ = .575 * k; fo.scale = (k * .72, k * .72, k * 1.3); h_ *= .72; fo.location = Vector(fo["at"]) - Vector((h_ * (math.cos(a) - math.sin(a)), h_ * (math.sin(a) + math.cos(a)), 0))
for i, (p, s_) in enumerate(spots):
    L = bpy.data.lights.new(f"Fire {i}", "POINT"); L.color = (1, .36, .09); L.shadow_soft_size = .28 * s_; lo_ = bpy.data.objects.new(L.name, L); lo_.location = p + np.array([0, 0, .9 * s_]); S.collection.objects.link(lo_); fo = None
    if os.path.exists(vdb):
        V_ = bpy.data.volumes.new(f"Flame {i}"); V_.filepath = vdb; V_.is_sequence = True; V_.frame_duration = 100; V_.frame_start = 1; V_.frame_offset = 30 + i * 13; V_["from"] = 30 + i * 13; V_.sequence_mode = "REPEAT"; V_.materials.append(flame); fo = bpy.data.objects.new(V_.name, V_); fo["at"] = [float(x) for x in p]; fo.rotation_euler.z = i * 1.3; stand(fo, s_); S.collection.objects.link(fo)
    blaze.append((lo_, fo, s_))
def lit(i, t_): 
    if REST == "home": return 0.
    a = np.clip((t_ - (1.8 if i == 0 else 12.6 + i * .42)) / (1.2 if i else 2.5), 0, 1); return a * a * (3 - 2 * a)
lf = collection("leaf"); mesh("lf", LV, LF, maple, False, LU, {"own": np.full(len(LV), .75)}, lf)
spark = bpy.data.materials.new("Spark"); spark.use_nodes = True; tt = spark.node_tree; tt.nodes.clear(); oo = tt.nodes.new("ShaderNodeOutputMaterial"); tt.links.new(emit(tt, (1., .33, .06), 26.), oo.inputs[0])
em_ = collection("ember"); mesh("em", [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], spark, True, np.zeros((6, 2)), {"own": np.ones(6)}, em_)
NL, NE = 520, 420; crown = conv([tr for tr in flight["trees"] if tr["form"] == 1][0]["mats"])[0][:3, 3] + (0, 0, 8)
fall = plant("Falling", np.zeros((NL, 3)), lf, np.zeros((NL, 3)), .055 + .035 * rng.random(NL), 0, 0, light=.55 + .4 * rng.random(NL)); ember = plant("Embers", np.zeros((NE, 3)), em_, np.zeros((NE, 3)), .007 + .011 * rng.random(NE) ** 2, 0, 0)
seedL, seedE = rng.random((NL, 6)), rng.random((NE, 6)); boxL, boxE = np.array([46, 46, 13.]), np.array([44, 44, 12.])
def carry(ob, seed, box, t_, eye, speed, rise, spin):
    """Leaves and embers live in a box that travels with the camera and wraps, so the air is never empty."""
    p = seed[:, :3] * box + WIND * speed * t_ * (.7 + .6 * seed[:, 3:4]) + np.array([0, 0, rise]) * t_ * (.6 + .8 * seed[:, 4:5]); a = t_ * (1 + 2 * seed[:, 3]) + seed[:, 5] * 6.28; p += np.stack([np.sin(a), np.cos(a * .8), np.sin(a * 1.3)], 1) * .5
    lo_ = np.array([eye[0], eye[1], eye[2] + 1.5]) - box / 2; p = lo_ + (p - lo_) % box; p[np.linalg.norm(p - at(eyes, min(N - 1, t_ * FPS)), axis=1) < 4.5, 2] -= 60; ob.data.vertices.foreach_set("co", p.astype("f4").ravel()); ob.data.attributes["rot"].data.foreach_set("vector", (np.stack([a * 1.7, a * 1.1, a], 1) * spin).astype("f4").ravel()); ob.data.update(); return p

hooks = []                      # each is called with (frame index, seconds, dusk) before a frame is drawn
for part in ("trail.py", "realm.py"):
    course(FILM if part == "realm.py" else F)
    if os.path.exists(f"{HERE}/{part}") and f"--no-{part[:-3]}" not in args: exec(compile(open(f"{HERE}/{part}").read(), part, "exec"))

# ---------------------------------------------------------------- camera, and the clock
course(F); cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_start, cam.data.clip_end = .05, 6000; cam.rotation_mode = "QUATERNION"; cam.data.sensor_width = 36; prev = None
WD = opt("--w", 1920); S.render.resolution_x, S.render.resolution_y = WD, round(WD * 9 / 16)
for i in range(N):
    m = Matrix(cams[i].tolist()); q0 = m.to_quaternion(); 
    if prev and q0.dot(prev) < 0: q0.negate()
    prev = q0; cam.location = m.translation; cam.rotation_quaternion = q0; cam.data.lens = 18 * proj[i, 0]; cam.data.shift_x = shift[i, 0] / 2; cam.data.shift_y = shift[i, 1] / 2 * 9 / 16
    for path in ("location", "rotation_quaternion"): cam.keyframe_insert(path, frame=1 + i * RATE / FPS)
    for path in ("lens", "shift_x", "shift_y"): cam.data.keyframe_insert(path, frame=1 + i * RATE / FPS)
def at(a, i):
    """A recorded track (24 a second) read at any moment, on a smooth curve through its frames."""
    j = int(i); u = i - j
    if u < 1e-6: return a[j]
    p0, p1, p2, p3 = (a[min(len(a) - 1, max(0, j + k))] for k in (-1, 0, 1, 2)); return .5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)
tracks = {k: np.array([f[k] for f in F], float) for k in ("light", "sun", "wing", "tail")}; flying = [bool(f["eagle"]) for f in F]; perch = np.array([f["eagle"] or np.eye(4).ravel() for f in F], float)
def moment(i):
    out = {k: at(a, i) for k, a in tracks.items()}; j = int(i); k = min(N - 1, j + (i > j)); out["eagle"] = None
    if flying[j] and flying[k]:
        m = at(perch, i).reshape(4, 4).T.copy(); size = np.linalg.norm(perch[j].reshape(4, 4).T[:3, :3], axis=0); u_, _, v_ = np.linalg.svd(m[:3, :3] / size); m[:3, :3] = u_ @ v_ * size; out["eagle"] = m.T.ravel()
    return out
def clock(fr):
    """Frame fr of the film, at RATE a second. The world was recorded at FPS."""
    i = min(N - 1, max(0, (fr - 1) * FPS / RATE)); i = int(i) if i == int(i) else i; f = moment(i); L = f["light"]; t_ = i / FPS; dusk = np.clip((L[41] - 12) / (1.7 - 12), 0, 1)
    for n, a in (("above", 16), ("below", 19), ("zenith", 3), ("horizon", 6), ("glow", 9), ("shape", 12), ("fog", 22), ("cloud", 29), ("cloudLit", 33), ("cloudDark", 36), ("disc", 39), ("discColor", 43), ("mist", 25)):
        for s_, v in zip(dial[n].inputs, L[a:a + 3]): s_.default_value = v * (1.3 if n in ("above", "below") else 1)
    for n, by in (("zenith", (.32, .78, 1.7)), ("horizon", (1.12, 1., .86)), ("glow", (1.35, .95, .5)), ("fog", (1.08, 1., .92))):
        for s_, b_ in zip(dial[n].inputs, by): s_.default_value *= b_ + (1 - b_) * dusk
    sd = up(np.array(f["sun"])); [setattr(s_, "default_value", v) for s_, v in zip(dial["sun"].inputs, sd)]; dial["haze"].outputs[0].default_value = L[28] * (.6 + .4 * dusk); dial["mist"].inputs[0].default_value *= .6 + .4 * dusk; dial["time"].outputs[0].default_value = t_
    c = np.array(L[:3]) * (np.array((1.1, .86, .55)) * (1 - dusk) + dusk); k = max(c.max(), 1e-4); sun.data.color = c / k; sun.data.energy = k * math.pi * (1.9 - .6 * dusk); sun.rotation_mode = "QUATERNION"; sun.rotation_quaternion = Vector(sd).to_track_quat("Z", "Y")
    S.view_settings.exposure = math.log2(L[46]) + opt("--ev", .62) + .55 + .3 * dusk + .25 * dusk
    M = conv(f["eagle"])[0] if f["eagle"] is not None else None; eagle.hide_render = M is None
    # Under the red sky plain gold feathers read as olive, so the bird carries its own warm light once the day has gone.
    if M is not None: next(n for n in eagle.data.materials[0].node_tree.nodes if n.label == "shade").outputs[0].default_value = 1 - .94 * float(ss(334, 362, i)) * (REST != "home")
    if M is not None: next(n for n in eagle.data.materials[0].node_tree.nodes if n.label == "gild").outputs[0].default_value = float(ss(.25, .95, dusk) * (1 - ss(334, 362, i)))      # and against the open sky it is a dark shape, as the geese are
    if M is not None: eagle.data.vertices.foreach_set("co", pose(f["wing"], f["tail"]).astype("f4").ravel()); eagle.data.update(); eagle.matrix_world = Matrix(M.tolist())
    if hang is not None: cloth.data.vertices.foreach_set("co", at(hang, i).astype("f4").ravel()); cloth.data.update()
    for j, (lo_, fo, s_) in enumerate(blaze):
        a = lit(j, t_); fl = .8 + .2 * math.sin(t_ * 11 + j * 2) * math.sin(t_ * 6.3 + j); lo_.data.energy = a * fl * (260 if j == 0 else 900 * s_); lo_.hide_render = bool(a <= 0)
        if fo: fo.hide_render = bool(a <= .02); fo.color = (1, 1, 1, a); stand(fo, s_ * (.45 + .55 * a))
    e = at(eyes, i) + at(axes, i)[2] * 14; carry(fall, seedL, boxL, t_, e, 4.2, -.75, 1.); carry(ember, seedE, boxE, t_, e, 2., .7, 0.); fall.hide_render = bool(dusk > .55); ember.hide_render = bool(dusk < .5)
    for hook in hooks: hook(i, t_, dusk)

# ---------------------------------------------------------------- picture
S.render.engine = "CYCLES"; cy = S.cycles; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d_ in p.devices: d_.use = d_.type == "OPTIX"
cy.device = "GPU"; cy.samples = opt("--s", 48); cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.adaptive_min_samples = 12; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"; cy.denoising_prefilter = "ACCURATE"; cy.denoising_quality = "HIGH"; cy.denoising_use_gpu = True
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.volume_bounces, cy.transparent_max_bounces = 5, 3, 2, 4, 0, 6; cy.sample_clamp_indirect = 4; cy.caustics_reflective = cy.caustics_refractive = False; cy.volume_step_rate = 1.5 if hasattr(cy, "volume_step_rate") else None

if "--lamps" not in args:                                              # leaves and petals glow a little when lit from behind: seen, but never sampled as four million lamps
    heavy = {}
    for d in bpy.data.meshes:
        for m in d.materials:
            if m: heavy[m] = max(heavy.get(m, 0), len(d.polygons) * (d.users > 0))
    for m, k in heavy.items():
        if k and m.name not in ("Town", "Spark"): m.cycles.emission_sampling = "NONE"
S.render.use_persistent_data = True; S.render.use_motion_blur = True; S.render.motion_blur_shutter = opt("--blur", .12) * RATE / FPS
S.view_settings.view_transform = "ACES 1.3"; looks = [l.identifier for l in S.view_settings.bl_rna.properties["look"].enum_items]
def bloom_():
    """A soft glow round whatever is truly bright, the one effect added after the render."""
    t = bpy.data.node_groups.new("Glow", "CompositorNodeTree"); t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); r = t.nodes.new("CompositorNodeRLayers"); g = t.nodes.new("CompositorNodeGlare"); o = t.nodes.new("NodeGroupOutput")
    for n, v in (("Type", "Bloom"), ("Threshold", 1.3), ("Strength", .35), ("Size", .7), ("Smoothness", .5)):
        try: g.inputs[n].default_value = v
        except Exception as e: print("glare", n, e)
    h = t.nodes.new("CompositorNodeHueSat"); h.inputs["Saturation"].default_value = opt("--sat", 1.1)
    t.links.new(r.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], h.inputs["Image"]); t.links.new(h.outputs[0], o.inputs[0]); S.compositing_node_group = t; S.render.use_compositing = True
bloom_()
print("look", S.view_settings.look, "fires", [(tuple(round(v, 1) for v in b[0].location), bool(b[1])) for b in blaze][:2]); print("planted", tally, "objects", len(bpy.data.objects), mem())
if args[0] == "cloth":
    # Only the banners and the wind, so the simulation has nothing else to carry.
    for o_ in list(bpy.data.objects):
        if o_ is not cloth: bpy.data.objects.remove(o_)
    m = cloth.modifiers.new("Cloth", "CLOTH"); k = m.settings; k.quality = 8; k.mass = .22; k.air_damping = 1.2; k.tension_stiffness = k.compression_stiffness = 22; k.shear_stiffness = 9; k.bending_stiffness = .12; k.vertex_group_mass = "Pin"; k.pin_stiffness = 1; m.collision_settings.use_collision = False; m.collision_settings.use_self_collision = False
    pre = 60; m.point_cache.frame_start, m.point_cache.frame_end = 1, N + pre; S.frame_end = N + pre
    for kind, st, no in (("WIND", 5.2, 2.2), ("TURBULENCE", 3.4, .8)):
        e = bpy.data.objects.new(kind, None); S.collection.objects.link(e); bpy.context.view_layer.objects.active = e; e.select_set(True); bpy.ops.object.forcefield_toggle(); e.field.type = kind; e.field.strength = st; e.field.noise = no; e.field.flow = .6; e.location = BV.mean(0)
        if kind == "WIND": e.rotation_mode = "QUATERNION"; e.rotation_quaternion = Vector(WIND).to_track_quat("Z", "Y"); e.keyframe_insert
        else: e.field.size = 1.7; [(setattr(e, "location", Vector(BV.mean(0) + WIND * f_ * .33)), e.keyframe_insert("location", frame=f_)) for f_ in (1, N + pre)]
        if kind == "WIND":
            for f_ in range(1, N + pre, 11): e.field.strength = 5.2 * (.35 + 1.3 * (.5 + .5 * math.sin(f_ * .06) * math.sin(f_ * .023 + 1))); e.field.keyframe_insert("strength", frame=f_)
        e.select_set(False)
    out = np.empty((N, len(BV), 3), "f4"); dg = bpy.context.evaluated_depsgraph_get(); t0 = time.time()
    for f_ in range(1, N + pre + 1):
        S.frame_set(f_)
        if f_ > pre: cloth.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get("co", out[f_ - pre - 1].ravel()) if False else out.__setitem__(f_ - pre - 1, np.array([v.co for v in cloth.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices]))
    np.save(D + "cloth.npy", out); print("cloth", f"{time.time() - t0:.0f}s", "moves", np.abs(np.diff(out, axis=0)).max(), "far", np.linalg.norm(out - BV, axis=2).max())
if args[0] == "sheet":
    # A close look at the plants, side by side.
    for o_ in list(S.collection.objects):
        if o_.type != "CAMERA" and o_.name != "Sun": o_.hide_render = True
    x = 0
    for ob_, w_ in ((lilies.objects[0], .5), (liliesfar.objects[0], .5), (plumes.objects[0], .7), (plumesfar.objects[0], .6), (near.objects[0], .8), (sprays.objects[0], 1.6), (tufts.objects[0], 1.6), (bushes.objects[0], 2.)):
        o2 = bpy.data.objects.new("x", ob_.data); S.collection.objects.link(o2); o2.location = (x + w_ / 2, 0, 500); x += w_ + .15; print(ob_.name, len(ob_.data.vertices), [round(v, 2) for v in ob_.dimensions], [m_.name for m_ in ob_.data.materials])
    clock(10); cam.animation_data_clear(); cam.data.animation_data_clear(); cam.data.shift_x = cam.data.shift_y = 0; cam.data.type = "ORTHO"; cam.data.ortho_scale = x; cam.location = (x / 2, -20, 500.9); cam.rotation_mode = "XYZ"; cam.rotation_euler = (math.pi / 2, 0, 0); S.render.resolution_y = 560; S.render.image_settings.file_format = "JPEG"; S.render.filepath = HERE + "/out/sheet"; S.render.use_motion_blur = False; bpy.ops.render.render(write_still=True)
if __name__ == "__main__" and args[0] in ("still", "film"):
    import itertools; frames = [int(a) for a in itertools.takewhile(str.isdigit, args[1:])]
    if args[0] == "film": frames = range(frames[0], frames[1] + 1, opt("--step", 1))
    S.render.image_settings.file_format = "JPEG" if args[0] == "still" else "PNG"; S.render.image_settings.quality = 92; out = opt("--out", HERE + "/out/" + args[0])
    os.makedirs(out, exist_ok=True)
    for fr in frames:
        path = f"{out}/{fr:04d}"; 
        if args[0] == "film" and os.path.exists(path + ".png"): continue
        for V_ in bpy.data.volumes:                                # the fire was simulated in steps: one each 30th of a second, whatever the film's rate
            if "from" in V_: V_.frame_offset = 30 + (V_["from"] - 30 + int((fr - 1) * min(30, RATE) / RATE + 1e-6)) % 100 - (fr - 1) % 100     # files 31 to 130, round and round
        t0 = time.time(); S.frame_set(fr); clock(fr); setup = time.time() - t0
        if "--at" in args:
            pt = lambda k: Vector(up(np.array([float(x) for x in args[args.index(k) + 1].split(",")])).tolist()); cam.animation_data_clear(); cam.data.animation_data_clear(); cam.location = pt("--at"); cam.rotation_quaternion = (pt("--at") - pt("--to")).to_track_quat("Z", "Y"); cam.data.lens = opt("--lens", 35.); cam.data.shift_x = cam.data.shift_y = 0; S.render.use_motion_blur = False
        S.render.filepath = path; bpy.ops.render.render(write_still=True); print(f"FRAME {fr} {time.time() - t0:.1f}s ({setup:.1f} setting up)", mem(), flush=True); took = time.time() - t0
        # The page in live.html watches these two files.
        import subprocess; subprocess.run(["magick", path + (".jpg" if args[0] == "still" else ".png"), "-quality", "90", HERE + "/out/latest.tmp.jpg"]); os.replace(HERE + "/out/latest.tmp.jpg", HERE + "/out/latest.jpg"); json.dump({"id": time.time(), "frame": fr, "took": round(took, 1)}, open(HERE + "/out/latest.json", "w"))
elif args[0] == "save":
    np.save(D + "eagle.npy", ep); json.dump([float(b[2]) for b in blaze], open(D + "blaze.json", "w"))
    S.frame_set(10); clock(10)
    for o_ in bpy.data.objects:      # keep the open window light: the thinnest plants show only when rendered
        for m in o_.modifiers: m.show_viewport = not (o_.name.startswith(("Grass", "Plumes", "Lilies")) and o_.name not in ("Plumes far", "Lilies far"))
    bpy.ops.wm.save_as_mainfile(filepath=HERE + "/island.blend", compress=True)
