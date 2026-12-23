"""blossom.py -- A B [--step 1 --w 1280 --s 40 --out blossom]: branches in bloom that brush past the lens between More's cherry canyon and About's lake, by themselves on a clear ground (joins.py, blossom).
Every flower has five notched petals, a calyx and stamens; the camera pushes through where they are thickest, too close for the eye to hold them sharp."""
import bpy, bmesh, math, os, sys, time, numpy as np
from mathutils import Matrix, Vector
FORGE = os.environ["FORGE"]; SHOP = os.environ["SHOP"]; sys.path.insert(0, FORGE); import glide
args = sys.argv[sys.argv.index("--") + 1:]; a, b = int(args[0]), int(args[1])
def opt(n, d): return type(d)(args[args.index(n) + 1]) if n in args else d
S = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; N = glide.plans()["JOINS"]["more-about"]["long"]; T = N / 60.; r_ = np.random.default_rng(11)
col = lambda h: [((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)]
def mat(name, make):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(make(t), o.inputs[0]); return m
def petal_(t):
    """White at the edge, pink towards the heart, fine veins, and light that comes through from behind."""
    at = t.nodes.new("ShaderNodeAttribute"); at.attribute_name = "in"; ramp = t.nodes.new("ShaderNodeValToRGB"); e = ramp.color_ramp.elements; e[0].position, e[0].color = 0., (*col("#ea6f93"), 1); e[1].position, e[1].color = .95, (*col("#fffafa"), 1); k = e.new(.16); k.color = (*col("#ffc3d2"), 1); k = e.new(.5); k.color = (*col("#ffe7ec"), 1); t.links.new(at.outputs["Fac"], ramp.inputs[0])
    who = t.nodes.new("ShaderNodeObjectInfo"); hue = t.nodes.new("ShaderNodeHueSaturation"); mr = t.nodes.new("ShaderNodeMapRange"); t.links.new(who.outputs["Random"], mr.inputs[0]); mr.inputs[3].default_value, mr.inputs[4].default_value = .7, 1.5; t.links.new(mr.outputs[0], hue.inputs["Saturation"]); t.links.new(ramp.outputs[0], hue.inputs["Color"])
    d = t.nodes.new("ShaderNodeBsdfDiffuse"); l = t.nodes.new("ShaderNodeBsdfTranslucent"); x = t.nodes.new("ShaderNodeMixShader"); x.inputs[0].default_value = .5; t.links.new(hue.outputs[0], d.inputs[0]); t.links.new(hue.outputs[0], l.inputs[0]); t.links.new(d.outputs[0], x.inputs[1]); t.links.new(l.outputs[0], x.inputs[2]); return x.outputs[0]
def plain_(c, rough=.7):
    def make(t): b = t.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (*col(c), 1); b.inputs["Roughness"].default_value = rough; return b.outputs[0]
    return make
def bark_(t):
    p = t.nodes.new("ShaderNodeTexCoord"); n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 60.; n.inputs["Detail"].default_value = 6.; t.links.new(p.outputs["Object"], n.inputs["Vector"]); ramp = t.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*col("#2a1714"), 1); ramp.color_ramp.elements[1].color = (*col("#7a5044"), 1); t.links.new(n.outputs[0], ramp.inputs[0]); b = t.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Roughness"].default_value = .6; t.links.new(ramp.outputs[0], b.inputs["Base Color"]); return b.outputs[0]
PETAL, BARK, CALYX, STAMEN, LEAF = mat("Petal", petal_), mat("Bark", bark_), mat("Calyx", plain_("#7a2f3a")), mat("Stamen", plain_("#ffe08a", .5)), mat("Young leaf", plain_("#9a5a34", .5))
def flower(name, open_=1., R=.0185):
    V, F, A, K = [], [], [], []; n = 0; m, q = 9, 8
    for i in range(5):
        th = i * math.tau / 5 + r_.normal(0, .05); tilt = (.42 if open_ > .6 else 1.15) + r_.normal(0, .09); u, v = np.meshgrid(np.linspace(-1, 1, m), np.linspace(0, 1, q)); wide = np.sin(np.pi * np.clip(v, 0, 1) ** .72 * .93 + .05) * .62 + .03; notch = .13 * np.exp(-(u / .22) ** 2) * v ** 10; x = u * wide; y = v * (1 - .1 * u * u) - notch; z = .30 * v * v * .5 - .20 * v + .16 * (u * wide) ** 2 * 3 + .02 * np.sin(u * 7 + i) * v; P = np.stack([x, y, z], -1).reshape(-1, 3) * R
        c, s = math.cos(tilt), math.sin(tilt); P = P @ np.array([(1, 0, 0), (0, c, -s), (0, s, c)]).T; c, s = math.cos(th), math.sin(th); P = P @ np.array([(c, -s, 0), (s, c, 0), (0, 0, 1)]).T; k = np.arange(m * q).reshape(q, m); f = np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 4) + n; V.append(P); F += f.tolist(); A.append(v.ravel()); K += [0] * len(f); n += m * q
    def rod(p0, p1, r0, r1, k_, val, sides=4):
        nonlocal n
        d = np.array(p1) - p0; d /= np.linalg.norm(d); e = np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0)); e /= np.linalg.norm(e); g = np.cross(d, e); a_ = np.arange(sides) / sides * math.tau; ring = np.outer(np.cos(a_), e) + np.outer(np.sin(a_), g); V.append(np.concatenate([p0 + ring * r0, p1 + ring * r1])); [F.append([n + i, n + (i + 1) % sides, n + sides + (i + 1) % sides, n + sides + i]) for i in range(sides)]; K.extend([k_] * sides); A.append(np.full(2 * sides, val)); n += 2 * sides
    if open_ > .6:
        for i in range(17): th = r_.uniform(0, math.tau); s_ = r_.uniform(.18, .42) * R; h = r_.uniform(.32, .5) * R; tip = np.array((math.cos(th) * s_, math.sin(th) * s_, h)); rod(np.zeros(3), tip, .012 * R, .01 * R, 3, 0., 3); rod(tip, tip * 1.06, .036 * R, .03 * R, 2, 0., 4)
    rod(np.array((0, 0, .05 * R)), np.array((0, 0, -.34 * R)), .13 * R, .07 * R, 1, 0., 6); rod(np.array((0, 0, -.34 * R)), np.array((.12 * R, 0, -1.7 * R)), .032 * R, .026 * R, 1, 0., 4)
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(), [], F); [me.materials.append(x) for x in (PETAL, CALYX, STAMEN, PETAL)]; me.polygons.foreach_set("material_index", K); me.polygons.foreach_set("use_smooth", [True] * len(F)); at = me.attributes.new("in", "FLOAT", "POINT"); at.data.foreach_set("value", np.concatenate(A)); return me
KINDS = [flower(f"flower {i}") for i in range(6)] + [flower(f"bud {i}", .3, .013) for i in range(2)]
leaf = bpy.data.meshes.new("leaf"); u = np.linspace(0, 1, 7); w = np.sin(u ** .8 * math.pi) * .3; leaf.from_pydata([(-w[i], u[i], .1 * u[i] ** 2 + .06) for i in range(7)] + [(0, u[i], .1 * u[i] ** 2) for i in range(7)] + [(w[i], u[i], .1 * u[i] ** 2 + .06) for i in range(7)], [], [(i, i + 1, i + 8, i + 7) for i in range(6)] + [(i + 7, i + 8, i + 15, i + 14) for i in range(6)]); leaf.materials.append(LEAF)

# ---------------------------------------------------------------- the thicket: boughs from both sides and above, thickest where the lens goes through
def curve(name, P, r0, r1):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = 1.; c.bevel_resolution = 3; s = c.splines.new("POLY"); s.points.add(len(P) - 1); s.points.foreach_set("co", np.column_stack([P, np.ones(len(P))]).ravel()); s.points.foreach_set("radius", np.linspace(r0, r1, len(P))); o = bpy.data.objects.new(name, c); c.materials.append(BARK); S.collection.objects.link(o); return o
spots, dirs = [], []
def wander(n, size, d=3): return glide.iron(np.cumsum(r_.normal(0, size, (n, d)), 0), max(2, n // 7), 2)
def spur(at, along, k):
    """Cherries flower in bunches: a few on long stalks from one place on the twig."""
    for _ in range(k): d = r_.normal(0, 1, 3) + along * .25 + np.array((0, 0, -.25)); d /= np.linalg.norm(d); spots.append(at + d * r_.uniform(.022, .046)); dirs.append(d + r_.normal(0, .25, 3))
def bough(at, to, r0, twigs, bloom):
    at, to = np.array(at, float), np.array(to, float); n = 34; u = np.linspace(0, 1, n)[:, None]; w = wander(n, .02); w = w - w[:1]; L = np.linalg.norm(to - at); P = at * (1 - u) + to * u + w * L * .8 + np.array((0, 0, 1.)) * (np.sin(u * math.pi) * .06 * L); curve("Bough", P, r0, r0 * .25)
    for i in range(twigs):
        k = r_.integers(3, n); d = r_.normal(0, 1, 3) + (to - at) / L * .8; d /= np.linalg.norm(d); l = r_.uniform(.2, .62) * min(L, 2.) * .5; m = 14; v = np.linspace(0, 1, m)[:, None]; w = wander(m, .03 * l); Q = P[k] + d * l * v + (w - w[:1]) + np.array((0, 0, .22 * l)) * v ** 2; curve("Twig", Q, r0 * .22, r0 * .07)
        for j in range(2, m): spur(Q[j] + r_.normal(0, .008, 3), d, r_.integers(bloom - 1, bloom + 3))
    for j in range(5, n): spur(P[j], (to - at) / L, r_.integers(max(bloom - 2, 0), bloom + 2))
for y, side in ((1.5, 1), (1.8, -1), (2.1, 1), (2.45, -1), (2.6, 1), (2.8, 0), (2.95, -1), (3.1, 1), (3.2, 0), (3.3, -1), (3.42, 1), (3.55, 0), (3.7, -1), (3.9, 1), (4.15, 0), (4.4, -1), (4.8, 1), (5.2, -1), (5.7, 1), (6.2, -1)):
    near = math.exp(-((y - 3.3) / .62) ** 2); late = float(np.clip((y - 4.) / 3., 0, 1)); h = r_.uniform(-.45, .5) + .35 * late; start = (side * (2.1 + late), y + .3, h + .5) if side else (r_.uniform(-.8, .8), y + .2, 1.7); reach = 1.5 * near - .15 - .75 * late; end = (-side * reach, y - .2, h - .3) if side else (r_.uniform(-.6, .6), y - .1, -1.1 * near + .15); bough(start, end, .02, 8 + int(22 * near), 3 + int(3 * near))
for i in range(int(opt("--fill", 2600))): q = r_.normal(0, 1, 3) * (.8, .22, .5) + (0, 3.3, 0); spur(q, np.array((0, 0, 1.)), 5)
spots, dirs = np.array(spots), np.array(dirs); dirs /= np.linalg.norm(dirs, axis=1)[:, None]; print("flowers", len(spots), flush=True)
me = bpy.data.meshes.new("spots")                                    # one point a flower, set out by geometry nodes
me.from_pydata(spots.tolist(), [], []); at = me.attributes.new("aim", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", dirs.astype("f4").ravel()); at = me.attributes.new("size", "FLOAT", "POINT"); at.data.foreach_set("value", r_.uniform(.8, 1.3, len(spots)).astype("f4")); cloud = bpy.data.objects.new("Blossom", me); S.collection.objects.link(cloud)
kit = bpy.data.collections.new("kinds"); [kit.objects.link(bpy.data.objects.new(k.name, k)) for k in KINDS]; g = bpy.data.node_groups.new("Bloom", "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); I, O = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput"); ci = g.nodes.new("GeometryNodeCollectionInfo"); ci.inputs[0].default_value = kit; ci.inputs["Separate Children"].default_value = ci.inputs["Reset Children"].default_value = True; inst = g.nodes.new("GeometryNodeInstanceOnPoints"); inst.inputs["Pick Instance"].default_value = True
def named(n_, ty): k = g.nodes.new("GeometryNodeInputNamedAttribute"); k.data_type = ty; k.inputs[0].default_value = n_; return next(s for s in k.outputs if s.enabled and s.name == "Attribute")
al = g.nodes.new("FunctionNodeAlignRotationToVector"); al.axis = "Z"; g.links.new(named("aim", "FLOAT_VECTOR"), al.inputs["Vector"]); ri = g.nodes.new("FunctionNodeRandomValue"); ri.data_type = "INT"; next(s for s in ri.inputs if s.enabled and s.name == "Max").default_value = 70; L = g.links.new; L(I.outputs[0], inst.inputs["Points"]); L(ci.outputs[0], inst.inputs["Instance"]); L(next(s for s in ri.outputs if s.enabled), inst.inputs["Instance Index"]); L(al.outputs[0], inst.inputs["Rotation"]); L(named("size", "FLOAT"), inst.inputs["Scale"]); L(inst.outputs[0], O.inputs[0]); cloud.modifiers.new("Bloom", "NODES").node_group = g
for i in range(150): q = spots[r_.integers(len(spots))]; o = bpy.data.objects.new("Leaf", leaf); S.collection.objects.link(o); o.location = q; o.scale = (r_.uniform(.018, .034),) * 3; o.rotation_euler = r_.uniform(0, 6.28, 3)
# More's canyon ends in the same bough (crew/more/more.py): `--save` puts it into a file for it
grove = bpy.data.collections.new("Thicket"); S.collection.children.link(grove)
for o in [o for o in S.collection.objects if o.type in ("CURVE", "MESH")]: S.collection.objects.unlink(o); grove.objects.link(o)
if "--save" in args: bpy.data.libraries.write(f"{SHOP}/thicket.blend", {grove}, fake_user=True, compress=True); print("saved", len(grove.objects), "objects", flush=True); sys.exit()
# loose petals that the branch shakes off
one = bpy.data.meshes.new("one petal"); bm = bmesh.new(); bm.from_mesh(KINDS[0]); [bm.verts.remove(v) for v in list(bm.verts) if v.index >= 72]; bm.to_mesh(one); one.materials.append(PETAL)
for i in range(110):
    o = bpy.data.objects.new("Loose petal", one); S.collection.objects.link(o); p0 = np.array((r_.uniform(-1.6, 1.6), r_.uniform(1.2, 7.5), r_.uniform(-.7, 1.2))); v0 = np.array((r_.uniform(-.5, .5), r_.uniform(-.2, .6), r_.uniform(-.7, -.2))); w0, w1 = r_.uniform(0, 6.28, 3), r_.uniform(-6, 6, 3)
    for F in range(0, N + 6, 5): s = F / 60.; o.location = p0 + v0 * s + (.05 * math.sin(s * 5 + w0[0]), 0, .03 * math.sin(s * 6 + w0[1])); o.rotation_euler = w0 + w1 * s; o.keyframe_insert("location", frame=F); o.keyframe_insert("rotation_euler", frame=F)

# ---------------------------------------------------------------- light, camera, picture
l = bpy.data.lights.new("Sun", "SUN"); l.color = col("#ffdcae"); l.energy = 7.5; l.angle = .03; o = bpy.data.objects.new("Sun", l); S.collection.objects.link(o); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(glide.heading(-32., 24.).tolist()).to_track_quat("Z", "Y")
W = bpy.data.worlds.new("Air"); S.world = W; W.use_nodes = True; bg = next(k for k in W.node_tree.nodes if k.type == "BACKGROUND"); bg.inputs[0].default_value = (*col("#dfe6ff"), 1); bg.inputs[1].default_value = 1.7
cd = bpy.data.cameras.new("Camera"); cam = bpy.data.objects.new("Camera", cd); S.collection.objects.link(cam); S.camera = cam; cd.clip_start = .012; cd.dof.use_dof = True; cd.dof.focus_distance = 3.; cd.dof.aperture_fstop = opt("--f", 2.4); cd.lens = 22.
t = np.arange(N) / 60; u = t / T; go = np.interp(u, [0, .3, .52, .7, 1.], [3.4, 3.1, 2.75, 3.6, 4.6]); y = np.cumsum(go) / 60; y -= np.interp(.5, u, y) - 3.32; rows = np.column_stack([.06 * np.sin(u * 5), y, .04 * np.sin(u * 4 + 1), 3 * np.sin(u * 3.2), -2 + 3 * u, 3.5 * np.sin(u * 5), np.full(N, 22.)]); M, _ = glide.turned(rows)
r, c = S.render, S.cycles; r.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
c.device = "GPU"; c.samples = opt("--s", 40); c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_use_gpu = True; c.max_bounces = 5; c.transmission_bounces = 3; r.film_transparent = True; r.use_persistent_data = True; r.use_motion_blur = True; r.motion_blur_shutter = .3
S.view_settings.view_transform = "ACES 1.3"; S.view_settings.exposure = opt("--expo", .1); w_ = opt("--w", 1280); r.resolution_x, r.resolution_y, r.resolution_percentage = w_, w_ * 9 // 16, 100; im = r.image_settings; im.file_format = "PNG"; im.color_mode = "RGBA"; im.color_depth = "16"; im.compression = 20
for F in range(N):
    q = Matrix(M[F].tolist()).to_quaternion(); cam.rotation_mode = "QUATERNION"; cam.location = rows[F, :3]; cam.rotation_quaternion = q; cam.keyframe_insert("location", frame=F); cam.keyframe_insert("rotation_quaternion", frame=F)
out = f"{SHOP}/" + opt("--out", "blossom"); os.makedirs(out, exist_ok=True); only = [int(k) for k in opt("--only", "").split(",") if k]
for F in only or range(a, b + 1, opt("--step", 1)):
    path = f"{out}/{F:04d}.png"
    if os.path.exists(path): continue
    S.frame_set(F - 1); r.filepath = f"{out}/part.png"; k = time.time(); bpy.ops.render.render(write_still=True); os.replace(r.filepath, path); print("blossom", F, f"{time.time() - k:.1f}s", flush=True)
