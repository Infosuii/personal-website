"""The carpenters' town: boardwalks propped off the rock, houses on their ledges, stair towers, piers on stilts, lamps, goods left where work stopped."""
from mathutils.bvhtree import BVHTree
WOOD, WORN, FRESH = "#4a372b", "#6b5a4a", "#b98a58"
CREWS = ["#c8321e", "#e8a11c", "#1f9a7a", "#e9e2d0", "#2b3f8f"]                  # one colour for each crew
way_yaw = lambda n: np.arctan2(np.asarray(n)[..., 0], -np.asarray(n)[..., 1])      # turns a front (-y) to look along n
class Ground:
    """Rays against finished rock: what lies under a post, how far a strut has to reach."""
    def __init__(s, *obs): bpy.context.view_layer.update(); d = bpy.context.evaluated_depsgraph_get(); s.t = [BVHTree.FromObject(o, d) for o in obs]
    def hit(s, p, d, far=300.): h = [t.ray_cast(Vector(p), Vector(d), far) for t in s.t]; h = [q for q in h if q[0] is not None]; return min(h, key=lambda q: q[3])[0] if h else None
    def down(s, P, floor=-4., far=300.): return np.array([(lambda q: floor if q is None else max(q[2], floor))(s.hit(p, (0, 0, -1), far)) for p in np.asarray(P, float).reshape(-1, 3)])

# ---------------------------------------------------------------- lamps that light what is near them
def glows(name, at, power=170., color="#ffa552", r=.2):
    l = bpy.data.lights.new(name, "POINT"); l.energy = power; l.color = C_(color); l.shadow_soft_size = r
    for i, p in enumerate(np.asarray(at, float).reshape(-1, 3)): o = bpy.data.objects.new(f"{name} {i}", l); S.collection.objects.link(o); o.location = p
def lanterns(name, at, size=1., power=170., every=1, col=None, seed=0, color="#ffa552"):
    """Paper lanterns hung from these points; every so many of them carries a light."""
    at = np.asarray(at, float).reshape(-1, 3); r = np.random.default_rng(seed); n = len(at)
    if n: stand(name, at, col or AMBER, r.uniform(0, 6.3, n), size * r.uniform(.85, 1.15, n), light_=r.uniform(.75, 1.2, n), tilt=r.normal(0, .05, (n, 3)), seed=seed); glows(name + " light", at[r.integers(0, every)::every] - UP * .55 * size, power * every, color)
AMBER = lamps("amber", "round", "#ff8326", "#ffd48c", 11.)

# ---------------------------------------------------------------- timber
def rail_(k, Q, h=1.05, gap=1.8, tint=WOOD):
    """A handrail along a line."""
    P = steps_(Q, gap); k.beam(P, P + UP * h * k.r.uniform(.97, 1.05, len(P))[:, None], .1, .1, tint); [k.beam(P[:-1] + UP * h * q, P[1:] + UP * h * q, .07, .08, tint) for q in (.45, .93)]
def boardwalk(k, E, N, out, g=None, post=3.6, rail=True, long_=False, back=.7):
    """Planks across joists let into the rock and propped from below. E: the rock's edge at deck height, N: the way out."""
    E, N = np.asarray(E, float), np.column_stack([N, 0 * N[:, 0]]) if np.shape(N)[1] == 2 else N; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; at = lambda x: (np.column_stack([np.interp(x, l, E[:, i]) for i in range(3)]), np.column_stack([np.interp(x, l, N[:, i]) for i in range(3)])); r = k.r
    x = np.arange(.2, l[-1], .36); p, n = at(x); m = len(x); k.beam(p - n * back + UP * r.normal(0, .012, m)[:, None], p + n * (out + r.normal(0, .07, m))[:, None], .33, .07, WORN, kind="wood")
    x = np.linspace(.3, l[-1] - .3, max(int(l[-1] / post), 1) + 1); p, n = at(x); k.beam(p - n * back - UP * .2, p + n * (out + .25) - UP * .2, .2, .26, WOOD); Q = lambda o, z: p + n * o + UP * z; [k.beam(Q(o, -.42)[:-1], Q(o, -.42)[1:], .2, .26, WOOD) for o in (out * .3, out - .25)]
    foot = p + n * (out - .3) - UP * .5; z = g.down(foot) if g else foot[:, 2] - 5
    if long_: k.pole(foot, np.column_stack([foot[:, :2], z - .4]), .15, WOOD, .18, 7); q = np.minimum(foot[:, 2] - z, 5.5); k.beam(foot[:-1] - UP * .3, foot[1:] - UP * q[1:, None] * .8, .1, .13, WOOD); k.beam(foot[1:] - UP * .3, foot[:-1] - UP * q[:-1, None] * .8, .1, .13, WOOD)
    else: k.beam(foot, p - n * .3 - UP * (3.4 + r.uniform(0, 1.2, len(p)))[:, None], .17, .2, WOOD); k.beam(p + n * out * .45 - UP * .5, p - n * .2 - UP * 2.6, .13, .15, WOOD)
    if rail: rail_(k, Q(out - .12, .04))
    return Q(out - .12, .04), n
def stairtower(k, c, n, z0, z1, wide=1.15, run=4.2):
    """Flights that turn back on each other inside a timber frame. c: the middle of its foot, n: the way out. Returns lamp hooks."""
    n = np.array((*n[:2], 0.)); n /= np.linalg.norm(n); t = np.array((-n[1], n[0], 0.)); m = max(int(round((z1 - z0) / 2.6)), 1); h = (z1 - z0) / m; c = np.array((*c[:2], 0.)); hooks = []
    for a in (-1, 1):
        for b in (-1, 1): q = c + t * a * (run / 2 + .65) + n * b * (wide + .12); k.beam(q + UP * (z0 - .6), q + UP * (z1 + 2.3), .2, .2, WOOD)
    for i in range(m):
        s_ = 1 if i % 2 else -1; o = n * (wide / 2 + .06) * s_; a, b = c + o - t * run / 2 * s_ + UP * (z0 + h * i), c + o + t * run / 2 * s_ + UP * (z0 + h * (i + 1)); d = np.linspace(0, 1, int(h / .2))[:, None]; p = a + (b - a) * d; k.beam(p - n * wide / 2, p + n * wide / 2, .3, .05, WORN, kind="wood"); [k.beam(a + n * e * wide / 2 - UP * .1, b + n * e * wide / 2 - UP * .1, .08, .26, WOOD) for e in (-1, 1)]; k.beam(a + n * s_ * wide / 2 + UP * .95, b + n * s_ * wide / 2 + UP * .95, .06, .07, WOOD)
        e = c + t * (run / 2 + .4) * s_ + UP * (z0 + h * (i + 1)); k.box(e, (.95, wide * 2.2, .08), WORN, math.atan2(t[1], t[0]), kind="wood"); hooks.append(e + t * s_ * .5 + n * s_ * .5 + UP * 2.1); [k.beam(c + t * a_ * (run / 2 + .65) + n * b_ * (wide + .12) + UP * (z0 + h * i), c + t * a_ * (run / 2 + .65) - n * b_ * (wide + .12) + UP * (z0 + h * (i + 1)), .08, .1, WOOD) for a_, b_ in ((-1, 1), (1, -1))]
    top = c + UP * (z1 + 2.4); u = np.linspace(-1, 1, 7); R = np.stack([np.stack([top + t * q * (run / 2 + 1.3) + n * v * (wide + .9) + UP * (.95 * (1 - abs(v)) + .1 * q * q) for v in u]) for q in np.linspace(-1, 1, 5)]); k.sheet(R, "#3b3029", kind="planks"); return np.array(hooks)
def pier(k, c, w, d, yaw, z, g=None, gap=3., rail=(0, 1, 2)):
    """A deck on long legs with braces between them. Its front looks along -y before turning."""
    cs, sn = math.cos(yaw), math.sin(yaw); R = lambda x, y, h: np.column_stack([c[0] + x * cs - y * sn, c[1] + x * sn + y * cs, np.broadcast_to(h, np.shape(x))]).astype(float); n = int(w / .36); x = np.linspace(-w / 2 + .15, w / 2 - .15, n); k.beam(R(x, 0 * x - d / 2 + k.r.normal(0, .05, n), z), R(x, 0 * x + d / 2, z), .33, .07, WORN, kind="wood")
    X, Y = np.meshgrid(np.linspace(-w / 2 + .3, w / 2 - .3, max(int(w / gap), 1) + 1), np.linspace(-d / 2 + .3, d / 2 - .3, max(int(d / gap), 1) + 1)); T = R(X.ravel(), Y.ravel(), z - .3); b = g.down(T - UP * .3) if g else T[:, 2] - 6; k.pole(np.column_stack([T[:, :2], b - .5]), T, .17, WOOD, .15, 7); F = np.column_stack([T[:, :2], np.maximum(b, z - 5.5)]).reshape(*X.shape, 3); T = T.reshape(*X.shape, 3)
    for A, B in ((T[:, :-1], F[:, 1:]), (T[:, 1:], F[:, :-1])): k.beam(A[::len(A) - 1].reshape(-1, 3), B[::len(B) - 1].reshape(-1, 3), .09, .13, WOOD)
    for A, B in ((T[:-1], F[1:]), (T[1:], F[:-1])): k.beam(A[:, ::A.shape[1] - 1].reshape(-1, 3), B[:, ::B.shape[1] - 1].reshape(-1, 3), .09, .13, WOOD)
    [k.beam(T[j, 0] - UP * .0, T[j, -1] - UP * .0, .2, .26, WOOD) for j in range(len(T))]; q = [R(np.array([a, b_]), np.array([e, f]), z + .04) for a, e, b_, f in ((-w / 2, -d / 2, w / 2, -d / 2), (w / 2, -d / 2, w / 2, d / 2), (-w / 2, -d / 2, -w / 2, d / 2), (-w / 2, d / 2, w / 2, d / 2))]; [rail_(k, q[i]) for i in rail]; return R

def town(name, b, levels, span, g, seed=0, out=2.9, homes=None, gap=(1., 3.6), power=190., keepout=()):
    """Every ledge of a bluff made into a street: boardwalk, houses with their backs to the rock, stair towers to the next, lamps. Returns the lamp points and free places along the walks."""
    r = np.random.default_rng(seed); k = Works(seed); homes = homes or houses; width = {o.name: float(np.ptp([v[0] for v in o.bound_box])) - 1.8 for o in homes.objects}; names = [o.name for o in homes.objects]; hang, free, H, yaws, kinds, sizes = [], [], [], [], [], []
    for i, lv in enumerate(levels):
        a, m, _ = b.seg[2 * lv + 1]; z = float(np.median(b.Zs[:, 2 * lv + 1])) + .5; e = b.Os[:, 2 * lv + 1]; ok = np.flatnonzero((b.A[:, 0] > span[0] + i * 1.5) & (b.A[:, 0] < span[1] - i * 1.5)); q = ok[:: max(int(1.2 / b.du), 1)]; N = b.way[q]; E = np.column_stack([b.line[q] + N * e[q][:, None], np.full(len(q), z)]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; at = lambda x: (np.array([np.interp(x, L, E[:, j]) for j in range(3)]), (lambda v: v / np.linalg.norm(v))(np.array([np.interp(x, L, N[:, j]) for j in (0, 1)])))
        Q, n = boardwalk(k, E, N, out, g, long_=i == 0); hang.append(Q[1::2] + n[1::2] * .12 + UP * 2.3); k.beam(Q[1::2], Q[1::2] + UP * 2.45, .1, .1, WOOD); k.beam(Q[1::2] + UP * 2.4 - n[1::2] * .15, Q[1::2] + UP * 2.4 + n[1::2] * .4, .07, .07, WOOD)
        x = r.uniform(1, 4); tower_ = r.uniform(.25, .75) * L[-1]
        while x < L[-1] - 4:
            j = int(r.integers(0, len(names))); w = width[names[j]]
            if i + 1 < len(levels) and x < tower_ < x + w + 2: p, n_ = at(x + 3.4); hang.append(stairtower(k, p - np.r_[n_, 0] * 1.6, n_, z, float(np.median(b.Zs[:, 2 * levels[i + 1] + 1])) + .5)); x += 7.4; tower_ = -9; continue
            p, n_ = at(min(x + w / 2, L[-1] - 1)); d = np.r_[n_, 0]; k_ = r.uniform(.86, 1.)
            if not any(np.hypot(p[0] - u, p[1] - v) < s_ and abs(z - h) < 6 for u, v, h, s_ in keepout): H.append(p - d * 3.7 - UP * .25); yaws.append(way_yaw(n_) + r.normal(0, .03)); kinds.append(j); sizes.append(k_); free.append((p + d * .5, n_)); hang.append((p - d * .35 + UP * 2.55)[None] + np.r_[-n_[1], n_[0], 0] * np.linspace(-w * .36, w * .36, max(int(w / 2.6), 2))[:, None])
            x += w * k_ + r.uniform(*gap)
    stand(name + " houses", H, homes, np.array(yaws), np.array(sizes), np.array(kinds)); k.done(name + " timber"); at = np.concatenate(hang); lanterns(name + " lamps", at, 1.15, power, 3, seed=seed); return at, free
