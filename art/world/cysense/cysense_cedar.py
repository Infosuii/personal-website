# The wood that came down. Stations run from the root collar towards the crown.
COLLAR = pt(1.08, 1.98, 2.05)
AX = xy(.3); FACE = xy(.3 - math.pi / 2)
def axis(s):
    s = np.asarray(s, float)
    raise_ = .115 * np.sin(s * .79) + .075 * np.cos(s * .32) + .09 * np.maximum(0, s - 5) ** 1.27
    return COLLAR - s[..., None] * AX + (.15 * np.sin(.46 * s))[..., None] * FACE + raise_[..., None] * UP

# Wet, lifted strips of red cedar, green shoulders and the gold of the exposed bast.
def torn_bark(t, branch=False):
    p, up = where_(t); T = now(t)["time"]
    if branch: s, a, _ = attr(t, "loc", out="Vector").split()
    else: s, a = (attr(t, k, out="Fac") for k in ("station", "girthing"))
    def grain(l, w, n=4): return noise(t, vec(t, s * l, a * w, 2.1), 1., n, .61)
    slab = grain(.32, 2.6)
    a = a + (slab - .5) * .09
    g, fine, hair = grain(1.22, 9.), grain(2.7, 43., 3), grain(10., 148., 2)
    dark = smooth(t, .0, .17, (g - .47).abs() + (fine - .5) * .11)
    ridge = .69 if branch else attr(t, "ridge", out="Fac")
    tone = mix(t, smooth(t, .27, .72, slab * .56 + g * .44), C_("#362523"), C_("#855636"))
    tone = tone * (.58 + .76 * fine) * (.55 + .75 * ridge) * (.62 + dark * .46) * (1. if branch else .42)
    moss = smooth(t, .22, .48, up * .59 + noise(t, p, 1.24, 6, .68) - .58 + .09 * ridge)
    tone = mix(t, moss, tone, mix(t, fine, C_("#1c291c"), C_("#708244")))
    tone = lichen(t,p*1.94,tone,.34)
    bark_height = .014 * dark + .019 * g + fine * .004 + hair * .0011
    wound = smooth(t, .26, .63, attr(t, "wound", out="Fac") + (fine - .5) * .74)
    tone = mix(t, wound, tone, mix(t, .57 * slab + .43 * fine, C_("#a65123"), C_("#ffcc87")))
    # Water crosses the horizontal grain. The small beads run faster in the channels.
    x, y, z = p.split()
    run = noise(t, vec(t, x * 19., y * 6., z * .41), 1., 2)
    drop = smooth(t, .64, .79, run) * smooth(t, .38, .61, noise(t, vec(t, x * 4., y * 5., z * 3. + T * 5.), 1., 2))
    return pbr(t, tone, (.32 + moss * .24 + (slab - .5) * .26) * (1. - drop * .79),
               bark_height * (1. - .75 * wound) + drop * .004, coat=.08 + .5 * drop)

wet_roots = material("Old bark under water", lambda t: torn_bark(t,True))
def rooted(k, name):
    o = k.done(name)
    for slot in o.material_slots:
        if slot.material == SKINS["bark"]: slot.material = wet_roots

def between(G, i, j):
    """Reads a grid of points between its rows and columns."""
    i = np.clip(i, 0, G.shape[0] - 1.001); j = np.clip(j, 0, G.shape[1] - 1.001); a, b = i.astype(int), j.astype(int); p, q = i - a, j - b
    if G.ndim == 3: p, q = p[..., None], q[..., None]
    return (G[a, b] * (1 - q) + G[a, b + 1] * q) * (1 - p) + (G[a + 1, b] * (1 - q) + G[a + 1, b + 1] * q) * p

def strips(k, place, n, long, wide, lift, tint, seed, rows=17, cols=5, turn=.05):
    """Long ragged strips of bark. place(along, across) gives points and normals for metres measured from each strip's middle."""
    r = np.random.default_rng(seed); L = r.uniform(*long, n) ** 1.; W = r.uniform(*wide, n); v = np.linspace(-.5, .5, rows)[None, :, None]; c = np.linspace(-1, 1, cols)[None, None, :]
    skew = r.normal(0, turn, n)[:, None, None]; wob = r.uniform(0, 6.3, (3, n, 1, 1)); along = v * L[:, None, None]
    ends = 1 - .82 * np.clip((abs(v) * 2 - .62) / .38, 0, 1) ** 1.6; ragged = 1 + .22 * np.sin(v * 31 + wob[0] + c * 2) + .16 * np.sin(v * 67 + wob[1] - c * 3)
    side = c * W[:, None, None] * .5 * ends * ragged + skew * along + .16 * W[:, None, None] * np.sin(v * 9 + wob[2])
    along = along + c * r.normal(0, .035, n)[:, None, None] * (abs(v) * 2) ** 2 + r.normal(0, .02, (n, rows, cols)) * (abs(v) > .4)
    P, N = place(along, side, r); base = r.uniform(*lift, n)[:, None, None]; curl = (r.random((2, n)) ** 5 * .2)[:, :, None, None]
    up = base + (1 - c * c) * W[:, None, None] * .16 - .012 + curl[0] * np.clip(v * 2, 0, 1) ** 3 + curl[1] * np.clip(-v * 2, 0, 1) ** 3 + .006 * np.sin(v * 40 + wob[1]) * c
    V = (P + N * up[..., None]).reshape(n, -1, 3); T = tint(N, r, n)
    loc = np.stack([np.broadcast_to(along, (n, rows, cols)) + r.uniform(0, 60, n)[:, None, None], side + r.uniform(0, 60, n)[:, None, None], 0 * side], -1).reshape(n, -1, 3)
    k._add(V, grid(rows, cols), T, 0., True, loc, (9., 9., 9.), "bark", r.random(n))

def peel(X, N, u, a, scar):
    """Everything the viewer can see of the trunk is covered in strips; the fresh wound is left bare."""
    r = np.random.default_rng(166); m = X.shape[1]; row = np.interp; da = math.tau / (m - 1); n = 1500 if QUICK else 5200
    S0 = r.uniform(-.45, 9.4, n * 2); A0 = r.uniform(-.75, 2.75, n * 2); i0 = np.interp(S0, u, np.arange(len(u))); j0 = (A0 + 1.45) / da; keep = between(scar, i0, j0) < .22 + .3 * r.random(n * 2) ** 3; S0, A0 = S0[keep][:n], A0[keep][:n]; n = len(S0)
    R = np.interp(S0, (-1, 0, 4., 11.), (2.4, 2.2, 1.95, 1.8))
    def place(along, side, r):
        s = S0[:, None, None] + along; aa = A0[:, None, None] + side / R[:, None, None]; i = np.interp(s, u, np.arange(len(u))); j = (aa + 1.45) / da; return between(X, i, j), between(N, i, j)
    def tint(N_, r, n):
        up = np.clip(N_[:, 8, 2, 2], 0, 1); c = np.array([C_(x) for x in ("#6b4634", "#583a2c", "#7d5440", "#4a3128", "#8b6650", "#6f5a4c")])[r.integers(0, 6, n)] * r.uniform(.62, 1.25, (n, 1)); g = np.array(C_("#4f5a2c")); w = (np.clip(up * 1.25 - .42, 0, .8) * r.random(n))[:, None]; return c * (1 - w) + g * w
    k = Works(166); strips(k, place, n, (.35, 2.3), (.045, .14), (.0, .035), tint, 167); k.r = r; rooted(k, "Strips of bark")

def shaft():
    # Flutes follow a slow twist. Narrow ridges are lifted off the skin as separate curls below.
    m = 166 if QUICK else 307
    u = np.r_[np.linspace(-.55, 11, 141 if QUICK else 265), np.linspace(11.2, 56., 90)]
    s, a = np.meshgrid(u, np.linspace(-1.45, math.tau - 1.45, m), indexing="ij")
    twist = a + .037 * s + .08 * np.sin(a * 3 + s * .67) + .03 * np.sin(.9 * s)
    def fluting(w, l, seed): return fbm3(np.cos(twist) * w, np.sin(twist) * w, s * l, 3, seed)
    big = fluting(3, .19, 49); med = fluting(15, .46, 21); small = fluting(32, 1.2, 41)
    seam = ss(.0, .23, abs(med + small * .3))
    r = np.interp(s, (-1, 0, 4., 11., 47., 56.), (2.29, 2.17, 1.95, 1.8, .49, .09))
    buttress = .38 + .24 * np.sin(twist * 7.) + .39 * big
    r *= 1 + .116 * big + .043 * med + .019 * small + .038 * (seam - .5) + ss(6, -.4, s) * buttress * .65
    tear = (s - 4.24) / 2.26
    scar = ss(1.1, .47, tear * tear + ((a - .27 + tear * .19 + big * .07) * 4.2) ** 2 + med * .9)
    scar *= ss(-.09, .12, med + .11 + small * .37) * (1. - ss(.12, .28, small) * .5)
    r -= .065 * scar
    N = np.cos(a)[..., None] * FACE + np.sin(a)[..., None] * UP
    X = axis(s) + N * r[..., None]
    skin("The hundred year flutes", X, material("Running sap and water", torn_bark),
         {"station":s, "girthing":twist*2.15, "ridge":seam, "wound":scar}, flip=True)
    peel(X, N, u, a, scar)
    k = Works(65); r = k.r
    for i in range(60 if QUICK else 140):
        row = r.integers(2, np.searchsorted(u, 8.)); j = r.integers(.1 * m, .55 * m)
        n = r.integers(7, 31); idx = (slice(row, row + n), j)
        x, v = X[idx], N[idx]
        q = np.linspace(0, 1., n)
        out = (np.sin(q * 2.56) * r.uniform(.012, .065) - .02 + q ** 4 * r.uniform(.0,.18))
        across = np.cross(AX, v) * (r.uniform(.009, .041) * (1.1 - q ** 3))[:,None]
        x = x + v * out[:,None]
        color = "#c98850" if np.max(scar[idx]) > .49 else r.choice(["#654133", "#472d23", "#8c6040"])
        k.sheet(np.stack((x - across - v*.018, x + v*.008, x + across), 1), color, kind="bark")
    k.done("Lifting bark and twisting threads")
    return X, N, u

# A break goes through soft and hard wood in turn. Splinters share the grain of the limb.
def fracture(k, p, d, r, fine=False):
    d = d / np.linalg.norm(d); e, f = frame(d, r * 4).T[:2]
    rn = k.r; n = 84 if fine else 14
    th = np.linspace(0., math.tau, n + 1)
    age = (.88 + rn.uniform(-.1, .09, n + 1)); age[-1] = age[0]
    v = np.outer(np.cos(th), e) + np.outer(np.sin(th), f)
    reach = rn.uniform(-.05,.21, n+1) + .31*np.sin(th+.71) + .09*np.cos(th*7)
    reach[-1] = reach[0]
    outer = p + v * r
    edge = p + v * (r * age)[:, None] + np.outer(reach * r, d)
    k.sheet(np.array([outer - d*r*.67, outer, edge]), "#7a4a2c", kind="bark")
    q = np.linspace(1, .0, 55 if fine else 4)[:,None]
    u, w = q * np.cos(th), q * np.sin(th)
    split = fbm2(u*2.7, w*6, 3, 44) * .29 + ss(.58, .28, w+.39*u)*.24
    X = p + (edge - p)[None] * q[...,None] + d * ((1.-q**4)*split*r)[...,None]
    rings = np.sin(116 * (np.hypot(u-.16, w+.05) + .12*split + .003*np.sin(u*26)))
    color = np.asarray(C_("#c98646")) * (.79 + .24*q + .16*rings - .36*split)[...,None]
    k.sheet(X, color.reshape(-1,3), soft=False, kind="wood")
    # Split staves and paper-thin strands, with the longest left at the far edge.
    j = np.arange(n); A = edge[j]; B = edge[j+1]
    L = (.04 + rn.random(n)**2 * (3.1 if fine else 1.27) * ss(-.92,.19,v[j,2]))[:,None] * r
    tip = (A+B)*.5 + L * (d + .08 * v[j] + rn.normal(0,.1,(n,3)))
    heel = (A+B)*.5 - v[j] * (r*.11)
    V = np.stack([A, B, heel, A*.06 + tip*.94, tip, heel*.08 + tip*.92], 1)
    k._add(V, np.array([(0,1,4,3),(1,2,5,4),(2,0,3,5)]),
           np.array(C_("#d99c56"))*rn.uniform(.35,1.2,(n,1)), kind="wood")

def stump(k, points, radii, seed, fine=False):
    p = np.array([pt(*x) for x in points])
    n = 31 if fine else 15; P = bend_(p,n)
    R = np.interp(np.linspace(0,1,n), np.linspace(0,1,len(radii)), radii)
    k.tube(P, R, "#5b3727", 36 if fine else 13, .18, 3, .23, seed)
    fracture(k, P[-1], P[-1] - P[-3], R[-1], fine)

# The wall of stone and torn soil caught up in the roots. No flat circular cut.
def earth_plate():
    m, n = (120, 36) if QUICK else (232, 84)
    a, q = np.meshgrid(np.linspace(0,math.tau,m), np.linspace(.0,1.,n))
    x, z = q * np.cos(a), q * np.sin(a)
    v = fbm2(x*3., z*3., 4, 18)
    rag = .93 + v * .31 + np.sin(a*9) * .072
    center = COLLAR + UP*.24 + AX*.4
    u = (FACE * (x * rag * 3.18)[...,None] + UP * (z * rag * 3.51)[...,None])
    mat = rock("Underside of a forest", "#130f0d", "#533222", "#916447", "#4c5a25", .54,
               "#283c17", wet=.83, scale=5, band=.27)
    for side in (-1,1):
        X = center + u + AX * (side * (1.08 - q*.48 + .54*v + .19*np.cos(7*a)) + z*.16)[...,None]
        if side == -1: face = X
        else: skin("Broken lip", np.stack([face[-1], X[-1]]), mat)
        skin("Earth let go", X, mat, {"cav": .65 + v*.66}, flip=side<0)
    # Sharply faceted little scree caught up in the mat of hair roots.
    r = np.random.default_rng(87)
    c = collection("Clods")
    for i in range(5):
        V, F = ball_(6, 9)
        V *= 1. + fbm3(*(V.T*2.4), 3, 40+i)[:,None] * .51
        mesh("Rain soil", V, F, mat, i % 2 == 1, where=c)
    A = np.concatenate([X.reshape(-1,3), face[-17:].reshape(-1,3)])
    Q = A[r.integers(0, len(A), 620 if QUICK else 1800)]
    stand("Loam in the roots", Q, c, size=.04+.39*r.random(len(Q))**3, tilt=r.normal(0,1.4,Q.shape))

# Shape the main silhouette by hand. The tips hook back, the heavy ones break.
ROOTS = [
    (.78, [(-2.8,1.1,3.25),(-1,.82,3.91),(-.02,.54,4.65),(.44,.02,5.21),(.57,-.16,6.),(.29,.02,6.46),(.03,.8,6.8)]),
    (.71, [(-.9,2,3.61),(.02,2.35,4.34),(.27,2.82,5.25),(-.09,3.4,5.96),(-.88,3.2,6.10),(-1.47,3.38,6.42)]),
    (.82, [(-1.2,1.7,3.6),(.45,1.4,4.02),(1.18,1.35,5.01),(1.58,1.75,5.95),(1.41,2.11,6.85),(1.84,2.18,7.35),(1.87,2.45,7.78)]),
    (.64, [(.4,2.67,3.5),(1.43,2.69,4.32),(2.27,2.97,5.66),(2.3,3.17,6.35),(2,3.55,6.73)]),
    (.72, [(-.91,.05,3.28),(.52,-.08,3.85),(1.35,-.56,4.17),(1.67,-.88,4.8),(2.54,-.81,5.34),(2.89,-.42,5.93),(3.34,-.32,6.17)]),
    (.56, [(.93,.55,4.05),(1.84,.61,4.6),(2.58,.35,4.74),(3.4,.45,4.33),(3.87,.79,4.65),(4.19,1.14,5.09)]),
    (.68, [(-1.54,-.38,2.48),(-.44,-.65,2.94),(.62,-1,3.14),(1.4,-1.27,3.69),(2.2,-1.51,3.71),(2.86,-1.31,3.27),(3.22,-.74,3.39)]),
    (.66, [(-1.28,-.45,1.76),(-.12,-.73,2.15),(.5,-1.22,2.46),(1.35,-1.57,2.37),(1.8,-1.57,2.65),(2.06,-1.4,3.08)]),
    (.72, [(-1.9,-.41,1.45),(-.95,-.64,1.06),(-.23,-.92,.97),(.86,-1.35,1.43),(1.48,-1.43,1.32),(1.96,-1.22,.97)]),
    (.48, [(-1.2,-.34,.85),(-.86,-.74,.48),(-.03,-1.25,.33),(.74,-1.88,.42),(1.33,-2.01,.21),(1.85,-1.66,.04)]),
    (.54, [(1.38,1.22,1.5),(2.16,.16,1.28),(2.32,-.48,1.59),(2.36,-.76,2.06),(2.75,-.82,2.31)]),
    (.6, [(1.17,2.3,2.8),(2.42,2.16,3.02),(3.22,1.58,3.31),(3.48,1.76,3.92),(4.01,2.33,4.08)]),
    (.69, [(-.76,3.66,2.13),(.6,4.32,2.5),(1.7,4.78,3.05),(2.83,5.09,3.95),(3.11,5.17,4.61)]),
    (.46, [(-.46,3.71,2.83),(.8,4.11,3.08),(1.9,4.25,4.06),(1.79,4.82,4.94),(2.11,5.39,5.61)]),
]
def upturned():
    k = Works(70); r = k.r; tangled = []; drip = []
    def branch(P, radii, order, seed):
        n = len(P); end = n-1
        cracked = (order == 0 and seed in (3, 8, 12)) or (order == 1 and seed % 11 == 0)
        if cracked: radii[-3:] = np.maximum(radii[-3:], radii[0] * r.uniform(.135,.31))
        c = r.choice(["#694333","#54372a","#72442d","#553422","#432924"])
        k.tube(P, radii, c, (42,13,6)[order], .32 if not order else .0, 4., 0., seed)
        if cracked: fracture(k, P[-1], P[-1] - P[-2], radii[-1])
        if order < 2:
            # Tension roots follow the leaders closely before peeling off.
            for j in range((9 if not order else 3) - int(QUICK)):
                a = r.integers(end//4, end-2)
                d = P[a+1] - P[a-1]; d /= np.linalg.norm(d)
                e = frame(d, j*2.4+seed)[:,0]
                f = d * .53 + e * r.uniform(.55,.95)
                rad = radii[a] * r.uniform(.18, .4)
                h = min((2.1,1.06)[order], (.53 + 2.82 * radii[a])) * r.uniform(.58, 1.19)
                pts = [P[a-1], P[a]+e*radii[a]*.85]; g = f
                for l in range(4):
                    g = .81*g + .22*f + r.normal(0,.31,3) - UP * (.05 + order * .11)
                    p = pts[-1] + g / np.linalg.norm(g) * h / 4
                    p[2] = min(p[2], RZ+7.27 + p[1]*.11)
                    if p[2] < RZ+4.2: p[1] = max(p[1], p[0]-3.29)
                    pts.append(p)
                m = (11,7)[order]
                branch(bend_(pts,m),rad * np.linspace(1.,.058,m)**.88,order+1, seed+j+19)
        if order:
            # Water-drawn root hairs hang from, rather than radiate out of, the mass.
            a = r.integers(1,n-1)
            if P[a,2] > RZ+.3:
                tangled.append((P[a], min(.85,max(.14, radii[a]*6.))))
                if r.random() < .31: drip.append(P[a]-UP*radii[a]*.81)
    for i, (radius, path) in enumerate(ROOTS):
        n = len(path)*7
        Q = np.array([pt(*p) for p in path])
        Q[0] = .55 * Q[0] + .45 * axis(np.maximum(1.-Q[0,0],0))
        Q[:,2] -= ss(4.9,7.75,Q[:,2]-RZ)*.35
        P = bend_(Q, n)
        x = np.linspace(0,1,n); R = radius * (.96 - .94*x**1.33) * (.96+.12*np.sin(x*19+i))
        # Raised ropes of secondary wood braid the shoulders of each buttress.
        for j in range(5):
            ang = j*2.4 + x * 2.2 + .33*np.sin(i+x*6.3)
            v = np.gradient(P, axis=0); v /= np.linalg.norm(v,axis=1)[:,None]
            e = np.cross(v, (0.,1.,0.)); e /= np.linalg.norm(e,axis=1)[:,None]+1.e-6
            e = np.cos(ang)[:,None]*e + np.sin(ang)[:,None]*np.cross(e,v)
            k.tube(P + e * R[:,None]*.92, R * (.16+.04*np.sin(x*15+j)), "#594132", 9)
        branch(P, R, 0, i)
    rooted(k, "Wrenched from the hillside")
    # Forked filament bundles share their bend and have different silhouettes.
    col = collection("Root hair")
    for i in range(6):
        k = Works(240+i)
        for j in range(6):
            p = np.cumsum(r.normal(0,.045,(11,3)),0)
            p[:,2] -= np.linspace(0, r.uniform(.36,1.21),11)
            p -= p[0]
            k.tube(p, np.linspace(.018,.001,11), "#503626", 4)
            k.path(p[6:] + np.outer(np.linspace(0,1,5), r.normal(0,.15,3)), .009, "#39261f", 3, r1=.001, kind="bark")
        k.done("Feeder roots", col)
    P, L = zip(*tangled)
    plant("Pendant beards", P, col, np.column_stack([r.normal(0,.32,(len(P),2)),r.uniform(0,6,len(P))]), L, -.12, .044)
    return np.asarray(drip)

def limbs():
    k = Works(296)
    # The front limb has sheared away, right in the headlamp's pool.
    stump(k, [(-2.91,.08,1.93),(-2.8,-.78,2.41),(-2.54,-1.13,2.58),(-2.48,-1.44,2.67)],
          [.97,.66,.48,.46], 1, True)
    stump(k, [(-3.98,.38,3.16),(-4.31,.17,4.22),(-4.44,-.09,4.64),(-4.31,-.21,5.21)],
          [.59,.4,.29,.205], 8, True)
    stump(k, [(-4.45,-.13,4.53),(-4.87,-.41,4.77),(-5.37,-.63,4.78)], [.24,.17,.092], 12)
    stump(k, [(-1.58,1.58,3.34),(-1.72,1.55,4.18),(-1.51,1.76,4.38)], [.46,.23,.14], 29)
    stump(k, [(-3.64,-.64,1.78),(-3.5,-1.32,1.21),(-3.78,-2.12,.79),(-3.66,-2.62,.67)], [.39,.3,.18,.1], 4)
    stump(k, [(-1.45,-.24,1.62),(-1.64,-.87,1.23),(-1.55,-1.18,.6),(-1.35,-1.43,.06)], [.37,.235,.183,.113], 9)
    rooted(k, "Shattered limbs")
    # The crown drapes over the uphill bank, below the standing trees.
    s = np.linspace(7.,47.,62); r = np.random.default_rng(25)
    star = axis(s); a = r.uniform(0, math.tau,len(s))
    stand("Buried crown", star, boughs, math.pi + np.cos(a) * 1.04, r.uniform(5.,11.,len(s)),
          tilt=np.column_stack([a, -.14-.55*np.sin(a), 0*a]), tip=C_("#425e30"), root=C_("#13241a"))

shaft_skin, shaft_normals, shaft_u = shaft()
earth_plate()
drip_roots = upturned()
limbs()
said("Root plate and collar", sum(len(o.data.polygons) for o in S.collection.objects if o.type=="MESH"), "faces so far")
