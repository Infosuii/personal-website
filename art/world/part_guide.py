
# ================================================================ the guides: what you follow from one place to the next
# Every flight has its own: an ember, a paper plane, a maple leaf, a lantern, an umbrella, the wind, a folded crane. The road between two places is two halves,
# so each half ends (and the next begins) with the guide at the same spot in the picture, GD_HAND, and it seems to fly through the weather.
import glide
GD_HAND = (.41, .43, 10.5)
def gd_clock(t): n = t.nodes.new("ShaderNodeValue"); n.outputs[0].driver_add("default_value").driver.expression = f"frame/{GD['rate']}"; return E(t, n.outputs[0])
def gd_track(rows, keys, wander=.012, seed=0, phase=0.):
    """keys: (seconds, x, y, metres): where in the picture it is and how far away. Gives its place in the world for every film frame."""
    n = len(rows); t = np.arange(n) / 60; K = np.array(keys, float); v = np.column_stack([np.interp(t, K[:, 0], K[:, j]) for j in (1, 2)] + [np.exp(np.interp(t, K[:, 0], np.log(K[:, 3])))]); v = glide.iron(v, 26, 3); r = np.random.default_rng(seed); a, b, c = r.uniform(0, 6.28, 3)
    t = t + phase; v[:, 0] += wander * (np.sin(t * 1.1 + a) + .5 * np.sin(t * 2.3 + b)); v[:, 1] += wander * 1.3 * (np.sin(t * .9 + c) + .5 * np.sin(t * 1.9 + a))
    M, _ = glide.turned(rows); f = 18 / rows[:, 6]; d = v[:, 2]; L = np.column_stack([(v[:, 0] - .5) * 2 * f * d, (.5 - v[:, 1]) * 2 * f * 9 / 16 * d, -d]); return rows[:, :3] + np.einsum("nij,nj->ni", M, L)
def gd_join(P, at, a, b, arrive=False):
    """Starts from a place in the world and joins its track between seconds a and b, or leaves its track for one."""
    t = np.arange(len(P)) / 60; k = glide.soft(a, b, t)[:, None]; k = 1 - k if arrive else k; return np.asarray(at, float) * (1 - k) + P * k
def gd_live(n, start=None, end=None):
    """How much of the wind round a guide there is: none while it still sits where it starts, none once it has landed."""
    t = np.arange(n) / 60; return np.maximum((glide.soft(start[1], start[2], t) if start else 1.) * (1 - glide.soft(end[1], end[2], t) if end else 1.) * np.ones(n), .001)
def gd_frame(P, bank=.3, level=.55, most=.7):
    """Axes for things that fly: right, ahead, up. They look where they go and lean into turns."""
    v = glide.iron(np.gradient(P, axis=0) * 60, 14, 3); s = np.linalg.norm(v, axis=1)[:, None]; go = np.flatnonzero(s[:, 0] > 1.2); go = go if len(go) else np.array([0]); hold = go[np.clip(np.searchsorted(go, np.arange(len(P)), "right") - 1, 0, None)]; f = (v / np.maximum(s, .05))[hold]; f[:, 2] = np.clip(f[:, 2] * level, -.6, .6) * glide.soft(.3, 4., s[:, 0]); f = glide.iron(f, 10, 2); f /= np.linalg.norm(f, axis=1)[:, None]; yaw = np.unwrap(np.arctan2(f[:, 0], f[:, 1])); lean = np.clip(np.gradient(yaw) * 60 * bank, -most, most); lean = glide.iron(lean, 16, 3)
    r = np.stack([f[:, 1], -f[:, 0], 0 * f[:, 0]], 1); r /= np.linalg.norm(r, axis=1)[:, None] + 1e-9; u = np.cross(r, f); c, q = np.cos(lean)[:, None], np.sin(lean)[:, None]; return np.stack([r * c - u * q, f, u * c + r * q], 2), s[:, 0]
def gd_turn(axis, a):
    """Rotation matrices about x, y or z, one an angle."""
    c, s, o, z = np.cos(a), np.sin(a), np.ones_like(a), np.zeros_like(a); return np.stack({"x": (o, z, z, z, c, -s, z, s, c), "y": (c, z, s, z, o, z, -s, z, c), "z": (c, -s, z, s, c, z, z, z, o)}[axis], 1).reshape(-1, 3, 3)
def gd_mat(name, make): return bare(name, make)               # no mist in front of a guide: it leads the eye through the cloud between two places
def gd_clear(o):
    """Takes the mist out of the kit's own skins, on copies that belong to this thing alone."""
    for slot in o.material_slots:
        m = slot.material.copy(); m.name = "Guide " + m.name; t = m.node_tree; out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); l = out.inputs[0].links[0]; g = l.from_node
        if g.type == "GROUP" and g.inputs[0].links: t.links.new(g.inputs[0].links[0].from_socket, out.inputs[0])
        slot.link = "OBJECT"; slot.material = m
    return o
GD = dict(step=.4, rate=24, wait=False, stay=False)       # timeline frames per film frame, timeline frames a second
def gd_ride(o, P, w0, R=None, size=None, power=None):
    """Writes a place (and a turn, a size, a brightness) for every film frame. Before and after its flight the thing is not there."""
    o.rotation_mode = "QUATERNION"; last = None; n = len(P)
    for i in range(n):
        f = w0 + i * GD["step"]; o.location = P[i]; o.keyframe_insert("location", frame=f)
        if R is not None:
            q = Matrix(R[i].tolist()).to_quaternion(); q = -q if last is not None and q.dot(last) < 0 else q; last = q; o.rotation_quaternion = q; o.keyframe_insert("rotation_quaternion", frame=f)
        if size is not None: o.scale = (float(size[i]),) * 3; o.keyframe_insert("scale", frame=f)
        if power is not None: o.data.energy = float(power[i]); o.data.keyframe_insert("energy", frame=f)
    z = w0 + (n - 1) * GD["step"]
    for hide, f in (() if GD["wait"] else ((True, w0 - 1), (False, w0))) + (() if GD["stay"] else ((False, z), (True, z + GD["step"] / 2))):
        o.hide_render = hide; o.keyframe_insert("hide_render", frame=f)
    if o.type == "MESH": o.visible_shadow = True
    o["guide"] = 1; return o
def gd_air(name, runs, eyes, w0, life=.95, width=.02, color="#fff4e0", power=.95, alpha=.34):
    """Threads of moving air. They lie along the whole way, and only the last moment of it can be seen."""
    V, F, B, U, k = [], [], [], [], 0; n = len(eyes); born = (w0 + np.arange(n) * GD["step"]) / GD["rate"]
    for j, (Q, w) in enumerate(runs):
        d = np.gradient(Q, axis=0); e = Q - eyes; far = np.linalg.norm(e, axis=1); s = np.cross(d, e); s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9; s = s * (width * w * (1 + far * .035))[:, None]; V.append(np.concatenate([Q - s, Q + s])); F.append(grid(2, n) + k); k += 2 * n; B.append(np.tile(born, 2)); U.append(np.column_stack([np.repeat([0., 1.], n), np.tile(np.arange(n) / 60. + j * 3.7, 2)]))
    def make(t):
        q = now(t); u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); age = q["time"] - attr(t, "born", out="Fac"); a = smooth(t, .02, .22, age) * (1. - smooth(t, .2, life, age)); edge = 1. - ((u - .5) * 2.).abs() ** 2.2; streak = smooth(t, .3, .72, noise(t, vec(t, v * 3.1 - q["time"] * .8, u * .6, v * .13), 1.5, 4)) * .75 + .35
        return seen_only(t, a * a * edge * streak * alpha, C_(color), power)
    o = mesh(name, np.concatenate(V), np.concatenate(F), bare(name, make), True, np.concatenate(U), {"born": np.concatenate(B)}); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; o["passing"] = 1; return o
def gd_breeze(name, P, rows, w0, n=4, reach=(4., -7.), spread=1.3, curl=.7, width=.05, color="#fff6e6", alpha=.3, power=1., speed=.42, window=.5, seed=0, live=None):
    """Painted wind: curling strokes that come in past the camera, gather round the guide and run on ahead. They travel with it, and each shows only while a gust runs along it."""
    M = gd_seen(rows); eye = np.einsum("nji,nj->ni", M, rows[:, :3] - P); k0 = slice(len(P) // 4, 3 * len(P) // 4); eye = np.median(eye[k0], 0); r = np.random.default_rng(seed); V, F, U, A, K, c = [], [], [], [], [], 0; m = 150; u = np.linspace(0, 1, m)
    for i in range(n):
        a = math.tau * (i + r.uniform(-.2, .2)) / n + .6; way_ = r.choice([-1, 1]); R_ = spread * r.uniform(.7, 1.35) * (1 - u) ** 1.25 + spread * .34 * np.sin(math.pi * u) * r.uniform(.6, 1.3) + spread * .1; b = a + way_ * math.tau * curl * r.uniform(.7, 1.25) * u ** 1.15; q = np.column_stack([np.cos(b) * R_ * 1.35, np.sin(b) * R_ * .8, reach[0] * (1 - u) + reach[1] * u + .5 * np.sin(u * 9 + i)])
        d = np.gradient(q, axis=0); e = q - eye; far = np.linalg.norm(e, axis=1); s_ = np.cross(d, e); s_ /= np.linalg.norm(s_, axis=1)[:, None] + 1e-9; w = width * r.uniform(.55, 1.5) * (far / 10) ** .55 * np.sin(np.clip(u, .02, .98) * math.pi) ** .5; k = np.array([-1, -.5, 0, .5, 1]); V.append((q[:, None] + s_[:, None] * (k * w[:, None])[..., None]).reshape(-1, 3)); F.append(grid(m, 5) + c); c += m * 5
        U.append(np.stack([np.repeat(u[:, None], 5, 1), np.repeat(k[None], m, 0)], -1).reshape(-1, 2)); A.append(np.full(m * 5, (i * .382 + r.uniform(0, .1)) % 1)); K.append(np.full(m * 5, r.uniform(.8, 1.25)))
    def make(t):
        q = now(t); u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); ph, k = attr(t, "phase", out="Fac"), attr(t, "k", out="Fac"); h = (q["time"] * speed * k + ph).fract() * (1. + window * 1.5) - window * .1; b = h - u; body = smooth(t, 0., window * .3, b) * (1. - smooth(t, window * .3, window, b)); hair = noise(t, vec(t, u * 6., v * 1.7, ph * 9.), 1., 4, .6); edge = 1. - smooth(t, .05, 1., v.abs() + (hair - .5) * .7)
        return seen_only(t, body * edge * edge * alpha * (.55 + .9 * hair), C_(color), power)
    o = mesh(name, np.concatenate(V), np.concatenate(F), bare(name, make), True, np.concatenate(U), {"phase": np.concatenate(A), "k": np.concatenate(K)}); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; o["passing"] = 1; return gd_ride(o, P, w0, M, live)
def gd_specks(name, at, born, col, vel, size, life, w0, sway=.25, fall=0., spin=2., tip=None):
    """Sparks, flakes or petals left behind: each is born where the guide was, drifts, and is gone."""
    n = len(at); r = np.random.default_rng(n); o = dots(name, at); tag(o, "born", born); tag(o, "vel", vel, "FLOAT_VECTOR"); tag(o, "size", size); tag(o, "life", life); tag(o, "ph", r.uniform(0, 6.28, n)); tag(o, "kind", r.integers(0, 99, n), "INT"); c = np.broadcast_to((.8, .8, .8) if tip is None else tip, (n, 3)); tag(o, "tip", c, "FLOAT_COLOR"); tag(o, "root", c, "FLOAT_COLOR"); tag(o, "light", np.ones(n))
    g = Geo(name); T = gd_clock(g.t); age = T - g.at("born"); ph = g.at("ph"); on = (age * 7.).sat() * (1. - age / g.at("life")).sat() ** .7; a = age.max(0.)
    g.move(offset=g.at("vel", "FLOAT_VECTOR") * a + vec(g.t, (a * 2.1 + ph).sin() * sway - ph.sin() * sway, (a * 1.7 + ph * 1.6).sin() * sway - (ph * 1.6).sin() * sway, a * a * -fall + (a * 2.6 + ph * 2.).sin() * sway * .6 - (ph * 2.).sin() * sway * .6))
    g.dress(col, g.at("kind", "INT"), vec(g.t, a * spin + ph, a * spin * .7 + ph * 2., a * spin * .5 + ph * 3.), g.at("size") * on); g.on(o); o["passing"] = 1; return o
def gd_halo(name, P, eyes, w0, R, color, power, reach=1., flicker=.12, size=None):
    """The glow round something hot. It always faces the camera."""
    def make(t):
        q = now(t); u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); d = ((u - .5) * (u - .5) + (v - .5) * (v - .5)) ** .5 * 2.; k = (1. - d).sat(); f = 1. + ((q["time"] * 9.1).sin() * .6 + (q["time"] * 14.7).sin() * .4) * flicker
        return seen_only(t, 1., C_(color), k ** 5. * 1.6 * power * f + k ** 2.2 * .16 * power * f, True)
    o = mesh(name, np.array([(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)]) * 2 * reach, np.array([(0, 1, 2, 3)]), bare(name, make), False, np.array([(0, 0), (1, 0), (1, 1), (0, 1.)])); o.visible_shadow = o.visible_diffuse = False; o["passing"] = 1; return gd_ride(o, P, w0, R, size)
def gd_light(name, P, w0, energy, color, r=.25, power=None): l = glowball(name, tuple(P[0]), energy, color, r); return gd_ride(l, P, w0, None, None, power)
def gd_seen(rows): return glide.turned(rows)[0]

# ---------------------------------------------------------------- the models
def gd_facets(name, sheets, mat):
    """Folded paper: every facet flat, each a skin of its own so that creases stay sharp. sheets: (corners, pattern)."""
    V, F, U, K, n = [], [], [], [], 0
    for c, pattern in sheets:
        c = np.asarray(c, float); m = len(c); e = c[1] - c[0]; e /= np.linalg.norm(e); N = np.cross(c[1] - c[0], c[-1] - c[0]); g = np.cross(N, e); g /= np.linalg.norm(g) + 1e-9; V.append(c); F += [(n, n + i, n + i + 1) for i in range(1, m - 1)]; U.append(np.column_stack([(c - c[0]) @ e, (c - c[0]) @ g])); K.append(np.full(m, float(pattern))); n += m
    return mesh(name, np.concatenate(V), np.array(F), mat, False, np.concatenate(U), {"kind": np.concatenate(K)})
def gd_washi_(ink=.8, back="#f3ead6", red="#c8281a", gold="#d9a33a", glow=.0):
    """Handmade paper: long fibres, a soft sheen, light coming through. kind 0 is plain, 1 has columns of handwriting, 2 is printed with waves."""
    def make(t):
        u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); k = attr(t, "kind", out="Fac"); is_ = lambda i: 1. - ((k - i).abs() * 4.).sat(); P = vec(t, u * 9., v * 2.2, 0.); hair = noise(t, vec(t, u * 60., v * 7., 1.), 1., 4, .7); fleck = smooth(t, .66, .8, noise(t, P, 3., 5, .7)); c = mix(t, .35 + hair * .3, C_(back), (.98, .95, .88)); c = mix(t, fleck * .16, c, (.62, .5, .33))
        col = u * 17.; f = col.fract(); row = col - f; word = noise(t, vec(t, row * 7.3, v * 26., 3.), 1., 5, .75); stroke = smooth(t, .47, .56, word) * smooth(t, .16, .24, f) * (1. - smooth(t, .66, .8, f)) * smooth(t, .1, .16, noise(t, vec(t, row * 3.1, v * 2.1, 9.), 1., 2)); c = mix(t, stroke * is_(1.) * ink, c, (.018, .016, .02))
        a, b = u * 7., v * 11.; r_ = b - b.fract(); x = (a + (r_ * .5).fract()).fract() - .5; d = (x * x + b.fract() * b.fract() * .3) ** .5; rings = ((d * 15.).sin() * .5 + .5); w = mix(t, smooth(t, .55, .75, rings), C_(red), C_(gold)); c = mix(t, is_(2.), c, w)
        return surface(t, c, .62, hair * .5 + fleck * .3, .25, .003, spec=.32, through=.42, emit=c * glow, thin=(1.15, 1.02, .82))
    return make
def gd_plane(name, s=1.):
    """A paper plane folded out of a letter: keel, wings with their doubled leading edge, a seal in red on the fold."""
    N, K = np.array((0, .82, 0)), np.array((0, -.62, -.21)); sh = []; edge = lambda a, b, u: a * (1 - u) + b * u
    for e in (-1., 1.):
        F_, W, T = np.array((e * .052, -.62, .028)), np.array((e * .53, -.6, .1)), np.array((e * .012, -.62, -.2)); sh += [([N, T, F_] if e > 0 else [N, F_, T], 1), ([N, F_, W] if e > 0 else [N, W, F_], 1)]
        up_ = np.array((0, 0, .007)); a, b = edge(N, W, .02), W + (0, 0, 0); c, d = edge(F_, W, .62), edge(N, F_, .16); sh += [([a + up_, d + up_, c + up_, b + up_] if e > 0 else [a + up_, b + up_, c + up_, d + up_], 0)]
        lo, hi = edge(F_, T, .28), edge(F_, T, .86); q = edge(N, F_, .8), edge(N, T, .82); o = np.array((e * .005, 0, 0)); m0, m1 = edge(q[0], q[1], .2) + o, edge(q[0], q[1], .82) + o; sh += [([m0, edge(m0, lo, .75) + o, edge(m1, hi, .75) + o, m1], 3)]
    def make(t):
        u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); return None
    base = gd_washi_(.85)
    def both(t):
        k = attr(t, "kind", out="Fac"); s_ = base(t); red = surface(t, mix(t, smooth(t, .35, .6, noise(t, node(t, "ShaderNodeUVMap", 0, True), 26., 4)), C_("#b81f14"), C_("#dc4a30")), .6, spec=.3, through=.3); x = t.nodes.new("ShaderNodeMixShader"); put(t, x.inputs[0], (k - 2.).sat()); t.links.new(s_, x.inputs[1]); t.links.new(red, x.inputs[2]); return x.outputs[0]
    o = gd_facets(name, [(np.asarray(c) * s, k) for c, k in sh], gd_mat(name, both)); return o
def gd_crane(name, s=1.):
    """A folded crane: body, neck, head, tail, and two wings that beat. Returns the body and the wings."""
    w = .014; F_, B_, H, K = np.array((0, .24, .03)), np.array((0, -.24, .03)), np.array((0, 0, .15)), np.array((0, 0, -.17)); sh = []
    for e in (-1., 1.):
        X = np.array((e, 1, 1)); S_ = np.array((e * .1, 0, -.02)); flip = (lambda c: c) if e > 0 else (lambda c: c[::-1]); sh += [(flip([F_, H, S_]), 0), (flip([S_, H, B_]), 0), (flip([F_, S_, K]), 2), (flip([S_, B_, K]), 2)]
        sh += [(flip([np.array((e * w, .23, .05)), np.array((e * w, .02, -.12)), np.array((0, .53, .47))]), 0), (flip([np.array((0, .53, .47)), np.array((e * w, .02, -.12)), np.array((0, .3, .0))]), 0)]                   # neck
        sh += [(flip([np.array((0, .535, .475)), np.array((e * w * .8, .47, .385)), np.array((0, .72, .37))]), 2)]                                                                                                       # head, bent forward
        sh += [(flip([np.array((e * w, -.02, -.12)), np.array((e * w, -.23, .05)), np.array((0, -.6, .46))]), 0), (flip([np.array((e * w, -.02, -.12)), np.array((0, -.6, .46)), np.array((0, -.31, .0))]), 0)]           # tail
    mat = gd_mat(name, gd_washi_(.85, "#fbf6ea")); sc = lambda q: [(np.asarray(c) * s, k) for c, k in q]; body = gd_facets(name, sc(sh), mat); wings = []
    for e in (-1., 1.):
        a, b, m, t0, t1 = np.array((0, .22, 0)), np.array((0, -.22, 0)), np.array((0, .0, .012)), np.array((e * .9, .1, .02)), np.array((e * .84, -.05, 0)); f = (lambda c: c) if e > 0 else (lambda c: c[::-1]); k = [(f([a, m, t0]), 0), (f([m, b, t1, t0]), 0)]; d = np.array((0, 0, -.006)); k += [(f([a + d, t0 + d, m + d]), 2), (f([m + d, t0 + d, t1 + d, b + d]), 2)]
        o = gd_facets(name + (" left wing" if e < 0 else " right wing"), sc(k), mat); o.parent = body; o.location = (e * .022 * s, 0, .06 * s); wings.append((o, e))
    return body, wings
def gd_leaf(name, s=1.):
    """A Japanese maple leaf: seven toothed lobes, veins, a curl, a thin red stalk."""
    n, m = 361, 11; th = np.linspace(-math.pi, math.pi, n); lob = np.radians([-128, -84, -41, 0, 41, 84, 128]); L = np.array([.46, .82, .98, 1.08, .98, .82, .46]); wd = np.radians([22, 22, 21.5, 21, 21.5, 22, 22]); phi = np.abs(th[:, None] - lob[None]) / wd[None]; r = (L * (.33 + .67 * np.clip(1 - phi, 0, 1) ** .9)).max(1); own = phi.argmin(1); near = phi.min(1); teeth = 1 + .055 * np.abs(((near * 6.5) % 1) - .5) * (near < 1); r = r * teeth * (1 - .35 * ss(math.radians(150), math.pi, np.abs(th)))
    q = np.linspace(0, 1, m) ** .9; R = r[:, None] * q[None]; x, y = R * np.sin(th)[:, None], R * np.cos(th)[:, None]; fold = -.16 * np.cos(np.clip(near, 0, 1) * math.pi)[:, None] * R * .55; z = fold + .2 * R ** 2 * np.cos(th * 1.)[:, None] - .1 * R ** 3; P = np.stack([x, y, z], -1); vein = np.clip(near, 0, 1.6)[:, None] * np.ones((1, m))
    def make(t):
        ve, rr = attr(t, "vein", out="Fac"), attr(t, "far", out="Fac"); p = node(t, "ShaderNodeTexCoord", "Object", True); g = noise(t, p * (3. / s), 1., 5, .62); fine = noise(t, p * (22. / s), 1., 4, .7); main = 1. - smooth(t, .03, .11, ve * (rr + .25)); side = smooth(t, .78, .97, ((ve * 7. - rr * 16.).sin() * .5 + .5)) * (1. - smooth(t, .5, .95, ve)) * .4
        c = mix(t, smooth(t, .25, .95, rr + (g - .5) * .5), C_("#ff6a16"), C_("#d3180a")); c = mix(t, smooth(t, .82, 1.02, rr + (fine - .5) * .3) * .6, c, C_("#74090a")); c = mix(t, (main * .75 + side).sat(), c, C_("#ffb054")); c = c * (.8 + .4 * fine)
        return surface(t, c, .5, fine * .5 + main * .6, .3, .01, spec=.4, through=.55, emit=c * .12, thin=(1.4, .95, .7))
    o = mesh(name, P.reshape(-1, 3) * s, grid(n, m), gd_mat(name, make), True, None, {"vein": vein.ravel(), "far": (R / np.maximum(r.max(), 1e-6)).ravel()}); k = Works(4); a = np.linspace(0, 1, 9)[:, None]; k.path((np.array((0, 0, 0)) * (1 - a) + np.array((.03, -.62, .1)) * a + np.array((0, 0, -.1)) * (a * (1 - a) * 4)) * s, .014 * s, "#8f2a12", 6, r1=.02 * s, kind="wood"); st = gd_clear(k.done(name + " stalk")); st.parent = o; return o
def gd_lantern(name, s=1.):
    """A river lantern: a paper box on a little wooden raft, ribs, pegs, the flame inside showing through."""
    k = Works(5); w, h = .3 * s, .62 * s
    def paper(t):
        q = now(t); p = node(t, "ShaderNodeTexCoord", "Object", True) * (1. / s); x, y, z = p.split(); r = (x * x + y * y + (z - .2) * (z - .2) * .5) ** .5; f = 1. + ((q["time"] * 8.3).sin() * .5 + (q["time"] * 13.1).sin() * .3 + (q["time"] * 21.7).sin() * .2) * .07; hair = noise(t, p * 26., 1., 4, .7); c = mix(t, smooth(t, .24, .62, r), (1., .62, .2), (1., .2, .03)); k_ = (1.05 - smooth(t, .2, .7, r) * .8) * (.86 + .28 * hair) * f; b = surface(t, mix(t, hair, C_("#d9a866"), C_("#efcf96")), .7, hair, .2, .002, spec=.2, through=.3, emit=c * (k_ * 1.9)); return b
    v = np.array([(-w, -w), (w, -w), (w, w), (-w, w)]); u = np.linspace(0, 1, 9); P = np.stack([np.column_stack([np.interp(np.linspace(0, 4, 33), np.arange(5), np.r_[v[:, j], v[0, j]]) * (1 + .1 * (1 - z_) + .05 * math.sin(z_ * math.pi)) for j in (0, 1)] + [np.full(33, z_ * h)]) for z_ in u]); box = mesh(name, P.reshape(-1, 3), grid(9, 33), gd_mat(name + " paper", paper), True)
    for x, y in v: k.pole([(x * 1.1, y * 1.1, -.02 * s)], [(x, y, h + .05 * s)], .011 * s, "#5a3420", m=6, kind="wood")
    for z_, g in ((0, 1.1), (h, 1.), (h * .5, 1.08)): q = v * g; k.beam(np.column_stack([q, np.full(4, z_)]), np.column_stack([np.roll(q, -1, 0), np.full(4, z_)]), .02 * s, .016 * s, "#6b4128", kind="wood")
    k.box([(0, 0, -.045 * s)], (w * 2.75, w * 2.75, .045 * s), "#6e452a", kind="wood"); [k.path([(sx * w * 1.2, sy * w * 1.2, -.06 * s), (sx * w * 1.24, sy * w * 1.22, -.2 * s), (sx * w * 1.18, sy * w * 1.26, -.36 * s)], .008 * s, "#c43a22", 4, kind="rope") for sx in (-1, 1) for sy in (-1, 1)]; fr = gd_clear(k.done(name + " frame")); fr.parent = box; return box
def gd_umbrella(name, s=1.): k = Works(9); th_wagasa(k, 1.05 * s, "#c9211a", "#f4ead4", 44, .3, .95 * s); return gd_clear(k.done(name))

# ---------------------------------------------------------------- how each of them flies
def gd_ember(rows, w0, keys, start=None, end=None, seed=3, dim=None):
    """A cluster of embers turning about each other, their glow, the light they throw, and the sparks they lose."""
    P = gd_track(rows, keys, .02, seed); P = gd_join(P, *start) if start else P; P = gd_join(P, *end, True) if end else P; n = len(P); t = np.arange(n) / 60; r = np.random.default_rng(seed); hot = bpy.data.materials.new("Guide ember"); hot.use_nodes = True; tt = hot.node_tree; tt.nodes.clear(); oo = tt.nodes.new("ShaderNodeOutputMaterial"); g = noise(tt, node(tt, "ShaderNodeTexCoord", "Object", True), 9., 4, .7); tt.links.new(emit(tt, mix(tt, smooth(tt, .35, .65, g), (1., .11, .01), (1., .5, .13)), 15.), oo.inputs[0])
    V, F_ = ball_(7, 10); V = np.asarray(V); eyes = rows[:, :3]; out_ = np.maximum(1 - (glide.soft(*dim, t) if dim else 0 * t), .001)
    for i in range(16):         # a loose swarm, not a ball
        a, b, c = r.uniform(0, 6.28, 3); R_ = .06 + .62 * (i / 15) ** .85; q = P + np.stack([np.sin(t * (3.4 - i * .13) + a) * R_, np.cos(t * (2.7 - i * .09) + b) * R_, np.sin(t * (2.1 + i * .07) + c) * R_ * .8], 1); k = (.062 - .0022 * i) * r.uniform(.6, 1.1) * (1 + .25 * fbm3(V[:, 0] * 3 + i, V[:, 1] * 3, V[:, 2] * 3, 3, i))[:, None]; o = mesh(f"Guide ember {i}", V * k, F_, hot, True); gd_ride(o, q, w0, gd_turn("x", t * 2 + a) @ gd_turn("z", t * 1.3 + b), out_)
    gd_halo("Guide ember glow", P, eyes, w0, gd_seen(rows), "#ff7a26", .7, 1.6, size=out_); gd_light("Guide ember light", P, w0, 420, "#ff7a2a", .3, 420 * out_)
    s_ = bpy.data.materials.get("Guide spark") or bpy.data.materials.new("Guide spark"); s_.use_nodes = True; t2 = s_.node_tree; t2.nodes.clear(); o2 = t2.nodes.new("ShaderNodeOutputMaterial"); t2.links.new(emit(t2, (1., .27, .035), 10.), o2.inputs[0]); col = bit("guide spark", s_, 1.) if False else collection("guide spark"); mesh("spark", np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.4), (0, 0, -1.4)]) * .5, np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]), s_, True, None, {}, col)
    m = 1500; i = r.integers(0, n, m); v = np.gradient(P, axis=0) * 60; gd_specks("Guide sparks", P[i] + r.normal(0, .3, (m, 3)), (w0 + i * GD["step"]) / GD["rate"] + r.uniform(0, .05, m), col, v[i] * r.uniform(.72, 1.02, (m, 1)) + r.normal(0, .6, (m, 3)) + (0, 0, .35), r.uniform(.018, .055, m) * r.uniform(.5, 1, m), r.uniform(.6, 2.2, m), w0, .3, -.1)
    gd_breeze("Guide ember air", P, rows, w0, 5, (4.5, -7.), 1.2, .8, .034, "#ff9a4a", .3, 1.5, seed=seed, live=np.minimum(gd_live(len(P), start, end), out_)); return P
def gd_paperplane(rows, w0, keys, start=None, end=None, seed=5, size=1.15):
    P = gd_track(rows, keys, .014, seed); P = gd_join(P, *start) if start else P; P = gd_join(P, *end, True) if end else P; t = np.arange(len(P)) / 60; R, v = gd_frame(P, .42, .5, .75); R = R @ gd_turn("y", .16 * np.sin(t * 1.7 + 1) + .07 * np.sin(t * 3.9)) @ gd_turn("x", .07 * np.sin(t * 1.3)); o = gd_plane("Guide paper plane", size); gd_ride(o, P, w0, R)
    gd_breeze("Guide plane air", P, rows, w0, 4, (4.5, -8.), 1.2, .5, .034, "#fff6e8", .26, 1., seed=seed, live=gd_live(len(P), start, end)); return P
def gd_mapleleaf(rows, w0, keys, start=None, end=None, seed=7, size=.62, grow=None, scaled=False, phase=0., alone=None):
    """scaled: it shrinks as it comes closer, so that it always looks as large as at 10.5 metres. phase: how long it had been turning before. alone: (second, second): between them the little ones and the wind join it, or leave it if the first is the later one."""
    P = gd_track(rows, keys, .02, seed, phase); P = gd_join(P, *start) if start else P; P = gd_join(P, *end, True) if end else P; t = np.arange(len(P)) / 60; a = (t + phase) * 1.25; R = gd_seen(rows) @ gd_turn("x", -.5 + .62 * np.sin(a * 1.1)) @ gd_turn("y", .75 * np.sin(a * .83 + 1.2)) @ gd_turn("z", a * .9 + .5 * np.sin(a * .7)); k = np.ones(len(t)) if grow is None else glide.soft(*grow, t)
    far = np.linalg.norm(P - rows[:, :3], axis=1) / GD_HAND[2] if scaled else np.ones(len(t)); k = k * far; more = np.ones(len(t)) if alone is None else glide.soft(*alone, t) if alone[0] < alone[1] else 1 - glide.soft(alone[1], alone[0], t); o = gd_leaf("Guide leaf", size); gd_ride(o, P, w0, R, np.maximum(k, .0001)); r = np.random.default_rng(seed)
    for i in range(6):          # a few smaller ones come along
        q = P + (glide.iron(np.stack([np.sin(t * (.8 + .1 * i) + i * 1.9) * (1.3 + .3 * i), np.cos(t * (.7 + .1 * i) + i * 2.3) * (1.2 + .3 * i), np.sin(t * (.9 + .07 * i) + i) * (.7 + .15 * i)], 1), 4, 1) - np.gradient(P, axis=0) * 60 * (.09 + .05 * i)) * far[:, None]; c = gd_leaf(f"Guide leaf {i}", size * r.uniform(.3, .5)); gd_ride(c, q, w0, gd_turn("x", t * r.uniform(1.4, 2.6) + i) @ gd_turn("y", t * r.uniform(1., 2.2) + i * 2) @ gd_turn("z", t * r.uniform(.6, 1.6)), np.maximum(k * more, .0001))
    gd_breeze("Guide leaf air", P, rows, w0, 5, (5., -8.), 1.5, .75, .038, "#fff1da", .27, 1., seed=seed, live=np.minimum(gd_live(len(P), start, end), np.maximum(more, .001))); return P
def gd_riverlantern(rows, w0, keys, start=None, end=None, seed=9, size=.95, energy=520, power=None):
    P = gd_track(rows, keys, .012, seed); P = gd_join(P, *start) if start else P; P = gd_join(P, *end, True) if end else P; t = np.arange(len(P)) / 60; v = glide.iron(np.gradient(P, axis=0) * 60, 20, 3); acc = glide.iron(np.gradient(v, axis=0) * 60, 20, 3); s_ = lambda a: np.clip(-a * .028, -.3, .3); R = gd_turn("z", .35 * np.sin(t * .5) + .6) @ gd_turn("x", s_(acc[:, 1]) + .1 * np.sin(t * 1.9)) @ gd_turn("y", -s_(acc[:, 0]) + .1 * np.sin(t * 1.5 + 1)); o = gd_lantern("Guide lantern", size); gd_ride(o, P, w0, R); c = P + (0, 0, .28 * size)
    gd_halo("Guide lantern glow", c, rows[:, :3], w0, gd_seen(rows), "#ff9a44", .5, 1.7, .06); gd_light("Guide lantern light", c, w0, energy, "#ff9a4a", .3, power); gd_breeze("Guide lantern air", P, rows, w0, 4, (4., -7.), 1.2, .6, .033, "#ffd9a0", .24, 1.1, seed=seed, live=gd_live(len(P), start, end)); return P
def gd_kasa(rows, w0, keys, start=None, end=None, seed=11, size=1., grow=None):
    P = gd_track(rows, keys, .02, seed); P = gd_join(P, *start) if start else P; P = gd_join(P, *end, True) if end else P; t = np.arange(len(P)) / 60; M = gd_seen(rows); R = M @ gd_turn("x", -1.02 + .34 * np.sin(t * .95)) @ gd_turn("y", .42 * np.sin(t * .75 + .8)) @ gd_turn("z", t * 1.35 + .4 * np.sin(t * .6)); o = gd_umbrella("Guide umbrella", size); gd_ride(o, P, w0, R, np.maximum(glide.soft(*grow, t), .02) if grow else None)
    gd_breeze("Guide umbrella air", P, rows, w0, 5, (5., -9.), 1.9, .7, .038, "#eef4ff", .26, 1., seed=seed, live=gd_live(len(P), start, end)); return P
def gd_wind(rows, w0, keys, start=None, end=None, seed=13, snow=(1., .35)):
    """Nothing but the wind: long threads winding round one line, and what it carries, snow at first and petals later. snow: how much of it is snow at the start and at the end."""
    P = gd_track(rows, keys, .02, seed); P = gd_join(P, *start) if start else P; P = gd_join(P, *end, True) if end else P; n = len(P); r = np.random.default_rng(seed); M = gd_seen(rows)
    gd_breeze("Guide wind", P, rows, w0, 9, (7.4, -18.), 2.5, .3, .034, "#ffffff", .36, 1.1, .34, .55, seed, live=gd_live(len(P), start, end)); gd_breeze("Guide wind hairs", P, rows, w0, 18, (6.6, -14.), 2.1, .42, .013, "#ffffff", .42, 1.1, .42, .45, seed + 1, live=gd_live(len(P), start, end))
    m = 2600; i = r.integers(0, n, m); a = r.uniform(0, 6.28, m); R_ = 2.1 * r.random(m) ** .7; at = P[i] + np.einsum("nij,nj->ni", M[i], np.stack([np.cos(a) * R_ * 1.3, np.sin(a) * R_ * .7, r.uniform(-3, 2.4, m)], 1)); v = np.gradient(P, axis=0) * 60; flake = bit("flake", fluff_("Guide snow", 1.), .021); petal = bit("petal", mote_("Guide petals", .9), .12); k = r.random(m) < np.interp(i, [0, n], snow)
    for name, who, col, size, tips in (("Guide flakes", k, flake, (.6, 1.7), ("#f4f8ff", "#dfe9ff")), ("Guide petals", ~k, petal, (.6, 1.4), ("#ffd3e0", "#ffb3c9", "#fff1f3"))):
        if who.sum(): c = np.array([C_(q) for q in tips])[r.integers(0, len(tips), who.sum())]; gd_specks(name, at[who], (w0 + i[who] * GD["step"]) / GD["rate"], col, v[i[who]] * r.uniform(.84, 1.06, (who.sum(), 1)) + r.normal(0, .7, (who.sum(), 3)), r.uniform(*size, who.sum()), r.uniform(1.1, 2.6, who.sum()), w0, .55, .05, 3., c)
    return P
def gd_papercrane(rows, w0, keys, start=None, end=None, seed=17, size=1.1, beat=1.15, grow=None, still=None, rests=None):
    """grow: (seconds, seconds, size to begin with, as a share). still: when its wings begin to beat; rests: when they stop. Sitting, it keeps them half raised."""
    P = gd_track(rows, keys, .014, seed); P = gd_join(P, *start) if start else P; P = gd_join(P, *end, True) if end else P; n = len(P); t = np.arange(n) / 60; live = (glide.soft(*still, t) if still else 1. + 0 * t) * (1 - glide.soft(*rests, t) if rests else 1.); big = grow[2] + (1 - grow[2]) * glide.soft(*grow[:2], t) if grow else 1. + 0 * t; ph = t * beat * 6.28; P = P + np.stack([0 * t, 0 * t, -.055 * np.cos(ph - .6) * size * live], 1); R, v = gd_frame(P, .36, .5, .6); R = R @ gd_turn("x", .1 + .05 * np.sin(ph)); body, wings = gd_crane("Guide crane", size); gd_ride(body, P, w0, R, big); up_ = .2 + (.52 * np.sin(ph) + .1 * np.sin(ph * 2)) * live + .28 * (1 - live)
    for o, e in wings: gd_ride(o, np.tile(np.array(o.location), (n, 1)), w0, gd_turn("y", -e * up_))
    gd_breeze("Guide crane air", P, rows, w0, 4, (2.4, -5.), .9, .55, .025, "#fffaf0", .27, 1., seed=seed, live=gd_live(len(P), start, end)); return P

GD_KINDS = dict(ember=gd_ember, plane=gd_paperplane, leaf=gd_mapleleaf, lantern=gd_riverlantern, umbrella=gd_kasa, wind=gd_wind, crane=gd_papercrane)
def gd_guides_(region, W, zero):
    """Sets out the guide of every way that has one (GUIDES in ways_calm.py)."""
    if "--noguide" in args: return
    for way, g in glide.guides(region).items():
        if way not in W: continue
        g = dict(g); kind = g.pop("kind"); keys = [list(k) for k in g.pop("keys")]; T = (len(W[way]) - 1) / 60; z = T / g.pop("of", T); keys = [[k[0] * z, *k[1:]] for k in keys]      # `of`: how long the way was when these moments were chosen
        for n_ in ("start", "end"): g.update({n_: (g[n_][0], g[n_][1] * z, g[n_][2] * z)} if n_ in g else {})
        for n_ in ("dim", "grow", "still", "rests", "alone"): g.update({n_: (g[n_][0] * z, g[n_][1] * z, *g[n_][2:])} if n_ in g else {})
        near_ = g.pop("near", 1.); over = g.pop("over", None); hand = (*GD_HAND[:2], GD_HAND[2] * near_); keys = [[0, *hand], [.55, *hand]] + keys if way == "in" else keys + ([[T - .6, *hand], [T, *hand]] if over is None else [[T - over[0], *hand], [T - over[0] + .55, *hand]] + [[T - over[0] + s_, x_, y_, d_ * near_] for s_, x_, y_, d_ in over[1]])      # over: (seconds in which both places are seen, the first keys of the next place's own guide)
        GD["wait"], GD["stay"] = g.pop("wait", False), g.pop("stay", False); lit = g.pop("lit", None); P = GD_KINDS[kind](W[way], zero[way], keys, **g); GD["wait"] = GD["stay"] = False
        if lit: n_ = len(P); M = gd_seen(W[way]); gd_light("Guide lamp " + way, P + np.einsum("nij,j->ni", M, np.array((-.5, .8, 1.7))), zero[way], lit[0], lit[1], .35, lit[0] * gd_live(n_, g.get("start"), g.get("end")))      # at night it brings a little light of its own, from our side
        said("guide", way, kind)
    GD["wait"] = GD["stay"] = False
def probe_(region, W, n=(17, 10)):
    """What stands where in the resting picture: place, metres and name, on a coarse grid."""
    moment_(200.); dg = bpy.context.evaluated_depsgraph_get(); M = cam.matrix_world.copy(); k = cam.data.lens / 18; out = []
    for y in np.linspace(.04, .96, n[1]):
        for x in np.linspace(.02, .98, n[0]):
            d = M.to_3x3() @ Vector(((x - .5) * 2 / k, (.5 - y) * 2 * 9 / 16 / k, -1)).normalized(); p = M.translation.copy()
            for _ in range(12):
                hit, q, nn, i, ob, mw = S.ray_cast(dg, p, d)
                if not hit or not (ob.get("passing") or any(w in ob.name.lower() for w in ("veil", "cloud", "mist", "vapour", "air |", "scud", "rain", "petal", "shaft"))): break
                p = q + d * .05
            if hit: out.append([round(float(x), 3), round(float(y), 3), *[round(float(v), 2) for v in q], round((q - M.translation).length, 1), ob.name])
    json.dump(out, open(f"{SHOP}/out/{region}/probe.json", "w")); said("probe", len(out))
