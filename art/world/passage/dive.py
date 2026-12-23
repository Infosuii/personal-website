"""dive.py -- A B [--step 1 --w 1280 --s 40 --out dive]: under water between Jane's lake and Cysense's pool (joins.py, dive).
The camera goes in among the floating lanterns, passes beneath them and comes up in a colder water that rain is falling on, where a fall churns it white. y is ahead, z = 0 is the surface."""
import bpy, math, os, sys, time, numpy as np
from mathutils import Matrix, Vector, Euler
FORGE = os.environ["FORGE"]; SHOP = os.environ["SHOP"]; sys.path.insert(0, FORGE); import glide
args = sys.argv[sys.argv.index("--") + 1:]; a, b = int(args[0]), int(args[1])
def opt(n, d): return type(d)(args[args.index(n) + 1]) if n in args else d
S = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; N = glide.plans()["JOINS"]["jane-cysense"].get("under", 118); T = (N - 1) / 60; r_ = np.random.default_rng(4); soft = glide.soft
col = lambda h: [((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)]
def link(o): S.collection.objects.link(o); return o
def mesh(name, v, f, mat, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v, float).tolist(), [], np.asarray(f).tolist()); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons)); return link(bpy.data.objects.new(name, me))
class Tree:
    """A few words for shader nodes."""
    def __init__(s, name, world=False): s.m = bpy.data.worlds.new(name) if world else bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.t.nodes.new("ShaderNodeOutputWorld" if world else "ShaderNodeOutputMaterial")
    def n(s, kind, ins={}, **kw):
        k = s.t.nodes.new(kind); [setattr(k, i, v) for i, v in kw.items()]
        for i, v in ins.items():
            if hasattr(v, "is_output"): s.t.links.new(v, k.inputs[i])
            elif v is not None: k.inputs[i].default_value = v
        return k
    def m_(s, op, x, y=None, z=None): return s.n("ShaderNodeMath", {i: v for i, v in enumerate((x, y, z)) if v is not None}, operation=op).outputs[0]
    def rng(s, x, lo, hi, u=0., v=1.): return s.n("ShaderNodeMapRange", {"Value": x, "From Min": lo, "From Max": hi, "To Min": u, "To Max": v}, interpolation_type="SMOOTHSTEP").outputs[0]
    def noise(s, p, scale, detail=3., rough=.55, w=None): return s.n("ShaderNodeTexNoise", {"Vector": p, "Scale": scale, "Detail": detail, "Roughness": rough, **({"W": w} if w is not None else {})}, noise_dimensions="4D" if w is not None else "3D").outputs[0]
    def clock(s): v = s.t.nodes.new("ShaderNodeValue"); v.outputs[0].driver_add("default_value").driver.expression = "frame/60"; return v.outputs[0]
    def mix(s, k, x, y): q = s.n("ShaderNodeMix", data_type="RGBA"); [s.t.links.new(v, q.inputs[i]) if hasattr(v, "is_output") else setattr(q.inputs[i], "default_value", v if np.ndim(v) == 0 else (*v, 1)) for i, v in ((0, k), (6, x), (7, y))]; return q.outputs[2]
    def to(s, socket, where="Surface"): s.t.links.new(socket, s.out.inputs[where]); return s.m
TURN = (.42, .62)                                                    # between these shares of the time violet water becomes green
def turning(k): v = k.t.nodes.new("ShaderNodeValue"); [(setattr(v.outputs[0], "default_value", float(soft(TURN[0] * T, TURN[1] * T, F / 60.))), v.outputs[0].keyframe_insert("default_value", frame=F)) for F in range(0, N + 2, 3)]; return v.outputs[0]

# ---------------------------------------------------------------- the air above, first Jane's dusk with its moon, then Cysense's rain cloud
k = Tree("Above", True); d = k.n("ShaderNodeTexCoord").outputs["Generated"]; z = k.n("ShaderNodeSeparateXYZ", {0: d}).outputs[2]; h = k.rng(z, 0., .7); turn = turning(k); dusk = k.mix(h, col("#ff6a6e"), col("#5a35b8")); moon = k.n("ShaderNodeVectorMath", {0: d, 1: tuple(glide.heading(0., 26.))}, operation="DOT_PRODUCT").outputs["Value"]; dusk = k.mix(k.rng(moon, .955, .972), dusk, (14., 11., 7.6)); storm = k.mix(h, col("#3f8f8c"), col("#9fd6cf"))
bg = k.n("ShaderNodeBackground", {"Color": k.mix(turn, dusk, storm), "Strength": k.m_("ADD", .62, k.m_("MULTIPLY", turn, -.3))}); S.world = k.to(bg.outputs[0])

# ---------------------------------------------------------------- the surface from below
k = Tree("Surface"); p = k.n("ShaderNodeNewGeometry").outputs["Position"]; t = k.clock(); turn = turning(k)
wave = k.m_("ADD", k.m_("MULTIPLY", k.noise(p, .55, 3., .5, k.m_("MULTIPLY", t, .55)), .34), k.m_("MULTIPLY", k.noise(p, 2.6, 4., .55, k.m_("MULTIPLY", t, 1.1)), .07))
# rings where drops strike: every cell of a net has one drop, and each keeps its own time
rain = None
for size, shift in ((1.7, 0.), (2.6, 9.3), (1.15, 4.7)):
    q = k.n("ShaderNodeVectorMath", {0: p, 1: (shift, shift * .7, 0.)}, operation="ADD").outputs[0]; v = k.n("ShaderNodeTexVoronoi", {"Vector": q, "Scale": size}, voronoi_dimensions="2D"); far = v.outputs["Distance"]; seed = k.n("ShaderNodeSeparateXYZ", {0: v.outputs["Color"]}).outputs[0]; age = k.m_("FRACT", k.m_("ADD", k.m_("MULTIPLY", t, 1.5), seed)); front = k.m_("MULTIPLY", age, .46)
    u = k.m_("SUBTRACT", far, front); ring = k.m_("MULTIPLY", k.m_("SINE", k.m_("MULTIPLY", u, 58.)), k.m_("EXPONENT", k.m_("MULTIPLY", k.m_("MULTIPLY", u, u), -420.))); ring = k.m_("MULTIPLY", ring, k.m_("SUBTRACT", 1., age)); rain = ring if rain is None else k.m_("ADD", rain, ring)
bump = k.n("ShaderNodeBump", {"Height": k.m_("ADD", wave, k.m_("MULTIPLY", k.m_("MULTIPLY", rain, turn), .03)), "Distance": 1., "Strength": 1.}); g = k.n("ShaderNodeBsdfGlass", {"Color": (.97, .99, 1., 1), "IOR": 1.33, "Roughness": .03, "Normal": bump.outputs[0]}); top = mesh("Surface", [(-120, -60, 0), (120, -60, 0), (120, 160, 0), (-120, 160, 0)], [(0, 1, 2, 3)], k.to(g.outputs[0])); top.visible_shadow = False

# ---------------------------------------------------------------- the water itself
k = Tree("Water"); p = k.n("ShaderNodeNewGeometry").outputs["Position"]; t = k.clock(); turn = turning(k); y = k.n("ShaderNodeSeparateXYZ", {0: p}).outputs[1]; drift = k.n("ShaderNodeCombineXYZ", {0: k.m_("MULTIPLY", t, .3), 1: k.m_("MULTIPLY", t, -1.6), 2: k.m_("MULTIPLY", t, .9)}).outputs[0]; q = k.n("ShaderNodeVectorMath", {0: p, 1: drift}, operation="ADD").outputs[0]
silt = k.rng(k.noise(q, .5, 4.), .35, .75, .7, 1.4); plume = k.m_("MULTIPLY", k.rng(k.noise(q, .8, 6., .62), .42, .62), k.rng(y, 11.5, 19.)); dens = k.m_("ADD", k.m_("MULTIPLY", silt, .05), k.m_("MULTIPLY", plume, .9))
v = k.n("ShaderNodeVolumePrincipled", {"Color": k.mix(turn, col("#8d86ff"), col("#a5f0e2")), "Density": dens, "Anisotropy": .55, "Absorption Color": k.mix(turn, col("#5a4ad8"), col("#4fc4b4"))}); mw = k.to(v.outputs[0], "Volume")
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 30, -20.02)); w = bpy.context.object; w.scale = (90, 120, 40); w.data.materials.append(mw)

# ---------------------------------------------------------------- light coming down in shafts: a sheet with moving gaps that only light can see
k = Tree("Gaps"); p = k.n("ShaderNodeNewGeometry").outputs["Position"]; t = k.clock(); n1 = k.noise(p, 1.05, 2., .5, k.m_("MULTIPLY", t, .8)); lines = k.m_("ABSOLUTE", k.m_("SUBTRACT", n1, .5)); gap = k.rng(lines, .015, .1, 1., 0.); x = k.n("ShaderNodeMixShader", {0: gap, 1: k.n("ShaderNodeBsdfDiffuse", {0: (0, 0, 0, 1)}).outputs[0], 2: k.n("ShaderNodeBsdfTransparent").outputs[0]}); s_ = mesh("Gaps", [(-60, -30, -.05), (60, -30, -.05), (60, 90, -.05), (-60, 90, -.05)], [(0, 1, 2, 3)], k.to(x.outputs[0])); s_.visible_camera = s_.visible_glossy = s_.visible_transmission = s_.visible_diffuse = s_.visible_volume_scatter = False
l = bpy.data.lights.new("From above", "SUN"); l.angle = .01; o = link(bpy.data.objects.new("From above", l)); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(glide.heading(12., 58.).tolist()).to_track_quat("Z", "Y")
for F in range(0, N + 2, 3): c = float(soft(TURN[0] * T, TURN[1] * T, F / 60.)); l.color = [(1 - c) * i + c * j for i, j in zip(col("#b9a2ff"), col("#c8fff2"))]; l.energy = 10.5 * (1 - c) + 8. * c; l.keyframe_insert("color", frame=F); l.keyframe_insert("energy", frame=F)

# ---------------------------------------------------------------- floating lanterns, seen from beneath
def plain(name, c, k_=0., rough=.7): k = Tree(name); e = k.n("ShaderNodeBsdfPrincipled", {"Base Color": (*c, 1), "Roughness": rough, "Emission Color": (*c, 1), "Emission Strength": k_}); return k.to(e.outputs[0])
paper, timber = plain("Lit paper", (1., .36, .06), 7.), plain("Float", (.09, .045, .02))
cube = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]) * .5; quads = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
P = []
while len(P) < 30:
    q = np.array([r_.uniform(-8, 8), r_.uniform(-1.5, 13.5)])
    if all(np.hypot(*(q - o_)) > 1.5 for o_ in P) and abs(q[0]) > .55: P.append(q)
for i, (x, y) in enumerate(P):
    yaw = r_.uniform(0, 3); R = np.array([(math.cos(yaw), -math.sin(yaw), 0), (math.sin(yaw), math.cos(yaw), 0), (0, 0, 1)]); at = np.array([x, y, 0.])
    mesh(f"Float {i}", (cube * (.56, .56, .1)) @ R.T + at + (0, 0, -.02), quads, timber, False); mesh(f"Paper {i}", (cube * (.42, .42, .5)) @ R.T + at + (0, 0, .3), quads, paper, False)
    g = bpy.data.lights.new(f"Glow {i}", "POINT"); g.color = (1., .45, .13); g.energy = r_.uniform(16, 30); g.shadow_soft_size = .16; o = link(bpy.data.objects.new(g.name, g)); o.location = (x, y, -.3)

# ---------------------------------------------------------------- where the camera is
t = np.arange(N) / 60; u = t / T; deep = -.1 - 1.75 * soft(0, .36, u) * (1 - soft(.62, 1.02, u)); ahead = np.cumsum(np.interp(u, [0, .3, .7, 1], [8.6, 6.2, 5., 4.4])) / 60; el = np.interp(u, [0, .16, .42, .66, 1.], [-16, -7, 21, 27, 13]); el = glide.iron(el, 9, 3); az = 3.5 * np.sin(u * 3.1); roll = -5 * np.sin(u * 6.2) * (1 - u)
rows = np.column_stack([.35 * np.sin(u * 4), ahead, deep, az, el, roll, np.interp(u, [0, 1], [22, 21])]); M, _ = glide.turned(rows)
# bubbles: a burst that the camera carries down with it, strings of them further on, and the churned water under the fall
# Air in water bends light the other way round from glass in air: clear in the middle, and a silver edge where it mirrors the light above.
k = Tree("Bubble"); f = k.n("ShaderNodeLayerWeight", {0: .5}).outputs["Facing"]; g = k.n("ShaderNodeBsdfGlass", {"Color": (1, 1, 1, 1), "IOR": .752, "Roughness": .0}); e = k.n("ShaderNodeEmission", {0: k.mix(turning(k), (.86, .74, 1.), (.74, 1., .93)), 1: .85}); x = k.n("ShaderNodeMixShader", {0: k.rng(f, .55, 1., .02, .55), 1: g.outputs[0], 2: e.outputs[0]}); bub = k.to(x.outputs[0]); import bmesh; icos = []
for n_ in range(5):
    ico = bpy.data.meshes.new("Bubble"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.); w = r_.normal(0, 1, (3, 3)); a_ = r_.uniform(0, 6.28, 3)
    for v in bm.verts: c_ = v.co.copy(); v.co *= 1 + .05 * sum(math.sin(c_.dot(Vector(w[q])) * 1.7 + a_[q]) for q in range(3)) * min(1., n_ * .5); v.co.z *= 1. - .07 * n_
    bm.to_mesh(ico); bm.free(); ico.materials.append(bub); ico.polygons.foreach_set("use_smooth", [True] * len(ico.polygons)); icos.append(ico)
def bubble(at, born, rise, size, pull, die):
    o = link(bpy.data.objects.new("Bubble", icos[min(4, int(size / .0022))])); o.visible_shadow = False; o.rotation_euler = (0, 0, r_.uniform(0, 6.28)); w = r_.uniform(0, 6.28, 2)
    for F in range(0, N + 2, 4):
        s = max(F / 60. - born, 0); i = min(F, N - 1); q = np.array(at) + pull * (rows[i, :3] - rows[0, :3]) * math.exp(-s * 1.4) + (.05 * math.sin(s * 9 + w[0]), .05 * math.sin(s * 8 + w[1]), rise * s); q[2] = min(q[2], -.03); o.location = q; o.keyframe_insert("location", frame=F); z_ = size * float(soft(-.02, .06, F / 60. - born) * (1 - soft(die - .1, die, F / 60.))); o.scale = (z_ * 1.1, z_ * 1.1, z_ * .85); o.keyframe_insert("scale", frame=F)
# the splash: a white crowd of tiny ones that thins out within a second, in clouds, as water that was stirred up holds them
hearts = [(r_.normal(0, .62), r_.uniform(.7, 2.6), r_.uniform(-.95, -.12)) for _ in range(16)]
for i in range(1150): c_ = np.array(hearts[r_.integers(len(hearts))]); q = c_ + r_.normal(0, 1, 3) * (.2, .26, .15) * (1 + .5 * r_.random()); q[1] = max(q[1], .45); bubble(q, r_.uniform(0, .14), r_.uniform(.25, .8), .0014 + .0085 * r_.random() ** 4 * min(q[1], 1.6), .62, .35 + 1.05 * r_.random() ** 1.8)
strings = [(r_.uniform(-3.4, 3.4), r_.uniform(9.5, 16)) for _ in range(26)]
for i in range(620): x_, y_ = strings[r_.integers(len(strings))]; z_ = r_.uniform(-3.8, -.2); bubble((x_ + r_.normal(0, .05 + .03 * (4 + z_)), y_ + r_.normal(0, .1), z_), r_.uniform(.4, 1.1), r_.uniform(.35, .9), .002 + .010 * r_.random() ** 3, 0., 9.)
# motes that drift in the light
mote = plain("Mote", (.75, .72, .8), .35); m_ = bpy.data.meshes.new("Mote"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.); bm.to_mesh(m_); bm.free(); m_.materials.append(mote)
for i in range(1500):
    q = np.array((r_.uniform(-4, 4), r_.uniform(0, 16), r_.uniform(-4.2, -.1)))
    if np.linalg.norm(rows[:, :3] - q, axis=1).min() < .4: continue
    o = link(bpy.data.objects.new("Mote", m_)); o.location = q; o.scale = np.array((1., .6, 1.4)) * r_.uniform(.0012, .0042); o.rotation_euler = r_.uniform(0, 6.28, 3); o.visible_shadow = False
# ---------------------------------------------------------------- what grows here: ribbons of eelgrass from the bottom, and water lilies whose pads and stems we pass
def leafy(name, c, through=.6): k = Tree(name); a_ = k.n("ShaderNodeBsdfDiffuse", {0: (*c, 1)}); b_ = k.n("ShaderNodeBsdfTranslucent", {0: (*[min(1., x * 1.9) for x in c], 1)}); x = k.n("ShaderNodeMixShader", {0: through, 1: a_.outputs[0], 2: b_.outputs[0]}); return k.to(x.outputs[0])
V, F_ = [], []; tufts = [(e_ * r_.uniform(1.15, 5.), r_.uniform(2.2, 18.)) for e_ in (-1, 1) for _ in range(26)]
for i in range(620):
    x0, y0 = np.array(tufts[r_.integers(len(tufts))]) + r_.normal(0, .16, 2); tall = r_.uniform(2.2, 4.5) * min(1., .55 + .13 * abs(x0)); u_ = np.linspace(0, 1, 26); ph = r_.uniform(0, 6.28, 2); lx, ly = r_.normal(0, .25), r_.uniform(.2, .8); q = np.column_stack([x0 + lx * u_ ** 2 * tall * .4 + .07 * np.sin(u_ * 6 + ph[0]) * u_, y0 + ly * u_ ** 2 * tall * .35 + .06 * np.sin(u_ * 5 + ph[1]) * u_, -4.9 + tall * u_]); yaw = r_.uniform(0, 3.1) + 1.4 * u_; wide = r_.uniform(.009, .019) * (1 - u_ ** 5 * .9); side_ = np.column_stack([np.cos(yaw), np.sin(yaw), 0 * u_]) * wide[:, None]; n0 = sum(len(v) for v in V); V.append(np.stack([q - side_, q + side_], 1).reshape(-1, 3)); F_ += [(n0 + 2 * j_, n0 + 2 * j_ + 1, n0 + 2 * j_ + 3, n0 + 2 * j_ + 2) for j_ in range(25)]
mesh("Eelgrass", np.concatenate(V), F_, leafy("Eelgrass", (.05, .16, .045)))
V, F_, SV, SF = [], [], [], []
for i in range(46):
    e_ = 1 if i % 2 else -1; x0, y0 = e_ * r_.uniform(.95, 4.2), r_.uniform(.8, 8.5); R0 = r_.uniform(.13, .34); a_ = np.linspace(.12, 6.16, 34) + r_.uniform(0, 6.28); rr = np.array([0., .35, .7, 1.]); n0 = sum(len(v) for v in V); V.append(np.concatenate([np.column_stack([x0 + np.cos(a_) * R0 * k_ * (1 + .025 * np.sin(a_ * 9)), y0 + np.sin(a_) * R0 * k_ * (1 + .025 * np.sin(a_ * 9)), -.018 - .012 * k_ + .006 * np.cos(a_ * 13) * k_]) for k_ in rr])); F_ += [(n0 + r0 * 34 + j_, n0 + r0 * 34 + j_ + 1, n0 + (r0 + 1) * 34 + j_ + 1, n0 + (r0 + 1) * 34 + j_) for r0 in range(3) for j_ in range(33)]
    u_ = np.linspace(0, 1, 18); q = np.column_stack([x0 + r_.normal(0, .5) * u_ ** 1.5 + .05 * np.sin(u_ * 7), y0 + r_.uniform(-.2, .9) * u_ ** 1.5, -.02 - 4.8 * u_]); n0 = sum(len(v) for v in SV); th = np.arange(5) / 5 * 6.283; SV.append((q[:, None] + np.stack([np.cos(th), np.sin(th), 0 * th], -1)[None] * .0055).reshape(-1, 3)); SF += [(n0 + j_ * 5 + m__, n0 + j_ * 5 + (m__ + 1) % 5, n0 + (j_ + 1) * 5 + (m__ + 1) % 5, n0 + (j_ + 1) * 5 + m__) for j_ in range(17) for m__ in range(5)]
pads = mesh("Lily pads", np.concatenate(V), F_, None)
# from beneath a pad is wine red at the rim, and its ribs fork on their way out
leaf_ = np.concatenate([np.concatenate([np.column_stack([np.linspace(0, 1, 34), np.full(34, k_), np.full(34, i / 46.)]) for k_ in (0., .35, .7, 1.)]) for i in range(46)]); at_ = pads.data.attributes.new("leaf", "FLOAT_VECTOR", "POINT"); at_.data.foreach_set("vector", leaf_.astype("f4").ravel())
k = Tree("Lily pad"); sp = k.n("ShaderNodeSeparateXYZ", {0: k.n("ShaderNodeAttribute", attribute_name="leaf").outputs["Vector"]}); an, ra = sp.outputs[0], sp.outputs[1]
def rib(count, shift, thick): d_ = k.m_("PINGPONG", k.m_("ADD", k.m_("MULTIPLY", an, float(count)), shift), .5); return k.rng(k.m_("MULTIPLY", d_, k.m_("MULTIPLY", ra, 6.283 / count)), thick, thick * .35, 0., 1.)
ribs = k.m_("MAXIMUM", rib(15, 0., .026), k.m_("MULTIPLY", rib(30, .25, .016), k.rng(ra, .42, .56, 0., 1.))); base_ = k.mix(k.rng(ra, .35, 1., 0., .85), (.10, .24, .035), (.24, .06, .075)); c_ = k.mix(ribs, base_, (.34, .46, .12)); a_ = k.n("ShaderNodeBsdfDiffuse", {0: c_}); b_ = k.n("ShaderNodeBsdfTranslucent", {0: k.mix(ribs, k.mix(k.rng(ra, .35, 1., 0., .7), (.20, .5, .06), (.5, .14, .10)), (.12, .22, .04))}); x = k.n("ShaderNodeMixShader", {0: .68, 1: a_.outputs[0], 2: b_.outputs[0]}); pads.data.materials.clear(); pads.data.materials.append(k.to(x.outputs[0]))
mesh("Lily stems", np.concatenate(SV), SF, leafy("Lily stem", (.16, .09, .05), .3))

# ---------------------------------------------------------------- picture
cd = bpy.data.cameras.new("Camera"); cam = link(bpy.data.objects.new("Camera", cd)); S.camera = cam; cd.clip_start = .02; cd.clip_end = 400.
r, c = S.render, S.cycles; r.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
c.device = "GPU"; c.samples = opt("--s", 40); c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_use_gpu = True; c.max_bounces = 7; c.volume_bounces = 1; c.transmission_bounces = 6; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 3.; r.use_persistent_data = True
if hasattr(c, "volume_biased"): c.volume_biased = True; c.volume_step_rate = opt("--rate", 1.); c.volume_max_steps = 96
S.view_settings.view_transform = "ACES 1.3"; S.view_settings.exposure = opt("--expo", .25); w_ = opt("--w", 1280); r.resolution_x, r.resolution_y, r.resolution_percentage = w_, w_ * 9 // 16, 100; im = r.image_settings; im.file_format = "PNG"; im.color_mode = "RGB"; im.color_depth = "8"; im.compression = 20
out = f"{SHOP}/" + opt("--out", "dive"); os.makedirs(out, exist_ok=True); only = [int(k) for k in opt("--only", "").split(",") if k]
for F in only or range(a, b + 1, opt("--step", 1)):
    path = f"{out}/{F:04d}.png"
    if os.path.exists(path): continue
    S.frame_set(F - 1); i = min(F - 1, N - 1); cam.matrix_world = Matrix.Translation(rows[i, :3].tolist()) @ Matrix(M[i].tolist()).to_4x4(); cd.lens = float(rows[i, 6]); r.filepath = f"{out}/part.png"; k = time.time(); bpy.ops.render.render(write_still=True); os.replace(r.filepath, path); print("dive", F, f"{time.time() - k:.1f}s", flush=True)
