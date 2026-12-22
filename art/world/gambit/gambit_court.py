# Hand-beaten leaf on a dark red bole. Thin spots show most on the peaks.
BASE = H + .24
HONEY, BRASS, NIGHT = "#ffc65e", "#a26930", "#172434"

def leaf_gold(t):
    p, z = where_(t)
    a, b = noise(t, p, 6.5, 5, .62), noise(t, p, 106, 2)
    c = attr(t, "tint") * (.67 + .38 * a + .24 * b)
    c = mix(t, smooth(t, .62, .76, a + (b - .5) * .18), c, (.21, .059, .016))
    return pbr(t, c, .33 + b * .12, (a + .34 * b) * .003, .63, .14, emit=c * (.165 + attr(t, "glow", out="Fac")))

SKINS["gilt"] = material("Beaten leaf", leaf_gold)
KINDS.append("gilt")

# Staggered rings of individually dressed basalt slabs. The last 25 mm
# of each block is bevelled; a darker continuous course closes the joints.
def course(k, inner, outer, z, depth, count, tint, start):
    r = k.r; da = math.tau / count
    a = np.arange(count + 1) * da + start + r.uniform(-.17, .17, count + 1) * da
    a[-1] = a[0] + math.tau
    angles = np.linspace(0., 1., 5)[None, :]
    g = a[:-1, None] + np.diff(a)[:, None] * angles
    V = []
    high = r.uniform(-.009, .002, count)[:, None]
    prof = ((outer, -depth, .009), (outer, -.024, .009), (outer - .022, 0., .022),
            (inner + .022, 0., .022), (inner, -.021, .009), (inner, -depth, .009))
    for rad, dz, gap in prof:
        f = g + (1 - 2 * angles) * gap / rad
        V.append(np.stack([rad * np.cos(f), rad * np.sin(f), z + dz + high + f * 0], -1))
    v = np.stack(V, 1).reshape(count, -1, 3)
    q = grid(len(prof), 5)[:, ::-1]
    F = np.array([(0, 5, 20, 25), (5, 10, 15, 20)])
    faces = np.vstack([q, F, F[:, ::-1] + 4])
    k._add(v, faces, C_(tint) * r.uniform(.73, 1.27, (count, 1)), loc=v - v.mean(1, keepdims=True), kind="stone")

def paving():
    k = Works(139); k.even = True
    k.turned([(0, -.016), (11.96, -.016), (11.98, -.36), (11.72, -.45), (11.68, -.65),
              (11.86, -.68), (12.52, -5.6), (0, -5.6)], (0, 0, 0), "#2e2e36", 108, kind="stone")
    k.turned([(0, .21), (5.46, .21), (5.8, .05), (5.8, -.08)], (0, 0, 0), INK, 108, kind="stone")
    for j, (a, b, z, n) in enumerate(((.2, 3.36, .24, 20), (3.38, 4.06, .24, 29), (4.07, 5.19, .24, 31),
                                       (5.2, 5.55, .24, 36), (5.56, 5.92, .12, 41), (5.93, 6.45, 0., 43),
                                       (6.46, 7.56, 0., 47), (7.57, 8.73, 0., 49), (8.74, 9.7, 0., 52),
                                       (9.71, 10.93, 0., 56), (10.94, 11.46, 0., 62), (11.47, 12, 0., 57))):
        color = ("#344051", "#2b3040", "#716359", "#243047", "#535053", "#303643", "#635b57", "#3e4350",
                 "#5c5653", "#595256", "#292f3a", "#554f49")[j]
        course(k, a, b, z, .16, n, color, j * .81)
    for r, z, w in ((5.46, .236, .026), (5.37, .236, .013), (6.22, -.004, .018), (11.22, -.003, .032)):
        ring(k, (0, 0, z), r, w, BRASS, 192, "gilt")
    # A radial pattern like an unfolded fan, between the seats.
    a = np.arange(96) * math.tau / 96
    d = np.column_stack([np.cos(a), np.sin(a), a * 0])
    p = d * 5.23 + UP * .244
    l = np.where(np.arange(96) % 4 == 0, .27, .095)[:, None]
    k.beam(p, p - d * l, .038, .018, BRASS, kind="gilt")
    k.done("Court of the five winds", at=UP * H)

# A timber parapet with bronze balusters, knotted silk and stone lanterns.
# A gap in the west is the path down to the lower landing.
def perimeter():
    k = Works(572)
    a = np.linspace(.23, 5.32, 31) + 2.47
    P = np.column_stack([11.61 * np.cos(a), 11.61 * np.sin(a), a * 0])
    k.box(P + UP * .163, (.55, .55, .33), "#838080", a, kind="stone")
    k.pole(P + UP * .22, P + UP * 1.24, .138, "#721d16", .104, 12, kind="lacquer")
    k.beam(P[:-1] + UP * .38, P[1:] + UP * .38, .17, .13, "#561e16", kind="lacquer")
    k.beam(P[:-1] + UP * .94, P[1:] + UP * .94, .125, .15, "#982111", kind="lacquer")
    k.beam(P[:-1] + UP * 1.03, P[1:] + UP * 1.03, .171, .051, INK, kind="lacquer")
    tops = collection("Bronze rail heads")
    t = Works()
    t.turned([(.113, -.21), (.123, -.16), (.109, .0), (.146, .048), (.117, .094), (.063, .116),
              (.119, .18), (.1, .24), (.037, .302), (0., .36)], (0, 0, 0), BRASS, 16, kind="gilt")
    t.done("Lotus", tops)
    stand("Lotus mouldings", P + UP * (H + 1.21), tops)
    for z in (.48, .85):
        k.pole(P + UP * z, P + UP * (z + .055), .14, GOLD, m=12, kind="metal")
    for j in range(1, len(P) - 1):
        q = np.linspace(P[j], P[j + 1], 7)
        k.beam(q[1:-1] + UP * .43, q[1:-1] + UP * .91, .053, .062, LAC)
        if j % 4 == 1:
            k.path(sag(P[j] + UP * 1.26, P[j + 1] + UP * 1.26, .49), .034, ROPE, kind="rope")
    # Complete the north run and step down onto the last shelf of rock.
    p = np.array((11.61 * math.cos(2.47), 11.61 * math.sin(2.47), 0.))
    A = np.linspace(a[-1], 2.47 + math.tau, 7)
    Q = np.column_stack([11.61 * np.cos(A), 11.61 * np.sin(A), A * 0])
    k.pole(Q[1:], Q[1:] + UP * 1.24, .136, "#8c221b", m=10)
    for z in (.36, .87, 1.05):
        k.beam(Q[:-1] + UP * z, Q[1:] + UP * z, .16, .14, "#8c221b")
    stand("West fins", Q[1:] + UP * (H + 1.21), tops)
    d = (p + P[0]) / 23.
    steps = stairs(k, [d * 12, d * 15.5 - UP * 2.12, d * 19 - UP * 4.62], 2.34)
    k.box(steps[-1] - UP * .29, (4.7, 4.2, .56), OLD, 2.58, kind="planks")
    for s in (-1, 1):
        q = steps + np.cross(d, UP) * s * 1.17
        k.beam(q[0] - UP * .49, q[-1] - UP * .49, .37, .78, OLD)
        k.pole(q[::3], q[::3] + UP * .88, .076, VERM)
        k.path(q[::3] + UP * .78, .048, ROPE)
        k.beam(q[-1] - UP, q[0] - UP * 7., .5, .51, OLD)
    k.done("Path to the landing", at=UP * H)
    lanterns = collection("Weathered stone lamps")
    t = Works(62); toro(t, (0, 0, 0), .82, 7., "#939082")
    t.done("Moss toro", lanterns)
    pos = np.array([(-9.31, 5., 0), (-7.24, 7.4, 0), (6.41, 8.25, 0), (9.52, 4.25, 0),
                    (9.64, -3.61, 0), (-9.6, -4.2, 0)]) + UP * H
    stand("Steps of light", pos, lanterns)
    for q in pos:
        glowball("At the parapet", q + 1.44 * UP, 54., "#ff9136", .51)

# Byobu: a central stretched silk and two folding leaves. Their narrow
# painted panels carry the same sunrise and ranges seen above the real rims.
def landscape(t):
    u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split()
    q = vec(t, u, v * 6., rnd(t) * 10.)
    m = noise(t, q, 3., 5, .67)
    c = mix(t, v, (.56, .16, .019), C_("#ffe59a")) * (.75 + m * .45)
    r = ((u - .5) ** 2 + ((v - .821) * 6.3) ** 2) ** .5
    c = mix(t, 1 - smooth(t, .222, .239, r), c, C_("#dc3215"))
    for j, tint in enumerate(("#ad5d29", "#414050", "#252842")):
        ridge = noise(t, vec(t, u, 0., rnd(t) + j), 2.1, 6, .59)
        e = smooth(t, .34, .349, .6 - v + ridge * .43 - .185 * j + m * .025)
        c = mix(t, e, c, C_(tint))
    return pbr(t, c, .51, m * .002, .39, emit=c * .34)

FOLD = material("The other side of dawn", landscape)

def byobu(n, name, x, y, z, w):
    centre = np.array((x, y, H + z))
    yaw = math.atan2(EYE[0] - x, y - EYE[1]) * .92
    lean = -(.33, .23, .267)[n]
    picture(name, name + ".webp", centre, yaw, w, lean, .0011, .75, None)
    h = corners[name][0][2] - corners[name][3][2]
    a, b = w / 2, h / 2 / math.cos(lean)
    frame_ = Works(27 + n)
    frame_.box((0, .105, 0), (w + .254, .174, 2 * b + .25), INK, kind="lacquer")
    for s in (-1, 1):
        for gap, wide, front, depth, c, mat in ((.021, .042, -.007, .104, HONEY, "gilt"),
                                               (.06, .04, -.006, .07, "#79271b", "lacquer"),
                                               (.105, .061, -.023, .112, GOLD, "gilt"),
                                               (.163, .082, -.011, .192, LAC, "lacquer")):
            frame_.box((0, front, s * (b + gap)), (w + gap * 2 + wide, depth, wide), c, kind=mat)
            frame_.box((s * (a + gap), front, 0), (wide, depth, b * 2 + gap * 2), c, kind=mat)
        X = np.linspace(-a, a, 27)
        frame_.blob(np.column_stack([X, X * 0 - .089, X * 0 + (b + .117) * s]), .038, GOLD, kind="gilt")
        A = np.column_stack([np.full(8, s * (a + .213)), np.full(8, -.012), np.linspace(-b * .95, b * .95, 8)])
        frame_.pole(A - .103 * UP, A + .103 * UP, .05, HONEY, m=12, kind="gilt")
        for j in (-1, 1):
            frame_.box((s * (a + .148), -.103, j * (b + .117)), (.144, .025, .181), BRASS, kind="metal")
            frame_.blob((s * (a + .142), -.137, j * (b + .117)), .098, HONEY, kind="gilt")
    faces = Works(n)
    faces.put(frame_, (0., 0., 0.), roll=lean)
    wing = (.43, .53, .4)[n]
    for s in (-1, 1):
        A = np.array((s * (a + .221), 0, 0))
        phi = -s * (.84 if s == 1 else .73)
        leaf = Works(n)
        leaf.box((s * wing / 2, .067, 0), (wing, .117, b * 2 + .379), INK, kind="lacquer")
        for j in (-1, 1):
            leaf.box((s * wing / 2, -.013, j * (b + .093)), (wing, .066, .167), GOLD, kind="gilt")
        for u in (.041, wing - .041):
            leaf.box((s * u, -.013, 0), (.063, .066, 2 * b), GOLD, kind="gilt")
        pts = turn([(s * .06, -.003, -b), (s * (wing - .06), -.003, -b),
                    (s * (wing - .06), -.003, b), (s * .06, -.003, b)], phi) + A
        ob = mesh("Painted hinge leaf", pts, [[0, 1, 2, 3]], FOLD, False, [[0, 0], [1, 0], [1, 1], [0, 1]])
        ob.location = centre
        ob.rotation_euler = (lean, 0, yaw)
        wing_frame = Works()
        wing_frame.put(leaf, A, phi)
        faces.put(wing_frame, (0, 0, 0), roll=lean)
    faces.done("Gold and cinnabar", at=centre, yaw=yaw)
    # Trestle feet hold the inclined assembly and an open fret rail.
    k = Works(438 + n)
    bottom, front = z - .5 * h - .202, .5 * h * math.tan(lean)
    for s in (-1, 1):
        p = s * (a - .27)
        k.box((p, front + .04, .103), (.39, 1.32, .207), LAC, kind="lacquer")
        k.box((p, front + .04, .205), (.28, 1.11, .077), HONEY, kind="gilt")
        k.beam((p, front, .21), (p, front, bottom + .14), .18, .18, INK, kind="lacquer")
        k.beam((p, front + .55, .2), (p, front + .14 - 1.25 * math.tan(lean), bottom + 1.45), .124, .138, LAC)
        k.box((p, front, bottom), (.35, .35, .119), GOLD, kind="gilt")
    if bottom > .65:
        k.box([(0, front, .29), (0, front, bottom)], (w - .4, .19, .148), LAC)
        d = np.linspace(-a + .29, a - .29, 13)
        P = np.column_stack([d, d * 0 + front, np.where(np.arange(len(d)) % 2, .29, bottom)])
        k.beam(P[:-1], P[1:], .079, .075, GOLD, kind="gilt")
        P[:, 2] = bottom + .29 - P[:, 2]
        k.beam(P[:-1], P[1:], .06, .053, BRASS, kind="gilt")
    k.done("Standing screen foot", at=(x, y, H), yaw=yaw)

paving()
perimeter()
for i, screen in enumerate(SCREENS):
    byobu(i, *screen)
said("The court")
