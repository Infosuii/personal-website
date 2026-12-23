# ================================================================ snow that has fallen on things
def points_of(o, cell, r):
    """Points strewn evenly over the upper sides of a mesh, as seen from above, in the world."""
    d = o.data; d.calc_loop_triangles(); V, T = np.empty(len(d.vertices) * 3, "f4"), np.empty(len(d.loop_triangles) * 3, "i4"); d.vertices.foreach_get("co", V); d.loop_triangles.foreach_get("vertices", T); M = np.array(o.matrix_basis); V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; a, b, c = (V[T.reshape(-1, 3)[:, i]] for i in range(3)); n = np.cross(b - a, c - a); up = np.abs(n[:, 2]) / 2; ok = up > .12 * np.linalg.norm(n, axis=1); a, b, c, up = a[ok], b[ok], c[ok], up[ok]; m = np.maximum((up / cell ** 2 * 5).astype(int), 3); i = np.repeat(np.arange(len(a)), m); u, v = r.random(len(i)), r.random(len(i)); k = u + v > 1; u[k], v[k] = 1 - u[k], 1 - v[k]; return np.concatenate([a, b, c, a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * v[:, None]])
def snowfall(name, obs, thick=.2, cell=.05, where=None, seed=0, wind=.25, least=None, rough_=.3):
    """Lays snow on finished things: a pillow on every ledge that is wide enough, rounded at its rim and pushed a little downwind."""
    r = np.random.default_rng(seed); Q = np.concatenate([points_of(o, cell, r) for o in (obs if isinstance(obs, (list, tuple)) else [obs])]); Q = Q if least is None else Q[Q[:, 2] > least]; lo = Q[:, :2].min(0) - 3 * cell; n, m = ((Q[:, :2].max(0) + 3 * cell - lo) / cell).astype(int)[::-1] + 1; i, j = ((Q[:, :2] - lo) / cell).astype(int).T; H = np.full((n, m), -1e3); np.maximum.at(H, (j, i), Q[:, 2])
    def least_(A): B = A.copy(); B[1:] = np.minimum(B[1:], A[:-1]); B[:-1] = np.minimum(B[:-1], A[1:]); C = B.copy(); C[:, 1:] = np.minimum(C[:, 1:], B[:, :-1]); C[:, :-1] = np.minimum(C[:, :-1], B[:, 1:]); return C
    R = max(int(thick * 1.15 / cell), 2); d, A = np.zeros((n, m)), H
    for k in range(R): A = least_(A); d += A > H - thick * (.35 + .45 * (k + 1) / R) - .02
    s = np.clip(d / R, 0, 1); x, y = np.meshgrid(lo[0] + (np.arange(m) + .5) * cell, lo[1] + (np.arange(n) + .5) * cell); lump = np.asarray(fbm2(x / (thick * 4), y / (thick * 4), 4, seed)); t = thick * np.sqrt(np.clip(1 - (1 - s) ** 2, 0, 1)) * (1 + rough_ * 2 * lump); on = H > -999; w = on * 1.; soft = blur(np.where(on, H, 0), 1) / np.maximum(blur(w, 1), 1e-6); Z = np.where(np.abs(soft - H) < thick * .5, soft, H) + t - .012; gy, gx = np.gradient(blur(s, 1), cell); k = thick * .32 * (1 - s) * np.minimum(R * cell, .4)
    P = np.stack([x - gx * k + WIND[0] * t * wind, y - gy * k + WIND[1] * t * wind, Z], -1); q = grid(n, m)[:, ::-1]; z = np.where(on, Z, -1e3).ravel()[q]; q = q[(z.min(1) > -999) & (np.ptp(z, 1) < thick * .9 + cell * 1.2) & (s.ravel()[q].max(1) > 0)]; use, q = np.unique(q, return_inverse=True); return mesh(name, P.reshape(-1, 3)[use], q.reshape(-1, 4), snow, True, None, {"cav": np.full(len(use), .5)}, where)
def pillow(name, P, wide, thick, seed=0, where=None, m=15):
    """A bar of snow along a line, for beams, rails and ropes: flat below, heaped above, slumping over both edges."""
    P = np.asarray(P, float); n = len(P); d = np.gradient(P, axis=0); e = np.cross(d, UP); e /= np.linalg.norm(e, axis=1)[:, None]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; a = np.linspace(-math.pi * .62, math.pi * .62, m); b = np.asarray(fbm2(l[:, None] / (wide * 1.6), a[None] * .5 + seed, 4, seed)); h = (thick * (1 + .7 * np.asarray(fbm2(l / (wide * 2.5), l * 0 + seed * 3.3, 4, seed + 5))) * np.clip(np.minimum(l, l[-1] - l) / (thick * .7), .06, 1) ** .5)[:, None]; s = np.sin(a)[None] * wide / 2 * (1.06 + .25 * b) + wide * .05; return skin(name, P[:, None] + e[:, None] * s[..., None] + UP * ((np.cos(a)[None] + .32) * h * .78 * (1 + .5 * b))[..., None], snow, {"cav": np.full((n, m), .5)}, True, where)
def icicle_(t): P, up = where_(t); n = noise(t, P, 7., 3, .6); f = node(t, "ShaderNodeLayerWeight", "Facing"); return pbr(t, mix(t, f, C_("#6f9fc4"), C_("#dcecff")), .12, n * .006, spec=.8, coat=.5)
def icicles(name, L, n, long, seed=0, thick=.03, where=None):
    """Icicles in uneven clusters under an edge."""
    r = np.random.default_rng(seed); L = np.asarray(L, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; x = np.sort(r.uniform(0, l[-1], n * 3)); x = x[np.asarray(fbm2(x / 1.1, x * 0 + seed, 3, 7)) > r.uniform(-.5, .4, len(x))][:n]; at = np.column_stack([np.interp(x, l, L[:, i]) for i in range(3)]); n = len(at); h = long * r.uniform(.12, 1., n) ** 1.7 + long * .06; w = thick * (.5 + .9 * h / long); v = np.array([0, .06, .3, .62, .88, 1.]); R = np.array([1.5, 1., .72, .42, .17, .02]); a = np.linspace(0, math.tau, 7)
    P = at[:, None, None] + np.stack([(w[:, None, None] * R[None, :, None] * np.cos(a)[None, None]), (w[:, None, None] * R[None, :, None] * np.sin(a)[None, None]), np.broadcast_to(-(h[:, None, None] * v[None, :, None]), (n, 6, 7))], -1); return mesh(name, P.reshape(-1, 3), (grid(6, 7)[None] + (np.arange(n) * 42)[:, None, None]).reshape(-1, 4), bpy.data.materials.get("Icicle") or material("Icicle", icicle_), True, where=where)

# ================================================================ the gate
VERM, SOOT, GILT = "#cf2f17", "#15110f", "#c9973f"
def straw_bell(k, at, h, r0, r1, r, tint="#c9ad74"):
    """A cone of straw hung from a sacred rope: bound at the neck, combed, cut level below."""
    at = np.asarray(at, float); v = np.linspace(0, 1, 9); R = r0 * (1 - v) ** 2 + r1 * v ** .7 + .01; k.tube(at - UP * (h * v)[:, None], R, tint, 30, .3, 14., 0., int(r.integers(99)), 0., "straw"); n = int(260 * r1 / .3); a, q = r.uniform(0, math.tau, n), np.sqrt(r.random(n)); d = np.column_stack([np.cos(a), np.sin(a), 0 * a]); A = at - UP * h * .82 + d * (q * r1 * .93)[:, None]; k.pole(A, A + d * (q * r1 * .22)[:, None] - UP * (h * r.uniform(.2, .36, n))[:, None] + r.normal(0, .012, (n, 3)), .007, np.array(C_(tint)) * r.uniform(.6, 1.5, (n, 1)), .003, 3, kind="straw")
    for z in (.03, .09): a = np.linspace(0, math.tau, 15); k.path(at - UP * h * z + np.column_stack([np.cos(a), np.sin(a), 0 * a]) * (r0 + .03), .022, "#a8884c", 6, kind="rope")
def fuzz(k, P, r, n, rng_, tint="#c9ad74", long=.16):
    """Loose straws standing off a rope."""
    P = np.asarray(P, float); i = rng_.integers(0, len(P) - 1, n); f = rng_.random(n)[:, None]; c = P[i] * (1 - f) + P[i + 1] * f; d = P[i + 1] - P[i]; d /= np.linalg.norm(d, axis=1)[:, None]; o = np.cross(d, rng_.normal(size=(n, 3))); o /= np.linalg.norm(o, axis=1)[:, None]; A = c + o * np.broadcast_to(r, (len(P),))[i][:, None] * .96; k.pole(A, A + (d * rng_.uniform(-.6, 1., (n, 1)) + o * .55 - UP * .25) * long * rng_.uniform(.3, 1., (n, 1)), .0045, np.array(C_(tint)) * rng_.uniform(.6, 1.4, (n, 1)), .0015, 3, kind="straw")
def gate(name, W, H, at, yaw, papers):
    """A vermilion gate across the x axis: fat leaning pillars on stone, wedged tie beam, double lintel under its own little roof,
    a tapered straw rope with bells and papers. Everything on it carries the winter."""
    k = Works(5); r = k.r; R = W * .042; z0 = -1.6; lean = W * .028; X = lambda e, z: e * (W / 2 + lean * (1 - z / H))
    for e in (-1, 1):
        z = np.linspace(z0, H * .9, 60); a = np.linspace(0, math.tau, 41); P = np.stack([np.stack([X(e, q) + np.cos(a) * R * (1.1 - .2 * q / H), np.sin(a) * R * (1.1 - .2 * q / H), np.full(41, q)], -1) for q in z]); k.sheet(P.transpose(1, 0, 2)[:, ::-1], VERM, 0., True, "lacquer", np.full((41, 60), .5))
        k.turned([(R * 1.75, z0), (R * 1.7, .12), (R * 1.55, .3), (R * 1.3, .42), (R * 1.12, .46), (0, .46)], (X(e, .2), 0, 0), "#7d7b80", 28, kind="stone"); k.turned([(R * 1.17, .4), (R * 1.17, 1.5), (R * 1.13, 1.56), (R * 1.02, 1.58)], (X(e, .9), 0, 0), SOOT, 36, kind="lacquer"); [k.turned([(R * 1.15, q), (R * 1.21, q), (R * 1.21, q + .1), (R * 1.15, q + .1)], (X(e, q), 0, 0), "#8a6a34", 36, kind="metal") for q in (.5, 1.42, H * .62)]
        a = np.arange(18) / 18 * math.tau; k.blob(np.column_stack([X(e, 1.4) + np.cos(a) * R * 1.21, np.sin(a) * R * 1.21, np.full(18, 1.47)]), .045, "#b98a35", kind="metal")
        for s in (-1, 1): k.box((X(e, H * .7) + s * R * 1.25, 0, H * .7 + R * 1.2), (R * .75, R * .5, R * .36), SOOT, kind="lacquer"); k.box((X(e, H * .7) + s * R * 1.25, 0, H * .7 - R * 1.2), (R * .6, R * .42, R * .26), SOOT, kind="lacquer")
    k.beam((-W * .5 - W * .125, 0, H * .7), (W * .625, 0, H * .7), R * .82, R * 2., VERM, kind="lacquer", own=.5); [k.box((e * W * .6265, 0, H * .7), (.03, R * .9, R * 2.1), GILT, kind="metal") for e in (-1, 1)]; k.beam((0, 0, H * .7), (0, 0, H * .92), R * 1.3, R * .8, VERM, kind="lacquer")
    u = np.linspace(-1, 1, 41); lift = H * .062 * np.abs(u) ** 2.4; line = lambda half, z: np.column_stack([u * W * half, 0 * u, H * z + lift])
    for half, z, a, b, c, kind in ((.655, .905, 1.45, 1.25, VERM, "lacquer"), (.7, .962, 1.8, 1.05, VERM, "lacquer"), (.722, 1.0, 2.3, .22, SOOT, "lacquer")): P = line(half, z); sweep_(k, P, [(-a * R / 2, -b * R / 2), (-a * R / 2 * 1.06, b * R / 2), (a * R / 2 * 1.06, b * R / 2), (a * R / 2, -b * R / 2)], c, kind); [k.beam(P[i] - (.02, 0, 0), P[i] + (.02, 0, 0), a * R * 1.04, b * R * 1.02, GILT if kind == "lacquer" and c == VERM else SOOT, kind="metal") for i in (0, -1)]
    T = line(.735, 1.012); sweep_(k, T, [(-R * 1.5, -.02), (0, R * .62), (R * 1.5, -.02), (R * 1.44, -.1), (0, R * .5), (-R * 1.44, -.1)], "#3d2c22", "planks")
    for s in (-1, 1): q = np.linspace(-.99, .99, 150); A = np.column_stack([q * W * .735, np.full(150, s * R * 1.56), H * 1.012 - .05 + H * .062 * np.abs(q) ** 2.4]); B = A.copy(); B[:, 1] = s * R * .1; B[:, 2] += R * .64; k.beam(A, B, .115, .035, np.array(C_("#6a4a38")) * r.uniform(.6, 1.3, (150, 1)), kind="wood")
    k.path(T + UP * (R * .7), .09, "#4a3428", 8, kind="wood");
    # the rope: thick in the middle, thin where it is tied
    a, b = np.array((X(-1, H * .6) + R * .9, -R * .5, H * .62)), np.array((X(1, H * .6) - R * .9, -R * .5, H * .62)); S_ = sag(a, b, H * .055, 60); thick = np.interp(np.linspace(0, 1, 60), (0, .12, .5, .88, 1), (.34, .62, 1., .62, .34)); twine(k, S_, .3, "#dcc48c", 3, 5.2, 12, "straw", False, thick); fuzz(k, S_, .3 * thick, 900 if QUICK else 3200, r)
    for e in (-1, 1):
        g = np.linspace(0, math.tau * 2.2, 40); k.path(np.column_stack([X(e, H * .62) + np.cos(g) * R * 1.12, np.sin(g) * R * 1.12, H * .615 + .06 * g / 6 + 0 * g]), .075, "#b7995c", 8, kind="straw"); c = np.array((X(e, H * .6) - e * R * .2, -R * 1.2, H * .605)); [k.pole(c + r.normal(0, .035, 3), c + (r.normal(0, .09), -.06 + r.normal(0, .05), -r.uniform(.7, 1.2)), .012, "#b99c5e", .006, 4, kind="straw") for _ in range(44)]
    for f in (.2, .5, .8): straw_bell(k, S_[int(f * 59)] - UP * (.26 * thick[int(f * 59)]), 1.15, .09, .3, r)
    for f in (.11, .29, .4, .6, .71, .89): i = int(f * 59); papers.zigzag(turn2(S_[i] - UP * .2 * thick[i] - (0, .12, 0), yaw) + at, turn2(np.array((1., 0, 0)), yaw), turn2(np.array((0, -1., 0)), yaw), .42, 1.35, r, 1 if f < .5 else -1)
    o = k.done(name); o.location = at; o.rotation_euler = (0, 0, yaw); bpy.context.view_layer.update(); place = lambda P: turn2(np.asarray(P, float), yaw) + at; s = pillow(name + " snow", place(line(.735, 1.) + UP * (R * .5)), R * 3.3, .34, 3); s2 = [pillow(f"{name} tie snow {e}", place(np.column_stack([np.linspace(*q, 24), np.zeros(24), np.full(24, H * .7 + R * .98)])), R * .95, .17, 4 + e) for e, q in enumerate(((-W * .62, -W / 2 - R), (-W / 2 + R * 1.1, -R), (R, W / 2 - R * 1.1), (W / 2 + R, W * .62)))]; pillow(name + " rope snow", place(S_ + UP * (.24 * thick)[:, None]), .34, .1, 9)
    for q in (-1, 1): icicles(f"{name} ice {q}", place(line(.72, .955) + (0, q * R * 1.12, 0)), 26 if q > 0 else 34, .95, 5 + q, .035)
    return o, place, X, R
def footings(place, X, R):
    """Drifts blown up against both feet of the gate."""
    for e in (-1, 1): a, q = np.meshgrid(np.linspace(0, math.tau, 49), np.linspace(0, 1, 16)); lee = .5 + .5 * np.cos(a - math.atan2(WIND[1], WIND[0])); c = place((X(e, 0), 0, 0)); d = R * 1.2 + q * (1.2 + 2.6 * lee); h = (.34 + .5 * lee) * (1 - q) ** 1.7 * (1 + .5 * np.asarray(fbm2(np.cos(a) * 2 + e, np.sin(a) * 2 + q, 3, 4))) - .1; skin(f"Gate drift {e}", np.stack([c[0] + np.cos(a) * d, c[1] + np.sin(a) * d, np.maximum(L.at(c[0] + np.cos(a) * d, c[1] + np.sin(a) * d), 0) + h], -1), snow, {"cav": .5 + 0 * a}, True)

# ================================================================ six-sided stone lanterns
def fire_paper(t):
    """Light diffused by fibres, amber at the frame and hot in the middle."""
    heat = attr(t, "wick", out="Fac")
    p = node(t, "ShaderNodeTexCoord", "Object", True)
    fibre = noise(t, p * (1., 1., 2.4), 40., 4, .67)
    T = now(t)["time"]
    flicker = 1. + .06*(T*6.4 + rnd(t)*53.).sin()*(T*9.3).sin()
    colour = mix(t, heat, C_("#ff5814"), C_("#ffcb65"))
    return emit(t, colour, (1.8 + heat*5.8) * flicker * (.72 + .56*fibre))

def snowlantern(name, col, seed):
    """A stone lantern with a bronze lattice and a cornice of wind-packed snow."""
    k = Works(seed)
    stone, edge, metal = "#696778", "#a39fa4", "#4e3023"
    angles = np.linspace(0, math.tau, 7)
    corners_ = np.column_stack([np.cos(angles),np.sin(angles),0*angles])
    def hewn(profile, colour=stone):
        radius, z = np.asarray(profile).T
        rows = corners_[None] * radius[:, None, None] + UP*z[:, None, None]
        k.sheet(rows, colour, soft=False, kind="stone")
    hewn([(.4,-.09),(.425,.055),(.4,.11),(.35,.125),(.35,.16),(.31,.19),(0,.19)])
    hewn([(.235,.18),(.23,.23),(.178,.265),(.157,.29),(.135,.48),(.175,.51),(.175,.55)])
    hewn([(.17,.53),(.23,.545),(.28,.61),(.365,.63),(.375,.66),(.365,.70),(.33,.725),(0,.725)], edge)
    hewn([(.31,.681),(.377,.68),(.377,.691),(.31,.692)], stone)
    hewn([(.31,1.056),(.35,1.075),(.35,1.108),(.43,1.125)])
    for z,radius in ((.23,.215),(.506,.171),(.72,.318),(1.057,.322)):
        ring(k,(0,0,z),radius,.012,"#a7793b",6,"metal")
    paper = bpy.data.materials.get("Lamplight") or material("Lamplight",fire_paper)
    obs = []
    u,v = np.meshgrid(np.linspace(0,1,15),np.linspace(0,1,19))
    for A,B in zip(corners_[:-1],corners_[1:]):
        centre = (A+B)*.5
        k.pole(A*.306+UP*.714,A*.306+UP*1.079,.043,stone,.038,8,kind="stone")
        for z in (.746,1.038):
            k.pole(A*.306+UP*(z-.022),A*.306+UP*(z+.022),.056,edge,.05,8,kind="stone")
        panel = ((1-u[...,None])*A + u[...,None]*B)*.295 + UP*(.716+.353*v)[...,None]
        heat = np.sin(np.pi*u)**.55 * np.sin(np.pi*v**.86)**.7
        obs.append(skin(name+" washi",panel,paper,{"wick":heat},True))
        for f in (.035,.5,.965):
            c = (A*(1-f)+B*f)*.31
            k.beam(c+UP*.72,c+UP*1.07,.015,.019,metal,kind="metal")
        for z in (.772,.982):
            k.beam(A*.311+UP*z,B*.311+UP*z,.022,.015,metal,kind="metal")
        k.blob(centre*.316+UP*.982,.014,"#d2a253",kind="metal")
    # Bent hips sweep upwards towards each point. A bevel closes the soffit.
    n = 193
    t = np.linspace(0,6,n)
    i = np.floor(t).astype(int)%6
    f = (t%1)[:,None]
    outline = corners_[i]*(1-f) + corners_[i+1]*f
    hip = np.abs(2*f[:,0]-1)**3
    def roof(q):
        radius = .604*q
        z = 1.11 + .33*(1-q)**2 + q**4*(.018+.115*hip)
        return outline[None]*radius[...,None] + UP*z[...,None]
    q = np.linspace(.008,1,32)[:,None]
    P = roof(q)
    underside = P - UP*(.077+.09*(1-q))[...,None]
    k.sheet(underside[::-1],stone,kind="stone")
    k.sheet(P,stone,kind="stone")
    k.sheet(np.stack([underside[-1],P[-1]-UP*.02,P[-1]]),edge,kind="stone")
    k.path(underside[-1],.018,"#4b4347",8,kind="stone")
    for j in range(0,n-1,32):
        k.path(P[:,j],.029,edge,8,kind="stone")
    # Cast lotus finial. The petals seat in the exposed ring above the snow.
    k.turned([(.135,1.36),(.142,1.491),(.136,1.512),(.097,1.535),(.083,1.564),
              (.112,1.585),(.118,1.617),(.112,1.651),(.092,1.681),(.055,1.708),
              (.026,1.743),(.012,1.795),(0,1.803)],(0,0,0),"#796148",32,kind="metal")
    for z,radius in ((1.518,.132),(1.558,.09),(1.579,.106)):
        ring(k,(0,0,z),radius,.009,"#daac5c",32,"metal")
    for theta in np.arange(12)*math.tau/12:
        d = np.array([np.cos(theta),np.sin(theta),0.])
        k.blob(d*.1+UP*1.605,(.028,.025,.05),"#91724b",theta,.33,kind="metal")
    obs.append(k.done(name))
    # Roll the edge back into the stone so there is no visible gap below the cap.
    x,y = P[...,0], P[...,1]
    lump = fbm2(x*5+seed,y*5,4,seed)
    depth = (.158+.068*lump+.045*x+.025*y)*(1-.26*q**5)
    cap = P + UP*depth[...,None] + outline[None]*(q**3*(.014+.026*lump))[...,None]
    roll = np.linspace(0,np.pi,15)[1:,None,None]
    lip = cap[-1] + outline[None]*.053*np.sin(roll) - UP*(depth[-1,:,None]+.02)*(.5-.5*np.cos(roll))
    lip -= outline[None]*.052*(roll/np.pi)**4
    cap = np.concatenate([cap,lip])
    obs.append(skin(name+" roof snow",cap,snow,flip=True))
    obs.append(icicles(name+" icicles",underside[-1],26,.212,seed,.013))
    obs.append(pillow(name+" sill snow",corners_*.348+UP*.705,.064,.042,seed))
    d = np.linspace(.23,.94,32)[:,None]
    a = np.linspace(0,math.tau,81)[None,:]
    lee = .83+.17*np.cos(a-.35)
    xx = d*np.cos(a)*lee
    yy = d*np.sin(a)*.83
    zz = (.16+.045*np.cos(a))*(1-ss(.22,.92,d))*(1+.46*fbm2(xx*7+seed,yy*7,3,seed))-.029
    obs.append(skin(name+" drift",np.stack([xx,yy,zz],-1),snow,flip=True))
    return fuse(name,obs,col)

def winter_hut(land):
    """Low timber shelter on the first strip of dry ground beyond the lake."""
    distances = np.arange(80.,226.,.4)
    shore = np.flatnonzero(land.at(-.527*distances,distances)>.22)
    y = distances[shore[0]]+2.5 if len(shore) else 162.
    x = -.527*y
    c = np.array([x,y,max(.28,float(land.at(x,y)))])
    # A low tongue of drifted snow beneath the cabin, cleaved by shoreline rocks.
    def beach(X,Y):
        dx,dy = X-x,Y-y
        distance = np.hypot(dx/13.,(dy+.16*dx)/6.)
        broken = fbm2(X/1.7,Y/.85,4,78)
        return c[2]+.19+.28*broken-(c[2]+.61)*ss(.32,1.1,distance+.13*broken)
    shoal = Land((x-16,x+16,y-10,y+10),.14,beach)
    shoal.build("Snow spit",snow)
    trees = np.array([(-10,3),(-8.3,2),(-6.9,3.1),(-5.6,.5),(4.4,.6),(6.1,2.5),(7.3,1.7)])
    tx,ty = x+trees[:,0],y+trees[:,1]
    roots = np.maximum(land.at(tx,ty),shoal.at(tx,ty))-.12
    grove = treecol("fir",seeds=2,lod="forest")
    stand("Shelter belt",np.column_stack([tx,ty,roots]),grove,
          size=np.array([.24,.44,.29,.18,.16,.28,.215]),seed=53)
    rocks = Works(89)
    for j in range(43):
        t = rocks.r.uniform(-1,1)
        u = x+12*t
        v = y-4.4*np.sqrt(1.-t*t)-1.9*t+rocks.r.normal(0,.51)
        size = rocks.r.uniform(.23,1.46)
        rocks.blob((u,v,max(0.,shoal.at(u,v))-.09),(size,size*.71,size*.61),"#444456",j,.13,kind="stone")
    rocks.done("Foreshore")
    yaw = .19
    k = Works(87)
    k.box((0,0,-.33),(6.42,4.5,1.08),"#3d394a",kind="stone")
    for j in range(12):
        z = .22+j*.19
        for side in (-1,1):
            k.pole((-3.2,side*2,z),(3.2,side*2,z),.126,"#573224",m=9,kind="wood")
            k.pole((side*3,-2.16,z),(side*3,2.16,z),.12,"#372736",m=9,kind="wood")
    for j in range(9):
        w = 2.9-j*.32
        k.beam((-w,0,2.39+.16*j),(w,0,2.39+.16*j),4.08,.19,"#4e3423",kind="wood")
    for side in (-1,1):
        k.beam((0,0,3.95),(side*3.74,0,2.13),5.24,.235,"#251e27",kind="planks")
    roof = k.done("Ridge shelter",at=c,yaw=yaw)
    snowfall("Hut snow",roof,.36,.067,seed=65,least=c[2]+2.16)
    k = Works(71)
    k.box((1.08,-2.152,1.28),(1.24,.04,.94),"#ff9437",glow=4.5,kind="paper")
    for u in (-.67,0,.67):
        k.box((1.08+u,-2.20,1.28),(.074,.092,1.18),OLD,kind="wood")
    for z in (.77,1.27,1.79):
        k.box((1.08,-2.20,z),(1.47,.1,.073),OLD,kind="wood")
    k.box((-1.17,-2.17,1.1),(1.13,.14,2.),"#281b24",kind="planks")
    k.box((-1.74,.43,3.54),(.56,.56,2.65),"#403447",kind="stone")
    k.box((-1.74,.43,4.86),(.69,.69,.14),"#352535",kind="stone")
    k.done("Hearth",at=c,yaw=yaw)
    window = c + turn2(np.array((1.08,-2.47,1.22)),yaw)
    glowball("One warm window",window,31,"#ff8831",.6).visible_glossy = False
    chimney = c + turn2(np.array((-1.74,.43,4.88)),yaw)
    plume = [(chimney+UP*(.42+7*u)+np.array(WIND)*8*u**1.55, .92+4*u, 1.8+3.2*u, .46*(1-u)**.8)
             for u in np.linspace(0,1,9)]
    veils("Chimney smoke",plume,bare("Woodsmoke",veil_("#605c86","#9a94b3",.042,.6)))


def winter_offerings():
    """A little crate of fruit and rice cakes, with a straw-bound sake cask."""
    k = Works(125)
    base = np.array([9.21,17.32,.424])
    for x in (-.47,.47):
        for y in (-.207,.207):
            k.box((x,y,-.145),(.072,.075,.73),OLD,kind="wood")
    for y in (-.21,0,.21):
        k.box((0,y,.22),(1.2,.206,.056),"#844021",kind="planks")
    for y in (-.302,.302):
        k.box((0,y,.261),(1.2,.02,.065),"#bc6c36",kind="wood")
    c = np.array([.345,.025,.25])
    tub(k,c,.218,.23,.48,"#a17b4f",hoops=(.07,.23,.79,.93),hoop=ROPE)
    for theta in np.linspace(0,math.tau,55,endpoint=False):
        d = np.array([np.cos(theta),np.sin(theta),0])
        k.pole(c+d*.218,c+d*.231+UP*.471,.013,"#dabe85",.014,5,kind="straw")
    for h in (.042,.108,.384,.439):
        ring(k,c+UP*h,.229+.025*h,.016,"#926132",32,"rope")
    k.turned([(0,.48),(.231,.48),(.225,.502),(0,.502)],c,"#b79566",24,kind="wood")
    for theta in np.arange(4)*math.pi/4:
        d = np.array([np.cos(theta),np.sin(theta),0.])
        k.path([c-d*.226+UP*.483,c+UP*.522,c+d*.226+UP*.483],.012,ROPE,6,kind="rope")
    basket = np.array([-.346,-.056,.253])
    weave(k,basket,[(.153,0),(.197,.042),(.224,.156)],"#cb8847",13,36)
    for j in range(2):
        for theta in np.arange(7-4*j)*math.tau/(7-4*j):
            fruit = basket + ((.135-.071*j)*np.cos(theta),(.135-.071*j)*np.sin(theta),.153+.09*j)
            k.blob(fruit,(.127,.127,.114),"#ff6c0d",kind="glaze",glow=.14)
            k.pole(fruit+UP*.055,fruit+UP*.069,.007,"#653d23",.004,5,kind="wood")
            k.blob(fruit+(.018,0,.062),(.055,.027,.009),"#506c1d",theta,kind="cloth")
    for y in (-.142,.132):
        c = np.array([-.008,y,.25])
        k.turned([(0,0),(.085,0),(.126,.032),(0,.033)],c,"#a32f12",24,kind="lacquer")
        for r,z in ((.108,.078),(.081,.155)):
            k.blob(c+UP*z,(2*r,2*r,.094),"#fff0d1",kind="glaze")
    k.done("First rice and winter fruit",at=base,yaw=.16)
    glowball("Reflected fire",base+(-.25,-.62,.77),5.8,"#ffae55",.38).visible_glossy=False

def wood_sledge():
    """Two bent ash runners, stacked split wood, tied load and a loose pull rope."""
    k = Works(72)
    for sign in (-1,1):
        y = sign*.355
        runner = np.array([(-1.12,y,.31),(-1.03,y,.165),(-.92,y,.088),(-.71,y,.045),(.88,y,.045)])
        k.path(runner,.052,"#814b2e",8,kind="wood")
        k.path(runner-UP*.037,.019,"#302435",6,kind="metal")
        for x in (-.61,.61):
            k.box((x,y,.171),(.084,.075,.257),"#633421",kind="wood")
            k.pole((x,y,.25),(x,y*1.15,.79),.034,OLD,.03,7,kind="wood")
    for x in (-.61,0,.61):
        k.box((x,0,.259),(.11,.93,.089),OLD,kind="wood")
    for y in np.linspace(-.34,.34,6):
        k.box((0,y,.321),(1.57,.122,.048),"#b78355",kind="planks")
    for row in range(3):
        for j in range(8-row):
            x = (j-3.5+.5*row)*.171
            z = .434+.155*row
            a,b = np.array([x,-k.r.uniform(.36,.5),z]),np.array([x,k.r.uniform(.36,.46),z])
            r = k.r.uniform(.076,.094)
            k.pole(a,b,r,"#503126",r*.92,9,kind="bark")
            for p,d in ((a,-1),(b,1)):
                k.blob(p,(r*1.84,.017,r*1.84),"#da9858",kind="wood")
            k.blob(a+(0,-.009,0),(r*.88,.005,r*.88),"#97623e",kind="wood")
    for y in (-.277,.277):
        twine(k,[(-.66,y,.27),(-.69,y,.54),(-.51,y,.836),(.49,y,.836),(.68,y,.573),(.65,y,.27)],.018)
    twine(k,[(-1.11,-.354,.3),(-1.42,-.12,.06),(-1.58,.04,.019),(-1.37,.21,.072),(-1.11,.354,.3)],.013)
    origin = np.array([10.23,15.57,1.56])
    def bed(x,y):
        dx,dy = x-origin[0],y-origin[1]
        distance = np.hypot((dx+.27*dy)/1.44,(dy-.27*dx)/.79)
        return origin[2]+.047*fbm2(x*4,y*4,3,97)-1.85*ss(.94,1.93,distance)
    Land((7.1,13.3,13.1,18),.047,bed).build("Runner tracks",snow)
    o = k.done("Firewood for the hut",at=origin,yaw=.27)
    snowfall("Dusting on the load",o,.049,.021,seed=22,least=origin[2]+.65)
