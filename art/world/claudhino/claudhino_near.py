"""What stands close to the camera at rest: the lip of rock, a pine the wind has bent for two hundred years, two lanterns, the master's table with the brief on it."""

def windpine(name, P, r0, pads, seed=0, fine=1., tip="#33604a", bark_=BARK2):
    """A pine whose trunk runs along the points P, with limbs to flat pads of needles. pads: (share along the trunk, dx, dy, dz, radius)."""
    r = np.random.default_rng(seed); w = Works(seed); T = bend(P, 60); u = np.linspace(0, 1, 60); w.tube(T, r0 * (1.02 - .86 * u ** .8), bark_, 26, .26, 5., .8, seed); Q, Z = [], []
    for i, (t, dx, dy, dz, R) in enumerate(pads):
        a = T[int(t * 59)]; c = a + (dx, dy, dz); L = np.linalg.norm(c - a); m1 = a + (c - a) * .35 + np.array((0, 0, -.1 * L)) + r.normal(0, .06 * L, 3); m2 = a + (c - a) * .72 + np.array((0, 0, .04 * L)) + r.normal(0, .05 * L, 3); w.tube(bend([a, m1, m2, c - UP * R * .12], 16), np.linspace(r0 * (.42 - .22 * t), r0 * .07, 16), bark_, 9, .2, 4., 0, i)
        for q in range(9): b = q * 2.4 + r.uniform(-.3, .3); l = R * r.uniform(.5, .86); w.path(bend([c - UP * R * .12, c + np.array((math.cos(b) * l * .5, math.sin(b) * l * .5, -.04 * R)), c + np.array((math.cos(b) * l, math.sin(b) * l, .06 * R))], 7), r0 * .05, bark_, 5, 0., r0 * .02)
        n = int(620 * fine * R * R); q = np.sqrt(r.random(n)); b = r.uniform(0, math.tau, n); lobe = 1 + .2 * np.sin(b * 3 + i) + .12 * np.sin(b * 7 + i * 2); C = c + np.column_stack([np.cos(b) * q * R * lobe, np.sin(b) * q * R * lobe, R * (.26 * (1 - q ** 2) + .05 * np.sin(b * 5 + i)) + r.normal(0, .03 * R, n)]); m = 34; ax = np.column_stack([np.cos(b) * q * .8, np.sin(b) * q * .8, np.full(n, .9)]) + r.normal(0, .22, (n, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]
        l = np.linspace(-.05, .13, m); D = ball(n * m, r) * .8 + np.repeat(ax, m, 0) * .75; S_ = np.repeat(C, m, 0) + np.repeat(ax, m, 0) * np.tile(l, n)[:, None]; Q.append(leaves_(S_, D, ball(n * m, r), r.uniform(.13, .22, n * m), .0062)); Z.append(np.repeat(np.clip(.25 + .75 * (1 - q ** 3) + r.normal(0, .15, n), 0, 1), m) * np.tile(np.linspace(.55, 1, m), n)); w.pole(C - ax * .1, C + ax * .1, .008, bark_, .005, 4)
    o = w.done(name + " wood"); f = leafmesh(name + " needles", np.concatenate(Q), np.concatenate(Z), foliage_own(name, tip), seed); return o, f, T
def foliage_own(name, tip, root=None, through=.35):
    """Leaves of a single plant, coloured by itself and not by the copy it belongs to."""
    tip = C_(tip); root = tuple(v * .22 for v in tip) if root is None else C_(root)
    def make(t): o, d = attr(t, "own", out="Fac"), attr(t, "deep", out="Fac"); return surface(t, mix(t, d, root, tip) * (.6 + .8 * o), .5, spec=.35, through=through)
    return material(name + " leaf", make)
def swinging(o, at, amp=.05, pace=1.3, phase=0.):
    """Hangs an object by its own origin and lets the wind move it."""
    o.location = at
    for i, (a, q) in enumerate(((amp * .7, 1.), (amp, .83))): d = o.driver_add("rotation_euler", i).driver; d.expression = f"{.45 * amp if i else 0.:.3f}+{a:.3f}*sin(frame/24*{pace * q:.3f}+{phase + i:.2f})+{a * .4:.3f}*sin(frame/24*{pace * q * 2.3:.3f}+{phase * 2 + i:.2f})"
    return o

def again(root, places, name=None):
    """The same model, with everything that hangs on it, at more places: (where, turn, size)…"""
    c = collection("again " + root.name); obs = [root, *root.children_recursive]
    for o in obs: [q.objects.unlink(o) for q in list(o.users_collection)]; c.objects.link(o)
    root.location = (0, 0, 0); root.rotation_euler = (0, 0, 0)
    for i, (at, yaw, k) in enumerate(places): o = bpy.data.objects.new(f"{name or root.name} {i}", None); o.instance_type = "COLLECTION"; o.instance_collection = c; S.collection.objects.link(o); o.location = at; o.rotation_euler = (0, 0, yaw); o.scale = (k,) * 3
def gallery(k, g, P, out, inward, **kw):
    """A plank road let into a cliff: P is roughly where it runs, inward (x, y) is a point inside the rock. Returns its outer edge and the way out."""
    P = steps_(P, 1.2); E, N = [], []
    for p in P:
        d = np.array((*(np.asarray(inward, float) - p[:2]), 0.)); d /= np.linalg.norm(d); h = [g.hit(p - d * 6 + UP * z, d, 60) for z in (-.6, .6, 1.8)]; h = [np.dot(np.array(q) - p, d) for q in h if q is not None]; E.append(p + d * (min(h) if h else 0) + d * .15); N.append(-d[:2])
    E, N = np.array(E), np.array(N); w = np.hanning(9)[1:-1]; w /= w.sum(); f = lambda A: np.column_stack([np.convolve(np.pad(A[:, i], 3, "edge"), w, "valid") for i in range(A.shape[1])]); E, N = f(E), f(N); return boardwalk(k, E, N / np.linalg.norm(N, axis=1)[:, None], out, g, **kw)
