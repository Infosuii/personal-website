# Runs inside intro.py. The golden eagle that leads the way, feather by feather, on the bones of the old one: pose() bends any set of points, so the flight stays as it was.
# Its own axes: x along the wings, y up, z ahead. t_bird.py draws it on its own.
def bi_unit(a): return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
BI = lambda *cs: np.array([C_(c) for c in cs], float)
class Plumage:
    """Collects feathers. Every one is a small curved vane with a shaft, narrow at its root and rounded at its tip."""
    def __init__(s, seed=0): s.v, s.f, s.c, s.a, s.n, s.r = [], [], [], [], 0, np.random.default_rng(seed)
    def add(s, P, F, C, A):
        s.v.append(P.reshape(-1, 3)); s.f.append(np.asarray(F) + s.n); s.c.append(np.broadcast_to(C, P.shape).reshape(-1, 3)); s.a.append(np.broadcast_to(A, (*P.shape[:-1], 3)).reshape(-1, 3)); s.n += P.shape[0] * P.shape[1] if P.ndim == 3 else len(P)
    def feathers(s, B, D, N, L, W, root, tip, band=None, bend=.06, camber=.16, lead=.5, finger=0., point=0., nl=9, nw=5, ruffle=.03):
        """B roots, D directions, N which way is out, L and W their size; root and tip colours; lead: where the shaft lies; finger: how much the outer half narrows; point: how sharp the end is."""
        B, D, N = [np.asarray(q, float).reshape(-1, 3) for q in (B, D, N)]; n = len(B); r = s.r; f = lambda q: np.broadcast_to(np.asarray(q, float), (n,)); L, W, bend, finger = f(L), f(W), f(bend), f(finger); root, tip = [np.broadcast_to(np.asarray(q, float), (n, 3)) for q in (root, tip)]
        D = bi_unit(D + r.normal(0, ruffle, (n, 3))); N = bi_unit(N - (N * D).sum(1)[:, None] * D); S_ = np.cross(D, N); v = np.linspace(0, 1, nl) ** .85; u = np.linspace(-1, 1, nw); own = r.random(n); shade = r.uniform(.86, 1.14, n); tint = None if band is None else np.broadcast_to(np.asarray(band[2], float), (n, 3))
        for i in range(n):
            w = W[i] / 2 * (.36 + .64 * np.clip(v / .3, 0, 1) ** .7) * (1 - finger[i] * ss_(.46, .62, v)) * np.sqrt(np.clip(1 - np.clip((v - (.8 - .45 * point)) / (.2 + .45 * point), 0, 1) ** (2.2 - point), 0, 1) + .002); x = np.where(u < 0, u * 2 * lead, u * 2 * (1 - lead))
            z = camber * W[i] * (1 - u ** 2)[None] - (bend[i] * L[i] * v ** 2)[:, None]; e = (1 + .035 * np.sin(v * 31 + own[i] * 20))[:, None]
            P = B[i] + D[i] * (L[i] * v)[:, None, None] + S_[i] * (w[:, None] * x[None] * e)[..., None] + N[i] * z[..., None]; k = (v ** .8)[:, None, None]; c = (root[i] * (1 - k) + tip[i] * k) * shade[i]
            if band is not None: q = (ss_(band[0], band[0] + .05, v) * (1 - ss_(band[1], band[1] + .04, v)))[:, None, None]; c = c * (1 - q) + tint[i] * q
            s.add(P, grid(nl, nw), np.broadcast_to(c, P.shape), np.stack(np.broadcast_arrays(u[None], v[:, None], own[i]), -1))
    def solid(s, P, c, own=.5):
        """A closed-in shape from rings of points, plain skin."""
        s.add(P, grid(*P.shape[:2]), np.broadcast_to(np.asarray(c, float), P.shape), np.stack(np.broadcast_arrays(np.zeros((1, P.shape[1])) + .5, np.linspace(.7, .95, P.shape[0])[:, None], own), -1))
    def ball(s, at, R, c, own=.5, m=12): a = np.linspace(0, math.tau, m + 1); b = np.linspace(-math.pi / 2, math.pi / 2, 9); s.solid(np.asarray(at, float) + np.stack([np.outer(np.cos(b), np.cos(a)), np.repeat(np.sin(b)[:, None], m + 1, 1), np.outer(np.cos(b), np.sin(a))], -1) * R, c, own)
def ss_(a, b, x): k = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
UMBER, BARK_, BRONZE, AMBER_, GOLDEN, STRAW_, CREAM_, ASH_, HORN = BI("#57371a", "#6f4720", "#97632a", "#b87a26", "#d99a35", "#ecc067", "#f4dfa8", "#8d7a5c", "#2b2826")

def bird():
    k = Plumage(12); r = k.r
    lead = lambda x: np.interp(x, [.08, .27, .48, .577, .654, .77, .865, .95, 1.03], [.195, .228, .287, .309, .313, .288, .262, .24, .22]); top = lambda x: np.interp(x, [.05, .2, .5, .7, .95, 1.31], [.07, .098, .122, .118, .114, .15])
    at = lambda x, back, lift=0.: np.column_stack([x, top(x) + lift, lead(x) - back])
    for e in (-1., 1.):
        n0 = len(k.v); up_, dn_ = np.array((0, 1., 0)), np.array((0, -1., 0))
        # the arm under the feathers
        x = np.linspace(.05, .98, 26); R = np.interp(x, [.05, .3, .6, .98], [.045, .034, .026, .008]); a = np.linspace(0, math.tau, 11); k.solid(np.stack([np.repeat(x[:, None], 11, 1), top(x)[:, None] - .012 + np.outer(R * .62, np.sin(a)), lead(x)[:, None] - .03 + np.outer(R * 1.15, np.cos(a))], -1), BARK_ * .8)
        # flight feathers: ten fingers from the hand, sixteen secondaries from the arm
        TX = np.array([.632, .737, .852, .972, 1.083, 1.176, 1.252, 1.3, 1.312, 1.285]); TZ = np.array([-.37, -.374, -.352, -.316, -.256, -.184, -.095, -.004, .08, .156]); bx = np.linspace(.585, .94, 10); B = at(bx, np.linspace(.085, .03, 10), -.006 - np.arange(10) * .0012); T = np.column_stack([TX, np.interp(TX, [.6, .95, 1.31], [.098, .118, .152]), TZ]); D = T - B; i = np.arange(10)
        k.feathers(B, D, up_, np.linalg.norm(D, axis=1) * 1.015, .074 - i * .0021, BRONZE * .8, UMBER, bend=-.02, camber=.1, lead=np.nan_to_num(.3), finger=np.interp(i, [2, 5, 9], [0., .34, .44]), nl=16, nw=7, ruffle=.004)
        n = 16; x = np.linspace(.145, .572, n); B = at(x, .075, -.004 - np.arange(n)[::-1] * .0006); tz = np.interp(x, [.14, .27, .42, .57], [-.25, -.262, -.255, -.232]); D = np.column_stack([np.interp(x, [.14, .57], [-.01, .055]), 0 * x - .012, tz - B[:, 2]]); k.feathers(B, D, up_, np.linalg.norm(D, axis=1), .058, AMBER_ * .7, UMBER * 1.1, (.88, .95, AMBER_ * .75), bend=.035, camber=.12, lead=.36, nl=14, nw=7, ruffle=.006)
        # coverts in overlapping rows, smaller and brighter towards the leading edge
        for m, (x0, x1, back, L, W, lift, c0, c1, j) in enumerate(((.60, .955, .055, .185, .05, .004, BRONZE, BARK_, 11), (.13, .6, .052, .175, .05, .005, AMBER_, BRONZE, 18), (.125, .9, .034, .12, .044, .010, GOLDEN * .82, AMBER_ * .85, 28), (.12, .95, .018, .088, .036, .0145, AMBER_, GOLDEN * .86, 36), (.115, .97, .002, .072, .031, .018, GOLDEN * .85, AMBER_, 42), (.11, .98, -.012, .058, .026, .0195, GOLDEN, STRAW_ * .82, 46))):
            x = np.linspace(x0, x1, j) + r.normal(0, .003, j); q = ss_(.55, .97, x) * (.95 if m else 1.15); D = np.column_stack([np.sin(q * .9) * .9 + .05, 0 * x - .05 - .02 * m, -np.cos(q * .8)]); k.feathers(at(x, back, lift), D, up_, L * r.uniform(.93, 1.07, j) * (1 - .25 * ss_(.8, 1., x)), W, c0 * .75, c1, (.8, .97, np.minimum(c1 * 1.55, .95)), bend=.1, camber=.2, nl=7, nw=5)
        # the thumb, lying along the front of the hand
        k.feathers(np.column_stack([.66 + np.arange(3) * .012, top(np.full(3, .66)) + .017 - np.arange(3) * .003, lead(np.full(3, .66)) - .004 - np.arange(3) * .012]), np.column_stack([np.ones(3), 0 * np.ones(3), -.16 - .1 * np.arange(3)]), up_, (.15, .125, .1), .032, BRONZE, UMBER * 1.3, bend=.02, nl=8, nw=5)
        # underneath: pale lining, dark flight feathers showing beyond it
        for m, (back, L, W, c0, c1, j) in enumerate(((.05, .17, .05, ASH_, BRONZE, 26), (.028, .12, .042, STRAW_ * .7, AMBER_ * .9, 32), (.006, .085, .036, STRAW_ * .8, GOLDEN * .8, 38))): x = np.linspace(.12, .93, j); q = ss_(.55, .97, x); k.feathers(at(x, back, -.016 - .005 * m), np.column_stack([np.sin(q * .9) * .8, 0 * x + .03, -np.cos(q * .8)]), dn_, L, W, c0 * .8, c1, (.8, .97, CREAM_ * .7), bend=.06, nl=6, nw=5)
        # scapulars drape the shoulder over the wing's root
        for m in range(6): z = np.linspace(.2, -.08, 12) - .011 * (m % 2); x = .04 + .021 * m + 0 * z + r.normal(0, .003, 12); k.feathers(np.column_stack([x, np.interp(x, [.03, .09, .16], [.094, .099, .104]) - .012 * ss_(.02, -.1, z), z]), np.column_stack([.05 + .03 * m + 0 * z, -.07 + 0 * z, -1 + 0 * z]), np.column_stack([.12 + 0 * z, 1 + 0 * z, 0 * z]), .1 * r.uniform(.9, 1.1, 12), .042, AMBER_ * .62, BRONZE, (.78, .97, GOLDEN * .9), nl=7, nw=5)
        # a talon tucked under the tail
        f0 = np.array((.036, -.082, -.2)); s_ = np.linspace(0, 1, 6)[:, None]; k.solid(np.stack([f0 + (0, .02, .1) * (1 - s_) + np.column_stack([np.cos(q) * .016 + 0 * s_[:, 0], np.sin(q) * .016 + 0 * s_[:, 0], 0 * s_[:, 0]]) for q in np.linspace(0, math.tau, 8)], 1), GOLDEN)
        for j, y in enumerate((-.02, -.007, .006, .018)):
            P = f0 + np.column_stack([y + y * 1.2 * s_[:, 0], -.012 * np.sin(s_[:, 0] * 3) - .004, -.085 * s_[:, 0]]); q = np.linspace(0, math.tau, 7); rr = np.interp(s_[:, 0], [0, .62, .66, 1], [.0085, .0075, .006, .0008]); k.solid(P[:, None] + np.stack([np.outer(rr, np.cos(q)), np.outer(rr, np.sin(q)), 0 * np.outer(rr, q)], -1), np.where(s_[:, :, None] < .63, STRAW_ * .85, HORN * .5))
        if e < 0:
            for i in range(n0, len(k.v)): k.v[i] = k.v[i] * (-1, 1, 1); k.f[i] = k.f[i][:, ::-1]
    # the body: a spindle, and feathers laid round it from neck to rump
    Z = np.array([.34, .28, .22, .14, .05, -.05, -.15, -.24, -.31, -.37]); RX = np.array([.056, .07, .092, .114, .128, .126, .108, .08, .055, .036]); RT = np.array([.054, .064, .078, .09, .094, .092, .082, .064, .046, .032]); RB = np.array([.056, .072, .092, .106, .11, .106, .09, .066, .046, .032]); YC = np.array([.03, .02, .008, 0, -.002, -.002, -.002, -.002, -.004, -.006])
    def hull(a, z): x, t, b, y = [np.interp(-z, -Z, q) for q in (RX, RT, RB, YC)]; s_ = np.sin(a); return np.stack([np.cos(a) * x, y + np.where(s_ > 0, t, b) * s_, np.broadcast_to(z, np.shape(a)) * 1.], -1)
    a = np.linspace(0, math.tau, 25); zz = np.linspace(.34, -.37, 30); k.solid(np.stack([hull(a, z) * (.96, .96, 1) for z in zz]), BARK_ * .8)
    rows = np.linspace(.31, -.31, 27)
    for j, z in enumerate(rows):
        m = int(np.interp(z, [-.31, -.05, .31], [15, 27, 19])); a = (np.arange(m) + .5 * (j % 2)) * math.tau / m; P = hull(a, z); Q = hull(a, z - .02); D = bi_unit(Q - P); T = hull(a + .02, z) - P; N = bi_unit(np.cross(T, D)); N *= np.sign((N * (P - (0, .0, z))).sum(1))[:, None]; b_ = ss_(-.25, .55, np.sin(a))[:, None]; neck = ss_(.16, .27, z)
        c1 = (BRONZE * (1 - b_) + BARK_ * 1.25 * b_) * (1 - neck) + GOLDEN * neck; c0 = c1 * .72; k.feathers(P, D + N * .05, N, np.interp(z, [-.3, 0, .3], [.085, .078, .082]) * r.uniform(.92, 1.08, m), np.interp(z, [-.3, 0, .2, .3], [.04, .044, .034, .022]), c0, c1, (.76, .97, np.minimum(c1 * 1.7, .95)), bend=.12, camber=.22, point=.35 * neck, nl=6, nw=5)
    # the head: small scales, then long pale hackles down the nape
    HC, HR = np.array((0, .034, .388)), np.array((.047, .043, .082)); el = lambda a, q: HC + np.stack([np.cos(a) * np.sin(q) * HR[0], np.sin(a) * np.sin(q) * HR[1], np.broadcast_to(np.cos(q), np.shape(a)) * HR[2]], -1); a = np.linspace(0, math.tau, 21); k.solid(np.stack([el(a, q) for q in np.linspace(.05, math.pi - .05, 14)]) * (.97, .97, 1.) , AMBER_)
    for j, q in enumerate(np.linspace(.42, 2.5, 15)):
        m = int(9 + 13 * math.sin(q)); a = (np.arange(m) + .5 * (j % 2)) * math.tau / m; P = el(a, q); D = bi_unit(el(a, q + .1) - P); N = bi_unit((P - HC) / HR ** 2); keep = ~((q < 1.1) & (np.abs(np.abs(P[:, 0]) - .034) < .012) & (np.abs(P[:, 1] - .046) < .013)); g = ss_(-.4, .6, np.sin(a))[:, None]; c = AMBER_ * (1 - g) + GOLDEN * g
        k.feathers(P[keep], (D + N * .06)[keep], N[keep], .03 + .034 * ss_(1., 2.3, q), .0165, (c * .7)[keep], (c * 1.08)[keep], (.78, .98, STRAW_), bend=.1, camber=.2, point=.5, nl=5, nw=3)
    for z, L in ((.375, .085), (.352, .095), (.328, .1), (.3, .105), (.268, .11), (.235, .11)): m = 23; a = np.linspace(-.25, math.pi + .25, m) + r.normal(0, .03, m); P = hull(a, z) * (.97, .97, 1.) + (0, .012 * ss_(.3, .37, z), 0); D = bi_unit(hull(a, z - .02) - hull(a, z)); N = bi_unit(P - (0, .01, z)); k.feathers(P, D + N * .035, N, L * r.uniform(.85, 1.1, m), .019, GOLDEN * .75, STRAW_, (.7, .99, CREAM_), bend=.08, camber=.2, point=.8, nl=7, nw=3)
    for e in (-1, 1):
        k.ball((e * .0365, .047, .423), .0105, STRAW_ * 1.1, .2); k.ball((e * .0405, .0475, .4265), .0076, HORN * .12, .9); a = np.linspace(0, 1, 7)[:, None]; P = np.array((e * .024, .06, .456)) * (1 - a) + np.array((e * .05, .061, .39)) * a; q = np.linspace(0, math.tau, 7); w = .0078 * np.sin(a[:, 0] * 2.6 + .35); k.solid(P[:, None] + np.stack([np.outer(w, np.cos(q)) * 1.2, np.outer(w, np.sin(q)) * .7, 0 * np.outer(w, q)], -1), AMBER_ * .8)
    q = np.linspace(0, math.tau, 13); PZ = np.array([(.03, .446), (.033, .466), (.032, .49), (.027, .515), (.015, .537), (-.002, .549), (-.02, .549), (-.03, .543)]); RB_ = np.array([.03, .028, .025, .021, .0158, .0104, .0056, .0008]); t_ = np.gradient(PZ, axis=0); t_ /= np.linalg.norm(t_, axis=1)[:, None]; c = np.where(np.arange(8)[:, None, None] < 3, GOLDEN * 1.05, HORN * .55)
    k.solid(np.stack([np.stack([np.cos(q) * w * .62, y + np.sin(q) * w * t[1], z - np.sin(q) * w * t[0]], -1) for (y, z), w, t in zip(PZ, RB_, t_)]), c); lo = np.linspace(0, 1, 5)[:, None]; P = np.array((0, .008, .45)) * (1 - lo) + np.array((0, .0, .52)) * lo; w = .018 * (1 - lo[:, 0] * .85); k.solid(P[:, None] + np.stack([np.outer(w, np.cos(q)) * .8, np.outer(w, np.sin(q)) * .5, 0 * np.outer(w, q)], -1), HORN * .8)
    # the tail: twelve broad feathers with a dark band, under two rows of coverts
    i = np.arange(12) - 5.5; f = i / 5.5 * .4; o = np.argsort(-np.abs(i)); B = np.column_stack([i * .0075, -.002 + (5.5 - np.abs(i)) * .0016, np.full(12, -.292)]); k.feathers(B[o], np.column_stack([np.sin(f), 0 * f - .02, -np.cos(f)])[o], (0, 1, 0), (.42 - .03 * (np.abs(i) / 5.5) ** 2)[o], .066, ASH_ * 1.1, ASH_ * .62, (.74, .93, UMBER * .8), bend=.03, camber=.1, nl=15, nw=7, ruffle=.004)
    for m, (L, W, y, c, j) in enumerate(((.2, .046, .012, BRONZE, 11), (.15, .044, .02, AMBER_ * .9, 9))): i = np.linspace(-1, 1, j); f = i * .34; k.feathers(np.column_stack([i * .044, y - .012 * i * i, np.full(j, -.272 + .012 * m)]), np.column_stack([np.sin(f), 0 * f - .05, -np.cos(f)]), np.column_stack([i * .3, 0 * f + 1, 0 * f]), L, W, c * .7, c, (.78, .97, STRAW_ * .85), nl=8, nw=5)
    i = np.linspace(-1, 1, 9); f = i * .3; k.feathers(np.column_stack([i * .036, -.034 + .012 * i * i, np.full(9, -.275)]), np.column_stack([np.sin(f), 0 * f + .06, -np.cos(f)]), np.column_stack([i * .3, 0 * f - 1, 0 * f]), .17, .044, STRAW_ * .6, STRAW_ * .8, (.8, .97, CREAM_ * .8), nl=8, nw=5)
    return np.concatenate(k.v), np.concatenate(k.f), np.concatenate(k.c), np.concatenate(k.a)
def plume_(t):
    """Gold with a dark root to every feather, so that each row lies in the shadow of the one above it."""
    c = attr(t, "tone", out="Vector"); u, v, own = attr(t, "vane", out="Vector").split(); m = u.abs(); barb = noise(t, vec(t, (v * 34. - m * 9.) + own * 40., m * 2.2, own * 17.), 1., 3, .6); shaft = 1. - smooth(t, .04, .16, m); rim = smooth(t, .66, 1., m) * .35 + smooth(t, .84, 1., v) * .5
    g = c * (.66 + .68 * barb) * (.3 + .82 * smooth(t, .02, .58, v)); g = mix(t, (rim * .5).sat(), g, c * 1.5); g = mix(t, shaft * .5 * smooth(t, .1, .4, v), g, c * 1.75)
    gild = t.nodes.new("ShaderNodeValue"); gild.label = "gild"; k = E(t, gild.outputs[0]); shade = t.nodes.new("ShaderNodeValue"); shade.label = "shade"; g = g * E(t, shade.outputs[0])
    return surface(t, g * mix(t, k, (1.5, 1.22, .84), (1.3, .8, .5)), .46, barb * .5 + shaft, .35, .004, spec=.42, through=.3, emit=g * (1., .78, .4) * .34 + g * (1.9, .86, .34) * (k * .46))
def feathered():
    """The old bird leaves, and the new one takes its place in the old clock."""
    P, F_, C, A = bird(); was = old["eagle"]; new = mesh("Golden eagle", P, F_, material("Plumage", plume_), True, None, {"tone": C, "vane": A}); was.hide_render = was.hide_viewport = True; old["ep"], old["eagle"] = P, new; bpy.data.objects.remove(was); print("eagle:", len(F_), "faces"); return new
if "old" in globals(): feathered()
