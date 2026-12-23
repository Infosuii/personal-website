# Rain in leaning sheets, brightest where a lamp finds it; splashes on stone and bark, drops off the roots.
def water_(name, colour, share, glow):
    """Mostly clear. What is left scatters whatever light reaches it."""
    def make(t):
        c = C_(colour); d = t.nodes.new("ShaderNodeBsdfTranslucent"); put(t, d.inputs[0], c); f = t.nodes.new("ShaderNodeBsdfDiffuse"); put(t, f.inputs[0], c); x = t.nodes.new("ShaderNodeMixShader"); x.inputs[0].default_value = .5
        t.links.new(d.outputs[0], x.inputs[1]); t.links.new(f.outputs[0], x.inputs[2]); a = t.nodes.new("ShaderNodeAddShader"); t.links.new(x.outputs[0], a.inputs[0]); t.links.new(emit(t, c, glow), a.inputs[1])
        m = t.nodes.new("ShaderNodeMixShader"); put(t, m.inputs[0], share * node(t, "ShaderNodeLightPath", "Is Camera Ray")); t.links.new(t.nodes.new("ShaderNodeBsdfTransparent").outputs[0], m.inputs[1]); t.links.new(a.outputs[0], m.inputs[2]); return m.outputs[0]
    return material(name, make)

def swell(ob, F, V):
    """How much of it there is, frame by frame: lets rain hand over to snow."""
    g = ob.modifiers[0].node_group; n = g.nodes.new("ShaderNodeValue"); s = [x for x in g.nodes if x.bl_idname == "GeometryNodeInstanceOnPoints"][-1]; m = g.nodes.new("ShaderNodeVectorMath"); m.operation = "SCALE"; put_ = s.inputs["Scale"]
    if put_.links: g.links.new(put_.links[0].from_socket, m.inputs[0])
    g.links.new(n.outputs[0], m.inputs["Scale"]); g.links.new(m.outputs[0], put_)
    for f, v in zip(F, V): n.outputs[0].default_value = v; n.outputs[0].keyframe_insert("default_value", frame=f)

def shorten(ob):
    """Where time runs slow (glide.clock), a streak is only as long as the way it falls while the shutter is open; when it stands still, nothing is left of it but the drop (cysense_still.py)."""
    g = ob.modifiers[0].node_group; s = [x for x in g.nodes if x.bl_idname == "GeometryNodeInstanceOnPoints"][-1].inputs["Scale"]; n = g.nodes.new("ShaderNodeCombineXYZ"); m = g.nodes.new("ShaderNodeVectorMath"); m.operation = "MULTIPLY"
    for i_ in n.inputs: i_.default_value = 1.
    g.links.new(s.links[0].from_socket, m.inputs[0]); g.links.new(n.outputs[0], m.inputs[1]); g.links.new(m.outputs[0], s)
    def at(rate):
        k = min(1., max(0., (rate - .05) / .12))
        for i_, v in zip(n.inputs, (k, k, k * rate)): i_.default_value = v
    ASK.setdefault("pace", []).append(at)

def sheets():
    fine, bold = water_("Rain, far", "#cfe6ea", .24, .014), water_("Rain, near", "#e6f4f4", .24, .02)
    o = drifting("Rain", 24000 if not QUICK else 8000, bit("streak", fine, 1.7), (-2.9, -1.3, -12.5), box=(34, 34, 20), size=(.5, 1.05), wobble=.05, spin=0, near=(3.5, 7.5), seed=3, ahead=.42); shorten(o)
    o = drifting("Rain close by", 3000, bit("streak", bold, .8), (-3.3, -1.5, -13.4), box=(13, 14, 9), size=(.5, .95), wobble=.04, spin=0, near=(1.8, 4.2), seed=4, ahead=.45); shorten(o)
    # a second fall inside the headlamp's cone and round the lanterns, where every drop shows
    lit = water_("Rain in the light", "#fff8e2", .75, .05)
    a, b = bike_lamp, HIT; d = b - a; L = np.linalg.norm(d); d /= L; r = np.random.default_rng(9); n = 900; t = r.uniform(.03, 1, n) ** .6; e = frame(d, .3)[:, :2].T; w = np.sqrt(r.random(n)) * (.05 + 1.0 * t); th = r.uniform(0, math.tau, n)
    P = a + d * (t * L)[:, None] + (e[0] * np.cos(th)[:, None] + e[1] * np.sin(th)[:, None]) * w[:, None]
    lamps_at = [(WARN, .75, 260), (by_board(-1.68, -.5, 1.8), .6, 150), (by_board(1.5, -.5, 1.8), .6, 150), (pt(.8, -2.64, 1.9), .6, 150)]
    P = np.concatenate([P] + [c + r.normal(0, s, (m, 3)) * (1, 1, .9) for c, s, m in lamps_at]); o = dots("Rain in the light", P); o["passing"] = 1; tag(o, "phase", r.random(len(P))); tag(o, "kind", r.integers(0, 9, len(P)), "INT"); g = Geo("Rain in the light"); T = g.T; ph = g.at("phase")
    f = (T * 9. + ph).fract(); g.move(offset=vec(g.t, (f - .5) * -.32, (f - .5) * -.14, (f - .5) * -1.35)); q = Vector((-3., -1.3, -12.6)).to_track_quat("-Z", "Y").to_euler(); g.dress(bit("streak", lit, 1.5), g.at("kind", "INT"), tuple(q), (f * 3.14159).sin() * .42); g.on(o)

def crown_bits():
    """A splash: a thin crown, its thrown beads, a bead above the middle."""
    c = collection("Splashes"); m = water_("Splash", "#dcecee", .3, .008)
    for i in range(4):
        r = np.random.default_rng(i); n = 12; a = np.arange(n) * math.tau / n + r.normal(0, .1, n); V, F = [], []
        for h, s in ((0, .32), (.35, .42), (.75, .62)): V.append(np.column_stack([np.cos(a) * s, np.sin(a) * s, 0 * a + h * r.uniform(.7, 1.2, n)]))
        V = np.concatenate(V); F = np.array([(j * n + p, j * n + (p + 1) % n, (j + 1) * n + (p + 1) % n, (j + 1) * n + p) for j in range(2) for p in range(n) if (p + i) % 3]); b, q = ball_(4, 6)
        drops = np.column_stack([np.cos(a) * r.uniform(.7, 1.25, n), np.sin(a) * r.uniform(.7, 1.25, n), r.uniform(.6, 1.25, n)]); drops = np.r_[drops, [(0, 0, 1.2)]]; B = np.concatenate([b * r.uniform(.05, .14) + p for p in drops]); Q = np.concatenate([q + k_ * len(b) for k_ in range(len(drops))])
        mesh("Splash", np.r_[V, B], np.r_[F, Q + len(V)], m, True, where=c)
    return c

def splashes(name, P, size, seed=1, rate=3.1):
    r = np.random.default_rng(seed); n = len(P); o = dots(name, P); tag(o, "phase", r.random(n)); tag(o, "size", r.uniform(*size, n)); tag(o, "kind", r.integers(0, 9, n), "INT"); tag(o, "pace", r.uniform(.8, 1.25, n))
    g = Geo(name); f = (g.T * rate * g.at("pace") + g.at("phase")).fract(); s = g.at("size") * smooth(g.t, .62, .5, f); u = (f * 1.75).sat(); g.dress(splash_col, g.at("kind", "INT"), (0., 0., 0.), vec(g.t, s * (.35 + .75 * u), s * (.35 + .75 * u), s * (u * 3.14159).sin() * 1.15)); o["passing"] = 1; return g.on(o)

def drips():
    r = np.random.default_rng(12); P = np.repeat(drip_roots, 5, 0) + r.normal(0, .02, (len(drip_roots) * 5, 3)); eaves = np.stack([by_board(x, -.8, 2.03) for x in np.linspace(-2., 2., 70)]); E_ = np.repeat(eaves, 3, 0) + r.normal(0, .012, (210, 3))
    log = np.r_[P, E_]; c = collection("Drops"); b, q = ball_(6, 8); b = b * (1, 1, 1.5); b[:, 2] += np.maximum(b[:, 2], 0) ** 2 * 1.4; mesh("Drop", b * .016, q, water_("Hanging water", "#eefafa", .8, .06), True, where=c)
    o = dots("Drops falling", log); o["passing"] = 1; tag(o, "phase", r.random(len(log))); tag(o, "far", np.r_[np.maximum(P[:, 2] - RZ, .1), np.full(210, 2.)]); g = Geo("Drops falling"); f = (g.T * .85 + g.at("phase")).fract(); d = (f * f) * 6.4
    g.move(offset=vec(g.t, f * -.1, f * -.04, d * -1.)); g.dress(c, g.at("phase") * 0., (0., 0., 0.), smooth(g.t, .0, .12, f) * smooth(g.t, .06, -.02, d - g.at("far"))); g.on(o)

splash_col = crown_bits()
def wet_places():
    r = np.random.default_rng(21); n = 6500; x, y = r.uniform(-2.7, 2.5, n), -12.4 + 11. * r.random(n) ** .8; keep = ~((abs(x - .6) < .3) & (abs(y + 4.6) < .5)); P = road(x[keep] + .25, y[keep], .008 + crown(x[keep] + .25, y[keep])); splashes("Rain on the stones", P, (.012, .034), 2)
    n = 3000; y = r.uniform(-60, -13, n); splashes("Rain on the road in", road(r.uniform(-2.6, 2.6, n), y, .012), (.016, .04), 3)
    X, N = shaft_skin, shaft_normals; ok = np.argwhere((N[..., 2] > .45)); ok = ok[(shaft_u[ok[:, 0]] > -.2) & (shaft_u[ok[:, 0]] < 8.5)]; q = ok[r.integers(0, len(ok), 3200)]; splashes("Rain on the bark", X[q[:, 0], q[:, 1]] + N[q[:, 0], q[:, 1]] * .05, (.012, .04), 4)
    P = np.stack([by_board(a, b, 2.08 + .42 * (1 - abs(b) / .8)) for a, b in zip(r.uniform(-2, 2, 260), r.uniform(-.78, .3, 260))]); splashes("Rain on the shakes", P, (.012, .03), 5)

def aloft():
    leaves_ = drifting("Torn cedar and maple", 150, bit("leaf", mote_("Torn leaf"), .2), (-4.6, -2.2, -1.5), box=(30, 30, 12), tints=[C_("#7d9a3f"), C_("#8f5a24"), C_("#4d6a31")], size=(.3, .62), wobble=.9, spin=3.4, near=(3., 5.5), seed=11, floor=RZ, ahead=.4)

sheets()
drips()
wet_places()
aloft()
said("Rain and splashes")
