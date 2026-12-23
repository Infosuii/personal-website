"""clouds.py -- up|out A B [--step 1 --w 1280 --s 40 --out DIR]: the cloud between Claudhino's gorge and GAMBIT's pass, by itself on a clear ground (joins.py, clouds, lays it over both).
Real vapour, lit from inside the volume. The camera is the one that flies there: `up` leaves the gorge by night, with the lamps of the tower under it; `out` rises into the morning over the sea of cloud.
Frames count as in joins.py: `up` A is the first frame of the passage, `out` A the first frame of GAMBIT's own flight."""
import bpy, math, os, sys, time, numpy as np
from mathutils import Matrix, Vector
FORGE = os.environ["FORGE"]; SHOP = os.environ["SHOP"]; sys.path.insert(0, FORGE); import glide
args = sys.argv[sys.argv.index("--") + 1:]; side = args[0]; a, b = int(args[1]), int(args[2])
def opt(n, d): return type(d)(args[args.index(n) + 1]) if n in args else d
S = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
J = glide.plans()["JOINS"]["claudhino-gambit"]; rows = glide.ways("claudhino")["out"][-J["a"]:] if side == "up" else glide.ways("gambit")["in"]; M, _ = glide.turned(rows)
col = lambda h: [((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)]

# ---------------------------------------------------------------- the vapour
# Heaps with hollows between them. floor and roof: where it begins and ends; inside, it is thickest in the middle.
FLOOR, ROOF = (168., 330.) if side == "up" else (60., 262.)
mid = rows[len(rows) // 2, :3]; half = opt("--half", 1000. if side == "up" else 420.)
bpy.ops.mesh.primitive_cube_add(size=1, location=(mid[0] + 120, mid[1] + 60, (FLOOR + ROOF) / 2 + 6)); box = bpy.context.object; box.scale = (half * 2, half * 2, ROOF - FLOOR + 60); bpy.ops.object.transform_apply(location=True, rotation=False, scale=True)
m = bpy.data.materials.new("Vapour"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); L = t.links.new
def nd(kind, **kw):
    n = t.nodes.new(kind)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def mth(op, x, y=None, z=None):
    n = nd("ShaderNodeMath", operation=op)
    for i, v in enumerate((x, y, z)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L(v, n.inputs[i])
    return n.outputs[0]
def rng(x, lo, hi, u=0., v=1.):
    n = nd("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); L(x, n.inputs["Value"])
    for k, w in zip(("From Min", "From Max", "To Min", "To Max"), (lo, hi, u, v)): n.inputs[k].default_value = w
    return n.outputs["Result"]
def noise(p, scale, detail, rough=.55, shift=0.):
    n = nd("ShaderNodeTexNoise"); q = nd("ShaderNodeVectorMath", operation="ADD"); L(p, q.inputs[0]); q.inputs[1].default_value = (shift, shift * 1.7, shift * .6); L(q.outputs[0], n.inputs["Vector"]); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough; return n
P = nd("ShaderNodeNewGeometry").outputs["Position"]; z = nd("ShaderNodeSeparateXYZ"); L(P, z.inputs[0]); Z = z.outputs[2]
bend = noise(P, 1 / 60., 2, .5, 11.); w = nd("ShaderNodeVectorMath", operation="SUBTRACT"); L(bend.outputs["Color"], w.inputs[0]); w.inputs[1].default_value = (.5,) * 3; w2 = nd("ShaderNodeVectorMath", operation="SCALE"); L(w.outputs[0], w2.inputs[0]); w2.inputs["Scale"].default_value = 34.; q = nd("ShaderNodeVectorMath", operation="ADD"); L(P, q.inputs[0]); L(w2.outputs[0], q.inputs[1]); Q = q.outputs[0]
def heaps(p, scale, detail, shift):
    """Round heaps upon heaps, 1 in the middle of each."""
    n = nd("ShaderNodeTexVoronoi", feature="SMOOTH_F1"); q = nd("ShaderNodeVectorMath", operation="ADD"); L(p, q.inputs[0]); q.inputs[1].default_value = (shift, shift * .7, shift * 1.3); L(q.outputs[0], n.inputs["Vector"]); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = .55; n.inputs["Smoothness"].default_value = .35; n.normalize = True; return mth("SUBTRACT", 1., n.outputs["Distance"])
wide, big, small = noise(P, 1 / 130., 2, .5, 3.).outputs[0], heaps(Q, 1 / 48., 2.6, 40.), noise(Q, 1 / 11., 5, .64, 7.).outputs[0]
# how much cloud there is at this height: heaps hang from it below and stand on it above
high = mth("ADD", Z, mth("MULTIPLY", mth("SUBTRACT", wide, .5), opt("--waves", 96. if side == "up" else 120.)))
if side == "up": body = rng(high, FLOOR - 14., FLOOR + 62.)
else: body = rng(high, ROOF + 26., ROOF - 48.)
n = mth("ADD", mth("MULTIPLY", big, .74), mth("MULTIPLY", small, .30)); edge = mth("SUBTRACT", mth("ADD", n, mth("MULTIPLY", body, .62)), opt("--bare", 1.24))
thick = rng(edge, 0., .16); D = mth("MULTIPLY", thick, opt("--dense", .2))
if side == "up":          # it thins out towards the horizon instead of ending at the walls of its box
    out_ = nd("ShaderNodeVectorMath", operation="SUBTRACT"); L(P, out_.inputs[0]); out_.inputs[1].default_value = (float(mid[0]) + 120, float(mid[1]) + 60, 0.); flat = nd("ShaderNodeVectorMath", operation="MULTIPLY"); L(out_.outputs[0], flat.inputs[0]); flat.inputs[1].default_value = (1., 1., 0.); length = nd("ShaderNodeVectorMath", operation="LENGTH"); L(flat.outputs[0], length.inputs[0]); D = mth("MULTIPLY", D, rng(length.outputs["Value"], half * .3, half * .96, 1., 0.))
v = nd("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (*((.93, .95, .98) if side == "up" else (.985, .965, .95)), 1); L(D, v.inputs["Density"]); v.inputs["Anisotropy"].default_value = .42; o = nd("ShaderNodeOutputMaterial"); L(v.outputs[0], o.inputs["Volume"]); box.data.materials.append(m)

# ---------------------------------------------------------------- light
def sun(az, el, colour, power, soft):
    l = bpy.data.lights.new("Sun", "SUN"); l.color = col(colour); l.energy = power; l.angle = math.radians(soft); o = bpy.data.objects.new("Sun", l); S.collection.objects.link(o); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(glide.heading(az, el).tolist()).to_track_quat("Z", "Y")
def ball(at, colour, power, r):
    l = bpy.data.lights.new("Lamp", "POINT"); l.color = col(colour); l.energy = power; l.shadow_soft_size = r; o = bpy.data.objects.new("Lamp", l); S.collection.objects.link(o); o.location = at
W = bpy.data.worlds.new("Air"); S.world = W; W.use_nodes = True; bg = next(k for k in W.node_tree.nodes if k.type == "BACKGROUND")
if side == "up": sun(-38, 44, "#9fc6ff", 7., 3.); bg.inputs[0].default_value = (*col("#2f5c94"), 1); bg.inputs[1].default_value = .85; ball((54, 300, 150), "#ff9a4c", 6e4, 14.); EXPO = .85
else: sun(-18.6, 8.25, "#ffbc72", 17., 2.); bg.inputs[0].default_value = (*col("#a99bdc"), 1); bg.inputs[1].default_value = 1.25; EXPO = .0

# ---------------------------------------------------------------- camera and picture
cd = bpy.data.cameras.new("Camera"); cam = bpy.data.objects.new("Camera", cd); S.collection.objects.link(cam); S.camera = cam; cd.clip_start = .1; cd.clip_end = 3000.
r, c = S.render, S.cycles; r.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
c.device = "GPU"; c.samples = opt("--s", 40); c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_use_gpu = True; c.max_bounces = c.volume_bounces = opt("--bounce", 5); r.film_transparent = True; r.use_persistent_data = True
if hasattr(c, "volume_biased"): c.volume_biased = opt("--biased", 1) == 1; c.volume_step_rate = opt("--rate", 1.); c.volume_max_steps = 256
S.view_settings.view_transform = "ACES 1.3"; looks = [k.identifier for k in S.view_settings.bl_rna.properties["look"].enum_items]
S.view_settings.exposure = EXPO; w_ = opt("--w", 1280); r.resolution_x, r.resolution_y, r.resolution_percentage = w_, w_ * 9 // 16, 100; im = r.image_settings; im.file_format = "PNG"; im.color_mode = "RGBA"; im.color_depth = "16"; im.compression = 20
# Cycles cleans the grain out of the colour but leaves it in how much cloud there is, so that is cleaned here
g = bpy.data.node_groups.new("Clean edges", "CompositorNodeTree"); g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); R_ = g.nodes.new("CompositorNodeRLayers"); grey = g.nodes.new("CompositorNodeCombineColor"); clean = g.nodes.new("CompositorNodeDenoise"); one = g.nodes.new("CompositorNodeSeparateColor"); put = g.nodes.new("CompositorNodeSetAlpha"); end = g.nodes.new("NodeGroupOutput")
for k in range(3): g.links.new(R_.outputs["Alpha"], grey.inputs[k])
g.links.new(grey.outputs[0], clean.inputs["Image"]); g.links.new(clean.outputs[0], one.inputs[0]); g.links.new(R_.outputs["Image"], put.inputs["Image"]); g.links.new(one.outputs[0], put.inputs["Alpha"])
try: put.inputs["Type"].default_value = "Replace Alpha"
except Exception: put.mode = "REPLACE_ALPHA"
g.links.new(put.outputs[0], end.inputs[0]); S.compositing_node_group = g; r.use_compositing = True
out = f"{SHOP}/" + opt("--out", f"clouds-{side}"); os.makedirs(out, exist_ok=True); print("looks", looks[:6], flush=True)
only = [int(k) for k in opt("--only", "").split(",") if k]
for F in only or range(a, b + 1, opt("--step", 1)):
    path = f"{out}/{F:04d}.png"
    if os.path.exists(path): continue
    i = min(F - 1, len(rows) - 1); cam.matrix_world = Matrix.Translation(rows[i, :3].tolist()) @ Matrix(M[i].tolist()).to_4x4(); cd.lens = float(rows[i, 6]); r.filepath = f"{out}/part.png"; k = time.time(); bpy.ops.render.render(write_still=True); os.replace(r.filepath, path); print("cloud", F, f"{time.time() - k:.1f}s", flush=True)
