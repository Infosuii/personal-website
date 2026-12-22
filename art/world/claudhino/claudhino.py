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
left = Bluff([(-66, -440), (-72, -320), (-84, -210), (-112, -110), (-140, -10), (-138, 70), (-116, 140), (-108, 186), (-126, 236), (-156, 270), (-152, 306), (-118, 336), (-104, 368), (-112, 410), (-150, 446), (-160, 480), (-128, 518), (-98, 556), (-98, 604), (-132, 660), (-140, 700), (-104, 752), (-84, 800), (-96, 860), (-150, 930), (-240, 990)], lambda a: 296 + 44 * fbm2(a / 95, 0 * a, 3, 5) - 70 * ss(1150, 1500, a), ledges(0, 270, 7, 3, (0., 6.)), du=FINE, ds=FINE, seed=1, lean=.05, big=(7., 60.)); left.build("Left wall", stone)
right = Bluff([(66, -440), (60, -310), (60, -200), (64, -110), (72, -50), (94, 10), (136, 70), (182, 130), (200, 200), (204, 290), (212, 350), (226, 384), (222, 410), (204, 436), (204, 476), (230, 520), (290, 552), (400, 566)], lambda a: 292 + 40 * fbm2(a / 95, 0 * a, 3, 9) - 60 * ss(900, 1080, a), ledges(0, 262, 7, 11, (0., 7.)), du=FINE, ds=FINE, seed=2, side=-1, lean=.05, big=(7., 60.)); right.build("Right wall", stone); said("walls", left.P.shape, right.P.shape)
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
FIVE = [(x, 1262 + 6 * (i % 2)) for i, x in enumerate((-116, -76, -36, 4, 44))]; far_ = first(finished("Finished") if "finished" in globals() else pagoda("Finished", 21., 13., 5, 5, 7.4, 6., 4.6, 9, .62, 5., base=2., bay=3.4)); tall = max((o.matrix_basis @ Vector(v)).z for o in (far_, *far_.children_recursive) if o.type == "MESH" for v in o.bound_box)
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
for i, (n, lip, w, out, throw) in enumerate((("Great fall", (208, 432, 236), 15., (-.95, -.3), 8.), ("Ribbon fall", (-124, 508, 232), 5., (.9, -.4), 5.), ("Bay fall", (-140, 34, 128), 5., (.95, -.3), 5.), ("Spur fall", (202, 376, 150), 4., (-.95, -.2), 4.), ("Nose fall", (82, -25, 84), 2.6, (-.8, -.5), 3.), ("Far fall", (-104, 742, 170), 8., (.9, -.4), 6.))): fall(n, lip, 1, w, out, i + 1, throw)
low = [((-126, 296, 14), 150, 44, .34), ((-134, 464, 20), 170, 60, .5), ((-124, 690, 26), 220, 70, .6), ((-30, 880, 20), 420, 60, .6), ((170, 384, 16), 150, 46, .45), ((250, 580, 26), 340, 70, .55), ((30, 1080, 34), 760, 80, .7), ((70, 440, 8), 300, 24, .34), ((30, 640, 14), 420, 36, .45), ((0, 1560, 90), 1500, 170, .7), ((206, 424, 14), 60, 44, .7), ((-118, 500, 14), 50, 40, .6)]
veils("Low mist", low, bare("Veil", veil_("#1f5a6c", "#4d95a2", 1.8)), (0, 0))

# ---------------------------------------------------------------- the tower
tower, storeys = pagoda("Tower"); tower.location = TOWER = (54, 300, 15.5); tower.rotation_euler = (0, 0, math.radians(12))
if "rampway" in globals(): r_ = first(rampway("Ramp", storeys)); r_.location, r_.rotation_euler = tower.location, tower.rotation_euler

# ---------------------------------------------------------------- the plank road round the nose, and the lookout it leads to
k = Works(8); road = [(84, -25, 28.5), (62, -27, 30), (40, -24, 33), (24, -15, 36.4), (15, -2, 39), (13.6, 6, 40.2), (15, 10.4, 40.2)]; Q, n = gallery(k, Ground(nose_), road, 2.3, (53, 2)); hooks = Q[1::2] + n[1::2] * .1 + UP * 2.2; k.beam(Q[1::2], hooks + UP * .1, .1, .1, WOOD)
DECK = 40.2; x = np.arange(8., 23, .3); k.beam(np.column_stack([x, 11.6 + .5 * np.sin(x * 9), 0 * x + DECK]), np.column_stack([x, 20.9 + .16 * np.sin(x * 23), 0 * x + DECK]), .275, .07, WORN, kind="wood")
k.beam([(7.7, y, DECK - .2) for y in (12.2, 15., 17.8, 20.5)], [(23, y, DECK - .2) for y in (12.2, 15., 17.8, 20.5)], .24, .3, WOOD); k.beam([(8.6, y, DECK - .4) for y in (12.4, 15., 17.8, 20.3)], [(22, y, 33.) for y in (10, 14., 17., 20.)], .24, .28, WOOD); k.beam([(14.6, y, DECK - .4) for y in (12.4, 20.3)], [(23, y, 35.6) for y in (11, 20.)], .2, .24, WOOD)
post = np.array([(8.1, y, DECK) for y in (12.2, 15., 17.8, 20.6)] + [(x, 20.6, DECK) for x in (11., 14., 17.)]); k.pole(post - UP * .5, post + UP * 1.02, .075, WOOD, .065, 8); [k.path(sag(a + UP * h, b + UP * h, .09, 9), .021, ROPE, 6) for a, b in zip(post[:-1], post[1:]) for h in (.52, .92)]; [ring(k, p + UP * h, .085, .018, ROPE, 10) for p in post for h in (.5, .53, .9, .93)]
k.done("Plank road"); lanterns("Road lamps", hooks, 1.2, 170., 2, seed=3)
windpine("Bent pine", [(22.4, 21.4, 39.2), (21.2, 21.0, 42.6), (18.6, 20.3, 45.9), (15.2, 19.5, 47.9), (11.8, 18.8, 48.7), (8.9, 18.4, 48.6), (6.9, 18.1, 48.0)], .4, [(.44, 1.2, .8, 2.3, 1.9), (.5, -.9, 1.6, 1.9, 1.7), (.55, .6, -1.5, 2.2, 1.6), (.6, -1.1, -.6, 1.5, 1.5), (.66, .2, 1.4, 1.5, 1.4), (.71, -.5, -1.2, 1.05, 1.25), (.77, .1, .9, 1.15, 1.2), (.82, -.7, -.7, .6, 1.05), (.87, -.1, .8, .8, 1.), (.92, -.6, -.5, .3, .85), (.96, -.2, .5, .45, .8), (1., -.65, .05, -.05, .8), (.63, 1.3, -1.7, .7, 1.2), (.74, .6, -1.5, -.25, .9)], 4, .5 if QUICK else 1.)
for i, (at, L, mark, c) in enumerate((((11.2, 18.7, 48.6), 1.7, "匠", "#ff8a38"), ((8.2, 18.3, 48.4), 2.7, "風", "#ff9c4a"))): k = Works(i); k.path([(0, 0, 0), (0, 0, -L)], .012, ROPE, 5); w = Works(i); paperlamp(mark, c, R=.27, h=.66, glow=3.)(w, w.r); k.put(w, (0, 0, -L), .5 * i - .3); o = swinging(k.done(f"Bough lantern {i}"), at, .045, 1.25, i * 1.9); q = glowball(f"Bough light {i}", (0, 0, -L - .5), 420., "#ff9c4c", .28); q.parent = o
k = Works(3); t = np.array((10.2, 17.2, DECK + .04)); big = "drawingtable" in KIT; [add(k, *q) for q in (("drawingtable" if big else "table", t, math.radians(24), 1. if big else 1.5), ("andon", t + (1.5, .9, 0), .3), ("cushion", t + (-.1, -1.1, 0), .2), ("coil", t + (3., 2.2, 0)), ("basket", t + (2.6, -.8, 0)))]; k.done("Master's table"); glowball("Table lamp", t + (1.5, .9, .75), 70., "#ffb060", .15)

# ---------------------------------------------------------------- the flight
flight([(1, (-16, -236, 9.), (0, -100, 15), 24, 0), (20, (-9, -196, 7.6), (6, -80, 15), 24, 0), (38, (2, -156, 7.6), (26, -70, 15), 24, -2), (56, (22, -124, 12), (52, -72, 17), 24, -5), (80, (33, -84, 20), (54, -26, 25), 24, -3), (102, (19, -42, 29), (18, 60, 44), 24, 5), (122, (3, -13, 38), (4, 160, 58), 24.6, 3), (150, (0, 0, 43), (2, 200, 56.5), 25, 0),
        (240, (.5, 1.2, 43.4), (2.6, 200, 57), 25, 0), (330, (0, 2., 43), (2, 200, 56.5), 25, 0), (352, (-5, 66, 45), (18, 260, 62), 24, 2), (374, (-15, 196, 57), (40, 300, 72), 24, 5), (396, (-14, 284, 80), (56, 316, 92), 24, 6), (418, (14, 348, 106), (62, 296, 112), 24, 6), (440, (62, 362, 136), (56, 296, 134), 24, 5), (460, (104, 330, 166), (50, 292, 150), 24, 3), (480, (112, 296, 204), (40, 262, 176), 24, 0)], marks=[("arrive", 1), ("rest", 150), ("leave", 330)])
finish(REGION)
