
# ================================================================ light: one call sets the hour
C_ = lambda c: lin(c) if isinstance(c, str) else tuple(c)
UP = np.array((0, 0, 1.)); ASK = dict(depth=24)
def heading(az, el=0.): a, e = math.radians(az), math.radians(el); return np.array((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
def light(sky, key="#ffd08a", power=3., zenith="#2f7cae", horizon="#d8e3da", glow="#ffe0a0", above="#87a9c8", below="#6a5122", fog="#d9dcc9", lit="#fffaf0", dark="#9fb6c8", disc=(0., "#ffffff", 0.), shape=(2.2, 2., .8), mist=(.0006, .012, 0.), cloud=(.45, .5, .7), haze=0., exposure=1.2, stars=0., lamps=0., soft=.9, gain=1.):
    """sky = (azimuth clockwise from +y, height) of the sun or moon. Colours are hex or linear."""
    d = heading(*sky); k = lambda c, g=1.: [x * g * gain for x in C_(c)]
    for n, v in (("sun", d), ("zenith", k(zenith)), ("horizon", k(horizon)), ("glow", k(glow)), ("above", k(above, 1.3)), ("below", k(below, 1.3)), ("fog", k(fog)), ("cloudLit", k(lit)), ("cloudDark", k(dark)), ("discColor", k(disc[1])), ("disc", (disc[0], 0, disc[2])), ("shape", shape), ("mist", mist), ("cloud", cloud)):
        for s_, x in zip(dial[n].inputs, v): s_.default_value = float(x)
    c = np.array(C_(key)); m = c.max(); sun.data.color = c / m; sun.data.energy = power * math.pi * m; sun.data.angle = math.radians(soft); sun.rotation_mode = "QUATERNION"; sun.rotation_quaternion = Vector(d).to_track_quat("Z", "Y")
    dial["haze"].outputs[0].default_value = haze; lamp_on.outputs[0].default_value = lamps; starlight.outputs[0].default_value = stars; S.view_settings.exposure = exposure
clock_ = dial["time"].outputs[0].driver_add("default_value").driver; clock_.expression = "frame/24"
def veil(steps, fog=None):
    """The whole picture sinks into one colour, or comes out of it. steps: (frame, colour or None for the place's own light, haze or None for its own)."""
    names = ("fog", "horizon", "zenith", "glow", "cloudLit", "cloudDark", "discColor"); hz = dial["haze"].outputs[0]; calm = float(hz.default_value); own = {n: [float(s_.default_value) for s_ in dial[n].inputs][:3] for n in names}
    if fog: own["fog"] = list(C_(fog))
    for f, c, h in steps:
        for n in names:
            for s_, x in zip(dial[n].inputs, own[n] if c is None else (0., 0., 0.) if n in ("glow", "discColor") else C_(c)): s_.default_value = float(x); s_.keyframe_insert("default_value", frame=f)
        hz.default_value = calm if h is None else h; hz.keyframe_insert("default_value", frame=f)
def fade(mat, keys):
    """Lets a material come and go. keys: (frame, how much of it is there)."""
    t = mat.node_tree; o = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); was = o.inputs[0].links[0].from_socket; x = t.nodes.new("ShaderNodeMixShader"); t.links.new(t.nodes.new("ShaderNodeBsdfTransparent").outputs[0], x.inputs[1]); t.links.new(was, x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0])
    for f, k in keys: x.inputs[0].default_value = k; x.inputs[0].keyframe_insert("default_value", frame=f)
def spot(name, at, to, power, color="#ffb060", size=2., cone=None, tall=None):
    """A lamp the size of a window or a fire, so that its shadows stay soft."""
    l = bpy.data.lights.new(name, "SPOT" if cone else "AREA"); l.energy = power; l.color = C_(color); o = bpy.data.objects.new(name, l); S.collection.objects.link(o); o.location = at; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(at) - Vector(to)).to_track_quat("Z", "Y")
    if cone: l.spot_size = math.radians(cone); l.spot_blend = .5; l.shadow_soft_size = size
    else: l.shape = "RECTANGLE"; l.size = size; l.size_y = tall or size
    return o
def glowball(name, at, power, color="#ffb060", r=.4): l = bpy.data.lights.new(name, "POINT"); l.energy = power; l.color = C_(color); l.shadow_soft_size = r; o = bpy.data.objects.new(name, l); S.collection.objects.link(o); o.location = at; return o

# ================================================================ land
def normals(P): a, b = np.gradient(P, axis=0), np.gradient(P, axis=1); n = np.cross(a, b); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
def blur(A, k):
    for ax in (0, 1):
        c = np.cumsum(np.pad(A, [(k + 1, k) if i == ax else (0, 0) for i in range(A.ndim)], mode="edge"), ax); A = (np.take(c, range(2 * k + 1, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - 2 * k - 1), ax)) / (2 * k + 1)
    return A
def skin(name, P, mat, attrs={}, flip=False, where=None, smooth_=True):
    """A sheet of points (rows, columns, 3) made into land or cloth."""
    n, m = P.shape[:2]; f = grid(n, m); return mesh(name, P.reshape(-1, 3), f[:, ::-1] if flip else f, mat, smooth_, None, {k: np.asarray(v).reshape(n * m, -1) if np.ndim(v) > 2 else np.asarray(v).ravel() for k, v in attrs.items()}, where)
class Land:
    """A height field that can be asked how high and how steep it is anywhere."""
    def __init__(s, box, step, f): s.x0, s.x1, s.y0, s.y1 = box; s.x, s.y = np.arange(s.x0, s.x1 + step / 2, step), np.arange(s.y0, s.y1 + step / 2, step); s.step = step; s.X, s.Y = np.meshgrid(s.x, s.y); s.Z = np.asarray(f(s.X, s.Y), float)
    def sample(s, A, x, y):
        u, v = np.clip((np.asarray(x, float) - s.x0) / s.step, 0, len(s.x) - 1.001), np.clip((np.asarray(y, float) - s.y0) / s.step, 0, len(s.y) - 1.001); i, j = u.astype(int), v.astype(int); f, g = u - i, v - j; return (A[j, i] * (1 - f) + A[j, i + 1] * f) * (1 - g) + (A[j + 1, i] * (1 - f) + A[j + 1, i + 1] * f) * g
    def at(s, x, y): return s.sample(s.Z, x, y)
    def steep(s, x, y): gy, gx = np.gradient(s.Z, s.step); return s.sample(np.hypot(gx, gy), x, y)
    def points(s, x, y, up=0.): return np.column_stack([x, y, s.at(x, y) + up])
    def build(s, name, mat, attrs={}, keep=None):
        P = np.stack([s.X, s.Y, s.Z], -1); q = s.Z - blur(s.Z, 4); o = skin(name, P, mat, {"cav": np.clip(q / s.step * .5 + .5, 0, 1), **attrs}, True)
        if keep is not None:
            import bmesh; k = keep.ravel(); b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[v for v in b.verts if not k[v.index]], context="VERTS"); b.to_mesh(o.data); b.free()
        return o
def scatter(n, box, ok, seed=0, near=None):
    """Up to n random spots inside a box where ok(x, y) is true (or gives a chance from 0 to 1)."""
    r = np.random.default_rng(seed); x, y = r.uniform(box[0], box[1], n * 4), r.uniform(box[2], box[3], n * 4); k = np.asarray(ok(x, y), float) > r.uniform(0, 1, n * 4); return x[k][:n], y[k][:n]
def rock(name, dark="#2b2a2c", mid="#5b5850", pale="#8d8676", grass="#4d5a24", grow=.6, moss="#3d4a1c", snow=0., line=0., scale=1., wet=0., band=.5, rough=.88, soil="#4a3b28"):
    """Rock coloured by where it is: beds, stains and cracks, moss on the ledges, grass or snow on what lies flat."""
    dark, mid, pale, grass, moss, soil = map(C_, (dark, mid, pale, grass, moss, soil))
    def make(t):
        p = node(t, "ShaderNodeNewGeometry", "Position", True) * scale; x, y, z = p.split(); nz = node(t, "ShaderNodeNewGeometry", "Normal", True).split()[2]; cav = attr(t, "cav", out="Fac")
        big = noise(t, p, .018, 4, .6); m_ = noise(t, p * (1., 1., .5), .13, 6, .64); fine = noise(t, p * (1., 1., .6), 1.1, 7, .68); beds = noise(t, vec(t, x * .02, y * .02, z * .34 + big * 5.), 1., 5, .62); stain = noise(t, vec(t, x * .42, y * .42, z * .022), 1., 5, .6); crack = smooth(t, .0, .05, (noise(t, p * (1., 1., .2), .3, 5, .55) - .5).abs())
        c = mix(t, smooth(t, .36, .62, m_ * .7 + fine * .3), dark, mid); c = mix(t, smooth(t, .5, .68, beds) * band, c, pale); c = c * (.72 + .5 * smooth(t, .3, .7, stain)) * (.62 + .38 * crack) * mix(t, smooth(t, .25, .62, cav), (.55, .55, .6), (1.18, 1.15, 1.08)); c = c * (.8 + .5 * smooth(t, .3, .7, big))
        lie = nz + (m_ - .5) * .5 + (fine - .5) * .25; damp = smooth(t, grow - .38, grow - .1, lie) * smooth(t, .42, .62, big * .5 + m_ * .5); c = mix(t, damp * .85, c, mix(t, fine, tuple(v * .55 for v in moss), moss))
        turf = smooth(t, grow - .06, grow + .1, lie); c = mix(t, turf, c, mix(t, smooth(t, .3, .7, m_ * .5 + fine * .5), tuple(v * .5 for v in grass), grass) * (.75 + .5 * big)); c = mix(t, turf * smooth(t, .6, .72, fine * .6 + m_ * .4) * .6, c, soil)
        if snow: lay = smooth(t, .3, .55, lie * .8 + (z / scale - line) * .004 * (1 if line else 0) + snow - .55); c = mix(t, lay, c, (.86, .9, .97)); return surface(t, c, mix(t, lay, rough, .6), fine * .7 + m_ * .8 + lay * .5, .55, .35 / scale, .3)
        return surface(t, c, mix(t, smooth(t, .45, .65, stain) * wet, rough, .32), fine * .75 + m_ * .9 + crack * .25, .7, .4 / scale, .35)
    return material(name, make)
def cliff(name, path, z0, z1, mat, nu=1400, nv=360, seed=0, side=1, buttress=(12., 60.), joint=(2.4, 11.), ledge=(3.2, 26.), rough_=.9, prof=None, closed=False, bench=.8):
    """A rock wall along a path. It steps back in beds, splits into columns, and bulges in buttresses.
    Returns the object, its points and its normals, so that things can grow on its ledges."""
    q = np.asarray(path, float); q = np.vstack([q, q[:1]]) if closed else q; l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = np.linspace(0, l[-1], nu); b = np.column_stack([np.interp(u, l, q[:, 0]), np.interp(u, l, q[:, 1])]); d = np.gradient(b, axis=0)
    if closed: d[0] = d[-1] = b[1] - b[-2]
    for k in range(6): d = np.vstack([d[:1], (d[:-2] + d[1:-1] * 2 + d[2:]) / 4, d[-1:]])
    d /= np.linalg.norm(d, axis=1, keepdims=True); N = np.column_stack([d[:, 1], -d[:, 0]]) * side; lo = z0(u / l[-1]) if callable(z0) else np.full(nu, z0); hi = z1(u / l[-1]) if callable(z1) else np.full(nu, float(z1)); v = np.linspace(0, 1, nv); Z = lo[:, None] + (hi - lo)[:, None] * v; bx, by = np.repeat(b[:, :1], nv, 1), np.repeat(b[:, 1:], nv, 1); A = np.repeat(u[:, None], nv, 1)
    if closed: an = u / l[-1] * math.tau; R = l[-1] / math.tau; ax, ay = np.cos(an)[:, None] * R + 0 * Z, np.sin(an)[:, None] * R + 0 * Z
    else: ax, ay = bx, by
    s = seed * 7 + 3; L = buttress[1]; big = fbm3(ax / L, ay / L, Z / (L * 3.2), 4, s); w = fbm3(ax / 38., ay / 38., Z / 38., 3, s + 20); jl = joint[1]
    if closed: n_ = max(int(round(l[-1] / jl)), 3); a1, a2, cid = cells2(u[:, None] / l[-1] * n_ + 0 * Z, Z / (jl * 4.5) + w * .35, s + 40)       # columns wrap round the tower
    else: a1, a2, cid = cells2(A / jl + w * .5, Z / (jl * 4.5) + w * .35, s + 40)
    crack = 1 - ss(.0, .16, a2 - a1); H = ledge[1]; T = Z / H + w * .7 + big * .5; step_ = np.floor(T) + ss(bench, 1., T - np.floor(T)); t0 = lo[:, None] / H
    D = big * buttress[0] + (cid - .5) * joint[0] * 2 - crack * joint[0] * .8 - (step_ - t0) * ledge[0] + fbm3(bx / 9., by / 9., Z / 7., 4, s + 60) * rough_ * 2.2 + (ridge3(bx / 4., by / 4., Z / 9., 3, s + 80) - .5) * rough_ * 1.1
    if closed: k_ = ss(0, .02, u / l[-1]) * ss(1, .98, u / l[-1]); D = D * 1.; D[-1] = D[0]; D[-2] = (D[-3] + D[0]) / 2 if nu > 4 else D[-2]
    if prof is not None: D = D + prof(u[:, None] / l[-1], v[None])
    P = np.stack([bx + N[:, :1] * D, by + N[:, 1:] * D, Z + fbm3(bx / 16., by / 16., Z / 16., 3, s + 90) * 2.2 * np.sin(math.pi * np.minimum(v, .5))[None]], -1); nn = normals(P) * -side; hollow = D - blur(D, 7); o = skin(name, P, mat, {"cav": np.clip(hollow / 2.4 + .5, 0, 1)}, side > 0); return o, P, nn
def cap(name, P, mat, high=6., rings=60, seed=0, flat=0., wob=14.):
    """Closes the top of a closed cliff with a rounded, uneven crown. flat levels its middle for building on."""
    e = P[:, -1]; c = e.mean(0); s = np.linspace(0, 1, rings)[:, None, None]; Q = e[None] * (1 - s) + c * s; r = s[..., 0]; Q[..., 2] = e[None, :, 2] * (1 - ss(0, .7, r)) + (e[:, 2].mean() + high) * ss(0, .7, r) + fbm2(Q[..., 0] / wob, Q[..., 1] / wob, 4, seed + 50) * high * .5 * ss(0, .15, r) * (1 - flat * ss(.25, .5, r)); o = skin(name, Q, mat, {"cav": np.full(Q.shape[:2], .55)}, True); return o, Q
def mass(name, relief, at, unit_, high, mat, yaw=0., step=2, keep=None):
    """A baked mountain set down in the world: unit_ metres to one unit of its map."""
    q = np.load(f"{HERE}/data/relief/{relief}.npz"); z, h = q["z"][::step, ::step], q["h"][::step, ::step]; n, m = z.shape; w = (10.4 if relief == "volcano" else 9.); x, y = np.meshgrid(np.linspace(-w / 2, w / 2, m), np.linspace(-w / 2 * n / m, w / 2 * n / m, n)); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    P = np.stack([at[0] + (x * c - y * s) * unit_, at[1] + (x * s + y * c) * unit_, at[2] + z * high], -1); return skin(name, P, mat, {"flow": np.clip(h / 9, 0, 1), "tall": z}, True)
def massif(name, forest="#26352c", stone="#4a4750", snow="#e9eef8", line=.45, blend=.12, blush=None, side=(0, 1, 0)):
    """Far mountains: woods below, bare ribs above, snow that keeps to the gullies as it thins out."""
    forest, stone, snow = map(C_, (forest, stone, snow))
    def make(t):
        p = node(t, "ShaderNodeNewGeometry", "Position", True); n = node(t, "ShaderNodeNewGeometry", "Normal", True); nz = n.split()[2]; f, h = attr(t, "flow", out="Fac"), attr(t, "tall", out="Fac"); a = noise(t, p, .004, 6, .62); b = noise(t, p, .03, 6, .66)
        c = mix(t, smooth(t, line * .35, line * .9, h + (a - .5) * .3), mix(t, b, tuple(v * .6 for v in forest), forest), mix(t, b, tuple(v * .6 for v in stone), stone)); lay = smooth(t, line - blend, line + blend, h + (a - .5) * .34 + (b - .5) * .18 + (f - .25) * .22 + (nz - .75) * .35); c = mix(t, lay, c, snow)
        if blush: c = c * mix(t, smooth(t, .0, .9, n.dot(tuple(float(v) for v in side))) * lay, (1., 1., 1.), C_(blush))
        return surface(t, c, mix(t, lay, .92, .55), b * .6 + a, .5, 9., .25)
    return material(name, make)
