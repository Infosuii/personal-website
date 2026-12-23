# Runs inside intro.py. DOOMSDAY's camp among the red lilies: dyed banners on dressed poles, manned-looking watchtowers with nobody on them, and what an army leaves lying about.
GLYPH["@ring"] = (lambda a, o: (np.concatenate([o * .283, o * .5, [(0, 0)], o[:-1] * .125]), np.concatenate([[(i, i + 1, i + 1 + 49, i + 49) for i in range(48)], [(98, 99 + i, 99 + i + 1, 99 + (i + 2) % 48) for i in range(0, 48, 2)]])))(None, np.column_stack([np.cos(np.linspace(0, math.tau, 49)), np.sin(np.linspace(0, math.tau, 49))]))      # the mark of the red banners
RINGED, LACQ, STEEL, BONE_, GILT = "@ring", "#6f1712", "#c9ccd2", "#efe4cc", "#c8963a"

# ---------------------------------------------------------------- the banners
def dyed_print(w=.78, h=3.5, px=230):
    """What is dyed into a banner, as a picture: red the word, green the hem and the scales along the foot, blue three bars for the plainer flags."""
    n, m = int(h * px), int(w * px); X, Y = np.meshgrid((np.arange(m) + .5) / px - w / 2, (np.arange(n) + .5) / px); soft = lambda d, e=.004: np.clip(d / e * .5 + .5, 0, 1); word = np.clip(soft(np.asarray(bt_written("終末の日", X, -Y, .37, (0, -1.62), 1.1), float)), 0, 1)
    edge = w / 2 - np.abs(X); hem = np.maximum(soft(.006 - np.abs(edge - .042)), soft(.0032 - np.abs(edge - .062))); hem = np.maximum(hem, soft(.007 - np.abs(Y - .05))); a = .13; row = np.floor((h - .06 - Y) / .105); q = ((h - .06 - Y) / .105) % 1; tri = np.abs((((X + a / 2 * (row % 2)) / a) % 1) - .5) * 2; scales = soft((tri - q) * .05, .006) * (row >= 0) * (row < 4) * (edge > .075)
    line = soft(.0045 - np.abs(Y - (h - .06 - 4 * .105 - .03))) * (edge > .07); bars = np.max([soft(.045 - np.abs(Y - y)) * (edge > .15) for y in (1.72, 1.9, 2.08)], 0); G_ = np.max([hem, scales, line], 0); I = np.stack([word, G_, bars, 1 + 0 * X], -1)[::-1]
    im = bpy.data.images.new("Dyed banner", m, n, float_buffer=False); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(I.astype("f4").ravel()); im.pack(); return im
def silk_(t):
    """Old dyed silk: a word and scales in bone white, gold thread along the hem, soot and rain at the foot, and a frayed end."""
    uv_ = node(t, "ShaderNodeUVMap", 0, True); u, v, _ = uv_.split(); m_ = attr(t, "mark", out="Fac"); base_ = attr(t, "dye", out="Vector"); x, y = u - .5, (v - .72) * (BH_ / BW_); r = (x * x + y * y) ** .5; di = x.abs() + y.abs()
    i = t.nodes.new("ShaderNodeTexImage"); i.image = dyed_print(); i.interpolation = "Cubic"; put(t, i.inputs[0], uv_); word, hem, bars = E(t, i.outputs[0]).split(); P = node(t, "ShaderNodeNewGeometry", "Position", True)
    ring = smooth(t, .165, .172, r) * (1. - smooth(t, .3, .307, r)) + (1. - smooth(t, .07, .077, r)) + smooth(t, .332, .336, r) * (1. - smooth(t, .345, .349, r)); dia = smooth(t, .1, .11, di) * (1. - smooth(t, .235, .245, di)) + smooth(t, .275, .28, di) * (1. - smooth(t, .295, .3, di)); print_ = ((ring + word) * (1. - m_) + (dia + bars) * m_).sat()
    light = base_.split()[0].gt(.45); ink = mix(t, light, (.88, .76, .56), (.03, .027, .035)); age = noise(t, P, 1.6, 7, .65); weave = noise(t, uv_ * (260., 1100., 1.), 1., 1); crease = noise(t, vec(t, u * 1.3, v * 26., P.split()[0]), 1., 4, .6); stain = smooth(t, .42, .75, noise(t, P + vec(t, 3., 1., 7.), 2.3, 6, .6) + (1. - smooth(t, 0., .32, v)) * .32)
    c = base_ * (.72 + .5 * crease); c = mix(t, print_ * (.8 + .2 * weave), c, ink); c = mix(t, hem * .9, c, mix(t, light, (.82, .55, .18), (.35, .06, .04))); c = c * (.62 + .62 * age) * (1. - stain * .5); rag = noise(t, vec(t, u * 34., P.split()[0] * 3., P.split()[1] * 3.), 1., 3, .7)
    s = surface(t, c, mix(t, hem, .82, .4).split()[0], weave * .4 + crease * .6 + hem * .5, .35, .004, spec=.3, through=.34); keep_ = smooth(t, -.004, .004, v - (rag - .32) * .05); q = t.nodes.new("ShaderNodeMixShader"); put(t, q.inputs[0], keep_); t.links.new(t.nodes.new("ShaderNodeBsdfTransparent").outputs[0], q.inputs[1]); t.links.new(s, q.inputs[2]); return q.outputs[0]
BW_, BH_ = O["BW"], O["BH"]
def dressed():
    """Every pole gets its gilt spearhead, horsehair, loops, bands and stays."""
    k = Works(31); r = k.r
    for i, M in enumerate(O["bm"]):
        R, T = M[:3, :3], M[:3, 3]; s = float(np.linalg.norm(R[:, 1])); to = lambda p: np.asarray(p, float) @ R.T + T; H = BH_ * 1.13; tip = to((0, H, 0)); red = O["dyes"][i] == 0
        k.turned([(.0, 0), (.05 * s, .0), (.062 * s, .035 * s), (.036 * s, .075 * s), (.022 * s, .1 * s), (.03 * s, .125 * s), (.022 * s, .15 * s)], tip, GILT, 14, kind="metal"); q = np.linspace(0, 1, 9); w = .062 * s * np.sin(np.clip(q * 1.06 + .1, 0, 1) * math.pi) ** .8; b = tip + UP * .15 * s; a_ = unit_(R[:, 0]); k.sheet(np.stack([b + UP * (q * .4 * s)[:, None] + a_ * (e * w)[:, None] + unit_(R[:, 2]) * (.012 * s * (1 - abs(e)))  for e in (-1, 0, 1)], 1), STEEL, 0., False, "metal"); k.sheet(np.stack([b + UP * (q * .4 * s)[:, None] + a_ * (e * w)[:, None] - unit_(R[:, 2]) * (.012 * s * (1 - abs(e))) for e in (1, 0, -1)], 1), STEEL, 0., False, "metal")
        n = 54; a = r.uniform(0, math.tau, n); o = np.column_stack([np.cos(a), np.sin(a), 0 * a]); L = r.uniform(.24, .42, n)[:, None] * s; wind = np.array(WIND) * .5; A = tip - UP * .02 * s + o * .045 * s; B = A + o * .07 * s - UP * L * .55 + wind * L * .3; k.beam(A, B, .014 * s, .008 * s, np.array(C_("#a3160f" if red else "#e8dcc2")) * r.uniform(.6, 1.2, (n, 1)), kind="straw"); k.beam(B, B - UP * L * .5 + wind * L * .9 + r.normal(0, .02, (n, 3)), .012 * s, .008 * s, np.array(C_("#a3160f" if red else "#e8dcc2")) * r.uniform(.6, 1.2, (n, 1)), kind="straw")
        for h in np.linspace(.12, .97, 9) * BH_ * 1.06: k.pole(to((0, h - .035, 0)), to((0, h + .035, 0)), .047 * s, BONE_ if not red else "#d9b25a", m=12, kind="cloth")
        for x in np.linspace(.1, .96, 6): k.path([to((x * BW_ + .02, BH_ * 1.08 - .03, e * .028)) for e in (-1, 0, 1)] if False else np.array([to((x * BW_, BH_ * 1.08 - .04, .02)), to((x * BW_, BH_ * 1.08 + .035, .02)), to((x * BW_, BH_ * 1.08 + .035, -.02)), to((x * BW_, BH_ * 1.08 - .04, -.02))]), .012 * s, BONE_, 5, kind="cloth")
        for h in (.9, 2.1, 3.2): k.pole(to((0, h, 0)), to((0, h + .1, 0)), .0385 * s, GILT, m=12, kind="metal")
        th_tassel(k, to((BW_ + .08, BH_ * 1.08 - .01, 0)), .34 * s, "#b3180f" if red else "#d8c79f", GILT, 1.5); k.blob(to((BW_ + .09, BH_ * 1.08 + .01, 0)), .06 * s, GILT, kind="metal")
        f = to((0, BH_ * .74, 0)); z0 = float(hz(T[0], T[1]))
        for a in np.arange(3) * math.tau / 3 + r.uniform(0, 1): g = T[:2] + np.array((math.cos(a), math.sin(a))) * 1.7 * s; g = np.array((*g, float(hz(*g)))); k.path(sag(f, g + UP * .12, .06, 9), .011, ROPE, 5, kind="rope"); k.pole(g - UP * .25, g + UP * .26, .024, OLD, m=6)
        q = r.uniform(0, math.tau, 6); twn_stones(k, np.column_stack([T[0] + np.cos(q) * .24, T[1] + np.sin(q) * .24, np.full(6, z0 + .08)]), r.uniform(.2, .36, (6, 3)), "#7d776c", q, e=3., bump=.14)
    O["cloth"].data.materials[0] = material("Dyed silk", silk_); return k.done("Dressed poles")

# ---------------------------------------------------------------- the towers
def tate(k, at, yaw=0., tilt=0., tint=LACQ, mark=RINGED, h=1.3, w=.5):
    """A standing shield: three planks on two rails, a crest burnt into it, a prop behind. Its foot is at `at`, its face to -y."""
    with k.here(at, yaw, tilt):
        k.box([(e * w / 3, 0, h / 2 + .02 * (e == 0)) for e in (-1, 0, 1)], (w / 3 - .008, .045, h), np.array(C_(tint)) * k.r.uniform(.8, 1.2, (3, 1)), kind="planks"); k.beam([(-w * .5, .035, h * q) for q in (.2, .8)], [(w * .5, .035, h * q) for q in (.2, .8)], .03, .06, OLD); twn_text(k, (mark,), (0, -.026, h * .64), w * .62, BONE_)
def towered():
    """Five towers, one for every rung of the ladder: number cloth, shields on the rail, wood for the fire, a bell, a hoist, a lamp on the way up."""
    MT = [M for p in O["by"][(1, O["counts"]["watchtower"])] for M in O["conv"](p["mats"])]; eye_ = eyes[395]
    for i, M in enumerate(MT):
        k = Twn(500 + i); r = k.r; X, U, Z_ = M[:3, 0], M[:3, 1], M[:3, 2]; T = M[:3, 3]; d = (eye_ - T) * (1, 1, 0); d /= np.linalg.norm(d); ways = [(X, 0), (-X, 1), (-Z_, 2), (Z_, 3)]; face = max(ways, key=lambda q: float(np.dot(q[0], d)) - .25 * (q[1] == 3))[0]; yaw = math.atan2(face[0], -face[1])
        with k.here(T, yaw):                                    # -y looks at the eye, z up; the deck is 7.5 m up and 1.75 m out
            c = 1.05; L = 3.9; u, v = np.meshgrid(np.linspace(-.5, .5, 11), np.linspace(0, 1, 30)); k.pole((-c * .62, -1.93, 7.32), (c * .62, -1.93, 7.32), .035, "#1c1512", m=8); k.hang(np.stack([u * c, -1.95 - .05 * np.sin(v * 5 + u * 3) * v, 7.28 - v * L], -1), v ** 1.2 * .5, "#a8150e", [(RINGED, 0, .62, .8, BONE_), ("一二三四五"[i], 0, 1.72, .84, BONE_)]); k.pole((-c * .54, -1.96, 7.3 - L), (c * .54, -1.96, 7.3 - L), .022, "#1c1512", m=6)
            for a in range(4):
                with k.here((0, 0, 0), a * math.pi / 2):
                    for x in ((-1.2, -.62, .62, 1.2) if a == 0 else (-1.15, -.55, .05, .65, 1.2)): r.random() < .86 and tate(k, (x + r.normal(0, .03), -1.84, 7.42), r.normal(0, .05), -.05, LACQ if (i + a) % 2 else "#1d1a20", RINGED if (i + a) % 2 else "@stars", 1.12, .48)
                with k.here((0, 0, 0), a * math.pi / 2 + math.pi / 4): twn_rope_(k, (0, -2.42, 7.1), .15); twn_rope_(k, (0, -2.0, 4.), .13)
            for e in (-1, 1): k.path([(e * 1.68, 1.68, 7.5), (e * 1.7, 1.7, 9.1), (e * 1.72, 1.72, 10.5)], .028, "#1c1512", 7, r1=.016); q, w = np.meshgrid(np.linspace(0, 1, 12), np.linspace(-.5, .5, 5)); k.hang(np.stack([e * 1.72 + e * .02 + q * 1.15 * math.cos(yaw + 2.8), 1.72 - q * 1.15 * math.sin(yaw + 2.8), 10.25 + w * .5 * (1 - q * .82) - .1 * q * q], -1).transpose(1, 0, 2) if False else np.stack([e * 1.72 + q * .95, 1.72 + .06 * np.sin(q * 7), 10.22 - w * .56 * (1 - q * .86) - .12 * q * q], -1), q * .55, "#a8150e" if e < 0 else BONE_)
            k.set("twn_firewood", (.55, 1.05, 7.46), math.pi + .1, .72); k.path([(-1.35, -1.72, 7.2), (-1.35, -1.72, 6.72)], .012, ROPE, 5); k.turned([(.0, .0), (.07, -.01), (.12, -.06), (.15, -.2), (.165, -.34), (.18, -.38)], (-1.35, -1.72, 6.74), "#5d6a4c", 16, kind="patina"); k.path([(1.78, .3, 8.3), (2.35, .3, 8.42)], .04, OLD, 6); k.path([(2.3, .3, 8.4), (2.3, .3, 2.2)], .013, ROPE, 5); k.set("twn_rainbarrels", (2.6, -1.4, .0), .3, .8); k.set("bt_bale", [(-2.5, -1.2, -.05), (-2.45, -.6, -.05), (-2.48, -.9, .33)], [1.5, 1.62, 1.55]); twn_hung(k, "crest", (1.2, -1.75, 6.95), 55., 1.35, .1)
        k.done(f"Tower {i + 1}")
def twn_rope_(k, at, R): k.path([(at[0] + R * math.cos(a), at[1] + R * math.sin(a), at[2] + .018 * a) for a in np.linspace(0, math.tau * 4, 40)], .016, ROPE, 5, kind="rope")

# ---------------------------------------------------------------- the camp
def seen_(px, far, side=0.):
    """The spot far metres from the resting eye under the picture's column px (0 to 1)."""
    i = 395; P0, P8 = O["proj"][i][0], O["shift"][i][0]; d = axes[i][2] + axes[i][0] * ((px * 2 - 1 + P8) / P0); d = d[:2] / np.linalg.norm(d[:2]); p = eyes[i][:2] + d * far; return np.array((*p, float(hz(*p)))), math.atan2(-d[0], d[1])
def clearing(spots_):
    """Trodden ground: whatever grows within r of a spot is taken out."""
    for o in S.collection.objects:
        if o.type == "MESH" and any(m.type == "NODES" for m in o.modifiers) and o.data.attributes.get("scale") is not None and len(o.data.polygons) == 0:
            n = len(o.data.vertices); p = np.empty(n * 3, "f4"); o.data.vertices.foreach_get("co", p); p = p.reshape(-1, 3); out = np.zeros(n, bool)
            for (x, y), r_ in spots_: out |= np.hypot(p[:, 0] - x, p[:, 1] - y) < r_ * (1 + .25 * np.sin(np.arctan2(p[:, 1] - y, p[:, 0] - x) * 5.))
            if out.any(): a = o.data.attributes["scale"]; s = np.empty(len(a.data) * 3, "f4"); a.data.foreach_get("vector", s); s = s.reshape(-1, 3); s[out] = 0; a.data.foreach_set("vector", s.ravel())
def yari(k, at, lean=(0., 0.), L=4.2, tint=LACQ):
    """A long spear standing on its butt: lacquered shaft, bound neck, straight blade, a sheaf of horsehair."""
    a = np.asarray(at, float); d = unit_(np.array((lean[0], lean[1], 1.))); b = a + d * L; k.pole(a, b, .021, tint, r1=.016, m=8); k.pole(b - d * .5, b, .0225, "#141012", m=8); q = np.linspace(0, 1, 7)[:, None]; w = .021 * np.sin(np.clip(q * .9 + .16, 0, 1) * math.pi) ** .6; s = unit_(np.cross(d, (0, 1., .1))); [k.sheet(np.stack([b + d * q * .34 + s * w * e * f + np.cross(d, s) * .006 * f * (1 - abs(e)) for e in (-1, 0, 1)], 1), STEEL, 0., False, "metal") for f in (1, -1)]
    n = 26; r = k.r; t = r.uniform(0, math.tau, n); o = np.column_stack([np.cos(t), np.sin(t), 0 * t]); k.beam(b - d * .06 + o * .02, b - d * .06 + o * .06 - UP * r.uniform(.16, .27, (n, 1)), .012, .007, np.array(C_("#e9dfc8")) * r.uniform(.6, 1.1, (n, 1)), kind="straw")
def shafts(name, n, seed=0):
    """Arrows that fell short, all from the same side, standing in the flowers up to their feathers."""
    k = Works(seed); r = k.r; P = []
    while len(P) < n:
        p, _ = seen_(r.uniform(.36, 1.04), 6.5 + 26 * r.random() ** 1.3); np.hypot(*(p[:2] - np.array((91.9, -247.7)))) > 1.6 and all(np.hypot(*(p[:2] - q[:2])) > .5 for q in P) and P.append(p)
    P = np.array(P); a = r.normal(.5, .16, n); d = unit_(np.column_stack([np.cos(a) * r.uniform(.25, .55, n), np.sin(a) * r.uniform(.25, .55, n), np.ones(n)])); L = r.uniform(.98, 1.16, n)[:, None]; A, B = P - d * .1, P + d * L; k.pole(A, B, .0075, "#b98c4e", m=6, kind="bamboo"); k.pole(B - d * .02, B + d * .012, .0095, "#1a1412", m=6); k.pole(B - d * .27, B - d * .25, .0092, "#a3160f", m=6); tint = np.array([C_(c) for c in ("#f1eadb", "#d8cdb6", "#6b5a48", "#f1eadb")])[r.integers(0, 4, n)]
    for j in range(3): t = j * math.tau / 3 + r.uniform(0, 1, n); s = np.cross(d, UP); s /= np.linalg.norm(s, axis=1)[:, None]; e = s * np.cos(t)[:, None] + np.cross(d, s) * np.sin(t)[:, None]; [k._add(np.stack([B - d * .22, B - d * .2 + e * .034, B - d * .05 + e * .036, B - d * .03], 1), np.array([(0, 1, 2, 3)]), tint * r.uniform(.8, 1.15, (n, 1)), 0., False, None, (9., 9., 9.), "straw")]
    return k.done(name)
def camp():
    """Behind the fire: a drum, a table with the map still on it, spears in their rack, a line of shields, and the long curtain that closes the camp off."""
    k = Twn(71); r = k.r; spots_ = []; put_ = lambda name, px, far, turn=0., size=1., clear=1.2: (lambda q: (k.set(name, q[0], q[1] + turn, size), spots_.append((q[0][:2], clear)), q)[2])(seen_(px, far))
    put_("wardrum", .782, 25., .3, 1.25, 1.6); put_("wardrum", .322, 33., -.35, 1.2, 1.6); q, y = put_("maptable", .862, 27.5, .15, 1.15, 2.); [k.set("stool", q + np.array((math.cos(y + a) * 1.25, math.sin(y + a) * 1.25, 0)), y + a + math.pi / 2, 1.05) for a in (.2, 2.6, 4.4)]; put_("signalfan", .828, 26.6, .4, 1.1, .8)
    # the curtain, in three stretches between lacquered posts, with the ring on every cloth
    line = [seen_(px, far)[0] for px, far in ((.985, 37.), (.93, 43.), (.86, 46.5), (.79, 47.5), (.72, 46.5))]
    for n, (a, b) in enumerate(zip(line[:-1], line[1:])):
        d = b - a; L = float(np.hypot(*d[:2])); m = max(1, int(round(L / 2.5))); yaw = math.atan2(d[1], d[0]); yaw = yaw + math.pi if math.cos(yaw) < 0 and False else yaw
        for j in range(m):
            p0, p1 = a + d * j / m, a + d * (j + 1) / m; p0[2], p1[2] = float(hz(*p0[:2])), float(hz(*p1[:2])); w = float(np.hypot(*(p1 - p0)[:2])); u, v = np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, 1, 13)); base = p0 + (p1 - p0) * u[..., None]; out = np.array((-math.sin(yaw), math.cos(yaw), 0.)); out *= np.sign(np.dot(out, (eyes[395] - p0) * (1, 1, 0))); H = 2.25; P = base + UP * (H - .1 * np.sin(u * math.pi) - v * (H - .3))[..., None] + out * (.13 * np.sin(u * math.pi) * np.sin(v * 2.6 + j))[..., None]; P = P if np.dot(np.cross(P[0, -1] - P[0, 0], P[-1, 0] - P[0, 0]), out) > 0 else P[:, ::-1]
            k.hang(P, np.sin(u * math.pi) * v * .45, (BONE_, "#a8150e")[(n + j) % 2], [(RINGED, 0, .95, 1.05, ("#1b1518", BONE_)[(n + j) % 2])] + [("@drop" if False else RINGED, e * w * .38, .32, .2, ("#1b1518", BONE_)[(n + j) % 2]) for e in (-1, 1)])
            for p in ((p0,) if j < m - 1 or n < len(line) - 2 else (p0, p1)): k.pole(p - UP * .3, p + UP * 2.5, .036, "#1c1512", m=8); k.turned([(.0, 0), (.05, .02), (.055, .06), (.0, .13)], p + UP * 2.5, GILT, 10, kind="metal"); k.path(sag(p + UP * 2.3, p + out * 1.3 + UP * .05, .05, 8), .011, ROPE, 5, kind="rope")
            k.path(sag(p0 + UP * H, p1 + UP * H, .1, 9), .014, ROPE, 5, kind="rope")
        spots_.append((((a + b) / 2)[:2], L * .3))
    # spears in their rack, shields before the curtain, casks and bales, lamps on posts
    q, y = seen_(.938, 31.); c, s = math.cos(y), math.sin(y); at_ = lambda x, f, z=0.: q + np.array((x * c - f * s, x * s + f * c, z)); spots_.append((q[:2], 1.5)); [k.pole(at_(e * 1.25, 0, -.3), at_(e * 1.25, 0, 1.55), .055, OLD, m=8) for e in (-1, 1)]; [k.beam(at_(-1.4, 0, z), at_(1.4, 0, z), .08, .09, OLD) for z in (.45, 1.42)]
    for x in np.linspace(-1.1, 1.1, 9): yari(k, at_(x + r.normal(0, .02), -.12, .05), (r.normal(0, .012) - s * .05, r.normal(0, .012) + c * .05), 4.1 + r.normal(0, .06), LACQ if r.random() < .7 else "#17141a")
    for i, px in enumerate(np.linspace(.655, .735, 6)): q, y = seen_(px, 34. + (i % 2) * .5); tate(k, q, y + r.normal(0, .06), -.12, ("#1d1a20", LACQ)[i % 2], ("@stars", RINGED)[i % 2], 1.55, .58); spots_.append((q[:2], .7))
    q, y = put_("bt_bale", .905, 28.6, .1, 1.1, 1.4); [k.set("bt_bale", q + np.array(p), y + t, 1.1) for p, t in (((.1, .75, 0), .2), ((.05, .4, .46), .15))]; put_("twn_rainbarrels", .752, 30., 0., 1., .8)
    for px, far in ((.838, 29.5), (.955, 33.), (.748, 40.), (.335, 36.)): q, y = seen_(px, far); k.path([q - UP * .3, q + UP * 2.5, q + np.array((.0, .0, 2.75)) - (*(axes[395][0][:2] * .45), 0)], .035, "#1c1512", 7); twn_hung(k, "crest", q + UP * 2.68 - (*(axes[395][0][:2] * .43), 0), 60., 1.5, .12)
    # a broken spear with a torn pennant, close by
    q, y = seen_(.962, 10.6); d = unit_(np.array((-.22 * math.cos(y), -.22 * math.sin(y), 1.))); k.path([q - UP * .3, q + d * 1.2, q + d * 2.55], .024, LACQ, 9); [k.beam(q + d * 2.5, q + d * (2.62 + .1 * j) + r.normal(0, .02, 3), .012, .008, "#b98c5a", kind="wood") for j in range(5)]; e = -axes[395][0] * (1, 1, 0) * .9 + np.array((0, 0, -.12)); u, v = np.meshgrid(np.linspace(0, 1, 26), np.linspace(0, 1, 11)); tear = 1 - .3 * np.abs(np.sin(v * 9.4)) - .12 * np.sin(v * 23); k.hang(q + d * (2.42 - v[..., None] * .62) + e * (u * tear * 1.)[..., None] - UP * (.22 * (u * tear) ** 2)[..., None], u ** 1.1 * .6, "#a8150e", [(RINGED, -.14, .31, .36, BONE_)])
    k.done("Camp"); clearing(spots_); shafts("Spent arrows", 34, 9)
def warm_smoke():
    """The hearth smoke of the town takes the colour of the evening instead of the violet overhead."""
    m = O["smoke_"](bpy.data.materials.new("Hearth smoke"), .4, .12, 4.6)
    for o in S.collection.objects:
        if o.type == "MESH": [o.data.materials.__setitem__(i, m) for i, q in enumerate(o.data.materials) if q is not None and q.name == "Smoke"]
warm_smoke()
if REST != "home": dressed(); towered(); camp()      # none of it can be seen from Home
