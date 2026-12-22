# The point and the lake round it: turf, roots, stones, clear shallows, and petals lying on the water.

# ---------------------------------------------------------------- the lie of the land
AB_BLOBS = np.array([(8.2, 6.6, 6.6, 6.6), (9.3, 23.8, 6.3, 6.7), (23., 14., 12., 18.), (3.5, -5.5, 7.5, 6.5), (-6.6, 33.2, 3.4, 1.)])      # bench, cherry, the body of the point, where we stand, the cranes' bar: x, y, half axes
AB_SPIT = np.array([(24., 15., 12.), (90., 24., 13.), (170., 45., 16.), (262., 66., 34.)])                                                  # the neck that ties the point to the shore: x, y, half width
AB_TREE = np.array((5.75, 22.))
def ab_shore(x, y, k=1.1):
    """Metres to the water's edge, more than 0 on land."""
    x, y = np.asarray(x, float), np.asarray(y, float); wx, wy = fbm2(x / 5.5, y / 5.5, 4, 61) * 1.5, fbm2(x / 5.5, y / 5.5, 4, 67) * 1.5; x, y = x + wx, y + wy; e = 0.
    for cx, cy, a, b in AB_BLOBS: e = e + np.exp(np.clip((1 - np.hypot((x - cx) / a, (y - cy) / b)) * min(a, b), -40, 30) / k)
    for (x0, y0, w0), (x1, y1, w1) in zip(AB_SPIT[:-1], AB_SPIT[1:]): u = np.clip(((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); e = e + np.exp(np.clip(w0 + (w1 - w0) * u - np.hypot(x - x0 - u * (x1 - x0), y - y0 - u * (y1 - y0)), -40, 30) / k)
    return k * np.log(e + 1e-17) + fbm2(x / 1.3, y / 1.3, 3, 71) * .3
def ab_ground(X, Y):
    """Height of the point and of the lake's bed: pebbles, a cut bank of turf, then a gentle back with the cherry on its highest place."""
    d = ab_shore(X, Y); lip = ss(1.0, 1.45, d + fbm2(X / .8, Y / .8, 3, 5) * .5); up = np.clip(d, 0, 1.3) * .15 + lip * .3 + np.clip(d - 1.3, 0, 14) * .052; tx, ty = AB_TREE; up = up + .95 * np.exp(-((X - tx - .3) ** 2 + (Y - ty - .3) ** 2) / 34.) * ss(.8, 3.2, d) + (fbm2(X / 4.5, Y / 4.5, 4, 81) * .2 + fbm2(X / .9, Y / .9, 4, 85) * .05) * ss(.5, 3., d)
    low = -.14 * np.clip(-d, 0, 3.) - .3 * np.clip(-d - 3., 0, 9.) + fbm2(X / 1.7, Y / 1.7, 4, 91) * .07 * ss(0, 2, -d); return np.where(d > 0, up, low) + fbm2(X / .22, Y / .22, 3, 95) * .012

# ---------------------------------------------------------------- petals on the water
AB_DRIFT = [      # long rafts of petals, where the cherry sheds and the lake carries them: points, width, strength
    ([(6.5, 16.2), (4.6, 15.6), (3.2, 19.4), (.6, 21.8), (-3.2, 22.6), (-8., 25.6), (-11.4, 32.), (-11.6, 44.), (-14.4, 60.), (-20., 84.), (-25., 112.), (-27.5, 150.)], 1.15, 1.),
    ([(2.2, 9.6), (.4, 11.4), (-2.6, 12.4), (-6.2, 12.6), (-10.4, 14.8), (-15., 19.8), (-19.5, 28.), (-23., 42.)], .6, .8),
    ([(1.4, 7.8), (-1.6, 9.2), (-4.4, 9.4), (-7.5, 10.2)], .34, .62),
    ([(3., 26.), (.6, 29.4), (-.4, 36.), (3.4, 46.), (4.6, 62.), (1.2, 86.)], .9, .7),
]
def ab_rafts(x, y):
    """How thickly petals lie on the water, 0 to 1."""
    x, y = np.asarray(x, float), np.asarray(y, float); s = x.shape; x, y = x.ravel(), y.ravel(); X, Y = x + fbm2(x / 3.2, y / 3.2, 3, 11) * 1.3, y + fbm2(x / 3.2, y / 3.2, 3, 13) * 1.3; f = np.zeros_like(x)
    for pts, w, k in AB_DRIFT:
        P = bend_(np.array([(*p, 0.) for p in pts]), 90)[:, :2]; d = np.full(len(x), 1e9)
        for a, b in zip(P[:-1], P[1:]): u = np.clip(((X - a[0]) * (b[0] - a[0]) + (Y - a[1]) * (b[1] - a[1])) / (((b - a) ** 2).sum() + 1e-9), 0, 1); d = np.minimum(d, np.hypot(X - a[0] - u * (b[0] - a[0]), Y - a[1] - u * (b[1] - a[1])))
        w = w * (1 + np.clip(y - 25, 0, 200) * .012); f = np.maximum(f, k * np.exp(-(d / w) ** 2 * 1.4))
    e = ab_shore(x, y); f = np.maximum(f, .85 * np.exp(-((e + .35) / .5) ** 2) * ss(-26, 4, x) * ss(60, 30, y)); f = np.maximum(f, .78 * np.exp(-((x - 7.2) ** 2 / 6.5 + (y - 15.4) ** 2 / 2.2))); n = fbm2(x / .9, y / .9, 4, 17) * .55 + fbm2(x / 3.7, y / 3.7, 3, 19) * .75; return (f * ss(-.42, .32, n + f * .5 - .12) * (e < .02)).reshape(s)

# ---------------------------------------------------------------- water
def ab_water_(deep="#0c4a4c", shallow=(.62, .9, .82)):
    def make(t):
        q = now(t); T = q["time"]; p = node(t, "ShaderNodeNewGeometry", "Position", True); x, y, _ = p.split(); far = node(t, "ShaderNodeCameraData", "View Distance"); near = 1. - smooth(t, 8., 60., far); calm = 1. / (far * .014 + 1.)
        breeze = smooth(t, .52, .72, noise(t, vec(t, x * .007 + T * .004, y * .026, T * .012), 1., 4, .6)) * smooth(t, 25., 120., far); a = noise(t, vec(t, x * .3 + T * .05, y * .8 - T * .05, T * .11), 1., 3, .5, 1) - .5; b = noise(t, vec(t, x * 1.5 - T * .1, y * 3.4, T * .35), 1., 3, .55, 1) - .5; c = noise(t, vec(t, x * 9., y * 11., T * .8), 1., 2, .5, 1) - .5; s = (a * .02 + b * (.006 + breeze * .05) + c * (near * .012)) * calm
        S_ = 8.; k = p * (1. / S_, 1. / S_, 0.) + (.37, .11, 0.); cell = k._v("FLOOR"); w = t.nodes.new("ShaderNodeTexWhiteNoise"); put(t, w.inputs["Vector"], cell + (3., 7., 1.)); r = E(t, w.outputs["Color"], True).split(); w2 = t.nodes.new("ShaderNodeTexWhiteNoise"); put(t, w2.inputs["Vector"], cell + (13., 5., 9.)); g = E(t, w2.outputs["Color"], True).split()      # rings that start, widen and die
        o = (k - cell - vec(t, r[0] * .3 + .35, r[1] * .3 + .35, 0.)) * S_ * (1., 1., 0.); d = o.len(); age = (T * .118 + r[2]).fract(); rad = age * 3.1; v = (d - rad) * (1. / 1.) / (age * .16 + .07); ring = (v * 3.4).sin() * (v * v * -.55).exp() * (1. - age) ** 1.6 * smooth(t, 0., .05, age) * g[0].gt(.42) * (1. - smooth(t, 45., 110., far)); s = s + o.unit() * (ring * .16)
        N = (vec(t, 0., 0., 1.) - s * (1., 1., 0.)).unit(); fr = t.nodes.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.33; put(t, fr.inputs["Normal"], N); gl = t.nodes.new("ShaderNodeBsdfGlossy"); put(t, gl.inputs["Color"], (.97, .98, 1.)); put(t, gl.inputs["Roughness"], .012 + breeze * .1); put(t, gl.inputs["Normal"], N)
        depth = attr(t, "depth", out="Fac"); see = 1. - smooth(t, .3, 2.6, depth); tint = mix(t, smooth(t, 0., 1.8, depth), (1., 1., 1.), shallow); rf = t.nodes.new("ShaderNodeBsdfRefraction"); put(t, rf.inputs["Color"], tint); rf.inputs["IOR"].default_value = 1.33; rf.inputs["Roughness"].default_value = 0.; put(t, rf.inputs["Normal"], N); tr = t.nodes.new("ShaderNodeBsdfTransparent"); put(t, tr.inputs["Color"], tint)
        lp = t.nodes.new("ShaderNodeLightPath"); m = t.nodes.new("ShaderNodeMixShader"); put(t, m.inputs[0], (E(t, lp.outputs["Is Shadow Ray"]) + E(t, lp.outputs["Is Diffuse Ray"])).sat()); t.links.new(rf.outputs[0], m.inputs[1]); t.links.new(tr.outputs[0], m.inputs[2]); body = surface(t, C_(deep), .6, spec=0., emit=tuple(v * .22 for v in C_(deep))); m2 = t.nodes.new("ShaderNodeMixShader"); put(t, m2.inputs[0], see); t.links.new(body, m2.inputs[1]); t.links.new(m.outputs[0], m2.inputs[2]); m3 = t.nodes.new("ShaderNodeMixShader"); put(t, m3.inputs[0], E(t, fr.outputs[0]).sat()); t.links.new(m2.outputs[0], m3.inputs[1]); t.links.new(gl.outputs[0], m3.inputs[2])
        raft = attr(t, "raft", out="Fac"); cells = cellular(t, vec(t, x + a.split()[0] * .5, y, 0.), 16.); fine = noise(t, p, 3.4, 5, .7); lie = smooth(t, .3, .62, raft * 1.15 - cells * .42 + (fine - .5) * .7) * smooth(t, 19., 30., far); pet = surface(t, mix(t, fine, (.62, .34, .4), (.95, .76, .76)), .7, spec=.1, emit=(.05, .032, .034)); m4 = t.nodes.new("ShaderNodeMixShader"); put(t, m4.inputs[0], lie * .92); t.links.new(m3.outputs[0], m4.inputs[1]); t.links.new(pet, m4.inputs[2]); return m4.outputs[0]
    return make
def ab_lake():
    """The whole lake as one sheet: a fine net near the point, wider and wider meshes further out."""
    out = lambda a, b, n: np.sign(b) * np.geomspace(abs(a), abs(b), n)[1:]; x = np.r_[out(60, -9000, 22)[::-1], np.linspace(-60, 60, 330), out(60, 9000, 22)]; y = np.r_[out(24, -3000, 14)[::-1], np.linspace(-24, 134, 440), out(134, 9500, 22)]; X, Y = np.meshgrid(x, y); near = (np.abs(X) < 61) & (Y > -25) & (Y < 135); dep = np.full(X.shape, 9.); raft = np.zeros(X.shape); dep[near] = -ab_ground(X[near], Y[near]); raft[near] = ab_rafts(X[near], Y[near]); return skin("Lake", np.stack([X, Y, 0 * X], -1), material("Lake", ab_water_()), {"depth": np.clip(dep, 0, 9), "raft": raft}, True)

# ---------------------------------------------------------------- the ground
def ab_turf_(t):
    p, up = where_(t); d = attr(t, "shore", out="Fac"); x, y, z = p.split(); a, b, c = noise(t, p, .7, 5, .62), noise(t, p, 5., 6, .7), noise(t, p, 31., 4, .7); st = cellular(t, p + (noise(t, p, 7., 2, .5, 1) - .5) * .05, 17.); cid = cellular(t, p + (noise(t, p, 7., 2, .5, 1) - .5) * .05, 17., out="Color").split()[0]; gap = smooth(t, .012, .034, st * -1. + .062)
    soil = mix(t, b, (.018, .013, .009), (.085, .058, .036)); moss = mix(t, b * .6 + c * .4, (.02, .045, .012), (.12, .18, .035)); peb = mix(t, cid, (.11, .105, .1), (.38, .33, .3)) * (.3 + .9 * gap) * (.7 + .6 * c); land = mix(t, smooth(t, .42, .6, a * .6 + b * .4), soil, moss); c_ = mix(t, smooth(t, 1.05, 1.35, d + (b - .5) * .7), peb, land); damp = 1. - smooth(t, .02, .17, z + (a - .5) * .06); c_ = c_ * (1. - damp * .55)
    c_ = c_ * mix(t, smooth(t, 0., 2.6, z * -1.), (1., 1., 1.), (.12, .42, .4)); return pbr(t, c_, .85 - damp * .55, gap * .014 * (1. - smooth(t, 1., 1.4, d)) + b * .03 + c * .006, spec=.4)
def ab_point(quick=False):
    """The point itself, with the lake's bed round it, and the neck of land behind."""
    st = .14 if quick else .075; L = Land((-14., 34., -13., 40.), st, ab_ground); d = ab_shore(L.X, L.Y); L.build("Point", material("Turf", ab_turf_), {"shore": np.clip(d, -9, 9)}); M = Land((33.8, 290., -45., 130.), 1.2, ab_ground); M.build("Neck", bpy.data.materials["Turf"], {"shore": np.clip(ab_shore(M.X, M.Y), -9, 9)}); said("point", L.Z.shape); return L
