# ================================================================ the town: whole buildings out of small parts
# In every maker below x runs along the wall, -y is out towards the street and z is up.
from contextlib import contextmanager

def twn_lit(ribs=False):
    """Paper with a lamp behind it: pale by day, amber once light(lamps=…) is up, and lit for real by any lamp that stands behind it."""
    def make(t):
        x, a, b, end, e, o, c = edges(t); P, up = where_(t); g = attr(t, "glow", out="Fac") * lamplight(t); fibre, cloud = noise(t, vec(t, x * 26. + o * 50., a * 26., b * 9.), 1., 4, .72), noise(t, P, 1.7, 3, .6)
        k = (.72 + .4 * fibre) * (.35 + .65 * smooth(t, .05, .3, ((x / .05).fract() - .5).abs())) if ribs else (.55 + .6 * o) * (.62 + .76 * cloud) * (.8 + .4 * fibre)
        s = pbr(t, c * (.72 + .4 * fibre) * (1. - smooth(t, .3, 1.5, g) * .6), .8, fibre * .001, spec=.2, emit=(c if ribs else c * mix(t, o, (1., .4, .1), (1., .62, .25))) * (g * k))
        l = t.nodes.new("ShaderNodeBsdfTranslucent"); put(t, l.inputs[0], c * (.8, .72, .58)); m = t.nodes.new("ShaderNodeMixShader"); m.inputs[0].default_value = .42; t.links.new(s, m.inputs[1]); t.links.new(l.outputs[0], m.inputs[2]); return m.outputs[0]
    return make
def twn_gilt(t):
    """Gold leaf over lacquer, rubbed through to the red ground here and there."""
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); f, g = noise(t, P, 34., 3, .7), noise(t, P, 3., 4, .6); w = smooth(t, .56, .7, g * .7 + f * .3); c = mix(t, w * .75, c * (.7 + .6 * g), vec(t, .16, .05, .02)); c, k, h = aged(t, c, .26 + f * .22 + w * .3, f * .0012, .1, .7, .3); return pbr(t, c, k, h, metal=1. - w * .8, spec=.5)
def twn_earth(t):
    """A street of trodden earth: pebbles pressed in, damp where it dips."""
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); big, m, f = noise(t, P, .33, 5, .62), noise(t, P, 2.1, 5, .66), noise(t, P, 17., 3, .7); d = cellular(t, P + (m - .5) * .1, 21.); peb = (1. - smooth(t, .12, .34, d)) * smooth(t, .5, .66, m * .5 + big * .5); wet_ = smooth(t, .5, .6, big * .65 + m * .35)
    c = c * (.45 + big * .9) * (.62 + f * .75); c = mix(t, peb * .7, c, vec(t, .3, .28, .25) * (.4 + cellular(t, P, 21., out="Color").split()[0])); c = c * (1. - wet_ * .5); return pbr(t, c, .92 - wet_ * .55 - climate(t, "wet") * .3, m * .012 + f * .003 + peb * .009, spec=.4)
def twn_leaf(t):
    """Green things in pots and on the ground: light comes through them."""
    x, a, b, end, e, o, c = edges(t); s = pbr(t, c * (.55 + .9 * o), .5, spec=.35); l = t.nodes.new("ShaderNodeBsdfTranslucent"); put(t, l.inputs[0], c * (1.3, 1.35, .7)); m = t.nodes.new("ShaderNodeMixShader"); m.inputs[0].default_value = .4; t.links.new(s, m.inputs[1]); t.links.new(l.outputs[0], m.inputs[2]); return m.outputs[0]
def twn_ink(t):
    """Paint on a board, thin where the brush ran dry."""
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); f = noise(t, P, 46., 4, .7); return pbr(t, mix(t, smooth(t, .6, .74, f) * .35, c * (.8 + .5 * f), c * .5 + .09), .62, f * .0006, spec=.35)
def twn_scales(t):
    """Wet fish skin: small overlapping scales with a shine on them."""
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); p = vec(t, x * 150., a * 105., 0.); d = cellular(t, p, 1., rand=.35); g = noise(t, P, 30., 3, .6); return pbr(t, c * (.72 + .55 * (1. - d)) * (.8 + .4 * g), .2 + d * .22, (1. - d) * .0011, spec=.65, coat=.45)
def twn_dry(make):
    """A surface as it looks when it is kept under a roof: no moss, no rain streaks, the edges polished by hands."""
    def indoors(t):
        global aged
        was = aged; aged = lambda t, c, rough, h, *a: (c * (.82 + .36 * noise(t, where_(t)[0], 1.3, 4, .6)), rough * .92, h)
        try: return make(t)
        finally: aged = was
    return indoors
for n_, m_ in dict(townlit=twn_lit(), townlamp=twn_lit(True), towngilt=twn_gilt, townearth=twn_earth, townleaf=twn_leaf, townink=twn_ink, townfish=twn_scales, townwood=twn_dry(timber_()), townplanks=twn_dry(timber_(.21)), townclay=twn_dry(plaster_), townlacquer=twn_dry(lacquer_), townstraw=twn_dry(straw_), townbamboo=twn_dry(bamboo_)).items():
    SKINS[n_] = material("Skin " + n_, m_); n_ in KINDS or KINDS.append(n_)
DRY = dict(wood="townwood", planks="townplanks", plaster="townclay", lacquer="townlacquer", straw="townstraw", bamboo="townbamboo")
tGOLD, tSOOT, tSTAIN, tRED, tGREY, tCLAY, tWASH, tPAPER, tBAMB, tIRON = "#d9a23a", "#3a2a20", "#5e402b", "#7a3323", "#85705a", "#b18a58", "#e4dcc9", "#f3e7cd", "#a58c4c", "#2c2a2c"      # gold, black, brown and red ochre stain, weathered wood, clay, white plaster, paper, old bamboo, iron

def twn_turn(yaw=0., tilt=0., roll=0.):
    """The turn Works.put makes, as matrices."""
    y, p, r = np.broadcast_arrays(*(np.asarray(v, float) for v in (yaw, tilt, roll))); cy, sy, cp, sp, cr, sr = np.cos(y), np.sin(y), np.cos(p), np.sin(p), np.cos(r), np.sin(r)
    return np.stack([np.stack(q, -1) for q in ((cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr), (sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr), (-sp, cp * sr, cp * cr))], -2)
def twn_sample(A, i, j):
    """Reads a grid of values between its points."""
    n, m = A.shape[:2]; i, j = np.clip(i, 0, n - 1.0001), np.clip(j, 0, m - 1.0001); a, b = i.astype(int), j.astype(int); f, g = i - a, j - b
    if A.ndim > 2: f, g = f[:, None], g[:, None]
    return (A[a, b] * (1 - g) + A[a, b + 1] * g) * (1 - f) + (A[a + 1, b] * (1 - g) + A[a + 1, b + 1] * g) * f
def twn_fine(V, q, step):
    """Flat lettering cut fine enough to follow folds: yields points and faces for each fineness needed."""
    Q = V[q]; e = np.linalg.norm(Q - np.roll(Q, 1, 1), axis=2).max(1); n = np.clip(np.ceil(e / step), 1, 12).astype(int); n = np.array([1, 2, 3, 4, 6, 8, 12])[np.searchsorted([1, 2, 3, 4, 6, 8, 12], n)]
    for c in np.unique(n): u = np.linspace(0, 1, c + 1); a, b = (x.ravel()[None, :, None] for x in np.meshgrid(u, u, indexing="ij")); S = Q[n == c]; yield (S[:, None, 0] * (1 - a) + S[:, None, 1] * a) * (1 - b) + (S[:, None, 3] * (1 - a) + S[:, None, 2] * a) * b, grid(c + 1, c + 1)
TWN = {}
def twn_flutter():
    """One set of nodes moves every cloth in town: a slow swell with quick ripples running down it."""
    if "flutter" not in TWN:
        g = Geo("Town cloth"); T, l, p, o = g.T, g.at("loose"), g.pos, g.at("own") * 6.28; x = p.split(); ph = (x[0] + x[1]) * 2.6 + x[2] * 1.5 + o; k = (ph + T * 3.).sin() * .3 + (ph * 2.2 + T * 5.3 + 1.).sin() * .13 + ((T * .8 + o * .3 + x[0] * .2).sin() * .5 + .35) * .75
        g.move(offset=g.at("side", "FLOAT_VECTOR") * (k * l)); g.t.links.new(g.geo, g.o.inputs[0]); TWN["flutter"] = g.t
    return TWN["flutter"]
def twn_setting():
    """Nodes that set small things down as copies; whatever hangs may swing."""
    if "setting" not in TWN:
        g = Geo("Town things"); p, w = g.at("phase"), g.at("swing"); a = ((g.T * 1.7 + p * 40.).sin() * .65 + (g.T * 2.9 + p * 9.).sin() * .3 + .4) * w; g.dress(TWN["shelf"], g.at("kind", "INT"), g.at("rot", "FLOAT_VECTOR") + vec(g.t, a * .8, a * .5, 0.), g.at("size")); g.t.links.new(g.geo, g.o.inputs[0]); TWN["setting"] = g.t
    return TWN["setting"]
def twn_lamp(power, color, r):
    """A lamp that comes on with light(lamps=…) and burns a little unsteadily."""
    key = float(f"{power:.2g}"), color, round(r, 2)
    if key not in TWN:
        l = bpy.data.lights.new("Town lamp", "POINT"); l.energy, l.color, l.shadow_soft_size = key[0], C_(color), key[2]; l.use_nodes = True; t = l.node_tree; t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); q = now(t)["time"]; n = rnd(t) * 40.; put(t, e.inputs[1], lamplight(t) * (.94 + ((q * 7.3 + n).sin() * (q * 4.1 + n * 2.).sin()) * .06)); o = t.nodes.new("ShaderNodeOutputLight"); t.links.new(e.outputs[0], o.inputs[0]); TWN[key] = l
    return TWN[key]
def twn_thing(name, seed=0):
    """Files a prop among the town's small things and says which number it got there."""
    col = TWN.get("shelf") or TWN.setdefault("shelf", collection("town things")); things = TWN.setdefault("things", {})
    if (name, seed) not in things: things[name, seed] = len(things); got(name, seed).done(f"{len(things):04d} {name}", col)
    return things[name, seed]

class Twn(Works):
    """A building in progress. Besides joinery it carries cloth that moves, lamps that light and small things set down as copies.
    `with k.here(place, yaw):` moves the whole workbench; done() returns one object with everything else hung on it as children."""
    def __init__(s, seed=3): super().__init__(seed); s.R, s.T, s.Z = np.eye(3), np.zeros(3), 1.; s.dry = False; s.cl, s.lit, s.set_, s.more = None, [], [], []
    @contextmanager
    def here(s, p=(0, 0, 0), yaw=0., tilt=0., roll=0., size=1.):
        was = s.R, s.T, s.Z; s.T = s.world(p); s.R = s.R @ twn_turn(yaw, tilt, roll); s.Z = s.Z * size
        try: yield s
        finally: s.R, s.T, s.Z = was
    def world(s, P): return np.asarray(P, float) * s.Z @ s.R.T + s.T
    @contextmanager
    def indoors(s):
        """Whatever is made inside this block is kept under a roof."""
        was, s.dry = s.dry, True
        try: yield s
        finally: s.dry = was
    def _add(s, V, q, tint, glow=0., soft=False, loc=None, half=(9., 9., 9.), kind=None, own=None):
        kind = kind or kind_of(tint, glow); kind = DRY.get(kind, kind) if s.dry else kind; super()._add(s.world(V), q, tint, glow, soft, (V if loc is None else loc) * s.Z, np.asarray(half, float) * s.Z, kind, own)
    def put(s, w, at, yaw=0., size=1., tilt=0., roll=0.):
        """Set a finished sub-model down here, once or many times, with its cloths, lamps and belongings."""
        at = np.asarray(at, float).reshape(-1, 3); n = len(at); size = np.broadcast_to(np.asarray(size, float), (n,)); R = np.broadcast_to(s.R @ twn_turn(yaw, tilt, roll), (n, 3, 3)); T = s.world(at); Z = s.Z * size
        if w.v:
            V, F, C, G, O, SM, L, H, K = (np.concatenate(x) for x in (w.v, w.f, w.c, w.g, w.o, w.sm, w.l, w.h, w.k)); m = len(V); K = np.array([KINDS.index(DRY.get(n, n)) for n in KINDS])[K] if s.dry else K; s.v.append((np.einsum("nij,mj->nmi", R, V) * Z[:, None, None] + T[:, None]).reshape(-1, 3)); s.f.append((F[None] + (np.arange(n) * m)[:, None, None]).reshape(-1, 4) + s.n); s.n += n * m
            for a, x in ((s.c, C), (s.g, G), (s.sm, SM), (s.k, K)): a.append(np.concatenate([x] * n) if n > 1 else x)
            s.o.append(((O[None] + s.r.random(n)[:, None] * (n > 1)) % 1.).ravel() if n > 1 else O); s.l.append((L[None] * Z[:, None, None]).reshape(-1, 3)); s.h.append((H[None] * Z[:, None, None]).reshape(-1, 3))
        if isinstance(w, Twn):
            for i in range(n):
                if w.cl: s.cloth_(); [getattr(s.cl, a).extend(getattr(w.cl, a)) for a in ("c", "g", "o", "sm", "l", "h", "k", "w")]; s.cl.v += [v * Z[i] @ R[i].T + T[i] for v in w.cl.v]; s.cl.d += [d * Z[i] @ R[i].T for d in w.cl.d]; s.cl.f += [f + s.cl.n for f in w.cl.f]; s.cl.n += w.cl.n
                s.lit += [(p * Z[i] @ R[i].T + T[i], e * Z[i] ** 2, c, q * Z[i]) for p, e, c, q in w.lit]; s.set_ += [(a, b, p * Z[i] @ R[i].T + T[i], R[i] @ q, z * Z[i], v) for a, b, p, q, z, v in w.set_]; s.more += [(f, R[i] @ q, p * Z[i] @ R[i].T + T[i], z * Z[i]) for f, q, p, z in w.more]
    def cloth_(s):
        if s.cl is None: s.cl = Works(5); s.cl.w, s.cl.d = [], []
    def slab(s, C, X, Y, Z, tint, glow=0., kind="wood", own=None):
        """Boards lying any way: centre, and the full length, width and thickness as vectors."""
        C, X, Y, Z = np.broadcast_arrays(*(np.asarray(a, float).reshape(-1, 3) for a in (C, X, Y, Z))); k = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]) / 2.; l = np.stack([np.linalg.norm(a, axis=1) for a in (X, Y, Z)], 1); i = np.argsort(-l, 1, kind="stable")
        loc = np.take_along_axis(k[None] * l[:, None], np.broadcast_to(i[:, None], (len(C), 8, 3)), 2); s._add(C[:, None] + k[None, :, :1] * X[:, None] + k[None, :, 1:2] * Y[:, None] + k[None, :, 2:] * Z[:, None], np.array([(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]), tint, glow, False, loc, np.take_along_axis(l, i, 1) / 2, kind, own)
    def lamp(s, at, power=30., color="#ffc083", r=.12): s.lit.append((s.world(at), power * s.Z ** 2, color, r * s.Z))
    def set(s, name, at, yaw=0., size=1., seed=0, tilt=0., roll=0., swing=0.):
        """Stands a prop from KIT here as a copy, so that a thousand cost no more than one. swing: how far the wind rocks it."""
        at = np.asarray(at, float).reshape(-1, 3); f = lambda x: np.broadcast_to(np.asarray(x, float), (len(at),)); R = s.R @ twn_turn(f(yaw), f(tilt), f(roll)); z = f(size) * s.Z; s.set_ += [(name, int(q), p, R[i], z[i], w) for i, (p, q, w) in enumerate(zip(s.world(at), f(seed), f(swing)))]
    def child(s, make, at=(0, 0, 0)): s.more.append((make, s.R, s.world(at), s.Z))
    def hang(s, P, loose, tint, marks=(), side=None, kind="cloth", clip=None):
        """Cloth over the points P, rows downwards, columns left to right. loose: 0 tied, 1 free, one number per row or per point.
        marks: (what, across, down, height, tint) printed on it in metres from its top middle; clip keeps only what lies between two such places across."""
        s.cloth_(); P = np.asarray(P, float); n, m = P.shape[:2]; L = np.broadcast_to(np.asarray(loose, float)[:, None] if np.ndim(loose) == 1 else np.asarray(loose, float), (n, m)); N = normals(P); D = N if side is None else np.broadcast_to(np.asarray(side, float), P.shape); k, own = s.cl, s.r.random(); W, H = np.linalg.norm(np.diff(P, axis=1), axis=2).sum(1).mean(), np.linalg.norm(np.diff(P, axis=0), axis=2).sum(0).mean(); off = 0. if clip is None else (clip[0] + clip[1]) / 2
        k.sheet(s.world(P), tint, 0., True, kind, np.full((n, m), own)); k.w.append(L.ravel()); k.d.append((D @ s.R.T * s.Z).reshape(-1, 3))
        for what, x0, y0, size, ink in marks:
            G, q = glyph(what); size = size / max(np.ptp(G, 0))
            for V, q in twn_fine(G, q, .035 / size):
                x, y = x0 + V[..., 0] * size - off, y0 - V[..., 1] * size; ok = (x.max(1) > -W / 2 + .004) & (x.min(1) < W / 2 - .004); x, y = np.clip(x[ok], -W / 2 + .003, W / 2 - .003), y[ok]
                if not len(x): continue
                i, j = y.ravel() / H * (n - 1), (x.ravel() / W + .5) * (m - 1); p, a = twn_sample(P, i, j), twn_sample(N, i, j)
                for e in (.0035, -.0035): k._add(s.world(p + a * e).reshape(*x.shape, 3), q, ink, 0., True, None, (9., 9., 9.), kind, np.full(x.shape, own)); k.w.append(twn_sample(L, i, j)); k.d.append((twn_sample(D, i, j) @ s.R.T * s.Z).reshape(-1, 3))
    def done(s, name, col=None, mat=None, at=None, yaw=0.):
        if col is not None and (s.cl or s.lit or s.set_ or s.more): sub = bpy.data.collections.new(name); col.children.link(sub); col = sub
        o = super().done(name, col, mat, at, yaw); kids = []; home = col or S.collection
        if s.cl: c = s.cl.done(name + " cloth", col); tag(c, "loose", np.concatenate(s.cl.w)); tag(c, "side", np.concatenate(s.cl.d), "FLOAT_VECTOR"); c.modifiers.new("Wind", "NODES").node_group = twn_flutter(); kids.append(c)
        for p, e, c, r in s.lit: l = bpy.data.objects.new(name + " lamp", twn_lamp(e, c, r)); home.objects.link(l); l.location = p; l.visible_camera = False; kids.append(l)
        if s.set_:
            R = np.array([q[3] for q in s.set_]); d = dots(name + " things", np.array([q[2] for q in s.set_])); tag(d, "kind", [twn_thing(*q[:2]) for q in s.set_], "INT"); tag(d, "rot", np.column_stack([np.arctan2(R[:, 2, 1], R[:, 2, 2]), np.arcsin(np.clip(-R[:, 2, 0], -1, 1)), np.arctan2(R[:, 1, 0], R[:, 0, 0])]), "FLOAT_VECTOR"); tag(d, "size", [q[4] for q in s.set_]); tag(d, "swing", [q[5] for q in s.set_]); tag(d, "phase", np.random.default_rng(len(R)).random(len(R)))
            d.modifiers.new("Set down", "NODES").node_group = twn_setting(); kids.append(d); col is not None and (S.collection.objects.unlink(d), col.objects.link(d))
        for f, R, T, z in s.more:
            for x in np.atleast_1d(f()): x.matrix_basis = Matrix([[*(R[i] * z), T[i]] for i in range(3)] + [[0, 0, 0, 1]]) @ x.matrix_basis; kids.append(x); col is not None and x.name not in col.objects and (S.collection.objects.unlink(x), col.objects.link(x))
        for x in kids: x.parent = o
        return o
def twn_again(o, at, yaw=0., k=1., lamps=True):
    """Another copy of a finished building with all that belongs to it, sharing its geometry."""
    c = bpy.data.objects.new(o.name, o.data); S.collection.objects.link(c); c.location = at; c.rotation_euler = (0, 0, yaw); c.scale = (k,) * 3
    for x in o.children:
        if x.type == "LIGHT" and not lamps: continue
        y = x.copy(); S.collection.objects.link(y); y.parent = c
    return c
TWN_OUT = set()
def got(name, seed=0):
    if (name, seed) not in KEPT: k = Twn(seed * 7 + 11); k.dry = name[:4] == "twn_" and name[4:] not in TWN_OUT; KIT[name](k, np.random.default_rng(seed * 13 + 5)); KEPT[name, seed] = k
    return KEPT[name, seed]
def twn_text(k, text, at, size, tint="#1a1412", yaw=0., kind="townink", bend=0., down=True, gap=1.12, glow=0.):
    """Lettering or crests, each `size` high, centred on the first one and running down (or centred across)."""
    n = len(text); c, s_ = math.cos(yaw), math.sin(yaw)
    for i, ch in enumerate(text): o = (0, 0, -i * size * gap) if down else ((i - (n - 1) / 2) * size * gap * c, (i - (n - 1) / 2) * size * gap * s_, 0); write(k, (ch,), np.asarray(at, float) + o, size * (1. if ch[:1] == "@" else 2.8), tint, yaw, kind, bend, glow)

# ---------------------------------------------------------------- stones and boards
def twn_rough(i=0, e=10., bump=.05, n=5):
    """A dressed block one unit across, its edges worn round (small e: rounder)."""
    key = "rough", i, e, bump, n
    if key not in TWN:
        u = np.linspace(-1, 1, n); a, b = (x.ravel() for x in np.meshgrid(u, u, indexing="ij")); o = np.ones(n * n); V = np.concatenate([np.stack(f, 1) for f in ((a, b, o), (b, a, -o), (o, a, b), (-o, b, a), (b, o, a), (a, -o, b))]); q = np.concatenate([grid(n, n) + j * n * n for j in range(6)]); V, inv = np.unique(np.round(V, 5), axis=0, return_inverse=True); V = V / ((np.abs(V) ** e).sum(1) ** (1 / e))[:, None]
        d = np.stack([np.asarray(fbm3(*(V * 1.3 + i * 7.7 + j * 31).T, 3, i + j * 9)) for j in range(3)], 1); TWN[key] = (V + d * bump * 2) / 2, inv.ravel()[q]
    return TWN[key]
def twn_stones(k, C, size, tint="#8a857a", yaw=0., tilt=0., roll=0., e=10., bump=.05, n=5, kind="stone", kinds=6):
    """Separate stones, every one a little different."""
    C = np.asarray(C, float).reshape(-1, 3); m = len(C); f = lambda x: np.broadcast_to(np.asarray(x, float), (m,)); size = np.broadcast_to(np.asarray(size, float), (m, 3)); w = k.r.integers(0, kinds, m); t = np.broadcast_to(np.asarray(C_(tint) if isinstance(tint, str) else tint, float), (m, 3)) * k.r.uniform(.78, 1.2, (m, 1)); y, p, q = f(yaw), f(tilt), f(roll)
    for i in np.unique(w): j = w == i; k.stamp(*twn_rough(int(i), e, bump, n), C[j], size[j], t[j], y[j], p[j], q[j], kind)
def twn_footing(k, w, h=.22, d=.32, tint="#7d786d", gap=.62, z=0.):
    """The row of cut stones a house stands on, along x."""
    r = k.r; n = max(1, int(round(w / gap))); e = np.linspace(-w / 2, w / 2, n + 1) + np.r_[0, r.uniform(-.09, .09, n - 1), 0]; L = np.diff(e); twn_stones(k, np.column_stack([(e[1:] + e[:-1]) / 2, r.normal(0, .012, n), z + h / 2 + r.normal(0, .006, n)]), np.column_stack([L - .012, np.full(n, d), np.full(n, h)]), tint)

# ---------------------------------------------------------------- walls: a frame of posts, and what stands between them
def twn_frame(k, xs, h, tint=tSTAIN, s=.13, rails=(), head=.2, sill=True, pads=True):
    """Posts at xs, a sill, a head beam, and thin rails pegged through the posts at the given heights."""
    r = k.r; xs = np.asarray(xs, float); n = len(xs); A = np.column_stack([xs, 0 * xs, 0 * xs]); j = lambda: r.normal(0, .004, (n, 3)) * (1, 1, 0); a, b = xs[0] - s * .9, xs[-1] + s * .9; k.beam(A + j(), A + UP * h + j(), s, s, tint)
    sill and k.beam((a, 0, .065), (b, 0, .065), s * 1.2, .13, tint); head and k.beam((a, 0, h - head / 2), (b, 0, h - head / 2), s * 1.12, head, tint)
    for q in rails: k.beam((a, -.03, q), (b, -.03, q), .05, .1, tint); k.box(A + (0, -s * .52, q), (.03, .02, .055), tint)
    pads and twn_stones(k, A - UP * .05, (s * 1.9, s * 1.9, .16), "#77736a", r.uniform(0, 3, n), e=4.)
def twn_plaster(k, w, h, tint=tCLAY, patch=None, y=-.015):
    """A clay wall between two posts, smoothed by hand. patch (x, z, size): there it has fallen off its split bamboo."""
    s = k.r.uniform(0, 90); wob = lambda X, Z: np.asarray(fbm2(X * 1.4 + s, Z * 1.4, 3, 1)) * .012
    if not patch: X, Z = np.meshgrid(np.linspace(-w / 2, w / 2, max(4, int(w / .22))), np.linspace(h, 0, max(4, int(h / .22)))); return k.sheet(np.stack([X, y + wob(X, Z), Z], -1), tint, kind="plaster")
    cx, cz, R = patch; n = 120; a = np.linspace(0, math.tau, n + 1); c, d = np.cos(a), np.sin(a); far = np.minimum(np.where(c > 0, w / 2 - cx, w / 2 + cx) / np.maximum(np.abs(c), 1e-6), np.where(d > 0, h - cz, cz) / np.maximum(np.abs(d), 1e-6)); e = lambda q, f: np.asarray(fbm2(np.cos(a) * f + q + s, np.sin(a) * f, 5, 3))
    r0 = np.minimum(R * (1 + .62 * e(0, .9) + .07 * e(5, 6.)) * (1 + .3 * np.abs(c)), far * .97); r1 = r0 * np.clip(.76 + .45 * e(9, 1.3) + .07 * e(3, 7.), .35, .95)
    def ring_(i, o, y0, t, m, lip): q = np.linspace(0, 1, m)[:, None] ** 1.5; X, Z = cx + (i * (1 - q) + o * q) * c, cz + (i * (1 - q) + o * q) * d; Y = y0 + wob(X, Z) + lip * np.r_[1., .15, np.zeros(m - 2)][:, None]; k.sheet(np.stack([X, Y, Z], -1)[::-1], t, kind="plaster")
    ring_(r0, far, y, tint, 14, .012); ring_(r1, r0 * 1.1, y + .014, "#7a5732", 6, .012); b = cx + np.array((-1, 1)) * R * 1.9; b = np.clip(b, -w / 2, w / 2); f = np.clip(cz + np.array((-1, 1)) * R * 1.6, .01, h - .01)
    x, z = np.arange(*b, .052), np.arange(*f, .047); k.pole(np.column_stack([x, 0 * x + y + .034, 0 * x + f[0]]), np.column_stack([x + k.r.normal(0, .009, len(x)), 0 * x + y + .034, 0 * x + f[1]]), .0085, tBAMB, m=5, kind="bamboo"); k.pole(np.column_stack([0 * z + b[0], 0 * z + y + .046, z]), np.column_stack([0 * z + b[1], 0 * z + y + .046, z + k.r.normal(0, .006, len(z))]), .0075, tBAMB, m=5, kind="bamboo"); k.sheet([[(b[0], y + .075, f[1]), (b[1], y + .075, f[1])], [(b[0], y + .075, f[0]), (b[1], y + .075, f[0])]], "#1a130e", kind="wood")
def twn_lap(k, w, h, tint=tSOOT, gap=.19, y=-.03, cleats=.46):
    """Lapped boards with notched cleats over them, as on the weather side of a house or a castle."""
    r = k.r; n = max(1, int(round(h / gap))); g = h / n; C, L = [], []
    for i in range(n): c = np.r_[-w / 2, np.sort(r.uniform(-w / 2 + .3, w / 2 - .3, int(w / 2.6 + r.random()))) if w > 1. else [], w / 2]; L.append(np.diff(c) - .004); C.append(np.column_stack([(c[1:] + c[:-1]) / 2, np.full(len(c) - 1, y - .012) + r.normal(0, .002, len(c) - 1), np.full(len(c) - 1, (i + .56) * g)]))
    C, L = np.concatenate(C), np.concatenate(L); k.slab(C, np.column_stack([L, 0 * L, r.normal(0, .003, len(L))]), (0, .03, g * 1.14), (0, .015, -.002), tint)
    if cleats: x = np.linspace(-w / 2 + .03, w / 2 - .03, max(2, int(w / cleats) + 1)); k.slab(np.column_stack([x, np.full(len(x), y - .044), np.full(len(x), h / 2)]), (.034, 0, 0), (0, 0, h), (0, .026, 0), tint)
def twn_planks(k, w, h, tint=tGREY, wide=.2, y=-.025, battens=True, ragged=0.):
    """Upright planks of uneven width, nailed to rails, with battens over the joints."""
    r = k.r; n = max(2, int(round(w / wide))); e = np.linspace(-w / 2, w / 2, n + 1) + np.r_[0, r.uniform(-.2, .2, n - 1) * w / n, 0]; L = np.diff(e); c = (e[1:] + e[:-1]) / 2; H = h - r.uniform(0, ragged + 1e-6, n); k.slab(np.column_stack([c, y + r.normal(0, .003, n), H / 2]), np.column_stack([L - .006, r.normal(0, .003, n), 0 * L]), np.column_stack([r.normal(0, .004, n), 0 * L, H]), (0, .018, 0), tint)
    if battens: k.slab(np.column_stack([e[1:-1], np.full(n - 1, y - .018), np.minimum(H[1:], H[:-1]) / 2]), (.04, 0, 0), np.column_stack([0 * e[1:-1], 0 * e[1:-1], np.minimum(H[1:], H[:-1])]), (0, .016, 0), tint)
    k.box(np.concatenate([np.column_stack([c + a * L * .3, np.full(n, y - .012), np.full(n, h * q)]) for q in (.12, .52, .9) for a in (-1, 1)]), (.013, .012, .013), tIRON, kind="metal")
def twn_lattice(k, w, h, cut="fine", tint=tSTAIN, y=-.045, d=.04, frame=True):
    """Wooden lattice, each trade with its own cut: fine, thick, family (tall slats with shorter children), grid, wide."""
    g, t = dict(fine=(.052, .022), thick=(.13, .064), family=(.054, .021), grid=(.125, .024), wide=(.17, .045))[cut]; n = max(2, int(round(w / g))); x = (np.arange(n) + .5) / n * w - w / 2; top = np.full(n, h); r = k.r
    if cut == "family": top[np.arange(n) % 4 != 1] = h * .72
    k.box(np.column_stack([x, y + r.normal(0, .0015, n), top / 2]), np.column_stack([np.full(n, t), np.full(n, d), top]), tint); q = np.arange(g, h, g) if cut == "grid" else h * np.array((.24, .7) if cut == "family" else (.2, .5, .8)); k.beam(np.column_stack([0 * q - w / 2, 0 * q + y + d * .3, q]), np.column_stack([0 * q + w / 2, 0 * q + y + d * .3, q]), d * .5, t if cut == "grid" else .04, tint)
    if frame: k.beam([(-w / 2, y, .03), (-w / 2, y, h - .03)], [(w / 2, y, .03), (w / 2, y, h - .03)], d * 1.35, .06, tint); k.box([(e * (w / 2 - .02), y, h / 2) for e in (-1, 1)], (.045, d * 1.35, h), tint)
def twn_screen(k, w, h, glow=1., cells=(3, 7), skirt=.3, tint="#7a5a3c", worn=.03):
    """One sliding screen of paper on thin bars, a board at its foot; a square here and there has been papered anew, and one is torn."""
    r = k.r; s = .032; k.box([(e * (w / 2 - s / 2), 0, h / 2) for e in (-1, 1)], (s, .03, h), tint); k.beam([(-w / 2, 0, z) for z in (.03, h - .022)], [(w / 2, 0, z) for z in (.03, h - .022)], .03, [.06, .044], tint); a, b, z0 = -w / 2 + s, w / 2 - s, .06
    if skirt: k.box((0, .004, .06 + skirt / 2), (w - s * 2, .01, skirt), tint, kind="planks"); z0 = .06 + skirt; k.beam((a, 0, z0), (b, 0, z0), .03, .036, tint)
    n, m = cells; x, z = np.linspace(a, b, n + 1), np.linspace(h - .044, z0 + .018, m + 1); k.box(np.column_stack([x[1:-1], np.full(n - 1, -.003), np.full(n - 1, (z[0] + z[-1]) / 2)]), (.0085, .015, z[0] - z[-1]), tint); k.beam(np.column_stack([np.full(m - 1, a), np.full(m - 1, 0.), z[1:-1]]), np.column_stack([np.full(m - 1, b), np.full(m - 1, 0.), z[1:-1]]), .014, .0085, tint)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n), np.arange(m), indexing="ij")); ok = r.random(len(i)) > worn * .4; i, j = i[ok], j[ok]; V = np.stack([np.stack([x[i + p], np.full(len(i), .008), z[j + q]], -1) for p, q in ((0, 0), (0, 1), (1, 1), (1, 0))], 1); o = np.clip(r.uniform(.3, .6) + r.normal(0, .035, len(i)) + (r.random(len(i)) < worn * 2) * .4, 0, 1); k._add(V, np.array([(0, 1, 2, 3)]), tPAPER, glow, False, None, (9., 9., 9.), "townlit", o)
def twn_shoji(k, w, h, glow=1., panels=2, open_=0., cells=(3, 7), skirt=.3, tint="#7a5a3c", y=.0, worn=.03):
    """Paper screens on two tracks between posts. open_ (0 to 1) slides the last one back over its neighbour, a negative value the first one."""
    p = w / panels
    for i in range(panels):
        x = -w / 2 + p * (i + .5) - (open_ * p * .93 if open_ > 0 and i == panels - 1 else open_ * p * .93 if open_ < 0 and i == 0 else 0)
        with k.here((x, y + .036 * (i % 2), 0)): twn_screen(k, p + .03, h, glow, cells, skirt, tint, worn)
    k.box([(0, y + .018, .012), (0, y + .018, h + .012)], [(w, .1, .024), (w, .1, .03)], tint)
def twn_slits(k, w, h, tint=tWASH, glow=0., y=-.03):
    """An upper window with bars as thick as a wrist, plastered over against fire."""
    n = max(4, int(w / .115)); x = (np.arange(n) + .5) / n * w - w / 2; a = np.linspace(0, math.tau, 9); s = np.stack([np.stack([x[:, None] + .034 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6, np.broadcast_to(y + .03 + .05 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6, (n, 9)), np.full((n, 9), z)], -1) for z in (0., h)], 1).reshape(n, 18, 3); k._add(s, grid(2, 9), tint, 0., True, None, (99., 9., 9.), "plaster")
    for z in (-.05, h + .05): k.box((0, y - .012, z), (w + .2, .16, .1), tint, kind="plaster")
    k.box([(e * (w / 2 + .05), y - .012, h / 2) for e in (-1, 1)], (.1, .16, h), tint, kind="plaster"); k.sheet([[(-w / 2, y + .16, h), (w / 2, y + .16, h)], [(-w / 2, y + .16, 0), (w / 2, y + .16, 0)]], tPAPER if glow else "#0d0a08", glow, False, "townlit" if glow else "wood")
def twn_shutter(k, w, h, out=.9, tint=tGREY, lattice=False, prop=True):
    """A shutter hung from its top edge and propped open with a stick."""
    a = out
    with k.here((0, -.07, h), roll=-a):
        with k.here((0, 0, -h)): (twn_lattice(k, w, h, "grid", tint, 0., .03) if lattice else twn_planks(k, w, h, tint, .19, 0., False)); k.beam([(-w / 2, .022, z) for z in (.12, h * .5, h - .1)], [(w / 2, .022, z) for z in (.12, h * .5, h - .1)], .024, .05, tint)
        k.pole([(-w * .36, -.02, 0), (w * .36, -.02, 0)], [(-w * .36, .03, 0), (w * .36, .03, 0)], .018, tIRON, m=6, kind="metal")
    if prop: x = w * .3; e = np.array((x, -.07 - math.sin(a) * h * .93, h - math.cos(a) * h * .93)); k.pole((x, -.05, .03), e, .013, tBAMB, m=6, kind="bamboo")
def twn_shutterbox(k, w=.95, h=1.9, tint=tGREY, y=-.06):
    """The narrow cupboard on the wall that swallows the night shutters; one still sticks out of it."""
    d = .2; k.box((0, y - d + .01, h / 2), (w, .016, h), tint, kind="planks"); k.box([(e * w / 2, y - d / 2, h / 2) for e in (-1, 1)], (.03, d, h), tint); k.box([(0, y - d / 2, 0), (0, y - d / 2 - .02, h)], [(w + .06, d + .02, .035), (w + .12, d + .08, .03)], tint); k.beam([(-w / 2, y - d - .006, h * q) for q in (.14, .5, .86)], [(w / 2, y - d - .006, h * q) for q in (.14, .5, .86)], .02, .05, tint)
    with k.here((w * .5 + .1, y - .1, .02)): twn_planks(k, .3, h - .08, tint, .15, 0., False)
def twn_blind(k, w, h, down=.7, tint="#b59a58", y=-.12):
    """A reed blind let down part of the way, the rest rolled up in its cords."""
    r = k.r; L = h * down; n = int(L / .0105); z = h - np.arange(n) * .0105; b = y + .012 * np.sin(np.linspace(0, 3, n)); j = r.normal(0, .0016, (n, 2)); k.pole(np.column_stack([np.full(n, -w / 2) + r.normal(0, .004, n), b, z + j[:, 0]]), np.column_stack([np.full(n, w / 2) + r.normal(0, .004, n), b, z + j[:, 1]]), .0042, tint, m=4, kind="bamboo"); R = .028 + .05 * math.sqrt(1 - down); c = (0, y - .01, h - L - R * .6)
    k.pole((-w / 2, *c[1:]), (w / 2, *c[1:]), R, tint, m=12, kind="bamboo"); k.box((0, y, h + .01), (w + .05, .03, .035), tint, kind="bamboo"); x = np.linspace(-w * .42, w * .42, max(2, int(w / .4) + 1))
    for q in x: k.path([(q, y - .008, h), (q, b[n // 2] - .008, h - L / 2), (q, y - .008, h - L)], .003, "#5b1f1a", 4, kind="cloth"); ring(k, (q, *c[1:]), R + .004, .004, "#5b1f1a", 10, "cloth", tilt=math.pi / 2)
    for q in (x[0], x[-1]): k.path([(q, y - .02, h), (q + .02, y - .05, h - L * .5), (q, y - .03, h - L - R * 2 - .16)], .004, "#8f2a20", 4, kind="cloth"); k.turned([(0, 0), (.012, -.01), (.016, -.09), (0, -.09)], (q, y - .03, h - L - R * 2 - .15), "#8f2a20", 7, kind="cloth")
def twn_noren(k, w, h, n=4, tint="#2b3a58", marks=(), y=-.2, z=2.1, rod=True, slack=1.):
    """A door curtain of n strips on a bamboo rod at height z. marks: (what, across, down, size, ink) for the whole curtain."""
    r = k.r; g = w / n; ph = r.uniform(0, 9)
    for i in range(n):
        a, b = -w / 2 + g * i + .004, -w / 2 + g * (i + 1) - .004; u, v = np.linspace(0, 1, 15), np.linspace(0, 1, max(8, int(h / .055))); U, V = np.meshgrid(u, v); f = V ** .8 * slack; c = r.uniform(-.5, .5); X = a + (b - a) * U + (U - .5) * V * .012 + V * V * c * .02; Y = y - .012 - f * (.03 * np.sin(U * 7.5 + ph + i * 2.1) + .013 * np.sin(U * 15 + i + ph * 2)) - f * .03 * (c + .5); Z = z - .02 - V * h - .008 * np.sin(U * math.pi) * 0; P = np.stack([X, Y, Z], -1)
        k.hang(P, (V ** 1.3 * .13), tint, marks, None, "cloth", (a, b)); [k.sheet([[(q - .018, y + .015, z + .016), (q + .018, y + .015, z + .016)], [(q - .018, y - .016, z + .018), (q + .018, y - .016, z + .018)], [(q - .018, y - .014, z - .035), (q + .018, y - .014, z - .035)]], tint, kind="cloth") for q in (a + .03, (a + b) / 2, b - .03)]
    if rod: k.pole((-w / 2 - .12, y, z), (w / 2 + .12, y, z), .014, tBAMB, m=8, kind="bamboo")
def twn_rail(k, w, h=.85, style="bars", tint=tSTAIN, y=0., cap=None):
    """A balcony rail between two posts: bars, boards with a cut-out, or crossed."""
    n = max(2, int(round(w / .9)) + 1); x = np.linspace(-w / 2, w / 2, n); A = np.column_stack([x, np.full(n, y), 0 * x]); k.beam(A, A + UP * h * .97, .06, .06, tint); k.beam([(-w / 2 - .12, y, z) for z in (h, h * .72, .1)], [(w / 2 + .12, y, z) for z in (h, h * .72, .1)], [.085, .035, .06], [.055, .045, .06], tint)
    if style == "bars": m = int(w / .13); q = (np.arange(m) + .5) / m * w - w / 2; k.box(np.column_stack([q, np.full(m, y), np.full(m, h * .41)]), (.022, .022, h * .6), tint)
    if style == "boards": k.box((0, y + .01, h * .41), (w, .014, h * .56), tint, kind="planks"); c = (x[1:] + x[:-1]) / 2; k.stamp(*DISC, np.column_stack([c, np.full(n - 1, y - .002), np.full(n - 1, h * .42)]), (.02, .06, .06), "#120d0a", -math.pi / 2, kind="wood")
    if style == "cross": a, b = x[:-1] + .03, x[1:] - .03; [k.beam(np.column_stack([a, np.full(n - 1, y + e * .008), np.full(n - 1, h * (.41 - e * .28))]), np.column_stack([b, np.full(n - 1, y + e * .008), np.full(n - 1, h * (.41 + e * .28))]), .02, .035, tint) for e in (-1, 1)]
    if cap: k.turned([(.045, 0), (.06, .02), (.05, .05), (.055, .08), (.02, .14), (0, .15)], (x[0], y, h), cap, 10, kind="towngilt"); k.turned([(.045, 0), (.06, .02), (.05, .05), (.055, .08), (.02, .14), (0, .15)], (x[-1], y, h), cap, 10, kind="towngilt")
def twn_skirt(k, w, h=.82, out=.4, tint="#9c8a55"):
    """The bowed skirt of split bamboo that keeps mud and dogs off a town wall."""
    n = int(w / .052); x = (np.arange(n) + .5) / n * w - w / 2; t = np.linspace(0, 1, 6); Y, Z = -.05 - out * np.sin(t * math.pi / 2) ** 1.5, h * (1 - t) ** 1.12
    for i in range(5): k.pole(np.column_stack([x, np.full(n, Y[i]), np.full(n, Z[i])]), np.column_stack([x, np.full(n, Y[i + 1]), np.full(n, Z[i + 1])]), .017, tint, m=5, kind="bamboo")
    for q in (.3, 2.2, 3.9): i = int(q); f = q - i; k.pole((-w / 2, Y[i] * (1 - f) + Y[i + 1] * f - .024, Z[i] * (1 - f) + Z[i + 1] * f), (w / 2, Y[i] * (1 - f) + Y[i + 1] * f - .024, Z[i] * (1 - f) + Z[i + 1] * f), .014, "#7a6638", m=6, kind="bamboo")

# ---------------------------------------------------------------- roofs. Every slope climbs away from the viewer: its eave runs along x at y = 0, z = 0
def twn_slope(run, rise, half, hollow=.07, sag_=.03, seed=0, uneven=.01):
    """A roof plane as a rule S(metres along the eave, share of the way up): a little hollow, sagging in the middle, never quite true."""
    def S(x, v): x, v = np.broadcast_arrays(np.asarray(x, float), np.asarray(v, float)); z = rise * (v - hollow * 4 * v * (1 - v)) - sag_ * (1 - (x / half) ** 2) * v + np.asarray(fbm2(x * .45 + seed * 9.1, v * run * .6 + seed, 2, seed)) * uneven; return np.stack([x, run * v, z], -1)
    S.half, S.run, S.length = half, run, math.hypot(run, rise); return S
def twn_tiles(k, S, tint="#4b4f58", p=.27, e=.235, top=None, eave=True):
    """Pantiles laid one by one: each lifts over the one below, some have slipped, some are newer than the rest."""
    r = k.r; n = max(2, int(round(2 * S.half / p))); p = 2 * S.half / n; m = max(1, int(round(S.length / e))); a = np.array((-.5, -.34, -.12, .12, .28, .4, .5, .57)) * p; h = np.array((.004, -.012, -.018, -.01, .014, .032, .03, .012)) * p / .27; x, j = (q.ravel() for q in np.meshgrid(-S.half + p * (np.arange(n) + .5), np.arange(m), indexing="ij"))
    if top is not None: ok = j / m < top(x) - .3 / m; x, j = x[ok], j[ok]
    q = len(x); x = x + r.normal(0, .003, q); d = np.where(r.random(q) < .012, -.05, 0.) * (j > 0) + r.normal(0, .003, q); v0, v1 = j / m + d / S.length, np.minimum((j + 1.13) / m, 1.) + d / S.length; N = facing(S, x, np.clip((v0 + v1) / 2, .004, .99))[:, None]; f = r.normal(0, .0028, (q, 1)) + r.normal(0, .004, (q, 1)) * a / p; X = x[:, None] + a; hh = [np.where((j == 0)[:, None], -.045 if eave else .01, h + .014) + f, h + .034 + f, h + .004 + f]
    V = np.concatenate([S(X, np.broadcast_to(v[:, None], X.shape)) + N * z[..., None] for v, z in zip((v0, v0, v1), hh)], 1); tone = np.asarray(C_(tint)) * (.8 + .4 * r.random((q, 1))) * np.where(r.random((q, 1)) < .03, (1.5, 1.35, 1.2), 1.)
    k._add(V, grid(3, 8), tone, 0., True, np.stack([np.tile(np.repeat((0, 0, e), 8)[None], (q, 1)), np.tile(np.tile(a, 3)[None], (q, 1)), np.concatenate(hh, 1)], -1), (99., 9., 9.), "tile")
    if eave: x = -S.half + p * (np.arange(n) + .93); o = 0 * x; k.stamp(*DISC, S(x, o) + facing(S, x, o + .004) * .034 - (0, .012, 0), .041 * p / .27, np.asarray(C_(tint)) * 1.1, -math.pi / 2, kind="tile", soft=False)
def twn_verge(k, S, tint="#4b4f58", sides=(-1, 1), r=.06):
    """The sloping edge of a tiled roof: a line of half-round tiles with a skirt below them."""
    for e in sides: v = np.linspace(0, 1, 12); x = np.full(12, e * (S.half - .02)); P = S(x, v); N = facing(S, x, np.clip(v, .004, .99)); C = steps_(P + N * .05, .27); k.pole(C[:-1], C[1:] + (C[1:] - C[:-1]) * .12, r * 1.08, tint, r * .9, 9, kind="tile"); k.stamp(*DISC, C[0] - (0, .01, 0), r * 1.15, tint, -math.pi / 2, kind="tile", soft=False); Q = [P + N * a + (e * b, 0, 0) for a, b in ((.05, .075), (-.1, .06), (-.1, .035), (.04, .03))]; k.sheet(np.stack(Q, 1), tint, 0., False, "tile")
def twn_shakes(k, S, tint="#7d7064", wide=.17, e=.26, stones=.5, battens=.95):
    """A roof of split boards held down by poles and river stones."""
    r = k.r; m = max(2, int(S.length / e))
    for j in range(m):
        n = max(3, int(2 * S.half / wide)); c = np.linspace(-S.half, S.half, n + 1) + np.r_[0, r.uniform(-.35, .35, n - 1) * wide, 0]; x, w = (c[1:] + c[:-1]) / 2, np.diff(c) - .006; v0 = np.clip(j / m + r.normal(0, .012, n) / S.length - (r.random(n) < .05) * .07 / S.length, -.03, 1); v1 = np.minimum(v0 + e * 1.9 / S.length, 1.); N = facing(S, x, np.clip((v0 + v1) / 2, .004, .99)); A, B = S(x, v0) + N * (.034 + r.uniform(0, .012, n))[:, None], S(x, v1) + N * .006
        k.slab((A + B) / 2, B - A, np.column_stack([w, r.normal(0, .006, n), r.normal(0, .004, n)]), N * .011, tint)
    g = np.arange(battens * .45, S.length - .1, battens); x = np.linspace(-S.half - .1, S.half + .1, 9)
    for q in g:
        v = np.full(9, q / S.length); N = facing(S, x, v); k.path(S(x, v) + N * .066 + r.normal(0, .004, (9, 3)), .021, "#6a5a48", 6, kind="bark"); n = int(2 * S.half / stones); c = np.linspace(-S.half + .2, S.half - .2, n) + r.normal(0, .07, n); z = np.full(n, q / S.length) + r.normal(.035, .02, n) / S.length; s = r.uniform(.12, .25, n); twn_stones(k, S(c, z) + facing(S, c, z) * (s * .28 + .045)[:, None], np.column_stack([s * 1.25, s, s * .62]), "#8b877d", r.uniform(0, 3, n), 0., .42, 3.2, .09)
def twn_under(k, S, wall, tint=tSTAIN, gap=.36, t=.052, every=False):
    """What a passer-by sees when looking up: boards on rafters, up to the wall at that share of the slope, and the edge board."""
    r = k.r; x, v = np.linspace(-S.half + .02, S.half - .02, 14), np.linspace(0, 1. if every else min(wall * 1.15, 1.), 5); X, Vv = np.meshgrid(x, v); N = facing(S, X, np.clip(Vv, .004, .99)); B = S(X, Vv); k.sheet((B - N * .034)[:, ::-1], tint, 0., True, "planks"); k.sheet(B - N * .006, tSOOT, 0., True, "wood"); k.sheet(np.stack([B[0] - N[0] * .006 + (0, -.004, 0), B[0] - N[0] * .07 + (0, -.004, 0), B[0] - N[0] * .07 + (0, .03, 0)]), tint, 0., False, "wood")
    x = np.linspace(-S.half + .09, S.half - .09, max(2, int(2 * S.half / gap))); n = len(x); o = np.full(n, .014); N = facing(S, x, o); A, C = S(x, o) - N * (.034 + t * .55), S(x, np.full(n, 1. if every else min(wall * 1.05, 1.))) - N * (.034 + t * .55); k.beam(A, C, t * .82, t, tint)
def twn_ridge(k, half, tint="#4b4f58", w=.24, h=.2, sag_=.03, layers=4, ends=True, base=.02):
    """The ridge: white mortar, courses of flat tile, a half-round on top and a carved end tile. It runs along x."""
    x = np.linspace(-half, half, 9); P = np.column_stack([x, 0 * x, base - sag_ * (1 - (x / half) ** 2)]); sweep_(k, P, [(-w * .62, -.05), (-w * .56, .035), (w * .56, .035), (w * .62, -.05)], "#cfc6b2", "plaster"); ridge_(k, P + (0, 0, .03), w, h, tint, layers)
    if ends: [oni(k, (e * (half + .04), 0, base - .08), 0. if e > 0 else math.pi, w * 1.75, tint) for e in (-1, 1)]
def twn_gutter(k, w, y, z, side=1, down=2.2, tint=tBAMB, basin=True):
    """Split bamboo under the eave, on iron hooks, running to a chain of little copper cups that hangs into a stone basin."""
    x = np.linspace(-w / 2, w / 2, 9); a = np.linspace(math.pi, math.tau, 7); fall_ = -side * x / w * .05; C = np.column_stack([x, np.full(9, y), z + fall_ + k.r.normal(0, .003, 9)])
    for q, f in ((.052, 1), (.045, -1)): P = C[:, None] + np.stack([0 * a, np.cos(a) * q, np.sin(a) * q], -1)[None]; k.sheet(P[:, ::f], tint, 0., True, "bamboo")
    h = np.linspace(-w / 2 + .3, w / 2 - .3, max(2, int(w / .9))); [k.path([(q, y + .07, z + .07), (q, y + .062, z - .01), (q, y, z - .062), (q, y - .06, z - .005), (q, y - .055, z + .03)], .006, tIRON, 5, kind="metal") for q in h]
    c = np.array((side * (w / 2 - .06), y, z - .08)); n = int(down / .12)
    for i in range(n): k.turned([(.012, -.09), (.018, -.085), (.037, .0), (.033, .0), (.012, -.075)], c - UP * (.12 * i + .03) + (k.r.normal(0, .003), k.r.normal(0, .003), 0), "#7c5a38", 9, kind="metal")
    k.pole(c, c - UP * .12 * n, .004, tIRON, m=4, kind="metal")
    if basin: b = c - UP * down; twn_stones(k, b - UP * .02, (.52, .46, .3), "#7f7a6e", e=5., bump=.06, n=9); k.turned([(0, .135), (.15, .135)], b, "#1b2a2c", 16, kind="glaze", sy=.85); ring(k, b + UP * .136, .165, .022, "#6f6a5f", 18, "stone", .85); twn_stones(k, b + np.column_stack([strew(k.r, 7, .1), np.full(7, .13)]), (.05, .04, .03), "#a8a294", k.r.uniform(0, 3, 7), e=3.)
def twn_weeds(k, S, n=7, tint="#7d8a3a"):
    """Grass that has seeded itself between the tiles."""
    r = k.r
    for c in range(n):
        x, v = r.uniform(-S.half, S.half) * .95, r.beta(1, 2.4) * .9; o = S(np.array([x]), np.array([v]))[0]; m = r.integers(5, 16); a = r.uniform(0, math.tau, m); l = r.uniform(.07, .24, m); d = np.column_stack([np.cos(a) * .5, np.sin(a) * .5, np.ones(m)]) * l[:, None]; q = np.column_stack([-np.sin(a), np.cos(a), 0 * a]) * .006; b = o + np.column_stack([strew(r, m, .05), np.full(m, .02)]); k._add(np.stack([b - q, b + q, b + d * .6 + q * .8, b + d + (0, 0, -.02)], 1), np.array([(0, 1, 2, 3)]), np.asarray(C_(tint)) * r.uniform(.6, 1.4, (m, 1)), 0., True, None, (9., 9., 9.), "townleaf")
def twn_pent(k, w, out=1.5, z=2.45, pitch=.4, posts=(), tint=tSTAIN, tile="#4b4f58", kind="tile", gutter=0, seed=1):
    """A pent roof over a shop front: z is the height of its eave, out how far it stands from the wall. Arms from the posts carry a beam, the beam carries the rafters."""
    S = twn_slope(out, out * pitch, w / 2, .03, .012, seed)
    with k.here((0, -out, z)):
        twn_tiles(k, S, tile) if kind == "tile" else twn_shakes(k, S); kind == "tile" and twn_verge(k, S, tile); twn_under(k, S, 1., tint, .32); twn_weeds(k, S, 2)
    top = z + out * pitch; k.beam((-w / 2, -.02, top + .07), (w / 2, -.02, top + .07), .13, .1, tile, kind="tile"); C = steps_(np.array([(-w / 2, -.06, top + .13), (w / 2, -.06, top + .13)]), .3); k.pole(C[:-1], C[1:] + (.03, 0, 0), .055, tile, .048, 8, kind="tile")
    b = .58; zb = z + out * pitch * (1 - b) - .15; k.beam((-w / 2 + .05, -out * b, zb), (w / 2 - .05, -out * b, zb), .1, .13, tint)
    for x in posts: k.beam((x, .06, zb - .11), (x, -out * b - .16, zb - .11), .085, .12, tint); q = np.array([(x, -.04, zb - .62), (x, -.1, zb - .4), (x, -.24, zb - .24), (x, -out * b * .8, zb - .17)]); k.beam(q[:-1], q[1:] + (q[1:] - q[:-1]) * .06, .06, .1, tint)
    gutter and twn_gutter(k, w - .1, -out - .035, z - .02, gutter, z - .25)
    return S
def twn_gable(k, w, d, z, pitch=.48, over=1.05, side=.42, tint=tSTAIN, tile="#4b4f58", kind="tile", wall=tCLAY, arms=(), ridge=(.26, .22), seed=0, back=None, gegyo_=True):
    """A house roof with its ridge along x over a plan that starts at y = 0 and is d deep. z is the top of the walls. Returns the height of the ridge."""
    back = over if back is None else back; H = w / 2 + side; hol = .05; lift = lambda o: .19 - (d / 2 + o) * pitch * (o / (d / 2 + o) - hol * 4 * o / (d / 2 + o) * (1 - o / (d / 2 + o))); zr = z + max(lift(o) + (d / 2 + o) * pitch for o in (over, back))
    for yaw, y, o in ((0., 0., over), (math.pi, d, back)):
        run = d / 2 + o; e0 = z + lift(o); S = twn_slope(run, zr - e0, H, hol, .035, seed + (yaw > 0)); v0 = o / run; deck = lambda q: S(np.array([0.]), np.array([(q + o) / run]))[0, 2] + e0
        with k.here((0, y - o if not yaw else y + o, e0), yaw):
            twn_tiles(k, S, tile) if kind == "tile" else twn_shakes(k, S); kind == "tile" and twn_verge(k, S, tile); twn_under(k, S, v0, tint); twn_weeds(k, S, 6 if kind == "tile" else 3); v = np.linspace(0, 1, 9)
            for e in (-1, 1): P = S(np.full(9, e * (H - .07)), v) - (0, 0, .13); sweep_(k, P, [(-.018, -.12), (-.018, .1), (.018, .1), (.018, -.12)], tint, "wood")
        with k.here((0, y, 0), yaw):
            zb = deck(-o * .55) - .19
            for q in arms: k.beam((q, .08, zb - .11), (q, -o * .62, zb - .11), .09, .12, tint)
            if len(arms): k.beam((-w / 2 - side * .7, -o * .55, zb), (w / 2 + side * .7, -o * .55, zb), .1, .11, tint)
            k.beam((-w / 2 - side * .8, .02, z - .02), (w / 2 + side * .8, .02, z - .02), .13, .16, tint)
            for e in (-1, 1): q = d * .25; zq = deck(q) - .2; k.beam((e * (w / 2 - .1), q, zq), (e * (H - .02), q, zq), .13, .15, tint); k.beam((e * (w / 2 + .02), q, z - .1), (e * (w / 2 + .02), q, zq), .12, .12, tint)
    with k.here((0, d / 2, zr)):
        twn_ridge(k, H + .02, tile, *ridge) if kind == "tile" else (k.path([(-H - .1, 0, .09), (0, 0, .06), (H + .1, 0, .09)], .085, tBAMB, 9, kind="bamboo"), [k.pole((x - .02, -.3, .02), (x + .02, .3, .02), .035, "#6a5a48", m=6, kind="bark") for x in np.arange(-H + .3, H, .8)])
        for e in (-1, 1):
            t = np.linspace(-1, 1, 21); q = d / 2 * t; h = zr - z; P = np.stack([np.column_stack([np.full(21, e * w / 2), q, np.full(21, -h - .05)]), np.column_stack([np.full(21, e * w / 2), q, -np.abs(q) * (h - .05) / (d / 2) - .16])]); k.sheet(P if e < 0 else P[:, ::-1], wall, kind="plaster"); x = e * (w / 2 + .02); zq = -h * .5 - .28; k.beam((x, 0, -h), (x, 0, -.14), .12, .12, tint); k.beam([(x, -d * .5, -h), (x, -d * .25, zq)], [(x, d * .5, -h), (x, d * .25, zq)], .1, .16, tint); k.beam((e * (w / 2 - .1), 0, -.2), (e * (H - .02), 0, -.2), .13, .15, tint); gegyo_ and gegyo(k, (e * (H - .04), 0, -.2), 0. if e > 0 else math.pi, .34, tint)
    return zr
def twn_cap(k, P, wide=.62, rise=.17, tint="#4b4f58", e=.2, ends=True):
    """The little tiled roof on top of a wall, along any path, both slopes and a ridge."""
    P = np.asarray(P, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = l[-1]; d = np.gradient(P, axis=0) if len(P) > 2 else np.repeat(P[1:] - P[:1], 2, 0); d[:, 2] = 0; d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; n = np.column_stack([d[:, 1], -d[:, 0], 0 * d[:, 0]]); at = lambda A, x: np.stack([np.interp(x, l, A[:, i]) for i in range(3)], -1)
    for s in (1, -1):
        def S(x, v, s=s): x, v = np.broadcast_arrays(np.asarray(x, float), np.asarray(v, float)); q = L / 2 + x * s; return at(P, q) + at(n, q) * (s * wide / 2 * (1 - v))[..., None] + UP * (rise * v)[..., None]
        S.half, S.length, S.run = L / 2, math.hypot(wide / 2, rise), wide / 2; twn_tiles_flat(k, S, tint, e)
    twn_path = P + UP * (rise - .02); ridge_(k, twn_path, .2, .1, tint, 2)
    if ends: [oni(k, twn_path[i] + d[i] * f * .02 - UP * .05, math.atan2(d[i][1] * f, d[i][0] * f), .3, tint) for i, f in ((0, -1), (-1, 1))]
def twn_tiles_flat(k, S, tint, e):
    """Small tiles for wall caps, where the slope may bend and turn: pans with round covers and crested ends."""
    n = max(1, int(round(2 * S.half / .22))); p = 2 * S.half / n; x = -S.half + p * (np.arange(n) + .5); r = k.r; m = max(1, int(round(S.length / e))); th = np.linspace(math.pi, 0, 5)
    for X, a, h, lip in ((x, np.array((-.5, -.2, .2, .5)) * p, np.array((.03, .008, .008, .03)), .03), (x + p / 2, .05 * np.cos(th), .05 * np.sin(th) + .03, .0)):
        X, j = (q.ravel() for q in np.meshgrid(X, np.arange(m), indexing="ij")); v0, v1 = j / m, np.minimum((j + 1.15) / m, 1.); N = facing(S, X, np.clip((v0 + v1) / 2, .01, .98))[:, None]; q = len(X); f = r.normal(0, .002, (q, 1)); XX = np.clip(X[:, None] + a, -S.half, S.half); H = [np.broadcast_to(h - (.035 if lip else .02), XX.shape) + f, h + .012 + f, h + f]; V = np.concatenate([S(XX, np.broadcast_to(v[:, None], XX.shape)) + N * z[..., None] for v, z in zip((v0, v0, v1), H)], 1); k._add(V, grid(3, len(a)), np.asarray(C_(tint)) * r.uniform(.8, 1.2, (q, 1)), 0., True, np.stack([np.tile(np.repeat((0, 0, e), len(a))[None], (q, 1)), np.tile(np.tile(a, 3)[None], (q, 1)), np.concatenate(H, 1)], -1), (99., 9., 9.), "tile")
    c = np.clip(x + p / 2, -S.half, S.half); o = 0 * c; N = facing(S, c, o + .01); D = S(c, o) - S(c, o + .05); k.stamp(*DISC, S(c, o) + N * .04 + D / np.linalg.norm(D, axis=1)[:, None] * .012, .052, tint, np.arctan2(D[:, 1], D[:, 0]), kind="tile", soft=False); k.sheet(np.stack([S(np.linspace(-S.half, S.half, max(2, n)), v) - UP * .012 for v in (0., 1.)]), "#2b211b", kind="wood")

# ---------------------------------------------------------------- small things: goods, furniture, clutter. They join KIT under names that start with twn_
MON = {}
def twn_crest(name):
    """House crests as flat shapes, usable wherever a letter is: @plum @stars @tortoise @well @fan @comma @leaf @hill @drop."""
    if name in GLYPH: return name
    V, F, n = [], [], 0
    def add_(v, f): nonlocal n; V.append(np.asarray(v, float)); F.append(np.asarray(f) + n); n += len(v)
    def disc(x, y, r, m=24, sy=1.): a = np.arange(m) / m * math.tau; add_(np.vstack([(x, y), np.column_stack([x + r * np.cos(a), y + r * sy * np.sin(a)])]), [(0, i + 1, i + 2, (i + 2) % m + 1) for i in range(0, m, 2)])
    def band(P0, P1): m = len(P0); add_(np.vstack([P0, P1]), [(i, i + 1, i + 1 + m, i + m) for i in range(m - 1)])
    def loop(r0, r1, m=48, o=0., c=(0, 0)): a = np.linspace(0, math.tau, m + 1) + o; u = np.column_stack([np.cos(a), np.sin(a)]); band(np.asarray(c) + u * r0, np.asarray(c) + u * r1)
    if name == "@plum": loop(.5, .445); [disc(.235 * math.cos(a), .235 * math.sin(a), .132) for a in math.pi / 2 + np.arange(5) * math.tau / 5]; disc(0, 0, .075, 12)
    if name == "@stars": loop(.5, .44); [disc(.21 * math.cos(a), .21 * math.sin(a), .165) for a in math.pi / 2 + np.arange(3) * math.tau / 3]
    if name == "@tortoise": loop(.5, .43, 6, math.pi / 6); loop(.36, .3, 6, math.pi / 6); disc(0, 0, .17)
    if name == "@well": [band(np.array([(-.5, y - .055), (.5, y - .055)]), np.array([(-.5, y + .055), (.5, y + .055)])) for y in (-.2, .2)]; [band(np.array([(x - .055, -.5), (x - .055, .5)]), np.array([(x + .055, -.5), (x + .055, .5)])) for x in (-.2, .2)]
    if name == "@fan": [band(np.array([(0, -.42), (.92 * math.cos(a) * .5, -.42 + .92 * math.sin(a))]), np.array([(0, -.42), (.92 * math.cos(a + .27) * .5, -.42 + .92 * math.sin(a + .27))])) for a in np.linspace(.5, math.pi - .77, 6)]
    if name == "@comma":
        for o in np.arange(3) * math.tau / 3 + math.pi / 2: t = np.linspace(0, 1, 16); a = o + t * 2.3; R = .245 + .16 * t; w = .135 * (1 - t) ** .75; u = np.column_stack([np.cos(a), np.sin(a)]); band(u * (R - w)[:, None], u * (R + w * .9)[:, None]); disc(.245 * math.cos(o), .245 * math.sin(o), .13)
        loop(.5, .455)
    if name == "@leaf": [band(*(np.column_stack([.5 * t * math.cos(a) - q * w * math.sin(a), .5 * t * math.sin(a) + q * w * math.cos(a)]) for q in (-1, 1))) for a in math.pi / 2 + np.array((-1.25, -.62, 0, .62, 1.25)) for t in (np.linspace(.04, 1, 9),) for w in (.115 * np.sin(np.clip(t * math.pi, 0, math.pi)) ** .8,)]; band(np.array([(-.012, -.4), (-.012, .05)]), np.array([(.012, -.4), (.012, .05)]))
    if name == "@hill": band(np.array([(-.5, -.12), (0, .34), (.5, -.12)]), np.array([(-.5, -.0), (0, .46), (.5, -.0)]))
    GLYPH[name] = np.concatenate(V), np.concatenate(F); return name
for n_ in "plum stars tortoise well fan comma leaf hill".split(): twn_crest("@" + n_)
def twn_prop(*seeds):
    """Registers one maker under several names: maker(k, r, *what)."""
    def reg(f): [KIT.__setitem__("twn_" + n, (lambda a: lambda k, r: f(k, r, *a))(a)) for n, a in seeds]; return f
    return reg
def twn_jug(k, at, prof, tint, m=26, kind="glaze", glaze=None, cut=.55):
    """A turned pot. Its glaze has run down over the bare clay and stopped where it liked."""
    p = np.asarray(prof, float); q = bend_(p, 5 * len(p)); q[:, 0] = np.maximum(q[:, 0], 0); k.turned(q, at, tint, m, kind=kind)
    if glaze: a = np.linspace(0, math.tau, m + 1); h = p[:, 1].max() * (cut - .16 * np.clip(np.asarray(fbm2(np.cos(a) * 1.8 + len(k.v), np.sin(a) * 1.8, 3, 7)) + .1, -.2, .6)); i = int(np.argmax(q[:, 1])); z = h[None] + (q[i, 1] - h)[None] * np.linspace(0, 1, 16)[:, None]; R = np.interp(z, np.maximum.accumulate(q[:i + 1, 1]) + np.arange(i + 1) * 1e-9, q[:i + 1, 0]) + .0022; k.sheet(np.stack([R * np.cos(a), R * np.sin(a), z], -1) + np.asarray(at, float), glaze, kind=kind)

# paper lanterns: they come on with light(lamps=…). Hung from the top at z = 0.
@twn_prop(*[("lamp_" + n, a) for n, a in dict(red=("祭", "#ff4d1c", .2, .5), amber=("福", "#ffb052", .2, .5), white=("月", "#ffdfa6", .19, .5), sake=("酒", "#ff5a20", .26, .66), noodle=("そば", "#ff4a1a", .22, .74), tea=("茶", "#ffc070", .19, .5), fish=("魚", "#ffd596", .22, .56), inn=("御宿", "#ffd28a", .22, .8), plain=("", "#ff8f3c", .16, .36), crest=("@plum", "#ffcf8a", .2, .54), small=("", "#ffb35a", .1, .22), long=("商売繁盛", "#ffd49a", .17, 1.05), ball=("", "#ffdcae", .24, .42), green=("", "#9fd07a", .15, .34), blue=("", "#8fc4e8", .15, .34), rose=("", "#ff9a94", .15, .34)).items()])
def twn_chochin(k, r, mark, tint, R, h):
    n = max(13, int(h / .026)) | 1; q = np.linspace(-1, 1, n); rr = R * (1 - .45 * np.abs(q) ** (3.4 if h > R * 2.2 else 2.3)) * (1 + .018 * (np.arange(n) % 2)); s = R / .2; z = -.1 * s - h / 2 - q * h / 2; k.turned(list(zip(rr, z)), (0, 0, 0), tint, 24, 3.4, kind="townlamp"); [k.turned([(0, y), (R * .6, y), (R * .62, y - .02 * s), (R * .6, y - .04 * s), (0, y - .04 * s)], (0, 0, 0), "#17100c", 18, kind="lacquer") for y in (-.072 * s, -.092 * s - h)]; k.path([(-.04 * s, 0, -.072 * s), (0, 0, -.012), (.04 * s, 0, -.072 * s)], .004, tIRON, 5, kind="metal")
    if R > .13: [k.path([(.026 * math.cos(a), .026 * math.sin(a), -.13 * s - h), (.032 * math.cos(a), .032 * math.sin(a), -.3 * s - h)], .004, "#a3221a", 3, kind="cloth") for a in np.arange(8) / 8 * math.tau]; k.blob((0, 0, -.15 * s - h), .04 * s, "#a3221a", kind="cloth")
    t = (mark,) if mark[:1] == "@" else mark; z_ = min(R * 1.05, h * .8 / max(len(t), 1))
    for y in (0, math.pi) if mark else (): twn_text(k, t, (0, 0, -.1 * s - h / 2 + (len(t) - 1) * z_ * .56), z_, "#1a0d08" if tint != "#ff4d1c" else "#2a0a06", y, "townink", R * 1.03)
@twn_prop(("bare_lantern", ()))
def twn_bare(k, r):
    """A lantern still waiting for its paper."""
    R, h = .2, .5; n = 15; q = np.linspace(-1, 1, n); [ring(k, (0, 0, -.1 - h / 2 - a * h / 2), R * (1 - .42 * abs(a) ** 3), .0035, tBAMB, 20, "bamboo") for a in q]; a = np.arange(6) / 6 * math.tau; [k.path(np.column_stack([R * (1 - .42 * np.abs(q) ** 3) * math.cos(b), R * (1 - .42 * np.abs(q) ** 3) * math.sin(b), -.1 - h / 2 - q * h / 2]), .003, tBAMB, 4, kind="bamboo") for b in a]; [k.turned([(0, y), (R * .6, y), (R * .6, y - .035), (0, y - .035)], (0, 0, 0), PINE_, 14, kind="wood") for y in (-.075, -.095 - h)]
@twn_prop(*[("standlamp" + n, a) for n, a in dict(_fish=("魚",), _greens=("青物",), _sake=("地酒",), _tea=("御茶",), _lanterns=("提灯",), _umbrellas=("和傘",), _cloth=("呉服",), _pottery=("陶器",), _tools=("刃物",), _noodles=("そば",), _inn=("御宿",), _plain=("",)).items()])
def twn_okiandon(k, r, text):
    """The lit sign box that stands on the street."""
    w, h = .34, .98; k.box([(a * w / 2, b * w / 2, h / 2) for a in (-1, 1) for b in (-1, 1)], (.034, .034, h), tSOOT); k.box([(0, 0, .16), (0, 0, h - .02), (0, 0, h * .5 + .01)][:2], (w + .02, w + .02, .034), tSOOT); k.box([(0, 0, h + .02), (0, 0, h + .05)], [(w + .1, w + .1, .024), (w * .5, w * .5, .03)], tSOOT); k.box([(0, 0, .03)], (w + .1, w + .1, .05), tSOOT)
    for a in range(4):
        with k.here((0, 0, 0), a * math.pi / 2): y = -w / 2 + .012; k.sheet([[(-w / 2, y, h - .04), (w / 2, y, h - .04)], [(-w / 2, y, .18), (w / 2, y, .18)]], tPAPER, 1.3, False, "townlit"); k.box([(0, y - .008, z) for z in (.18 + (h - .22) * .33, .18 + (h - .22) * .67)], (w, .008, .009), tSOOT) if a % 2 else twn_text(k, text, (0, y - .006, .18 + (h - .22) / 2 + (len(text) - 1) * .125), .2, "#1a0d08")

# fish
FISHES = dict(bream=("鯛", .38, (.36, .15), "#a83a2c", "#dd8a74", "#f1d9cb"), mackerel=("鯖", .36, (.2, .13), "#1f4a5a", "#9db0ae", "#e9e6da"), sweetfish=("鮎", .24, (.19, .1), "#5d5f38", "#b9b27a", "#ece7d2"), yellowtail=("鰤", .5, (.24, .15), "#2c4657", "#b7bfb8", "#eceae2"), salmon=("鮭", .8, (.25, .13), "#56646c", "#a9aeac", "#e3c4b4"))
def twn_fish(k, r, kind, L=None):
    """A fish worth buying: gill cover, eye, spined back fin, forked tail, scales. It lies along x with its nose to +x, upright, middle at the origin."""
    _, L0, (H, W), back, side, belly = FISHES[kind]; L = L or L0; n, m = 26, 19; t = np.linspace(0, 1, n); a = np.linspace(0, math.tau, m); h = np.interp(t, (0, .03, .1, .22, .36, .6, .82, .93, 1), (.03, .2, .56, .88, 1., .8, .38, .2, .22)) * H / 2 * L; w = np.interp(t, (0, .03, .12, .25, .4, .7, .9, 1), (.04, .3, .72, .98, 1., .7, .24, .1)) * W / 2 * L; x = (.5 - .93 * t) * L; c, s = np.cos(a), np.sin(a); Z = h[:, None] * np.sign(s) * np.abs(s) ** .9 * np.where(s < 0, .92, 1.); P = np.stack([np.repeat(x[:, None], m, 1), w[:, None] * np.sign(c) * np.abs(c) ** .85, Z], -1)
    q = s[None] * np.ones((n, 1)); T = t[:, None]; B, S_, L_ = (np.array(C_(v)) for v in (back, side, belly)); u = ss(.05, .62, q)[..., None]; v = ss(-.75, -.1, q)[..., None]; col = L_ * (1 - v) + S_ * v; col = col * (1 - u) + B * u
    if kind == "mackerel": col *= np.where((np.sin(T * 70 + 2.5 * np.sin(q * 7)) > .1) & (q > .15), .45, 1.)[..., None]
    if kind == "bream": col = np.where((np.asarray(hashed(np.arange(n)[:, None] + 0 * q, np.arange(m)[None] + 0 * q, 1, 3)) % 11 == 0)[..., None] & (q > 0)[..., None], np.array(C_("#7f9cc4")), col)
    if kind == "yellowtail": col = np.where((np.abs(q - .1) < .16)[..., None], np.array(C_("#c9a53a")), col)
    if kind == "salmon": col *= np.where((np.asarray(fbm2(T * 40, q * 6, 2, 3)) > .22) & (q > .2), .4, 1.)[..., None]
    col *= (1 - .55 * np.exp(-((T - .235 - .035 * q ** 2) / .012) ** 2) * (np.abs(q) < .85))[..., None]; k.sheet(P, col.reshape(-1, 3), kind="townfish"); fin = np.array(C_(back)) * .8 + np.array(C_(side)) * .2
    def fin_(t0, t1, z, tall, up, y=0., lean=.35): j = np.linspace(t0, t1, 12); X = (.5 - .93 * j) * L; b = np.interp(j, t, h) * z; e = tall * L * np.sin(np.linspace(.35, math.pi * .97, 12)) ** .7 * (1 - .16 * (np.arange(12) % 2)); k.sheet(np.stack([np.column_stack([X, 0 * X + y, b * .94]), np.column_stack([X - e * lean, 0 * X + y * 1.6 + .001, b + e * up])]), fin, 0., False, "townfish")
    fin_(.3, .78, 1., .085 if kind == "bream" else .05, 1); fin_(.62, .8, -1., .05, -1); fin_(.34, .42, -1., .07, -1)
    for e in (-1, 1): g = np.linspace(-.5, .5, 7); o = np.array((.225 * L, e * W * .46 * L, -.02 * L)); k.sheet(np.stack([np.repeat(o[None], 7, 0) + np.column_stack([0 * g, 0 * g, g * .03 * L]), o + np.column_stack([-np.cos(g) * .15 * L, 0 * g + e * .022 * L, np.sin(g) * .1 * L - .02 * L])]), fin * 1.15, 0., False, "townfish"); k.blob((.43 * L, e * W * .33 * L, H * .1 * L), .036 * L, "#c9b26a"); k.blob((.432 * L, e * W * .355 * L, H * .1 * L), .024 * L, "#0a0a0c")
    j = np.linspace(-1, 1, 15); k.sheet(np.stack([np.column_stack([np.full(15, -.42 * L), 0 * j, j * h[-1]]), np.column_stack([(-.52 - .06 * np.abs(j) ** 1.3 - .012 * (np.arange(15) % 2)) * L, .004 * np.sin(j * 9), j * H * .62 * L])]), fin, 0., False, "townfish")
KIT.update({"twn_" + n: (lambda n: lambda k, r: twn_fish(k, r, n))(n) for n in FISHES})
@twn_prop(("hung_salmon", ("salmon",)), ("hung_yellowtail", ("yellowtail",)))
def twn_hungfish(k, r, kind):
    """A whole salted fish hung up by a rope through its jaw."""
    L = .8 if kind == "salmon" else .66
    with k.here((0, 0, -.13 - L / 2), 0., -math.pi / 2): twn_fish(k, r, kind, L)
    k.path([(0, 0, 0), (.012, 0, -.06), (0, 0, -.12)], .008, ROPE, 5); ring(k, (0, 0, -.135), .03, .007, ROPE, 9, "rope", tilt=1.3)
@twn_prop(("tuna", ()))
def twn_tuna(k, r):
    """Half a tuna on its board, cut face forward, with the long knife beside it."""
    k.box((0, 0, .03), (1.35, .5, .06), "#b98f62", kind="planks"); k.box([(-.5, 0, -.02), (.5, 0, -.02)], (.08, .46, .05), PINE_); t = np.linspace(0, 1, 10); a = np.linspace(0, math.tau, 15); H = .17 * np.interp(t, (0, .3, .7, 1), (1., 1.02, .55, .12)); P = np.stack([np.stack([np.full(15, -.3 + .82 * q), .82 * h * np.cos(a), .22 + h * np.sin(a) * .95 - .03], -1) for q, h in zip(t, H)]); k.sheet(P, np.where(P[..., 2:].repeat(3, 2) > .15, np.array(C_("#27394a")), np.array(C_("#c5cdd0"))).reshape(-1, 3), kind="glaze")
    for q, c in ((1., "#e8b3a4"), (.93, "#a81f22"), (.3, "#7a1016")): k._add(np.stack([np.full(29, -.302 - (1 - q) * .004), np.r_[0, .14 * q * np.cos(np.arange(28) / 28 * math.tau)], .19 + np.r_[0, .162 * q * np.sin(np.arange(28) / 28 * math.tau)]], -1)[None], np.array([(0, i + 1, i + 2, (i + 2) % 28 + 1) for i in range(0, 28, 2)]), c, kind="glaze")
    k.sheet([[(.5, 0, .28), (.5, 0, .14)], [(.66, .01, .4), (.66, -.01, .03)]], "#27394a", kind="glaze"); k.box((-.52, -.12, .075), (.5, .035, .004), "#c9ced2", .2, kind="metal"); k.box((-.2, -.055, .078), (.18, .028, .022), PINE_, .2); [k.box((-.47, .05 + i * .055, .085), (.13, .04, .045), "#b3262a", .1 * i, kind="glaze") for i in range(3)]
@twn_prop(("shells", ()))
def twn_shells(k, r):
    tub(k, (0, 0, 0), .24, .27, .13, fill=(.5, "#26383a")); p = strew(r, 46, .21); k.blob(np.column_stack([p, .1 + .07 * (1 - (np.linalg.norm(p, axis=1) / .22) ** 2)]), np.column_stack([r.uniform(.05, .075, 46), r.uniform(.04, .06, 46), np.full(46, .024)]), np.array([C_(c) for c in ("#cdbfa4", "#8d7a66", "#4d4a4c", "#e6dcc6")])[r.integers(0, 4, 46)], r.uniform(0, 6, 46), r.normal(0, .5, 46), r.normal(0, .4, 46))
@twn_prop(("squid", ()))
def twn_squid(k, r):
    """Squid drying flat, split and stretched on a stick."""
    t = np.linspace(0, 1, 8)[:, None]; u = np.linspace(-1, 1, 7)[None]; W = .1 * np.interp(t, (0, .15, .8, 1), (.25, .95, 1., .8)); P = np.stack([u * W, .02 * np.cos(u * 2.5 + 1) * np.ones_like(t), -.04 - t * .27 * np.ones_like(u)], -1); k.sheet(P, "#d9a878", kind="glaze"); k.sheet(np.array([[(-.13, .01, -.09), (0, .012, -.04), (.13, .01, -.09)], [(-.06, .01, -.14), (0, .012, -.13), (.06, .01, -.14)]]), "#c98f60", kind="glaze"); [k.path([(x, .01, -.3), (x * 1.6 + r.normal(0, .01), .01, -.38), (x * 1.9 + r.normal(0, .02), .02, -.47 + r.normal(0, .02))], .007, "#c07f55", 5, r1=.002, kind="glaze") for x in np.linspace(-.05, .05, 8)]; k.pole((-.12, .012, -.12), (.12, .012, -.12), .004, tBAMB, m=4, kind="bamboo"); k.path([(0, 0, 0), (0, 0, -.05)], .003, ROPE, 4)
@twn_prop(("fishshelf", ()))
def twn_fishshelf(k, r):
    """A sloping tray of fish laid out on wet green leaves."""
    k.box((0, 0, .03), (.92, .62, .03), PINE_, kind="planks"); k.box([(0, -.31, .055), (0, .31, .055), (-.46, 0, .055), (.46, 0, .055)], [(.94, .02, .09), (.94, .02, .09), (.02, .62, .09), (.02, .62, .09)], PINE_); m = 40; p = np.column_stack([r.uniform(-.42, .42, m), r.uniform(-.27, .27, m), r.uniform(.05, .062, m)]); a = r.uniform(0, 6.3, m); d = np.column_stack([np.cos(a), np.sin(a), 0 * a]); k._add(leaves_(p - d * .09, d, np.tile(UP, (m, 1)) + r.normal(0, .15, (m, 3)), .2, .06), np.array([(0, 1, 2, 3)]), np.array(C_("#3f7030")) * r.uniform(.6, 1.4, (m, 1)), kind="townleaf")
    kind, n, z = [("bream", 6, 1.), ("mackerel", 8, 1.), ("sweetfish", 13, 1.), ("yellowtail", 5, .98)][int(r.integers(4))]; [add(k, "twn_" + kind, (-.4 + .8 * (i + .5) / n, r.normal(0, .015) - .02, .085 + .012 * (i % 2)), math.pi / 2 + r.normal(0, .1), z * r.uniform(.9, 1.05), 0, 0., r.choice((1.3, 1.45))) for i in range(n)]
    k.box((.3, -.33, .13), (.16, .008, .1), "#e9dcb8", 0., kind="wood"); twn_text(k, FISHES[kind][0], (.3, -.336, .13), .075, "#8f1c14")
@twn_prop(("octopus", ()))
def twn_octopus(k, r):
    """Boiled octopus curled in a tub."""
    tub(k, (0, 0, 0), .2, .23, .16, fill=(.4, "#3a2a2a"))
    for x, y in ((-.07, .03), (.08, -.04)):
        k.blob((x, y, .19), (.13, .12, .13), "#a83a34"); 
        for i in range(8): a = i / 8 * math.tau + x * 9; q = np.linspace(0, 1, 16); R = .06 + .09 * q; b = a + 2.6 * q ** 1.4; k.path(np.column_stack([x + R * np.cos(b) * (1 - .5 * q ** 3), y + R * np.sin(b) * (1 - .5 * q ** 3), .13 + .03 * np.sin(q * 7 + i) + .02 * q]), .019, "#b8483c", 7, r1=.003, kind="glaze")

# greens
def twn_round(tint, size, n, ribs=0, stalk="#5d6b34"):
    def make(k, r):
        a = np.linspace(0, math.tau, 37); v = np.linspace(0, math.pi, 15); f = 1 - .1 * (1 - np.abs(np.sin(a * ribs / 2))) ** 2 if ribs else 1 + 0 * a; stripe = np.tile((.55 + .6 * np.abs(np.sin(a * ribs / 2)) ** .5) if ribs else 1 + 0 * a, 15); V = np.stack([np.outer(np.sin(v), np.cos(a) * f), np.outer(np.sin(v), np.sin(a) * f), np.repeat(np.cos(v)[:, None], 37, 1) * (1 - .18 * np.exp(-(np.sin(v) / .35) ** 2))[:, None]], -1).reshape(-1, 3) / 2
        p = strew(r, n, size[0] * .62 * math.sqrt(n)); p = p[np.argsort(np.hypot(*p.T))]; z = np.full(n, size[2] / 2); 
        for i in range(n):
            q = p[:i]; hit = np.hypot(*(q - p[i]).T) < size[0] * .82 if i else np.zeros(0, bool); z[i] = (z[:i][hit].max() + size[2] * .74) if hit.any() else size[2] / 2
        C = np.column_stack([p, z]); s = np.asarray(size) * r.uniform(.85, 1.12, (n, 1)); k.stamp(V, grid(15, 37), C, s, (np.array(C_(tint)) * (r.uniform(.75, 1.25, (n, 1)) * stripe[None])[..., None]).reshape(-1, 3), r.uniform(0, 6, n), r.normal(0, .14, n), r.normal(0, .14, n), "glaze"); k.pole(C + (0, 0, 1) * s * .38, C + (0, 0, 1) * s * .38 + np.column_stack([r.normal(0, .01, (n, 2)), np.full(n, .04 + size[2] * .12)]), size[0] * .05, stalk, size[0] * .035, 6, kind="bamboo")
    return make
KIT.update(twn_pumpkins=twn_round("#d9772a", (.26, .26, .17), 9, 9), twn_squash=twn_round("#37512d", (.24, .24, .16), 8, 9), twn_melons=twn_round("#6f9442", (.25, .25, .24), 6, 10), twn_onions=twn_round("#c58a4a", (.085, .085, .08), 24, 0, "#a98a4d"))
@twn_prop(("leeks", ("#eef0dc", "#4f8a3a")), ("carrots", ("#e0641f", "#4c8a34")), ("burdock", ("#7a6148", "#5b6b3a")))
def twn_bundle(k, r, a, b):
    """A tied bundle of long vegetables lying across a counter."""
    n = 11; y, z = np.array([(i % 4 - 1.5) * .042 + (i // 4 % 2) * .021 for i in range(n)]), np.array([.024 + (i // 4) * .036 for i in range(n)]); L = .34; A = np.column_stack([np.full(n, -L) + r.normal(0, .012, n), y, z]); B = np.column_stack([np.full(n, .02), y, z]); t = .021 * r.uniform(.8, 1.15, n); k.pole(A, B, t * (.5 if a != "#eef0dc" else .95), a, t, 8, kind="glaze")
    [k.path([B[i], B[i] + (.14, r.normal(0, .015), .004), B[i] + (.3, r.normal(0, .05), r.normal(0, .015))], t[i], b, 6, r1=.004, kind="townleaf") for i in range(n)]; [ring(k, (x, 0, .06), .085, .006, "#c9ad74", 12, "straw", .68, tilt=math.pi / 2) for x in (-.18, 0.)]
@twn_prop(("mushrooms", ()))
def twn_mushrooms(k, r):
    k.box((0, 0, .012), (.56, .38, .02), PINE_, kind="planks"); k.box([(0, -.19, .03), (0, .19, .03), (-.28, 0, .03), (.28, 0, .03)], [(.58, .014, .05), (.58, .014, .05), (.014, .38, .05), (.014, .38, .05)], PINE_); n = 44; p = np.column_stack([r.uniform(-.25, .25, n), r.uniform(-.16, .16, n), np.full(n, .05)]); s = r.uniform(.6, 1.2, n); [k.turned([(0, .03 * q), (.024 * q, .024 * q), (.034 * q, .006 * q), (.026 * q, .0), (.009 * q, .002 * q), (.009 * q, -.02 * q)], c, ("#7a4a2a", "#a8713f", "#5d3a24")[i % 3], 9, kind="glaze") for i, (c, q) in enumerate(zip(p, s))]
@twn_prop(("chilies", ("#c4241a", (.024, .024, .075), 34)), ("garlic", ("#e6dcc4", (.055, .055, .05), 18)), ("driedpersimmons", ("#c8571d", (.058, .058, .075), 10)), ("corn", ("#dfa32c", (.05, .05, .17), 14)))
def twn_string(k, r, tint, size, n):
    """Food strung up to dry; it hangs from z = 0."""
    L = max(.5, n * size[2] * (.42 if n > 12 else 1.25)); k.path([(0, 0, 0), (.004, 0, -L * .5), (0, 0, -L)], .0045, ROPE, 4); z = -.07 - np.arange(n) / n * (L - .08); a = np.arange(n) * 2.4; o = size[0] * (.55 if n > 12 else .06); C = np.column_stack([np.cos(a) * o, np.sin(a) * o, z - size[2] * .3]); k.blob(C, np.asarray(size) * r.uniform(.85, 1.15, (n, 1)), np.array(C_(tint)) * r.uniform(.7, 1.25, (n, 1)), a, .5 * (n > 12), 0.); k.blob(C + (0, 0, size[2] * .48), (size[0] * .6, size[0] * .6, .012), "#5b4a2a", a, kind="townleaf")
@twn_prop(("sprouts", ()))
def twn_leafy(k, r):
    """Bunches of leafy greens in a shallow basket."""
    weave(k, (0, 0, 0), [(.22, 0), (.28, .05), (.3, .1)], rows=5)
    for j in range(5):
        c = np.array([*(strew(r, 1, .13)[0]), .09]); m = 26; a = r.uniform(0, math.tau, m); d = np.column_stack([np.cos(a) * .7, np.sin(a) * .7, r.uniform(.25, 1.1, m)]); k._add(leaves_(np.repeat(c[None], m, 0) + d * .02, d, np.column_stack([-d[:, 0], -d[:, 1], np.full(m, .8)]), r.uniform(.1, .19, m), r.uniform(.05, .09, m), .12), np.array([(0, 1, 2, 3)]), np.array(C_(("#4f8a2f", "#6fa53c", "#3c6f34")[j % 3])) * r.uniform(.7, 1.35, (m, 1)), kind="townleaf"); k.blob(c - (0, 0, .02), (.06, .06, .07), "#e9ecd4", kind="glaze")

# drink
@twn_prop(("ball", ()))
def twn_ball(k, r):
    """The ball of cedar sprigs a brewer hangs out when the new sake is ready. It hangs from z = 0."""
    n = 2600; d = ball(n, r); R = .27; g = np.clip(.5 + .5 * np.asarray(fbm3(*(d * 2.2).T, 3, 4)), 0, 1)[:, None]; k._add(leaves_(d * R * .82 + (0, 0, -.62), d + ball(n, r) * .55, ball(n, r), r.uniform(.05, .085, n), .011), np.array([(0, 1, 2, 3)]), (np.array(C_("#6d5a2a")) * g + np.array(C_("#4c6b2c")) * (1 - g)) * r.uniform(.55, 1.4, (n, 1)), kind="townleaf"); k.blob((0, 0, -.62), R * 1.75, "#2a2a16", kind="straw"); k.path([(0, 0, 0), (0, 0, -.36)], .012, ROPE, 6); k.sheet([[(-.2, -.04, -.17), (.2, -.04, -.17)], [(-.36, -.05, -.31), (.36, -.05, -.31)]], "#5a4a34", kind="planks"); k.sheet([[(-.36, .05, -.31), (.36, .05, -.31)], [(-.2, .04, -.17), (.2, .04, -.17)]], "#5a4a34", kind="planks"); k.box((0, 0, -.165), (.44, .1, .03), tSOOT)
@twn_prop(("flask_brown", ("#5a3a22", "#2a1a12", "酒")), ("flask_white", ("#e4dfd0", "#d8d2c0", "吟")), ("flask_green", ("#7d8f78", "#5d7060", "")))
def twn_flask(k, r, a, b, t): twn_jug(k, (0, 0, 0), [(0, .0), (.062, 0), (.078, .03), (.082, .1), (.066, .17), (.026, .225), (.02, .27), (.028, .295), (.02, .296), (.014, .27)], a, glaze=b, cut=.4); t and twn_text(k, t, (0, 0, .1), .075, "#efe6cf" if a == "#5a3a22" else "#26354f", 0., "townink", .084)
@twn_prop(("masu", ()))
def twn_masu(k, r):
    """Square cups in a pyramid."""
    s = .085
    for j in range(4):
        for x in range(4 - j):
            for y in range(3 - min(j, 2)): c = np.array(((x - (3 - j) / 2) * s * 1.06, (y - (2 - min(j, 2)) / 2) * s * 1.06, j * .058)); k.box([c + (0, 0, .004), c + (0, s / 2, .028), c + (0, -s / 2, .028), c + (s / 2, 0, .028), c + (-s / 2, 0, .028)], [(s, s, .008), (s, .008, .056), (s, .008, .056), (.008, s, .056), (.008, s, .056)], "#c9a06a")
@twn_prop(("cups", ()))
def twn_cups(k, r): [k.turned([(0, .004), (.016, .004), (.03, .036), (.027, .036), (.013, .01), (0, .01)], (*q, 0), c, 10, kind="glaze") for q, c in zip(np.array([(i % 5 * .075 - .15, i // 5 * .08 - .08) for i in range(15)]) + r.normal(0, .005, (15, 2)), ["#e6e0d0", "#5d7080", "#a8794a"] * 5)]
@twn_prop(("teajar", ("#4a2e1c", "#8a5a2c", "#b0402a")), ("teajar2", ("#6a4a30", "#3c5a48", "#c9a24a")), ("teajar3", ("#33261e", "#1d1613", "#2f4a7a")))
def twn_teajar(k, r, a, b, c):
    """A great jar for tea leaves, sealed with cloth and cord."""
    twn_jug(k, (0, 0, 0), [(0, 0), (.15, 0), (.2, .1), (.25, .32), (.255, .44), (.2, .58), (.12, .64), (.115, .7)], a, m=34, glaze=b, cut=.45); q = np.linspace(0, math.tau, 33); s = 1 + .06 * np.sin(q * 11); k.sheet(np.stack([np.stack([R * np.cos(q) * (s if i > 2 else 1), R * np.sin(q) * (s if i > 2 else 1), np.full(33, z)], -1) for i, (R, z) in enumerate(((.001, .735), (.09, .735), (.125, .7), (.135, .66), (.175, .6)))]), c, kind="cloth"); ring(k, (0, 0, .672), .131, .009, "#d9b25a", 20, "cloth"); [k.path([(.128, .02 * e, .67), (.2, .03 * e, .6), (.21, .05 * e, .5)], .006, "#d9b25a", 5, kind="cloth") for e in (-1, 1)]; [k.blob((.19 * math.cos(x), .19 * math.sin(x), .59), .035, b) for x in (.8, 2.4, 3.9, 5.5)]
@twn_prop(("canisters", ()))
def twn_canisters(k, r):
    """Lacquered tea tins with paper labels, in a row and a half."""
    for i in range(9): x, y, z = ((i - 2.5) * .15, 0, 0) if i < 6 else ((i - 7) * .16, 0, .2); c = ("#7a1c14", "#1c2a22", "#2a1a12", "#8a6a2c")[int(r.integers(4))]; k.turned([(0, 0), (.062, 0), (.064, .004), (.064, .13), (.067, .132), (.067, .185), (.05, .195), (0, .195)], (x, y, z), c, 16, kind="lacquer"); a = np.linspace(-.75, .75, 6) - math.pi / 2; k.sheet(np.stack([np.stack([x + .0655 * np.cos(a), y + .0655 * np.sin(a), np.full(6, z + q)], -1) for q in (.115, .03)]), "#e9dcb8", kind="cloth"); twn_text(k, "茶", (x, y, z + .073), .052, "#1a1412", 0., "townink", .067)
@twn_prop(("teachest", ()))
def twn_teachest(k, r):
    """An open chest of green tea with its scoop."""
    w, d, h = .52, .4, .36; k.box([(0, -d / 2, h / 2), (0, d / 2, h / 2), (-w / 2, 0, h / 2), (w / 2, 0, h / 2)], [(w, .02, h), (w, .02, h), (.02, d, h), (.02, d, h)], "#a8804f", kind="planks"); k.box([(a * w / 2, b * d / 2, h / 2) for a in (-1, 1) for b in (-1, 1)], (.034, .034, h + .01), tSOOT); n = 900; p = np.column_stack([r.uniform(-w / 2 + .02, w / 2 - .02, n), r.uniform(-d / 2 + .02, d / 2 - .02, n)]); z = h * .82 + .05 * np.exp(-((p[:, 0] / .16) ** 2 + (p[:, 1] / .13) ** 2)) + r.uniform(-.01, .012, n); a = r.uniform(0, 6.3, n); k.sheet([[(-w / 2, d / 2, h * .8), (w / 2, d / 2, h * .8)], [(-w / 2, -d / 2, h * .8), (w / 2, -d / 2, h * .8)]], "#4b5a2a", kind="straw"); k.slab(np.column_stack([p, z]), np.column_stack([np.cos(a), np.sin(a), r.normal(0, .4, n)]) * .026, np.column_stack([-np.sin(a), np.cos(a), 0 * a]) * .007, (0, 0, .003), np.array(C_("#5d7a30")) * r.uniform(.5, 1.5, (n, 1)), kind="straw"); k.path([(.05, -.05, h + .02), (.2, -.12, h + .1)], .012, tBAMB, 6, kind="bamboo"); k.box((-.0, -d / 2 - .012, h * .52), (.2, .006, .24), "#e9dcb8"); twn_text(k, "新茶", (0, -d / 2 - .018, h * .52 + .05), .09, "#8f1c14")
@twn_prop(("mill", ()))
def twn_mill(k, r): k.turned([(0, 0), (.24, 0), (.25, .03), (.25, .07), (.16, .075), (.15, .085), (.15, .15), (0, .15)], (0, 0, 0), "#77736a", 22, kind="stone"); k.turned([(0, .152), (.15, .152), (.15, .24), (.12, .25), (.03, .23), (0, .23)], (0, 0, 0), "#8a867c", 22, kind="stone"); k.pole((.14, 0, .2), (.26, 0, .2), .013, PINE_); k.pole((.25, 0, .19), (.25, 0, .3), .013, PINE_)

# umbrellas and fans
def twn_parasol(k, r, tint, band, open_=1., bare=False):
    """An oiled-paper umbrella: ribs, struts, a dark cap. Its handle runs down from the crown at z = 0."""
    m = 32; a = np.linspace(0, math.tau, m + 1); q = np.linspace(.03, 1, 7); R, H = .62 * open_, .24 + .5 * (1 - open_); fold = .035 * (np.arange(m + 1) % 2) * q[:, None]; P = np.stack([np.outer(q, np.cos(a)) * R, np.outer(q, np.sin(a)) * R, (-H * q ** 1.2)[:, None] - fold * .6], -1); c = np.where(((q > .6) & (q < .82))[:, None, None], np.array(C_(band)), np.array(C_(tint)))
    if not bare: k.sheet(P, np.broadcast_to(c, P.shape).reshape(-1, 3), kind="townleaf")
    [k.path(np.column_stack([q * R * math.cos(x), q * R * math.sin(x), -H * q ** 1.2 - .008]), .0032, tBAMB, 4, kind="bamboo") for x in a[:-1]]; [k.path([(0, 0, -.42), (.36 * R * math.cos(x), .36 * R * math.sin(x), -H * .36 ** 1.2 - .012)], .0028, tBAMB, 4, kind="bamboo") for x in a[:-1:2]]; k.path([(0, 0, .03), (0, 0, -.88)], .0115, tBAMB, 7, kind="bamboo"); k.turned([(0, .055), (.018, .05), (.03, .01), (.045, -.015), (.04, -.02)], (0, 0, 0), tSOOT, 12, kind="lacquer"); k.turned([(0, -.42), (.022, -.42), (.022, -.46), (0, -.46)], (0, 0, 0), tSOOT, 9, kind="lacquer"); k.path([(0, 0, -.7), (0, 0, -.88)], .0145, "#6b1c14", 7, kind="rope")
KIT.update({"twn_umbrella_" + n: (lambda a: lambda k, r: twn_parasol(k, r, *a))(a) for n, a in dict(red=("#c42a1c", "#f0e4c4"), indigo=("#24407a", "#e8dfc6"), gold=("#e0a032", "#f3e7c6"), plum=("#7a2f5a", "#e9d6c0"), green=("#4a7a3c", "#efe6c6"), cream=("#efe2bf", "#c4452a"), frame=("#efe2bf", "#efe2bf", 1., True)).items()})
@twn_prop(("umbrellabarrel", ()))
def twn_umbrellabarrel(k, r):
    add(k, "barrel", (0, 0, 0), 0, .8)
    for i, p in enumerate(strew(r, 9, .13)):
        c = ("#c42a1c", "#24407a", "#e0a032", "#7a2f5a", "#4a7a3c", "#efe2bf")[i % 6]
        with k.here((*p, .3), 0, r.normal(0, .1), r.normal(0, .1)): k.turned([(.012, 0), (.02, .02), (.045, .38), (.034, .52), (.016, .56), (.016, .6), (0, .6)], (0, 0, 0), c, 12, kind="cloth"); k.path([(0, 0, .58), (0, 0, .86)], .011, tBAMB, 6, kind="bamboo"); ring(k, (0, 0, .4), .046, .005, "#efe6d0", 10, "cloth")
def twn_foldfan(k, r, tint, ink, R=.3):
    """A folding fan, open, painted; it stands on its pivot at the origin and faces -y."""
    n = 24; a = np.linspace(math.radians(18), math.radians(162), n + 1); z = .012 * (np.arange(n + 1) % 2); P = np.stack([np.stack([q * R * np.cos(a), z * q - .004, q * R * np.sin(a)], -1) for q in (.42, .7, 1.)]); c = np.array(C_(tint)) * np.ones((3, n + 1, 1)); g = np.asarray(fbm2(np.cos(a) * 3 + R * 50, np.sin(a) * 3, 3, 2)); c[1] = np.where((g > .08)[:, None], C_(ink), c[1]); k.sheet(P[:, ::-1], c[:, ::-1].reshape(-1, 3), kind="cloth", soft=False); [k.path([(0, 0, 0), (R * .98 * math.cos(x), .004, R * .98 * math.sin(x))], .0035, tSOOT, 4, kind="bamboo") for x in a[::2]]; k.blob((0, -.004, 0), .018, tGOLD, kind="towngilt")
def twn_flatfan(k, r, tint, ink, t=""):
    """A round paper fan on a split bamboo handle, face to -y, its handle ending at the origin."""
    m = 26; a = np.linspace(0, math.tau, m + 1); c = np.array((0, 0, .27)); P = np.stack([np.stack([c[0] + q * .13 * np.cos(a), 0 * a, c[2] + q * .122 * np.sin(a)], -1) for q in (.02, .5, 1.)]); k.sheet(P[::-1], tint, kind="cloth"); ring_ = np.column_stack([.13 * np.cos(a), 0 * a, c[2] + .122 * np.sin(a)]); k.path(ring_, .0035, ink, 4, kind="cloth"); k.path([(0, 0, 0), (0, 0, .16)], .008, tBAMB, 6, kind="bamboo"); twn_text(k, (t,) if t[:1] == "@" else t, (0, -.004, .27), .13, ink)
KIT.update({"twn_fan_" + n: (lambda a: lambda k, r: twn_foldfan(k, r, *a))(a) for n, a in dict(gold=("#e2b045", "#2d5a3a"), red=("#c8301e", "#f0dfae"), blue=("#2d5590", "#e8e2cc"), white=("#efe8d4", "#c8301e")).items()}); KIT.update({"twn_uchiwa_" + n: (lambda a: lambda k, r: twn_flatfan(k, r, *a))(a) for n, a in dict(red=("#c8301e", "#f3e6c8", "祭"), blue=("#26457e", "#f3e6c8", "@plum"), white=("#efe8d4", "#26457e", "涼"), green=("#4f7f48", "#f3e6c8", "@leaf"), gold=("#e2b045", "#7a1c14", "@fan")).items()})
@twn_prop(("fanrack", ()))
def twn_fanrack(k, r):
    """A stand of round fans in three rows."""
    k.box([(e * .55, 0, .55) for e in (-1, 1)], (.04, .04, 1.1), tSTAIN); k.box([(e * .55, 0, .02) for e in (-1, 1)], (.06, .36, .04), tSTAIN)
    for j in range(3): z = .2 + j * .33; k.beam((-.58, 0, z), (.58, 0, z), .035, .035, tSTAIN); [add(k, "twn_uchiwa_" + ("red", "blue", "white", "green", "gold")[(i * 2 + j) % 5], (-.44 + i * .22, -.02, z - .06), r.normal(0, .06), .82, 0, r.normal(0, .05)) for i in range(5)]

# cloth
DYES = ("#2b3f66", "#983420", "#c48430", "#4c6b4a", "#5c3c60", "#ded1b2", "#35606a", "#7a2434", "#b9a466", "#3a3f4a")
def twn_roll(k, r, at, c, L=.4, R=.045, yaw=0.):
    """One bolt of cloth on its core, the loose end tucked under."""
    with k.here(at, yaw): a = np.linspace(-.6, math.tau * .98, 18); q = np.where(a < 0, R * (1 - a * .35), R); k.sheet(np.stack([np.stack([np.full(18, x), q * np.cos(a - 1.6), R + q * np.sin(a - 1.6)], -1) for x in (-L / 2, L / 2)]), c, kind="cloth"); [k.stamp(*DISC, (e * L / 2, 0, R), (.004, R * .97, R * .97), np.array(C_(c)) * .8, 0. if e > 0 else math.pi, kind="cloth", soft=False) for e in (-1, 1)]; k.box([(0, -R - .001, R)], (.05, .004, R * 1.6), "#efe6d0", kind="cloth")
@twn_prop(("bolts", ()))
def twn_bolts(k, r): [twn_roll(k, r, ((r.normal(0, .015)), (i - (4 - j) / 2) * .094, j * .082), DYES[int(r.integers(10))]) for j in range(4) for i in range(5 - j)]
@twn_prop(("boltshelf", ()))
def twn_boltshelf(k, r):
    """Shelves of folded cloth, colour beside colour. 1.7 m wide, its back at y = 0."""
    w, h = 1.7, 1.7; k.box([(e * w / 2, -.2, h / 2) for e in (-1, 0, 1)], (.04, .4, h), tSTAIN); z = np.linspace(.06, h, 6); k.box(np.column_stack([0 * z, 0 * z - .2, z]), (w, .4, .025), tSTAIN)
    for j in range(5):
        for s in (-1, 1):
            o = int(r.integers(10))
            for i in range(4): m = int(r.integers(3, 7)); x = s * w / 4 + (i - 1.5) * .19; c = DYES[(o + i) % 10]; k.box(np.column_stack([np.full(m, x) + r.normal(0, .004, m), np.full(m, -.22) + r.normal(0, .01, m), z[j] + .013 + .038 * (np.arange(m) + .5)]), np.column_stack([np.full(m, .165), np.full(m, .33), np.full(m, .035)]), np.array(C_(c)) * r.uniform(.75, 1.2, (m, 1)), kind="cloth")
@twn_prop(*[("robe_" + n, a) for n, a in dict(indigo=("#2b3d63", "#e0d6bd"), red=("#8f2c1e", "#e3c27e"), gold=("#b0822f", "#6b1c14"), green=("#3d5c4a", "#dccfa6"), violet=("#523a5c", "#dbbfc6")).items()])
def twn_robe(k, r, tint, mark):
    """A robe spread on its lacquer rack for all to see. 1.5 m wide, stands on the floor."""
    k.box([(e * .78, 0, .8) for e in (-1, 1)], (.035, .035, 1.6), "#1d1210", kind="lacquer"); k.box([(e * .78, 0, .03) for e in (-1, 1)], (.05, .42, .05), "#1d1210", kind="lacquer"); k.beam([(-.9, 0, 1.52), (-.78, 0, .2)], [(.9, 0, 1.52), (.78, 0, .2)], .036, .036, "#1d1210", kind="lacquer"); [k.box((e * .9, 0, 1.52), (.03, .05, .05), tGOLD, kind="towngilt") for e in (-1, 1)]
    def cloth_(x0, x1, z0, z1, n=54, m=46, y=-.03): u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)); X = x0 + (x1 - x0) * u; Z = z1 + (z0 - z1) * v; Y = y - .02 * v - .016 * np.sin(X * 26) * (.25 + v) - .01 * np.sin(X * 11 + 2); return np.stack([X, Y, Z], -1)
    for x0, x1, z0 in ((-.33, .33, .16), (-.72, -.335, .86), (.335, .72, .86)): P = cloth_(x0, x1, z0, 1.545); q = np.asarray(fbm2(P[..., 0] * 5 + 7, P[..., 2] * 5, 3, 5)); hem = P[..., 2] < z0 + .18 + .12 * np.sin(P[..., 0] * 7); c = np.where(((q > .22) & hem)[..., None], C_(mark), np.array(C_(tint)) * (1.15 - .5 * hem[..., None])); k.sheet(P, c.reshape(-1, 3), kind="cloth"); k.sheet(P[:9] * (1, -1, 1), tint, kind="cloth")
    k.sheet(np.stack([np.stack([x + np.array((-.03, .03)), np.full(2, -.055 - .01 * i), np.full(2, z)], -1) for i, (x, z) in enumerate(((-.06, 1.56), (.02, 1.3), (.05, .95), (.05, .2)))]), "#efe6d0", kind="cloth"); r_ = np.random.default_rng(3); n = 26; p = np.column_stack([r_.uniform(-.3, .3, n), np.full(n, -.085), r_.uniform(.2, .75, n)]); [k._add((GLYPH["@plum"][0] * s)[None] @ np.array([(1, 0, 0), (0, 0, 1)]) + c, GLYPH["@plum"][1], mark, kind="cloth") for c, s in zip(p, r_.uniform(.05, .13, n))]

# pots
@twn_prop(("bowlstack", ("#5d7a86", "#e4ddca")), ("bowlstack2", ("#8a4a2a", "#d9b98a")), ("bowlstack3", ("#2c3a55", "#cfd6da")))
def twn_bowlstack(k, r, a, b):
    for q in strew(r, 5, .17):
        n = int(r.integers(2, 8)); [k.turned([(0, .008), (.03, .0), (.034, .012), (.062, .035), (.075, .07), (.071, .07), (.055, .036), (0, .018)], (*q + r.normal(0, .002, 2), i * .026), a if (i + n) % 3 else b, 14, kind="glaze") for i in range(n)]
@twn_prop(*[("vase%d" % i, a) for i, a in enumerate((([(0, 0), (.07, 0), (.12, .1), (.13, .2), (.07, .32), (.05, .36), (.07, .4)], "#8a5a38", "#2d4a44"), ([(0, 0), (.09, 0), (.15, .14), (.14, .24), (.06, .3), (.055, .33)], "#b9a37c", "#5d3a22"), ([(0, 0), (.05, 0), (.06, .1), (.05, .3), (.035, .4), (.05, .44)], "#dcd8ca", "#2f5590"), ([(0, 0), (.11, 0), (.17, .1), (.18, .16), (.13, .22), (.12, .24)], "#4a3a30", "#a8862f"), ([(0, 0), (.1, 0), (.17, .16), (.19, .3), (.15, .42), (.1, .46), (.11, .5)], "#6f4a30", "#1f1a18")))])
def twn_vase(k, r, prof, a, b): twn_jug(k, (0, 0, 0), prof, a, glaze=b, cut=.42 + .2 * r.random())
@twn_prop(("plate_blue", ("#dfe3de", "#27467f")), ("plate_red", ("#e9dfc8", "#a8321f")), ("plate_green", ("#6f8a5e", "#33492e")))
def twn_plate(k, r, a, b):
    """A great dish on a wire stand, face to -y."""
    with k.here((0, 0, .17), 0, 0, math.pi / 2 - .22): k.turned([(0, 0), (.05, 0), (.06, .012), (.13, .02), (.165, .042), (.16, .048), (.12, .026), (0, .014)], (0, 0, 0), a, 28, kind="glaze"); [ring(k, (0, 0, z), R, .004, b, 28, "glaze") for z, R in ((.045, .156), (.026, .112))]; k._add(np.column_stack([GLYPH["@plum"][0] * .15, np.full(len(GLYPH["@plum"][0]), .019)])[None], GLYPH["@plum"][1], b, kind="glaze")
    [k.path([(e * .07, .09, 0), (e * .06, .0, .02), (e * .06, -.05, .015), (e * .06, -.055, .05)], .006, tSOOT, 5, kind="wood") for e in (-1, 1)]
@twn_prop(("strawcrate", ()))
def twn_strawcrate(k, r):
    """Bowls packed in straw, half unpacked."""
    add(k, "crate", (0, 0, 0)); n = 420; p = np.column_stack([r.uniform(-.28, .28, n), r.uniform(-.19, .19, n), r.uniform(.2, .37, n)]); a = r.uniform(0, 6.3, n); d = np.column_stack([np.cos(a), np.sin(a), r.normal(0, .5, n)]) * r.uniform(.05, .14, (n, 1)); k.pole(p - d, p + d, .0035, "#c9ae68", m=3, kind="straw"); [k.turned([(0, .008), (.03, 0), (.062, .035), (.075, .07), (.071, .07), (.055, .036), (0, .018)], (x, y, .31), c, 14, kind="glaze") for x, y, c in ((-.15, .05, "#5d7a86"), (.05, -.06, "#8a4a2a"), (.17, .07, "#dcd4bf"))]

# iron
def twn_blade(k, kind, at):
    """One edged tool hanging down from a nail at `at`, face to -y."""
    P = {"saw": ([(-.05, -.2), (.05, -.2), (.085, -.62), (-.085, -.62)], "#b9bec2"), "knife": ([(-.02, -.13), (.025, -.13), (.03, -.36), (-.02, -.42)], "#c6cbd0"), "cleaver": ([(-.05, -.12), (.05, -.12), (.055, -.32), (-.05, -.34)], "#b4babf"), "axe": ([(-.02, -.5), (.13, -.47), (.15, -.62), (-.02, -.58)], "#8d9296"), "chisel": ([(-.012, -.16), (.012, -.16), (.016, -.3), (-.016, -.3)], "#c6cbd0")}
    with k.here(at):
        if kind in P: q, c = P[kind]; q = np.array(q); k.sheet(np.array([[(q[0, 0], -.012, q[0, 1]), (q[1, 0], -.012, q[1, 1])], [(q[3, 0], -.012, q[3, 1]), (q[2, 0], -.012, q[2, 1])]]), c, kind="metal"); h = {"axe": .66}.get(kind, -q[0, 1] + .02); k.pole((0, -.014, -.01), (0, -.014, -h), .013, PINE_, .012, 7); kind == "saw" and k.box([(s * (.05 + .035 * i / 13), -.012, -.2 - .42 * i / 13) for i in range(14) for s in (-1, 1)], (.012, .002, .012), c, math.pi / 4, kind="metal")
        if kind == "sickle": a = np.linspace(-.3, 2., 12); C = np.array((-.02, -.014, -.36)); R = .15; k.sheet(np.stack([np.stack([C[0] + (R - w * np.linspace(1, .15, 12)) * np.sin(a), np.full(12, -.014), C[2] - (R - w * np.linspace(1, .15, 12)) * np.cos(a)], -1) for w in (0., .045)]), "#b9bec2", kind="metal"); k.pole((-.06, -.014, 0), (-.06, -.014, -.42), .013, PINE_, m=7)
        if kind == "pan": a = np.linspace(0, math.tau, 21); k.sheet(np.stack([np.stack([q * np.cos(a), np.full(21, -.01 - z), -.2 + q * np.sin(a)], -1) for q, z in ((.001, .05), (.12, .05), (.155, .0))]), tIRON, kind="metal"); k.path([(-.12, -.02, -.1), (0, -.02, .0), (.12, -.02, -.1)], .007, tIRON, 5, kind="metal")
@twn_prop(("toolboard", ()))
def twn_toolboard(k, r):
    """A board of blades for sale: saws, knives, sickles, axes. 1.7 m wide, 1.5 m high, its back at y = 0."""
    k.box((0, -.01, .8), (1.7, .02, 1.5), "#8a6a48", kind="planks"); k.beam([(-.87, -.02, 1.55), (-.87, -.02, .05)], [(.87, -.02, 1.55), (.87, -.02, .05)], .05, .06, tSTAIN); rows = (("saw", "saw", "axe", "saw", "axe", "saw", "axe"), ("knife", "cleaver", "sickle", "knife", "sickle", "cleaver", "knife", "sickle"), ("chisel",) * 5 + ("knife",) * 4 + ("chisel",) * 4)
    for row, z in zip(rows, (1.48, .82, .4)): n = len(row); [twn_blade(k, q, ((i - (n - 1) / 2) * 1.56 / n, -.024, z)) for i, q in enumerate(row)]; k.box([((i - (n - 1) / 2) * 1.56 / n, -.03, z) for i in range(n)], (.01, .03, .01), tIRON, kind="metal")
@twn_prop(("ironpots", ()))
def twn_ironpots(k, r): [k.turned(np.array([(0, 0), (.08, 0), (.14, .06), (.145, .12), (.12, .15), (.135, .165), (.125, .165), (.11, .15), (0, .15)]) * s, (*q, 0), tIRON, 18, kind="metal") for q, s in (((-.2, .05), 1.), ((.13, .1), 1.3), ((.02, -.17), .8))]; add(k, "kettle", (.3, -.15, 0), .5, 1.1); k.turned([(0, .165), (.11, .165), (.12, .175), (.03, .19), (0, .22)], (-.2, .05, 0), PINE_, 16, kind="planks")
@twn_prop(("hoes", ()))
def twn_hoes(k, r):
    """Hoes, rakes and spades standing in a barrel."""
    add(k, "barrel", (0, 0, 0), 0, .9)
    for i, p in enumerate(strew(r, 8, .16)):
        with k.here((*p, .1), r.uniform(0, 6), r.normal(0, .13), r.normal(0, .13)): h = r.uniform(1.25, 1.55); k.path([(0, 0, 0), (r.normal(0, .01), 0, h * .5), (0, 0, h)], .016, PINE_, 6); (k.slab((.07, 0, h - .07), (.035, 0, -.17), (0, .13, 0), (.007, 0, .002), "#7d8286", kind="metal") if i % 3 else [k.path([(0, y, h), (.06, y * 1.2, h - .02), (.08, y * 1.3, h - .12)], .005, "#7d8286", 4, kind="metal") for y in (-.07, -.025, .025, .07)]); i % 3 or k.beam((0, -.09, h), (0, .09, h), .03, .03, PINE_)
@twn_prop(("bins", ()))
def twn_bins(k, r):
    """A tray of little compartments with nails, hinges and rings."""
    w, d = .9, .5; k.box((0, 0, .02), (w, d, .02), PINE_, kind="planks"); k.box([(x, 0, .06) for x in np.linspace(-w / 2, w / 2, 5)], (.014, d, .09), PINE_); k.box([(0, y, .06) for y in (-d / 2, 0, d / 2)], (w, .014, .09), PINE_); n = 260; p = np.column_stack([r.uniform(-w / 2 + .02, w / 2 - .02, n), r.uniform(-d / 2 + .02, d / 2 - .02, n), r.uniform(.035, .07, n)]); a = r.uniform(0, 6.3, n); q = np.column_stack([np.cos(a), np.sin(a), r.normal(0, .3, n)]) * .028; k.pole(p - q, p + q, .003, "#6d7175", .002, 4, kind="metal")

# noodles
@twn_prop(("stove", ()))
def twn_stove(k, r):
    """A clay range with two boiling cauldrons and a fire under each. 1.5 m wide."""
    x = np.linspace(-.78, .78, 13); a = np.linspace(0, 1, 9); P = np.stack([np.stack([x * (1 - .06 * q ** 3), np.full(13, -.42 + .1 * q ** 4), np.full(13, .74 * q)], -1) for q in a]); k.sheet(P[::-1], "#cfbfa0", kind="plaster"); k.sheet(np.stack([P[-1], P[-1] * (1, 0, 1) + (0, .42, 0)])[::-1], "#c4b190", kind="plaster"); [k.box((e * .75, .0, .37), (.07, .76, .73), "#cfbfa0", kind="plaster") for e in (-1, 1)]
    for e in (-.37, .37): k.turned([(.3, 0), (.32, .02), (.29, .045)], (e, 0, .73), "#5b4a3a", 24, kind="plaster"); k.turned([(0, -.15), (.2, -.12), (.27, 0), (.29, .1), (.3, .1), (.285, 0)], (e, 0, .76), tIRON, 24, kind="metal"); k.turned([(0, .055), (.28, .055)], (e, 0, .76), "#b9b8a0", 20, kind="glaze"); a = np.linspace(0, math.pi, 9); k.sheet(np.stack([np.stack([e + q * np.cos(a), np.full(9, y), .08 + q * 1.15 * np.sin(a)], -1) for q, y in ((.19, -.445), (.155, -.44), (.15, -.3))]), "#3a2c22", kind="plaster"); k.sheet([[(e - .15, -.4, .27), (e + .15, -.4, .27)], [(e - .15, -.4, .07), (e + .15, -.4, .07)]], "#1a0f0a", kind="wood"); k.blob(np.column_stack([e + r.uniform(-.12, .12, 14), r.uniform(-.42, -.36, 14), r.uniform(.09, .16, 14)]), r.uniform(.03, .06, 14), "#ff6a1c", kind="paper", glow=7.); k.pole([(e - .06, -.62, .06), (e + .04, -.66, .05), (e + .02, -.6, .1)], [(e, -.36, .13), (e, -.34, .13), (e - .03, -.36, .16)], .022, "#4a3424", m=6, kind="bark")
    k.turned([(0, .02), (.26, .02), (.27, .04), (.05, .06), (.03, .1), (0, .1)], (.37, 0, .86), PINE_, 20, kind="planks"); [k.blob((-.37 + q[0], q[1], .82), (.05, .05, .02), "#f0ead6", kind="glaze") for q in strew(r, 12, .2)]
@twn_prop(("seiro", ()))
def twn_seiro(k, r):
    """Square trays of cold noodles, stacked."""
    for i in range(5): z = i * .075; k.box([(0, -.12, z + .03), (0, .12, z + .03), (-.14, 0, z + .03), (.14, 0, z + .03), (0, 0, z + .012)], [(.3, .012, .06), (.3, .012, .06), (.012, .24, .06), (.012, .24, .06), (.28, .24, .01)], "#7a1c14" if i % 2 else "#1d1210", kind="lacquer")
    z = .33; [k.path([(p[0], p[1], z + .02), (p[0] + .05 * math.cos(b), p[1] + .05 * math.sin(b), z + .06), (p[0] + .09 * math.cos(b + .5), p[1] + .07 * math.sin(b + .5), z + .015)], .0035, "#b9a27c", 4, kind="glaze") for p, b in zip(strew(r, 60, .07), r.uniform(0, 6.3, 60))]
@twn_prop(("noodlebowl", ()))
def twn_noodlebowl(k, r):
    """A bowl left steaming on the counter, chopsticks across it."""
    k.turned([(0, .01), (.035, 0), (.04, .014), (.075, .045), (.088, .085), (.083, .085), (.066, .045), (0, .022)], (0, 0, 0), "#a8301e", 18, kind="lacquer"); k.turned([(0, .068), (.078, .068)], (0, 0, 0), "#6b3d1a", 14, kind="glaze"); [k.path([(p[0], p[1], .07), (p[0] + .03 * math.cos(b), p[1] + .03 * math.sin(b), .078), (p[0] + .05 * math.cos(b + 1), p[1] + .05 * math.sin(b + 1), .069)], .0028, "#cdb68c", 4, kind="glaze") for p, b in zip(strew(r, 26, .035), r.uniform(0, 6.3, 26))]; k.blob([(.02, .03, .075), (-.03, .01, .076), (.03, -.025, .075)], [(.045, .03, .012), (.03, .03, .012), (.028, .028, .014)], [C_("#e9b8a8"), C_("#4f8a2f"), C_("#f3e3a8")]); k.pole([(-.12, -.03, .088), (-.12, -.018, .088)], [(.12, .02, .09), (.12, .034, .09)], .003, "#2a1a12", m=5, kind="lacquer")
@twn_prop(("stool", ()))
def twn_stool(k, r): k.box((0, 0, .42), (.34, .3, .035), PINE_, kind="planks"); [k.beam((a * .13, b * .11, .41), (a * .16, b * .13, 0), .035, .035, PINE_) for a in (-1, 1) for b in (-1, 1)]; k.beam([(-.15, 0, .16)], [(.15, 0, .16)], .025, .03, PINE_)
@twn_prop(("ladles", ()))
def twn_ladles(k, r):
    """A rail of strainers, ladles and a grater. It hangs from z = 0."""
    k.pole((-.55, 0, 0), (.55, 0, 0), .012, tBAMB, m=7, kind="bamboo")
    for i, x in enumerate(np.linspace(-.46, .46, 7)): h = r.uniform(.3, .42); k.path([(x, -.01, .01), (x, -.012, -h)], .008, tBAMB, 5, kind="bamboo"); a = np.arange(9) / 9 * math.tau; (([k.path([(x, -.012, -h - .13), (x + .05 * math.cos(b), -.012 + .05 * math.sin(b), -h - .07), (x + .065 * math.cos(b), -.012 + .065 * math.sin(b), -h)], .003, tBAMB, 4, kind="bamboo") for b in a], ring(k, (x, -.012, -h), .066, .006, tBAMB, 14, "bamboo")) if i % 2 else k.turned([(0, -.07), (.045, -.065), (.055, 0), (.05, 0), (.04, -.055), (0, -.06)], (x, -.012, -h), "#8a6a40" if i % 4 else tIRON, 12, kind="wood" if i % 4 else "metal"))
@twn_prop(("dough", ()))
def twn_dough(k, r):
    """The board where noodles are being cut: folded sheet, rolling pin, knife, flour."""
    k.box((0, 0, .02), (1.0, .6, .04), "#c39a68", kind="planks"); [k.box((-.12, .02, .045 + .008 * i), (.42 - .004 * i, .24, .007), "#cdb48a", kind="plaster") for i in range(6)]; n = 50; x = np.linspace(.12, .34, n); k.pole(np.column_stack([x, np.full(n, -.1), np.full(n, .046)]), np.column_stack([x + r.normal(0, .004, n), np.full(n, .14), np.full(n, .046)]), .0022, "#d6c096", m=4, kind="plaster"); k.pole((-.42, .24, .065), (.42, .24, .065), .022, PINE_, m=10); k.slab((.1, .02, .12), (0, .26, 0), (0, 0, .13), (.004, 0, 0), "#c2c8cc", kind="metal"); k.pole((.1, -.12, .15), (.1, -.26, .16), .015, tSOOT, m=7); p = strew(r, 120, .4, .25); k.blob(np.column_stack([p, np.full(120, .041)]), np.column_stack([r.uniform(.006, .03, 120)] * 2 + [np.full(120, .003)]), "#f3efe2", kind="plaster")
def twn_slips(k, words, w, z=0., ink="#1a1412", tint="#cfa870", size=.075):
    """Wooden menu slips hung in a row on a wall, each with its dish."""
    n = len(words); [(k.box((x, -.012, z - .16), (.09, .012, .34), tint, kind="wood"), twn_text(k, t, (x, -.0195, z - .16 + (len(t) - 1) * size * .56), size, ink), k.pole((x, -.01, z + .01), (x, -.01, z + .04), .003, ROPE, m=4, kind="rope")) for x, t in zip((np.arange(n) - (n - 1) / 2) * w / n, words)]

# furniture for rooms seen from outside
@twn_prop(*[("scroll%d" % i, a) for i, a in enumerate((("風月", ""), ("", "@leaf"), ("一期一会", ""), ("", "hills"), ("雪", "")))])
def twn_scroll(k, r, text, pic):
    """A hanging scroll; it hangs from z = 0, face to -y."""
    w, h = .42, 1.25; k.sheet([[(-w / 2, -.012, 0), (w / 2, -.012, 0)], [(-w / 2, -.016, -h), (w / 2, -.016, -h)]], "#5d6a4a", kind="cloth"); k.sheet([[(-w * .38, -.018, -.24), (w * .38, -.018, -.24)], [(-w * .38, -.02, -h * .82), (w * .38, -.02, -h * .82)]], "#eee3c4", kind="cloth"); k.pole([(-w / 2 - .03, -.018, -h)], [(w / 2 + .03, -.018, -h)], .017, tSOOT, m=9, kind="lacquer"); k.pole((-w / 2, -.01, 0), (w / 2, -.01, 0), .009, tSOOT, m=6); k.path([(-w * .3, -.01, 0), (0, -.005, .09), (w * .3, -.01, 0)], .003, "#8f2a20", 4, kind="cloth"); n = max(len(text), 1); s = min(.24, .62 / n); text and twn_text(k, text, (0, -.024, -.24 - (h * .82 - .24) / 2 + (n - 1) * s * .56), s)
    if pic == "hills": u = np.linspace(-1, 1, 21); [k.sheet(np.stack([np.stack([u * w * .37, np.full(21, -.021 - .0008 * j), -.95 + .14 * (3 - j) + .07 * np.asarray(fbm2(u * 1.7 + j * 5, 0 * u, 3, j)) * 2], -1), np.stack([u * w * .37, np.full(21, -.021 - .0008 * j), np.full(21, -1.0 + .1 * (3 - j))], -1)]), np.array(C_("#4a5560")) * (1.9 - .45 * j), kind="cloth") for j in range(4)]; k.sheet(np.stack([np.stack([.07 + .035 * np.cos(a) * q, np.full(17, -.0205), -.4 + .035 * np.sin(a) * q], -1) for q in (1, .01) for a in (np.linspace(0, math.tau, 17),)]), "#b3301e", kind="cloth")
    elif pic: twn_text(k, (pic,), (0, -.024, -.62), .26, "#8f2f1c"); k.path([(-.02, -.023, -.98), (.04, -.023, -.8), (.0, -.023, -.62)], .004, "#1a1412", 4, kind="lacquer")
@twn_prop(("flowers_red", ("#c8261c", 0)), ("flowers_white", ("#efe9dc", 1)), ("flowers_gold", ("#e2a422", 0)), ("branch_plum", ("#e8909c", 2)))
def twn_flowers(k, r, tint, how):
    """A few stems in a jar."""
    add(k, "twn_vase%d" % (2 if how else 0), (0, 0, 0)); n = 5 if how < 2 else 3
    for i in range(n):
        a = r.uniform(0, 6.3); d = np.array((math.cos(a), math.sin(a), 0)); h = r.uniform(.28, .52); P = bend_(np.array([(0, 0, .36), d * .05 + (0, 0, .36 + h * .5), d * .17 + (0, 0, .36 + h)]), 8); k.path(P, .005, "#4a3a28" if how == 2 else "#4c6b2c", 5, r1=.0025, kind="bark" if how == 2 else "townleaf"); c = P[-3:] if how == 2 else P[-1:]
        for q in c: m = 16 if how < 2 else 9; b = ball(m, r) + d * .3 + UP * .6; s = .055 if how < 2 else .024; k._add(leaves_(np.repeat(q[None], m, 0) + b * .008, b, ball(m, r) + UP, s * r.uniform(.7, 1.2, m), s * .5, .15), np.array([(0, 1, 2, 3)]), np.array(C_(tint)) * r.uniform(.7, 1.25, (m, 1)), kind="townleaf")
        if how < 2: m = 5; t = P[r.integers(2, 6, m)]; b = ball(m, r) + UP * .3; k._add(leaves_(t, b, ball(m, r) + UP, .11, .035), np.array([(0, 1, 2, 3)]), np.array(C_("#456b2a")) * r.uniform(.7, 1.3, (m, 1)), kind="townleaf")
@twn_prop(("bedding", ()))
def twn_bedding(k, r):
    """Folded quilts in a neat pile, two pillows on top."""
    def quilt(z, h, c, w=.95, d=.62):
        u = np.linspace(-1, 1, 15); a = np.linspace(-math.pi / 2, math.pi / 2, 7); prof = np.r_[[(-d / 2, 0.)], np.column_stack([d / 2 - h / 2 + h / 2 * np.cos(a), h / 2 + h / 2 * np.sin(a)]), [(-d / 2, h)]]; P = np.stack([np.stack([u * w / 2 * (1 - .03 * np.cos(q[1] / h * 6)), np.full(15, -q[0]), z + q[1] * (1 - .12 * u ** 4)], -1) for q in prof]); k.sheet(P, c, kind="cloth"); [k.sheet(np.stack([np.stack([np.full(9, e * w / 2 * .985), np.linspace(-d / 2 + .02, d / 2, 9), np.full(9, z + q)], -1) for q in (.004, h * .9)]), "#e9e2d0", kind="cloth") for e in (-1, 1)]
    z = 0.
    for i, (h, c) in enumerate(((.12, "#e6decb"), (.12, "#e6decb"), (.14, ("#2c4a86", "#a8352a", "#4b7a5a")[int(r.integers(3))]), (.13, ("#c9862f", "#7a3a68", "#35608a")[int(r.integers(3))]))): quilt(z, h, c, .95 - .02 * i); z += h * .96
    k.pole([(-.38, -.1, z + .06), (.08, -.06, z + .06)], [(-.06, -.1, z + .06), (.38, -.12, z + .06)], .062, "#ece4d2", .058, 12, kind="cloth")
@twn_prop(("desk", ()))
def twn_desk(k, r):
    """A low writing desk: open book, brush on its rest, inkstone, a pile of ledgers."""
    k.box((0, 0, .29), (.95, .42, .03), "#4a2a1a", kind="lacquer"); k.box([(e * .43, 0, .14) for e in (-1, 1)], (.03, .38, .28), "#4a2a1a", kind="lacquer"); u = np.linspace(-1, 1, 13); k.sheet(np.stack([np.stack([u * .15, np.full(13, y), .312 + .014 * np.sqrt(np.abs(u)) * (1 - np.abs(u) ** 4)], -1) for y in (.1, -.1)]), "#efe6cc", kind="cloth"); [k.box((-.12 + .024 * i + (.03 if i > 4 else 0), 0, .3275), (.004, .14 + .03 * (i % 3 - 1), .001), "#2a2320") for i in range(10)]
    k.box((.3, .02, .32), (.1, .15, .03), "#1c1a1e", kind="stone"); k.pole((.2, -.08, .315), (.22, .12, .33), .006, tBAMB, .005, 6, kind="bamboo"); k.pole((.22, .12, .33), (.223, .155, .332), .007, "#1a1412", .001, 6); [k.box((-.34 + r.normal(0, .008), .02, .318 + .022 * i), (.17, .24, .02), ("#2d4a72", "#6b2a20", "#2f4a38")[i % 3], r.normal(0, .06), kind="cloth") for i in range(5)]
@twn_prop(("foldscreen", ("#d3a445", "pine")), ("foldscreen2", ("#e6dcc0", "ink")))
def twn_foldscreen(k, r, tint, pic):
    """A folding screen of six leaves with a tree painted right across it. 2.7 m wide, 1.45 m high."""
    n, w, h = 6, .47, 1.45; P = [(-n * w * .48 + i * w * .96, .06 * (i % 2)) for i in range(n + 1)]; rr = np.random.default_rng(4); blobs = np.column_stack([rr.uniform(-1.1, 1.1, 46), .55 + .55 * rr.random(46), rr.uniform(.05, .16, 46)])
    for i in range(n):
        a, b = np.array((*P[i], 0.)), np.array((*P[i + 1], 0.)); m, L, y = (a + b) / 2, np.linalg.norm(b - a), math.atan2(b[1] - a[1], b[0] - a[0])
        with k.here(m, y):
            k.sheet([[(-L / 2, 0, h), (L / 2, 0, h)], [(-L / 2, 0, .03), (L / 2, 0, .03)]], tint, kind="towngilt" if pic == "pine" else "cloth"); k.box([(e * L / 2, 0, h / 2) for e in (-1, 1)], (.022, .024, h), "#17100c", kind="lacquer"); k.beam([(-L / 2, 0, z) for z in (.03, h)], [(L / 2, 0, z) for z in (.03, h)], .024, .03, "#17100c", kind="lacquer"); x0 = m[0]; t = np.linspace(-L / 2, L / 2, 6); X = t + x0; k.path(np.column_stack([t, np.full(6, -.006), .5 + .22 * np.sin(X * 1.7) + .1 * X]), .022, "#3a2618" if pic == "pine" else "#2a2826", 5, kind="cloth")
            for q in blobs[np.abs(blobs[:, 0] - x0) < L / 2 - .05]: z = q[1] + .1 * q[0]; a_ = np.arange(14) / 14 * math.tau; k._add(np.column_stack([np.r_[q[0] - x0, np.clip(q[0] - x0 + q[2] * 1.25 * np.cos(a_) * (1 + .12 * np.sin(a_ * 5)), -L / 2 + .015, L / 2 - .015)], np.full(15, -.004 - .0004 * (q[2] * 90 % 5)), np.r_[z, np.minimum(z + q[2] * .5 * np.sin(a_), h - .03)]])[None], np.array([(0, i_ + 1, i_ + 2, (i_ + 2) % 14 + 1) for i_ in range(0, 14, 2)]), np.array(C_("#2f5a36" if pic == "pine" else "#8d949a")) * rr.uniform(.7, 1.3), kind="cloth")
@twn_prop(("tansu", ()))
def twn_tansu(k, r):
    """A chest of drawers with iron straps and ring pulls. 1.1 m wide, its back at y = 0."""
    w, d, h = 1.1, .42, 1.05; k.box((0, -d / 2, h / 2), (w, d, h), "#6b3520", kind="lacquer"); k.box([(e * w / 2, -d / 2, z) for e in (-1, 1) for z in (.05, h - .05)], (.012, d + .01, .09), tIRON, kind="metal"); k.box([(e * (w / 2 - .035), -d - .004, z) for e in (-1, 1) for z in (.06, h * .5, h - .06)], (.07, .008, .12), tIRON, kind="metal"); z = .04
    for row in ((1,), (1,), (1, 1), (1, 1, 1)):
        g = .3 if row == (1,) else .2; q = len(row); [(k.box((x, -d - .008, z + g / 2), ((w - .1) / q - .02, .016, g - .02), "#7d4026", kind="lacquer"), k.box((x, -d - .019, z + g / 2), (.1, .006, .06), tIRON, kind="metal"), k.path([(x - .035, -d - .024, z + g / 2 + .01), (x - .03, -d - .034, z + g / 2 - .035), (x + .03, -d - .034, z + g / 2 - .035), (x + .035, -d - .024, z + g / 2 + .01)], .005, tIRON, 5, kind="metal")) for x in ((np.arange(q) - (q - 1) / 2) * (w - .1) / q)]; z += g
@twn_prop(("stepchest", ()))
def twn_stepchest(k, r):
    """The staircase that is also a chest of drawers. 1.8 m long, climbing towards +x, its back at y = 0."""
    n = 6; s, g = .3, .34; [(k.box((-.9 + s * (i + .5), -.3, (i + 1) * g / 2), (s - .004, .6, (i + 1) * g), "#6b4328", kind="planks"), k.box((-.9 + s * (i + .5) - .01, -.3, (i + 1) * g + .015), (s + .03, .63, .03), "#8a5a36", kind="wood")) for i in range(n)]; [(k.box((-.9 + s * (i + .5), -.608, g * (j + .5)), (s - .05, .014, g - .05), "#7d5030", kind="lacquer"), k.box((-.9 + s * (i + .5), -.62, g * (j + .5)), (.05, .01, .03), tIRON, kind="metal")) for i in range(n) for j in range(i + 1)]
@twn_prop(("shelf_jars", ("jars",)), ("shelf_boxes", ("boxes",)), ("shelf_books", ("books",)), ("shelf_mixed", ("mixed",)))
def twn_shelf(k, r, what):
    """A shelf against the wall with other people's belongings. 1.6 m wide, 1.75 m high, its back at y = 0."""
    w, h, d = 1.6, 1.75, .34; k.box([(e * w / 2, -d / 2, h / 2) for e in (-1, 1)], (.035, d, h), tSTAIN); z = np.array((.08, .5, .9, 1.28, 1.68)); k.box(np.column_stack([0 * z, 0 * z - d / 2, z]), (w, d, .026), tSTAIN); k.sheet([[(-w / 2, -.005, h), (w / 2, -.005, h)], [(-w / 2, -.005, 0), (w / 2, -.005, 0)]], "#4a3626", kind="planks")
    for q in z[:-1]:
        x = -w / 2 + .06
        while x < w / 2 - .14:
            c = what if what != "mixed" else ("jars", "boxes", "books")[int(r.integers(3))]; y = -d / 2 + r.normal(0, .02)
            if c == "jars": s = r.uniform(.45, .8); i = int(r.integers(5)); add(k, f"twn_vase{i}", (x + .09, y, q + .013), 0, s * (.32 / (.5 if i == 4 else .42))); x += r.uniform(.2, .3)
            elif c == "boxes": b, t = r.uniform(.14, .3), r.uniform(.08, .26); k.box((x + b / 2, y, q + .013 + t / 2), (b, .24, t), ("#b98f5a", "#8a5a36", "#6b2a1e", "#3a3028")[int(r.integers(4))], r.normal(0, .05), kind="planks"); k.box((x + b / 2, y - .125, q + .013 + t * .55), (b * .4, .006, t * .5), "#e9dcb8", kind="cloth"); x += b + r.uniform(.02, .1)
            else: m = int(r.integers(4, 11)); b = r.uniform(.15, .2); k.box(np.column_stack([np.full(m, x + b / 2) + r.normal(0, .006, m), np.full(m, y), q + .013 + .021 * (np.arange(m) + .5)]), np.column_stack([np.full(m, b), np.full(m, .23), np.full(m, .019)]), np.array([C_(e) for e in ("#2d4a72", "#6b2a20", "#2f4a38", "#8a7a4a", "#efe6cc")])[r.integers(0, 5, m)], r.normal(0, .05, m), kind="cloth"); x += b + r.uniform(.03, .1)
@twn_prop(("dinner", ()))
def twn_dinner(k, r):
    """A little footed tray with supper on it."""
    k.box((0, 0, .15), (.36, .36, .014), "#7a1c14", kind="lacquer"); k.box([(0, -.18, .165), (0, .18, .165), (-.18, 0, .165), (.18, 0, .165)], [(.37, .012, .03), (.37, .012, .03), (.012, .37, .03), (.012, .37, .03)], "#17100c", kind="lacquer"); k.box([(a * .12, b * .12, .07) for a in (-1, 1) for b in (-1, 1)], (.025, .025, .14), "#17100c", kind="lacquer"); [k.turned([(0, .006), (.022, 0), (.045, .035), (.042, .035), (0, .012)], (*q, .158), c, 12, kind="glaze") for q, c in (((-.09, -.08), "#1d1210"), ((.09, -.08), "#a8301e"), ((-.1, .08), "#dcd4bf"))]; k.blob((-.09, -.08, .185), (.07, .07, .04), "#f3efe4", kind="glaze"); add(k, "bream", (.05, .08, .175), .3, .42, 0, 0., 1.4); k.pole([(-.13, -.15, .175)] * 2, [(.13, -.15, .175), (.13, -.142, .175)], .003, "#1d1210", m=4)
@twn_prop(("floorlamp", ()))
def twn_floorlamp(k, r):
    """A paper lamp on the floor of a room."""
    a = np.arange(4) / 4 * math.tau + math.pi / 4; k.box([(.12 * math.sqrt(2) * math.cos(b), .12 * math.sqrt(2) * math.sin(b), .36) for b in a], (.02, .02, .72), "#17100c", kind="lacquer"); k.box([(0, 0, .02), (0, 0, .7), (0, 0, .22)], [(.3, .3, .04), (.27, .27, .02), (.27, .27, .02)], "#17100c", kind="lacquer"); k.box((0, 0, .46), (.225, .225, .46), "#ffd9a0", glow=2.2, kind="townlit")

# ---------------------------------------------------------------- rooms, seen through an open screen: the opening is at y = 0, the room goes back along +y
WARM = ("#ffb870", "#ffc88c", "#ffa95a", "#ffd4a0", "#ff9d52")
TWN_R = dict(red=.2, amber=.2, white=.19, sake=.26, noodle=.22, tea=.19, fish=.22, inn=.22, plain=.16, crest=.2, small=.1, long=.17, ball=.24, green=.15, blue=.15, rose=.15)
def twn_hung(k, which, at, power=11., size=1., swing=.05, yaw=0., cord=0.):
    """A paper lantern hung at a place, with the light it gives. cord: how far below the hook it hangs."""
    at = np.asarray(at, float); at = at - UP * cord; k.set("twn_lamp_" + which, at, yaw, size, 0, 0., 0., swing); R = TWN_R[which] * size; cord and k.pole(at, at + UP * cord, .004, tIRON, m=4, kind="metal"); power and k.lamp(at - UP * R * 1.85, power, {"red": "#ff9860", "sake": "#ff9c64", "noodle": "#ff9860", "plain": "#ffa866", "green": "#b8e08a", "blue": "#a8d0f0", "rose": "#ff9c94"}.get(which, "#ffb76c"), R * 1.18)
def twn_mats(k, w, d, z=0.):
    """Straw mats with cloth edges, laid so that no four corners meet."""
    n = max(1, int(round(w / 1.8))); m = max(1, int(round(d / .9))); a, b = w / n, d / m; r = k.r; j = (.5 * a) if m > 1 else 0; k.box((0, d / 2, z - .02), (w, d, .03), "#3a2c20", kind="wood")
    for i in range(m):
        e = np.clip(-w / 2 + a * np.arange(n + 2) - (j if i % 2 else 0), -w / 2, w / 2); e = np.unique(e); c, L = (e[1:] + e[:-1]) / 2, np.diff(e) - .008; q = len(c); y = b * (i + .5); k.box(np.column_stack([c, np.full(q, y), np.full(q, z + .012)]), np.column_stack([L, np.full(q, b - .008), np.full(q, .034)]), np.array(C_("#a8985e")) * r.uniform(.8, 1.15, (q, 1)), kind="straw"); [k.box(np.column_stack([c, np.full(q, y + s * (b / 2 - .022)), np.full(q, z + .0305)]), np.column_stack([L, np.full(q, .034), np.full(q, .003)]), "#1f2a22", kind="cloth") for s in (-1, 1)]
def twn_shell(k, w, d, h, wall=tCLAY, floor="mats", tint="#5a3f2b"):
    """The bare room: floor, walls between posts, a boarded ceiling on battens."""
    twn_mats(k, w, d) if floor == "mats" else k.box((0, d / 2, -.015), (w, d, .03), "#7d5a3c", kind="planks") if floor == "boards" else k.sheet([[(-w / 2, d, .0), (w / 2, d, .0)], [(-w / 2, 0, .0), (w / 2, 0, .0)]], "#6b5a46", kind="townearth")
    k.sheet([[(-w / 2, d, h), (w / 2, d, h)], [(-w / 2, d, 0), (w / 2, d, 0)]], wall, kind="plaster"); [k.sheet([[(e * w / 2, 0 if e > 0 else d, h), (e * w / 2, d if e > 0 else 0, h)], [(e * w / 2, 0 if e > 0 else d, 0), (e * w / 2, d if e > 0 else 0, 0)]][::1 if e < 0 else -1], wall, kind="plaster") for e in (-1, 1)]; k.sheet([[(-w / 2, 0, h), (w / 2, 0, h)], [(-w / 2, d, h), (w / 2, d, h)]], "#7d5e42", kind="planks"); n = max(2, int(w / .45)); x = np.linspace(-w / 2, w / 2, n + 1); k.beam(np.column_stack([x, 0 * x, 0 * x + h - .02]), np.column_stack([x, 0 * x + d, 0 * x + h - .02]), .03, .04, tint)
    p = np.linspace(-w / 2 + .05, w / 2 - .05, max(2, int(round(w / 1.8)) + 1)); k.box(np.column_stack([p, np.full(len(p), d - .03), np.full(len(p), h / 2)]), (.1, .08, h), tint); k.beam([(-w / 2, d - .05, 1.86), (-w / 2, d - .05, .05)], [(w / 2, d - .05, 1.86), (w / 2, d - .05, .05)], .05, .09, tint); [k.beam((e * (w / 2 - .02), 0, 1.86), (e * (w / 2 - .02), d, 1.86), .05, .09, tint) for e in (-1, 1)]
def twn_room(k, w, d, h=2.35, what="parlour", lit=1., wall=tCLAY, floor=None):
    """A furnished room: parlour, study, bedroom, dining, store, kitchen, feast or empty. lit is how bright its lamp burns, 0 for a dark room."""
    r = k.r; s = r.choice((-1, 1)); warm = WARM[int(r.integers(5))]; X = w / 2
    with k.indoors():
        twn_shell(k, w, d, h, wall, floor or ("boards" if what in ("store", "kitchen") else "mats")); put = lambda n, x, y, z=.03, yaw=0., size=1., seed=None, **kw: k.set("twn_" + n if "twn_" + n in KIT else n, (x, y, z), yaw, size, int(r.integers(2)) if seed is None else seed, **kw); lx, ly, lz = s * -X * .45, d * .55, .5
        if what == "parlour":
            a = min(.95, w * .3); k.box((s * (X - a), d - .34, .07), (a * 1.9, .66, .12), "#2a1a14", kind="lacquer"); k.box((s * (X - a * 2 + .02), d - .34, h / 2), (.09, .66, h), "#4a3020"); k.box((s * (X - a), d - .66, h - .3), (a * 2, .05, .6), wall, kind="plaster"); put(("scroll0", "scroll1", "scroll2", "scroll3", "scroll4")[int(r.integers(5))], s * (X - a), d - .03, 1.98); put(("flowers_red", "flowers_white", "flowers_gold")[int(r.integers(3))], s * (X - a * .55), d - .32, .13, 0, .8); put("table", -s * .1, d * .42, .03, r.normal(0, .06), .85); [put("cushion", -s * .1 + e * .72, d * .42 + r.normal(0, .05), .03, r.normal(0, .2)) for e in (-1, 1)]; put("floorlamp", lx - s * .3, d - .5)
        if what == "study": put("desk", s * X * .3, d * .5, .03, r.normal(0, .15)); put("cushion", s * X * .3, d * .5 + .5); put("floorlamp", s * X * .3 - .72, d * .52); lx = s * X * .3 - .72; put("shelf_books", -s * (X - .85), d - .03); put("scroll%d" % r.integers(5), s * X * .5, d - .03, 1.95); put("foldscreen2", s * X * .6, d - .3, .03, 0, .6) if w > 3.4 else None
        if what == "bedroom": put("bedding", s * X * .5, d - .45, .03, r.normal(0, .06)); put("foldscreen", -s * X * .35, d - .28, .03, 0, min(.8, w * .22)); put("floorlamp", -s * X * .1, d * .45); lx, ly = -s * X * .1, d * .45; put("brazier", s * X * .2, d * .35, .03, 0, .8)
        if what in ("dining", "feast"):
            n = max(2, int(w / (.95 if what == "dining" else .75))); x = (np.arange(n) - (n - 1) / 2) * (w - .5) / n; [put("dinner", q, d * .42 + e * .32, .03, 0 if e < 0 else math.pi, 1., int(r.integers(3))) for q in x for e in ((-1, 1) if what == "feast" else (1,))]; [put("cushion", q, d * .42 + e * .78, .03, r.normal(0, .15), .8) for q in x for e in (-1, 1)]; [put(("flask_white", "flask_brown")[int(r.integers(2))], q + .2, d * .42 + r.normal(0, .06)) for q in x[::2]]; put("foldscreen", 0, d - .25, .03, 0, min(1., w * .3)); lx, ly, lz = 0., d * .45, h - .55; twn_hung(k, "ball", (0, d * .45, h - .04), 0, .9, .0)
        if what == "store": [put(("shelf_jars", "shelf_boxes", "shelf_mixed")[int(r.integers(3))], q, d - .03) for q in (np.arange(max(1, int(w / 1.7))) - (max(1, int(w / 1.7)) - 1) / 2) * 1.7]; put("chest", s * X * .55, d * .45, .0, .2); put("crate", s * X * .5 - s * .9, d * .5, 0., .5); put("bales", -s * X * .55, d * .55, 0., .5, .8) if w > 3. else None; lx, ly, lz = 0, d * .4, h - .5; twn_hung(k, "plain", (0, d * .4, h - .04), 0, .8, 0.)
        if what == "kitchen": put("stove", s * X * .35, d - .5, 0.); put("shelf_jars", -s * (X - .85), d - .03, 0.); put("ladles", s * X * .35, d - .12, 1.75); put("barrel", -s * X * .3, d * .4, 0.); put("bucket", -s * X * .3 + .5, d * .35, 0.); lx, ly, lz = s * X * .2, d * .4, h - .5; twn_hung(k, "plain", (lx, ly, h - .04), 0, .8, 0.)
        if what == "empty": put("floorlamp", lx, d - .5) if lit else None
        if lit: k.lamp((lx, ly - .15, max(lz + .1, 1.05)), 38. * lit, warm, .2)

# ---------------------------------------------------------------- signs, banners, cloths
def twn_carve(k, text, at, size, depth=.014, tint=tGOLD, kind="towngilt", down=False, gap=1.1, yaw=0.):
    """Letters that stand out from a board."""
    n = len(text); at = np.asarray(at, float)
    for i, ch in enumerate(text):
        V, q = glyph(ch); V = V * size * (1. if ch[:1] == "@" else 2.8) + ((0, -i * size * gap) if down else ((i - (n - 1) / 2) * size * gap, 0)); key = np.round(V * 2e4).astype(int); u, inv = np.unique(key, axis=0, return_inverse=True); f = inv.ravel()[q]; e = np.concatenate([np.stack([f[:, j], f[:, (j + 1) % 4]], 1) for j in range(4)]); s = np.sort(e, 1); _, w, c = np.unique(s[:, 0] * len(u) + s[:, 1], return_index=True, return_counts=True); e = e[w[c == 1]]; p = u / 2e4; P = lambda x, y: np.stack([x[..., 0] * math.cos(yaw) - y * math.sin(yaw), x[..., 0] * math.sin(yaw) + y * math.cos(yaw), x[..., 1]], -1) + at
        k._add(P(V, np.full(len(V), -depth))[None], q, tint, kind=kind); A, B = p[e[:, 0]], p[e[:, 1]]; z = np.zeros(len(e)); k._add(np.stack([P(A, z - depth), P(A, z), P(B, z), P(B, z - depth)], 1), np.array([(0, 1, 2, 3)]), np.array(C_(tint)) * .6, kind=kind)
def twn_board(k, text, w=1.9, h=.6, tint="#4a2a18", ink=tGOLD, roof=True, down=False, at=(0, 0, 0)):
    """A carved shop sign in a moulded frame, under a little roof of its own. Its foot is at the origin; it leans forward to be read."""
    with k.here(at, 0, 0, .1):
        k.box((0, 0, h / 2), (w, .05, h), tint, kind="planks"); k.beam([(-w / 2 - .03, -.012, z) for z in (0, h)], [(w / 2 + .03, -.012, z) for z in (0, h)], .09, .07, "#2a1812", kind="lacquer"); k.box([(e * w / 2, -.012, h / 2) for e in (-1, 1)], (.07, .09, h), "#2a1812", kind="lacquer"); k.box([(e * w / 2, -.06, z) for e in (-1, 1) for z in (0, h)], (.085, .012, .085), tGOLD, kind="towngilt"); L = h if down else w; n = len(text); s = min((L - .16) / n / 1.08, (w if down else h) - .17); twn_carve(k, text, (0, -.026, h / 2 + ((n - 1) * s * .54 if down else 0)), s, .016, ink, "towngilt" if ink == tGOLD else "lacquer", down, 1.08)
        if roof: k.box([(e * w * .42, .02, h + .06) for e in (-1, 1)], (.05, .05, .12), "#2a1812"); twn_cap(k, [(-w / 2 - .14, 0, h + .1), (0, 0, h + .1), (w / 2 + .14, 0, h + .1)], .42, .12)
def twn_solid(k, P, t, at, tint, yaw=0., kind="wood", ink=None):
    """A flat shape (points round its middle) sawn out of a board t thick, standing in the x–z plane."""
    P = np.asarray(P, float); n = len(P); P = P if n % 2 == 0 else np.vstack([P, P[:1]]); n = len(P); f = np.array([(0, i + 1, (i + 1) % n + 1, (i + 2) % n + 1) for i in range(0, n, 2)]); q = np.vstack([P.mean(0), P])
    with k.here(at, yaw): [k._add(np.column_stack([q[:, 0], np.full(n + 1, e * t / 2), q[:, 1]])[None], f, ink or tint, kind=kind) for e in (-1, 1)]; k._add(np.stack([np.column_stack([a[:, 0], np.full(n, y), a[:, 1]]) for a, y in ((P, -t / 2), (P, t / 2), (np.roll(P, -1, 0), t / 2), (np.roll(P, -1, 0), -t / 2))], 1), np.array([(0, 1, 2, 3)]), np.array(C_(tint)) * .7, kind=kind)
def twn_shape(what):
    """Outlines for trade signs, about one metre high round their middle."""
    a = np.linspace(0, math.tau, 41)[:-1]; c, s = np.cos(a), np.sin(a)
    if what == "fan": t = np.linspace(.35, math.pi - .35, 19); return np.vstack([np.column_stack([np.cos(t) * .95, np.sin(t) * .95 - .5]), np.column_stack([np.cos(t[::-1]) * .3, np.sin(t[::-1]) * .3 - .5])[:: 6]])
    if what == "fish": t = np.linspace(0, 1, 14); h = .3 * np.sin(np.clip(t * 1.12, 0, 1) * math.pi) ** .7 * (1 - .35 * t) + .04; x = t * 1.5 - .8; return np.vstack([np.column_stack([x, h]), [(.98, .3), (.86, 0), (.98, -.3)], np.column_stack([x[::-1], -h[::-1]])])
    if what == "gourd": q = np.linspace(-1, 1, 26); w = .3 * np.sqrt(np.clip(1 - ((q + .42) / .58) ** 2, 0, 1)) + .19 * np.sqrt(np.clip(1 - ((q - .45) / .42) ** 2, 0, 1)); w = np.maximum(w, .07); return np.vstack([np.column_stack([w, q * .5]), np.column_stack([-w[::-1], q[::-1] * .5])])
    if what == "jar": z = np.array([-.5, -.5, -.2, .1, .3, .36, .5, .5]); w = np.array([.0, .2, .34, .38, .26, .16, .2, .0]); return np.vstack([np.column_stack([w, z])[1:-1], np.column_stack([-w, z])[::-1][1:-1]])
    if what == "leaf": q = np.linspace(-.5, .5, 18); w = .26 * np.sin((q + .5) * math.pi) ** .8 * (1.1 - q * .5) + .004; return np.vstack([np.column_stack([w, q]), np.column_stack([-w[::-1], q[::-1]])])
    if what == "key": return np.array([(-.1, -.5), (.1, -.5), (.1, -.3), (.24, -.3), (.24, -.2), (.1, -.2), (.1, .1), (.3, .22), (.3, .44), (.12, .5), (-.12, .5), (-.3, .44), (-.3, .22), (-.1, .1)])
    if what == "bolt": return np.column_stack([.34 * np.sign(c) * np.abs(c) ** .3, .5 * np.sign(s) * np.abs(s) ** .3])
    return np.column_stack([.45 * c, .5 * s])
def twn_hangsign(k, what, text, z=2.6, out=.75, size=.8, tint="#c79a5c", ink="#1a0f0c"):
    """A sign cut in the shape of what is sold, hung from an iron arm that stands out from the wall. Read from both ends of the street."""
    k.path(bend_(np.array([(0, 0, z), (0, -out * .5, z + .05), (0, -out - .1, z)]), 9), .015, tIRON, 6, kind="metal"); k.path(bend_(np.array([(0, 0, z - .34), (0, -out * .3, z - .1), (0, -out * .72, z + .01)]), 8), .011, tIRON, 6, kind="metal"); k.turned([(0, 0), (.03, .0), (.03, .02), (0, .03)], (0, -out - .1, z), tIRON, 8, kind="metal"); y = -out * .62; twn_solid(k, twn_shape(what) * size, .045, (0, y, z - .12 - size * .5), tint, math.pi / 2); [k.pole((0, y + e * size * .16, z), (0, y + e * size * .16, z - .17), .006, tIRON, m=5, kind="metal") for e in (-1, 1)]; n = len(text); s = size * (.3 if n > 1 else .42); [twn_text(k, text, (e * .026, y, z - .12 - size * .5 + (n - 1) * s * .56), s, ink, e * math.pi / 2) for e in (-1, 1)]
def twn_banner(k, text, h=3.4, w=.62, tint="#a3271b", ink="#f0e6cc", at=(0, 0, 0), yaw=0., crest="@plum", face=0.):
    """A tall banner on a bamboo pole, looped along its top and side, straining in the wind. The pole is at the origin."""
    with k.here(at, yaw):
        k.path([(0, 0, 0), (.012, .01, h * .5), (0, 0, h + .3)], .026, tBAMB, 8, r1=.017, kind="bamboo"); k.pole((-.06, 0, h + .14), (w + .1, 0, h + .14), .011, tBAMB, m=6, kind="bamboo"); twn_stones(k, (0, 0, .07), (.4, .36, .24), "#7f7a6e", e=4.); u, v = np.meshgrid(np.linspace(0, 1, 13), np.linspace(0, 1, int(h * 12))); L = h - .75; X = .05 + u * w - .02 * np.sin(v * 9) * u; Y = -.055 * np.sin(u * 5 + v * 7) * u ** .7 - .02 * np.sin(v * 17 + 1) * u; Z = h + .1 - v * L; n = len(text); s = min(w * .74, (L - (w * .9 if crest else .2)) / n / 1.13); top = (w * .95 if crest else .16)
        k.hang(np.stack([X, Y, Z], -1), u ** .8 * (.35 + .65 * v) * .3, tint, ([(crest, 0, w * .5, w * .62, ink)] if crest else []) + [(c, 0, top + s * (.56 + i * 1.12), s, ink) for i, c in enumerate(text)]); [k.path([(-.03, .012, z), (.03, -.012, z), (.06, 0, z)], .007, ink, 5, kind="cloth") for z in np.linspace(h + .05, h - L + .1, 9)]; [k.path([(x, .012, h + .16), (x, -.014, h + .14), (x, 0, h + .09)], .007, ink, 5, kind="cloth") for x in np.linspace(.1, w, 4)]
def twn_suncloth(k, mark, w=1.7, out=1.2, z=2.35, tint="#2b3a58", ink="#efe6cc", name=""):
    """The great cloth stretched from the eave to the street against the low sun, with the shop's mark on it. The wall is at y = 0, its foot is held by two stones."""
    a, b = np.array((0, -.45, z)), np.array((0, -.45 - out, .22)); u, v = np.meshgrid(np.linspace(-.5, .5, 19), np.linspace(0, 1, 26)); P = a + (b - a) * v[..., None] + np.stack([u * w, 0 * u, 0 * u], -1); n = np.array((0, b[2] - a[2], out)) / np.hypot(b[2] - a[2], out); P = P + n * (-(.16 * np.sin(v * math.pi) * (1 - .5 * (2 * u) ** 2)) + .012 * np.sin(u * 40) * (1 - v) ** 2)[..., None]; L = np.linalg.norm(b - a); k.hang(P, np.sin(np.clip(v, .02, 1) * math.pi * .93) * .16, tint, [(mark, 0, L * .4, min(w * .62, L * .42), ink)] + ([(c, (i - (len(name) - 1) / 2) * .26, L * .8, .22, ink) for i, c in enumerate(name)]), kind="cloth"); k.pole([a - (w * .54, 0, 0), b - (w * .54, 0, 0)], [a + (w * .54, 0, 0), b + (w * .54, 0, 0)], .017, tBAMB, m=8, kind="bamboo"); [k.path([b + (e * w * .5, 0, 0), b + (e * w * .52, -.12, -.12)], .007, ROPE, 5) for e in (-1, 1)]; twn_stones(k, [b + (e * w * .52, -.16, -.14) for e in (-1, 1)], (.26, .2, .18), "#8a857a", e=3.4)
def twn_steam(k, at, h=1.6, w=.5, power=.5, color="#ffe4c4"):
    """Steam or thin smoke that climbs and frays."""
    def make():
        key = "steam" + color + str(power)
        if key not in TWN:
            def look_(t):
                u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); q = now(t)["time"]; f = attr(t, "a", out="Fac"); p = vec(t, u * 1.1 + f * 7., v * 1.7 - q * .42, q * .1 + f * 3.); a = noise(t, p + (noise(t, p * 1.3, 1., 3, .5, 1) - .5) * .6, 1.6, 6, .62); x = (u * 2. - 1.).abs(); return seen_only(t, smooth(t, .36, .82, a + .08) * ((1. - x * x).max(0.)) ** 2. * smooth(t, 0., .22, v) * (1. - v) ** 1.5 * .34, C_(color), lamplight(t) * power + .12)
            TWN[key] = bare(key, look_)
        hp = Cards(); v, u = np.linspace(0, 1, 14)[:, None], np.linspace(-1, 1, 7)[None]
        for i in range(4): a = i * math.pi / 4 + .3; s = (.6 + 1.7 * v ** .8) * w / 2 * u; P = np.stack([np.cos(a) * s + .3 * w * np.sin(v * 3 + i) * v, np.sin(a) * s, h * v + 0 * u], -1); hp.add(P.reshape(-1, 3), grid(14, 7), np.stack([np.broadcast_to(u * .5 + .5, (14, 7)), np.broadcast_to(v, (14, 7))], -1).reshape(-1, 2), i * .37)
        o = hp.done("Steam", TWN[key], None, True); o.visible_shadow = False; return o
    k.child(make, at)

# ---------------------------------------------------------------- what stands about in a street
TWN_OUT.update(("rainbarrels", "firewood", "well", "shrine", "firerack"))
@twn_prop(("rainbarrels", ()))
def twn_rainbarrels(k, r):
    """The fire barrel every house must keep: a great tub with a pyramid of pails on its lid, each with the house's mark."""
    k.turned([(0, 0), (.34, 0), (.37, .2), (.385, .5), (.375, .74), (.35, .74), (.35, .7), (0, .7)], (0, 0, .06), "#8a6844", 30, kind="planks"); [ring(k, (0, 0, .06 + z), q, .016, "#a58c4c", 28, "rope") for z, q in ((.08, .355), (.13, .362), (.56, .386), (.61, .384))]; k.box([(e * .24, 0, .03) for e in (-1, 1)], (.1, .7, .07), tSTAIN); k.box((0, 0, .82), (.86, .8, .035), "#7a6248", kind="planks"); k.box([(0, e * .3, .79) for e in (-1, 1)], (.8, .06, .04), tSTAIN); twn_text(k, ("水",), (0, 0, .46), .3, "#e9dfc6", 0., "townink", .388)
    def pail(at, t): tub(k, at, .105, .125, .2, t, (.2, .78), .012); k.path([(at[0] - .12, at[1], at[2] + .19), (at[0] - .1, at[1], at[2] + .27), (at[0] + .1, at[1], at[2] + .27), (at[0] + .12, at[1], at[2] + .19)], .007, ROPE, 4); twn_text(k, ("@plum",), (at[0], at[1] - .001, at[2] + .1), .1, "#1a1210", 0., "townink", .121)
    [[pail(((x - (2 - j) / 2) * .27, (y - (2 - j) / 2) * .25, .84 + j * .21), "#a87c50") for x in range(3 - j) for y in range(3 - j)] for j in range(3)]
@twn_prop(("ladder", ()))
def twn_ladder(k, r):
    """A bamboo ladder, 3.4 m, standing up from the origin."""
    [k.path([(e * .2, 0, 0), (e * .195 + .01, 0, 1.7), (e * .18, 0, 3.4)], .026, tBAMB, 8, r1=.02, kind="bamboo") for e in (-1, 1)]; z = np.arange(.3, 3.3, .31); k.pole(np.column_stack([0 * z - .24, 0 * z, z]), np.column_stack([0 * z + .24, 0 * z, z + r.normal(0, .008, len(z))]), .017, tBAMB, m=7, kind="bamboo"); [ring(k, (e * .195, 0, q), .031, .008, ROPE, 8, "rope", tilt=.5) for e in (-1, 1) for q in z]
@twn_prop(("broom", ()))
def twn_broom(k, r):
    """A twig broom leaning against whatever is behind it (towards +y)."""
    k.path([(0, -.42, .3), (0, -.2, .95), (0, -.02, 1.55)], .013, tBAMB, 6, kind="bamboo"); n = 90; a = strew(r, n, .12, .09); b = np.column_stack([a[:, 0] * 1.5, a[:, 1] - .47, np.full(n, .0) + np.abs(r.normal(0, .03, n))]); k.pole(np.column_stack([a[:, 0] * .25, a[:, 1] * .2 - .4, np.full(n, .42)]), b, .004, "#6b5236", .0015, 3, kind="bark"); [ring(k, (0, -.4 + i * .022, .4 + i * .05), .03, .006, ROPE, 9, "rope", tilt=.35) for i in range(3)]
@twn_prop(("firewood", ()))
def twn_firewood(k, r):
    """A stack of split logs between two stakes, 1.6 m long, .45 deep, their sawn ends to -y."""
    w, h = 1.6, 1.05; [k.path([(e * w / 2, y, 0), (e * w / 2 * 1.02, y, h + .15)], .03, "#5b4632", 7, kind="bark") for e in (-1, 1) for y in (-.12, .12)]; z = .05
    while z < h:
        g = r.uniform(.09, .13); x = -w / 2 + .06 + r.uniform(0, .05)
        while x < w / 2 - .06:
            q = r.uniform(.08, .15); a = r.uniform(0, 6.3); m = int(r.integers(3, 7)); t = a + np.sort(r.uniform(0, math.tau, m)) if m < 4 else a + np.arange(m) / m * math.tau + r.normal(0, .15, m); P = np.column_stack([x + q / 2 + q * .56 * np.cos(t), z + g * .56 * np.sin(t)]); L = r.uniform(.19, .235); y = r.normal(0, .02); c = np.array(C_(("#a8794a", "#c0905c", "#8d6540")[int(r.integers(3))])); o = P.mean(0)
            k._add(np.stack([np.column_stack([P[:, 0], np.full(m, y - L), P[:, 1]]), np.column_stack([P[:, 0], np.full(m, y + L), P[:, 1]])]).reshape(1, -1, 3), np.array([(i, (i + 1) % m, (i + 1) % m + m, i + m) for i in range(m)]), "#5e4630", kind="bark"); V = np.vstack([(o[0], y - L, o[1]), np.column_stack([P[:, 0], np.full(m, y - L), P[:, 1]]), np.column_stack([(P[:, 0] + np.roll(P[:, 0], -1)) / 2, np.full(m, y - L), (P[:, 1] + np.roll(P[:, 1], -1)) / 2])]); k._add(V[None], np.array([(0, m + 1 + (i - 1) % m, i + 1, m + 1 + i) for i in range(m)]), c * r.uniform(.8, 1.2), kind="wood"); x += q * 1.02
        z += g * .94
@twn_prop(("bench", ()))
def twn_bench_(k, r):
    """A plain plank bench somebody has worn hollow. 1.5 m."""
    k.box([(0, -.1, .42), (0, .1, .425)], (1.5, .19, .045), "#8a6a48"); [k.beam((a * .58, b * .13, .4), (a * .66, b * .17, 0), .055, .055, tSTAIN) for a in (-1, 1) for b in (-1, 1)]; k.beam([(a * .62, -.16, .18) for a in (-1, 1)], [(a * .62, .16, .18) for a in (-1, 1)], .035, .05, tSTAIN); k.beam((-.62, 0, .18), (.62, 0, .18), .03, .05, tSTAIN)
@twn_prop(("sandals", ()))
def twn_sandals(k, r):
    """Two pairs of wooden sandals left on the step."""
    for i, (x, y, a) in enumerate(((-.2, 0, .1), (-.07, .01, -.06), (.12, .03, .35), (.26, -.02, -.1))):
        with k.here((x, y, 0), a): k.box((0, 0, .05), (.095, .24, .02), ("#8a5a34", "#2a1812")[i // 2]); k.box([(0, .055, .02), (0, -.055, .02)], (.09, .018, .042), ("#8a5a34", "#2a1812")[i // 2]); c = ("#8f2a20", "#e6d9b8")[i // 2]; [k.path(bend_(np.array([(0, .075, .06), (e * .02, .03, .095), (e * .04, -.04, .06)]), 6), .008, c, 5, kind="cloth") for e in (-1, 1)]
@twn_prop(("crateheap", ()))
def twn_crateheap(k, r): add(k, "crate", (0, 0, 0), .05); add(k, "crate", (.02, .02, .35), -.09, 1., 1); add(k, "crate", (.68, -.05, 0), .2, .95, 2); add(k, "basket", (.68, -.03, .33), .3, 1.1); add(k, "coil", (.03, 0, .7), .4, .9)
@twn_prop(("sacks", ()))
def twn_sacks(k, r):
    """Hemp sacks slumped against each other, one open."""
    for i, (x, y, s) in enumerate(((-.3, 0, 1.), (.18, .08, .9), (-.05, -.26, .8))):
        h = .52 * s; a = np.linspace(0, math.tau, 25); z = np.linspace(0, 1, 12); R = .24 * s * np.interp(z, (0, .08, .4, .75, .9, 1), (.8, 1., 1.05, .8, .38, .5)); f = 1 + .05 * np.sin(a * 5 + i) + .03 * np.sin(a * 11 + i * 2); k.sheet(np.stack([np.stack([x + q * np.cos(a) * (f if j < 9 else 1 + .14 * np.sin(a * 9)), y + q * .85 * np.sin(a) * f, np.full(25, u * h) + .012 * np.sin(a * 3)], -1) for j, (u, q) in enumerate(zip(z, R))]), "#a08a60", kind="cloth"); ring(k, (x, y, .89 * h), .095 * s, .012, ROPE, 12, "rope", .85)
def twn_green(k, r, c, n, size, tint, up=.8, wide=.35, spread=.12):
    """A tuft of leaves springing from one place."""
    a = r.uniform(0, math.tau, n); d = np.column_stack([np.cos(a), np.sin(a), r.uniform(up * .4, up * 1.6, n)]); k._add(leaves_(np.asarray(c, float) + np.column_stack([strew(r, n, spread), 0 * a]), d, np.column_stack([-d[:, 0], -d[:, 1], np.full(n, .7)]) + r.normal(0, .3, (n, 3)), size * r.uniform(.6, 1.25, n), size * wide * r.uniform(.7, 1.2, n), .1), np.array([(0, 1, 2, 3)]), np.array(C_(tint)) * r.uniform(.6, 1.45, (n, 1)), kind="townleaf")
@twn_prop(*[("pot_" + n, (n,)) for n in "mum morning bamboo pine maple fern lily empty".split()])
def twn_potted(k, r, what):
    """A plant somebody waters every evening."""
    r = np.random.default_rng(sum(map(ord, what)) + int(r.integers(999))); s = r.uniform(.85, 1.15); c = ("#8a4a2c", "#3a4a58", "#5d6a50", "#a8906a", "#2a2422")[int(r.integers(5))]; H = .26 * s; R = .17 * s; twn_jug(k, (0, 0, 0), [(0, 0), (R * .68, 0), (R * .82, H * .3), (R, H * .85), (R * 1.08, H * .9), (R * 1.08, H), (R * .95, H), (R * .92, H * .86)], c); k.turned([(0, H * .87), (R * .93, H * .86)], (0, 0, 0), "#2a2018", 18, kind="townearth"); t = np.array((0, 0, H * .87))
    if what == "mum":
        for i in range(9): p = np.array([*strew(r, 1, .15)[0], r.uniform(.24, .5)]); k.path([t, t + p * (.6, .6, .55), t + p], .004, "#4c6b2c", 4, kind="townleaf"); b = ball(30, r) + UP * .5; k._add(leaves_(np.repeat((t + p)[None], 30, 0), b, ball(30, r) + UP, .055, .016), np.array([(0, 1, 2, 3)]), np.array(C_(("#e0a62a", "#efe6cc", "#b0381f")[int(s * 97) % 3])) * r.uniform(.75, 1.2, (30, 1)), kind="townleaf")
        twn_green(k, r, t, 70, .13, "#456b30", .7, .5)
    if what == "morning":
        [k.path([t + (a, b, 0), t + (a * 1.05, b * 1.05, .95)], .006, tBAMB, 5, kind="bamboo") for a, b in ((-.1, -.1), (.1, -.1), (.1, .1), (-.1, .1))]; [ring(k, t + UP * z, .145, .004, tBAMB, 14, "bamboo") for z in (.3, .6, .9)]; q = np.linspace(0, 1, 60); a = q * 16; P = t + np.column_stack([.145 * np.cos(a), .145 * np.sin(a), q * .95]); k.path(P, .004, "#4c7a30", 4, kind="townleaf"); j = r.integers(3, 60, 90); d = P[j] - t; d[:, 2] = .2; k._add(leaves_(P[j], d + ball(90, r) * .1, d + UP * .08, .095, .085, .1), np.array([(0, 1, 2, 3)]), np.array(C_("#4d8238")) * r.uniform(.6, 1.4, (90, 1)), kind="townleaf")
        for i in r.integers(6, 60, 13): o = P[i] - t; o[2] = 0; o /= np.linalg.norm(o); e = np.cross(o, UP); a_ = np.linspace(0, math.tau, 13); c_ = P[i] + o * .055; k.sheet(np.stack([c_ + o * (h - .03) + (e * np.cos(a_)[:, None] + UP * np.sin(a_)[:, None]) * q_ for q_, h in ((.004, 0.), (.012, .02), (.042, .042))]), np.repeat(np.array([C_("#f0ead8"), C_("#a9b4dc"), C_(("#4a5ab8", "#8a3f7c")[i % 2])]), 13, 0), kind="townleaf")
    if what == "bamboo": [(k.path([t + (*p, 0), t + (*(p * 1.3), h)], .006, "#6f8a3a", 6, kind="bamboo"), twn_green(k, r, t + (*(p * 1.25), h * .72), 34, .17, "#6f9a40", .25, .16, .05)) for p, h in zip(strew(r, 6, .08), r.uniform(.45, .85, 6))]
    if what in ("pine", "maple"):
        P = bend_(np.array([(0, 0, 0), (.07, .02, .12), (-.03, .03, .26), (.06, -.02, .4)]), 12) + t; k.path(P, .02, "#5a4433", 8, r1=.007, kind="bark")
        for i, (x, y, z, q) in enumerate(((.17, .04, .2, .12), (-.16, .0, .3, .13), (.05, -.1, .36, .11), (.06, 0, .47, .13))): c_ = t + (x, y, z); k.path(bend_(np.array([P[min(3 + i * 2, 11)], (P[min(3 + i * 2, 11)] + c_) / 2 + (0, 0, .02), c_]), 6), .008, "#5a4433", 5, r1=.004, kind="bark"); n = 260 if what == "pine" else 90; p = np.column_stack([strew(r, n, q, q * .8), r.uniform(-.01, .03, n)]) + c_; b = ball(n, r) * (.8, .8, .3) + UP * (.9 if what == "pine" else .2); k._add(leaves_(p, b, ball(n, r) + UP * (0 if what == "pine" else 1), .05 if what == "pine" else .045, .004 if what == "pine" else .038), np.array([(0, 1, 2, 3)]), np.array(C_("#3f6a34" if what == "pine" else "#c23a1a")) * r.uniform(.6, 1.4, (n, 1)), kind="townleaf")
    if what == "fern": twn_green(k, r, t, 60, .34, "#5d8f3c", .7, .13, .06)
    if what == "lily": twn_green(k, r, t, 26, .5, "#4f7f38", 1.6, .1, .07); [(k.path([t, t + (x, y, .5)], .005, "#4f7f38", 4, kind="townleaf"), k._add(leaves_(np.repeat((t + (x, y, .5))[None], 12, 0), ball(12, r) * (1, 1, .4) + UP * .6, ball(12, r) + UP, .1, .03, .3), np.array([(0, 1, 2, 3)]), np.array(C_("#6b57b0")) * r.uniform(.8, 1.3, (12, 1)), kind="townleaf")) for x, y in ((.05, .02), (-.07, .04), (.0, -.08))]
POTS = tuple(f"twn_pot_{n}" for n in "mum morning bamboo pine maple fern lily mum fern".split())
@twn_prop(("handcart", ()))
def twn_handcart(k, r):
    """A two-wheeled cart with its shafts on the ground, along x, still half loaded."""
    with k.here((0, 0, .62), 0, .13):
        [k.beam((-1.05, y, 0), (1.9, y, .0), .07, .09, "#6b5038") for y in (-.4, .4)]; x = np.arange(-1., .75, .16); k.box(np.column_stack([x, 0 * x, 0 * x + .06]), (.14, .86, .025), "#8a6a48"); k.beam([(1.75, -.4, .0), (.8, -.4, 0)], [(1.75, .4, .0), (.8, .4, 0)], .05, .05, "#6b5038"); [k.beam((q, y, .07), (q, y, .42), .04, .04, "#6b5038") for q in (-1., -.2, .65) for y in (-.41, .41)]; [k.beam((-1.05, y, .38), (.72, y, .38), .035, .05, "#6b5038") for y in (-.41, .41)]; add(k, "bale", (-.62, -.12, .08), math.pi / 2, .9); add(k, "bale", (-.2, -.1, .08), math.pi / 2, .9, 1); add(k, "crate", (.35, .02, .08), .1, .95); add(k, "coil", (.34, 0, .42), 0, .8)
    c = np.array((-.15, 0, .55)); k.pole(c - (0, .62, 0), c + (0, .62, 0), .035, tSTAIN, m=10)
    for y in (-.54, .54): a = np.linspace(0, math.tau, 33); o = c + (0, y, 0); P = o + np.column_stack([np.cos(a), 0 * a, np.sin(a)]) * .53; k.beam(P[:-1], P[1:] + (P[1:] - P[:-1]) * .05, .05, .055, "#5a4330"); Q = o + np.column_stack([np.cos(a), 0 * a, np.sin(a)]) * .56; k.beam(Q[:-1], Q[1:] + (Q[1:] - Q[:-1]) * .05, .055, .012, tIRON, kind="metal"); b = np.arange(12) / 12 * math.tau; d = np.column_stack([np.cos(b), 0 * b, np.sin(b)]); k.pole(o + d * .06, o + d * .52, .019, "#6b5038", m=6); k.pole(o - (0, .08, 0), o + (0, .08, 0), .075, "#5a4330", m=12)
@twn_prop(("firerack", ()))
def twn_firerack(k, r):
    """The rack of fire buckets that rides on a roof ridge, under a small roof. The ridge runs along x through its foot."""
    [k.beam((x, y * .55, -.18), (x, y * .42, 1.), .08, .08, "#5a4634") for x in (-.75, .75) for y in (-1, 1)]; k.box((0, 0, .12), (1.8, .95, .05), "#6b5540", kind="planks"); [k.beam((-.85, y * .47, .5), (.85, y * .47, .5), .045, .06, "#5a4634") for y in (-1, 1)]; k.beam([(x, -.5, .97) for x in (-.75, .75)], [(x, .5, .97) for x in (-.75, .75)], .07, .08, "#5a4634")
    [tub(k, ((x - (3 - j) / 2) * .36, (y - .5) * .4, .15 + j * .27), .13, .155, .25, "#a87c50", (.2, .78), .012) for j in range(2) for x in range(4 - j) for y in range(2)]
    for a in (0., math.pi):
        with k.here((0, 0, 0), a), k.here((0, -.72, .98)): S = twn_slope(.72, .34, 1.08, .02, .0, 3); twn_shakes(k, S, wide=.13, e=.17, stones=9., battens=.4)
    k.pole((-1.12, 0, 1.36), (1.12, 0, 1.36), .05, tBAMB, m=9, kind="bamboo")
@twn_prop(("shrine", ()))
def twn_shrine(k, r):
    """A little wayside shrine on a stone, with sake, a candle and a paper rope."""
    twn_stones(k, [(0, 0, .16), (0, 0, .42)], [(.9, .8, .34), (.66, .6, .24)], "#7d786d", n=7); z = .54; k.box((0, 0, z + .02), (.62, .54, .04), "#7a3323"); k.box([(a * .24, b * .2, z + .26) for a in (-1, 1) for b in (-1, 1)], (.045, .045, .48), "#9a2f1c", kind="lacquer"); k.box([(0, .2, z + .26), (-.24, 0, z + .26), (.24, 0, z + .26)], [(.44, .02, .46), (.02, .4, .46), (.02, .4, .46)], "#7a3323", kind="planks"); k.box((0, .08, z + .22), (.16, .06, .26), "#e9dfc6", kind="cloth"); twn_text(k, ("福",), (0, .045, z + .22), .11, "#1a1412")
    for a in (0., math.pi):
        with k.here((0, 0, 0), a), k.here((0, -.46, z + .5)): S = twn_slope(.46, .26, .48, .08, .0, 2); twn_shakes(k, S, .07, .09, 9., 9.)
    k.beam((-.52, 0, z + .79), (.52, 0, z + .79), .07, .06, "#5a4634"); k.path(sag((-.26, -.23, z + .46), (.26, -.23, z + .46), .05, 12), .018, "#cdb878", 7, kind="straw"); [k.sheet(np.array([[(x, -.24, z + .4), (x + .03, -.24, z + .4)], [(x + .015, -.24, z + .34), (x + .05, -.24, z + .34)], [(x - .005, -.24, z + .29), (x + .03, -.24, z + .29)]]), "#f3efe4", kind="cloth", soft=False) for x in (-.14, 0, .12)]; add(k, "twn_flask_white", (-.15, -.1, z + .04), 0, .55); add(k, "twn_flask_white", (.15, -.1, z + .04), 0, .55); add(k, "mandarins", (0, -.42, .54), 0, .32)
def twn_fence(k, w, h=1.5, tint="#a08a52"):
    """A lane gate and fence of upright bamboo tied to rails with black cord."""
    n = int(w / .06); x = (np.arange(n) + .5) / n * w - w / 2; r = k.r; k.pole(np.column_stack([x, 0 * x, 0 * x]), np.column_stack([x + r.normal(0, .005, n), 0 * x, h + r.normal(0, .02, n)]), .024, tint, m=7, kind="bamboo"); z = np.array((.25, .62, .98, 1.32)) * h / 1.5
    for y in (-.035, .035): k.pole(np.column_stack([0 * z - w / 2 - .05, 0 * z + y, z]), np.column_stack([0 * z + w / 2 + .05, 0 * z + y, z]), .021, tint, m=7, kind="bamboo")
    X, Zz = (q.ravel() for q in np.meshgrid(x[2::5], z)); k.box(np.column_stack([X, 0 * X - .06, Zz]), (.022, .02, .06), "#1c1814", kind="rope")

# what hangs on the walls of a shop; all of these have their back at y = 0 and their nail at z = 0
@twn_prop(("ledgers", ()))
def twn_ledgers(k, r):
    """Account books on their cords beside an abacus."""
    for i, x in enumerate((-.2, .02)): k.path([(x, -.01, 0), (x - .03, -.03, -.05), (x, -.035, -.09), (x + .03, -.03, -.05), (x, -.01, 0)], .003, ROPE, 4); k.box([(x, -.03 - .008 * j, -.27 + .004 * j) for j in range(4)], (.17, .006, .36), "#e6d8b4", kind="cloth"); twn_text(k, "大福帳" if i == 0 else "仕入", (x, -.0585, -.17), .075)
    k.box([(.3, -.02, -.05), (.3, -.02, -.41)], (.17, .025, .018), tSOOT); k.box([(.3 + e * .078, -.02, -.23) for e in (-1, 1)], (.014, .025, .37), tSOOT); z = np.linspace(-.08, -.38, 11); k.pole(np.column_stack([0 * z + .225, 0 * z - .02, z]), np.column_stack([0 * z + .375, 0 * z - .02, z]), .002, tBAMB, m=4, kind="bamboo"); X, Z = (q.ravel() for q in np.meshgrid((.24, .28, .295, .31, .34, .36), z)); k.blob(np.column_stack([X, 0 * X - .02, Z]), (.013, .022, .022), "#5a2f1a", kind="lacquer")
@twn_prop(("raincoat", ()))
def twn_raincoat(k, r):
    """A straw raincoat and a sedge hat on one peg."""
    k.pole((0, .01, .0), (0, -.12, .02), .014, PINE_)
    for j in range(4): n = 130; a = r.uniform(-1.25, 1.25, n); R = .13 + .05 * j; z = -.12 - .2 * j; p = np.column_stack([R * 1.5 * np.sin(a), -.03 - R * .75 * np.cos(a), z + r.normal(0, .02, n)]); k.beam(p, p + np.column_stack([np.sin(a) * .07, -np.cos(a) * .035, np.full(n, -.36)]) + r.normal(0, .02, (n, 3)), .011, .004, np.array(C_("#a08a50")) * r.uniform(.6, 1.4, (n, 1)), kind="straw")
    with k.here((0, -.2, -.02), 0, 0, 1.1): q = np.linspace(0, 1, 8); a = np.linspace(0, math.tau, 29); k.sheet(np.stack([np.stack([u * .27 * np.cos(a), u * .27 * np.sin(a), np.full(29, .15 * (1 - u ** 1.4))], -1) for u in q]), "#c2aa6a", kind="straw"); [ring(k, (0, 0, .15 * (1 - u ** 1.4) + .002), u * .27, .003, "#8a7440", 28, "straw") for u in q[1:]]
@twn_prop(("houseshrine", ()))
def twn_houseshrine(k, r):
    """The little shrine on a shelf high up in every shop, with paper zigzags, sake and evergreen."""
    k.box((0, -.17, 0), (.95, .34, .03), PINE_, kind="planks"); [k.beam((e * .4, -.02, -.2), (e * .4, -.3, -.02), .03, .035, PINE_) for e in (-1, 1)]; k.box((0, -.17, .16), (.34, .16, .22), "#c79c62", kind="planks"); [k.sheet([[(-.25, -.17 + e * .15, .27), (.25, -.17 + e * .15, .27)][::1 if e < 0 else -1], [(-.2, -.17, .37), (.2, -.17, .37)][::1 if e < 0 else -1]][::-1], "#b98a52", kind="planks") for e in (-1, 1)]; k.box([(0, -.252, .14)], (.12, .01, .15), "#8a5a2c", kind="wood"); k.path(sag((-.44, -.33, .33), (.44, -.33, .33), .06, 14), .016, "#cdb878", 7, kind="straw")
    [k.sheet(np.array([[(x, -.34, .26), (x + .035, -.34, .26)], [(x + .015, -.345, .2), (x + .05, -.345, .2)], [(x - .008, -.345, .13), (x + .027, -.345, .13)]]), "#f3efe4", kind="cloth", soft=False) for x in (-.24, -.02, .2)]; [add(k, "twn_flask_white", (e * .27, -.2, .015), 0, .4) for e in (-1, 1)]; [twn_green(k, r, (e * .38, -.18, .05), 34, .13, "#3f6b30", 1.5, .4, .03) for e in (-1, 1)]
@twn_prop(("coats", ()))
def twn_coats(k, r):
    """Work coats and an apron on pegs."""
    k.beam((-.6, -.012, 0), (.6, -.012, 0), .024, .07, tSTAIN)
    for i, (x, c) in enumerate(((-.38, "#2b3a58"), (.02, "#6b4a30"), (.4, "#8f2c1e"))): k.pole((x, -.02, .0), (x, -.09, .015), .009, tSTAIN); u, v = np.meshgrid(np.linspace(-1, 1, 19), np.linspace(0, 1, 16)); w = .07 + .13 * ss(0, .35, v) + .02 * v; k.sheet(np.stack([x + u * w, -.05 - .035 * np.cos(u * 1.5) - .018 * np.sin(u * 9 + i * 2) * (.3 + v), .0 - v * (.62 + .1 * i) - .012 * np.cos(u * 3)], -1), c, kind="cloth"); i < 2 and twn_text(k, ("@plum",), (x, -.115, -.3), .15, "#e3d9c0", kind="cloth")
def twn_dressing(k, w, d, h, seed=0):
    """Hangs the household's odds and ends on the side and back walls of a shop whose opening is at y = 0; h is its ceiling."""
    r = np.random.default_rng(seed); hung = ["ledgers", "raincoat", "coats", "scroll2", "scroll0", "ledgers"]; r.shuffle(hung); k.set("twn_houseshrine", (r.uniform(-.25, .25) * w, d - .02, h - .62), 0, 1.)
    for e, what in zip((-1, 1, -1, 1), hung): y = (.75 if len(hung) % 2 == 0 else 1.) if what not in ("coats",) else .7; hung.pop(); k.set("twn_" + what, (e * (w / 2 - .05), y + (.95 if len(hung) < 4 else 0.), h - .62 if what[:6] == "scroll" else h - .85), -e * math.pi / 2, 1.)
    n = max(3, int(d / .42)); y = np.linspace(.35, d - .5, n)
    for e in (-1, 1):
        with k.here((e * (w / 2 - .04), d * .5, h - .28), -e * math.pi / 2): twn_slips(k, [("特上", "上物", "並", "名物", "極上", "初物", "一番", "吉")[int(q)] for q in r.integers(0, 8, n)], d * .8)

# ---------------------------------------------------------------- shops
# trade: name on the board, shape of the hanging sign, word on it, crest, colour of curtains, lantern, lattice, word on the street lamp
TRADES = dict(fish=("魚政", "fish", "魚", "@comma", "#2b3a58", "fish", "thick"), greens=("八百福", "gourd", "青物", "@leaf", "#3f5a38", "plain", "wide"), sake=("松風酒舗", "gourd", "酒", "@well", "#5a2a1e", "sake", "thick"), tea=("鶴屋茶舗", "jar", "茶", "@leaf", "#38503f", "tea", "fine"), lanterns=("月光堂", "round", "提灯", "@stars", "#7a2a1e", "amber", "wide"), umbrellas=("雨月堂", "fan", "傘", "@fan", "#4a3560", "crest", "family"), cloth=("桔梗屋", "bolt", "呉服", "@plum", "#2b3a58", "crest", "family"), pottery=("青山窯", "jar", "陶器", "@tortoise", "#6b4a2c", "white", "grid"), tools=("鍛冶善", "key", "金物", "@hill", "#33383f", "plain", "thick"), noodles=("風庵", "round", "そば", "@plum", "#8f2c1e", "noodle", "wide"))
def twn_stand(k, w, y, z, d=.55, tint="#8a6844", lean=.0, cloth_=None):
    """A display bench on trestles, its top at height z."""
    n = max(2, int(w / 1.3) + 1); x = np.linspace(-w / 2 + .12, w / 2 - .12, n); a = d / 2 - .06
    for e in (-1, 1): k.beam(np.column_stack([x, np.full(n, y + e * a), np.full(n, z - .05 + e * a * math.sin(lean))]), np.column_stack([x, np.full(n, y + e * (a + .03)), 0 * x]), .06, .05, tint); k.beam((-w / 2 + .05, y + e * a, z - .07 + e * a * math.sin(lean)), (w / 2 - .05, y + e * a, z - .07 + e * a * math.sin(lean)), .04, .07, tint)
    m = max(2, int(d / .2)); [k.slab((0, y + (i - (m - 1) / 2) * d / m * math.cos(lean), z - .015 + (i - (m - 1) / 2) * d / m * math.sin(lean) + k.r.normal(0, .002)), (w, 0, 0), np.array((0, math.cos(lean), math.sin(lean))) * (d / m - .008), (0, 0, .028), tint) for i in range(m)]
    if cloth_: u, v = np.meshgrid(np.linspace(-.5, .5, max(8, int(w * 9))), np.linspace(0, 1, 7)); k.sheet(np.stack([u * w, y - d / 2 - .012 - .016 * np.sin(u * w * 13) * v - .03 * v, z - .02 - v * (z - .12)], -1), cloth_, kind="cloth")
def twn_fishmonger(k, w):
    r = k.r; n = max(2, int(round((w - .2) / 1.02))); x = (np.arange(n) - (n - 1) / 2) * (w - .2) / n; twn_stand(k, w - .1, -.72, .5, .6, "#7a5e42", .24); twn_stand(k, w - .1, -.08, .86, .6, "#7a5e42", .24); k.set("twn_fishshelf", np.column_stack([x, np.full(n, -.72), np.full(n, .5)]), r.normal(0, .02, n), 1., np.arange(n), roll=.24); k.set("twn_fishshelf", np.column_stack([x, np.full(n, -.08), np.full(n, .86)]), r.normal(0, .02, n), 1., np.arange(n) + 3, roll=.24)
    k.pole((-w / 2, -.42, 2.26), (w / 2, -.42, 2.26), .022, tBAMB, m=8, kind="bamboo"); m = int(w / .3); X = np.linspace(-w / 2 + .2, w / 2 - .2, m); s = X < w * .08; k.set("twn_hung_salmon", np.column_stack([X, 0 * X - .42, 0 * X + 2.25])[s], r.normal(0, .5, s.sum()), r.uniform(.78, .95, s.sum()), swing=.03); k.set("twn_squid", np.column_stack([X, 0 * X - .42, 0 * X + 2.25])[~s], r.normal(0, .3, (~s).sum()), 1., swing=.09)
    k.set("fishpail", [(-w / 2 + .25, -1.32, 0), (w / 2 - .85, -1.38, 0)], 0, 1.05, (0, 1)); k.set("twn_shells", [(-w / 2 + .85, -1.36, 0), (w / 2 - .3, -1.3, 0)], 0, 1., (0, 1)); k.set("bucket", (.1, -1.4, 0), .5); k.set("twn_octopus", (w * .1, -1.42, 0), .3); twn_stand(k, 1.5, 1.15, .74, .6); k.set("twn_tuna", (-w * .12, 1.12, .76), .12); k.set("barrel", [(w / 2 - .5, 2.2, .1), (w / 2 - 1.1, 2.3, .1)]); k.set("fishtray", [(w / 2 - .8, 2.2, .74)], .1)
def twn_greengrocer(k, w):
    r = k.r; n = max(3, int((w - .2) / .6)); x = (np.arange(n) - (n - 1) / 2) * (w - .3) / n; goods = ["persimmons", "cabbages", "twn_onions", "mandarins", "aubergines", "radishes", "chestnuts", "peaches", "twn_sprouts", "twn_mushrooms"]; r.shuffle(goods)
    for j, (y, z) in enumerate(((-.95, .3), (-.42, .6), (.1, .9))): twn_stand(k, w - .1, y, z, .52, "#80634a", .16); [k.set(goods[(i + j * 3) % 10], (x[i] + r.normal(0, .02), y, z + .015), r.uniform(0, 6), 1.02 if goods[(i + j * 3) % 10][:4] != "twn_" else .92, int(r.integers(3)), roll=.16) for i in range(n)]
    [k.set("twn_" + g, (q, -.95 + e * .1, .33 + e * .03), a, 1., int(r.integers(2)), roll=.1) for g, q, e, a in (("leeks", -w * .36, 0, .2), ("carrots", w * .33, 0, -.15))]; k.set("twn_pumpkins", (-w / 2 + .5, -1.42, 0), 0, .9); k.set("twn_squash", (w / 2 - .55, -1.45, 0), 1, .85); k.set("twn_melons", (.1, -1.45, 0), 2, .75); k.set("twn_burdock", (-w * .12, .1, .93), .1)
    k.pole((-w / 2, -.5, 2.3), (w / 2, -.5, 2.3), .02, tBAMB, m=8, kind="bamboo"); m = int(w / .27); X = np.linspace(-w / 2 + .15, w / 2 - .15, m); [k.set("twn_" + ("chilies", "garlic", "driedpersimmons", "corn", "chilies")[(i // 2 + i) % 5], (q, -.5, 2.29), r.uniform(0, 6), r.uniform(.8, .95), swing=.05) for i, q in enumerate(X)]; k.set("crate", [(w / 2 - .5, 1.6, .1), (w / 2 - .52, 1.62, .45), (-w / 2 + .6, 1.8, .1)], r.uniform(-.1, .1, 3), 1.1); k.set("twn_sacks", (-w / 2 + 1.5, 2., .1))
def twn_brewer(k, w):
    r = k.r; k.set("casks", (-w * .22 if w > 5 else 0, -.52, 0), 0, min(1., w / 4.6)); twn_stand(k, w * .42, -.45, .82, .5, "#5a3c28", 0., "#4a2418"); X = w * .27; n = 7; k.set(["twn_flask_brown", "twn_flask_white", "twn_flask_green"][0], [(X - .7 + i * .13, -.36, .815) for i in range(5)], r.normal(0, .3, 5)); k.set("twn_flask_white", [(X + .05 + i * .13, -.34, .815) for i in range(4)], r.normal(0, .3, 4)); k.set("twn_masu", (X + .7, -.42, .815), .2); k.set("twn_cups", (X - .3, -.58, .815)); k.set("cask3", (X - .75, 1.5, .1)); k.set("cask", [(X - .05, 1.55, .1), (X - .4, 1.5, .68)]); k.set("barrel", [(w / 2 - .4, -.6, 0), (w / 2 - .4, -.6, .62)], 0, (1.1, .9))
    k.set("twn_ball", (0, -1.22, 2.62), 0, 1.1, swing=.05); k.sheet([[(-w / 2, 3.2, 1.9), (w / 2, 3.2, 1.9)], [(-w / 2, 3.2, .5), (w / 2, 3.2, .5)]], tSTAIN, kind="planks"); [k.box((0, 3.05, z), (w - .3, .3, .03), tSTAIN) for z in (.95, 1.35, 1.75)]; [k.set("twn_flask_" + ("brown", "white", "green")[int(r.integers(3))], (q, 3.03, z + .015), r.normal(0, .3), r.uniform(.9, 1.1)) for z in (.95, 1.35, 1.75) for q in np.arange(-w / 2 + .4, w / 2 - .4, .19)]
def twn_teaseller(k, w):
    r = k.r; n = max(3, int(w / 1.35)); x = (np.arange(n) - (n - 1) / 2) * (w - .5) / n; twn_stand(k, w - .1, -.35, .42, .62, "#5e402b", 0., "#38503f"); k.set("twn_teachest", np.column_stack([x, np.full(n, -.35), np.full(n, .44)]), r.normal(0, .06, n), .95, np.arange(n) % 2); k.set("twn_teajar", [(-w / 2 + .4, -1.12, 0), (w / 2 - 1.05, -1.05, 0)], 0, 1.); k.set("twn_teajar2", [(-w / 2 + 1., -1.08, 0)], 0, .86); k.set("twn_teajar3", [(w / 2 - .45, -1.1, 0)], 0, .92); k.set("twn_mill", (w * .3, 1.7, .48), .4); k.set("teaset", [(0, 1.7, .48)], .2, 1.1)
    [k.box((0, 3.1, z), (w - .3, .3, .03), tSTAIN) for z in (.98, 1.38, 1.78)]; [k.set("twn_canisters", (q, 3.05, z + .015), 0, .98, int(r.integers(3))) for z in (.98, 1.38, 1.78) for q in (np.arange(int(w / 1.05)) - (int(w / 1.05) - 1) / 2) * 1.03]; k.set("cushion", [(-.7, 1.75, .48), (.75, 1.8, .48)], .1, .85)
def twn_lanternmaker(k, w):
    r = k.r; kinds = ["red", "amber", "white", "crest", "plain", "ball", "small", "tea", "inn", "green", "blue", "rose", "long", "fish"]; n = 0
    for y, z, g, s in ((-.78, 2.42, .5, .92), (-.2, 2.6, .56, 1.), (.75, 2.62, .62, 1.05)):
        k.pole((-w / 2, y, z), (w / 2, y, z), .018, tBAMB, m=8, kind="bamboo")
        for q in np.arange(-w / 2 + .3, w / 2 - .2, g): n += 1; what = kinds[(n * 5 + int(r.integers(3))) % 14]; twn_hung(k, what, (q, y, z - .01), 18. if n % 3 == 0 else 0, s * r.uniform(.85, 1.1), .07, r.uniform(0, 6), r.choice((0., .12, .3)) if what != "long" else 0.)
    twn_stand(k, w * .5, .0, .62, .6, "#80634a"); k.set("twn_bare_lantern", [(-.5, .0, 1.24), (.95, .1, 1.24)], 0, 1.); [twn_jug(k, (.05 + i * .14, -.1, .625), [(0, 0), (.04, 0), (.05, .05), (.045, .06), (.04, .05)], "#e4ddca") for i in range(4)]; [k.turned([(0, .045), (.041, .045)], (.05 + i * .14, -.1, .625), c, 10, kind="glaze") for i, c in enumerate(("#1a1412", "#a8251a", "#d9a23a", "#2b3a58"))]; k.pole([(.62, -.1, .64), (.66, -.02, .64)], [(.84, -.16, .65), (.9, -.05, .65)], .006, tBAMB, m=5, kind="bamboo")
    [twn_hung(k, a, (q, -.62, z), p, 1.2, 0., .2) for a, q, z, p in (("amber", -w / 2 + .35, .74, 18.), ("red", -w / 2 + .85, .7, 0.), ("crest", w / 2 - .4, .76, 18.))]; k.set("twn_shelf_boxes", (w * .25, 3.15, .42)); k.pole(np.column_stack([np.linspace(-w * .4, -w * .28, 9), np.full(9, 2.9), np.full(9, .45)]), np.column_stack([np.linspace(-w * .42, -w * .2, 9), np.full(9, 3.15), np.full(9, 2.3)]), .01, tBAMB, m=5, kind="bamboo")
def twn_umbrellamaker(k, w):
    r = k.r; c = ["red", "indigo", "gold", "plum", "green", "cream"]
    for i, q in enumerate(np.arange(-w / 2 + .55, w / 2 - .3, .92)): k.set("twn_umbrella_" + c[i % 6], (q, -.62 - .12 * (i % 2), 2.38 - .16 * (i % 2)), r.uniform(0, 6), .72, 0, r.normal(0, .12), .5 + r.normal(0, .1), .05)
    k.set("twn_umbrella_cream", (-w / 2 + .62, -1.2, .52), .4, 1., 0, 0., 1.05); k.set("twn_umbrella_red", (w / 2 - .7, -1.18, .55), -.3, 1.05, 0, 0., 1.0); k.set("twn_umbrella_indigo", (w / 2 - 1.75, -.95, .5), .2, .9, 0, 0., 1.1); k.set("twn_umbrellabarrel", [(-w / 2 + 1.45, -.85, 0), (.35, -.95, 0)], (0, 2), 1., (0, 1)); k.set("twn_fanrack", (-.35, .0, .0), 0, 1.1); twn_stand(k, w * .38, .02, .7, .5, "#5e402b", 0., "#4a3560"); X = 0
    [k.set("twn_fan_" + ("gold", "red", "blue", "white")[i % 4], (w * .3 - .55 + i * .36, .0 - .14 * (i % 2), .72), r.normal(0, .12), .8) for i in range(4)] if w > 4 else None; k.set("twn_umbrella_frame", (w * .22, 1.9, 1.7), 0, 1., 0, .2, .25); k.set("twn_umbrella_gold", (-w * .25, 2.3, 1.95), 1, 1., 0, .1, .7); k.set("twn_umbrella_plum", (.2, 2.7, 2.1), 1, .9, 0, -.2, .8)
def twn_draper(k, w):
    r = k.r; n = max(1, int(w / 1.85)); x = (np.arange(n) - (n - 1) / 2) * 1.8; k.set("twn_boltshelf", np.column_stack([x, np.full(n, 3.2), np.full(n, .45)]), 0, .98, np.arange(n) % 3); m = max(2, int(w / 1.7)); c = ["indigo", "red", "gold", "green", "violet"]; k.box((0, .55, .22), (w - .1, 1.6, .42), "#5e402b", kind="planks")
    with k.here((0, -.24, .44)): twn_mats(k, w - .15, 1.55)
    [k.set("twn_robe_" + c[(i * 2 + int(r.integers(2))) % 5], ((i - (m - 1) / 2) * (w - .2) / m, 1.75, .45), r.normal(0, .08), .98) for i in range(m)]; k.set("twn_bolts", [(-w * .33, .75, .48), (w * .36, .8, .48), (-w * .02, .95, .48)], (1.57, 1.57, 1.5), 1., (0, 1, 2)); k.set("cushion", (-.5, .35, .48), .1, .8); k.box((-.02, .3, .55), (.3, .16, .05), "#2a1812", kind="lacquer")
    for i, (q, c_) in enumerate(((-w * .16, "#983420"), (w * .13, "#c48430"), (w * .24, "#35606a"))): v = np.linspace(0, 1, 26); u = np.linspace(-1, 1, 7); U, V = np.meshgrid(u, v); y = .55 - V * .86; z = np.where(V < .82, .492 + .006 * np.sin(V * 26 + i), .492 - (V - .82) / .18 * .36); k.sheet(np.stack([q + U * .18 + V * .06, np.where(V < .82, y, .55 - .82 * .86 - .02 * np.sin((V - .82) * 9)), z], -1), c_, kind="cloth"); twn_roll(k, r, (q, .6, .487), c_, .37, .05)
    for q, c_, h in ((-w / 2 + .35, "#2b3f66", 1.7), (w / 2 - .35, "#7a2434", 1.6), (-w / 2 + .85, "#ded1b2", 1.45)): u, v = np.meshgrid(np.linspace(-1, 1, 11), np.linspace(0, 1, 24)); k.hang(np.stack([q + u * .19, -.3 - .035 * np.sin(u * 5 + q) * v, 2.55 - v * h], -1), v[:, 0] * .1, c_, [("@plum", 0, .3 + .42 * i, .24, "#e9dfc4") for i in range(3)])
def twn_potter(k, w):
    r = k.r; n = int(w / .42); x = np.linspace(-w / 2 + .3, w / 2 - .3, n)
    for j, (y, z) in enumerate(((-.85, .34), (-.4, .66), (.05, .98))): twn_stand(k, w - .1, y, z, .44, "#80634a"); [k.set(("twn_bowlstack", "twn_vase0", "twn_bowlstack2", "twn_vase1", "twn_plate_blue", "twn_vase3", "twn_bowlstack3", "twn_plate_red", "twn_vase2", "twn_plate_green", "twn_cups")[int(r.integers(11))], (q + r.normal(0, .03), y + r.normal(0, .02), z), r.normal(0, .3), r.uniform(.82, 1.05), int(r.integers(3))) for q in x]
    k.set("twn_vase4", [(-w / 2 + .3, -1.32, 0), (-w / 2 + .75, -1.38, 0), (w / 2 - .35, -1.36, 0)], (0, 1, 2), (1.5, 1.1, 1.65)); k.set("twn_vase3", (w / 2 - .85, -1.4, 0), 0, 1.5); k.set("twn_strawcrate", [(.1, -1.42, 0), (w / 2 - .6, 1.7, .1)], (.15, .3)); k.set("twn_teajar", (-w / 2 + .5, 1.6, .1), 0, 1.2); m = max(1, int(w / 1.75)); k.set("twn_shelf_jars", [((i - (m - 1) / 2) * 1.7, 3.2, .45) for i in range(m)], 0, 1., np.arange(m) % 3)
def twn_ironmonger(k, w):
    r = k.r; m = max(1, int(w / 1.8)); k.set("twn_toolboard", [((i - (m - 1) / 2) * 1.76, 3.12, .55) for i in range(m)]); k.set("twn_toolboard", (-w / 2 + .12, .9, .5), math.pi / 2, .9); twn_stand(k, w - .1, -.42, .62, .62, "#5a4434"); k.set("twn_bins", (-w * .27, -.42, .64), .03); k.set("twn_ironpots", (w * .02, -.4, .64), .2); k.set("twn_ironpots", (w * .33, -.42, .64), 2., 1., 1); k.set("twn_hoes", [(-w / 2 + .35, -1.15, 0), (w / 2 - .4, -1.1, 0)], (0, 2), 1., (0, 1)); k.set("anchor", (w / 2 - 1.05, -1.1, .0), .5, .8, 0, .0, .5); k.set("coil", [(-w / 2 + 1.05, -1.15, 0), (-w / 2 + 1.1, -1.12, .17)], (0, 1)); k.pole((-w / 2, -.35, 2.3), (w / 2, -.35, 2.3), .02, tIRON, m=8, kind="metal")
    for i, q in enumerate(np.arange(-w / 2 + .3, w / 2 - .2, .36)):
        with k.here((q, -.35, 2.28), r.normal(0, .3)): twn_blade(k, ("pan", "saw", "sickle", "pan", "axe")[i % 5], (0, 0, 0)) if i % 3 else k.set("kettle", (0, 0, -.32), .5, 1.15, swing=.04)
def twn_noodleshop(k, w):
    r = k.r; k.box((0, -.02, .86), (w - .06, .52, .05), "#6b4328"); k.box((0, .1, .43), (w - .1, .05, .82), "#5e402b", kind="planks"); k.beam((-w / 2 + .03, -.2, .3), (w / 2 - .03, -.2, .3), .05, .06, tSTAIN); n = max(2, int(w / .72)); x = (np.arange(n) - (n - 1) / 2) * .72 + r.normal(0, .06, n); k.set("twn_stool", np.column_stack([x, np.full(n, -.62) - r.beta(1, 3, n) * .5, 0 * x]), r.normal(0, .5, n)); [k.box(np.column_stack([np.arange(-w / 2 + .12, w / 2 - .1, .16), 0 * np.arange(-w / 2 + .12, w / 2 - .1, .16) + .065, 0 * np.arange(-w / 2 + .12, w / 2 - .1, .16) + .43]), (.05, .02, .78), "#7d5838")]; k.set("twn_noodlebowl", [(x[0] + .05, -.08, .885), (x[-1] - .1, -.1, .885), (x[n // 2] + .1, -.06, .885)], r.uniform(0, 6, 3), 1.1, (0, 1, 0)); k.set("twn_seiro", (x[0] + .5, .08, .885), .2, 1., 1); k.set("twn_bowlstack2", (w / 2 - .4, .06, .885)); k.set("twn_flask_white", (x[1] - .2, -.02, .885)); k.set("twn_cups", (x[1] + .02, -.05, .885), .3, .8)
    k.set("twn_stove", (-w * .16, 1.75, .1)); [twn_steam(k, (-w * .16 + e * .37, 1.7, .95), 1.9, .62, .8) for e in (-1, 1)]; twn_steam(k, (x[0] + .05, -.08, .97), .55, .14, .5); twn_steam(k, (x[-1] - .1, -.1, .97), .5, .14, .5); twn_stand(k, 1.2, 1.7, .78, .65); k.set("twn_dough", (w * .33, 1.7, .8), .0, .95) if w > 4 else None; k.set("twn_ladles", (-w * .16, 1.35, 2.25), 0, 1., swing=.03); k.box((0, 3.05, 1.2), (w - .3, .32, .03), tSTAIN); [k.set(("twn_bowlstack2", "twn_bowlstack", "twn_flask_brown", "twn_vase1", "twn_bowlstack3")[int(r.integers(5))], (q, 3.03, 1.215), r.uniform(0, 6), .95, int(r.integers(3))) for q in np.arange(-w / 2 + .4, w / 2 - .3, .42)]
    with k.here((0, 3.17, 2.3)): twn_slips(k, ("ざるそば", "天ぷら", "月見", "かけ", "にしん", "山かけ", "地酒", "おでん")[: max(4, int(w / .5))], w * .8)
GOODS = dict(fish=twn_fishmonger, greens=twn_greengrocer, sake=twn_brewer, tea=twn_teaseller, lanterns=twn_lanternmaker, umbrellas=twn_umbrellamaker, cloth=twn_draper, pottery=twn_potter, tools=twn_ironmonger, noodles=twn_noodleshop)

def twn_storey(k, xs, h, fills, tint, rails=(), head=.2, s=.13, **kw):
    """One floor of wall: the frame, and in each bay whatever fills says (a function of the workbench, width and height)."""
    twn_frame(k, xs, h, tint, s, rails, head, **kw)
    for a, b, f in zip(xs[:-1], xs[1:], fills):
        if f:
            with k.here(((a + b) / 2, 0, .13)): f(k, b - a - s, h - .13 - head)
def twn_half(low=1., board=tSOOT, wall=tCLAY, window=None, patch=False):
    """Boards below, plaster above, perhaps a small barred window in it."""
    def f(k, w, h):
        g = min(low, h); twn_lap(k, w, g, board)
        if h - g > .3:
            k.beam((-w / 2, -.02, g + .03), (w / 2, -.02, g + .03), .09, .07, board)
            with k.here((0, 0, g + .06)):
                H = h - g - .06; twn_plaster(k, w, H, wall, (k.r.uniform(-.3, .3) * w, k.r.uniform(.3, .6) * H, min(w, H) * .2) if patch else None)
                if window is not None and H > .9: b = min(w * .62, 1.1); k.box((0, -.03, H * .5), (b + .14, .1, .86), board); k.sheet([[(-b / 2, -.082, H * .5 + .38), (b / 2, -.082, H * .5 + .38)], [(-b / 2, -.082, H * .5 - .38), (b / 2, -.082, H * .5 - .38)]], tPAPER if window else "#120d0a", window, False, "townlit" if window else "wood"); x = np.linspace(-b / 2, b / 2, 7); k.box(np.column_stack([x, 0 * x - .1, 0 * x + H * .5]), (.034, .034, .8), board); k.beam((-b / 2 - .1, -.13, H * .5 + .44), (b / 2 + .1, -.13, H * .5 + .44), .2, .03, board)
    return f
def twn_side(k, d, zs, tint, wall, board=tSOOT, seed=0, windows=.5, base=.2):
    """The flank of a house, drawn along x from front to back: zs are the levels of its floors."""
    n = max(2, int(round(d / 1.9))); xs = np.linspace(-d / 2 + .06, d / 2 - .06, n + 1); r = np.random.default_rng(seed + 40)
    for i, (a, b) in enumerate(zip(zs[:-1], zs[1:])):
        with k.here((0, 0, a)): twn_storey(k, xs, b - a, [twn_half((1.45 if i == 0 else .5) + 0., board, wall, (r.uniform(.4, 1.1) if r.random() < .75 else 0.) if r.random() < windows else None, r.random() < .18) for _ in range(n)], tint, pads=False, head=.16)
    with k.here((0, 0, 0)): twn_footing(k, d + .1, base + .02)
def twn_vent(k, w=1.5, h=.5, tile="#4b4f58", tint=tSTAIN, glow=.5):
    """The little raised roof that lets hearth smoke out through the ridge; the ridge runs along x."""
    k.box([(e * w / 2, 0, h / 2 - .1) for e in (-1, 1)], (.08, .8, h + .2), tint, kind="planks")
    for a in (0., math.pi):
        with k.here((0, 0, 0), a):
            with k.here((0, -.4, -.12)): twn_lattice(k, w, h + .1, "wide", tint, 0.); k.sheet([[(-w / 2, .09, h), (w / 2, .09, h)], [(-w / 2, .09, 0), (w / 2, .09, 0)]], tPAPER, glow * .5, False, "townlit")
            S = twn_slope(.72, .34, w / 2 + .3, .04, .0, 5)
            with k.here((0, -.72, h - .12)): twn_tiles(k, S, tile); twn_verge(k, S, tile); twn_under(k, S, 1., tint)
    with k.here((0, 0, h + .2)): twn_ridge(k, w / 2 + .32, tile, .18, .12, .0, 2)
def twn_wing(k, x, z0, z1, out, wall=tWASH, tile="#4b4f58"):
    """A white fire wall that stands out between one house and the next, with a cap of tiles."""
    k.box((x, -out / 2 + .06, (z0 + z1) / 2), (.26, out, z1 - z0), wall, kind="plaster"); k.box((x, -out / 2 + .05, z0 + .24), (.29, out + .05, .5), tSOOT, kind="planks"); k.box((x, -out / 2 + .05, z1 - .06), (.36, out + .08, .1), wall, kind="plaster"); twn_cap(k, [(x, .1, z1), (x, -out / 2, z1), (x, -out - .06, z1)], .52, .15, tile)
def twn_paper_behind(k, w, h, glow, y=.05): k.sheet([[(-w / 2, y, h), (w / 2, y, h)], [(-w / 2, y, 0), (w / 2, y, 0)]], tPAPER, glow, False, "townlit")
def twn_upstairs(k, xs, h, style, cut, tint, lit, wall=tCLAY, deep=2.5, rail=True):
    """An upper floor: what shows in each bay, and one or two furnished rooms behind it. style: slits, lattice, shoji or blinds."""
    r = k.r; n = len(xs) - 1; w = xs[-1] - xs[0]; m = 2 if n > 2 else 1; on = [lit * (r.uniform(.6, 1.25) if r.random() < .8 else 0.) for _ in range(m)]; fills = []
    def slits(k, a, H, g, i):
        twn_plaster(k, a, H, tWASH)
        with k.here((0, -.02, H * .4)): (i in (0, n - 1) and n > 3) or twn_slits(k, a - .34, H * .4, tWASH, g)
    def lattice(k, a, H, g, i): twn_lattice(k, a, H, cut, tint); twn_shoji(k, a, H - .03, g, 2, .8 if i % 2 else 0., (3, 6), .3, tint, .04)
    def shoji_(k, a, H, g, i): twn_shoji(k, a, H - .03, g, 2, -.85 if i % 3 == 1 else .8 if i % 4 == 2 else 0., (3, 6), .3, tint)
    def blinds(k, a, H, g, i): twn_shoji(k, a, H - .03, g, 2, .85 if i % 3 == 1 else 0., (3, 6), .3, tint); twn_blind(k, a - .05, H, r.choice((.35, .6, .85)))
    f = dict(slits=slits, lattice=lattice, shoji=shoji_, blinds=blinds)[style]; twn_storey(k, xs, h, [(lambda k, a, H, i=i: f(k, a, H, .85 * on[min(int(i / n * m), m - 1)], i)) for i in range(n)], tint, pads=False)
    for e, what in zip(range(m), r.choice(("parlour", "study", "bedroom", "dining", "store"), m, False)):
        with k.here((xs[0] + w * (e + .5) / m, .16, .1)): twn_room(k, w / m - .08, deep, h - .15, what, on[e], wall)
    if rail and style in ("shoji", "blinds"):
        with k.here(((xs[0] + xs[-1]) / 2, -.5, .02)): k.box((0, .22, -.02), (w - .1, .52, .05), tint, kind="planks"); twn_rail(k, w - .2, .72, ("bars", "boards", "cross")[int(r.integers(3))], tint); [k.set(POTS[int(r.integers(9))], (q * w, .18, .0), 0, .7) for q in r.uniform(-.42, .42, int(r.integers(3)))]
def twn_mise(k, w, d, h, trade, wall, tint, lit, base=.2):
    """The inside of a shop: a strip of earth floor behind the street, then the raised floor with everything that is for sale. The opening is at y = 0."""
    r = k.r
    with k.indoors():
        k.sheet([[(-w / 2, 1.25, base - .06), (w / 2, 1.25, base - .06)], [(-w / 2, 0, base - .06), (w / 2, 0, base - .06)]], "#5a4a3a", kind="townearth"); k.box((0, 1.22, base + .08), (w - .1, .06, .3), tint)
        with k.here((0, 1.25, base + .24)): twn_shell(k, w - .1, d - 1.25, h - .5, wall, "mats" if trade in ("tea", "cloth", "umbrellas") else "boards", tint)
        for e in (-1, 1): x = e * (w / 2 - .02); P = np.array([[(x, 0, h + base), (x, 1.27, h + base)], [(x, 0, 0), (x, 1.27, 0)]]); k.sheet(P if e > 0 else P[:, ::-1], wall, kind="plaster")
        k.sheet([[(-w / 2, 0, h + base - .26), (w / 2, 0, h + base - .26)], [(-w / 2, 1.3, h + base - .26), (w / 2, 1.3, h + base - .26)]], "#6b4f38", kind="planks"); x = np.arange(-w / 2 + .4, w / 2, .9); k.beam(np.column_stack([x, 0 * x, 0 * x + h + base - .32]), np.column_stack([x, 0 * x + 1.3, 0 * x + h + base - .32]), .1, .13, tint); GOODS[trade](k, w - .1); twn_dressing(k, w, d, h + base - .1, int(r.integers(99)))
        for e in (-1, 1):
            if lit: k.lamp((e * w * .27, .9, 2.2), 55. * lit, WARM[int(r.integers(5))], .22)
            if trade != "lanterns": twn_hung(k, "plain", (e * w * .27, 1.5, h + base - .3), 0, 1.05, .02)
def twn_entrance(k, w, h, tint, dye, mark, lit, way=1):
    """The household door: sliding screens standing ajar, lattice over them, a short curtain, sandals on the step."""
    twn_shoji(k, w, 1.98, .9 * lit, 2, .82 * way, (3, 6), .55, tint); k.beam((-w / 2, 0, 2.05), (w / 2, 0, 2.05), .1, .1, tint)
    with k.here((0, 0, 2.1)): twn_lattice(k, w, h - 2.1, "fine", tint, 0.); twn_paper_behind(k, w, h - 2.1, .8 * lit)
    twn_noren(k, w, 1.02, 3, dye, [(mark, 0, .5, min(.62, w * .4), "#ebe1c8")], -.16, 1.98); twn_stones(k, (0, -.42, -.27), (.95, .42, .2), "#8a857a", n=7); k.set("twn_sandals", (.05, -.42, -.17), k.r.normal(0, .2))
def twn_flank(k, d, zs, tint, wall, cut, crest, lit, seed, tile):
    """The side of a corner house, as good as its front: lattice bays with light behind, a skirt of split bamboo, a narrow roof."""
    n = max(2, int(round(d / 1.85))); xs = np.linspace(-d / 2 + .06, d / 2 - .06, n + 1); bay = lambda i: (lambda k, a, h: (twn_lattice(k, a, h, cut if i % 2 else "family", tint), twn_paper_behind(k, a, h, lit * (.9, .25, .7, 1.)[i % 4]))) if i % 3 != 2 else twn_half(1.3, tSOOT, wall, .8 * lit, True)
    with k.here((0, 0, zs[0])): twn_storey(k, xs, zs[1] - zs[0], [bay(i) for i in range(n)], tint, head=.3)
    twn_footing(k, d + .1, zs[0] + .02); twn_pent(k, d - .2, .95, 2.62, .36, xs, tint, tile, seed=seed + 9); [twn_hung(k, "crest", (x, -.82, 2.56), 26. * lit, .95, .06) for x in (xs[1], xs[-2])]
    with k.here((-d / 2 + 1.9, -.02, 0)): twn_skirt(k, 3.3)
    k.set("twn_bench", (d * .2, -.5, 0), .02); [k.set(p, (d * .2 + q, -.42, 0), 0, 1., 1) for p, q in (("twn_pot_morning", 1.05), ("twn_pot_mum", 1.45), ("twn_pot_bamboo", 1.85))]
    for a, b in zip(zs[1:-1], zs[2:]):
        with k.here((0, 0, a)): twn_storey(k, xs, b - a, [twn_half(.5, tSOOT, wall, .9 * lit * (i % 4 == 0) if i % 2 == 0 else None) for i in range(n)], tint, pads=False, head=.16)
def shop(name, trade="tea", w=7.2, floors=2, seed=0, d=7.5, lit=1., corner=0, tint=None, wall=None, upper=None, extras=True, col=None):
    """A merchant's townhouse, open to the street: goods under a tiled pent roof, a carved board above, rooms with their lamps lit upstairs.
    The middle of its front wall is at the origin, facing -y; the house runs back d metres. corner (-1 or 1) dresses that flank as a second front."""
    k = Twn(seed * 31 + len(trade)); r = k.r; board, shape, word, crest, dye, lamp_, cut = TRADES[trade]; tint = tint or (tSTAIN, tSOOT, tRED, "#4d3524")[int(r.integers(4))]; wall = wall or (tCLAY, tWASH, "#a8714a", "#cbb890", "#8f8a7c")[int(r.integers(5))]; tile = ("#4b4f58", "#565a60", "#54504e", "#454c5a")[int(r.integers(4))]
    n = max(2, int(round(w / 1.8))); xs = np.linspace(-w / 2 + .07, w / 2 - .07, n + 1); g = xs[1] - xs[0]; s = -corner or int(r.choice((-1, 1))); base, H1, H2 = .2, 2.86, r.uniform(1.95, 2.35); z1 = base + H1; out, zp, pitch = r.uniform(1.4, 1.62), 2.5, .38; door = n > 2; o0, o1 = (xs[1] if door and s < 0 else xs[0]), (xs[-2] if door and s > 0 else xs[-1]); ox, ow = (o0 + o1) / 2, o1 - o0; dx = s * (w / 2 - g / 2)
    twn_footing(k, w + .1, base + .02)
    with k.here((0, 0, base)):
        twn_frame(k, sorted({xs[0], o0, o1, xs[-1]}), H1, tint, .16, (), .34)
        if door:
            with k.here((dx, 0, .13)): twn_entrance(k, g - .15, H1 - .47, tint, dye, word if len(word) == 1 else crest, lit, s)
            with k.here((dx, .12, .1)): twn_room(k, g - .1, 2.6, H1 - .4, "empty", .6 * lit, tCLAY, "boards")
    with k.here((ox, 0, 0)): twn_mise(k, ow, 3.35, H1, trade, wall if wall != tWASH else tCLAY, tint, lit, base)
    # the pent roof with what hangs from it
    twn_pent(k, w + (.3 if corner else .5), out, zp, pitch, xs, tint, tile, gutter=s, seed=seed); soup = trade == "noodles"; m = max(3, int(ow / .4)); q = max(1, m // 2); tall = .92 if soup else .46
    if trade != "umbrellas":
        with k.here((ox, 0, 0)): twn_noren(k, ow - .1, tall, m, dye, [(word if soup and i % 2 else crest, (i - (q - 1) / 2) * (ow - .1) / q, tall / 2, tall * .56, "#ebe1c8") for i in range(q)], -out * .58 - .08, zp + out * pitch * .42 - .22, True, .7)
    for x in [ox - ow * .36, ox + ow * .36] * (trade != "lanterns") + [dx] * door: twn_hung(k, lamp_, (x, -out + .1, zp - .03), 30. * lit, 1.05, .06)
    # upstairs
    up = upper or ("slits", "lattice", "shoji", "blinds")[int(r.integers(4))]; roof = z1; zs = [base, z1 + .1]
    for f in range(1, floors):
        with k.here((0, 0, zs[-1])): twn_upstairs(k, xs, H2, up if f == 1 else "shoji", cut, tint, lit, tCLAY if wall == tWASH else wall)
        roof = zs[-1] + H2; zs.append(roof)
        if f < floors - 1: twn_pent(k, w + .4, 1., roof - .1, .36, xs, tint, tile, seed=seed + f); zs[-1] += .45
    top = twn_gable(k, w, d, roof + .02, r.uniform(.44, .52), 1.05, .42, tint, tile, wall=wall, arms=xs, seed=seed)
    # flanks and back
    for e in (-1, 1):
        with k.here((e * w / 2, d / 2, 0), e * math.pi / 2): twn_flank(k, d, zs, tint, wall, cut, crest, lit, seed, tile) if corner == e else twn_side(k, d, zs, tint, wall, seed=seed + e, windows=.45)
    with k.here((0, d, 0), math.pi): twn_side(k, w, zs, tint, wall, seed=seed + 7, windows=.6)
    if floors > 1 and r.random() < .6 and not corner: [twn_wing(k, e * (w / 2 - .02), zp + out * pitch * .55, z1 + .1 + H2 - .92, 1.02, tWASH, tile) for e in (-1, 1)]
    if extras:                                                                        # signs and belongings
        y, z, x = -out * .42, zp + out * pitch * .62, ox * .6
        with k.here((x, y, z)): twn_board(k, board, min(2.3, w * .36), .62, ("#4a2a18", "#1d1512", "#6b3a22")[int(r.integers(3))])
        k.beam([(x + e * .7, y + .02, z + .5) for e in (-1, 1)], [(x + e * .7, -.05, zp + out * pitch + .62) for e in (-1, 1)], .035, .035, tIRON, kind="metal")
        with k.here((-s * (w / 2 - .08), -.02, 0)): twn_hangsign(k, shape, word[:2] if word != "そば" else word, roof - .32 if floors > 1 else 2.4, .78, .72)
        k.set("twn_rainbarrels", (s * (w / 2 - .42), -out * .62 - .12, 0), 0, .92); k.set("twn_broom", (-s * (w / 2 - .02), -.12, 0), r.normal(0, .2)); k.set(POTS[int(r.integers(9))], (s * (w / 2 + .02), -.28, 0), 0, r.uniform(.8, 1.05)); k.set("twn_standlamp_" + trade, (dx - s * g * .62, -out - .1, 0), r.normal(0, .15), .95); k.lamp((dx - s * g * .62, -out - .1, .6), 22. * lit, "#ffc98c", .24)
        if r.random() < .75: twn_banner(k, dict(fish="鮮魚入荷", greens="朝採野菜", sake="新酒", tea="新茶", lanterns="御提灯", umbrellas="蛇の目傘", cloth="呉服太物", pottery="陶器市", tools="打刃物", noodles="手打そば")[trade], 3.3, .55, dye, at=(-s * (w / 2 + .05), -out - .25, 0), crest=crest)
        if floors > 1 and r.random() < .55: k.set("twn_firerack", (r.uniform(-.2, .2) * w, d / 2, top + .16), 0, .95)
        elif r.random() < .8:
            with k.here((r.uniform(-.25, .25) * w, d / 2, top + .08)): twn_vent(k, 1.4, .5, tile, tint, lit)
    return k.done(name, col)
