# ================================================================ boats and the waterfront
# Every boat floats at z = 0 and points along +x. Lamps, fire, flags, smoke and lights are children of its hull, so moving the hull moves it all.
bt_kept = {}
def bt_once(key, make):
    """Makes a thing the first time it is asked for, and keeps it."""
    if key not in bt_kept: bt_kept[key] = make()
    return bt_kept[key]
def bt_with(word, other, make):
    """Builds something while one of the workshop's words means something else."""
    g = globals(); old = g[word]; g[word] = other
    try: return make()
    finally: g[word] = old

# ---------------------------------------------------------------- surfaces
def bt_place(t):
    """A place on the thing itself, not in the world: it stays put when a boat moves, and shifts from copy to copy."""
    r = rnd(t); return node(t, "ShaderNodeTexCoord", "Object", True) + vec(t, r * 37., r * 53., r * 29.)
def bt_afloat(o):
    """Gives an object the same surfaces, worked out in its own space."""
    for i, m in enumerate(o.data.materials):
        if not m or not m.name.startswith("Skin ") or m.name.endswith(" afloat"): continue
        a = bpy.data.materials.get(m.name + " afloat")
        if a is None:
            a = m.copy(); a.name = m.name + " afloat"; t = a.node_tree; old = [l.to_socket for l in t.links if l.from_node.type == "NEW_GEOMETRY" and l.from_socket.name == "Position"]; p = bt_place(t); [t.links.new(p.k, s) for s in old]
            for n in t.nodes:
                if n.name.startswith("climate moss"): n.name = "scrubbed"; n.outputs[0].default_value = .07
        o.data.materials[i] = a
    return o
bt_aged = aged
def bt_tidal(t, c, rough, h, *a):
    """What years do to a hull: soaked and dark at the water, a beard of weed along the edge, a rim of dried salt above it."""
    c, rough, h = bt_aged(t, c, rough, h, *a); P = bt_place(t); z = node(t, "ShaderNodeTexCoord", "Object", True).split()[2]; n, f = noise(t, P, 1.9, 5, .66), noise(t, P * (1., 1., .35), 11., 4, .7); l = z - (n - .5) * .3
    wet, weed, salt = 1. - smooth(t, .03, .24, l), 1. - smooth(t, -.02, .11, l + (f - .5) * .2), smooth(t, .14, .22, l) * (1. - smooth(t, .22, .42, l)) * smooth(t, .42, .7, f)
    c = mix(t, salt * .4, c * (1. - wet * .62), (.36, .35, .31)); c = mix(t, weed * .85, c, mix(t, f, (.006, .014, .005), (.05, .085, .018))); return c, rough * (1. - wet * .66), h + weed * f * .012
def bt_wetted(t, c, rough, h, *a):
    """Boards that have had water and fish over them all day: dark, shining patches between dry ones."""
    c, rough, h = bt_aged(t, c, rough, h, *a); P = bt_place(t); n, f = noise(t, P * (.8, 1.5, 1.), 1.1, 5, .6), noise(t, P, 14., 4, .7); w = smooth(t, .5, .6, n + (f - .5) * .12); return c * (1. - w * .5) * (.9 + f * .2), rough * (1. - w * .74), h * (1. - w * .5)
def bt_cord_(t):
    """Laid rope: a is 0 on the back of a strand and 1 in the groove between two."""
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); f, g = noise(t, vec(t, x * 260., a * 5., o * 90.), 1., 3, .7), noise(t, P, 2.7, 4, .62); c, k, h = aged(t, c * (1.2 - a * .95) * (.5 + f * .95) * (.7 + g * .6), .92, f * .0012, .3); return pbr(t, c, k, h, spec=.12, sheen=.2)
def bt_fish_(t):
    """Wet skin with scales: a runs round the body, x along it."""
    x, a, b, end, e, o, c = edges(t); s = cellular(t, vec(t, x * 1.35, a, 0.), 150.); g = noise(t, vec(t, x * 14. + o * 40., a * 14., 0.), 1., 3, .6); w = smooth(t, .2, .75, c.dot((.33, .33, .33))); return pbr(t, c * (.72 + g * .5) * (1.08 - s * .3), .15 + g * .16, s * .0005, metal=w * .3, coat=.3, spec=.5)
def bt_sail_(t):
    """Hard-worn canvas: sewn from narrow cloths, stained by rain, thin enough for the sun to shine through."""
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); weave = (x * 820.).sin() * (a * 820.).sin(); big, mid, run = noise(t, P, .32, 5, .62), noise(t, P, 1.7, 5, .66), noise(t, P * (1.7, 1.7, .16), 1., 5, .64); s = ((x / .72).fract() - .5).abs(); seam = smooth(t, .466, .49, s); cloth_ = ((x / .72) - (x / .72).fract()) * .6180339
    c = c * (.62 + big * .5 + (cloth_ + o).fract() * .2) * (.8 + mid * .4) * (.95 + weave * .05); c = mix(t, smooth(t, .52, .72, run) * .5, c, c * vec(t, .5, .42, .4)); c = mix(t, smooth(t, .6, .74, mid * .6 + big * .4) * .4, c, vec(t, .3, .27, .22)) * (1. - seam * .4); h = weave * .0004 + seam * .003 + mid * .012
    l = t.nodes.new("ShaderNodeBsdfTranslucent"); put(t, l.inputs[0], c * vec(t, 1.35, 1.1, .85)); m = t.nodes.new("ShaderNodeMixShader"); m.inputs[0].default_value = .38; t.links.new(pbr(t, c, .86, h, spec=.12, sheen=.25), m.inputs[1]); t.links.new(l.outputs[0], m.inputs[2]); return m.outputs[0]
def bt_mat_(t):
    """Woven rush: fine straws across, a warp cord every hand's width."""
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); s = (x * 420.).sin() * .5 + .5; w = ((a / .028).fract() - .5).abs(); f, g = noise(t, vec(t, x * 90., a * 6., o * 60.), 1., 3, .7), noise(t, P, 2.2, 4, .62); tuck = smooth(t, .38, .5, w); c, k, h = aged(t, c * (.62 + s * .3) * (.55 + f * .8) * (.7 + g * .6) * (1. - tuck * .45), .82, s * .0012 - tuck * .002, .3); return pbr(t, c, k, h, spec=.25, sheen=.1)
def bt_cane_(joints):
    """Bamboo gone the colour of tobacco after years outdoors."""
    def make(t):
        x, a, b, end, e, o, c = edges(t); s = o * 41.; P, up = where_(t); f, m, g = noise(t, vec(t, x * 1.7 + s, a * 95., b * 95.), 1., 3, .68), noise(t, vec(t, x * .9 + s, a * 11., b * 11.), 1., 4, .65), noise(t, P, 3.3, 5, .66); c = c * mix(t, smooth(t, .32, .7, m), (1.2, 1.12, .98), (.5, .4, .33)) * (.5 + f * .9) * (.62 + g * .7); c = mix(t, smooth(t, .48, .7, g) * .45, c, vec(t, .3, .27, .22) * (.6 + f * .7)); h = f * .0008
        if joints: d = ((x / .42 + s).fract() - .5).abs(); n = 1. - smooth(t, 0., .02, d); c = mix(t, (1. - smooth(t, .02, .11, d)) * .35, c, c * 1.5 + .03) * (1. - n * .65); h = h + n * .003
        c, k, h = aged(t, c, .5 + m * .25, h, .4, .9, .5); return pbr(t, c, k, h, spec=.35)
    return make
def bt_ember_(t):
    """Charcoal with fire inside it, breathing."""
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); q = now(t)["time"]; g = attr(t, "glow", out="Fac"); n = noise(t, P, 21., 5, .72); b_ = noise(t, P * 7. + vec(t, 0., 0., q * .55), 1., 3, .6); hot = smooth(t, .36, .68, n * .55 + b_ * .5); return pbr(t, mix(t, hot, (.055, .05, .048), (.012, .009, .008)), .9, n * .006, spec=.1, emit=mix(t, hot, (.45, .012, .001), (1., .26, .03)) * (hot ** 2.4 * g))
def bt_clear_(rough=.03, through=.92, ior=1.45):
    def make(t):
        x, a, b, end, e, o, c = edges(t); P, up = where_(t); n = noise(t, P, 9., 4, .6); p = t.nodes.new("ShaderNodeBsdfPrincipled")
        for k_, v in (("Base Color", c * (.8 + n * .4)), ("Roughness", rough + n * .05), ("Transmission Weight", through), ("IOR", ior)): put(t, p.inputs[k_], v)
        return p.outputs[0]
    return make
def bt_patina_(t):
    """Copper left at sea: chalky green, worn back to metal on its rim."""
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); f, g = noise(t, P, 60., 3, .7), noise(t, P, 9., 4, .65); w = smooth(t, .45, .62, f * .5 + g * .5 + (o - .5) * .5); return pbr(t, mix(t, w, mix(t, f, (.035, .13, .1), (.13, .29, .23)), c * (.7 + f * .6)), .72 - w * .35, f * .0006, metal=w * .9, spec=.4)
def bt_leaf_(t): x, a, b, end, e, o, c = edges(t); P, up = where_(t); v = (a * 520.).sin() * .5 + .5; g = noise(t, P, 12., 3, .6); return surface(t, c * (.45 + o * .8) * (.8 + v * .25) * (.7 + g * .6), .2 + g * .25, v * .3 + g, .3, .004, .6, .28)
for bt_n, bt_m in dict(hull=lambda: bt_with("aged", bt_tidal, lambda: material("Skin hull", timber_())), deck=lambda: bt_with("aged", bt_wetted, lambda: material("Skin deck", timber_())), cord=lambda: material("Skin cord", bt_cord_), fish=lambda: material("Skin fish", bt_fish_), sail=lambda: material("Skin sail", bt_sail_), mat=lambda: material("Skin mat", bt_mat_), ember=lambda: material("Skin ember", bt_ember_), glass=lambda: material("Skin glass", bt_clear_()), ice=lambda: material("Skin ice", bt_clear_(.07, .88, 1.31)), leaf=lambda: material("Skin leaf", bt_leaf_), patina=lambda: material("Skin patina", bt_patina_), cane=lambda: material("Skin cane", bt_cane_(True)), split=lambda: material("Skin split", bt_cane_(False))).items():
    if bt_n not in SKINS: SKINS[bt_n] = bt_m(); KINDS.append(bt_n)
BT_HULL, BT_PALE, BT_DARK, BT_DECK, BT_COPPER, BT_BRASS, BT_CANE = "#4a3527", "#a87d50", "#2a1c14", "#82684a", "#a8673c", "#a87f38", "#ab8b5a"

# ---------------------------------------------------------------- joinery with true edges
def bt_axes(P, up=UP):
    """Along, across and upright at every point of a path."""
    P = np.asarray(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; up = np.broadcast_to(np.asarray(up, float), P.shape); e = np.cross(d, up); n = np.linalg.norm(e, axis=1); e[n < 1e-3] = (1., 0, 0) if abs(d[0][0]) < .9 else (0, 1., 0); e /= np.linalg.norm(e, axis=1)[:, None]; return d, e, np.cross(e, d)
def bt_run(k, R, Q, tint, kind="wood", own=None, glow=0., side=None):
    """Long pieces, smooth along the grain and sharp across it. R: rings of corners (pieces, stations, corners, 3); Q: the same corners in the plane of the cut. side gives each long face its own colour."""
    R = np.asarray(R, float); R = R[None] if R.ndim == 3 else R; n, m, c = R.shape[:3]; Q = np.broadcast_to(np.asarray(Q, float), (n, m, c, 2)); mid = R.mean(2); x = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(mid, axis=1), axis=2), 1)], 1); L = x[:, -1]; X = np.broadcast_to((x - L[:, None] / 2)[..., None, None], (n, m, c, 1)); W = np.concatenate([X, Q], -1); g = R[:, m // 2]; turn = (np.cross(g, np.roll(g, -1, 1)).sum(1) * (mid[:, min(m // 2 + 1, m - 1)] - mid[:, max(m // 2 - 1, 0)])).sum(1) < 0; order = np.where(turn[:, None], np.arange(c)[None, ::-1], np.arange(c)[None]); R, W = (np.take_along_axis(a, order[:, None, :, None], 2) for a in (R, W))
    pair = lambda a: np.stack([a, np.roll(a, -1, 2)], 3).reshape(n, m * c * 2, 3); ends = lambda a: np.concatenate([a[:, 0], a[:, -1]], 1); V, W = np.concatenate([pair(R), ends(R)], 1), np.concatenate([pair(W), ends(W)], 1)
    s, i = np.meshgrid(np.arange(m - 1), np.arange(c), indexing="ij"); a = ((s * c + i) * 2).ravel(); b = a + 2 * c; j = np.arange(1, c - 1, 2); z = m * c * 2; q = np.concatenate([np.stack([a, a + 1, b + 1, b], 1), np.stack([z + j + 1, z + j, z + 0 * j, z + j + 2], 1)[:, [2, 3, 0, 1]], np.stack([0 * j, j, j + 1, j + 2], 1) + z + c])
    H = np.stack([L / 2, np.abs(Q[..., 0]).max((1, 2)), np.abs(Q[..., 1]).max((1, 2))], 1); col = np.asarray(C_(tint) if isinstance(tint, str) else tint, float)
    if side is not None: col = np.concatenate([np.repeat(np.broadcast_to(np.asarray([C_(v) for v in side], float)[order[0] if turn[0] else np.arange(c)][None], (m, c, 3)).reshape(-1, 3), 2, 0), np.broadcast_to(np.asarray(C_(side[0]), float), (2 * c, 3))])
    k._add(V, q, col, glow, True, W, H, kind, own)
def bt_square(w, h, c):
    """The corners of a squared timber with its edges planed off."""
    x, y = np.asarray(w, float) / 2, np.asarray(h, float) / 2; return np.stack([np.stack(np.broadcast_arrays(a, b), -1) for a, b in ((-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c))], -2)
def bt_bar(k, P, w, h, tint, up=UP, c=None, kind="wood", own=None, glow=0.):
    """A squared timber bent along a path: w across, h upright; both may change on the way."""
    P = np.asarray(P, float); m = len(P); w, h = (np.broadcast_to(np.asarray(v, float), (m,)) for v in (w, h)); d, e, u = bt_axes(P, up); c = float(np.clip(.13 * min(w.min(), h.min()), .0015, .016)) if c is None else c; Q = bt_square(w, h, c); bt_run(k, P[:, None] + e[:, None] * Q[..., :1] + u[:, None] * Q[..., 1:], Q, tint, kind, own, glow)
def bt_bars(k, A, B, w, h, tint, up=UP, bow=.004, c=None, kind="wood", own=None, glow=0.):
    """Many straight timbers at once, each a little bowed as real ones are."""
    A, B = np.broadcast_arrays(np.asarray(A, float).reshape(-1, 3), np.asarray(B, float).reshape(-1, 3)); n = len(A); w, h = (np.broadcast_to(np.asarray(v, float), (n,)) for v in (w, h)); d = B - A; L = np.linalg.norm(d, axis=1)[:, None]; d = d / (L + 1e-9); e = np.cross(d, np.broadcast_to(np.asarray(up, float), d.shape)); q = np.linalg.norm(e, axis=1); e[q < 1e-3] = np.where(np.abs(d[q < 1e-3][:, :1]) < .9, (1., 0, 0), (0, 1., 0)); e /= np.linalg.norm(e, axis=1)[:, None]; u = np.cross(e, d); c = np.clip(.13 * np.minimum(w, h), .0015, .016) if c is None else np.broadcast_to(c, (n,))
    f = np.array([0, .3, .7, 1.]) if bow else np.array([0, 1.]); Q = bt_square(w, h, c); b = (k.r.normal(0, bow, (n, 2)) * L)[:, None] * np.sin(f * math.pi)[None, :, None]; M = A[:, None] + (B - A)[:, None] * f[None, :, None] + e[:, None] * b[..., :1] + u[:, None] * b[..., 1:]; bt_run(k, M[:, :, None] + e[:, None, None] * Q[:, None, :, :1] + u[:, None, None] * Q[:, None, :, 1:], Q[:, None], tint, kind, own, glow)
def bt_plank(k, A, B, N, t, tint, c=.004, kind="wood", own=None, inside=None):
    """A board between its lower and upper edge lines, t thick on the side away from N."""
    A, B = np.asarray(A, float), np.asarray(B, float); a = B - A; w = np.linalg.norm(a, axis=1)[:, None]; a = a / (w + 1e-9); N = np.broadcast_to(np.asarray(N, float), A.shape); N = N - a * (N * a).sum(1)[:, None]; N = N / (np.linalg.norm(N, axis=1)[:, None] + 1e-9); o = np.zeros_like(w); c = min(c, t * .3); S_ = np.stack([np.concatenate(v, 1) for v in ((o + c, o), (w - c, o), (w, o - c), (w, o - t + c), (w - c, o - t), (o + c, o - t), (o, o - t + c), (o, o - c))], 1)
    bt_run(k, A[:, None] + a[:, None] * S_[..., :1] + N[:, None] * S_[..., 1:], np.concatenate([S_[..., :1] - w[:, None] / 2, S_[..., 1:] + t / 2], -1), tint, kind, own, side=None if inside is None else [tint] * 3 + [inside] * 3 + [tint] * 2)
def bt_studs(k, C, N, T, size=(.05, .032, .003), tint=BT_COPPER, kind="patina"):
    """Covers over nail heads: small bevelled plates lying on a surface. N points out of it, T runs along the plate."""
    C = np.asarray(C, float).reshape(-1, 3); n = len(C); N, T = (np.broadcast_to(np.asarray(v, float), (n, 3)) for v in (N, T)); N = N / (np.linalg.norm(N, axis=1)[:, None] + 1e-9); T = T - N * (T * N).sum(1)[:, None]; T = T / (np.linalg.norm(T, axis=1)[:, None] + 1e-9); S_ = np.cross(N, T); z = np.broadcast_to(np.asarray(size, float), (n, 3)) * k.r.uniform(.85, 1.12, (n, 1)); q = np.array([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0), (-.72, -.62, 1), (.72, -.62, 1), (.72, .62, 1), (-.72, .62, 1)]); l = q[None] * np.stack([z[:, 0] / 2, z[:, 1] / 2, z[:, 2]], 1)[:, None]
    k._add(C[:, None] + T[:, None] * l[..., :1] + S_[:, None] * l[..., 1:2] + N[:, None] * l[..., 2:], np.array([(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]), tint, 0., False, l, z / 2, kind)
def bt_along(P, gap, inset=0.):
    """Evenly spaced places on a path, with the way it runs there."""
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(int(round((L[-1] - 2 * inset) / gap)), 1); t = np.linspace(inset, L[-1] - inset, n + 1); X = np.column_stack([np.interp(t, L, P[:, i]) for i in range(3)]); d = np.gradient(P, axis=0); D = np.column_stack([np.interp(t, L, d[:, i]) for i in range(3)]); return X, D / (np.linalg.norm(D, axis=1)[:, None] + 1e-9), t / L[-1]

# ---------------------------------------------------------------- rope, bamboo, staves
def bt_carry(P):
    """A frame carried along a path without twisting: two directions square to it at every point."""
    P = np.asarray(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; e = np.zeros_like(P); x = np.cross(d[0], (0, 0, 1.) if abs(d[0][2]) < .9 else (1., 0, 0))
    for i in range(len(P)): x = x - d[i] * (x @ d[i]); x = x / (np.linalg.norm(x) + 1e-12); e[i] = x
    return d, e, np.cross(d, e)
def bt_rope(k, P, r, tint=ROPE, coarse=1., frayed=0.):
    """Three-strand rope, really twisted. coarse > 1 saves faces far away; frayed leaves a brush of loose yarn at the end."""
    P = np.asarray(P, float); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); P = steps_(P, min(r * 1.15 * coarse, L / 4)) if L > r * 5 else P; n = len(P); d, e, u = bt_carry(P); x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; j = np.arange(7); a = j[None] * math.tau / 6 + (x / (r * 7.5 * max(1., coarse * .8)) * math.tau)[:, None]; q = np.where(j % 2, .8, 1.13)[None] * r; V = P[:, None] + (e[:, None] * np.cos(a)[..., None] + u[:, None] * np.sin(a)[..., None]) * q[..., None]; l = np.stack(np.broadcast_arrays(x[:, None], (j % 2).astype(float)[None], 0.), -1); k._add(V.reshape(1, -1, 3), grid(n, 7), tint, 0., True, l.reshape(1, -1, 3), (99., 9., 9.), "cord")
    if frayed: m = 16; b = k.r.normal(0, .42, (m, 3)); o = P[-1] + b * r * .9; D = d[-1] + b * .7; k.pole(o, o + D / np.linalg.norm(D, axis=1)[:, None] * frayed * k.r.uniform(.5, 1.1, (m, 1)), r * .16, tint, r * .05, 3, kind="cord")
def bt_lash(k, C, D, R, turns=5, r=.007, tint=ROPE, wide=None, sy=1.):
    """A lashing: turns of cord round a pole at C that runs along D. sy squeezes it into an oval."""
    D = np.asarray(D, float); D = D / np.linalg.norm(D); e = np.cross(D, (0, 0, 1.) if abs(D[2]) < .9 else (1., 0, 0)); e /= np.linalg.norm(e); u = np.cross(D, e); w = wide or turns * r * 2.05; t = np.linspace(0, turns, int(turns * 14) + 1); a = t * math.tau; bt_rope(k, np.asarray(C, float) + D * ((t / turns - .5) * w)[:, None] + (e * np.cos(a)[:, None] + u * np.sin(a)[:, None] * sy) * (R + r), r, tint, 1.7)
def bt_knot(k, at, s, r=.007, tint=ROPE, yaw=0., tails=.12):
    """A knot with two short ends."""
    a = np.linspace(0, math.tau, 40); P = np.stack([np.sin(a) + 2 * np.sin(2 * a), np.cos(a) - 2 * np.cos(2 * a), -np.sin(3 * a) * .9], -1) * s / 3; R = np.array([(math.cos(yaw), -math.sin(yaw), 0), (math.sin(yaw), math.cos(yaw), 0), (0, 0, 1)]); at = np.asarray(at, float); bt_rope(k, P @ R.T + at, r, tint, 1.5)
    if tails: [bt_rope(k, bend_(np.array([(0, 0, 0), (q * tails * .45, .02, tails * .05), (q * tails * .7, .05, -tails * .4), (q * tails * .75, .03, -tails)]), 9) @ R.T + at, r, tint, 1.6, tails * .25) for q in (-1, 1)]
def bt_coil(k, at, R=.24, turns=6, layers=2, r=.013, tint=ROPE, tail=None, seed=0):
    """A rope coiled down by hand: every ring a little off the last, its end trailing where it was dropped (a list of points)."""
    q = np.random.default_rng(seed); n = 26; a = np.linspace(0, turns * layers * math.tau, turns * layers * n); t = a / math.tau; lay = np.minimum((t / turns).astype(int), layers - 1); f = t / turns - lay; f = np.where(lay % 2, 1 - f, f); w = np.interp(t, np.arange(turns * layers + 1), q.normal(0, .035, turns * layers + 1)); R_ = R * (1 + w) - f * turns * r * 1.9; P = np.stack([R_ * np.cos(a) + np.interp(t, np.arange(turns * layers + 1), q.normal(0, .01, turns * layers + 1)), R_ * np.sin(a) * .95, r + lay * r * 1.75 + .004 * np.sin(a * 3.3 + 1)], -1)[::-1]
    if tail is not None: P = np.concatenate([P[:-3], bend_(np.vstack([P[-3:-2], P[-3:-2] + (.02, .1, 0), np.asarray(tail, float)]), 24)[1:]])
    bt_rope(k, P + np.asarray(at, float), r, tint, 1.3, frayed=.05 if tail is not None else 0.)
def bt_bamboo(k, P, r0, r1=None, tint=BT_CANE, m=8, joint=.42, cut=True):
    """A bamboo pole along a path, thicker at its joints, hollow where it was sawn."""
    P = np.asarray(P, float); L0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = L0[-1]; j = np.arange(.21, L - .02, joint); x = np.unique(np.clip(np.r_[0, L, (j[:, None] + (-.016, -.004, .006, .02)).ravel(), np.linspace(0, L, max(len(P), 3))], 0, L)); C = np.column_stack([np.interp(x, L0, P[:, i]) for i in range(3)]); b = np.exp(-(np.abs(x[:, None] - j[None]).min(1) / .007) ** 2) if len(j) else 0 * x; R = (r0 + ((r1 or r0) - r0) * x / L) * (1 + .16 * b); d, e, u = bt_carry(C); a = np.linspace(0, math.tau, m + 1); O = e[:, None] * np.cos(a)[None, :, None] + u[:, None] * np.sin(a)[None, :, None]; V = C[:, None] + O * R[:, None, None]; own = float(k.r.integers(0, 41)) / 41
    k._add(V.reshape(1, -1, 3), grid(len(x), m + 1)[:, ::-1], tint, 0., True, np.stack(np.broadcast_arrays(x[:, None], np.cos(a)[None] * R[:, None], np.sin(a)[None] * R[:, None]), -1).reshape(1, -1, 3), (99., 9., 9.), "cane", np.full((1, len(x) * (m + 1)), own))
    if cut: [k.sheet(np.stack([C[i] + O[i] * R[i], C[i] + O[i] * R[i] * .7, C[i] + O[i] * R[i] * .66 + s * d[i] * r0 * .8, np.repeat(C[i][None], m + 1, 0) + s * d[i] * r0 * .8])[:, ::s], np.repeat(np.array([C_(tint), C_(tint), C_("#3a2c18"), C_("#241a0e")]), m + 1, 0), 0., False, "split") for i, s in ((0, 1), (-1, -1))]
def bt_staves(k, at, prof, n=18, tint=PINE_, t=.016, sy=1., gap=.0016, vary=.16, kind="wood"):
    """A vessel built of staves: prof is its outside, (radius, height) from the bottom up."""
    p = np.asarray(prof, float); m = len(p); a = np.arange(n) / n * math.tau; w = p[:, 0] * math.tan(math.pi / n) - gap; c = .003; o, s = np.stack([np.cos(a), np.sin(a), 0 * a], 1), np.stack([-np.sin(a), np.cos(a), 0 * a], 1); Q = np.stack([np.stack([q * (w - i), np.full(m, -j)], -1) for q, i, j in ((-1, c, 0.), (1, c, 0.), (1, 0., c), (1, 0., t), (-1, 0., t), (-1, 0., c))], 1); R = (o[:, None, None] * (p[:, :1] + Q[..., 1])[None, ..., None] + s[:, None, None] * Q[None, ..., :1]) * (1, sy, 1) + UP * p[:, 1][None, :, None, None] + np.asarray(at, float); T = np.array(C_(tint)) * k.r.uniform(1 - vary, 1 + vary, (n, 1)); bt_run(k, R, Q[None], T, kind)
def bt_hoop(k, C, R, r=.0045, tint=BT_CANE, strands=3, sy=1., m=72, turns=0):
    """A hoop of split bamboo, plaited round a tub."""
    a = np.linspace(0, math.tau, m + 1); turns = turns or max(5, int(R * 42))
    for s in range(strands): q = a * turns + s * math.tau / strands; x = R + r * (.7 + .5 * np.cos(q)); P = np.stack([x * np.cos(a), x * np.sin(a) * sy, r * 1.5 * np.sin(q)], -1) + np.asarray(C, float); k.path(P, r * .85, np.array(C_(tint)) * k.r.uniform(.8, 1.2), 4, kind="split")
def bt_tub(k, at, r0, r1, h, n=18, tint=PINE_, sy=1., fill=None, hoops=(.17, .8), t=.016, foot=.02):
    """A coopered tub: staves, a sunken bottom, two plaited hoops. fill = (how full, colour of the water)."""
    at = np.asarray(at, float); q = np.linspace(0, 1, 4); f = lambda v: r0 + (r1 - r0) * v; bt_staves(k, at, np.stack([f(q), h * q], 1), n, tint, t, sy); k.turned([(0, foot), (f(foot / h) - t * .6, foot)], at, tint, 20, 0., sy, "planks"); [bt_hoop(k, at + UP * h * v, f(v), .0045, BT_CANE, 3, sy) for v in hoops]
    if fill: z = fill[0]; a = np.linspace(0, math.tau, 25); v = np.linspace(0, f(z) - t * .8, 6); k.sheet(np.stack([np.stack([x * np.cos(a), x * np.sin(a) * sy, h * z + .0018 * np.sin(x * 90 + a * 2)], -1) for x in v]) + at, fill[1], 0., True, "glaze")

# ---------------------------------------------------------------- hulls
class Shell:
    """The port side of a hull as a few long lines, bottom first, each running from stern to stem. It answers how wide and how high the boat is anywhere."""
    def __init__(s, lines, n=64): s.S = np.stack([bend_(np.asarray(l, float), n) for l in lines])
    def cut(s, x): return np.array([[np.interp(x, l[:, 0], l[:, 1]), np.interp(x, l[:, 0], l[:, 2])] for l in s.S])
    def half(s, x, z):
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); Y, Z = (np.stack([np.interp(x, l[:, 0], l[:, i]) for l in s.S]) for i in (1, 2)); o = Y[0] * 1.
        for j in range(len(s.S) - 1): o = np.where(z > Z[j], Y[j] + (Y[j + 1] - Y[j]) * np.clip((z - Z[j]) / (Z[j + 1] - Z[j] + 1e-9), 0, 1), o)
        return o
    def rail(s, x): l = s.S[-1]; return np.interp(x, l[:, 0], l[:, 1]), np.interp(x, l[:, 0], l[:, 2])
    def edge(s, x, e=1, out=0., up=0.): y, z = s.rail(np.asarray(x, float)); return np.stack(np.broadcast_arrays(x, e * (y + out), z + up), -1)
def bt_skin(k, sh, t=.036, tint=BT_HULL, inside=BT_DECK, top=None, lap=.03, joints=((.36,), (.62,), (.45, .8)), nails=.26, kind="hull", copper=BT_COPPER, stud=(.062, .038, .003)):
    """The planking of both sides: each strake laps the one below it, is pieced together at joints and nailed along every seam under copper covers."""
    n = sh.S.shape[1]; r = k.r; q = len(sh.S) - 1
    for j in range(q):
        A, B = sh.S[j], sh.S[j + 1]; a = B - A; w = np.linalg.norm(a, axis=1)[:, None]; T = np.gradient(A + B, axis=0); N = -np.cross(T, a); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; a = a / (w + 1e-9); A = A + N * lap * (j > 0) - a * .035 * (j > 0); cut = [0] + [int(v * n) for v in joints[j % len(joints)]] + [n - 1]; wob = np.asarray(fbm2(np.arange(n) * .11, np.full(n, j * 7.3), 3, 5))[:, None] * .012; A = A + a * wob
        for e in (1, -1):
            f = np.array((1., e, 1.)); c = tint if top is None or j < q - 1 else top
            for i0, i1 in zip(cut[:-1], cut[1:]): g = np.r_[.0025, np.zeros(i1 - i0 - 1), -.0025][:, None] * T[i0:i1 + 1] / np.linalg.norm(T[i0:i1 + 1], axis=1)[:, None]; bt_plank(k, (A[i0:i1 + 1] + g) * f, (B[i0:i1 + 1] + g) * f, N[i0:i1 + 1] * f, t, c, .005, kind, np.array([r.uniform(.3, .75)]), inside)
            if nails:
                X, D, u = bt_along(A + a * .055 + N * .001, nails, .12); M = np.column_stack([np.interp(u, np.linspace(0, 1, n), N[:, i]) for i in range(3)]); X = X + D * r.normal(0, .012, (len(X), 1)); bt_studs(k, X * f, M * f, D * f, stud, copper)
                for i in cut[1:-1]: h = np.array([.16, .42, .68, .9]); C = A[i] + (B[i] - A[i]) * h[:, None] + N[i] * .001; d = T[i] / np.linalg.norm(T[i]); bt_studs(k, np.concatenate([C + d * .045, C - d * .045]) * f, N[i] * f, a[i] * f, stud, copper)
def bt_stem(k, sh, w=.13, deep=.3, rise=.5, tint=BT_HULL, cap=BT_BRASS, band="#8e2417", ahead=None):
    """The great raked timber the planks run into, thin at its front edge, with a metal cap and straps. Returns its middle line from under water to the tip."""
    E_ = sh.S[:, -1][:, [0, 2]]; d0, d1 = E_[0] - E_[1], E_[-1] - E_[-2]; d0, d1 = d0 / np.linalg.norm(d0), d1 / np.linalg.norm(d1); q = np.vstack([E_[0] + d0 * .55 + (-.12, 0), E_, E_[-1] + (d1 if ahead is None else np.asarray(ahead)) * rise]); P = steps_(np.column_stack([q[:, 0], 0 * q[:, 0], q[:, 1]]), .08); P = bend(P, len(P)); d, e, u = bt_axes(P, (-1., 0, .35)); u = -u; v = np.linspace(0, 1, len(P)); f = deep * (.82 + .3 * v ** 3); g = w * (1 - .12 * v)
    def ring_(i, k1=1., grow=0.): return np.stack([np.stack([a * g[i] * k1 / 2 + np.sign(a) * grow, b * f[i] + c * grow], -1) for a, b, c in ((-1, -.42, -1), (1, -.42, -1), (1, .08, 0), (.24, .58, 1), (-.24, .58, 1), (-1, .08, 0))], 1)
    def piece(i, tint, kind, grow=0.): Q = ring_(i, 1., grow); bt_run(k, P[i][:, None] + e[i][:, None] * Q[..., :1] + u[i][:, None] * Q[..., 1:], Q, tint, kind)
    n = len(P); piece(np.arange(n), tint, "hull"); b = max(3, int(deep * 1.05 / .08)); tip = np.arange(n - b, n); met = "metal" if cap != "#1d1512" else "lacquer"; piece(tip, cap, met, .006); [piece(np.arange(i, i + 2), cap, met, .009) for i in (n - b, n - b - 5)]; piece(np.arange(n - b - 4, n - b), band, "lacquer", .003); Q = ring_(np.array([n - 1]), 1., .006)[0]; Q = np.vstack([Q, Q[:1]]); m_ = Q[:-1].mean(0); k.sheet(np.stack([P[-1] + d[-1] * h + e[-1] * (m_[0] + (Q[:, :1] - m_[0]) * g_) + u[-1] * (m_[1] + (Q[:, 1:] - m_[1]) * g_) for h, g_ in ((.0, 1.), (.012, .97), (.022, .86), (.03, .5), (.032, .0))]), cap, 0., False, met); bt_studs(k, np.concatenate([P[i] + e[i] * (s_ * (g[i] / 2 + .0065)) + u[i] * (f[i] * np.array([-.3, -.1]))[:, None] for i in (n - 2, n - b + 1) for s_ in (-1, 1)]), np.repeat([e[i] * s_ for i in (n - 2, n - b + 1) for s_ in (-1, 1)], 2, 0), d[-1], (.022, .022, .004), cap, "metal")
    for i in np.linspace(4, n - b - 7, 5).astype(int): bt_studs(k, np.array([P[i] + e[i] * s * (g[i] / 2 + .001) - u[i] * f[i] * .1 for s in (-1, 1)]), np.array([e[i] * s for s in (-1, 1)]), d[i], (.062, .042, .003))
    return P
def bt_headboard(k, sh, tint=BT_HULL, cap=BT_PALE):
    """The square raked bow of a river boat: planks across from side to side under a heavy head timber. Returns the middle line of its face."""
    E_ = sh.S[:, -1]; z = np.linspace(E_[0, 2], E_[-1, 2], 5); f = lambda v, i: np.interp(v, E_[:, 2], E_[:, i]); N = (E_[-1, 2] - E_[0, 2], 0, E_[0, 0] - E_[-1, 0])
    for a, b in zip(z[:-1], z[1:]): A, B = (np.array([(f(v, 0), y, v) for y in np.linspace(-1, 1, 5) * (f(v, 1) + .01)]) for v in (a + .003, b - .003)); bt_plank(k, A, B, N, .05, tint, .006, "hull"); X, D, u = bt_along((A + B) / 2 + np.array(N) / np.linalg.norm(N) * .001, .16, .05); bt_studs(k, X, N, D)
    y = E_[-1, 1] + .12; bt_bar(k, [(E_[-1, 0] + .02, -y, E_[-1, 2] + .05), (E_[-1, 0] + .05, 0, E_[-1, 2] + .06), (E_[-1, 0] + .02, y, E_[-1, 2] + .05)], .2, .13, cap); [bt_bar(k, [(E_[-1, 0] + .02, e * y, E_[-1, 2] + .05), (E_[-1, 0] + .02, e * (y + .007), E_[-1, 2] + .05)], .19, .12, "#d8cdb4", kind="lacquer") for e in (1, -1)]; return np.stack([E_[:, 0], 0 * E_[:, 0], E_[:, 2]], 1)
def bt_rails(k, sh, w=.13, h=.05, tint=BT_PALE, rub=BT_DARK, out=.02):
    """A cap along the top of both sides, and a rubbing strake just under it."""
    l = sh.S[-1]; keep = l[:, 1] > w * .5; P = l[keep]
    for e in (1, -1):
        Q = P * (1, e, 1) + (0, e * out, h / 2 - .004); n = len(Q); c = int(n * (.42 if e > 0 else .56)); [bt_bar(k, Q[a:b], w, h, tint) for a, b in ((0, c + 1), (c, n))]; X, D, u = bt_along(Q + (0, 0, h / 2), .5, .2); bt_studs(k, X, UP, D, (.034, .034, .003)); bt_bar(k, P * (1, e, 1) + (0, e * (.045 + out), -.055), .05, .075, rub)
def bt_beam(k, sh, x, drop=.12, w=.17, h=.12, past=.13, tint=BT_PALE, tip="#d8cdb4", wedge=BT_DARK):
    """A beam through both sides: its ends stand out past the planks, painted, each with a wedge driven through."""
    y, z = sh.rail(x); z = float(z) - drop; o = float(sh.half(x, z)) + past; bt_bar(k, [(x, -o, z), (x, -o * .5, z + .012), (x, o * .5, z + .012), (x, o, z)], w, h, tint); [(bt_bar(k, [(x, e * o, z), (x, e * (o + .006), z)], w * .94, h * .94, tip, kind="lacquer"), k.box((x, e * (o - past * .42), z), (.03, .028, h * 1.75), wedge, kind="wood")) for e in (1, -1)]; return z
def bt_ribs(k, sh, X, tint=BT_DECK, w=.055, t=.05, inset=.036):
    """Frames that follow the inside of the planking from the floor to the rail."""
    for x in X:
        c = sh.cut(x); c = np.column_stack([np.interp(np.linspace(0, len(c) - 1, 9), np.arange(len(c)), c[:, i]) for i in (0, 1)]); n = np.gradient(c, axis=0); n = np.column_stack([-n[:, 1], n[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None]
        for e in (1, -1): P = np.column_stack([np.full(9, x), c[:, 0] + n[:, 0] * (inset + t / 2), c[:, 1] + n[:, 1] * (inset + t / 2)]) * (1, e, 1); bt_bar(k, P, w, t, tint, np.column_stack([0 * n[:, 0], n[:, 0] * e, n[:, 1]]))
def bt_floor(k, sh, x0, x1, z, wide=.19, t=.028, tint=BT_DECK, gap=.006, holes=True, clear=.045, seed=0, wet=0., camber=0.):
    """Loose floor boards between two bulkheads, the outer ones cut to the curve of the hull."""
    r = np.random.default_rng(seed); X = np.linspace(x0, x1, 10); zz = z(X) if callable(z) else np.full(10, float(z)); H = sh.half(X, zz) - clear; n = int(math.ceil(H.max() / wide)); T = np.array(C_(tint))
    for e in (1, -1):
        for j in range(n):
            a, b = np.minimum(np.full(10, j * wide + gap / 2), H), np.minimum(np.full(10, (j + 1) * wide - gap / 2), H); ok = b - a > .02; ok = np.arange(10)[ok]
            if len(ok) < 2: continue
            s = slice(ok[0], ok[-1] + 1); d = r.normal(0, .0025) + r.normal(0, .0015) * np.linspace(-1, 1, 10); f = lambda y: zz - camber * (y / (H.max() + 1e-6)) ** 2 + d; bt_plank(k, np.column_stack([X, e * a, f(a)])[s], np.column_stack([X, e * b, f(b)])[s], UP, t, tuple(T * r.uniform(.78, 1.2)), .0035, "deck")
            if holes and len(ok) > 7: q = (j + .5) * wide; k.turned([(0, .0006), (.016, .0006)], (x0 + .14, e * q, float(np.interp(x0 + .14, X, f(np.full(10, q))))), "#120c08", 10, kind="wood"); bt_studs(k, [(x, e * q, float(np.interp(x, X, f(np.full(10, q))))) for x in (x0 + .05, x1 - .05)], UP, (1, 0, 0), (.02, .02, .003), IRON, "metal")
def bt_wall(k, sh, x, z0, z1, tint=BT_DECK, wide=.17, t=.03, N=(1., 0, 0)):
    """A bulkhead of upright boards across the boat, cut to the hull."""
    y = float(sh.half(x, z1)) - .04; e = np.arange(-y, y + .01, wide); e = np.linspace(-y, y, len(e))
    for a, b in zip(e[:-1], e[1:]): m = (abs(a) + abs(b)) / 2; q = np.linspace(z0, z1, 7); ok = sh.half(x, q) - .03 > m; lo = q[ok][0] if ok.any() else z1 - .1; bt_plank(k, [(x, a + .002, lo), (x, a + .002, z1)], [(x, b - .002, lo), (x, b - .002, z1)], N, t, tint)

# ---------------------------------------------------------------- the catch
BT_DOT = ball_(5, 7); BT_CHIP = (np.array([(-.5, -.42, -.4), (.46, -.5, -.44), (.5, .38, -.5), (-.4, .5, -.42), (-.36, -.3, .4), (.4, -.42, .5), (.3, .44, .36), (-.46, .3, .5)]), np.array([(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]))
# length, then along the body from snout to tail root: back, belly, half the width; colours of back, side, belly; dorsal height, depth of the tail's fork
BT_FISH = dict(
    tai=(.42, (.012, .085, .165, .212, .212, .16, .078, .042, .05), (-.02, -.045, -.09, -.135, -.15, -.125, -.055, -.034, -.044), (.008, .032, .058, .074, .074, .055, .028, .014, .01), "#8e2420", "#c65c4c", "#ecd2c6", .085, .45),
    saba=(.36, (.0, .03, .068, .096, .104, .088, .044, .017, .017), (-.01, -.028, -.062, -.09, -.1, -.084, -.04, -.016, -.016), (.006, .027, .05, .064, .067, .054, .027, .011, .009), "#123f4c", "#7fa3a8", "#eceee6", .05, .7),
    iwashi=(.2, (.0, .028, .06, .084, .09, .076, .04, .016, .016), (-.01, -.03, -.064, -.09, -.098, -.08, -.038, -.015, -.015), (.006, .024, .042, .05, .052, .042, .022, .01, .008), "#173553", "#8fb0c0", "#f0f0e8", .045, .7),
    buri=(.82, (.0, .034, .074, .1, .11, .095, .05, .018, .018), (-.012, -.034, -.07, -.1, -.112, -.095, -.046, -.017, -.017), (.006, .03, .056, .07, .074, .06, .03, .012, .01), "#1d4456", "#9fb7b8", "#f1efe6", .04, .75))
def bt_fish(k, kind, bend=0., fine=1., seed=0):
    """A fish about its own middle, snout to +x, belly down; bend curls it sideways, which is downhill once it lies on its side."""
    L, zt, zb, hw, *cols, fin, fork = BT_FISH[kind]; r = np.random.default_rng(seed); n, m = int(28 * fine), int(14 * fine); q = bend_(np.column_stack([(0, .04, .12, .25, .42, .6, .8, .93, 1.), zt, zb, hw]), n); t, up_, dn, w = q[:, 0], q[:, 1] * L, q[:, 2] * L, np.maximum(q[:, 3], .004) * L; X = L * (.48 - .8 * t); a = np.linspace(0, math.tau, m + 1); warp = lambda P: P + np.stack([0 * P[..., 0], bend * (P[..., 0] - .06 * L) ** 2 / L, 0 * P[..., 0]], -1)
    P = np.stack([np.broadcast_to(X[:, None], (n, m + 1)), w[:, None] * np.sin(a), np.where(np.cos(a) > 0, up_[:, None] * np.cos(a), -dn[:, None] * np.cos(a))], -1); s = np.abs(a - math.pi)[None] / math.pi; T = t[:, None]; back, side, belly = (np.array(C_(c)) for c in cols); mix_ = lambda A, B, f: A + (B - A) * np.broadcast_to(f, (n, m + 1))[..., None]; C = mix_(mix_(np.broadcast_to(belly, P.shape), side, ss(.3, .5, s)), back, ss(.56, .76, s))
    if kind == "saba": C = mix_(C, back * .16, ss(.05, .5, np.sin(T * 62 + 2.6 * np.sin(s * 21))) * ss(.56, .66, s) * .9)
    if kind == "buri": C = mix_(C, np.array(C_("#c9a53a")), np.exp(-((s - .55) / .055) ** 2) * .85 * ss(.1, .3, T))
    if kind == "iwashi": C = mix_(C, back * .3, ss(.72, .95, np.sin(T * 55)) * np.exp(-((s - .58) / .035) ** 2) * ss(.2, .3, T))
    if kind == "tai": C = mix_(C, back, ss(.2, .75, np.sin(T * 44) * .5 + .5) * np.exp(-((s - .56) / .2) ** 2) * .3 * ss(.24, .34, T))
    C = C * (1 - .62 * np.exp(-((T - .245 - .05 * np.cos((s - .45) * 2.6)) / .013) ** 2) * ss(.1, .2, s))[..., None]; C = mix_(C, side * .6 + back * .2, ss(.06, .0, T) * .8); k.sheet(warp(P), C.reshape(-1, 3), 0., True, "fish")
    f = lambda v, z: np.interp(v, t, z); ft = np.array(C_(cols[0])) * (.9 if kind == "tai" else .5) + np.array(C_(cols[1])) * .3
    def fins(v0, v1, z, H, m_, lean, sg=1): v = np.linspace(v0, v1, m_); h = H * L * np.interp(np.linspace(0, 1, m_), (0, .18, .6, 1), (.35, 1, .8, .25)) * np.where(np.arange(m_) % 2, .8, 1.06); B = np.stack([L * (.48 - .8 * v), 0 * v, f(v, z) - sg * .006 * L], -1); top = B + np.stack([-lean * h, 0 * h, sg * h], -1); k.sheet(warp(np.stack([B, top], 1)), np.stack([np.broadcast_to(ft, B.shape), ft * np.where(np.arange(m_) % 2, .55, 1.35)[:, None]], 1).reshape(-1, 3), 0., False, "fish")
    fins(.26 if kind == "tai" else .36, .86 if kind == "tai" else .55, up_, fin, 15 if kind == "tai" else 7, .5); fins(.66, .86, dn, fin * .8, 7, .6, -1); kind != "tai" and fins(.62, .92, up_, fin * .55, 9, .9)
    al = np.linspace(-1, 1, 9); R = np.array([0, .4, .75, 1.])[:, None]; l = L * .2 * (1 - fork * (1 - np.abs(al)) ** 1.3 * .75) * np.where(np.arange(9) % 2, .95, 1.03); o = np.array((X[-1], 0, 0)); k.sheet(warp(o + np.stack([-np.cos(al * .72) * l * R, 0 * R * l, np.sin(al * .72) * l * R * 1.25 + np.sign(al) * .012 * L * (1 - R)], -1)), (ft * (np.where(np.arange(9) % 2, .6, 1.3) * (1.1 - .5 * R))[..., None]).reshape(-1, 3), 0., False, "fish")
    for e in (1, -1):
        b = np.array((X[0] + (X[-1] - X[0]) * .29, e * f(.29, w) * .96, -.02 * L)); g = np.linspace(-.55, .35, 5); k.sheet(warp(np.stack([b + np.stack([0 * g, 0 * g, g * .03 * L], -1), b + np.stack([-np.cos(g) * .15 * L, e * .035 * L + 0 * g, np.sin(g) * .15 * L - .02 * L], -1)])), ft, 0., False, "fish"); ey = np.array([(L * (.48 - .8 * .125), e * f(.125, w) * .9, f(.125, up_) * .36)]); k.stamp(*BT_DOT, warp(ey), (.05 * L, .02 * L, .05 * L), "#d9c27a" if kind == "tai" else "#dfe4e2", kind="fish"); k.stamp(*BT_DOT, warp(ey + (0, e * .006 * L, 0)), (.028 * L, .016 * L, .028 * L), "#050505", kind="glaze"); k.path(warp(np.array([(X[0] - .002, e * .004 * L, -.004 * L), (X[0] - .035 * L, e * f(.05, w) * .8, -.022 * L), (X[0] - .07 * L, e * f(.09, w) * .95, -.03 * L)])), .0035 * L, "#1a0c0a", 3, kind="glaze")
def bt_school(kind, n=3):
    """Registers a few differently curled fish of one kind."""
    def make(k, r): bt_fish(k, kind, r.uniform(-.55, .9), .8 if kind == "iwashi" else 1., int(r.integers(99)))
    KIT["bt_" + kind] = make
[bt_school(x) for x in BT_FISH]
@prop
def bt_ika(k, r):
    """A fresh squid, mantle to +x."""
    L = .2; x = np.array([.5, .46, .36, .2, 0, -.2, -.3, -.34]) * L * 1.5; R = np.array([.0, .02, .05, .075, .085, .08, .07, .05]) * L * 2.6; a = np.linspace(0, math.tau, 15); P = np.stack([np.broadcast_to(x[:, None], (8, 15)), R[:, None] * np.cos(a), R[:, None] * np.sin(a) * .8], -1); P = finer(P, 18, 15); sp = np.asarray(fbm2(P[..., 0] * 160, P[..., 1] * 160 + P[..., 2] * 90, 2, 4)); C = np.array(C_("#efd9cf")) * (1 - ss(.1, .3, sp)[..., None] * np.array((.35, .75, .72))); k.sheet(P, C.reshape(-1, 3), 0., True, "fish"); g = np.linspace(0, 1, 8); [k.sheet(np.stack([np.stack([.75 * L - g * .5 * L, e * np.interp(g, (0, 1), (.0, .13)) * L, 0 * g], -1), np.stack([.75 * L - g * .52 * L, e * L * (.13 * g + .3 * np.sin(g * math.pi) ** .8), .02 * L * np.sin(g * 9)], -1)], 1), "#e3b7ac", 0., False, "fish") for e in (1, -1)]
    k.blob((-.58 * L, 0, 0), (.2 * L, .2 * L, .16 * L), "#e8c4b8", kind="fish"); k.stamp(*BT_DOT, [(-.58 * L, e * .1 * L, .01 * L) for e in (1, -1)], .07 * L, "#0a0a0c", kind="glaze")
    for i in range(10): b = (i % 5 - 2) * .22; l = L * (1.15 if i in (2, 7) else .62) * r.uniform(.85, 1.1); v = np.linspace(0, 1, 9); k.path(np.stack([-.64 * L - v * l * math.cos(b), math.sin(b) * l * v + .03 * L * np.sin(v * 7 + i), .02 * L * (1 if i < 5 else -1) + .012 * np.sin(v * 5 + i * 2)], -1), .013 * L * 1.6, "#dba99d", 5, r1=.004 * L, kind="fish")
@prop
def bt_surume(k, r):
    """A squid split, pressed flat on a bamboo stick and hung to dry; it hangs from its middle at z = 0."""
    v = np.linspace(0, 1, 17); w = np.interp(v, (0, .1, .2, .3, .37, .5, .88, 1), (.003, .05, .098, .088, .045, .055, .062, .046)); u = np.linspace(-1, 1, 7); c = r.uniform(-1, 1, 2) * .02; P = np.stack([w[:, None] * u, (c[0] + .02) * u ** 2 + .014 * np.sin(v[:, None] * 5 + c[1] * 90), np.broadcast_to(.02 - v[:, None] * .31, (17, 7))], -1); T = np.array(C_("#e2a566")) * (.62 + .5 * np.abs(u)[None, :, None] ** .6 * np.ones((17, 1, 1))) * (.75 + .5 * v[:, None, None]) * r.uniform(.7, 1.1); k.sheet(P, T.reshape(-1, 3), 0., True, "leaf"); k.pole((-.085, .006, -.17), (.085, .006, -.165), .0035, BAMB, m=5)
    for i in range(9): x = (i - 4) * .0095; q = np.linspace(0, 1, 7); l = r.uniform(.1, .2); Y = np.stack([x * (1 + q * .9) + .008 * np.sin(q * 6 + i), .012 * np.sin(q * 5 + i * 1.7), -.28 - q * l], -1); s = .008 * (1 - q * .75); k.sheet(np.stack([Y - s[:, None] * (1, 0, 0), Y + s[:, None] * (1, 0, 0)], 1), "#a8643a", 0., True, "leaf")
def bt_leaves(k, at, n, rx, ry, r, tint="#3f6a26", L=.15, lift=.0):
    """A bed of broad bamboo leaves, wet, laid every way."""
    p = strew(r, n, rx, ry); y = r.uniform(0, math.tau, n); l = L * r.uniform(.75, 1.2, n); t = np.linspace(0, 1, 5); w = np.interp(t, (0, .25, .6, 1), (.02, .115, .085, .0)); u = np.array([-1, 0, 1.]); c = r.uniform(-.25, .5, n); X = l[:, None, None] * (t[:, None] - .5)[None]; Y = l[:, None, None] * (w[:, None] * u)[None]; Z = l[:, None, None] * ((np.abs(u) * .035 - .012)[None, None] + c[:, None, None] * ((t - .5) ** 2)[None, :, None] * -.8) + (r.uniform(0, .014, n) + lift)[:, None, None]; X = np.broadcast_to(X, Y.shape); cy, sy = np.cos(y)[:, None, None], np.sin(y)[:, None, None]
    V = np.stack([X * cy - Y * sy + p[:, :1, None], X * sy + Y * cy + p[:, 1:, None], Z], -1).reshape(n, 15, 3) + np.asarray(at, float); lo = np.stack([X, Y, 0 * X], -1).reshape(n, 15, 3); k._add(V, grid(5, 3), np.array(C_(tint)) * r.uniform(.55, 1.5, (n, 1)), 0., True, lo, (99., 9., 9.), "leaf")
def bt_ice(k, C, size, r):
    """Broken ice."""
    C = np.asarray(C, float).reshape(-1, 3); n = len(C); k.stamp(*BT_CHIP, C, size * r.uniform(.3, 1., (n, 1)) * r.uniform(.45, 1.5, (n, 3)), "#e2f1f6", r.uniform(0, 6.3, n), r.uniform(-.9, .9, n), r.uniform(-.9, .9, n), "ice", False)
@prop
def bt_tubtai(k, r):
    """A wide low tub: red bream on wet leaves and broken ice."""
    bt_tub(k, (0, 0, 0), .35, .37, .2, 24, "#b5814c"); k.turned([(0, .12), (.33, .12)], (0, 0, 0), "#2c3f3d", 20, kind="glaze"); bt_leaves(k, (0, 0, .135), 44, .3, .3, r); bt_ice(k, np.column_stack([strew(r, 130, .31), r.uniform(.128, .158, 130)]), .036, r)
    for i, (x, y, a) in enumerate(((-.03, .13, .12), (.02, -.01, -.07), (-.02, -.15, .06))): add(k, "bt_tai", (x, y, .185 + .012 * i), a + (math.pi if i == 1 else 0), 1.02, i, .02, (1.42, -1.38, 1.45)[i])
    bt_leaves(k, (.1, .02, .235), 4, .16, .2, r, "#5a8a2e", .17)
@prop
def bt_pailsaba(k, r):
    """A pail of mackerel, heads down."""
    bt_tub(k, (0, 0, 0), .16, .195, .29, 16, "#a8743f", fill=(.62, "#28434a")); [k.box((e * .19, 0, .35), (.026, .06, .2), PINE_) for e in (1, -1)]; bt_bamboo(k, [(-.215, 0, .425), (.215, 0, .425)], .014, None, BT_CANE, 7)
    for i, q in enumerate(strew(r, 11, .062)): add(k, "bt_saba", (*q, .25 + .022 * (i % 3)), r.uniform(0, 6.3), .92, i % 3, r.uniform(1.25, 1.5), r.uniform(-.5, .5))
@prop
def bt_basketiwashi(k, r):
    """A flat basket of sardines, tipped in and still sliding."""
    weave(k, (0, 0, 0), [(.24, 0), (.31, .06), (.33, .13)], BT_CANE, 6, 30); bt_leaves(k, (0, 0, .07), 22, .27, .27, r)
    for i, q in enumerate(strew(r, 46, .25)): h = 1 - (np.hypot(*q) / .3) ** 2; add(k, "bt_iwashi", (*q, .085 + .075 * h * r.uniform(.5, 1)), r.normal(.4, .55) + (math.pi if r.random() < .3 else 0), r.uniform(.9, 1.12), i % 3, r.normal(0, .1), r.choice((-1, 1)) * r.uniform(1.15, 1.5))
@prop
def bt_pailika(k, r):
    """Squid in a pail of melting ice."""
    bt_tub(k, (0, 0, 0), .17, .2, .24, 16, "#9c6b3c", fill=(.7, "#5c757a")); bt_ice(k, np.column_stack([strew(r, 80, .165), r.uniform(.165, .2, 80)]), .034, r); [add(k, "bt_ika", (*q, .205 + .012 * i), i * 1.1 + r.uniform(-.3, .3), .82, i % 3, r.uniform(-.1, .2), r.uniform(-.4, .4)) for i, q in enumerate(strew(r, 6, .07))]; [bt_rope(k, sag((-.2, e * .02, .2), (.2, e * .02, .2), -.17, 16), .007, ROPE, 1.4) for e in (1,)]
def bt_knife(k, at, yaw=0.):
    """A fish knife: a deep blade, a magnolia handle and a horn ferrule."""
    f = Works(2); u = np.linspace(0, 1, 9); lo = np.interp(u, (0, .1, .75, 1), (-.028, -.032, -.022, .006)); f.sheet(np.stack([np.stack([u * .19, 0 * u, lo], -1), np.stack([u * .19, 0 * u + .0022, 0 * u + .008], -1), np.stack([u * .19, 0 * u - .0022, 0 * u + .008], -1), np.stack([u * .19, 0 * u, lo], -1)], 1), "#b9c0c4", 0., False, "metal"); bt_bar(f, [(-.13, 0, -.006), (0, 0, 0)], .022, .028, "#cbb083"); bt_bar(f, [(-.012, 0, 0), (.006, 0, 0)], .024, .03, "#15110f", kind="glaze"); k.put(f, at, yaw, 1., 0., 1.5)
@prop
def bt_board(k, r):
    """A cutting board in use: a bream half filleted, the knife laid down beside it, scales everywhere."""
    bt_bars(k, [(-.27, -.085, .05), (-.27, .085, .05)], [(.27, -.085, .05), (.27, .085, .05)], .165, .032, "#b99463", kind="wood"); bt_bars(k, [(-.19, -.16, .017), (.19, -.16, .017)], [(-.19, .16, .017), (.19, .16, .017)], .04, .034, "#8a6238"); add(k, "bt_tai", (-.02, .05, .1), .15, .9, 1, 0., 1.5)
    for i, (x, y, a) in enumerate(((.02, -.085, .1), (.1, -.115, .3))): u = np.linspace(0, 1, 9); w = .042 * np.sin(np.clip(u * 1.05 + .06, 0, 1) * math.pi) ** .6; q = np.linspace(-1, 1, 7); P = np.stack([(u[:, None] - .5) * .22 + 0 * q, w[:, None] * q, .017 * (1 - q ** 4) * np.sin(np.clip(u, .04, .96) * math.pi)[:, None] ** .5 + .068], -1); C = np.array(C_("#f3b9a6")) * (1 - .35 * (np.sin(u * 46)[:, None, None] > .72)) + .1 * (np.abs(q)[None, :, None] > .8); c, s = math.cos(a), math.sin(a); P = np.stack([P[..., 0] * c - P[..., 1] * s + x, P[..., 0] * s + P[..., 1] * c + y, P[..., 2] + .01 * i], -1); k.sheet(P, C.reshape(-1, 3), 0., True, "glaze")
    bt_knife(k, (.16, -.02, .072), -.5); n = 70; k.stamp(*BT_DOT, np.column_stack([strew(r, n, .24, .14), np.full(n, .0675)]), (.007, .006, .0015), "#eac9bd", r.uniform(0, 6, n), kind="glaze"); k.turned([(0, .03), (.03, .03), (.062, .062), (.058, .062), (.028, .038), (0, .038)], (-.2, -.08, .04), "#3c5a78", 14, kind="glaze")

# ---------------------------------------------------------------- nets
def bt_mesh(k, F, nu, nv, r=.0017, tint="#6d7c66", hole=None, knots=True, slack=.12):
    """Knotted net over any surface F(u, v), both from 0 to 1. hole(u, v) leaves out what is torn."""
    i, j = np.meshgrid(np.arange(nu), np.arange(nv), indexing="ij"); a = np.stack([i.ravel(), j.ravel()], 1); A, B = [], []
    for d in (1, -1): s = a[((a.sum(1) % 2) == 0)]; e = s + (1, d); ok = (e[:, 1] >= 0) & (e[:, 1] < nv) & (e[:, 0] < nu); A.append(s[ok]); B.append(e[ok]); s = a[((a.sum(1) % 2) == 1)]; e = s + (1, d); ok = (e[:, 1] >= 0) & (e[:, 1] < nv) & (e[:, 0] < nu); A.append(s[ok]); B.append(e[ok])
    A, B = np.concatenate(A) / (nu - 1., nv - 1.), np.concatenate(B) / (nu - 1., nv - 1.); ok = ~hole(*((A + B) / 2).T) if hole else np.ones(len(A), bool); A, B = A[ok], B[ok]; keep = np.arange(len(A)); P, Q = F(A[:, 0], A[:, 1]), F(B[:, 0], B[:, 1]); k.pole(P, Q, r, tint, None, 3, kind="cord", own=k.r.uniform(.3, .8, len(P))) if not slack else [(k.pole(P, M, r, tint, None, 3, kind="cord", own=o_), k.pole(M, Q, r, tint, None, 3, kind="cord", own=o_)) for M, o_ in (((P + Q) / 2 + k.r.normal(0, slack, P.shape) * np.linalg.norm(P - Q, axis=1)[:, None], k.r.uniform(.3, .8, len(P))),)]
    if knots: k.stamp(*BT_CHIP, P[::2], r * 5., tint, k.r.uniform(0, 3, len(P[::2])), .6, .4, "cord", False)
def bt_float(k, C, yaw, tint="#a4562c", s=1.):
    """Net floats of light wood, burnt brown and threaded on the head rope."""
    C = np.asarray(C, float).reshape(-1, 3); p = np.array([(.0, -.055), (.012, -.055), (.024, -.03), (.027, 0), (.024, .03), (.012, .055), (.0, .055)]); a = np.linspace(0, math.tau, 9); V = np.stack([np.repeat(p[:, 1:], 9, 1), np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a))], -1).reshape(-1, 3) * s; k.stamp(V, grid(7, 9), C, 1., np.array(C_(tint)) * k.r.uniform(.6, 1.3, (len(C), 1)), yaw, k.r.normal(0, .3, len(C)), kind="wood")
def bt_heap(k, W, D, H, layers=5, cell=.027, tints=("#3f5a50", "#557064", "#4a6a62", "#6d8272"), seed=0, floats=9):
    """Net thrown down in a mound: several layers, each bunched into its own folds, with the float line over the top."""
    r = np.random.default_rng(seed); mound = lambda x, y: H * np.exp(-(x / W * 1.7) ** 2 - (y / D * 1.6) ** 2) * (1 + .5 * np.asarray(fbm2(x * 5 + seed, y * 5, 3, seed)))
    q = np.linspace(-1, 1, 25); X, Y = np.meshgrid(q * W * .52, q * D * .52, indexing="ij"); k.sheet(np.stack([X, Y, np.maximum(mound(X, Y) - .014, .003)], -1)[:, ::-1], "#26332d", 0., True, "cord")
    for i in range(layers):
        a = i * .7 + r.uniform(-.2, .2); c, s_ = math.cos(a), math.sin(a); g = 1.06 - .08 * i
        def F(u, v):
            x, y = (u - .5) * W * g, (v - .5) * D * g; n1, n2 = np.asarray(fbm2(x * 3.6 + i * 9, y * 3.6, 3, seed + i)), np.asarray(fbm2(x * 3.6, y * 3.6 + i * 7, 3, seed + i + 40)); x, y = x + n1 * .13, y + n2 * .13; w = np.asarray(fbm2(x * 7, y * 7 + i, 2, seed + i + 80)); return np.stack([x, y, np.maximum(mound(x, y) + .012 * i + .05 * np.abs(w), .006)], -1)
        bt_mesh(k, F, int(W * g / cell), int(D * g / cell), .0013, tints[i % len(tints)], knots=i == layers - 1)
    u = np.linspace(0, 1, 120); x, y = W * .46 * np.sin(u * 7.3 + 1) * (1 - .35 * u), D * .46 * np.cos(u * 5.1 + .4) * (1 - .2 * u); P = np.stack([x, y, np.maximum(mound(x, y), 0) + .05 + .008 * np.sin(u * 40)], -1); bt_rope(k, P, .006, ROPE, 1.5); j = np.linspace(4, 114, floats).astype(int); d = P[j + 1] - P[j - 1]; bt_float(k, P[j] + (0, 0, .014), np.arctan2(d[:, 1], d[:, 0]))
@prop
def bt_netpile(k, r): bt_heap(k, .95, .75, .3, seed=int(r.integers(99)))
def bt_needle(k, at, yaw, s=1.):
    """A netting needle of split bamboo, wound with twine."""
    f = Works(1); u = np.linspace(0, 1, 9); w = np.interp(u, (0, .12, .7, 1), (.011, .012, .012, .001)); f.sheet(np.stack([np.stack([u * .2, -w, .003 + 0 * u], -1), np.stack([u * .2, 0 * w, .0065 + 0 * u], -1), np.stack([u * .2, w, .003 + 0 * u], -1)], 1), "#d3b26a", 0., True, "bamboo"); a = np.linspace(0, 9 * math.tau, 140); f.path(np.stack([.02 + .12 * (a / a[-1]), .0145 * np.cos(a), .005 + .0055 * np.sin(a)], -1), .0017, "#d8c9a0", 3, kind="cord"); k.put(f, at, yaw, s)
@prop
def bt_twine(k, r):
    """A ball of twine."""
    for i in range(9): a = np.linspace(0, math.tau, 26); b = r.normal(size=3); b /= np.linalg.norm(b); e = np.cross(b, (0, 0, 1.) if abs(b[2]) < .8 else (1., 0, 0)); e /= np.linalg.norm(e); [bt_rope(k, (e * np.cos(a)[:, None] + np.cross(b, e) * np.sin(a)[:, None]) * (.045 + .002 * i * .5) + b * j * .011 + (0, 0, .05), .0035, "#cdbd92", 2.) for j in (-1.4, -.5, .5, 1.4)]
    k.blob((0, 0, .05), .088, "#a99a72", kind="cord")
@prop
def bt_glassfloats(k, r):
    """Three blown-glass floats in their rope nets."""
    for (x, y, R, c) in ((0, 0, .12, "#2f8f86"), (.21, .06, .09, "#4fa08a"), (.08, -.2, .075, "#2c7f9c")):
        o = np.array((x, y, R)); k.stamp(*ball_(13, 20), o, 2 * R, c, kind="glass"); k.blob(o + (0, 0, R * .96), (.05, .05, .02), c, kind="glass"); G = lambda u, v: o + (R + .003) * np.stack([np.cos(u * math.tau) * np.cos((v - .5) * 2.7), np.sin(u * math.tau) * np.cos((v - .5) * 2.7), np.sin((v - .5) * 2.7)], -1)
        for d in (1, -1): [bt_rope(k, G(s + d * np.linspace(0, .5, 26), np.linspace(0, 1, 26)), .0036, "#c9b27c", 2.) for s in np.arange(7) / 7]
        bt_knot(k, o + (0, 0, R + .012), .028, .005, ROPE, x * 9, .1)

# ---------------------------------------------------------------- warmth, light, clothes, luck
def bt_write(k, text, at, size, *a, gap=1.12, **kw): write(k, text, at, size * 2.98, *a, gap=gap / 2.98, **kw)
def bt_paper(k, at, prof, tint="#ff7a2c", core="#ffd890", glow=3., m=28, hot=.42, sy=1.):
    """Lit paper over hoops: prof is (radius, height) from the bottom; brightest round the flame, darker along every hoop."""
    p = np.asarray(prof, float); v = (p[:, 1] - p[0, 1]) / (np.ptp(p[:, 1]) + 1e-9); f = np.exp(-((v - hot) / .34) ** 2)[:, None]; T = np.array(C_(tint)) * (.34 + .5 * f) + np.array(C_(core)) * f ** 2.2 * .3; T = T * np.where(np.arange(len(p)) % 2, 1., .55)[:, None]; a = np.linspace(0, math.tau, m + 1); P = np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)) * sy, np.repeat(p[:, 1:], m + 1, 1)], -1) + np.asarray(at, float); k.sheet(P, np.repeat(T[:, None], m + 1, 1).reshape(-1, 3), glow, True, "paper", np.full(P.shape[:2], .62))
def bt_lamp(mark="", tint="#ff7a2c", core="#ffd890", R=.17, h=.44, ribs=11, ink="#1a0f0c", band="#15100e", glow=3., shape=3.):
    """A paper lantern that folds flat between two black rims, with its mark, hook and tassel; it hangs from z = 0."""
    def make(k, r):
        q = np.linspace(-1, 1, ribs * 2 + 1); rr = R * (1 - .4 * np.abs(q) ** shape) * np.where(np.arange(len(q)) % 2, 1.035, .985); z0 = -.12 - h; bt_paper(k, (0, 0, 0), np.stack([rr, z0 + (q + 1) / 2 * h], 1), tint, core, glow); top, w = -.12, R * .62
        for z, s in ((top, 1), (z0, -1)): k.turned([(w * .72, z - s * .004), (w, z - s * .004), (w * 1.03, z + s * .012), (w * 1.0, z + s * .026), (w * .72, z + s * .026), (w * .7, z - s * .004)][::s], (0, 0, 0), band, 20, kind="lacquer")
        k.path([(w * .85 * math.cos(a), 0, top + .02 + .075 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], .0038, IRON, 5, kind="metal"); ring(k, (0, 0, -.018), .018, .0035, IRON, 10, "metal", tilt=1.57); k.blob((0, 0, z0 - .035), (.026, .026, .03), "#a3221a", kind="cloth"); a = np.arange(11) / 11 * math.tau; k.pole(np.stack([.008 * np.cos(a), .008 * np.sin(a), 0 * a + z0 - .045], -1), np.stack([.016 * np.cos(a) + r.normal(0, .003, 11), .016 * np.sin(a), z0 - .19 + r.uniform(-.015, .015, 11)], -1), .0028, "#a3221a", m=3, kind="cord")
        for y in ((0, math.pi) if mark else ()): n = len(mark); s = min(R * 1.25, h * .8 / n / 1.1); bt_write(k, mark, (0, 0, (top + z0) / 2 + (n - 1) * s * .56), s, ink, y, "glaze", R * 1.045)
    return make
KIT.update(bt_lamp_catch=bt_lamp("漁", "#ff8a34"), bt_lamp_boat=bt_lamp("舟", "#ffb35a"), bt_lamp_red=bt_lamp("", "#ff4a1e", "#ffb060", .15, .36, 9), bt_lamp_white=bt_lamp("", "#ffc878", "#fff0c8", .15, .36, 9), bt_lamp_name=bt_lamp("松風", "#ffb866", "#ffeebb", .16, .52, 13), bt_lamp_off=bt_lamp("漁", "#e9d6ae", glow=0.))
@prop
def bt_kettle(k, r):
    """A cast-iron kettle covered in small studs, its handle wrapped in cane."""
    p = [(0, 0), (.055, 0), (.085, .02), (.098, .055), (.092, .09), (.068, .118), (.046, .126)]; k.turned(p, (0, 0, 0), "#4b443f", 24, kind="metal"); k.turned([(.05, .124), (.05, .131), (.03, .137), (.0, .139)], (0, 0, 0), "#5a524b", 20, kind="metal"); k.blob((0, 0, .148), (.022, .022, .02), "#6b4a2c", kind="wood"); k.path([(.09, 0, .06), (.125, 0, .078), (.145, 0, .112), (.156, 0, .12)], .015, "#4b443f", 9, r1=.008, kind="metal")
    for j, (R, z) in enumerate(((.0985, .05), (.0965, .066), (.0935, .082), (.0865, .098))): a = (np.arange(30) + .5 * (j % 2)) / 30 * math.tau; k.stamp(*BT_DOT, np.stack([R * np.cos(a), R * np.sin(a), 0 * a + z], -1), .0085, "#5a524b", kind="metal")
    a = np.linspace(.12, math.pi - .12, 15); H = np.stack([.078 * np.cos(a), 0 * a, .115 + .115 * np.sin(a)], -1); k.path(H, .0045, IRON, 6, kind="metal"); bt_lash(k, H[7], (1, 0, 0), .0045, 13, .0032, "#8d6a3a")
@prop
def bt_stove(k, r):
    """A little clay stove, coals bright in its mouth and in the vent below."""
    k.turned([(0, .02), (.115, .02), (.12, .05), (.115, .13), (.15, .2), (.155, .25), (.128, .25), (.12, .205), (.095, .15), (0, .15)], (0, 0, 0), np.repeat(np.array([C_(c) for c in ("#8f7c62", "#96836a", "#a08c70", "#9a876c", "#8d7a60", "#6b5a48", "#3d332a", "#241d18", "#171210", "#171210")]), 27, 0), 26, kind="plaster"); [k.turned([(R, z), (R + .004, z), (R + .004, z + .016), (R, z + .016)], (0, 0, 0), IRON, 26, kind="metal") for R, z in ((.119, .06), (.15, .2))]; q = strew(r, 26, .095); k.stamp(*BT_CHIP, np.column_stack([q, .165 + r.uniform(0, .035, 26)]), (.042, .03, .03), "#1a1412", r.uniform(0, 6, 26), r.uniform(-.5, .5, 26), r.uniform(-.5, .5, 26), "ember", False, 5.); k.box((0, -.116, .085), (.075, .02, .045), "#ff5a14", glow=3., kind="ember"); k.box([(-.043, -.12, .085), (.043, -.12, .085), (0, -.12, .112), (0, -.12, .058)], [(.012, .016, .066), (.012, .016, .066), (.098, .016, .012), (.098, .016, .012)], "#7d6c55", kind="plaster"); k.blob([(.13 * math.cos(a), .13 * math.sin(a), .262) for a in (.5, 2.6, 4.7)], (.04, .04, .035), "#5e4f40", kind="plaster")
@prop
def bt_mino(k, r):
    """A straw raincoat on its peg, a broad hat over it; it hangs against -x, its peg at z = 0."""
    k.pole((-.03, 0, 0), (.09, 0, .02), .013, OLD, .011, 7)
    for i, (z, w, L, n, d) in enumerate(((-.74, .3, .46, 190, .075), (-.52, .27, .44, 190, .1), (-.3, .23, .42, 180, .12), (-.12, .15, .4, 170, .13))):
        a = r.uniform(-1.75, 1.75, n); q = np.linspace(0, 1, 5); R0 = np.array((d * .7, w)); R1 = np.array((d * 1.25, w * 1.28)); l = L * r.uniform(.8, 1.12, n); X = np.cos(a)[:, None] * (R0[0] + (R1[0] - R0[0]) * q) + .012 * r.normal(size=(n, 1)) * q; Y = np.sin(a)[:, None] * (R0[1] + (R1[1] - R0[1]) * q ** .8) + .02 * r.normal(size=(n, 1)) * q; Z = z - l[:, None] * q; C = np.stack([X, Y, Z], -1); s = .007 * (1 - q * .55); t_ = np.stack([-np.sin(a), np.cos(a), 0 * a], -1)[:, None]; V = np.stack([C - t_ * s[:, None], C + t_ * s[:, None]], 2).reshape(n, 10, 3); k._add(V, grid(5, 2), np.array(C_("#b0925a")) * r.uniform(.45, 1.35, (n, 1)), 0., True, np.broadcast_to(np.stack([np.repeat(q, 2) * L, np.tile((-.007, .007), 5), np.zeros(10)], -1), V.shape), (99., 9., 9.), "straw")
        b = np.linspace(-1.7, 1.7, 16); bt_rope(k, np.stack([np.cos(b) * d * .74, np.sin(b) * w * 1.02, 0 * b + z - .015], -1), .007, "#8f7440", 1.7)
    b = np.linspace(-1.6, 1.6, 9); v = np.linspace(0, 1, 7)[:, None]; k.sheet(np.stack([np.cos(b) * (.05 + .06 * v), np.sin(b) * (.1 + .24 * v), -.08 - 1.05 * v + 0 * b], -1), "#4d3c20", 0., True, "straw"); add(k, "bt_kasa", (.1, .02, -.05), 0., 1., 0, 1.22)
@prop
def bt_kasa(k, r):
    """A wide hat sewn from sedge, crown at z = 0."""
    m = 60; a = np.linspace(0, math.tau, m + 1); q = np.linspace(.03, 1, 16); P = np.stack([np.outer(q, np.cos(a)) * .27, np.outer(q, np.sin(a)) * .27, -.17 * q[:, None] ** .92 + .004 * (np.arange(m + 1) % 2) * q[:, None] - .003 * (np.arange(16) % 2)[:, None]], -1); T = np.array(C_("#c8a860")) * (1 - .25 * (np.arange(16) % 3 == 0))[:, None, None] * (.8 + .4 * r.random((1, m + 1, 1))); T[:, -1] = T[:, 0]; k.sheet(P, np.broadcast_to(T, P.shape).reshape(-1, 3), 0., True, "straw"); k.sheet(P[:, ::-1] - (0, 0, .006), "#7a6134", 0., True, "straw"); bt_hoop(k, (0, 0, -.172), .266, .004, "#8f7440", 2, m=90, turns=24); k.turned([(0, .012), (.02, .008), (.03, -.01)], (0, 0, 0), "#8f7440", 10, kind="straw"); [bt_rope(k, bend_(np.array([(e * .16, 0, -.13), (e * .12, .03, -.26), (e * .03, .02, -.38 - .03 * e)]), 12), .003, "#7a2018", 2., .03) for e in (1, -1)]
@prop
def bt_charm(k, r):
    """What keeps a boat safe: a plaited straw rope tied round the stem, white paper streamers, a wooden tag and a small bell. The stem passes through the origin."""
    a = np.linspace(-.3, math.tau - .3, 60); b = 1 + .6 * np.sin((a + .3) / 2) ** 2; R = np.stack([.2 * np.cos(a), .098 * np.sin(a), 0 * a], -1)
    for s in range(3): bt_rope(k, R + np.stack([np.cos(a), np.sin(a), 0 * a], -1) * (.011 * np.cos(a * 11 + s * 2.09))[:, None] + UP * (.013 * np.sin(a * 11 + s * 2.09))[:, None], .0125, "#b49858", 1.4)
    for e in (1, -1):
        for x in (-.1, .02, .13):
            w, h = .042, .058; y = e * (.098 * math.sqrt(max(0, 1 - (x / .2) ** 2)) + .022); [k.sheet(np.array([[(x + w * .55 * (j % 2) - .012 * (z > 0), y + .003 * j + .004 * z * e, -.02 - h * (j * .82 + z)), (x + w * .55 * (j % 2) + w - .012 * (z > 0), y + .003 * j + .006 * z * e, -.026 - h * (j * .82 + z))] for z in (0, 1)], float), "#e9e4d6", 0., False, "cloth") for j in range(4)]; o = np.array((x - .035, y, -.01)); m = 9; k.pole(o + r.normal(0, .004, (m, 3)), o + np.stack([r.normal(0, .02, m), e * r.uniform(0, .02, m), r.uniform(-.2, -.12, m)], -1), .0028, "#cdb16c", .001, 3, kind="straw")
        k.box((-.04, e * .125, -.14), (.055, .008, .16), "#d7b98a", kind="wood"); bt_write(k, "海上安全", (-.04, e * .131, -.087), .03, "#1a1210", 0. if e < 0 else math.pi, "lacquer")
    k.turned([(0, .03), (.012, .028), (.024, .012), (.026, -.008), (.018, -.024), (.006, -.03), (0, -.03)], (.23, 0, -.04), "#d6a83c", 14, kind="metal"); bt_knot(k, (.21, 0, 0), .035, .006, "#a3221a", 0., .16)
@prop
def bt_cushion(k, r):
    """A flat cotton cushion in blue and white check, dented where somebody sits, tufted, with corner tassels."""
    n = 73; u = np.linspace(-1, 1, n); X, Y = np.meshgrid(u, u, indexing="ij"); e = (1 - np.abs(X) ** 5) * (1 - np.abs(Y) ** 5); h = .05 * e ** .45 - .022 * np.exp(-((X - .1) ** 2 + (Y + .05) ** 2) * 5) - .014 * np.exp(-(X ** 2 + Y ** 2) * 120); s = .23 * (1 - .035 * (1 - np.maximum(np.abs(X), np.abs(Y)))); i, j = np.meshgrid(np.arange(n), np.arange(n), indexing="ij"); w = ((i % 12 < 6).astype(int) + (j % 12 < 6)); C = np.array([C_("#b9bdb4"), C_("#47678f"), C_("#1c3557")])[w]; C = np.where(((i % 12 == 9) & (j % 12 == 9))[..., None], np.array(C_("#7a2a22")), C); C = np.where((np.abs(X) > .93)[..., None] | (np.abs(Y) > .93)[..., None], np.array(C_("#14264a")), C); k.sheet(np.stack([X * s, Y * s, .03 + h], -1)[:, ::-1], C[:, ::-1].reshape(-1, 3), 0., True, "cloth"); k.sheet(np.stack([X * s, Y * s, .03 - .028 * e ** .5], -1), "#14264a", 0., True, "cloth"); [k.pole(np.tile((x * .228, y * .228, .03), (6, 1)), np.array((x * .25, y * .25, .012)) + r.normal(0, .008, (6, 3)), .0025, "#d9d2bd", m=3, kind="cord") for x in (-1, 1) for y in (-1, 1)]; k.pole(np.tile((0, 0, .062), (5, 1)), np.array((0, 0, .078)) + r.normal(0, .009, (5, 3)), .002, "#d9d2bd", m=3, kind="cord")
@prop
def bt_sandals(k, r):
    """A pair of straw sandals, stepped out of."""
    for y, a, x in ((-.06, .1, 0), (.07, -.22, .05)):
        f = Works(4); v = np.linspace(0, 1, 27); w = np.interp(v, (0, .1, .35, .7, .9, 1), (.022, .038, .034, .046, .04, .018)); [f.path(np.stack([np.full(9, -.12 + .24 * p), np.linspace(-q, q, 9), .007 + .0022 * np.sin(np.linspace(0, 9, 9) + i * math.pi)], -1), .0058, np.array(C_("#c2a25e")) * r.uniform(.8, 1.15), 5, kind="straw") for i, (p, q) in enumerate(zip(v, w))]; [bt_rope(f, bend_(np.array([(.075, 0, .015), (.04, e * .012, .04), (-.02, e * .034, .035), (-.045, e * .04, .012)]), 12), .006, "#7a2018", 1.8) for e in (1, -1)]; k.put(f, (x, y, 0), a)
@prop
def bt_bailer(k, r):
    """A wooden scoop for bilge water."""
    bt_plank(k, [(-.13, -.08, .01), (.15, -.09, .01)], [(-.13, .08, .01), (.15, .09, .01)], UP, .014, "#94683c"); [bt_plank(k, [(-.13, e * .082, 0), (.15, e * .092, 0)], [(-.13, e * .09, .1), (.09, e * .1, .1)], (0, e, 0), .013, "#a5774a") for e in (1, -1)]; bt_plank(k, [(-.13, -.09, 0), (-.13, .09, 0)], [(-.14, -.09, .1), (-.14, .09, .1)], (-1, 0, 0), .014, "#94683c"); bt_bar(k, [(-.02, 0, .085), (-.3, 0, .13)], .026, .024, "#7d5630")
@prop
def bt_anchor(k, r):
    """A four-armed iron anchor lying on its side, ring to +x."""
    k.path([(-.34, 0, .1), (.36, 0, .14)], .02, IRON, 8, r1=.016, kind="metal"); ring(k, (.41, 0, .145), .05, .011, IRON, 14, "metal"); bt_lash(k, (.3, 0, .137), (1, 0, .06), .017, 7, .008)
    for a in (.35, 1.92, 3.49, 5.06): c, s = math.cos(a), math.sin(a); Q = bend_(np.array([(-.33, 0, 0), (-.34, .1, 0), (-.27, .2, 0), (-.13, .25, 0)]), 11); k.path(np.stack([Q[:, 0], Q[:, 1] * c, .1 + Q[:, 1] * s * .8 + .03], -1), .019, IRON, 7, r1=.011, kind="metal"); q = np.array([(-.17, .235, 0), (-.1, .265, 0)]); bt_bar(k, np.stack([q[:, 0], q[:, 1] * c, .13 + q[:, 1] * s * .8], -1), .05, .012, IRON, (0, c, s), kind="metal")
@prop
def bt_firewood(k, r):
    """Split pine tied in a bundle for the fire basket."""
    q = strew(r, 15, .11, .085); q = q[np.argsort(q[:, 1])]; q[:, 1] = q[:, 1] - q[:, 1].min() + .03
    for i, (y, z) in enumerate(q): a = r.uniform(0, 6.3); s = r.uniform(.034, .046); b = a + np.array([0, 1.7, 3.1, 4.6]); Q = np.stack([np.cos(b), np.sin(b)], -1) * s; x = np.array([-.24, .24]) + r.normal(0, .015, 2); bt_run(k, np.stack([np.concatenate([np.full((4, 1), v), Q + (y, z)], 1) for v in x]), Q, "#c08a50", "wood", None, 0., ["#4a3220", "#c9935a", "#c9935a", "#b9824a"])
    a = np.linspace(0, math.tau, 30); [bt_rope(k, np.stack([0 * a + x, .135 * np.cos(a), .105 + .108 * np.sin(a)], -1), .007, ROPE, 1.6) for x in (-.13, .12)]; bt_knot(k, (.12, 0, .22), .03, .006)
@prop
def bt_waterjar(k, r):
    """A small cask of drinking water with a ladle across it."""
    p = [(.15, 0), (.17, .1), (.176, .2), (.17, .31), (.152, .4)]; bt_staves(k, (0, 0, 0), p, 18, "#a5713e"); [bt_hoop(k, (0, 0, z), R, .005) for z, R in ((.05, .16), (.1, .17), (.3, .171), (.35, .163))]; k.turned([(0, .385), (.14, .385)], (0, 0, 0), "#b98a58", 18, kind="planks"); bt_bars(k, [(-.12, 0, .4)], [(.12, 0, .4)], .035, .025, OLD); bt_staves(k, (-.08, .05, .4), [(.04, 0), (.044, .07)], 10, "#c79a62", .006); bt_bamboo(k, [(-.05, .05, .45), (.27, .09, .49)], .008, .007)
def bt_oar(k, blade=3.7, loom=2.5, tint="#8f6a42"):
    """A sculling oar on its pin at the origin: the blade runs down to -x, the loom up to +x, joined at a slight angle, wedged and bound."""
    B = np.array([(-blade, 0, -.12), (-blade * .6, 0, -.03), (-.9, 0, 0), (.35, 0, .0)]); B = bend_(B, 14); w = np.interp(B[:, 0], (-blade, -blade * .9, -blade * .35, -.7, .4), (.15, .175, .14, .085, .08)); h = np.interp(B[:, 0], (-blade, -1.2, .4), (.022, .05, .07)); Q = np.stack([np.stack([-w / 2, 0 * w], -1), np.stack([0 * w, -h / 2], -1), np.stack([w / 2, 0 * w], -1), np.stack([0 * w, h / 2], -1)], 1); Q = np.stack([Q[:, 0] * .98 + (0, -.004), Q[:, 0] * .3 + Q[:, 1], Q[:, 2] * .3 + Q[:, 1], Q[:, 2] * .98 + (0, -.004), Q[:, 2] * .98 + (0, .004), Q[:, 2] * .3 + Q[:, 3], Q[:, 0] * .3 + Q[:, 3], Q[:, 0] * .98 + (0, .004)], 1); bt_run(k, B[:, None] + np.stack([0 * Q[..., 0], Q[..., 0], Q[..., 1]], -1), Q, tint)
    A = np.array([(-.35, 0, .075), (.4, 0, .08), (loom * .6, 0, .22), (loom, 0, .3)]); A = bend_(A, 10); bt_bar(k, A, np.interp(A[:, 0], (-.35, .5, loom), (.085, .075, .045)), np.interp(A[:, 0], (-.35, .5, loom), (.06, .07, .045)), "#a57c4f", c=.014); [bt_lash(k, (x, 0, .04), (1, 0, .05), .055, 9, .0065, "#b89c62", None, 1.25) for x in (-.24, .02, .27)]; bt_bar(k, [(-.12, 0, .118), (.14, 0, .125)], .03, .018, BT_PALE); bt_bar(k, [(loom - .05, -.14, .3), (loom - .05, .1, .3)], .028, .028, "#7d5630", c=.01); bt_lash(k, (loom - .42, 0, .245), (1, 0, .12), .022, 11, .006, "#7a5a34"); k.box((-.02, 0, -.055), (.13, .07, .045), "#c79a62", kind="wood"); bt_studs(k, [(-.02, -.042, -.01), (-.02, .042, -.01)], [(0, -1, 0), (0, 1, 0)], (1, 0, 0), (.12, .03, .003))
@prop
def bt_ladle(k, r): bt_staves(k, (0, 0, 0), [(.045, 0), (.05, .08)], 10, "#c79a62", .006); bt_bamboo(k, [(.03, 0, .06), (.42, 0, .16)], .009, .007)
@prop
def bt_tray(k, r):
    """Fish laid out in a shallow box, heads one way."""
    bt_bars(k, [(-.4, -.24 + .1 * i, .02) for i in range(6)], [(.4, -.24 + .1 * i, .02) for i in range(6)], .095, .014, "#b98a58"); bt_bars(k, [(-.42, -.3, .06), (-.42, .3, .06)], [(.42, -.3, .06), (.42, .3, .06)], .018, .1, "#a5713e"); bt_bars(k, [(-.41, -.3, .06), (.41, -.3, .06)], [(-.41, .3, .06), (.41, .3, .06)], .018, .1, "#a5713e"); bt_leaves(k, (0, 0, .032), 40, .37, .26, r); kinds = ("bt_saba", "bt_tai", "bt_iwashi"); s = int(r.integers(3)); n = (11, 5, 17)[s]
    for i in range(n): add(k, kinds[s], (-.34 + .68 * (i + .5) / n, r.normal(0, .012) + (0 if s < 2 else .11 * (1 if i % 2 else -1)), .065 + .006 * (i % 2)), math.pi / 2 + r.normal(0, .06), (.98, .9, .95)[s], i % 3, r.normal(0, .03), 1.3 + r.normal(0, .06))

# ---------------------------------------------------------------- mats, shelter, bedding
def bt_reeds(k, S_, x0, x1, s0, s1, tint="#a08a56", gap=.012, rows=14, ragged=.03, cords=(.12, .5, .88), seed=0, strays=90):
    """A mat of reeds laid side by side and tied with cords. S_(x, s, lift) is the surface it lies on; the reeds run along s, their ends uneven."""
    r = np.random.default_rng(seed); n = int(abs(x1 - x0) / gap); m = n * 2 + 1; x = np.linspace(x0, x1, m); e0, e1 = (np.repeat(r.normal(0, ragged, n + 1), 2)[:m] for _ in range(2)); q = np.linspace(0, 1, rows)[:, None]; s = (s0 + e0) * (1 - q) + (s1 + e1) * q; bump = np.where(np.arange(m) % 2, .0055, 0.) + np.repeat(r.normal(0, .0016, n + 1), 2)[:m]; X = np.broadcast_to(x, s.shape) + .004 * np.asarray(fbm2(x[None] * 3, q * 3, 2, seed)); P = S_(X, s, bump + .012 * np.asarray(fbm2(X * 1.7, s * 2.2, 3, seed + 3)))
    T = np.array(C_(tint)) * (np.repeat(r.uniform(.6, 1.3, n + 1), 2)[:m] * np.where(np.arange(m) % 2, 1.1, .5))[None, :, None] * (.8 + .5 * np.asarray(fbm2(X * .9, s * 2., 3, seed + 7)))[..., None]; k.sheet(P, np.broadcast_to(T, P.shape).reshape(-1, 3), 0., True, "straw"); [bt_rope(k, S_(np.linspace(x0, x1, 60), np.full(60, s0 + (s1 - s0) * c), .009), .0042, "#6e5a34", 2.) for c in cords]
    j = r.integers(0, m, strays); a = r.random(strays) < .5; b = np.where(a, s0 + e0[j], s1 + e1[j]); A = S_(x[j], b, .006); B = S_(x[j] + r.normal(0, .05, strays), b + np.where(a, -1, 1) * r.uniform(.02, .09, strays) * np.sign(s1 - s0), r.uniform(.0, .05, strays)); k.pole(A, B, .0024, np.array(C_(tint)) * r.uniform(.6, 1.6, (strays, 1)), .001, 3, kind="straw")
def bt_rollmat(k, A, B, R=.09, tint="#a08a56", seed=0):
    """A mat rolled up and tied in three places."""
    r = np.random.default_rng(seed); A, B = np.asarray(A, float), np.asarray(B, float); d, e, u = (v[0] for v in bt_axes(np.stack([A, B]))); a = np.linspace(0, math.tau, 73); f = R * (1 + np.where(np.arange(73) % 2, .05, -.02)); f[-1] = f[0]; q = np.linspace(0, 1, 9); w = R * .06 * np.sin(q * 9)[:, None]; O = e * np.cos(a)[:, None] + u * np.sin(a)[:, None]; k.sheet(A + (B - A) * q[:, None, None] + O[None] * (f[None] + w)[..., None], np.broadcast_to(np.array(C_(tint)) * np.where(np.arange(73) % 2, 1.1, .5)[None, :, None], (9, 73, 3)).reshape(-1, 3), 0., True, "straw"); t = np.linspace(0, 5 * math.tau, 130); [k.path(c + (e * np.cos(t)[:, None] + u * np.sin(t)[:, None]) * (R * .97 * t / t[-1])[:, None] + d * s * r.uniform(0, .012, 130)[:, None], .0055, tint, 4, kind="straw") for c, s in ((A, -1), (B, 1))]; [bt_lash(k, A + (B - A) * f_, d, R * 1.03, 2, .006) for f_ in (.15, .5, .85)]; bt_knot(k, A + (B - A) * .5 + u * R * 1.1, .035, .006)
def bt_arch(sh, high, full=.84):
    """The curve of a shelter from rail to rail: S(x, s, lift), s running from -1 over the top to 1."""
    def S_(x, s, lift=0.): x, s, lift = np.broadcast_arrays(np.asarray(x, float), np.asarray(s, float), np.asarray(lift, float)); y, z = sh.rail(x); a = s * math.pi / 2; c, q = np.maximum(np.cos(a), 0), np.sin(a); Y = np.sign(q) * np.abs(q) ** full * (y - .02) * (1 + lift / 1.1); return np.stack([x, Y, z + .05 + c ** (full * .92) * high + lift * np.maximum(c, .25)], -1)
    return S_
def bt_shelter(k, sh, x0, x1, high=1., hoops=5, seed=0, tint="#9d8a5c", rolled=True):
    """A shelter of reed mats over bent bamboo, open at its front (+x) end. Returns the curve it follows."""
    r = np.random.default_rng(seed); S_ = bt_arch(sh, high); s = np.linspace(-1, 1, 23); X = np.linspace(x0 + .06, x1 - .06, hoops)
    for x in X: P = S_(np.full(23, x), s, 0.); z = P[0, 2] - .3; y = float(sh.half(x, z)) - .055; P[0], P[-1] = (x, -y, z), (x, y, z); bt_bamboo(k, P, .015, .013, BT_CANE, 8, .36)
    for c, over in ((0., .3), (-.42, .08), (.42, .08), (-.78, .05), (.78, .05)):
        P = S_(np.linspace(x0 - over * .5, x1 + over, 9), np.full(9, c), -.026); bt_bamboo(k, P, .016, .014, BT_CANE, 8); [bt_lash(k, S_(x, c, -.01), (0, 1, 0) if c == 0 else (0, .6, .6), .019, 4, .0045) for x in X]
    for i, (a, b, lift, col) in enumerate(((-1.02, -.4, .016, .92), (1.02, .4, .016, 1.), (-.56, .5, .034, 1.08))): bt_reeds(k, lambda x, s, l=0., lift=lift: S_(x, s, l + lift), x0 - .05 + .03 * i, x1 + .04 - .05 * i, a, b, tuple(np.array(C_(tint)) * col), seed=seed + i, rows=16 if i < 2 else 26, ragged=.022)
    for a, b, q in ((-.95, .95, .3), (-.95, .95, .72)): bt_rope(k, S_(np.full(50, x0 + (x1 - x0) * q) + .05 * np.sin(np.linspace(0, 5, 50)), np.linspace(a, b, 50), .052), .008, ROPE, 1.5)
    y = np.linspace(-.93, .93, 9); zt = np.array([float(S_(x0, v, 0.)[2]) for v in y]); f = float(S_(x0, 0., 0.)[2]) - high * .55; D = lambda x, q, l=0.: np.stack([x0 - .05 - l + .03 * np.sin(x * 5), np.interp(x, y, [float(S_(x0, v, 0.)[1]) for v in y]), np.interp(x, y, zt) * (1 - q) + np.minimum(f, np.interp(x, y, zt) - .02) * q - .02], -1)
    bt_reeds(k, lambda x, q, l=0.: D(np.asarray(x, float), np.asarray(q, float), np.asarray(l, float)), -.93, .93, 0., 1., tint, seed=seed + 9, rows=9, ragged=.01, cords=(.3, .75), strays=20, gap=.018); w = float(S_(x0, .72, 0.)[1]); bt_rollmat(k, (x0 - .06, -w, f - .03), (x0 - .06, w, f - .02), .07, tint, seed + 2)
    if rolled: P = S_(np.array([x1 - .28, x1 - .3]), np.array([-.62, .02]), .15); bt_rollmat(k, S_(x0 + .25, -.34, .13), S_(x1 - .2, -.3, .13), .075, tint, seed)
    return S_
def bt_pad(k, C, size, tint, yaw=0., stripe=None, puff=.35, kind="cloth", m=17):
    """Something soft and square: folded bedding, a bundle, a bolster."""
    u = np.linspace(-1, 1, m); X, Y = np.meshgrid(u, u, indexing="ij"); e = np.maximum((1 - np.abs(X) ** 6) * (1 - np.abs(Y) ** 6), 0) ** puff; sx, sy, sz = np.asarray(size, float) / 2; w = np.asarray(fbm2(X * 1.6 + sx * 50, Y * 1.6, 3, 4)); f = 1 - .05 * (1 - e); C_t = np.array(C_(tint)); T = np.broadcast_to(C_t, X.shape + (3,)) if stripe is None else np.where((np.arange(m) % 4 == 1)[None, :, None], np.array(C_(stripe)), C_t) * np.ones((m, 1, 1)); c, s = math.cos(yaw), math.sin(yaw)
    for g in (1, -1): P = np.stack([X * sx * f, Y * sy * f, g * sz * e * (1 + .18 * w)], -1); P = np.stack([P[..., 0] * c - P[..., 1] * s, P[..., 0] * s + P[..., 1] * c, P[..., 2]], -1) + np.asarray(C, float); k.sheet(P[:, ::-g], T[:, ::-g].reshape(-1, 3), 0., True, kind)
@prop
def bt_bedding(k, r):
    """A mattress rolled back, a folded quilt with a pattern of bars, a buckwheat pillow."""
    [bt_pad(k, (0, .01 * i, .05 + .075 * i), (.78 - .04 * i, .62, .1), c, r.normal(0, .03), s) for i, (c, s) in enumerate((("#d2c6a8", None), ("#22406b", "#c7c9bd"), ("#2b4d7a", None), ("#8c2b23", "#d9c9a0")))]; bt_pad(k, (.12, 0, .36), (.2, .44, .13), "#e3d9c0", .1, "#5a7391")
@prop
def bt_tackle(k, r):
    """A tackle box with its lid up: wooden winders full of coloured line, sinkers, a row of hooks in cork."""
    bt_bars(k, [(-.2, -.13, .06), (-.2, .13, .06)], [(.2, -.13, .06), (.2, .13, .06)], .014, .12, "#6b4327"); bt_bars(k, [(-.19, -.13, .06), (.19, -.13, .06), (.02, -.13, .05)], [(-.19, .13, .06), (.19, .13, .06), (.02, .13, .05)], .012, .11, "#6b4327"); k.box((0, 0, .012), (.4, .26, .014), "#7a5030", kind="wood"); bt_plank(k, [(-.2, .135, .125), (.2, .135, .125)], [(-.2, .2, .36), (.2, .2, .36)], (0, -1, .2), .013, "#7a5030"); bt_studs(k, [(-.12, .136, .12), (.12, .136, .12)], (0, -1, 0), (1, 0, 0), (.05, .03, .004), BT_BRASS, "metal")
    for i, c in enumerate(("#c8402a", "#e6dfca", "#2f5d86", "#c9a03a")): x = -.15 + .042 * i; k.box((x, 0, .07), (.012, .2, .045), "#c79a62", kind="wood"); k.box([(x, y, .07) for y in (-.09, .09)], (.014, .018, .075), "#c79a62", kind="wood"); a = np.linspace(0, 14 * math.tau, 170); k.path(np.stack([x + .013 * np.cos(a), -.06 + .12 * a / a[-1], .07 + .03 * np.sin(a)], -1), .0028, c, 3, kind="cord")
    k.stamp(*BT_DOT, np.column_stack([r.uniform(.05, .17, 16), r.uniform(-.11, .0, 16), r.uniform(.028, .045, 16)]), (.026, .018, .018), "#5e636b", r.uniform(0, 3, 16), kind="metal"); k.box((.105, .065, .035), (.13, .09, .03), "#b98d5c", kind="wood"); [k.path([(x, .04, .05), (x, .075, .052), (x + .012, .085, .055), (x + .018, .075, .06)], .0016, "#9aa0a4", 4, kind="metal") for x in np.linspace(.055, .15, 7)]
def bt_lures(k, at, d, n=6, seed=0):
    """Squid jigs hung in a row along a cord: shrimp-shaped, bright, with feathers and a crown of hooks."""
    r = np.random.default_rng(seed); at, d = np.asarray(at, float), np.asarray(d, float); bt_rope(k, sag(at - d * .04, at + d * 1.04, .02), .004, ROPE, 1.8); p = np.array([(.0, .06), (.008, .05), (.013, .025), (.012, 0), (.007, -.035), (.004, -.05), (.0, -.05)])
    for i in range(n): c = at + d * (i + .5) / n - UP * .1; t = ("#d8432a", "#e58f2a", "#d9d2c0", "#3f7a4a", "#c93f6a", "#2f5f8f")[i % 6]; k.pole(c + UP * .06, c + UP * .1, .001, "#d9d2bd", m=3, kind="cord"); k.turned(p, c, t, 8, kind="glaze"); k.stamp(*BT_DOT, c + (0, -.009, .035), (.007, .005, .007), "#0b0b0b", kind="glaze"); a = np.arange(6) / 6 * math.tau; k.pole(np.tile(c - UP * .045, (6, 1)), c + np.stack([.016 * np.cos(a), .016 * np.sin(a), 0 * a - .046], -1), .0011, "#9aa0a4", .0006, 3, kind="metal"); k.pole(np.tile(c, (5, 1)), c + r.normal(0, .02, (5, 3)) - (0, 0, .03), .0018, "#f0ead8", .0004, 3, kind="cord")
def bt_rod(k, A, D, L=4.4, r=.013, tint=BT_CANE, seed=0, line=1.2, band="#7a1f18", droop=.12, weight=True):
    """A bamboo fishing rod from its butt at A towards D: silk bindings, wrapped grip, a bending tip, and the line with float, sinker and hook hanging from it."""
    q = np.random.default_rng(seed); A, D = np.asarray(A, float), np.asarray(D, float); D = D / np.linalg.norm(D); t = np.linspace(0, 1, 18); P = A + D * (t * L)[:, None] - UP * (droop * L * t ** 3.2)[:, None]; bt_bamboo(k, P, r, r * .22, tint, 7, .42, False); bt_lash(k, A + D * .26, D, r * .95, 17, .0042, "#3a2a20"); [k.pole(A + D * x, A + D * (x + .028), r * (1.12 - .8 * x / L), band, kind="lacquer", m=8) for x in (.09, .44, .5, L * .32, L * .33, L * .62)]
    if line: e = P[-1]; F = e - UP * line * .72 + np.array((.03, .02, 0)); H = e - UP * line + np.array((.05, .02, 0)); k.path([P[-3], e, F, H], .0011, "#e4dcc4", 3, kind="cord"); k.turned([(0, .055), (.004, .05), (.006, .02), (.013, .01), (.013, -.012), (.004, -.03), (.003, -.055), (0, -.055)], F, "#d8402a", 9, kind="lacquer"); k.stamp(*BT_DOT, H + UP * .07, (.012, .012, .02), "#5e636b", kind="metal"); k.path(H + np.array([(0, 0, .03), (0, 0, 0), (.007, 0, -.01), (.015, 0, -.004), (.016, 0, .008)]), .0014, "#b9bfc4", 4, kind="metal")
@prop
def bt_fender(k, r):
    """A thick plug of old rope that keeps the planks off the quay; it hangs from z = 0."""
    bt_rope(k, [(0, 0, .1), (0, 0, -.16)], .009); a = np.linspace(0, 9 * math.tau, 230); z = np.linspace(-.16, -.52, 230); R = .058 * np.sin(np.clip(np.linspace(.12, 1.02, 230), 0, 1) * math.pi) ** .4 + .006; bt_rope(k, np.stack([R * np.cos(a), R * np.sin(a), z], -1), .019, "#8c7a52", 1.5); m = 24; q = strew(r, m, .03); k.pole(np.column_stack([q, np.full(m, -.5)]), np.column_stack([q * 2.1, r.uniform(-.68, -.58, m)]), .003, "#8c7a52", .001, 3, kind="cord")
@prop
def bt_scoopnet(k, r):
    """A long landing net lying along +x, its bag drooping."""
    bt_bamboo(k, [(0, 0, 0), (1.3, 0, .02), (2.6, 0, 0)], .016, .013); a = np.linspace(-math.pi, math.pi, 40); R = np.stack([2.95 + .34 * np.cos(a), .25 * np.sin(a), 0 * a], -1); k.path(R, .0075, "#7d5630", 6, kind="wood"); bt_lash(k, (2.6, 0, 0), (1, 0, 0), .016, 8, .005); bt_mesh(k, lambda u, v: np.stack([2.95 + .34 * np.cos(u * math.tau) * np.cos(v * 1.5) ** .6, .25 * np.sin(u * math.tau) * np.cos(v * 1.5) ** .6, -.3 * np.sin(v * 1.57)], -1), 41, 13, .0014, "#8c8a6a", knots=False)
def bt_squids(k, a, b, n=9, seed=0, drop=.12):
    """Squid drying on a line between two points."""
    r = np.random.default_rng(seed); P = sag(a, b, drop, 40); bt_rope(k, P, .005, ROPE, 1.6); d = np.asarray(b, float) - np.asarray(a, float); y = math.atan2(d[1], d[0])
    for i in range(n): add(k, "bt_surume", P[int((i + .7) / (n + .4) * 39)], y + r.normal(0, .3), r.uniform(.92, 1.15), i % 3, 0., r.normal(0, .08))
def bt_cloths(k, P, drop, tint, mark=None, folds=5, seed=0, band=None):
    """A strip of cotton hung over a line or rail along P, falling in soft folds; mark draws a pattern from (across, down) in 0..1."""
    r = np.random.default_rng(seed); P = np.asarray(P, float); n, m = 60, 26; L = steps_(P, np.linalg.norm(P[-1] - P[0]) / (n - 1)); L = np.column_stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(L)), L[:, i]) for i in range(3)]); d = L[-1] - L[0]; s = np.array((-d[1], d[0], 0.)); s /= np.linalg.norm(s) + 1e-9; u, v = np.linspace(0, 1, n)[:, None], np.linspace(0, 1, m)[None]; w = np.sin(u * folds * math.tau + r.uniform(0, 6) + v * 1.2) * .5 + np.sin(u * folds * 2.3 * math.tau + 1) * .25; Q = L[:, None] - UP * (v * drop)[..., None] + s * (w * .035 * (.25 + v) + .012)[..., None]; T = np.broadcast_to(np.array(C_(tint)), (n, m, 3)).copy()
    if mark: T = mark(np.broadcast_to(u, (n, m)), np.broadcast_to(v, (n, m)), T)
    k.sheet(Q, T.reshape(-1, 3), 0., True, "cloth"); k.sheet((Q - s * .003)[:, ::-1], T[:, ::-1].reshape(-1, 3) * .8, 0., True, "cloth")

# ---------------------------------------------------------------- things that move: wind, flags, fire, smoke
def bt_child(o, c, at=None):
    """Hangs an object on another, in that one's own space."""
    c.parent = o; c.location = c.location if at is None else at; return c
def bt_lampglow(o, at, power, color="#ffae5e", r=.12, flicker=.0, name=None):
    """The light a flame gives, carried by the boat; flicker makes it breathe."""
    l = bt_child(o, glowball(name or o.name + " light", at, power, color, r)); l.visible_glossy = False          # water mirrors the lamp itself, not the light beside it
    if flicker: f = l.data.driver_add("energy").driver; q = (at[0] * 7.3 + at[1] * 3.1) % 6; f.expression = f"{power}*(1+{flicker}*(sin(frame*.61+{q:.2f})*.5+sin(frame*1.37+{q * 2:.2f})*.35+sin(frame*2.9)*.15))"
    return l
def bt_wind(g):
    """Which way the wind blows in an object's own space, however it has been turned."""
    i = g.n("GeometryNodeObjectInfo", {"Object": g.n("GeometryNodeSelfObject").outputs[0]}); v = g.n("FunctionNodeRotateVector", {"Vector": tuple(float(a) for a in WIND), "Rotation": g.n("FunctionNodeInvertRotation", {"Rotation": i.outputs["Rotation"]}).outputs[0]}); return E(g.t, v.outputs[0], True)
def bt_written(text, X, Y, size, at=(0, 0), gap=1.02, down=True):
    """How deep each place (X, Y) lies inside big lettering (metres; negative outside)."""
    D = np.full(X.shape, -9.); p = np.stack([X.ravel(), Y.ravel()], 1)
    for i, ch in enumerate(text):
        V, q = glyph(ch); T = V[q[::3, 0][:, None] + np.array([0, 2, 4])] * size * 2.98 + np.asarray(at, float) + ((0, -i * size * gap) if down else (i * size * gap, 0)); a, b, c = T[:, 0], T[:, 1], T[:, 2]; cr = lambda u, v, w: (v[:, 0] - u[:, 0]) * (w[:, None, 1] - u[:, 1]) - (v[:, 1] - u[:, 1]) * (w[:, None, 0] - u[:, 0]); s1, s2, s3 = cr(a, b, p), cr(b, c, p), cr(c, a, p); inn = (((s1 >= 0) & (s2 >= 0) & (s3 >= 0)) | ((s1 <= 0) & (s2 <= 0) & (s3 <= 0))).any(1); E_ = np.concatenate([np.stack([a, b], 1), np.stack([b, c], 1), np.stack([c, a], 1)]); key = np.sort(np.round(E_ * 1e5).astype(np.int64) @ np.array([1, 3000017]), 1); _, idx, cnt = np.unique(key, axis=0, return_index=True, return_counts=True); E_ = E_[idx[cnt == 1]]; ab = E_[:, 1] - E_[:, 0]; ap = p[:, None] - E_[None, :, 0]; t = np.clip((ap * ab).sum(2) / ((ab * ab).sum(1) + 1e-12), 0, 1); dist = np.sqrt((((ap - t[..., None] * ab) ** 2).sum(2)).min(1)); D = np.maximum(D, np.where(inn, dist, -dist).reshape(X.shape))
    return D
def bt_dyed(name, ground, ink, edge, sun=None, sea=None, trim=None):
    """Dyed cotton for a flag: ground, a sun, three rows of scalloped waves, bold lettering with a resist line round it. sun = (x, y, radius, colour), sea = (height, wave, colours)."""
    def make(t):
        u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); d = attr(t, "ink", out="Fac"); n = noise(t, vec(t, u, v, 0.), 3.1, 5, .65); w = (u * 900.).sin() * (v * 900.).sin(); c = vec(t, *C_(ground)); step = lambda a, x: smooth(t, a - .003, a + .003, x)
        if sun: q = ((u - sun[0]) ** 2. + (v - sun[1]) ** 2.) ** .5; c = mix(t, 1. - step(sun[2], q), c, C_(sun[3]))
        if sea:
            for i, col in enumerate(sea[2]): y = v - sea[0] * (1. - i * .3) - ((u * (math.pi / sea[1]) + i * 1.1).sin().abs() * sea[1] * .28); c = mix(t, 1. - step(.0, y), c, C_(edge)); c = mix(t, 1. - step(-.022, y), c, C_(col)); c = mix(t, (step(-.062, y) * (1. - step(-.05, y))), c, C_(edge))
        c = mix(t, step(-.022, d), c, C_(edge)); c = mix(t, step(0., d), c, C_(ink)); x = attr(t, "rim", out="Fac"); c = mix(t, 1. - step(.028, x), c, C_(trim or edge)); c = c * (.72 + n * .5) * (.94 + w * .06)
        return surface(t, c, .8, w * .4 + n, .2, .003, .15, .42, thin=(1.3, 1.2, 1.05))
    return bt_once(("dye", name), lambda: material("Dyed " + name, make))
def bt_flag(o, name, at, w, h, mat, text="", size=.5, where_at=None, seed=0, down=True, stiff=.0):
    """A flag on its pole, flying down the wind whichever way the boat lies. at is the top of its edge along the pole; it is w long and h tall. stiff keeps the top edge out, as a rod does."""
    n, m = max(8, int(w / .018)), max(6, int(h / .018)); x, z = np.meshgrid(np.linspace(0, w, n), np.linspace(0, -h, m)); V = np.stack([x, 0 * x, z], -1).reshape(-1, 3); ink = bt_written(text, x, z + h, size, where_at or (w * .5, h * .62), down=down) if text else np.full(x.shape, -9.); rim = np.minimum(np.minimum(x, w - x), np.minimum(-z, h + z)) + 1e-4
    c = mesh(name, V, grid(m, n), mat, True, np.stack([x.ravel(), (z + h).ravel()], 1), {"ink": ink.ravel(), "rim": rim.ravel(), "far": (x / w).ravel(), "low": (-z / h).ravel()}); g = Geo(name); T, p = g.T, g.pos; q = p.split(); f, l = g.at("far"), g.at("low"); wl = bt_wind(g).split(); ph = q[0] * (5.2 / max(w, .8) ** .3) + q[2] * 1.3 + seed * 2.1; amp = (f ** .8) * (1. - stiff * (1. - l)) * .13 * w ** .6; y = ((ph - T * 7.2).sin() * .62 + (ph * 1.9 - T * 10.3 + 1.).sin() * .26 + (ph * .5 - T * 3.1).sin() * .4) * amp; r = g.n("ShaderNodeVectorRotate", {"Vector": vec(g.t, q[0] * (1. - f * .07), y, q[2] - f ** 2. * w * (.17 * (1. - stiff)) + (ph * 1.3 - T * 4.).sin() * amp * .3), "Angle": wl[1]._m("ARCTAN2", wl[0])}, rotation_type="Z_AXIS"); g.move(position=E(g.t, r.outputs[0], True)); g.on(c); return bt_child(o, c, at)
def bt_glare(t, alpha, color, power):
    """Light in the air that water mirrors too."""
    lp = node(t, "ShaderNodeLightPath", "Is Camera Ray") + node(t, "ShaderNodeLightPath", "Is Glossy Ray"); e = emit(t, color, (alpha * lp.sat()).sat() * power); x = t.nodes.new("ShaderNodeAddShader"); t.links.new(e, x.inputs[0]); t.links.new(t.nodes.new("ShaderNodeBsdfTransparent").outputs[0], x.inputs[1]); return x.outputs[0]
def bt_flame_(t):
    q = now(t)["time"]; u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); s = attr(t, "seed", out="Fac"); n = noise(t, vec(t, u * 1.5 + s * 9., v * 1.6 - q * 2.1, s * 5. + q * .3), 1., 5, .62); m = noise(t, vec(t, u * 4.2 + s * 3., v * 3.4 - q * 3.4, s), 1., 3, .6); x = (u + (n - .5) * 1.1 * v).abs(); wide = (1. - v) ** .62 * (.35 + .65 * smooth(t, 0., .22, v)); a = 1. - smooth(t, .25, 1., x / (wide + .02) + (m - .5) * .9); a = a * (1. - smooth(t, .45, 1., v + (n - .5) * .9)) * smooth(t, 0., .06, v); return bt_glare(t, a, mix(t, smooth(t, .12, .85, a * (1.15 - v * .55)), (1., .1, .008), (1., .56, .13)), 5.5)
def bt_fire(o, name, at, s=1., power=60., seed=0, flames=5, sparks=26, smoke=True):
    """A living fire: crossed sheets of flame, sparks that rise and drift, a breathing light, smoke down the wind."""
    r = np.random.default_rng(seed); V, F, U, Q, c = [], [], [], [], 0; n, m = 12, 7
    for i in range(flames): a = i / flames * math.pi + r.normal(0, .15); w, h = s * r.uniform(.2, .27), s * r.uniform(.5, .82); u, v = np.meshgrid(np.linspace(-1, 1, m), np.linspace(0, 1, n)); d = np.array((math.cos(a), math.sin(a), 0)); e = np.array((-d[1], d[0], 0)); b = r.normal(0, .05, 2) * s; V.append((d * (u * w)[..., None] + e * ((.12 * s * (v - .5) * r.choice((-1, 1))))[..., None] + UP * (v * h)[..., None] + (*b, 0)).reshape(-1, 3)); F.append(grid(n, m) + c); c += n * m; U.append(np.stack([u.ravel(), v.ravel()], 1)); Q.append(np.full(n * m, r.random()))
    bt_child(o, mesh(name + " flames", np.concatenate(V), np.concatenate(F), bt_once("flame", lambda: bare("Flame", bt_flame_)), True, np.concatenate(U), {"seed": np.concatenate(Q)}), at); bt_lampglow(o, tuple(np.asarray(at, float) + (0, 0, .28 * s)), power, "#ff8a3c", .16 * s, .3, name + " light")
    if sparks: d = dots(name + " sparks", np.column_stack([strew(r, sparks, .16 * s), np.zeros(sparks)])); tag(d, "phase", r.random(sparks)); tag(d, "pace", r.uniform(.16, .42, sparks)); tag(d, "size", r.uniform(.4, 1.1, sparks)); tag(d, "turn", r.uniform(-1, 1, (sparks, 3)), "FLOAT_VECTOR"); tag(d, "tip", np.tile((1., .42, .09), (sparks, 1)), "FLOAT_COLOR"); tag(d, "kind", r.integers(0, 99, sparks), "INT"); g = Geo(name + " sparks"); q = (g.T * g.at("pace") + g.at("phase")).fract(); t_ = g.at("turn", "FLOAT_VECTOR"); w = bt_wind(g); g.move(offset=vec(g.t, 0., 0., q * 1.9 * s) + w * (q ** 1.6 * 1.1 * s) + t_ * ((q * 9.).sin() * .11 * s * (q + .3))); g.dress(bit("spark", bt_once("sparkmat", lambda: mote_("Boat spark", 26.)), .008), g.at("kind", "INT"), t_, g.at("size") * (1. - q) * smooth(g.t, 0., .08, q)); g.on(d); bt_child(o, d, at)
    if smoke: bt_smoke(o, name + " smoke", tuple(np.asarray(at, float) + (0, 0, .45 * s)), 3.2 * s, .5 * s, .42, warm=.5, seed=seed)
def bt_smoke(o, name, at, h=2.4, w=.4, thick=.5, warm=0., drift=.75, seed=0, pale=None):
    """A thread of smoke or steam that rises, widens, leans down the wind and always turns its face to the camera. warm lights its foot from a fire."""
    n, m = 26, 7; u, v = np.meshgrid(np.linspace(-1, 1, m), np.linspace(0, 1, n)); c = mesh(name, np.stack([0 * u, 0 * u, v * h], -1).reshape(-1, 3), grid(n, m), None, True, np.stack([u.ravel(), v.ravel()], 1), {"across": u.ravel(), "up": v.ravel()}); g = Geo(name); a, q = g.at("across"), g.at("up"); T = g.T; i = g.n("GeometryNodeObjectInfo", transform_space="RELATIVE"); i.inputs["Object"].default_value = cam; eye = E(g.t, i.outputs["Location"], True); f = eye - g.pos; side = vec(g.t, f.split()[1] * -1., f.split()[0], 0.).unit(); wd = bt_wind(g); s = seed * 1.7
    g.move(offset=wd * (q ** 1.7 * h * drift) + side * (a * w * (.22 + q ** .8 * 1.5)) + side * (((q * 5.5 - T * .9 + s).sin() * .12 + (q * 11. - T * 1.5 + s * 2.).sin() * .05) * q * h * .32)); g.on(c)
    def make(t):
        k_ = now(t); x, y, _ = node(t, "ShaderNodeUVMap", 0, True).split(); p = vec(t, x * .75 + s, y * h * .62 - k_["time"] * .38, s + k_["time"] * .06); z = noise(t, p, 1.3, 2, .5, 1); d = noise(t, p + (z - .5) * .8, 1.7, 6, .6); al = smooth(t, .4, .72, d + .22 * (1. - x.abs())) * (1. - x.abs() ** 2.2).max(0.) * smooth(t, 0., .05, y) * (1. - smooth(t, .25, 1., y)) * thick; col = mix(t, .35, mix(t, .5, k_["fog"], k_["above"]), (.3, .3, .32)) * (.75 + d * .6) if pale is None else C_(pale); return seen_only(t, al, col + vec(t, 1., .3, .06) * ((1. - smooth(t, 0., .4, y)) * warm), 1.)
    c.data.materials.append(bare(name, make)); return bt_child(o, c, at)
def bt_rock(o, seed=0, heave=.018, tip=.006):
    """The slow breathing of a boat on calm water, added to whatever place and heading it is given."""
    q = seed * 1.37 % 6.28; o.driver_add("delta_location", 2).driver.expression = f"{heave}*(sin(frame*.041+{q:.2f})+.4*sin(frame*.083+{q * 2:.2f}))"
    for i, w in ((0, .052), (1, .037)): o.driver_add("delta_rotation_euler", i).driver.expression = f"{tip}*(sin(frame*{w}+{q * (2 - i):.2f})+.3*sin(frame*{w * 2.3:.3f}))"
    return o

# ---------------------------------------------------------------- the stern
def bt_transom(k, sh, x0, x1, tint=BT_HULL, t=.045, beam=True, past=.2, high=1., size=(.19, .13)):
    """The heavy stern board, set in between the sides and leaning aft from x0 at the bottom to x1 at the top, under a beam that carries the oar."""
    zb, zt = float(sh.cut(x0)[0, 1]) + .02, float(sh.rail(x1)[1]) * high; n = max(3, int((zt - zb) / .2)); e = np.linspace(zb, zt, n + 1); xs = lambda z: x0 + (x1 - x0) * (z - zb) / (zt - zb)
    for a, b in zip(e[:-1], e[1:]):
        A, B = (np.array([(xs(z), y, z) for y in np.linspace(-1, 1, 5) * (float(sh.half(xs(z), z)) - .03)]) for z in (a + .002, b - .002)); bt_plank(k, A, B, (-1, 0, -.2), t, tint, .005, "hull"); X, D, u = bt_along(A + (B - A) * .5 + (-.001, 0, 0), .3, .08); bt_studs(k, X, (-1, 0, -.2), D, (.06, .04, .003))
    if beam: y, z = sh.rail(x1); y, z = float(y) + past, float(z) + .06; bt_bar(k, [(x1, -y, z + .02), (x1, 0, z), (x1, y, z + .02)], *size, BT_PALE); [bt_bar(k, [(x1, e * y, z + .02), (x1, e * (y + .007), z + .02)], size[0] - .01, size[1] - .01, "#d8cdb4", kind="lacquer") for e in (1, -1)]; return z + size[1] * .5 + .02
def bt_rudder(k, x, z0, z1, top=.5, chord=.62, tint=BT_HULL, tiller=1.6, rake=.13, up=.12):
    """A tall rudder hung on ropes, its blade cross-battened, its tiller running forward (+x) over the deck."""
    s = lambda z: x - rake * (z - z0); bt_bar(k, [(s(z), 0, z) for z in np.linspace(z0, z1, 6)], np.linspace(.09, .085, 6), np.linspace(.15, .1, 6), tint, (1, 0, 0), kind="hull"); W = np.array([0, .36, .7, 1.]) * chord
    for a, b in zip(W[:-1], W[1:]): Z = np.linspace(z0 - .06 * (a > .2), top - .22 * (b / chord) ** 2, 4); bt_plank(k, [(s(z) - .07 - a, 0, z) for z in Z], [(s(z) - .07 - b + .004, 0, z) for z in Z], (0, 1, 0), .045, tint, .006, "hull")
    for z in np.linspace(z0 + .2, top - .2, 3): [(bt_bar(k, [(s(z) + .05, e * .035 - .02, z), (s(z) - .07 - chord * .94, e * .035 - .02, z)], .028, .075, BT_DARK), bt_studs(k, [(s(z) - q, e * .05 - .02, z) for q in (.12, .32, .55)], (0, e, 0), (1, 0, 0))) for e in (1, -1)]
    zt = z1 - .12; bt_bar(k, bend_(np.array([(s(zt) - .16, 0, zt), (s(zt) + tiller * .4, 0, zt + .02), (s(zt) + tiller, .04, zt + up)]), 9), np.linspace(.06, .042, 9), np.linspace(.07, .044, 9), BT_PALE, c=.012); bt_lash(k, (s(zt) + tiller * .88, .03, zt + up * .8), (1, .02, .1), .025, 10, .006, "#7a5a34"); bt_lash(k, (s(top + .1), 0, top + .1), (0, 0, 1), .072, 5, .012, "#8c7a52", None, 1.); return s

# ================================================================ the fishing boat
# Lines of the eleven-metre original, port side, bottom first, stern to stem; the smaller boats are drawn from the same set.
BT_LINES = dict(
    prow=[[(-5.0, .44, .02), (-3.4, .58, -.22), (-1.2, .64, -.34), (1.2, .60, -.34), (3.0, .37, -.24), (4.15, .12, -.06), (4.5, .03, .06)],
          [(-5.15, .84, .32), (-3.4, 1.02, .13), (-1.2, 1.09, .05), (1.2, 1.04, .06), (3.1, .71, .19), (4.6, .24, .46), (5.1, .03, .68)],
          [(-5.3, 1.0, .70), (-3.4, 1.18, .49), (-1.2, 1.24, .41), (1.2, 1.19, .43), (3.2, .85, .59), (4.9, .32, .95), (5.55, .03, 1.2)],
          [(-5.5, 1.09, 1.18), (-3.4, 1.25, .88), (-1.2, 1.30, .76), (1.2, 1.25, .80), (3.3, .94, 1.0), (5.15, .38, 1.45), (5.95, .03, 1.82)]],
    flat=[[(-5.2, .80, .05), (-3.6, .92, -.14), (-1.2, .98, -.2), (1.2, .97, -.2), (3.2, .80, -.12), (4.7, .42, .06), (5.2, .20, .2)],
          [(-5.3, 1.02, .34), (-3.6, 1.15, .18), (-1.2, 1.2, .13), (1.2, 1.18, .14), (3.3, .96, .22), (4.95, .50, .44), (5.5, .22, .58)],
          [(-5.45, 1.1, .74), (-3.6, 1.24, .56), (-1.2, 1.3, .5), (1.2, 1.28, .51), (3.4, 1.05, .62), (5.2, .55, .9), (5.85, .24, 1.08)]])
def bt_shape(L=11., B=2.6, D=1., kind="prow"): return Shell([[(x * L / 11, y * B / 2.6, z * D) for x, y, z in l] for l in BT_LINES[kind]])
def bt_chain(k, A, B, link=.045, r=.0045, tint=IRON):
    """An iron chain, every other link turned."""
    X, D, u = bt_along([A, B], link * .78); a = np.linspace(0, math.tau, 11); d = D[0]; e = np.cross(d, (0, 1., 0) if abs(d[1]) < .9 else (1., 0, 0)); e /= np.linalg.norm(e); f = np.cross(d, e); [k.path(c + d * (np.cos(a) * link * .5)[:, None] + (e if i % 2 else f) * (np.sin(a) * link * .3)[:, None], r, tint, 4, kind="metal") for i, c in enumerate(X)]
def bt_cresset(k, r, glow=1.):
    """An iron fire basket hung by three chains from its hook at z = 0; its floor is .78 below."""
    z0 = -.78; q = np.linspace(0, 1, 7); R = np.interp(q, (0, .15, .5, 1), (.07, .15, .205, .235)); z = z0 + q * .3
    for a in np.arange(12) / 12 * math.tau: P = np.stack([R * math.cos(a), R * math.sin(a), z], -1); P = np.vstack([P, P[-1] + (.03 * math.cos(a), .03 * math.sin(a), .035), P[-1] + (.05 * math.cos(a), .05 * math.sin(a), .025)]); k.path(P, .0075, IRON, 5, kind="metal")
    for j, w in ((.12, .02), (.5, .022), (.98, .026)): R_ = float(np.interp(j, q, R)); k.turned([(R_ + .006, z0 + j * .3 - w / 2), (R_ + .01, z0 + j * .3 - w / 2), (R_ + .01, z0 + j * .3 + w / 2), (R_ + .006, z0 + j * .3 + w / 2), (R_ + .006, z0 + j * .3 - w / 2)], (0, 0, 0), IRON, 24, kind="metal")
    for a in (.3, 2.4, 4.5): p = np.array((.235 * math.cos(a), .235 * math.sin(a), z0 + .3)); bt_chain(k, p, (0, 0, -.12)); ring(k, p, .018, .004, IRON, 8, "metal", tilt=1.57, yaw=a)
    ring(k, (0, 0, -.1), .03, .006, IRON, 12, "metal", tilt=1.57); k.path([(0, 0, -.07), (0, 0, -.02), (.02, 0, .0), (.035, 0, -.015)], .006, IRON, 6, kind="metal"); n = 15; p = strew(r, n, .12); e = strew(r, n, .17); [bt_run(k, np.stack([np.concatenate([np.tile(np.append(o, h), (4, 1)) + np.concatenate([c * s, np.zeros((4, 1))], 1)], 0) for o, h, s in ((p[i], z0 + .05 + .008 * i, .024), (e[i], z0 + .22 + .012 * i, .02))]), c * .024, "#2a1a12", "ember", None, 4.5 * glow) for i in range(n) for c in (np.stack([np.cos(np.arange(4) * 1.57 + i), np.sin(np.arange(4) * 1.57 + i)], -1),)]; k.stamp(*BT_CHIP, np.column_stack([strew(r, 34, .15), z0 + r.uniform(.04, .17, 34)]), .06, "#1a1210", r.uniform(0, 6, 34), r.uniform(-1, 1, 34), 0., "ember", False, 6. * glow)
KIT.update(bt_cresset=bt_cresset, bt_cresset_out=lambda k, r: bt_cresset(k, r, .12))
@prop
def bt_nameboard(k, r):
    """A carved name board: Matsukaze-maru, the Pine Wind."""
    bt_bars(k, [(-.42, 0, 0)], [(.42, 0, 0)], .03, .2, "#1d1512", kind="lacquer"); bt_bars(k, [(-.44, -.004, .105), (-.44, -.004, -.105)], [(.44, -.004, .105), (.44, -.004, -.105)], .036, .022, "#7a2018", kind="lacquer"); bt_write(k, "松風丸", (0, -.0165, 0), .145, "#d8b25a", 0., "metal", down=False, gap=1.6); bt_studs(k, [(e * .4, -.016, 0) for e in (1, -1)], (0, -1, 0), (0, 0, 1), (.05, .03, .004), BT_BRASS, "metal")
def bt_swimmer(kind, i):
    """A fish in the middle of a stroke."""
    def make(): f = Works(i); bt_fish(f, kind, .28 * (-1) ** i, 1., i); return f
    return bt_once(("swim", kind, i), make)
def bt_against(k, w, sh, x, v, e=1, out=.01, size=1.):
    """Sets a sub-model flat on the outside of the hull at x, v of the way up its top strake. The model's face is its -y side, its length runs along x."""
    l0, l1 = sh.S[-2], sh.S[-1]; f = lambda l, x: np.array([np.interp(x, l[:, 0], l[:, i]) for i in range(3)]); c = f(l0, x) * (1 - v) + f(l1, x) * v; t = f(l1, x + .2) * v + f(l0, x + .2) * (1 - v) - c; u = f(l1, x) - f(l0, x); t, u = t * (1, e, 1), u * (1, e, 1); t = t / np.linalg.norm(t) * -e; u = u - t * (u @ t); u /= np.linalg.norm(u); n = np.cross(u, t); g = Works(1); g.put(w, (0, 0, 0)); R = np.stack([t, n, u], 1); g.v = [V @ R.T * size + c * (1, e, 1) - n * out for V in g.v]; k.put(g, (0, 0, 0))
def bt_well(k, sh, x0, x1, z, top):
    """A live well across the boat: water and swimming bream on the starboard side, a lid of loose boards to port with one board pulled back."""
    y = float(sh.half(x0, top)) - .07; m = .06; [bt_wall(k, sh, x, z, top - .02, BT_DECK, .19, .035) for x in (x0, x1)]; [bt_bar(k, [(x, -y, top), (x, y, top)], .07, .055, BT_PALE) for x in (x0, x1)]; bt_bar(k, [(x0, m, top - .004), (x1, m, top - .004)], .07, .055, BT_PALE); [bt_bar(k, [(x0, e * (y - .012), top - .003), (x1, e * (y - .012), top - .003)], .045, .05, BT_PALE) for e in (1, -1)]
    u, v = np.meshgrid(np.linspace(x0, x1, 30), np.linspace(-y, m, 36), indexing="ij"); w = top - .12 + .003 * np.sin(np.hypot(u - .9, v + .4) * 70) * np.exp(-np.hypot(u - .9, v + .4) * 4) + .002 * np.sin(u * 40 + v * 23); k.sheet(np.stack([u, v, w], -1), "#a9d8cc", 0., True, "glass"); yb = float(sh.half(x0, z + .05)) - .1; k.box(((x0 + x1) / 2, (m - yb) / 2, z + .03), (x1 - x0, yb + m, .02), "#2c4a42", kind="glaze")
    for i, (a, b, c) in enumerate(((.3, -.25, .5), (.62, -.5, 2.6), (.35, -.72, -.4), (.7, -.2, 3.9), (.5, -.86, 1.2))): k.put(bt_swimmer("tai" if i % 3 else "saba", i), (x0 + (x1 - x0) * a, max(b, .24 - y), top - .15 - .02 * (i % 2)), c, .92, 0., .55 * (-1) ** i)
    for i, b in enumerate(np.arange(m + .13, y - .1, .2)): q = .19 if i == 0 else 0.; bt_bar(k, [(x0 - .03 + q, b, top + .04 + .012 * (i == 0)), (x1 + .03 + q, b, top + .04)], .19, .024, BT_DECK, kind="deck")
def bt_mending(k, x, z, y0, y1, seed=0):
    """An old net lying over a thwart, half mended: new twine in the tear, the needle still on its thread, the ball on the floor."""
    r = np.random.default_rng(seed); C = bend_(np.array([(-.62, -.555), (-.42, -.5), (-.24, -.2), (-.17, .03), (.02, .045), (.17, .02), (.26, -.25), (.42, -.5), (.72, -.55)]), 60); t = np.linspace(0, 1, 60); f = lambda v: (np.interp(v, t, C[:, 0]), np.interp(v, t, C[:, 1]))
    def F(u, v): a, b = f(v); w = np.asarray(fbm2(u * 7, v * 5, 2, seed)); g = np.sin(u * 23 + np.sin(v * 6) * 2) * .5 + .5; return np.stack([x + a + .06 * w + .03 * np.sin(u * 9) * np.abs(v - .45), y0 + (y1 - y0) * u + .05 * np.asarray(fbm2(u * 4 + 9, v * 5, 2, seed)), z + b + .008 + .03 * g * np.abs(np.asarray(fbm2(u * 9, v * 9, 2, seed + 2))) * 2], -1)
    nu, nv = int((y1 - y0) / .026), 66; hole = lambda u, v: ((u - .52) / .2) ** 2 + ((v - .57) / .17) ** 2 < 1 + .35 * np.sin(np.arctan2(v - .57, u - .52) * 5 + 1); new = lambda u, v: ~(hole(u, v) & (u + .3 * (v - .57) < .53)); bt_mesh(k, F, nu, nv, .0015, "#54695c", hole); bt_mesh(k, F, nu, nv, .0017, "#dccb9c", new); u = np.linspace(0, 1, 40); E_ = F(0 * u + .015, u) + (0, 0, .01); bt_rope(k, E_, .006, ROPE, 1.5); j = np.arange(3, 38, 6); d = E_[j + 1] - E_[j - 1]; k_ = E_[j]; bt_float(k, k_ + (0, -.012, .012), np.arctan2(d[:, 1], d[:, 0]))
    e = F(np.array([.53]), np.array([.5]))[0]; n = e + (.05, .1, .012); bt_needle(k, n, .7, 1.15); k.path(bend_(np.array([e, e + (.0, .04, .02), n + (.02, -.03, .02), n + (.02, 0, .006)]), 12), .0016, "#dccb9c", 3, kind="cord"); b = np.array((x + .62, y1 - .12, z - .56)); add(k, "bt_twine", b, .4, 1.1); k.path(bend_(np.array([n + (.14, .1, .004), (x + .2, n[1] + .16, z + .03), (x + .33, n[1] + .15, z - .3), b + (-.1, .03, .01), b + (-.02, .04, .05)]), 26), .0016, "#dccb9c", 3, kind="cord")
def bt_shell_of(k, sh, beams, floors, deck=(), ribs=(), top=None, tint=BT_HULL, rise=.7, stem=(.14, .32), skin={}, rail=(.13, .05), beam=(.17, .12, .13), pale=BT_PALE, cap=BT_BRASS):
    """The bare boat every working boat starts from: planking, stem, rails, beams, frames, loose floors (x0, x1, height) and fixed decks. Returns the stem's middle line."""
    bt_skin(k, sh, tint=tint, top=top, **skin); P = bt_stem(k, sh, *stem, rise, tint, cap) if sh.S[-1, -1, 1] < .1 else bt_headboard(k, sh, tint); bt_rails(k, sh, *rail, pale); [bt_beam(k, sh, x, rail[1] + .07, beam[0], beam[1], beam[2], pale) for x in beams]; bt_ribs(k, sh, ribs); [bt_floor(k, sh, a, b, z, seed=i) for i, (a, b, z) in enumerate(floors)]; [bt_floor(k, sh, a, b, z, .17, .032, holes=False, clear=.05, seed=i + 7, camber=.03) for i, (a, b, z) in enumerate(deck)]; return P
def fisher(name, seed=0, lit=True, flags=True):
    """An eleven-metre fishing boat home from the night's work: rods, half-mended net, tubs of fish, live well, shelter, stove, fire over the bow, squid on a line, banners. Its hull object carries every lamp, flag and flame."""
    k = Works(seed + 1); r = k.r; sh = bt_shape(); fore = lambda x: .77 + (np.asarray(x) - 2.6) * .185; beams = (-3.2, -.35, 2.6)
    P = bt_shell_of(k, sh, beams, ((-3.14, -.44, .1), (-.26, .5, .1), (1.34, 2.55, .1)), ((-4.76, -3.27, .48), (2.67, 4.95, fore)), (-2.6, -2.05, -1.5, -.95, .1, 1.6, 2.1), "#5b4231"); bt_wall(k, sh, -3.2, .1, .46); bt_wall(k, sh, 2.6, .1, .76); zt = bt_transom(k, sh, -4.72, -4.98)
    # stern: rudder, sculling oar held down by its rope, lantern pole, water, coil, bailer
    bt_rudder(k, -5.2, -.62, 1.78, .46, .66); oar = Works(5); bt_oar(oar, 3.7, 2.05); k.put(oar, (-4.98, -.66, zt + .07), .1, 1., -.33); k.pole((-4.98, -.66, zt - .05), (-4.98, -.66, zt + .1), .02, IRON, .012, 8, kind="metal"); bt_rope(k, [(-3.35, -.52, 1.86), (-3.38, -.5, 1.2), (-3.42, -.46, .52)], .009); bt_knot(k, (-3.35, -.52, 1.87), .04, .008); ring(k, (-3.42, -.46, .51), .035, .007, IRON, 10, "metal", tilt=1.57)
    bt_bamboo(k, bend_(np.array([(-4.86, -.98, .8), (-4.88, -1.0, 1.9), (-4.86, -1.03, 2.55), (-4.7, -1.08, 2.78), (-4.5, -1.12, 2.72)]), 14), .017, .011); [bt_lash(k, (-4.87, -.985, z), (0, 0, 1), .02, 5, .006) for z in (1.12, 1.24)]; lamp = "bt_lamp_catch" if lit else "bt_lamp_off"; add(k, lamp, (-4.5, -1.12, 2.7), .3); add(k, "bt_waterjar", (-3.55, .5, .5), .9); bt_coil(k, (-4.1, -.3, .5), .2, 5, 2, .012, tail=[(.3, .16, -.01), (.5, .0, -.01), (.62, .1, -.01)], seed=seed); add(k, "bt_bailer", (-3.75, -.75, .5), 1.9)
    # port quarter: five rods in a rack, a sixth laid along the rail with the hook, the spear and the landing net
    for x in (-3.55, -4.5): y, z = sh.rail(x); bt_bars(k, [(x, y - .12, .5)], [(x - .06, y + .02, z + .62)], .05, .05, BT_DARK, (1, 0, 0))
    bt_bar(k, [(-3.42, sh.rail(-3.42)[0] - .0, 1.44), (-4.72, sh.rail(-4.72)[0] - .0, 1.62)], .05, .045, BT_PALE)
    for i in range(6): x = -3.6 - .185 * i; a = np.array((x, .62 + .03 * i, .56)); u = (x - .1 - .05 * i + 3.42) / -1.3; b = np.array((x - .1 - .05 * i, float(sh.rail(-3.42)[0]) * (1 - u) + float(sh.rail(-4.72)[0]) * u - .045, 1.44 + .18 * u + .02)); bt_rod(k, a, b - a, 4. + .28 * (i * 2 % 5), .0165, (BT_CANE, "#a87c48", "#8f6236")[i % 3], i, (.8, 1.5, 0, 1.1, 1.8, .9)[i], ("#7a1f18", "#20140f", "#254a63")[i % 3]); bt_lash(k, b, b - a, .02, 4, .005)
    for x in (-1.9, 2.1): y, z = sh.rail(x); bt_bars(k, [(x, y - .05, z - .25)], [(x, y - .05, z + .22)], .045, .05, BT_DARK, (1, 0, 0)); bt_bars(k, [(x, y - .05, z + .2)] * 2, [(x, y - .16, z + .34), (x, y + .06, z + .34)], .035, .035, BT_DARK, (1, 0, 0))
    y0, y1 = (float(sh.rail(x)[0]) - .05 for x in (-1.9, 2.1)); f = Works(2); add(f, "bt_scoopnet", (0, 0, 0)); k.put(f, (-2.5, y0 + .03, 1.04), math.atan2(y1 - y0, 4.), 1., -.013); bt_bamboo(k, [(-3.1, y0 - .02, 1.09), (.5, (y0 + y1) / 2 - .06, 1.13), (4.1, y1 - .1, 1.2)], .018, .015); k.path([(4.08, y1 - .1, 1.2), (4.3, y1 - .1, 1.205), (4.42, y1 - .12, 1.21), (4.42, y1 - .17, 1.2), (4.34, y1 - .19, 1.2)], .012, IRON, 7, r1=.005, kind="metal"); bt_lash(k, (4.05, y1 - .1, 1.2), (1, 0, 0), .018, 7, .005)
    # the shelter and what is in it
    S_ = bt_shelter(k, sh, -3.0, -1.02, 1.02, 5, seed); k.sheet(np.stack([np.stack([np.full(12, x), np.linspace(-.92, .92, 12), .118 + .006 * np.sin(np.linspace(0, 9, 12) + x * 3)], -1) for x in np.linspace(-2.95, -1.1, 14)]), "#a9985f", 0., True, "mat"); add(k, "bt_bedding", (-2.45, .3, .13), .06); add(k, "chest", (-2.5, -.55, .13), .1, .72); add(k, "bt_cushion", (-1.55, .32, .12), .5); add(k, "teaset", (-1.5, -.28, .13), .7, .8); add(k, "bt_tackle", (-1.28, -.68, .12), 1.75)
    h = S_(np.array([-1.0]), np.array([0.]))[0]; add(k, "bt_lamp_boat" if lit else "bt_lamp_off", (-.86, 0, h[2] - .05), .4, .8); add(k, "bt_mino", (-.98, .98, 1.62), .25, .92); bt_bars(k, [(-1.02, .93, .3)], [(-1.02, .93, 1.72)], .035, .035, BT_DARK); add(k, "bt_sandals", (-.86, .28, .102), 2.7)
    b = np.array((2.74, .86, 2.32)); bt_squids(k, h + (.04, .5, -.02), b + (0, 0, -.12), 10, seed); bt_cloths(k, [h + (.02, -.55, -.12), h + (.03, -.86, -.4)], .42, "#27497a", lambda u, v, T: np.where((((u * 5) % 1 - .5) ** 2 * 6 + ((v * 7) % 1 - .5) ** 2 * 6 < .55)[..., None] | (v > .93)[..., None], np.array(C_("#d9dbd2")), T), 1.3, seed)
    # the working space: stove by the thwart, net over it, tubs, the well with a board on its lid
    bt_bar(k, [(-.36, -1.18, .735), (-.36, 0, .725), (-.36, 1.18, .735)], .36, .04, BT_DECK, kind="deck"); add(k, "bt_stove", (-.68, -.66, .108), -.4); add(k, "bt_kettle", (-.68, -.66, .385), .9, 1.06); bt_mending(k, -.36, .745, -.98, .12, seed); add(k, "bt_glassfloats", (.02, .78, .105), .8, .95); bt_heap(k, .62, .72, .26, seed=seed + 3, floats=8); q = [np.asarray(v) for v in (k.v[-1],)]
    bt_well(k, sh, .55, 1.3, .1, .6); add(k, "bt_board", (.93, .56, .66), 1.45, .95); add(k, "bt_tubtai", (1.86, -.42, .105), .5); add(k, "bt_basketiwashi", (2.2, .34, .105), 1.); add(k, "bt_pailsaba", (1.62, .5, .105), .5); add(k, "bt_pailika", (1.56, .92, .105), 2., .9); bt_leaves(k, (1.9, .1, .106), 16, .5, .6, r)
    # foredeck: hatch, anchor and its rope, firewood, the pole with the fire
    k.put(bt_hatch(), (3.25, .1, float(fore(3.25))), 0., 1., -.18); add(k, "bt_anchor", (4.05, .16, float(fore(4.0)) + .02), .35, .82, 0, -.18); bt_coil(k, (3.22, -.5, float(fore(3.2)) + .006), .19, 6, 2, .013, tail=[(.3, .3, .06), (.7, .5, .14), (1.05, .58, .24), (1.18, .6, .3)], seed=seed + 1); add(k, "bt_firewood", (3.9, -.3, float(fore(3.9)) + .0), 1.35, .9, 0, 0., .0)
    F_ = bend_(np.array([(2.42, -.74, .5), (3.2, -.76, 1.18), (4.6, -.84, 2.02), (5.7, -.9, 2.52), (6.75, -.98, 2.74)]), 22); k.tube(F_, np.linspace(.045, .022, 22), "#6b5038", 10, .12, 4., seed=seed); [bt_lash(k, F_[i], F_[i + 1] - F_[i - 1], .047, 6, .009) for i in (2, 5)]; y, z = sh.rail(3.3); bt_bars(k, [(3.55, -.78, 1.0)] * 2, [(3.72, -.7, 1.46), (3.72, -.92, 1.46)], .04, .04, BT_DARK, (1, 0, 0)); add(k, "bt_cresset" if lit else "bt_cresset_out", F_[-1] + (-.02, 0, -.02), .4); bt_rope(k, sag(F_[14], (2.6, -1.02, .95), .1, 30), .007)
    bt_bamboo(k, [(2.74, .88, 1.98), (2.5, .62, 2.06), (2.3, .42, 2.02)], .011, .009); bt_lash(k, (2.74, .865, 1.98), (0, 0, 1), .027, 5, .005); add(k, "bt_lamp_red" if lit else "bt_lamp_off", (2.31, .43, 2.0), .3, .82)
    # luck, name, fenders, lines over the side
    c = P[len(P) - 7]; f = Works(4); add(f, "bt_charm", (0, 0, 0)); k.put(f, c, 0., 1.08, .62); [bt_against(k, got("bt_nameboard"), sh, 3.95, .5, e, .03) for e in (1, -1)]; [add(k, "bt_fender", sh.edge(x, e, .11, -.03), x, 1.) for e in (1, -1) for x in (-2.7, .3, 2.9)]
    for x, e in ((-3.9, -1), (-3.9, 1), (3.0, -1), (3.0, 1)): p = sh.edge(x, e, -.06, .0); bt_bars(k, [p - (0, 0, .3)], [p + (0, 0, .24)], .07, .07, BT_DARK); bt_lash(k, p + (0, 0, .12), (0, 0, 1), .046, 4, .011)
    bt_lures(k, S_(-1.0, .55, -.02) + (.03, 0, 0), S_(-1.0, .9, -.02) - S_(-1.0, .55, -.02), 5)
    if flags: [bt_bamboo(k, [a, (np.array(a) + b) / 2 + (.02, .03, 0), b], .026, .013) for a, b in (((-4.86, 1.0, .5), (-4.92, 1.06, 4.75)), ((2.74, .88, .3), (2.74, .84, 4.05)))]; [bt_lash(k, p, (0, 0, 1), .028, 6, .007) for p in ((-4.87, 1.0, 1.12), (2.74, .875, .82))]
    o = bt_afloat(k.done(name)); bt_rock(o, seed)
    if flags: bt_flag(o, name + " flag", (-4.92, 1.06, 4.7), 1.75, 1.2, bt_dyed("catch", "#e7dcc0", "#16130f", "#f3ecd9", (.42, .84, .26, "#b3221a"), (.42, .3, ("#7fa6b8", "#2f6288", "#16355c")), "#b3221a"), "大漁", .56, (.62, .72), seed, False); bt_flag(o, name + " streamer", (2.74, .84, 4.0), .52, 1.75, bt_dyed("luck", "#a3201a", "#efe4c8", "#5e0f0c", None, (.3, .2, ("#c9a03a", "#e7dcc0", "#1d3f66")), "#e8c987"), "大漁", .42, (.26, 1.38), seed + 1, True, .85)
    if lit: q = tuple(F_[-1] + (-.02, 0, -.72)); bt_fire(o, name + " fire", q, 1., 420., seed); bt_lampglow(o, (-4.5, -1.12, 2.0), 55.); bt_lampglow(o, (-.8, -.02, h[2] - .6), 60.); bt_lampglow(o, (-2.0, .1, 1.35), 22.); bt_lampglow(o, (2.2, .3, 1.42), 38., "#ff9a4c"); bt_lampglow(o, (-.68, -.66, .37), 4., "#ff7a30", .05, .2); bt_smoke(o, name + " steam", (-.55, -.5, .52), .7, .12, .26, seed=seed + 3, pale="#c9d2d6")
    return o
def bt_hatch():
    """A lid with two battens and a rope handle, about its own middle."""
    def make(): f = Works(6); bt_bars(f, [(-.26, -.24 + .12 * i, .03) for i in range(5)], [(.26, -.24 + .12 * i, .03) for i in range(5)], .115, .03, BT_DECK, kind="deck"); bt_bars(f, [(e * .18, -.3, .054) for e in (1, -1)], [(e * .18, .3, .054) for e in (1, -1)], .06, .022, BT_PALE); bt_rope(f, bend_(np.array([(-.02, -.08, .05), (.03, -.06, .1), (.04, .05, .1), (-.01, .08, .05)]), 14), .009); return f
    return bt_once("hatch", make)

# ================================================================ the smaller boats
def bt_hungpole(k, foot, high, reach, yaw=0., r=.016, lamp=None, seed=0, size=1.):
    """A bent cane with a lantern on its end; returns where the lamp hangs."""
    foot = np.asarray(foot, float); d = np.array((math.cos(yaw), math.sin(yaw), 0.)); P = bend_(np.array([foot, foot + UP * high * .6 + d * .01, foot + UP * high * .93 + d * reach * .2, foot + UP * high + d * reach * .62, foot + UP * (high - .05) + d * reach]), 15); bt_bamboo(k, P, r, r * .65); lamp and add(k, lamp, P[-1] - (0, 0, .015), yaw + .3, size, seed); return P[-1]
def bt_sculler(k, sh, x, z, e=-1, blade=2.9, loom=1.6, yaw=.1, dip=-.3, at=.55, deck=None):
    """A sculling oar on its iron pin at the stern, with the rope that holds its handle down to the deck."""
    y = e * float(sh.rail(x)[0]) * at; f = Works(5); bt_oar(f, blade, loom); k.put(f, (x, y, z + .07), yaw, 1., dip); k.pole((x, y, z - .05), (x, y, z + .1), .018, IRON, .01, 8, kind="metal"); c, s_ = math.cos(dip), -math.sin(dip); a = loom - .35; h = np.array((x + (a * c - .25 * s_) * math.cos(yaw), y + a * c * math.sin(yaw), z + .07 + a * s_ + .25 * c)); g = np.array((h[0] - .05, h[1] + .03, deck)); bt_rope(k, [h, (h + g) / 2 + (.02, 0, 0), g], .008); bt_knot(k, h, .035, .007); ring(k, g, .03, .006, IRON, 10, "metal", tilt=1.57)
@prop
def bt_trap(k, r):
    """A bamboo fish trap: a slatted barrel with a funnel for a mouth, lying along x."""
    L = .62; x = np.linspace(-L / 2, L / 2, 9); R = .15 - .03 * (2 * x / L) ** 2; a = np.arange(16) / 16 * math.tau
    for q in a: k.path(np.stack([x, R * np.cos(q), .15 + R * np.sin(q)], -1), .0045, BT_CANE, 4, kind="split")
    for i in (0, 2, 4, 6, 8): bt_hoop(k, (0, 0, 0), .001, .001) if False else ring(k, (x[i], 0, .15), R[i] + .004, .006, "#8f7440", 18, "split", tilt=math.pi / 2)
    [k.path([(L / 2, .118 * math.cos(q), .15 + .118 * math.sin(q)), (L / 2 - .1, .07 * math.cos(q + .2), .15 + .07 * math.sin(q + .2)), (L / 2 - .21, .03 * math.cos(q + .4), .15 + .03 * math.sin(q + .4))], .0035, BT_CANE, 4, kind="split") for q in a[::2]]; k.turned([(0, 0), (.12, 0)], (0, 0, 0), BT_CANE, 12, kind="split") if False else k.box((-L / 2, 0, .15), (.012, .2, .2), "#7a5a34", kind="wood"); bt_rope(k, [(-.1, .06, .29), (0, .1, .33), (.12, .06, .29)], .006)
def bt_blooms(tint, head="ball", leaf="#4c6b34", n=26, high=.42):
    """A pail of cut flowers standing in water: ball (chrysanthemum), spike (iris), spray (small blossom on twigs)."""
    def make(k, r):
        bt_tub(k, (0, 0, 0), .13, .16, .24, 14, "#8a623a", fill=(.8, "#20302c")); q = strew(r, n, .11); tip = np.column_stack([q * r.uniform(1.4, 2.5, (n, 1)), high * r.uniform(.8, 1.25, n) + .1 * (1 - np.linalg.norm(q, axis=1) / .11)]); [k.path(bend_(np.array([(*a * .6, .1), (*(a * .9), .28), b]), 6), .0032, "#5b7a3a", 4, kind="leaf") for a, b in zip(q, tip)]; T = np.array(C_(tint))
        if head == "ball":
            for j in range(3): m = (16, 12, 7)[j]; a = np.arange(m) / m * math.tau + j * .3; el = (.05, .55, 1.05)[j]; l = (.05, .043, .032)[j]; V = np.stack([(0 * a, 0 * a, 0 * a), (np.cos(a - .16) * math.cos(el) * l * .7, np.sin(a - .16) * math.cos(el) * l * .7, 0 * a + math.sin(el) * l * .7), (np.cos(a) * math.cos(el) * l, np.sin(a) * math.cos(el) * l, 0 * a + math.sin(el) * l + .008), (np.cos(a + .16) * math.cos(el) * l * .7, np.sin(a + .16) * math.cos(el) * l * .7, 0 * a + math.sin(el) * l * .7)], 1).transpose(2, 1, 0).reshape(-1, 3); k.stamp(V, np.arange(m * 4).reshape(m, 4), tip, r.uniform(.8, 1.25, n), T * r.uniform(.6, 1.35, (n, 1)) * (1, .85, .7)[j], r.uniform(0, 6, n), r.normal(0, .5, n), r.normal(0, .5, n), "leaf", False)
        elif head == "spike": [k.sheet(np.stack([b + UP * (z * .035) + np.stack([np.cos(a) * w, np.sin(a) * w, 0 * a + h], -1) for w, h in ((.004, .0), (.03, .02), (.042, -.01), (.045, -.035))]), np.array([T * .7, T, T * 1.3, np.array(C_("#e9d9f0")) if z else T * 1.4]).repeat(7, 0), 0., False, "leaf") for b in tip for z in (0, 1.2) for a in (np.linspace(0, math.tau, 7) + z,)]
        else: m = 13; C = np.repeat(tip, m, 0) + r.normal(0, 1, (n * m, 3)) * (.035, .035, .06); a = np.arange(5) / 5 * math.tau; V = np.concatenate([np.stack([(0, 0, 0), (math.cos(b - .4) * .7, math.sin(b - .4) * .7, .15), (math.cos(b), math.sin(b), .3), (math.cos(b + .4) * .7, math.sin(b + .4) * .7, .15)]) for b in a]); k.stamp(V, np.arange(20).reshape(5, 4), C, .015 * r.uniform(.7, 1.3, n * m), T * r.uniform(.6, 1.3, (n * m, 1)), r.uniform(0, 6, n * m), r.normal(0, .8, n * m), r.normal(0, .8, n * m), "leaf", False)
        m = n * 3; i = r.integers(0, n, m); f = r.uniform(.35, .9, m)[:, None]; C = np.column_stack([q[i] * .8, np.full(m, .2)]) * (1 - f) + tip[i] * f; a = r.uniform(0, 6.3, m); D = np.stack([np.cos(a), np.sin(a), r.uniform(-.1, .7, m)], -1); Q = leaves_(C, D, ball(m, r) + UP, (.26 if head == "spike" else .09) * r.uniform(.7, 1.3, m), .02 if head == "spike" else .035); k._add(Q, np.array([(0, 1, 2, 3)]), np.array(C_(leaf)) * r.uniform(.5, 1.5, (m, 1)), 0., False, kind="leaf")
    return make
KIT.update(bt_mums=bt_blooms("#e3a21c"), bt_mumswhite=bt_blooms("#e6e0d0"), bt_mumsred=bt_blooms("#9c2430"), bt_irises=bt_blooms("#4b3a9c", "spike", "#4f7a44", 15, .5), bt_sprays=bt_blooms("#e59ab0", "spray", "#5a6b3a", 14, .6), bt_bellflowers=bt_blooms("#5a62c0", "spray", "#4c6b34", 16, .45))
@prop
def bt_fruit(k, r):
    """A woven tray heaped with persimmons, leaves still on them."""
    weave(k, (0, 0, 0), [(.2, 0), (.27, .05), (.29, .11)], BT_CANE, 5, 26); n = 34; q = strew(r, n, .22); z = .07 + .1 * (1 - (np.hypot(*q.T) / .24) ** 2); k.blob(np.column_stack([q, z]), np.array((.085, .085, .066)) * r.uniform(.88, 1.12, (n, 1)), np.array(C_("#d9601a")) * r.uniform(.7, 1.25, (n, 1)), r.uniform(0, 6, n), r.normal(0, .3, n), r.normal(0, .3, n)); a = np.tile(np.arange(4) * 1.571, n) + np.repeat(r.uniform(0, 1, n), 4); C = np.repeat(np.column_stack([q, z + .031]), 4, 0); k._add(leaves_(C, np.stack([np.cos(a), np.sin(a), 0 * a - .2], -1), np.tile(UP, (n * 4, 1)), .03, .022), np.array([(0, 1, 2, 3)]), "#5a6b34", 0., False, kind="leaf")
def bt_load(k, sh, what, r, x0, x1, z):
    """What a skiff carries between x0 and x1."""
    if what == "flowers": z = z + .26; bt_bars(k, [(x0 + .06, b, z - .02) for b in np.arange(-.6, .61, .2)], [(x1 - .06, b, z - .02) for b in np.arange(-.6, .61, .2)], .185, .025, BT_DECK, kind="deck")
    y = lambda x: float(sh.half(x, z)) - .06
    if what == "traps":
        for i in range(6): x = x0 + .3 + (i % 3) * .42; add(k, "bt_trap", (x, -.16 + .05 * (i % 2) + (.0 if i < 3 else .12), z + (0 if i < 3 else .27)), 1.35 + r.normal(0, .12), 1., i % 3)
        add(k, "bt_basketiwashi", (x1 - .5, -.1, z), 1., .9); bt_heap(k, .75, .7, .24, 4, seed=3, floats=6) if False else k.put(bt_once("small heap", lambda: (lambda f: (bt_heap(f, .8, .75, .26, 4, seed=3, floats=6), f)[1])(Works(8))), (x0 + 1.75, .05, z)); add(k, "bt_pailsaba", (x1 - .95, .32, z), .4); bt_rod(k, (x0 - .7, .42, z + .45), (.9, .12, .42), 3.6, .014, seed=1)
    elif what == "market":
        goods = ("bt_fruit", "mandarins", "cabbages", "radishes", "aubergines", "bt_fruit", "persimmons", "chestnuts"); n = int((x1 - x0) / .56)
        for i in range(n):
            for e in (1, -1): x = x0 + .3 + i * .56; add(k, goods[(i * 2 + (e > 0)) % len(goods)], (x, e * (min(y(x), .75) - .27), z + .1), r.uniform(0, 6), .95, i % 3)
        bt_bars(k, [(x0 + .05, e * .3, z + .05) for e in (1.6, .6, -.6, -1.6)], [(x1 - .1, e * .3, z + .05) for e in (1.6, .6, -.6, -1.6)], .2, .03, BT_DECK, kind="deck"); f = Works(1); add(f, "parasol", (0, 0, 0)); k.put(f, (x0 + .1, -.05, z), .3, .72, .05); add(k, "bt_cushion", (x0 - .32, .05, z + .3), .2)
    elif what == "wood":
        for j in range(4): n = 4 - j // 2; [add(k, "bt_firewood", (x0 + .32 + i * .52 + .1 * (j % 2), e * (.32 - .03 * j), z + .235 * j), math.pi / 2 + r.normal(0, .05), 1.04, i % 3) for i in range(n) for e in (1, -1)]
        bt_rope(k, [(x0 + .8, -.72, z + .1), (x0 + .82, -.5, z + .8), (x0 + .84, 0, z + 1.0), (x0 + .82, .5, z + .8), (x0 + .8, .72, z + .1)], .01); add(k, "bt_waterjar", (x1 - .3, .1, z), 1., .8)
    else:
        c = ("bt_mums", "bt_sprays", "bt_irises", "bt_mumswhite", "bt_bellflowers", "bt_mumsred"); n = int((x1 - x0) / .33); q = [(x0 + .2 + i * .33, (j - 1.5) * .34) for i in range(n) for j in range(4)]; q = [(a, b) for a, b in q if abs(b) < y(a) - .12]; [add(k, c[int(r.integers(6))], (a + r.normal(0, .015), b + r.normal(0, .015), z), r.uniform(0, 6), r.uniform(.95, 1.12), i % 3) for i, (a, b) in enumerate(q)]
def sampan(name, seed=0, lamp=True, load=None):
    """A 7.4 m skiff sculled from the stern. load: traps, market, wood or flowers (chosen by the seed if not given)."""
    k = Works(seed + 21); r = k.r; sh = bt_shape(7.4, 1.78, .78); what = load or ("traps", "market", "wood", "flowers")[seed % 4]; fore = lambda x: .54 + (np.asarray(x) - 1.75) * .2; tint = ("#54402f", "#4a3a2c", "#5c4a38", "#44372c")[seed % 4]
    P = bt_shell_of(k, sh, (-2.15, 1.75), ((-2.1, 1.7, .08),), ((-3.2, -2.2, .34), (1.8, 3.3, fore)), (-1.6, -1.1, -.6, 0, .6, 1.2), None, tint, .45, (.1, .23), dict(t=.027, nails=.2, lap=.022, stud=(.045, .03, .003)), (.1, .04), (.13, .09, .09), (BT_PALE, "#7c2a1e", "#6d5238", "#2f4a4a")[seed % 4], (BT_BRASS, "#1d1512", "#8a5a3a", "#1d1512")[seed % 4]); bt_wall(k, sh, -2.15, .08, .33, wide=.14, t=.022); bt_wall(k, sh, 1.75, .08, .54, wide=.14, t=.022); z = bt_transom(k, sh, -3.18, -3.34, tint, .032, past=.14, size=(.14, .1)); bt_sculler(k, sh, -3.34, z, -1, 2.8, 1.55, .08, -.3, .55, .36)
    bt_load(k, sh, what, r, -1.95, 1.65, .085); bt_coil(k, (2.35, .02, float(fore(2.35)) + .006), .15, 5, 2, .01, tail=[(.25, .12, .05), (.5, .06, .1), (.72, .02, .15)], seed=seed); add(k, "bt_bailer", (-2.6, .3, .345), 2., .8); add(k, "bt_sandals", (-2.75, -.3, .345), .5) if seed % 2 else add(k, "bt_kasa", (-2.7, .28, .53), 0.)
    for x, e in ((2.3, 1), (2.3, -1), (-2.7, 1), (-2.7, -1)): p = sh.edge(x, e, -.045, 0); bt_bars(k, [p - (0, 0, .2)], [p + (0, 0, .17)], .05, .05, BT_DARK)
    bt_lash(k, sh.edge(2.3, -1, -.045, .09), (0, 0, 1), .034, 4, .009); [add(k, "bt_fender", sh.edge(x, e, .09, -.02), x, .8) for e in (1, -1) for x in (-1.6, 1.2)]; c = P[len(P) - 6]; f = Works(4); add(f, "bt_charm", (0, 0, 0)); k.put(f, c, 0., .78, .62) if seed % 3 == 0 else bt_lash(k, c, (.7, 0, .7), .1, 5, .011)
    h = bt_hungpole(k, sh.edge(1.95, 1, -.12, -.3), 1.75, .55, .35, .014, "bt_lamp_red" if lamp else "bt_lamp_off", seed); [bt_lash(k, sh.edge(1.95, 1, -.12, z), (0, 0, 1), .017, 4, .005) for z in (-.05, .04)]; o = bt_rock(bt_afloat(k.done(name)), seed + 3, .015, .008)
    if lamp: bt_lampglow(o, tuple(h - (0, 0, .66)), 34., "#ff9a4c")
    return o
def bt_floatlamp(tint="#ffb45e", ink="", w=.2, h=.26, glow=1.75, core="#ffe2a0"):
    """A paper lamp on a wooden float, ready to be set on the water; its foot is at z = 0."""
    def make(k, r):
        bt_bars(k, [(-w * .72, q * w * .42, .012) for q in (-1, 1)], [(w * .72, q * w * .42, .012) for q in (-1, 1)], w * .8, .024, "#a9814f"); m = 5; v = np.linspace(0, 1, m)[:, None]; f = np.exp(-((v - .3) / .4) ** 2)
        for i in range(4): a = i * math.pi / 2; d, e = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)); u = np.linspace(-1, 1, 7)[None]; P = d * (w * .46 + .004 * np.sin(v * 5 + i))[..., None] + e * (u * w * .46)[..., None] + UP * (.03 + v * h)[..., None]; g = f * (1 - .45 * np.abs(u) ** 2); T = np.array(C_(tint)) * (.35 + .5 * g)[..., None] + np.array(C_(core)) * (g ** 2.2 * .35)[..., None]; k.sheet(P, T.reshape(-1, 3), glow, True, "paper", np.full((m, 7), .6))
        c = [(a * w * .46, b * w * .46) for a in (-1, 1) for b in (-1, 1)]; k.pole([(*q, .02) for q in c], [(*q, h + .045) for q in c], .005, "#6b4a2c", m=4, kind="wood"); q = [(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]; [k.pole([(a * w * .465, b * w * .465, z) for a, b in q[:-1]], [(a * w * .465, b * w * .465, z) for a, b in q[1:]], .004, "#6b4a2c", m=4, kind="wood") for z in (.034, h + .03)]
        if ink: bt_write(k, ink, (0, -w * .466 - .0045, .03 + h * (.5 + .22 * (len(ink) > 1))), h * (.6 if len(ink) == 1 else .4), "#1a0f0c", 0., "glaze")
    return make
def bt_lotuslamp(k, r):
    """A paper lotus with a flame in it."""
    for j, (n, R, H, e) in enumerate(((9, .15, .05, .2), (8, .115, .1, .75), (6, .07, .13, 1.15))):
        for i in range(n): a = (i + .5 * (j % 2)) / n * math.tau; v = np.linspace(0, 1, 6)[:, None]; u = np.linspace(-1, 1, 5)[None]; w = R * .5 * np.sin(np.clip(v * .92 + .06, 0, 1) * math.pi) ** .7; q = R * (.25 + .75 * v * math.cos(e * v[-1, 0] * .5)); z = .02 + H * v ** 1.4 + .03 * u ** 2 * v; P = np.stack([math.cos(a) * q - math.sin(a) * u * w, math.sin(a) * q + math.cos(a) * u * w, np.broadcast_to(z, (6, 5))], -1); T = np.array(C_("#ff8fae")) * (.25 + .9 * v)[..., None] * np.ones((1, 5, 1)) * .55 + np.array(C_("#ffd9a0")) * ((1 - v) ** 2 * .5)[..., None]; k.sheet(P, T.reshape(-1, 3), 1.7, True, "paper", np.full((6, 5), .6))
    k.turned([(0, .012), (.09, .012), (.09, 0), (0, 0)], (0, 0, 0), "#54702f", 12, kind="leaf"); k.blob((0, 0, .075), (.022, .022, .05), "#ffe6a8", kind="paper", glow=14.)
KIT.update(bt_float1=bt_floatlamp("#ff9330", "祈"), bt_float2=bt_floatlamp("#ffb964", "", .17, .22), bt_float3=bt_floatlamp("#ff5a2e", "風", .19, .24), bt_float4=bt_floatlamp("#ff7f92", "", .18, .23, 1.5), bt_float5=bt_floatlamp("#86cdb0", "水", .18, .25, 1.2, "#e8f5c0"), bt_float6=bt_floatlamp("#ffa648", "平安", .2, .31), bt_lotuslamp=bt_lotuslamp)
BT_FLOATS = ("bt_float1", "bt_float2", "bt_float6", "bt_float3", "bt_lotuslamp", "bt_float4", "bt_float2", "bt_float5")
def bt_apart(P, gap):
    """Keeps only those points that stand clear of the ones before them."""
    out = []
    for p in np.asarray(P, float): (out.append(p) if all(np.hypot(*(p[:2] - q[:2])) > gap for q in out) else None)
    return out
def bt_garland(k, P, names, gap=.4, size=.5, tilt=.06):
    """Small lanterns along a cord; returns where they hang."""
    P = np.asarray(P, float); bt_rope(k, P, .0055, ROPE, 1.8); X, D, u = bt_along(P, gap, gap * .5); [add(k, names[i % len(names)], x, k.r.uniform(0, 6), size, 0, k.r.normal(0, tilt), k.r.normal(0, tilt)) for i, x in enumerate(X)]; return X
def lanternboat(name, seed=0, adrift=26):
    """A 6.4 m boat heaped with paper lanterns ready to be set on the river, under two bamboo arches of small lamps; adrift of them already float beside it."""
    k = Works(seed + 31); r = k.r; sh = bt_shape(6.4, 1.7, .74); fore = lambda x: .5 + (np.asarray(x) - 1.6) * .2
    P = bt_shell_of(k, sh, (-1.9, 1.55), ((-1.85, 1.5, .08),), ((-2.76, -1.95, .3), (1.6, 2.86, fore)), (-1.3, -.7, -.1, .5, 1.1), None, "#3a2c24", .4, (.09, .21), dict(t=.025, nails=.19, lap=.02, stud=(.042, .028, .003)), (.09, .04), (.12, .085, .08), "#8e2a1e"); bt_wall(k, sh, -1.9, .08, .3, wide=.13, t=.02); bt_wall(k, sh, 1.55, .08, .5, wide=.13, t=.02); z = bt_transom(k, sh, -2.74, -2.88, "#3a2c24", .03, past=.12, size=(.13, .09)); bt_sculler(k, sh, -2.88, z, -1, 2.5, 1.4, .08, -.3, .55, .32)
    for lay, (zz, ex) in enumerate(((.1, .0), (.42, .16), (.72, .4))):          # rows of lamps on boards, stepped back towards the middle
        if lay: bt_bars(k, [(-1.7 + ex, y, zz - .02) for y in (-.32, 0, .32)], [(1.45 - ex, y, zz - .02) for y in (-.32, 0, .32)], .3, .02, "#8a623a"); bt_bars(k, [(x, e * .42, .1) for x in np.linspace(-1.4 + ex, 1.2 - ex, 4) for e in (1, -1)], [(x, e * .42, zz - .03) for x in np.linspace(-1.4 + ex, 1.2 - ex, 4) for e in (1, -1)], .03, .03, BT_DARK)
        for x in np.arange(-1.62 + ex, 1.42 - ex, .285): q = float(sh.half(x, zz + .05)) - .16 if not lay else .5 - .12 * lay; ys = np.arange(-q, q + .01, max(.25, 2 * q / max(1, int(2 * q / .27)))); [add(k, BT_FLOATS[int(r.integers(8))], (x + r.normal(0, .012), y + r.normal(0, .012), zz), r.normal(0, .15), r.uniform(.92, 1.08), 0, r.normal(0, .02), r.normal(0, .02)) for y in ys]
    [add(k, BT_FLOATS[int(r.integers(8))], (2.0 + .3 * i, y, float(fore(2.0 + .3 * i)) + .005), r.uniform(0, 6), .95) for i, y in ((0, .2), (0, -.16), (1, .02), (2, .0))]; add(k, "bt_firewood", (-2.35, .3, .305), .2, .5) if False else add(k, "bt_ladle", (-2.4, .32, .31), 1.); S_ = bt_arch(sh, 1.55, .9)
    for x, w in ((-1.85, .0), (1.5, .02)): A = S_(np.full(19, x), np.linspace(-1, 1, 19)); A[[0, -1], 2] -= .1; bt_bamboo(k, A, .015, .012); [k.pole(A[i], A[i] + r.normal(0, .09, (5, 3)) + (0, 0, .07), .0025, "#5f7f36", .001, 3, kind="leaf") for i in range(3, 17, 2)]; m = 260; i = r.integers(4, 15, m); C = A[i] + r.normal(0, .1, (m, 3)); k._add(leaves_(C, ball(m, r) - (0, 0, .7), ball(m, r), .15 * r.uniform(.6, 1.2, m), .021), np.array([(0, 1, 2, 3)]), np.array(C_("#6d8f3a")) * r.uniform(.5, 1.4, (m, 1)), 0., False, kind="leaf")
    g = np.concatenate([bt_garland(k, sag(S_(-1.85, s), S_(1.5, s), d, 40), ("bt_lamp_red", "bt_lamp_white"), .42, .42) for s, d in ((-.42, .16), (.42, .16), (0., .1))]); h = bt_hungpole(k, sh.edge(-2.5, 1, -.1, -.2), 1.7, .4, 2.6, .014, "bt_lamp_name", seed, .8); add(k, "bt_charm", P[len(P) - 6], 0., .7, 0, .62); k.put(Works(1), P[0]) if False else None
    if adrift: q = np.stack([r.uniform(-4.2, 4.6, adrift * 4), r.uniform(-3.4, 3.4, adrift * 4)], 1); q = q[np.abs(q[:, 1]) > float(sh.rail(0.)[0]) + .3 + .35 * r.random(len(q))]; q = np.array(bt_apart(q, .5))[:adrift]; f = Works(seed + 5); [add(f, BT_FLOATS[int(r.integers(8))], (*v, .0), r.uniform(0, 6), r.uniform(.95, 1.15), 0, r.normal(0, .04), r.normal(0, .04)) for v in q]
    o = bt_rock(bt_afloat(k.done(name)), seed + 5, .013, .007)
    if adrift: a = bt_child(o, bt_afloat(f.done(name + " adrift"))); [bt_lampglow(o, (*v, .42), 2.6, "#ff9a4c", .1) for v in q[::5]]
    [bt_lampglow(o, p, w, "#ffa552", .25) for p, w in (((-.9, 0, 1.3), 26.), ((.7, 0, 1.3), 26.), ((-1., -1.15, .55), 11.), ((.9, -1.1, .55), 11.), ((-1., 1.15, .55), 11.), ((.9, 1.1, .55), 11.))]; return o

# ================================================================ boats that carry: ferry, barge, raft
def bt_awning(k, X, half, z, sag_=.06, tint="#d9cfb4", stripe="#27426b", over=.35, valance=.2, seed=0):
    """A striped cotton awning over cross bars at X: it hangs a little between them and ends in a scalloped edge."""
    r = np.random.default_rng(seed); x = np.linspace(X[0] - .12, X[-1] + .12, 57); y = np.linspace(-half - over * .5, half + over * .5, 43); gx = np.abs(((x[:, None] - np.asarray(X)[None])).min(1) if False else np.abs(x[:, None] - np.asarray(X)[None]).min(1)); g = (np.diff(X).mean() / 2); d = np.minimum(gx / g, 1.)[:, None]; u = y[None] / half; Z = z + .16 * (1 - np.abs(u) ** 1.8) - sag_ * (1 - (1 - d) ** 2) * (1 - .4 * u ** 2) + .012 * np.asarray(fbm2(x[:, None] * 3, y[None] * 3, 3, seed)); P = np.stack(np.broadcast_arrays(x[:, None], y[None], Z), -1); band = ((np.arange(57) // 4) % 2).astype(bool); C = np.where(band[:, None, None], np.array(C_(stripe)), np.array(C_(tint))) * np.ones((57, 43, 1)); k.sheet(P, C.reshape(-1, 3), 0., True, "sail"); xx = np.linspace(x[0], x[-1], 141)
    for e, j in ((1, -1), (-1, 0)):
        q = np.linspace(0, 1, 6)[:, None]; E_ = np.column_stack([xx, np.full(141, P[0, j, 1]), np.interp(xx, x, P[:, j, 2])]); s = np.abs(((xx - x[0]) / .24) % 1 - .5) * 2; drop = valance * (.62 + .38 * np.sqrt(np.maximum(1 - s ** 2, 0))); w = .02 * np.sin(xx * 9 + e) * q; V = E_[None] - UP * (q * drop[None])[..., None] + np.array((0, e, 0)) * (w + .012 * q)[..., None]; b = ((np.floor((xx - x[0]) / .24)).astype(int) % 2).astype(bool); C = np.where(b[None, :, None], np.array(C_(stripe)), np.array(C_(tint))) * np.ones((6, 141, 1)); C[-1] = np.array(C_("#8e2a1e")); k.sheet(V[:, ::e], C[:, ::e].reshape(-1, 3), 0., True, "sail"); bt_rope(k, E_[::4] + (0, 0, .004), .006, ROPE, 1.8)
def bt_wrapped(tint="#6b2a4a", mark="#d9c9a0"):
    """A bundle tied up in a square of cloth."""
    def make(k, r):
        n = 25; u = np.linspace(-1, 1, n); X, Y = np.meshgrid(u, u, indexing="ij"); f = np.maximum(np.abs(X), np.abs(Y)); e = np.maximum(1 - f ** 5, 0); z = .2 * e ** .38 * (1 + .16 * (1 - f)) + .012 * np.asarray(fbm2(X * 3, Y * 3, 3, 1)); T = np.where(((np.sin(X * 14) * np.sin(Y * 14)) > .62)[..., None], np.array(C_(mark)), np.array(C_(tint))); k.sheet(np.stack([X * .19 * (1 - .1 * (1 - e)), Y * .15 * (1 - .1 * (1 - e)), z], -1)[:, ::-1], T[:, ::-1].reshape(-1, 3), 0., True, "cloth")
        for a in (.8, 2.35, 3.95, 5.5): q = np.linspace(0, 1, 8)[:, None]; w = np.linspace(-1, 1, 5)[None]; d, s_ = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)); L = .12 if a < 3 else .2; b = .03 + .035 * np.sin(q * 2.6); k.sheet(np.array((0, 0, .225)) + d * (q * L)[..., None] + s_ * (w * b)[..., None] + UP * (.05 * np.sin(q * 3.) - .05 * q ** 2 + .01 * w ** 2)[..., None], tint, 0., True, "cloth")
        bt_pad(k, (0, 0, .235), (.07, .06, .05), tint, .3)
    return make
KIT.update(bt_bundle1=bt_wrapped(), bt_bundle2=bt_wrapped("#1f4a6b", "#c7cdbf"), bt_bundle3=bt_wrapped("#3d5a34", "#d9c98a"))
@prop
def bt_umbrella(k, r):
    """An oiled-paper umbrella, folded, lying along x."""
    a = np.linspace(0, math.tau, 33); p = np.array([(-.02, .012), (.05, .034), (.35, .03), (.58, .02), (.62, .012)]); R = p[:, 1:] * (1 + .22 * (np.arange(33) % 2)); T = np.where(((p[:, 0] > .3) & (p[:, 0] < .5))[:, None, None], np.array(C_("#e3d6b4")), np.array(C_("#8e2219"))) * np.ones((5, 33, 1)); k.sheet(np.stack([np.repeat(p[:, :1], 33, 1), R * np.cos(a), .036 + R * np.sin(a)], -1), T.reshape(-1, 3), 0., False, "cloth"); bt_bamboo(k, [(-.05, 0, .036), (.86, 0, .036)], .009, .008); bt_lash(k, (.8, 0, .036), (1, 0, 0), .009, 9, .004, "#2a1a14")
@prop
def bt_potted(k, r):
    """A young maple in a glazed pot, going home from market."""
    k.turned([(0, 0), (.1, 0), (.13, .05), (.145, .16), (.155, .17), (.155, .185), (.135, .185), (.13, .15), (0, .15)], (0, 0, 0), "#2f4f63", 20, kind="glaze"); P = bend_(np.array([(0, 0, .14), (.03, .01, .3), (-.03, .03, .46), (.02, 0, .66)]), 12); k.tube(P, np.linspace(.014, .004, 12), "#5a4636", 7, .12, 4.); tips = []
    for i in range(16): b = P[r.integers(4, 12)]; a = i * 2.4; L = r.uniform(.1, .22); e = b + np.array((math.cos(a) * L, math.sin(a) * L, r.uniform(.02, .12))); k.pole(b, e, .003, "#5a4636", .0015, 4, kind="bark"); tips += [b + (e - b) * f for f in (.5, .75, 1.)]
    C = np.repeat(np.array(tips), 7, 0) + r.normal(0, .035, (len(tips) * 7, 3)); n = len(C); a = r.uniform(0, 6.3, n); k._add(leaves_(C, np.stack([np.cos(a), np.sin(a), r.uniform(-.5, .1, n)], -1), ball(n, r) * .5 + UP, .05 * r.uniform(.7, 1.3, n), .034), np.array([(0, 1, 2, 3)]), np.array(C_("#c23a16")) * r.uniform(.5, 1.5, (n, 1)) * (1, r.uniform(.6, 2.2), 1), 0., False, kind="leaf")
def ferry(name, seed=0, lit=True):
    """A ten-metre flat river ferry: benches down both sides under a striped awning, a bell, a fare box, a lamp at each corner, luggage left on the seats."""
    k = Works(seed + 41); r = k.r; sh = bt_shape(10.4, 3.1, .82, "flat"); fl = .12; lamp = "bt_lamp_boat" if lit else "bt_lamp_off"
    bt_shell_of(k, sh, (-3.3, 3.1), ((-3.25, -.1, fl), (-.08, 3.05, fl)), ((-4.75, -3.35, .36), (3.15, 5.0, lambda x: .42 + (np.asarray(x) - 3.1) * .1)), (-2.6, -1.7, -.8, .2, 1.1, 2.), "#3f5a58", "#4d3b2c", skin=dict(joints=((.3, .7), (.52,), (.38, .77)))); [bt_wall(k, sh, x, fl, z) for x, z in ((-3.3, .34), (3.1, .4))]; z = bt_transom(k, sh, -4.72, -4.9); bt_sculler(k, sh, -4.9, z, -1, 3.4, 1.9, .06, -.3, .5, .38)
    X = (-2.95, -1.5, 0., 1.5, 2.9); h = 2.12
    for x in X:
        y, zr = sh.rail(x); y = float(y) - .07; bt_bars(k, [(x, e * y, .3) for e in (1, -1)], [(x, e * (y - .02), h) for e in (1, -1)], .07, .07, BT_DARK, (1, 0, 0)); bt_bar(k, [(x, -y - .18, h - .02), (x, 0, h + .13), (x, y + .18, h - .02)], .06, .07, BT_DARK); [bt_bars(k, [(x, e * (y - .02), h - .36)], [(x, e * (y - .32), h + .03)], .04, .05, BT_DARK, (1, 0, 0)) for e in (1, -1)]; [bt_lash(k, (x, e * (y - .02), h - .06), (0, 0, 1), .052, 4, .007) for e in (1, -1)]
    y = float(sh.rail(0.)[0]) - .08; [bt_bar(k, [(-3.35, e * (y - .03), h + .06), (0, e * (y - .01), h + .06), (3.3, e * (y - .05), h + .06)], .06, .06, BT_DARK) for e in (1, -1)]; bt_awning(k, X, y, h + .1, seed=seed)
    for e in (1, -1):
        X_ = np.linspace(-2.9, 2.85, 12); yo = sh.half(X_, .5) - .07; [bt_plank(k, np.column_stack([X_, e * (yo - a), 0 * X_ + .5]), np.column_stack([X_, e * (yo - b), 0 * X_ + .5]), UP, .03, BT_PALE, kind="deck") for a, b in ((.0, .2), (.206, .4))]; [bt_bars(k, [(x, e * (float(sh.half(x, .5)) - .42), fl)], [(x, e * (float(sh.half(x, .5)) - .42), .48)], .05, .05, BT_DARK, (1, 0, 0)) for x in (-2.8, -1.4, 0, 1.4, 2.75)]; bt_bar(k, [(-2.95, e * (float(sh.half(-2.9, .4)) - .42), .44), (0, e * (float(sh.half(0, .4)) - .42), .44), (2.9, e * (float(sh.half(2.9, .4)) - .42), .44)], .03, .07, BT_DARK)
        for x in (-2.2, -.7, .8, 2.1): (add(k, "bt_cushion", (x + r.normal(0, .06), e * (float(sh.half(x, .5)) - .27), .5), r.normal(0, .12), .82) if r.random() < .75 else None)
    put_ = lambda n, x, e, a=0., s=1.: add(k, n, (x, e * (float(sh.half(x, .5)) - .26), .505), a, s, int(r.integers(3))); put_("bt_bundle1", -1.35, -1, .3); put_("bt_bundle2", 1.5, 1, 1.2); put_("bt_umbrella", .1, -1, .12); put_("bt_potted", 2.6, -1, .4); put_("bt_kasa", -.1, 1) if False else add(k, "bt_kasa", (.15, float(sh.half(.15, .5)) - .25, .69), .4); put_("bt_bundle3", -2.45, 1, 2.)
    add(k, "bt_sandals", (-.75, -.62, fl + .002), 1.3); add(k, "bt_waterjar", (2.6, .35, fl), .5); bt_coil(k, (3.75, .3, .5), .2, 6, 2, .013, tail=[(.3, .16, .02), (.55, -.05, .04), (.8, .02, .07)], seed=seed); k.box((-2.95, .0, .5), (.22, .3, .22), "#6b2318", kind="lacquer"); k.box((-2.95, 0, .28), (.06, .06, .3), BT_DARK, kind="wood"); k.box((-2.95, 0, .612), (.02, .13, .005), "#0c0806", kind="wood"); bt_write(k, "賽", (-2.95, -.153, .5), .12, "#d8b25a", 0., "metal")
    bt_bars(k, [(3.3, -.55, 1.62)], [(3.3, .55, 1.62)], .05, .3, "#241812", (0, 0, 1), kind="lacquer"); bt_bars(k, [(3.3, -.6, 1.79), (3.3, -.6, 1.45)], [(3.3, .6, 1.79), (3.3, .6, 1.45)], .07, .035, "#7a2018", kind="lacquer"); bt_write(k, "渡し舟", (3.329, 0, 1.62), .2, "#e0c27a", math.pi / 2, "metal", down=False, gap=1.35); [bt_rope(k, [(3.3, e * .5, 1.8), (3.1, e * .5, h + .04)], .007) for e in (1, -1)]
    b = np.array((3.02, -1.02, h - .12)); k.turned([(.0, .02), (.03, .02), (.055, -.01), (.07, -.1), (.082, -.15), (.074, -.15), (.06, -.1), (0, -.02)], b, "#7d6a3a", 18, kind="metal"); bt_rope(k, [b + UP * .12, b + UP * .02], .006); k.pole(b - UP * .04, b - UP * .16, .008, BT_DARK, m=6); bt_rope(k, [b - UP * .15, b - (0, 0, .42)], .006, "#8e2219", frayed=.06)
    [bt_bamboo(k, [(-3.4, e * (y + .12 + .05 * j), h - .3 + .05 * j), (2.9, e * (y + .1 + .05 * j), h - .32 + .05 * j)], .02, .016) for e, j in ((1, 0), (1, 1))]; [bt_rope(k, [(x, y + .05, h - .05), (x, y + .2, h - .38), (x, y + .02, h - .2)], .008) for x in (-2.95, 0., 2.9)]; f = Works(3); bt_bars(f, [(0, -.17 + .115 * i, 0) for i in range(4)], [(2.3, -.17 + .115 * i, 0) for i in range(4)], .11, .03, BT_DECK, kind="deck"); bt_bars(f, [(x, -.22, .03) for x in np.arange(.2, 2.3, .38)], [(x, .22, .03) for x in np.arange(.2, 2.3, .38)], .035, .03, BT_PALE); k.put(f, (3.35, -.45, .5), .04, 1., -.09)
    L = [np.array((x, e * (y + .3), h - .06)) for x in (-2.95, 2.9) for e in (1, -1)]; [(k.path([p + (0, -e * .3, .1), p + (0, 0, .05), p], .009, IRON, 6, kind="metal"), add(k, lamp, p, .2 * i, .92)) for i, (p, e) in enumerate(zip(L, (1, -1, 1, -1)))]; [add(k, "bt_fender", sh.edge(x, e, .11, -.02), x, .95) for e in (1, -1) for x in (-3.6, -1., 1.4, 3.6)]
    for x, e in ((-4.1, 1), (-4.1, -1), (4.2, 1), (4.2, -1)): p = sh.edge(x, e, -.06, 0); bt_bars(k, [p - (0, 0, .3)], [p + (0, 0, .24)], .075, .075, BT_DARK); bt_lash(k, p + (0, 0, .12), (0, 0, 1), .048, 4, .011)
    o = bt_rock(bt_afloat(k.done(name)), seed + 7, .014, .005)
    if lit: [bt_lampglow(o, tuple(p - (0, 0, .62)), 30.) for p in L]; bt_lampglow(o, (0, 0, 1.75), 16.)
    return o
@prop
def bt_bale(k, r):
    """A straw bale of rice, bound with rope and closed at its ends with plaited lids; it lies along x on z = 0."""
    R, L = .2, .74; a = np.linspace(0, math.tau, 23); x = np.linspace(-L / 2, L / 2, 17); q = R * (1 - .1 * np.abs(np.sin((x + .015) / .27 * math.pi)) ** 14)[:, None] * (1 + .02 * np.asarray(fbm2(x[:, None] * 9, a[None] * 1.5, 3, int(r.integers(99))))) * np.where(np.arange(23) % 2, 1.012, .99)[None]; q[:, -1] = q[:, 0]; P = np.stack([np.repeat(x[:, None], 23, 1), q * np.cos(a), R + q * np.sin(a) * .95], -1); T = np.array(C_("#b89c5c")) * (.75 + .5 * r.random((1, 23, 1))); T[:, -1] = T[:, 0]; k.sheet(P, np.broadcast_to(T, P.shape).reshape(-1, 3), 0., True, "straw")
    for e in (1, -1): v = np.linspace(0, 1, 6)[:, None]; W = (1 - v) * R * .97 * np.where(np.arange(23) % 2, 1., .93)[None]; W[:, -1] = W[:, 0]; k.sheet(np.stack([e * (L / 2 + .025 * np.sin(v * 2.4)) + 0 * W, W * np.cos(a), R + W * np.sin(a) * .95], -1)[:, ::e], (np.array(C_("#a58a50")) * (.6 + .5 * (np.arange(6) % 2))[:, None, None] * np.ones((1, 23, 1))).reshape(-1, 3), 0., True, "straw")
    for z in (-.27, 0, .27): b = np.linspace(0, math.tau, 26); [k.path(np.stack([0 * b + z + d, (R + .006) * np.cos(b), R + (R + .006) * np.sin(b) * .95], -1), .0085, "#8f7a48", 5, kind="cord") for d in (-.011, .011)]
    k.path(np.stack([np.linspace(-.3, .3, 9), .05 * np.sin(np.linspace(0, 9, 9)), np.full(9, 2 * R * .98 + .006)], -1), .008, "#8f7a48", 5, kind="cord"); n = 26; A = np.column_stack([r.uniform(-.36, .36, n), r.uniform(-.14, .14, n), np.full(n, .39)]); k.pole(A, A + r.normal(0, .05, (n, 3)) * (1, 1, .3), .002, "#c9b070", .0006, 3, kind="straw")
def bt_drum(text, ink, belt=None):
    """A straw-wrapped sake cask with the brewer's mark, roped top and bottom."""
    def make(k, r):
        h, R = .56, .3; a = np.linspace(0, math.tau, 41); p = np.array([(.2, 0), (.27, .0), (.296, .05), (.306, .16), (.31, h / 2), (.306, h - .14), (.296, h - .05), (.26, h), (.0, h + .012)]); q = p[:, :1] * np.where(np.arange(41) % 2, 1.006, .992)[None]; T = np.array(C_("#d8ccae")) * np.ones((9, 41, 1))
        if belt: T[3:6] = np.array(C_(belt))
        k.sheet(np.stack([q * np.cos(a), q * np.sin(a), np.repeat(p[:, 1:], 41, 1)], -1), T.reshape(-1, 3), 0., True, "straw"); [bt_hoop(k, (0, 0, z), .3, .0065, "#a68d55", 2, m=60) for z in (.085, .115, h - .115, h - .085)]; n = 9; b = np.arange(n) / n * math.tau
        for i, j in ((0, 4), (1, 5), (2, 6), (3, 7), (4, 8), (5, 0), (6, 1), (7, 2), (8, 3)): k.path(bend_(np.array([(.3 * math.cos(b[i]), .3 * math.sin(b[i]), h - .09), (.27 * math.cos(b[i]), .27 * math.sin(b[i]), h + .012), (.1 * math.cos((b[i] + b[j]) / 2), .1 * math.sin((b[i] + b[j]) / 2), h + .035), (.27 * math.cos(b[j]), .27 * math.sin(b[j]), h + .012), (.3 * math.cos(b[j]), .3 * math.sin(b[j]), h - .09)]), 14), .0075, "#a68d55", 5, kind="cord")
        s = .24 / max(1, len(text) * .62); [bt_write(k, text, (0, 0, h * .5 + (len(text) - 1) * s * .56), s, ink, y, "glaze", .3125) for y in (0, math.pi)]
    return make
KIT.update(bt_cask1=bt_drum("寿", "#8e1f18"), bt_cask2=bt_drum("鶴", "#16120f", None), bt_cask3=bt_drum("松風", "#e8dcc0", "#274a63"))
@prop
def bt_tilestack(k, r):
    """Roof tiles on edge in two rows, straw between them, tied down for the voyage: about .8 long and .55 wide."""
    a = np.linspace(-.5, .5, 7); y = .13 * np.sin(a * 2.5) / math.sin(1.25); z = .035 * (1 - np.cos(a * 2.5)) * 4; o = np.stack([np.zeros(7), y, z * .5], -1); V = np.stack([o + (0, 0, 0), o + UP * .27, o + UP * .27 + (.016, 0, 0), o + (.016, 0, 0), o], 0).reshape(-1, 3); n = 26; x = np.linspace(-.38, .37, n)
    for e in (1, -1): C = np.column_stack([x + r.normal(0, .003, n), np.full(n, e * .14), np.full(n, .02) + r.normal(0, .004, n)]); k.stamp(V, grid(5, 7), C, 1., np.array(C_("#4a5158")) * r.uniform(.7, 1.35, (n, 1)), np.pi * (r.random(n) < 0) + 0., r.normal(-.1, .02, n), 0., "tile", True)
    k.box((0, 0, .012), (.86, .58, .024), "#7a5b3c", kind="planks"); m = 150; A = np.column_stack([r.uniform(-.4, .4, m), r.uniform(-.27, .27, m), r.uniform(.02, .3, m)]); k.pole(A, A + r.normal(0, .06, (m, 3)), .002, "#b89c5c", .0008, 3, kind="straw"); [bt_rope(k, [(q, -.29, .03), (q, -.27, .3), (q, 0, .33), (q, .27, .3), (q, .29, .03)], .007) for q in (-.22, .22)]
def bt_bolts(k, x0, x1, y0, y1, z, r, layers=3):
    """Rolls of dyed cloth, laid side by side and stacked, a paper band round each."""
    hues = [np.array(C_(c)) for c in ("#8e1f2a", "#1f3f6e", "#c98a2a", "#3f5f3a", "#6a3a6a", "#d9d2bd", "#b4532a", "#2a6a72", "#d07a8a", "#20242e")]; R = .062; a = np.linspace(0, math.tau, 13); nx = int((x1 - x0) / .46)
    for l in range(layers):
        n = int((y1 - y0 - l * R) / (2 * R * 1.03))
        for i in range(nx):
            for j in range(n):
                if l == layers - 1 and r.random() < .3: continue
                c = np.array((x0 + .23 + i * .46 + r.normal(0, .008), y0 + R + l * R + j * 2 * R * 1.03, z + R + l * R * 1.75)); h = hues[int(r.integers(10))]; X = np.array([-.19, -.045, -.044, .044, .045, .19]); q = np.array([1, 1, 1.03, 1.03, 1, 1.]) * R; T = np.stack([h, h, np.array(C_("#e6dcc4")), np.array(C_("#e6dcc4")), h, h])[:, None] * np.ones((1, 13, 1)); k.sheet(c + np.stack([np.repeat(X[:, None], 13, 1), q[:, None] * np.cos(a), q[:, None] * np.sin(a)], -1), T.reshape(-1, 3), 0., True, "cloth"); t = np.linspace(0, 3.2 * math.tau, 40)
                [k.sheet(c + np.stack([np.stack([0 * a + e * .19, s * R * np.cos(a), s * R * np.sin(a)], -1) for s in (1., .72, .7, .4, .38, 0.)])[:, ::e], (h * np.array([1, .9, .4, .9, .4, .3])[:, None, None] * np.ones((1, 13, 1))).reshape(-1, 3), 0., False, "cloth") for e in (1, -1)]
def bt_tarp(k, F, nx=40, ny=26, tint="#7d7458", seed=0):
    """A sheet of old matting thrown over a load: F(u, v) is the shape beneath it."""
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny), indexing="ij"); P = F(u, v); w = np.asarray(fbm2(u * 6, v * 4, 4, seed)); k.sheet(P + UP * (.02 + .04 * w)[..., None], tint, 0., True, "mat")
def cargo(name, load="rice", seed=0, lit=True, sail=False):
    """A fourteen-metre river barge with a square bow. load: rice, sake, timber, tiles or cloth. sail=True sets its tall square sail; otherwise the yard lies lowered along the load."""
    k = Works(seed + 51); r = k.r; sh = bt_shape(14.4, 3.5, .98, "flat"); fl = .14; x0, x1 = -3.0, 4.2; head = lambda x: .55 + (np.asarray(x) - 4.4) * .11; lamp = "bt_lamp_name" if lit else "bt_lamp_off"
    bt_shell_of(k, sh, (-3.2, 4.3), ((-6.0, -3.25, .34), (-3.15, .6, fl), (.62, 4.25, fl)), ((-6.62, -6.05, .5), (4.36, 7.0, head)), np.arange(-5.4, 4., .86), None, "#4a3828", skin=dict(joints=((.24, .5, .76), (.36, .66), (.2, .46, .72)), t=.045), rail=(.15, .06), beam=(.2, .14, .15)); [bt_wall(k, sh, x, a, b) for x, a, b in ((-3.2, fl, .33), (4.3, fl, .53))]; z = bt_transom(k, sh, -6.6, -6.8); bt_sculler(k, sh, -6.8, z, -1, 4., 2.1, .05, -.28, .5, .52); bt_rudder(k, -7.0, -.6, 1.5, .36, .7, tiller=1.5)
    hw = lambda x, zz=.5: float(sh.half(x, zz)) - .08
    if load == "rice":
        n0 = int((x1 - x0) / .42)
        for l in range(4):
            for i in range(n0 - l):
                w = 3 - (l == 3); [add(k, "bt_bale", (x0 + .24 + (i + l / 2) * .42, (j - (w - 1) / 2) * .78 + r.normal(0, .015), fl + .02 + l * .345), math.pi / 2 + r.normal(0, .035), 1., int(r.integers(3)), 0., r.normal(0, .03)) for j in range(w) if not (l == 3 and i > n0 - 9)]
        top, ends = fl + 1.42, 1.15; [bt_rope(k, [(x, -1.4, .5), (x, -1.2, 1.15), (x, -.7, 1.62), (x, .7, 1.62), (x, 1.2, 1.15), (x, 1.4, .5)], .012) for x in (-1.9, .1, 1.9)]
    elif load == "sake":
        for l in range(2):
            for i in range(11 - l): w = 4 - l; [add(k, ("bt_cask1", "bt_cask2", "bt_cask3")[int((i + j + l) % 3 if r.random() < .8 else r.integers(3))], (x0 + .36 + (i + l / 2) * .64, (j - (w - 1) / 2) * .645, fl + .015 + l * .6), r.normal(0, .12) + math.pi * (j < w / 2) * 0, .98) for j in range(w) if not (l == 1 and i in (0, 9))]
        [bt_rope(k, [(x, -1.42, .55), (x, -1.32, .8), (x, -1.0, 1.38), (x, 1.0, 1.38), (x, 1.32, .8), (x, 1.42, .55)], .012) for x in (-1.3, 1.2)]
    elif load == "timber":
        for l in range(4):
            zz = fl + .1 + l * .3; bt_bars(k, [(x, -1.25, zz - .075) for x in (-2.5, .4, 3.6)], [(x, 1.25, zz - .075) for x in (-2.5, .4, 3.6)], .08, .05, "#8a6a45"); w = int(2.45 / .3) - l; y = (np.arange(w) - (w - 1) / 2) * .295; a, b = r.uniform(-.16, .16, w) - 2.95 + .1 * l, r.uniform(-.22, .22, w) + 4.0 - .15 * l; T = np.array(C_("#c08e58")) * r.uniform(.75, 1.2, (w, 1)); [bt_bar(k, [(p, q, zz + .07), ((p + s) / 2, q, zz + .07 + r.normal(0, .006)), (s, q, zz + .07)], .27, .24, t, c=.008) for p, s, q, t in zip(a, b, y, T)]; [bt_bar(k, [(s, q, zz + .07), (s + .003, q, zz + .07)], .262, .232, "#8e2a1e" if (i + l) % 3 else "#e3d9c0", kind="lacquer") for i, (s, q) in enumerate(zip(b, y))]; [bt_write(k, "一二三四五六七八"[i % 8], (s + .006, q, zz + .07), .12, "#16110d", math.pi / 2, "glaze") for i, (s, q) in enumerate(zip(b, y))]
        [bt_rope(k, [(x, -1.5, .6), (x, -1.18, .72), (x, -.82, 1.4), (x, .82, 1.4), (x, 1.18, .72), (x, 1.5, .6)], .016) for x in (-1.6, 2.4)]
    elif load == "tiles":
        for l in range(3):
            for i in range(8 - l): [add(k, "bt_tilestack", (x0 + .5 + (i + l / 2) * .88, (j - (3 - l - 1) / 2) * .72 if l < 2 else 0., fl + .02 + l * .345), r.normal(0, .025), .98, int(r.integers(3))) for j in range(3 - l if l < 2 else 1)]
        [(k.box((3.55, y, .36), (.62, .56, .4), "#7a5b3c", kind="wood"), oni(k, np.array((3.55, y, .52)), a, .55, np.array(C_("#50575e")))) for y, a in ((-.5, -1.2), (.25, -1.9))]
    else:
        for i, x in enumerate((-2.2, -.4, 1.4, 3.1)): bt_bars(k, [(x - .78, e * 1.22, .2) for e in (1, -1)] + [(x + .78, e * 1.22, .2) for e in (1, -1)], [(x - .78, e * 1.22, 1.0) for e in (1, -1)] + [(x + .78, e * 1.22, 1.0) for e in (1, -1)], .05, .05, BT_DARK, (1, 0, 0)); [bt_bars(k, [(x - .8, e * 1.22, zz)], [(x + .8, e * 1.22, zz)], .025, .06, BT_PALE) for e in (1, -1) for zz in (.45, .75, 1.0)]; bt_bolts(k, x - .72, x + .72, -1.16, 1.16, fl + .03, r, 7 if i != 1 else 5)
        X = (-3.0, -1.2, .6, 2.4, 4.1); [(bt_bars(k, [(x, e * 1.42, .4) for e in (1, -1)], [(x, e * 1.4, 1.95) for e in (1, -1)], .06, .06, BT_DARK, (1, 0, 0)), bt_bar(k, [(x, -1.6, 1.93), (x, 0, 2.08), (x, 1.6, 1.93)], .05, .06, BT_DARK)) for x in X]; bt_awning(k, X, 1.42, 2.06, .07, "#cfc3a4", "#7c2a1e", seed=seed); [bt_pad(k, (x, y, 1.2), (.62, .42, .22), c, r.normal(0, .1), s) for x, y, c, s in ((-.7, -.3, "#8e1f2a", None), (.0, .4, "#2a4a72", "#d9d2bd"), (-.2, -.5, "#c98a2a", None))]
    # the boatman's corner
    f = Shell([l + (0, 0, 0) for l in sh.S], sh.S.shape[1]); bt_shelter(k, sh, -5.75, -3.75, .82, 4, seed, "#8f7e54"); add(k, "bt_bedding", (-5.2, .3, .37), .1, .9); add(k, "bt_stove", (-3.45, -.95, .36), .3); add(k, "bt_kettle", (-3.45, -.95, .635), 1., 1.05); add(k, "bt_waterjar", (-3.5, 1.05, .37), .5); add(k, "bt_cushion", (-4.1, -.2, .37), .3); add(k, "teaset", (-4.0, .4, .37), .5, .85); h = bt_hungpole(k, sh.edge(-6.2, 1, -.12, -.35), 2.5, .5, .4, .018, lamp, seed); bt_coil(k, (5.1, -.5, float(head(5.1)) + .005), .24, 6, 3, .016, tail=[(.4, .2, .03), (.8, .1, .08), (1.1, .3, .12)], seed=seed); add(k, "bt_anchor", (5.5, .45, float(head(5.5)) + .01), 2.7, 1.05); add(k, "bt_mino", (-3.68, -1.2, 1.45), -.3, .8)
    [bt_bamboo(k, [(-3.4, e * (hw(-3.4) + .3 + .06 * j), 1.12 + .03 * j), (1., e * (hw(1.) + .24 + .06 * j), .98 + .03 * j), (5.6, e * (hw(5.6) + .2 + .06 * j), 1.3 + .03 * j)], .024, .018) for e, j in ((1, 0), (1, 1), (-1, 0))]; [bt_bars(k, [sh.edge(x, e, -.02, -.1)], [sh.edge(x, e, .28, .13)], .04, .05, BT_DARK) for x in (-3.0, 4.6) for e in (1, -1)]
    [add(k, "bt_fender", sh.edge(x, e, .12, -.02), x, 1.1) for e in (1, -1) for x in (-4.6, -1.5, 1.6, 4.8)]
    for x, e in ((-5.9, 1), (-5.9, -1), (5.6, 1), (5.6, -1)): p = sh.edge(x, e, -.07, 0); bt_bars(k, [p - (0, 0, .35)], [p + (0, 0, .28)], .09, .09, BT_DARK); bt_lash(k, p + (0, 0, .14), (0, 0, 1), .057, 5, .012)
    mast = 8.4 if sail else 6.2; mx = -3.05; k.tube([(mx, 0, .2), (mx, 0, mast * .5), (mx - .05, 0, mast)], (.1, .085, .055), "#6b5038", 14, .05, 3., kind="wood"); k.turned([(0, .1), (.05, .08), (.075, 0), (.05, -.06), (0, -.08)], (mx - .05, 0, mast + .04), BT_BRASS, 12, kind="metal"); [bt_lash(k, (mx, 0, zz), (0, 0, 1), .1, 7, .012) for zz in (.62, 1.9)]; top = np.array((mx - .05, 0, mast - .2))
    [bt_rope(k, sag(top, np.asarray(q, float), .05, 30), .011, "#8c7a52", 1.6) for q in ((6.6, 0, 1.2), (-6.6, .9, 1.25), (-6.6, -.9, 1.25))]
    if sail: bt_squaresail(k, mx + .16, 1.95, mast - .55, 3.5, seed)
    else: y0 = np.array((-2.6, .1, 2.35)); y1 = np.array((3.9, -.15, 2.0)); k.tube([y0, (y0 + y1) / 2 + UP * .03, y1], (.055, .06, .05), "#6b5038", 10, .05, 3., kind="wood"); bt_furled(k, y0 + (.3, 0, -.1), y1 - (.3, 0, .1), .13, seed); [bt_bars(k, [(x, 0, .3)], [(x, 0, zz)], .07, .07, BT_DARK, (1, 0, 0)) for x, zz in ((3.95, 1.92),)]; bt_rope(k, [top, y0 + (.2, 0, .08)], .012, "#8c7a52", 1.5)
    o = bt_rock(bt_afloat(k.done(name)), seed + 9, .012, .004)
    if lit: bt_lampglow(o, tuple(h - (0, 0, .75)), 60.); bt_lampglow(o, (-4.6, 0, 1.0), 14.); bt_lampglow(o, (-3.45, -.95, .62), 4., "#ff7a30", .05, .2)
    return o
def bt_furled(k, A, B, R, seed=0, tint="#b3a683"):
    """A sail rolled up along its yard and tied every so often."""
    r = np.random.default_rng(seed); n, m = 90, 19; q = np.linspace(0, 1, n); P = np.asarray(A, float) + (np.asarray(B, float) - A) * q[:, None]; tie = np.linspace(.06, .94, 7); s = np.abs(q[:, None] - tie[None]).min(1); w = R * (.62 + .5 * np.clip(s / .05, 0, 1) ** .6) * (1 + .25 * np.asarray(fbm2(q * 9, 0 * q, 3, seed))); a = np.linspace(0, math.tau, m); d, e, u = bt_axes(P); f = 1 + .13 * np.sin(a[None] * 5 + q[:, None] * 13) * (1 - .6 * np.exp(-(s / .03) ** 2))[:, None]; f[:, -1] = f[:, 0]; V = P[:, None] + (e[:, None] * np.cos(a)[None, :, None] + u[:, None] * np.sin(a)[None, :, None] * 1.2) * (w[:, None] * f)[..., None] - UP * (.35 * w)[:, None, None]; k.sheet(V, tint, 0., True, "sail"); [bt_lash(k, np.asarray(A, float) + (np.asarray(B, float) - A) * t - UP * .02, np.asarray(B, float) - A, R * .78, 3, .009) for t in tie]
def bt_squaresail(k, x, z0, z1, w, seed=0, tint="#cfc3a2"):
    """A tall square sail of narrow cloths laced side by side, full of wind; it faces +x."""
    n, m = 36, 41; v = np.linspace(0, 1, n)[:, None]; u = np.linspace(-1, 1, m)[None]; b = np.sin(v * math.pi) ** .7 * (1 - .55 * u ** 2) * .75 + .1 * (1 - v); y = u * w / 2 * (1 - .05 * np.sin(v * math.pi)); z = z0 + (z1 - z0) * v + .1 * (1 - v) * (1 - u ** 2); strip = np.abs((np.linspace(0, 5, m) % 1) - .5) * 2; pu = .035 * (1 - strip ** 4)[None] * np.sin(v * math.pi); P = np.stack(np.broadcast_arrays(x + b + pu, y, z), -1); C = np.array(C_(tint)) * np.where((np.linspace(0, 4.999, m).astype(int) % 2)[None, :, None], .93, 1.05) * np.ones((n, 1, 1)); C[(v[:, 0] > .62) & (v[:, 0] < .7)] = np.array(C_("#2a3f55")); k.sheet(P, C.reshape(-1, 3), 0., True, "sail")
    for j in range(1, 5): L = P[:, j * 8]; [bt_rope(k, np.stack([L[i] + (.012, -.03, 0), L[i] + (.022, 0, .03), L[i] + (.012, .03, .05)]), .005, ROPE, 1.8) for i in range(1, n - 1, 2)]
    for zz, i in ((z1 + .05, -1), (z0 - .02, 0)): bt_bamboo(k, [(x + P[i, 0, 0] - x, -w / 2 - .25, zz), (P[i, m // 2, 0], 0, zz + .02), (P[i, -1, 0], w / 2 + .25, zz)], .045, .04, "#8a6a42", 10, .6)
    [bt_rope(k, np.vstack([P[:, j], P[-1:, j]]), .009, ROPE, 1.6) for j in (0, -1)]; [bt_rope(k, sag(P[0, j], (x - 1.9, e * 1.35, .95), .1, 24), .009, ROPE, 1.6) for j, e in ((0, -1), (-1, 1))]
def raft(name, L=15., n=9, seed=0, lit=True):
    """A timber raft on its way down river: barked logs roped to cross poles, a sweep on a crutch at each end, a mat tent, a fire on a bed of clay, the raftsmen's tools."""
    k = Works(seed + 61); r = k.r; W = 5.2; R = r.uniform(.24, .32, n); R *= W / (2 * R.sum()) * 1.0; y = np.cumsum(2 * R) - R - W / 2; a = r.uniform(-.75, .75, n); b = r.uniform(-.6, .6, n); top = .2
    for i in range(n):
        X = np.linspace(-L / 2 + a[i], L / 2 + b[i], 26); T = np.linspace(1.06, .9, 26); P = np.stack([X, y[i] + .03 * np.sin(X * .7 + i), top - R[i] + .02 * np.sin(X * .5 + i * 2)], -1); k.tube(P, R[i] * T, ("#5d4634", "#6b5140", "#54402f")[i % 3], 22, .1, 5., seed=i + seed)
        for e, j in ((-1, 0), (1, -1)): q = np.linspace(0, math.tau, 23); s = np.linspace(1, 0, 6)[:, None]; w = R[i] * T[j]; V = np.stack([np.full((6, 23), P[j, 0] + e * .004) + e * .012 * (1 - s), P[j, 1] + s * w * np.cos(q), P[j, 2] + s * w * np.sin(q)], -1); k._add(V.reshape(1, -1, 3), grid(6, 23)[:, ::-e], np.array(C_("#b98d5c")) * r.uniform(.8, 1.1), 0., False, np.stack([0 * s * q, s * w * np.cos(q), s * w * np.sin(q)], -1).reshape(1, -1, 3), (99., 9., 9.), "wood")
    H = np.array([P for P in y]); up_ = lambda yy: top + .02
    for x in (-L * .4, -L * .14, L * .14, L * .4):
        k.tube([(x - .05, -W / 2 - .3, top + .075), (x + .03, 0, top + .09), (x + .05, W / 2 + .3, top + .075)], (.07, .075, .062), "#6b5140", 11, .1, 4., seed=int(abs(x) * 9)); [bt_rope(k, [(x - .13, y[i] - R[i] * .5, top - .03), (x - .06, y[i] - .04, top + .14), (x + .06, y[i] + .04, top + .155), (x + .14, y[i] + R[i] * .5, top - .03)], .013, "#8c7a52", 1.4) for i in range(n)]; [bt_rope(k, [(x + .13, y[i] - R[i] * .5, top - .03), (x + .06, y[i] - .04, top + .15), (x - .06, y[i] + .04, top + .14), (x - .14, y[i] + R[i] * .5, top - .03)], .013, "#8c7a52", 1.4) for i in range(n)]
    f = Works(5); bt_oar(f, 4.4, 2.3)
    for e in (1, -1): x = e * (L / 2 - .9); yy = .3 * e; bt_bars(k, [(x, yy - .42, top), (x, yy + .42, top)], [(x, yy + .1, top + .98), (x, yy - .1, top + .98)], .08, .08, BT_DARK, (1, 0, 0)); bt_bars(k, [(x, yy - .55, top + .05)], [(x, yy + .55, top + .05)], .14, .1, BT_PALE); bt_lash(k, (x, yy, top + .84), (1, 0, 0), .1, 5, .013); k.put(f, (x, yy, top + .98), math.pi * (e > 0) + .12 * e, 1., -.24); bt_rope(k, [(x - e * .0, yy, top + 1.06), (x - e * .02, yy + .06, top + .8)], .012)
    # a deck of split boards with the tent, the bedding and a chest
    bt_bars(k, [(-3.4 + .24 * i, -1.25, top + .16) for i in range(14)], [(-3.4 + .24 * i, 1.25, top + .16) for i in range(14)], .225, .04, BT_DECK, kind="deck"); bt_bars(k, [(-3.5, q, top + .09) for q in (-1., 0, 1.)], [(-.1, q, top + .09) for q in (-1., 0, 1.)], .09, .1, "#6b5140"); zt = top + 1.75
    for x in (-3.2, -.75): bt_bamboo(k, [(x, -1.12, top + .15), (x, .1, zt + .2)], .028, .022); bt_bamboo(k, [(x, 1.12, top + .15), (x, -.1, zt + .2)], .028, .022); bt_lash(k, (x, 0, zt), (1, 0, 0), .05, 6, .009)
    bt_bamboo(k, [(-3.6, 0, zt + .04), (-.35, 0, zt + .05)], .03, .026); S_ = lambda x, s, l=0.: np.stack(np.broadcast_arrays(x, np.asarray(s) * 1.12 + np.sign(s) * np.asarray(l) * .8, zt + .07 - np.abs(s) * 1.5 + np.asarray(l) * .6 - .05 * np.sin((np.asarray(x) + 3.3) / 2.6 * math.pi) * np.sin(np.abs(s) * math.pi)), -1)
    [bt_reeds(k, S_, -3.5, -.5, s * .02, s * 1.02, "#8f7e54", seed=seed + 3 + s, rows=16, cords=(.08, .36, .64, .9)) for s in (1, -1)]; bt_reeds(k, lambda x, s, l=0.: S_(x, s, np.asarray(l) + .02), -3.55, -.45, -.3, .3, "#a08c5c", seed=seed + 8, rows=12, cords=(.2, .8)); [bt_rope(k, [S_(x, s * .3, .04), S_(x, s * .8, .06), (x, s * 1.75, top + .1)], .009) for x in (-3.0, -1.0) for s in (1, -1)]; add(k, "bt_bedding", (-2.5, .25, top + .18), .1, .9); add(k, "chest", (-2.9, -.5, top + .18), 1.5, .62); add(k, "bt_cushion", (-1.2, .3, top + .18), .4)
    # the fire, the pot over it, wood, water, tools
    c = np.array((1.15, -.35, top + .09)); u = np.linspace(0, math.tau, 25); V = np.linspace(0, 1, 6)[:, None]; k.sheet(np.stack([c[0] + np.cos(u) * (.62 - .5 * V) * (1 + .08 * np.sin(u * 5)), c[1] + np.sin(u) * (.55 - .44 * V) * (1 + .06 * np.sin(u * 4 + 1)), np.broadcast_to(c[2] - .06 + .1 * V ** .5, (6, 25))], -1), "#6f5a44", 0., True, "plaster"); w = np.arange(9) / 9 * math.tau; k.stamp(*BT_CHIP, c + np.stack([.33 * np.cos(w), .3 * np.sin(w), 0 * w + .05], -1), (.17, .14, .13), np.array(C_("#6d6a66")) * r.uniform(.7, 1.2, (9, 1)), w, .1, .1, "stone", True); q = np.arange(7) / 7 * math.tau; k.pole(c + np.stack([.24 * np.cos(q), .22 * np.sin(q), 0 * q + .06], -1), c + np.stack([.02 * np.cos(q), .02 * np.sin(q), 0 * q + .2], -1), .028, "#2a1a12", .024, 7, 5. if lit else .4, "ember"); k.stamp(*BT_CHIP, c + np.column_stack([strew(r, 26, .17), r.uniform(.04, .08, 26)]), .05, "#1a1210", r.uniform(0, 6, 26), .3, .2, "ember", False, 6. if lit else .3)
    t = c + (0, 0, 1.25); [bt_bamboo(k, [c + (.55 * math.cos(v), .5 * math.sin(v), 0), t + (-.05 * math.cos(v), -.05 * math.sin(v), .12)], .02, .016) for v in (.4, 2.5, 4.6)]; bt_lash(k, t, (0, 0, 1), .045, 5, .008); bt_chain(k, t, c + (0, 0, .72)); k.turned([(0, .28), (.1, .28), (.17, .33), (.185, .42), (.16, .5), (.17, .515), (.155, .515), (.15, .49), (0, .47)], c, "#4b443f", 22, kind="metal"); v = np.linspace(0, math.pi, 13); k.path(c + np.stack([.17 * np.cos(v), 0 * v, .5 + .2 * np.sin(v)], -1), .006, IRON, 5, kind="metal"); k.turned([(0, .49), (.148, .49)], c, "#8a6a3c", 18, kind="glaze")
    [add(k, "bt_firewood", (2.2 + .02 * i, .6 - .3 * (i % 2), top + .08 + .2 * (i // 2)), math.pi / 2 + .1 * i, 1., i % 3) for i in range(3)]; add(k, "bt_waterjar", (.2, .75, top + .06), .5); add(k, "bt_pailsaba", (.35, -1.2, top + .05), 1.); bt_coil(k, (3.6, .9, top + .03), .28, 6, 3, .017, tail=[(.5, .2, .0), (.9, -.1, .02), (1.2, .1, .0)], seed=seed); add(k, "bt_mino", (-.7, -.74, top + 1.22), -.4, .8); add(k, "bt_sandals", (-.35, .3, top + .185), 1.2)
    bt_axe(k, (3.35, -.7, top + .02), .6); [bt_bamboo(k, [(1.6, -1.62 - .09 * i, top + .1), (6.2 - .5 * i, -1.7 - .05 * i, top + .11)], .02, .017) for i in range(3)]; [k.path(np.array([(6.2 - .5 * i, -1.7 - .05 * i, top + .11), (6.36 - .5 * i, -1.7 - .05 * i, top + .115), (6.44 - .5 * i, -1.71 - .05 * i, top + .1), (6.45 - .5 * i, -1.73 - .05 * i, top + .06)]), .011, IRON, 6, r1=.004, kind="metal") for i in range(3)]; h = bt_hungpole(k, (-.45, 1.3, top + .1), 2.3, .5, -.2, .02, "bt_lamp_catch" if lit else "bt_lamp_off", seed); bt_bars(k, [(-.62, 1.3, top + .06)], [(-.28, 1.3, top + .06)], .2, .1, "#6b5140"); [k.sheet(np.stack([(3.35 + v[:, None] * 0 + r.uniform(-.5, .9), 0, 0)]) if False else np.zeros((2, 2, 3)), "#5d4634") for _ in range(0)]
    m = 60; k.stamp(*BT_CHIP, np.column_stack([r.normal(3.5, .4, m), r.normal(-.7, .3, m), np.full(m, top + .02)]), (.05, .03, .008), np.array(C_("#c79a62")) * r.uniform(.7, 1.2, (m, 1)), r.uniform(0, 6, m), r.normal(0, .3, m), 0., "wood", False)
    o = bt_rock(bt_afloat(k.done(name)), seed + 11, .012, .0025)
    if lit: bt_fire(o, name + " fire", tuple(c + (0, 0, .06)), .55, 130., seed, 4, 14); bt_lampglow(o, tuple(h - (0, 0, .7)), 50.); bt_lampglow(o, (-2., 0, top + 1.1), 12.)
    return o
def bt_axe(k, at, yaw, tint="#8a6a42"):
    """A felling axe left standing in the log it was working on."""
    f = Works(3); bt_bar(f, bend_(np.array([(-.02, 0, .12), (.3, 0, .34), (.62, 0, .66)]), 9), .03, .042, tint, c=.01); u = np.linspace(0, 1, 6); f.sheet(np.stack([np.stack([-.05 + .11 * u - .02, 0 * u + s, .2 - .23 * w + .03 * u], -1) for w, s in ((0, .0), (0, .02), (.55, .012), (1, .0), (.55, -.012), (0, -.02), (0, 0.))]), "#6a7076", 0., False, "metal"); k.put(f, at, yaw)
