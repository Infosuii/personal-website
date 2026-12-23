# The lookout: a deck hung off the nose of the gorge where the master builder keeps an eye on the great tower.
# A roofed notice board carries the builds, a drafting table carries the drawing sheet, and the day's work lies where it was left.
from mathutils import Matrix
TAR, HONEY, SOOT = "#4a3626", "#a87a4a", "#2a1f18"

def lookout(z=40.2, x0=-.3, x1=23., y0=11.5, y1=20.9):
    """Boards on joists on bearers on struts, each let into the rock where a ray finds it."""
    k = Works(81); r = k.r; g = Ground(nose_); xs = np.arange(x0 + .16, x1, .305); joints = np.array((14.2, 15.5, 17.2, 18.6)); A, B = [], []
    for i, x in enumerate(xs):
        s = joints[(i * 5 + i // 3) % 4]; a, b = y0 - r.uniform(0, .07), y1 + r.uniform(0, .1); dz = r.normal(0, .005, 2); A += [(x, a, z + dz[0]), (x, s + .008, z + dz[1])]; B += [(x, s - .008, z + dz[0]), (x, b, z + dz[1])]
    k.beam(A, B, .288, .07, [WORN, "#8f7355", "#6f5840", "#83684c"][1], kind="planks")
    J = np.array((11.75, 13.4, 15.5, 17.2, 18.9, 20.6)); k.beam([(x0 - .28, y, z - .16) for y in J], [(x1, y, z - .16) for y in J], .17, .24, TAR, kind="wood")
    q = np.array([(x + d, y, z + .037) for x in xs for y in J for d in (-.08, .08)]); k.pole(q - UP * .01, q + UP * .003, .011, "#4b423a", m=6, kind="metal")
    X = np.array((.35, 4.1, 7.9, 11.7, 15.4)); k.beam([(x, y0 - .55, z - .44) for x in X], [(x, y1 + .6, z - .44) for x in X], .26, .3, TAR, kind="wood"); ends = np.array([(x, y, z - .44) for x in X for y in (y0 - .56, y1 + .61)]); k.box(ends, (.29, .03, .33), "#b9a27a", kind="metal"); k.box(ends + (0, .12, 0), (.285, .05, .325), "#3b3029", kind="metal")
    k.beam([(x0 - .05, y0 - .06, z - .03)], [(x1, y0 - .06, z - .03)], .06, .26, HONEY, kind="wood"); k.beam([(x0 - .05, y0, z - .03)], [(x0 - .05, y1, z - .03)], .06, .26, HONEY, kind="wood")
    # raking struts: two or three to a bearer, tied to each other, feet in sockets cut in the rock
    feet = []
    for j, y in enumerate((12.1, 16.2, 20.3)):
        row = []
        for x, dz in ((.45, 12.5), (4.2, 9.6), (8., 6.6), (11.8, 4.)):
            a = np.array((x, y, z - .62)); d = np.array((15.5 - x * .1, (2. - y) * .1, -dz)); h = g.hit(a, d / np.linalg.norm(d), 60.); b = np.array(h) + d / np.linalg.norm(d) * .4 if h is not None else a + d * 1.2; k.pole(a, b, .19, "#5b4431", .16, 10, kind="bark"); row.append((a, b)); feet.append(b)
            c = a + (b - a) * .035; k.wrap(c, c + (b - a) / np.linalg.norm(b - a) * .5, .21, .03, ROPE, 7) if hasattr(k, "wrap") else [ring(k, c + (b - a) / np.linalg.norm(b - a) * .05 * n, .2, .026, ROPE, 9) for n in range(7)]
        for (a, b), (c, d) in zip(row[:-1], row[1:]): k.pole([a + (b - a) * .32, a + (b - a) * .62], [c + (d - c) * .08, c + (d - c) * .3], .085, "#6a5038", m=8, kind="bark")
        feet_ = row
    for i in range(4): a, b, c = (np.array((x, y, z - .62)) for x, y in (((.45, 4.2, 8., 11.8)[i], q) for q in (12.1, 16.2, 20.3))); dn = np.array((3.4, 0, -2.6)); k.pole([a + dn, b + dn * .2, b + dn, c + dn * .2], [b + dn * .2, a + dn, c + dn * .2, b + dn], .075, "#6a5038", m=8, kind="bark")
    k.box(np.array(feet), (.9, .9, .5), "#5c6570", kind="stone")
    # the rail: turned posts with bronze caps, two ropes, and a low toe board
    P = [(x0 + .12, y, z) for y in (y0 + .1, 14.6, 17.6, y1 - .25)] + [(x, y1 - .25, z) for x in (2.9, 5.9, 8.9, 11.9, 14.9, 17.8)]; P = np.array(P); k.pole(P - UP * .5, P + UP * .98, .062, "#7a4a2c", .056, 12, kind="wood"); prof = [(0, .17), (.012, .16), (.03, .135), (.052, .1), (.058, .075), (.05, .05), (.034, .035), (.036, .02), (.062, .012), (.066, -.04), (.062, -.045)]
    [k.turned(prof, p + UP * 1., "#b98d45", 18, kind="metal") for p in P]; low = P[:, 0] < 1.6
    for a, b in zip(P[:-1], P[1:]):
        for h in (.46, .86): k.path(sag(a + UP * h, b + UP * h, .1, 14), .019, ROPE, 6)
    [ring(k, p + UP * h, .075, .016, ROPE, 10) for p in P for h in (.43, .46, .49, .83, .86, .89)]; k.beam(P[:-1] + UP * .1, P[1:] + UP * .1, .04, .13, "#6b4a30", kind="wood")
    k.done("Lookout"); return P

def noticeboard(name, file, at, yaw, w, lift=.75):
    """A picture in a roofed frame, the kind a province posts its orders on. at is the middle of the picture; two lamps under the eaves light it."""
    c, s = math.cos(yaw), math.sin(yaw); R = np.array(((c, -s, 0), (s, c, 0), (0, 0, 1.))); at = np.array(at, float); picture(name, file, at, yaw, w, 0., .0, .2, None); q = np.array(corners[name]); h = np.linalg.norm(q[3] - q[0]); k = Works(83); a, b = w / 2 + .16, h / 2 + .14
    red = "#8e2a1c"
    k.beam([(-a, .05, 0 + v) for v in (b, -b)], [(a, .05, v) for v in (b, -b)], .11, .17, red, kind="lacquer"); k.beam([(u, .05, -b) for u in (-a, a)], [(u, .05, b) for u in (-a, a)], .11, .17, red, kind="lacquer")
    k.beam([(-a + .11, .0, v) for v in (b - .11, -b + .11)], [(a - .11, .0, v) for v in (b - .11, -b + .11)], .05, .035, "#c79a4c", kind="metal"); k.beam([(u, .0, -b + .11) for u in (-a + .11, a - .11)], [(u, .0, b - .11) for u in (-a + .11, a - .11)], .035, .05, "#c79a4c", kind="metal")
    k.box((0, .1, 0), (w + .2, .05, h + .16), TAR, kind="planks"); k.box([(u, -.012, v) for u in (-a, a) for v in (-b, b)], (.24, .02, .24), "#c79a4c", kind="metal"); n = np.array([(u + i, -.026, v + j) for u in (-a, a) for v in (-b, b) for i in (-.07, .07) for j in (-.07, .07)]); k.blob(n, (.035, .02, .035), "#e2bd6b", kind="metal")
    foot = -h / 2 - lift; top = b + .5; k.pole([(u, .12, foot) for u in (-a - .1, a + .1)], [(u, .12, top) for u in (-a - .1, a + .1)], .085, "#6d3b24", .078, 14, kind="wood"); k.pole([(u, 1.25, foot) for u in (-a - .1, a + .1)], [(u, .16, b * .55) for u in (-a - .1, a + .1)], .06, "#6d3b24", .055, 10, kind="wood"); k.beam([(u, -.55, foot + .07) for u in (-a - .1, a + .1)], [(u, 1.45, foot + .07) for u in (-a - .1, a + .1)], .17, .15, TAR, kind="wood"); k.beam((-a - .1, .12, foot + .28), (a + .1, .12, foot + .28), .08, .13, "#6d3b24", kind="wood")
    # its little roof: rafters, boards, shingles in courses, a ridge with a tied bundle
    L, ry, rz = a + .52, .62, .4; k.beam((-L, .12, top), (L, .12, top), .13, .16, "#6d3b24", kind="wood"); u = np.linspace(-L + .08, L - .08, 15); [k.beam(np.column_stack([u, 0 * u + .12, 0 * u + top + rz * .62]), np.column_stack([u, 0 * u + .12 + e * ry, 0 * u + top + .02]), .045, .06, HONEY, kind="wood") for e in (-1, 1)]
    for e in (-1, 1):
        for i in range(9): v = i / 9; m = 46; x = np.linspace(-L - .1, L + .1, m) + k.r.uniform(-.02, .02, m); y0_, z0_ = .12 + e * (ry * 1.1 * (1 - v)), top + .05 + rz * .66 * v; y1_, z1_ = .12 + e * (ry * 1.1 * (1 - v) - .13), z0_ + .075; k.beam(np.column_stack([x, 0 * x + y0_ + k.r.normal(0, .006, m), 0 * x + z0_]), np.column_stack([x, 0 * x + y1_, 0 * x + z1_]), .118, .016, ["#6f6558", "#5a5146"][i % 2], kind="planks")
    k.path([(-L - .16, .12, top + rz * .74), (L + .16, .12, top + rz * .74)], .06, "#3f372f", 10, kind="bark"); [ring(k, (x, .12, top + rz * .74), .066, .012, ROPE, 9) for x in np.linspace(-L, L, 7)]
    k.done(name + " frame", at=tuple(at), yaw=yaw); lamp = [tuple(R @ np.array((u, -.42, top - .02)) + at) for u in (-a - .28, a + .28)]; lanterns(name + " lamps", lamp, .55, 26., 1, seed=5)
    spot(name + " light", R @ np.array((0, -2.4, h / 2 + 1.35)) + at, at, 120., "#ffd2a0", 1.1, 78); return R, at

def draftingtable(name, file, at, yaw, w, lean):
    """The picture as the sheet on a tilted drawing board. at is the middle of the sheet."""
    at = np.array(at, float); picture(name, file, at, yaw, w, lean, 0., .22, None); q = np.array(corners[name]); X = (q[1] - q[0]) / np.linalg.norm(q[1] - q[0]); Y = (q[0] - q[3]); h = np.linalg.norm(Y); Y /= h; N = np.cross(X, Y); N *= -1 if N[2] < 0 else 1; M = np.column_stack([X, Y, N]); on = lambda u, v, n=0.: at + M @ np.array((u, v, n)); k = Works(84); a, b = w / 2 + .2, h / 2 + .17; ang = math.atan2(Y[2], math.hypot(Y[0], Y[1]))
    top = Works(88); V = np.linspace(-b, b, 6); v = (V[:-1] + V[1:]) / 2; top.box(np.column_stack([0 * v, v, 0 * v - .036]), (2 * a, (V[1] - V[0]) * .985, .045), "#9a6f45", kind="planks"); top.box([(u, 0, -.09) for u in (-a * .8, 0, a * .8)], (.08, 2 * b, .065), "#6d4a2e", kind="wood")
    top.box((0, -b - .025, .015), (2 * a + .04, .05, .11), "#6d3b24", kind="lacquer"); top.box([(0, b + .02, -.03), (-a - .02, 0, -.03), (a + .02, 0, -.03)], [(2 * a + .08, .045, .075), (.045, 2 * b, .075), (.045, 2 * b, .075)], "#6d3b24", kind="lacquer"); top.box([(u, v_, .003) for u in (-a, a) for v_ in (-b, b)], (.13, .13, .012), "#c79a4c", kind="metal")
    top.box([(-w / 2 - .02, h / 2 - .05, .003), (w / 2 + .02, h / 2 - .05, .003)], (.09, .05, .01), "#c79a4c", kind="metal"); top.blob([(-w / 2 - .02, h / 2 - .05, .012), (w / 2 + .02, h / 2 - .05, .012)], (.03, .03, .02), "#e2bd6b", kind="metal")
    floor = DECK + .035; Xh = np.array((X[0], X[1], 0.)); Yh = np.array((-X[1], X[0], 0.)); base = np.array((at[0], at[1], floor)); legs = [(sx * (a - .22), f) for sx in (-1, 1) for f in (-.42, .5)]; p = [base + Xh * u + Yh * f for u, f in legs]; tops = [on(u, -b * .78, -.1) if f < 0 else on(u, b * .72, -.1) for u, f in legs]
    k.beam(p, tops, .07, .07, "#5d3f29", kind="wood"); [k.beam(p[i] + UP * .2, p[j] + UP * .2, .05, .06, "#5d3f29", kind="wood") for i, j in ((0, 1), (2, 3), (1, 3), (0, 2))]; k.box([q_ + UP * .02 for q_ in p], (.16, .16, .05), "#3b2a1e")
    s = Works(9); s.beam((-1.05, 0, .012), (1.05, 0, .012), .055, .014, "#d9b67a", kind="wood"); s.beam((-1.02, 0, .012), (-1.02, .34, .012), .05, .012, "#d9b67a", kind="wood")
    def rest(prop, u, v, turn=0., size=1., seed=0, up=.0): c = on(u, v, up); m = Works(seed); add(m, prop, (0, 0, 0), turn, size, seed); o = m.done(f"{name} {prop}"); o.matrix_world = Matrix([[*M[i], c[i]] for i in range(3)] + [[0, 0, 0, 1]]); return o
    k.done(name + " table"); flat = Matrix([[*M[i], at[i]] for i in range(3)] + [[0, 0, 0, 1]]); top.done(name + " top").matrix_world = flat; s.done(name + " square").matrix_world = flat @ Matrix.Translation((.05, -b + .11, .006)) @ Matrix.Rotation(.02, 4, "Z")
    t = Works(9); [t.pole((x, 0, .012), (x + .2, .012, .012), .007, c, .004, 8, kind="lacquer") for x, c in ((-1.1, "#23211f"), (-.8, "#a02a1c"), (.62, "#23211f"))]; t.turned([(.0, 0), (.05, 0), (.058, .02), (.05, .05), (.044, .05), (.044, .02), (0, .02)], (1.12, 0, -.03), "#2a2f38", 18, kind="glaze"); t.done(name + " brushes").matrix_world = flat @ Matrix.Translation((0, -b + .02, .075)); return on, M

def model(at, yaw=.3, tall=1.75):
    """The tower in small, whittled first so that everybody could see where the joints go. It stands on a turntable with its own lamp."""
    o = first(finished("Small tower", far=True, tile="#6a4a30", glow=5.)); H = max(v.co.z for v in o.data.vertices); s = tall / H; o.scale = (s,) * 3; o.location = np.array(at) + UP * .56; o.rotation_euler = (0, 0, yaw); k = Works(85); a = np.array(at, float)
    k.turned([(0, .56), (.44, .56), (.46, .54), (.46, .5), (.43, .485), (.12, .47), (.1, .3), (.13, .12), (.36, .05), (.38, .03), (.38, 0)], a, "#7a4a2c", 40, kind="lacquer"); t = np.linspace(0, math.tau, 13)[:-1]; k.blob(np.column_stack([a[0] + np.cos(t) * .463, a[1] + np.sin(t) * .463, 0 * t + a[2] + .52]), (.03, .03, .03), "#c79a4c", kind="metal"); k.done("Model stand"); return o

def workplace():
    """Everything that stands, lies, hangs and steams on the lookout."""
    f = DECK + .037; k = Works(86); r = k.r
    things = [("gp_toolchest", (3.35, 13.15), -.5, 1.), ("chiselroll", (3.0, 12.25), .35, 1.05), ("shavings", (4.1, 12.5), 1., 1.2), ("shavings", (2.5, 13.7), 0., .9), ("sawhorses", (5.6, 13.0), .32, 1.), ("inkbox", (4.6, 11.95), -.2, 1.05),
              ("stool", (1.45, 11.95), .3, 1.), ("scrolls", (8.75, 14.7), -.75, 1.), ("gp_beast", (7.45, 13.1), -.5, .76), ("gp_parts", (13.6, 17.0), .5, .7), ("plumbbob", (10.3, 15.6), .6, 1.), ("gp_pots", (6.75, 12.35), .3, 1.), ("brazier", (9.1, 17.9), 0., 1.1), ("teaset", (8.25, 17.55), .4, 1.1), ("cushion", (8.5, 18.45), .3, 1.), ("cushion", (9.9, 18.5), -.4, 1.),
              ("coil", (12.4, 16.2), 0., 1.), ("toolchest", (11.6, 18.9), -.4, 1.), ("handcart", (12.9, 14.1), 2.6, 1.), ("timberstack", (15.6, 17.8), 1.4, .8), ("umbrella", (12.4, 19.7), .5, 1.), ("basket", (10.9, 13.4), 0., 1.)]
    for n, (x, y), a, s in things:
        if s and n in KIT: add(k, n, (x, y, f), a, s, int(r.integers(9)))
    k.done("Workplace")
    # plans in a tall basket beside the drawing board, a banner of the crew, tea steam, moss and ferns along the rock
    w = Works(87); c = np.array((3.15, 14.0, f)); w.turned([(.2, 0), (.24, .02), (.27, .3), (.29, .62), (.27, .62), (.25, .3), (.2, .04), (0, .04)], c, "#a9854f", 26, kind="rope"); [ring(w, c + UP * h, .285 - .03 * (h < .2), .014, "#7a5a34", 22) for h in (.08, .32, .58)]
    for i in range(9): b, d = r.uniform(0, math.tau), r.uniform(.05, .17); p = c + (math.cos(b) * d, math.sin(b) * d, .06); e = p + (math.cos(b) * .12, math.sin(b) * .12, r.uniform(.85, 1.2)); w.pole(p, e, .036, ["#e6d9b8", "#d9c79c", "#f0e6cc"][i % 3], .036, 14, kind="paper"); w.pole(e - (e - p) * .35, e - (e - p) * .32, .039, ["#a02a1c", "#23406a", "#2f5b46"][i % 3], m=14, kind="cloth"); w.pole(e, e + (e - p) * .02, .024, SOOT, m=12)
    o = w.done("Plans in a basket"); bt_smoke(o, "Tea steam", (9.1, 17.9, f + .6), 1.7, .2, .5, .3)

def desk():
    global DECK; rail = lookout(DECK)
    noticeboard("claudhino-builds", "claudhino-builds.webp", (6.0, 15.9, 42.02), math.radians(-9), 4.2)
    on, M = draftingtable("claudhino-board", "claudhino-board.webp", (1.42, 12.75, 41.37), math.radians(5), 3.0, math.radians(-35))
    model((.75, 18.9, DECK + .037), .35, 1.75); workplace()
    # small lamps: one on an arm over the drawing board, andon on the floor, a string along the rail
    for i, (x, y, s) in enumerate(((3.45, 13.75, 1.15), (10.15, 17.1, 1.25), (12.6, 18.3, 1.1))): k = Works(90 + i); add(k, "andon", (x, y, DECK + .037), .4 * i, s, i); k.done(f"Floor lamp {i}"); glowball(f"Floor light {i}", (x, y, DECK + .75), 110., "#ffa850", .14)
    q = np.array([(x, 20.62, DECK + 1.0) for x in (1.4, 4.4, 7.4, 10.4, 13.4)]); lanterns("Rail lamps", q, .42, 12., 1, seed=8)
    spot("Drawing light", on(-.2, 1.9, 2.3), on(0, 0, 0), 120., "#ffd6a4", .7, 64); spot("Model light", (1.6, 17.2, DECK + 2.6), (.75, 18.9, DECK + 1.3), 70., "#ffbe78", .3, 50)
    glowball("Work glow", (5.6, 12.6, DECK + 2.9), 300., "#ff9a4a", .6); glowball("Far glow", (10.6, 17.4, DECK + 2.4), 170., "#ff9440", .5)
desk()
