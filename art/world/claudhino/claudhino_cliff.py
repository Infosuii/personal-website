# The south face of the rock the lookout stands on. The camera flies along it, so it gets a stair of lanterns, a shrine on a ledge, the five crews' banners and maples lit from below.
def hall_(k, at, yaw, name="Shrine"):
    """A small shrine with its doors open: stone or timber base, red posts, a swept roof, four lamps. It faces -y before it is turned."""
    w = Works(int(abs(at[0]) * 7)); w.box((0, 0, -.35), (7.4, 4.6, .9), "#54605f", kind="stone"); w.box((0, -2.6, -.6), (3.2, 1.2, .8), "#4c5857", kind="stone"); w.box((0, .9, .5), (4.4, 2.8, .7), "#5a4632", kind="wood"); [w.box((sx * 1.9, .9 + sy * 1.1, 1.9), (.2, .2, 2.4), "#a5281c", kind="lacquer") for sx in (-1, 1) for sy in (-1, 1)]
    w.box((0, 1.7, 1.9), (3.7, .1, 2.2), "#2a1c16", kind="wood"); w.box((0, 1.55, 1.8), (1.5, .08, 1.7), "#ffcf86", kind="paper", glow=5.); [w.box((sx * .98, 1.5, 1.8), (.42, .06, 1.7), "#6b4a2c", kind="wood") for sx in (-1, 1)]
    for s_ in (-1, 1): w.sheet(np.stack([np.stack([np.array((x, .9 + s_ * y, 3.95 - .95 * (y / 2.3) + .22 * abs(x / 3.) ** 3)) for x in np.linspace(-3., 3., 13)]) for y in np.linspace(0, 2.3, 7)]), "#26343c", 0., True, "tile"); w.beam([(x, .9 + s_ * .1, 3.93) for x in np.linspace(-2.7, 2.7, 13)], [(x, .9 + s_ * 2.36, 3.06 + .2 * abs(x / 3.) ** 3) for x in np.linspace(-2.7, 2.7, 13)], .09, .07, "#31424b", kind="tile")
    w.beam((-3.05, .9, 4.04), (3.05, .9, 4.04), .26, .3, "#1c2529", kind="stone"); w.beam((-1.9, -.2, 2.95), (1.9, -.2, 2.95), .14, .18, "#a5281c", kind="lacquer"); k.put(w, at, yaw); c_, s_ = math.cos(yaw), math.sin(yaw); T = lambda x, y, z: np.asarray(at, float) + (x * c_ - y * s_, x * s_ + y * c_, z)
    lanterns(name + " lamps", [T(x, -1.4, 2.5) for x in (-2.9, 2.9)] + [T(x, .2, 2.8) for x in (-1.2, 1.2)], 1.1, 260., 2, seed=8); glows(name + " light", [T(0, .4, 2.2)], 900., "#ffb060", .5)
def monks_path():
    """High on the wall across the river a plank stair climbs from one hanging shrine to the next, towards the rim. It stays above the calm part of the picture, where the words are."""
    g = Ground(left_); k = Works(91); P = steps_([(-86, 92, 74), (-84, 138, 88), (-76, 186, 107), (-90, 232, 121), (-112, 270, 132), (-114, 304, 141), (-86, 334, 150), (-72, 366, 158)], 9.); Q, n = gallery(k, g, P, 2.6, (-320, 230)); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t_ = np.arange(2., L_[-1] - 1, 5.2); at_ = lambda A: np.column_stack([np.interp(t_, L_, A[:, c_]) for c_ in range(3)]); e_, m_ = at_(Q), at_(n)
    hooks = e_ + m_ * .1 + UP * 2.4; k.beam(e_, hooks + UP * .1, .14, .14, WOOD); lanterns("Path lamps", hooks, 2.1, 620., 5, seed=15)
    for i, f in enumerate((.2, .47, .72, .94)):
        j = int(f * (len(Q) - 1)); m = n[j] / np.linalg.norm(n[j][:2]); yaw = math.atan2(m[1], m[0]) + math.pi / 2; at = Q[j] + np.array((*m[:2], 0.)) * 1.3 + UP * .55; hall_(k, at, yaw, f"Hanging shrine {i}"); side_ = np.array((-m[1], m[0], 0.))
        for x in (-3., 0., 3.): p = at + side_ * x + np.array((*m[:2], 0.)) * 2.1 - UP * .8; k.beam(p, p - np.array((*m[:2], 0.)) * 5.2 - UP * 7.4, .34, .34, "#4a3524", kind="wood"); k.beam(p, p - np.array((*m[:2], 0.)) * 6., .3, .34, "#4a3524", kind="wood")
        gp_wash(f"Shrine wash {i}", at + np.array((*m[:2], 0.)) * 9 - UP * 9, at + UP * 4, 5., 5., 5200., "#ffb872")
    k.done("Monks' path"); said("monks' path", len(hooks), "lamps, from", Q[0].round(0), "to", Q[-1].round(0), "the wall is", float(np.linalg.norm(Q[:, :2] - np.array([np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(P)), P[:, c]) for c in (0, 1)]).T, axis=1).mean().round(1)), "m away")
def cliff_face():
    g = Ground(nose_); r = np.random.default_rng(21); inside = (53, 2); k = Works(77); c = GpCloth(5); lamps_, far_lamps = [], []
    runs = [[(82, -17, 9.4), (67, -22.4, 12.2), (50, -23.6, 15.2), (35, -20.4, 18.2), (22.5, -13.4, 20.6)], [(21.5, -12.6, 21.4), (34, -20, 23.4), (49, -23.6, 26.), (61, -23, 28.6)]]; Q_ = []
    for i, P in enumerate(runs):
        Q, n = gallery(k, g, P, 2.1, inside); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t_ = np.arange(1.2, L_[-1] - .6, 2.5); at_ = lambda A: np.column_stack([np.interp(t_, L_, A[:, c_]) for c_ in range(3)]); e_, m_ = at_(Q), at_(n)
        hooks = e_ + m_ * .1 + UP * 2.2; k.beam(e_, hooks + UP * .1, .1, .1, WOOD); lamps_.append(hooks); Q_.append((Q, n))
        for j in range(3, len(Q) - 3, 11):                                                   # what gets left on a stair people carry things up all day
            p, m = Q[j] - n[j] * 1.5, math.atan2(n[j][1], n[j][0]) + math.pi / 2; add(k, ("crate", "twn_strawcrate", "twn_crateheap")[(i + j) % 3], p, m + r.normal(0, .3), .9, int(r.integers(99)))
    lanterns("Stair lamps", np.concatenate(lamps_), 1.15, 240., 4, seed=5)
    # banners of the five crews, on tall poles at the edge of the upper stair
    Q, n = Q_[1]
    for i, (ch, tint, ink) in enumerate((("匠", "#b3261c", "#f3e6cf"), ("石", "#1f3f7a", "#f0ead8"), ("瓦", "#d08a1e", "#2a1a12"), ("塗", "#7a1530", "#f0d9a8"), ("木", "#1f6a58", "#f3ecd6"))):
        j = int((i + .7) * len(Q) / 5.4); p = Q[j] + n[j] * .25 - UP * 1.2; gp_nobori(k, c, p, 7.4, 1.35, tint, ch, ink, 0., i); far_lamps.append(Q[j] + n[j] * 2.2 + UP * 1.4)
    # the shrine of the rock itself: stone steps, a red gate, a small hall with its doors open
    grid_ = [(x, y) for x in np.arange(36, 52, .8) for y in np.arange(-24, -8, .5)]; z = g.down([(x, y, 57.) for x, y in grid_], 0.); ok = [(x, y, h) for (x, y), h in zip(grid_, z) if 37.6 < h < 42.]
    if ok:
        ok = np.array(ok); x0 = float(np.median(ok[:, 0])); row = ok[np.abs(ok[:, 0] - x0) < 1.]; at = np.array((x0, float(row[:, 1].min()) + 1.9, float(np.median(row[:, 2])))); hall_(k, at, 0.); gate_ = torii("Rock gate", 3.6, 3.7, seed=4); gate_.location = at + (0, -1.7, .1); far_lamps += [at + (-4.6, -1., 1.), at + (4.6, -1., 1.)]
    k.done("Cliff stair"); c.up("Crew banners")
    # maples rooted in the ledges, each with a lamp under it
    spots_, out = nose.spots(26 // (2 if QUICK else 1), lambda x, y, z: (z > 14) & (z < 66) & (y < -6) & (x < 90), seed=12, flat=.6)
    if len(spots_): stand("Cliff maples", spots_ - UP * .3, treecol("mapletree", "forest", 3, 5), yaw=r.uniform(0, 6.28, len(spots_)), size=r.uniform(.42, .8, len(spots_)), seed=6); far_lamps += [p + np.array((*o[:2], 0.)) * 1.6 + UP * .8 for p, o in zip(spots_[:12], out[:12])]
    glows("Cliff light", far_lamps, 420., "#ffac5e", .35)
    # moonlight finds the rock, the town warms its foot
    for o in (gp_wash("Moon on the lookout rock", (-34, -168, 104), (50, -20, 56), 46., 46., 430000., "#6fa9d8"), gp_wash("Town glow on the rock", (47, -72, 10), (50, -22, 22), 26., 10., 9000., "#ff9a55")):
        if hasattr(o, "visible_glossy"): o.visible_glossy = o.visible_camera = False
    said("cliff stair", sum(map(len, lamps_)), "lamps", len(spots_), "maples")
def last_bend():
    """Where the wall turns its face to whoever leaves: moonlight on the rock, and the path again, lower down, going round the corner under its maples."""
    gp_wash("Moon on the last bend", (30, 420, 260), (-112, 540, 120), 80., 80., 620000., "#6fb6d8"); g = Ground(left_); k = Works(93); r = np.random.default_rng(93)
    P = steps_([(-146, 452, 84), (-152, 478, 92), (-134, 510, 101), (-112, 538, 110), (-98, 560, 118), (-96, 586, 125), (-102, 612, 131), (-122, 642, 136)], 9.); Q, n = gallery(k, g, P, 2.6, (-320, 540)); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t_ = np.arange(2., L_[-1] - 1, 4.6); at_ = lambda A: np.column_stack([np.interp(t_, L_, A[:, c_]) for c_ in range(3)]); e_, m_ = at_(Q), at_(n)
    hooks = e_ + m_ * .1 + UP * 2.4; k.beam(e_, hooks + UP * .1, .14, .14, WOOD); lanterns("Bend lamps", hooks, 1.9, 700., 5, seed=16)
    for i, f in enumerate((.36, .7)):
        j = int(f * (len(Q) - 1)); m = n[j] / np.linalg.norm(n[j][:2]); yaw = math.atan2(m[1], m[0]) + math.pi / 2; at = Q[j] + np.array((*m[:2], 0.)) * 1.3 + UP * .55; hall_(k, at, yaw, f"Bend shrine {i}"); side_ = np.array((-m[1], m[0], 0.))
        for x in (-3., 0., 3.): p = at + side_ * x + np.array((*m[:2], 0.)) * 2.1 - UP * .8; k.beam(p, p - np.array((*m[:2], 0.)) * 5.2 - UP * 7.4, .34, .34, "#4a3524", kind="wood"); k.beam(p, p - np.array((*m[:2], 0.)) * 6., .3, .34, "#4a3524", kind="wood")
        gp_wash(f"Bend wash {i}", at + np.array((*m[:2], 0.)) * 10 - UP * 9, at + UP * 5, 5., 5., 9000., "#ffb872")
    k.done("Path round the bend"); zq = lambda y: np.interp(y, P[:, 1], P[:, 2])
    s_, o_ = left.spots(84, lambda x, y, z: (y > 455) & (y < 625) & (z > zq(y) - 40) & (z < zq(y) + 52) & ((z < zq(y) - 13) | (z > zq(y) + 4)), seed=31, flat=.55); stand("Bend maples", s_ - UP * .5, treecol("mapletree", "forest", 3, 5), yaw=r.uniform(0, 6.28, len(s_)), size=r.uniform(.8, 1.7, len(s_)), seed=7); lit_ = s_[r.permutation(len(s_))[:16]]; glows("Bend light", [p + UP * 1.2 + np.array((3.2, -2.4, 0)) for p in lit_], 850., "#ffac5e", .5); said("last bend", len(hooks), "lamps", len(s_), "maples")
cliff_face()
monks_path()
last_bend()
