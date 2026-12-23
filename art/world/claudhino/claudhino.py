"""Claudhino: a tower built by five crews at once, in a drowned gorge at blue hour. See NOTES.md for the plan."""
REGION = "claudhino"; WIND = (-.88, .47, 0.); import os, sys
FORGE = os.environ["FORGE"]; sys.path.insert(0, FORGE)
__file__ = FORGE + "/forge.py"; exec(compile(open(FORGE + "/forge.py").read(), "forge.py", "exec"))
for part in ("land", "town", "near"): f = f"{SHOP}/claudhino_{part}.py"; exec(compile(open(f).read(), f, "exec"))
first = lambda r: r[0] if isinstance(r, tuple) else r; QUICK = "--quick" in args or "QUICK" in os.environ; FINE, FEW = (1.6, 3) if QUICK else (1., 1)

# ---------------------------------------------------------------- the hour: a moon behind the left wall, the last of the sun behind the mountain
light((-38, 44), "#9fc6ff", 1.7, "#0a1748", "#56b2bd", "#ee8f9c", above="#3f78ae", below="#0b151c", fog="#2f7488", lit="#f0a8a0", dark="#2c4a78", shape=(2.5, 90., .46), mist=(.0009, .02, 0.), cloud=(.36, .5, .5), exposure=.85, stars=1.4, lamps=1., soft=5.)
for s_, x in zip(dial["sun"].inputs, heading(-4, -3)): s_.default_value = float(x)

# ---------------------------------------------------------------- the gorge
stone = crag("Gorge"); oval = lambda x, y, rx, ry, n=64, w=.12, s=0: (lambda t: np.column_stack([x + rx * np.cos(t) * (1 + w * np.sin(t * 3 + s)), y + ry * np.sin(t) * (1 + w * np.sin(t * 2 + s * 2))]))(np.linspace(0, math.tau, n + 1)[:-1])
SMALL, MIDDLE = ((1.4, 7., 12.), (.9, 3.2, 5.), (.4, 1.2, 1.9)), ((2.2, 10., 18.), (1.2, 4.2, 7.), (.5, 1.6, 2.4))
left = Bluff([(-66, -440), (-72, -320), (-84, -210), (-112, -110), (-140, -10), (-138, 70), (-116, 140), (-108, 186), (-126, 236), (-156, 270), (-152, 306), (-118, 336), (-104, 368), (-112, 410), (-150, 446), (-160, 480), (-128, 518), (-98, 556), (-98, 604), (-132, 660), (-140, 700), (-104, 752), (-84, 800), (-96, 860), (-150, 930), (-240, 990)], lambda a: 296 + 44 * fbm2(a / 95, 0 * a, 3, 5) - 70 * ss(1150, 1500, a), ledges(0, 270, 7, 3, (0., 6.)), du=FINE, ds=FINE, seed=1, lean=.05, big=(7., 60.)); left_ = left.build("Left wall", stone)
right = Bluff([(66, -440), (60, -310), (60, -200), (64, -110), (72, -50), (94, 10), (136, 70), (182, 130), (200, 200), (204, 290), (212, 350), (226, 384), (222, 410), (204, 436), (204, 476), (230, 520), (290, 552), (400, 566)], lambda a: 292 + 40 * fbm2(a / 95, 0 * a, 3, 9) - 60 * ss(900, 1080, a), ledges(0, 262, 7, 11, (0., 7.)), du=FINE, ds=FINE, seed=2, side=-1, lean=.05, big=(7., 60.)); right_ = right.build("Right wall", stone); said("walls", left.P.shape, right.P.shape)
quay = Bluff([(82, -168), (66, -152), (57, -134), (53, -110), (53, -85), (57, -64), (61, -46), (72, -31), (92, -24)], lambda a: 60 + 14 * ss(40, 0, a), [(6, 8.5), (16.5, 8.5), (28, 8), (40, 8)], du=.4 * FINE, ds=.4 * FINE, seed=6, side=-1, back=30, big=(.6, 45.), lean=.05, blocks=SMALL, grain=.4); quay_ = quay.build("Quay", stone)
nose = Bluff(oval(53, 2, 39, 25, s=1), 150, [(39.4, 4.5), (62, 3), (100, 4)], du=.42 * FINE, ds=.42 * FINE, seed=3, back=17, rise=.4, closed=True, big=(3.4, 40.), blocks=MIDDLE); nose_ = nose.build("Nose", stone)
isle = Bluff(oval(54, 298, 66, 54, 90, .07, 2), 15.5, [(6, 5.)], du=.6 * FINE, ds=.5 * FINE, seed=4, back=54, rise=0., closed=True, big=(3., 30.), blocks=MIDDLE); isle_ = isle.build("Island", stone)
spur = Bluff([(204, 112), (166, 134), (130, 166), (110, 200), (106, 232), (122, 264), (156, 288), (206, 302)], lambda a: 96 + 20 * ss(60, 0, a), [(11, 7.5), (26, 7.5), (41, 7.5), (56, 7.5), (70, 7.5)], du=.7 * FINE, ds=.6 * FINE, seed=5, side=-1, back=60, big=(.8, 45.), lean=.06, blocks=SMALL); spur_ = spur.build("Spur", stone)
shelf = Bluff([(214, 352), (196, 356), (180, 350), (167, 334), (164, 316), (172, 300), (190, 291), (214, 290)], 96, [(40, 2.), (71, 1.5)], du=.7 * FINE, ds=.7 * FINE, seed=8, back=26, rise=.02, big=(2.4, 30.), lean=.02, blocks=MIDDLE); shelf_ = shelf.build("Store shelf", stone)
flood("River", (-190, 420, -440, 1500), 3., material("River", river_(chop=.4)), [b.foot() for b in (left, right, nose, isle, spur, quay, shelf)]); said("land")

# ---------------------------------------------------------------- the horizon, and the five towers that are finished
mass("Volcano", "volcano", (-250, 5600, -420), 1500, 1960, lastlight("Fire mountain"), 70, 1)
mass("Range", "range1", (-150, 2300, -70), 420, 330, massif("Range", "#17303a", "#2c4454", line=.95), 8); mass("East range", "range0", (760, 1500, -60), 210, 330, massif("East range", "#17303a", "#2c4454", line=.95), -24)
five = ridge_line("Five ridge", (-420, 240, 1150, 1400), 3. * FINE, lambda x: 92 - .00035 * (x + 30) ** 2 + 12 * fbm2(x / 90, 0 * x, 3, 4), crag("Far rock", "#101c22", "#2c4048", "#4e6670", grow=.5), 2)
FIVE = [(x, 1262 + 6 * (i % 2)) for i, x in enumerate((-116, -76, -36, 4, 44))]; far_ = first(finished("Finished", far=True, glow=2.2)); tall = max((o.matrix_basis @ Vector(v)).z for o in (far_, *far_.children_recursive) if o.type == "MESH" for v in o.bound_box)
again(far_, [((x, y, float(five.at(x, y)) - .8), .2 * i, (54, 60, 57, 62, 55)[i] / tall) for i, (x, y) in enumerate(FIVE)]); glows("Finished light", [(x, y - 36, float(five.at(x, y)) + 16) for x, y in FIVE], 60000., "#ffa552", 5.)

# ---------------------------------------------------------------- the town: far bank, near quay, storehouses on a shelf of their own, bridges
town("Spur town", spur, range(5), (30, 196), Ground(spur_), 4); town("Quay town", quay, range(4), (18, 158), Ground(quay_), 9); top_ = Ground(shelf_)
for i, (x, y, a) in enumerate(((178, 322, -68), (187, 303, -52))): z, a = float(top_.down([(x, y, 130)])[0]), math.radians(a); o = kura(("Library", "Ideas")[i], 17., 12., 9.5, seed=i); o.location = (x, y, z - .5); o.rotation_euler = (0, 0, a); glows(f"Store light {i}", np.array((x + math.sin(a) * 9, y - math.cos(a) * 9, z + 3.5)), 4200., "#ffb765", .7)
spans = [("Lower bridge", (-103, -152, 31), (66, -152, 29), 13., 2.6, 3.4), ("High bridge", (167, 318, 97), (93, 306, 92), 9., 3., 4.), ("Link bridge", (104, 240, 27.4), (92, 270, 17.), 2.2, 2.6, 3.), ("Shelf bridge", (143, 262, 96), (168, 308, 97), 4., 2.4, 4.)]
for i, (n, a, b, drop, wide, gap) in enumerate(spans): q = steps_(hanging(n, a, b, drop, wide), gap)[1:-1]; lanterns(n + " lamps", q + [(0, wide * (-.55 if j % 2 else .55), 1.55) for j in range(len(q))], (1., 1.35)[i % 2], 140., 3, seed=i)

# ---------------------------------------------------------------- woods
for i, (b, n) in enumerate(((left, 420), (right, 420), (spur, 60), (nose, 60), (shelf, 40))):
    free = (lambda x, y, z: ~((np.abs(z - 46) < 52) & (x < 178) & (y > 140))) if b is spur else (lambda x, y, z: (z > 6) & ~((np.abs(z - 40) < 4) & (y > 6) & (x < 30))) if b is nose else (lambda x, y, z: (z > 6) & (z < 90)) if b is shelf else (lambda x, y, z: z > 6)
    at, out = b.spots(n // FEW, free, seed=i, flat=.74); rooted(f"Ledge pines {i}", at, out, pines, (.55, 1.5), seed=i); at, out = b.spots(n * 2 // FEW, free, seed=i + 20, flat=.6); rooted(f"Ledge scrub {i}", at, out, bushes, (2., 5.), deep=.35, turn=3., seed=i + 20)
    if i < 2: at, out = b.rim(520 // FEW, 26, i + 40); rooted(f"Rim cedars {i}", at, out, greenfirs, (1.1, 2.3), ["#1d3f38", "#234840", "#1a3a3c"], tilt=.03, turn=3., sink=1., seed=i + 40)
x, y = scatter(1500 // FEW, (-420, 240, 1160, 1390), lambda x, y: (five.at(x, y) > 6) * (np.min([np.hypot(x - a, y - b) for a, b in FIVE], 0) > 14), 3); rooted("Far wood", five.points(x, y), np.column_stack([x * 0 + 1, x * 0]), greenfirs, (.7, 1.3), ["#1d3f38", "#234840"], turn=3., seed=60)

# ---------------------------------------------------------------- falling water and mist
exec(compile(open(f"{SHOP}/claudhino_water.py").read(), "claudhino_water.py", "exec")); face_l, face_r, face_n = Ground(left_), Ground(right_, spur_, shelf_), Ground(nose_, right_)
for i, (n, wall, lip, w, out, drops, throw) in enumerate((("Great fall", face_r, (208, 432, 236), 15., (-.95, -.3), 5, 6.), ("Ribbon fall", face_l, (-124, 508, 232), 6., (.9, -.4), 5, 4.), ("Bay fall", face_l, (-140, 34, 128), 5., (.95, -.3), 4, 3.), ("Spur fall", face_r, (202, 376, 150), 5., (-.95, -.2), 4, 3.), ("Nose fall", face_n, (82, -25, 84), 2.6, (-.8, -.5), 3, 2.), ("Far fall", face_l, (-104, 742, 170), 9., (.9, -.4), 5, 5.))): cascade(n, wall, lip, 1., w, out, i + 1, drops, throw)
gp_wash("Moon on the left wall", (70, 190, 190), (-120, 250, 80), 90., 90., 300000., "#6fb6d8"); gp_wash("Tower glow on the left wall", (30, 300, 60), (-116, 330, 50), 40., 90., 16000., "#ff9a55")
low = [((-126, 296, 14), 150, 44, .34), ((-134, 464, 20), 170, 60, .5), ((-124, 690, 26), 220, 70, .6), ((-30, 880, 20), 420, 60, .6), ((170, 384, 16), 150, 46, .45), ((250, 580, 26), 340, 70, .55), ((30, 1080, 34), 760, 80, .7), ((70, 440, 8), 300, 24, .34), ((30, 640, 14), 420, 36, .45), ((0, 1560, 90), 1500, 170, .7), ((206, 424, 14), 60, 44, .7), ((-118, 500, 14), 50, 40, .6)]
veils("Low mist", low, bare("Veil", veil_("#1f5a6c", "#4d95a2", 1.8)), (0, 0))

# ---------------------------------------------------------------- river traffic: timber and tiles for the tower
for i, (make, at, yaw) in enumerate(((lambda: cargo("Timber barge", "timber", 3), (-20, 238, 3.), 1.0), (lambda: cargo("Tile barge", "tiles", 5, sail=True), (-46, 402, 3.), .5), (lambda: raft("Log raft", 17., 10, 2), (-33, 196, 3.), 1.25), (lambda: sampan("Lamp skiff", 4, True, "market"), (-17, 158, 3.), 2.0), (lambda: cargo("Rice barge", "rice", 8), (-8, 342, 3.), 2.3), (lambda: sampan("Wood skiff", 6, True, "wood"), (-52, 268, 3.), .2))): o = make(); o = o[0] if isinstance(o, tuple) else o; o.location = at; o.rotation_euler = (0, 0, yaw); c_, s_ = math.cos(yaw), math.sin(yaw); gp_lamps(f"Boat lanterns {i}", [(at[0] + c_ * d, at[1] + s_ * d, 6.4) for d in ((-5, 5) if i in (0, 1, 2, 4) else (3,))], "amber", 2.2, 420.)

# ---------------------------------------------------------------- the tower
works, storeys, spots = greatwork("Tower"); works.location = TOWER = (54, 300, 15.5); works.rotation_euler = (0, 0, math.radians(12))

# ---------------------------------------------------------------- the plank road round the nose, and the lookout it leads to
k = Works(8); road = [(84, -25, 28.5), (62, -27, 30), (40, -24, 33), (24, -15, 36.4), (15, -2, 39), (13.6, 6, 40.2), (15, 10.4, 40.2)]; Q, n = gallery(k, Ground(nose_), road, 2.3, (53, 2)); hooks = Q[1::2] + n[1::2] * .1 + UP * 2.2; k.beam(Q[1::2], hooks + UP * .1, .1, .1, WOOD)
DECK = 40.2
k.done("Plank road"); lanterns("Road lamps", hooks, 1.2, 170., 2, seed=3)
bough = matsu("Bent pine", 6.6, 5, 1.95, 10, spread=.72); bough.location = (24.6, 21.4, 42.6); bough.rotation_euler = (0, 0, math.pi)
for i, (at, L, mark, c) in enumerate((((11.2, 18.7, 48.6), 1.7, "匠", "#ff8a38"), ((8.2, 18.3, 48.4), 2.7, "風", "#ff9c4a"))): k = Works(i); k.path([(0, 0, 0), (0, 0, -L)], .012, ROPE, 5); w = Works(i); paperlamp(mark, c, R=.27, h=.66, glow=3.)(w, w.r); k.put(w, (0, 0, -L), .5 * i - .3); o = swinging(k.done(f"Bough lantern {i}"), at, .045, 1.25, i * 1.9); q = glowball(f"Bough light {i}", (0, 0, -L - .5), 420., "#ff9c4c", .28); q.parent = o
exec(compile(open(f"{SHOP}/claudhino_desk.py").read(), "claudhino_desk.py", "exec"))

exec(compile(open(f"{SHOP}/claudhino_cliff.py").read(), "claudhino_cliff.py", "exec"))
# ---------------------------------------------------------------- the flight: low under the bridge, along the cliff stair, round the corner; then past the tower and out over the gorge
v = lambda f, p, az, el, lens=24., roll=0.: (f, p, tuple(np.array(p, float) + heading(az, el) * 90.), lens, roll); REST_ = ((.5, 1.2, 43.4), (2.6, 200, 57), 25, 0)
flight([v(1, (-20, -246, 11.4), 3, -1, 24, 0), v(14, (-17, -216, 8.6), -7, 1, 24, -3.), v(28, (-8, -181, 6.8), 6, 3, 23.6, 2.5), v(41, (5, -150, 6.8), 26, 5, 23.4, 5.), v(54, (19, -124, 10), 36, 6, 23.4, 2.5), v(66, (28, -101, 14.8), 25, 8, 23.4, -3.), v(78, (31, -79, 20.4), 7, 9, 23.4, -5.), v(90, (26.5, -57, 26), -9, 8, 23.6, -5.),
        v(102, (18, -38, 31), -14, 7, 24, -2.), v(113, (9.6, -23, 35.4), -5, 6, 24, 2.5), v(124, (3.6, -10.4, 39.2), 3, 4.8, 24.4, 2.4), v(137, (1., -1.6, 42.6), 2.2, 4.2, 24.9, .8), (150, *REST_), (240, *REST_), (330, *REST_),
        v(344, (-1., 26, 43.6), 4, 3.6, 24.6, 1.), v(358, (-8, 80, 47), 14, 5.5, 24, 3.), v(371, (-18, 146, 55), 27, 9, 23.6, 5.), v(383, (-25, 204, 67), 35, 10, 23.4, 3.), v(395, (-26, 258, 83), 32, 6, 23.4, -1.5), v(406, (-20, 306, 101), 17, 0, 23.4, -5.), v(417, (-14, 352, 119), 1, -5, 23.4, -5.), v(429, (-15, 408, 136), -8, -6, 23.6, -2.),
        v(442, (-22, 474, 150), -5, -2, 24, 1.5), v(456, (-30, 548, 166), -2, 3, 24, 1.), v(468, (-36, 616, 186), -2, 8, 24, 0), v(480, (-40, 684, 210), -2, 12, 24, 0)], every=3, marks=[("arrive", 1), ("rest", 150), ("leave", 330)])
# ---------------------------------------------------------------- a bank of cloud hangs over the gorge, too high to be seen from the lookout; the flight ends in it (joins.py, clouds)
exec(compile(open(f"{FORGE}/crew/passage/vapour.py").read(), "vapour.py", "exec"))
def overhead():
    import glide; n = len(glide.ways("claudhino")["out"]); w = lambda F: 330.2 + (F - 1) * .4
    def look(t, p, q, g):
        c = vec(t, *C_("#b2d4ff")) * (g["sun"] * 1.5) + vec(t, *C_("#2f63a8")) * (g["sky"] * .8) + vec(t, *C_("#2f8c9c")) * (g["low"] * .5) + vec(t, *C_("#ff8436")) * (g["lamp"] * .9) + vec(t, *C_("#173058")) * .55
        c = mix(t, smooth(t, 202., 238., p.split()[2]) * .8, c, C_("#8a70cc")); c = c * mix(t, smooth(t, .28, .74, noise(t, p - q["time"] * .8, 1 / 15., 4, .58)), (.56, .5, .82), (1.3, 1.24, 1.22)); return c + vec(t, *C_("#ff8f86")) * (vp_glow(t, p, "Guide paper plane", 6.) * .36)
    vapour("up", (w(380), w(n) + 1), look, drift=(1.4, .8, -.3), deep=(w(684), w(n) + 1))
ASK.setdefault("after", []).append(overhead)
# the fire opens on the first picture (joins.py, burn)
finish(REGION)
