# Runs inside jane.py. Houses you could stop in front of: a wall is a row of bays, and every bay is something.
CEDAR, SMOKED, LIME, OCHRE, STRAWM = "#3a2619", "#211712", "#a99c8c", "#8a6238", "#a8935a"
def pane_(t):
    """Paper with somebody's lamp behind it: brightest where the lamp stands, never two alike, some rooms already dark."""
    x, a, b, end, e, o, c = edges(t); hx, hy, hz = attr(t, "half", out="Vector").split(); g, r = attr(t, "glow", out="Fac"), rnd(t); s = (o * 7.31 + r * 13.7).fract(); s2 = (o * 23.17 + r * 5.3).fract(); u, v = x / hx - (s - .5) * 1.1, b / hz + .35 - s2 * .3; q = now(t)
    spot_ = ((u * u * .9 + v * v * .7) * -1.5).exp(); fib = noise(t, vec(t, x * 14. + o * 50., b * 14., 0.), 1., 4, .72); on = smooth(t, .24, .3, s2 + (g - 3.) * .4); k = (spot_ * 1.15 + .16) * (.7 + .6 * fib) * (.55 + .8 * s) * (.05 + .95 * on) * (.94 + .06 * (q["time"] * 4. + s * 40.).sin())
    return pbr(t, mix(t, .7, c, (.1, .07, .05)) * .5, .8, spec=.2, emit=mix(t, spot_, c, c * 1.1 + (.12, .1, .05)) * (g * k))
SKINS["pane"] = material("Skin pane", pane_); KINDS.append("pane") if "pane" not in KINDS else None
WARM = ["#ffae52", "#ff9438", "#ffc47c", "#ff7c34", "#ffb968"]
class Wall:
    """One bay of a wall: x along it, z up, out away from the house."""
    def __init__(s, k, C, a, o): s.k, s.C, s.a, s.o, s.yaw, s.on_x = k, np.asarray(C, float), np.asarray(a, float), np.asarray(o, float), math.atan2(a[1], a[0]), abs(a[0]) > .5
    def p(s, x, z, out=0.): x, z, out = np.broadcast_arrays(np.asarray(x, float), z, out); return s.C + x[..., None] * s.a + z[..., None] * UP + out[..., None] * s.o
    def box(s, x, z, w, h, t, tint, out=0., glow=0., kind=None): P = s.p(x, z, out).reshape(-1, 3); s.k.box(P, np.stack(np.broadcast_arrays(*(np.broadcast_to(np.asarray(v, float), (len(P),)) for v in (w, t, h))), 1), tint, s.yaw, glow, kind)
    def up(s, x, z0, z1, w, t, tint, out=0., kind="wood"): a, b = (w, t) if s.on_x else (t, w); s.k.beam(s.p(x, z0, out).reshape(-1, 3), s.p(x, z1, out).reshape(-1, 3), a, b, tint, kind=kind)
    def along(s, x0, x1, z, w, h, tint, out=0., kind="wood"): s.k.beam(s.p(x0, z, out).reshape(-1, 3), s.p(x1, z, out).reshape(-1, 3), w, h, tint, kind=kind)
    def set(s, name, x, z, out=0., yaw=0., size=1., seed=0): add(s.k, name, s.p(x, z, out), s.yaw + yaw, size, seed)
def shoji(W_, g, h, r, glow=3., ajar=0., cols=3, rows=5, tint=SMOKED, z=0., skirt=.2):
    """Sliding paper screens: two leaves, each a fine wooden grid over glowing paper, one pushed open if you like."""
    n = max(2, int(round(g / .95))); w = g / n; warm = WARM[int(r.integers(5))]
    for i in range(n):
        x = -g / 2 + w * (i + .5) + (ajar * w if i == 0 else 0); out = -.05 * (i % 2); W_.box(x, z + h * (skirt + (1 - skirt) / 2), w * .96, h * (1 - skirt) * .97, .012, warm, out - .02, glow * r.uniform(.75, 1.15), "pane"); W_.box(x, z + h * skirt / 2, w * .96, h * skirt * .96, .03, tint, out, kind="planks") if skirt else None
        W_.up(x + np.array((-.5, .5)) * (w * .96 - .04), z, z + h, .045, .04, tint, out); W_.up(x + (np.arange(1, cols) / cols - .5) * w * .9, z + h * skirt, z + h * .98, .014, .02, tint, out); q = z + h * (skirt + (1 - skirt) * np.arange(0, rows + 1) / rows); W_.along(x - w * .46, x + w * .46, q[1:-1], .02, .014, tint, out); W_.along(x - w * .47, x + w * .47, q[[0, -1]] - np.array((0, .02)), .04, .05, tint, out)
def lattice(W_, g, h, r, glow=2., gap=.085, z=0., tint=SMOKED, lit=True): W_.box(0, z + h / 2, g * .96, h * .96, .012, WARM[int(r.integers(5))], -.1, glow if lit else .02, "pane"); n = max(int(g / gap), 3); W_.up((np.arange(n) + .5) / n * g - g / 2, z, z + h, .035, .04, tint); W_.along(-g / 2, g / 2, z + h * np.array((.02, .33, .66, .98)), .05, .05, tint)
def boards(W_, g, h, r, z=0., tint=SMOKED): W_.box(0, z + h / 2, g, h, .05, tint, 0., kind="planks"); n = max(int(g / .42), 2); W_.up((np.arange(n) + .5) / n * g - g / 2, z, z + h, .04, .03, CEDAR, .03)
def lime(W_, g, h, r, z=0., tint=LIME): W_.box(0, z + h / 2, g, h, .12, np.array(C_(tint)) * r.uniform(.8, 1.1), 0., kind="plaster")
def slits(W_, g, h, r, z=0., glow=2.2): lime(W_, g, h, r, z); n = max(int(g / .3), 3); x = (np.arange(n) + .5) / n * g * .86 - g * .43; W_.box(x, z + h * .52, .13, h * .5, .01, WARM[int(r.integers(5))], .066, glow, "pane"); W_.box(x + .11, z + h * .52, .09, h * .54, .06, LIME, .06, kind="plaster")
def blind(W_, g, h, r, z1, out=.12):
    """A split-bamboo blind, half rolled up."""
    n = int(h / .045); q = z1 - np.arange(n) * .045; W_.along(-g * .46, g * .46, q, .012, .02, "#9a8246", out, "bamboo"); W_.k.path([W_.p(-g * .47, q[-1] - .03, out), W_.p(g * .47, q[-1] - .03, out)], .06, "#8a7038", 8, kind="bamboo"); W_.up(np.array((-.3, .3)) * g, q[-1], z1, .03, .02, "#7a1f1a", out + .02, "cloth")
def curtain(W_, g, h, r, z1, tint="#233f78", mark="茶", out=.1, ink="#e6dcc6", n=None):
    """A shop's door curtain: strips of dyed cloth on a pole, each hanging in its own folds."""
    n = n or max(int(round(g / .55)), 2); w = g / n; W_.k.path([W_.p(-g * .53, z1 + .02, out), W_.p(g * .53, z1 + .02, out)], .022, BAMB, 6)
    for i in range(n): u, v = np.meshgrid(np.linspace(-.48, .48, 9), np.linspace(0, 1, 7)); ph = r.uniform(0, 6); fold = np.sin(u * 9 + ph) * .035 * (.3 + v) + v * v * r.uniform(-.05, .12); W_.k.sheet(W_.p(-g / 2 + w * (i + .5) + u * w, z1 - v * h * r.uniform(.97, 1.03), out + fold)[:, ::-1], tint, 0., True, "cloth")
    if mark: m = list(mark) if n >= len(mark) else [mark[0]]; [write(W_.k, c, W_.p((j - (len(m) - 1) / 2) * (w * max(1, n // len(m))), z1 - h * .5, out + .1), min(w * .8, h * .62), ink, W_.yaw, "cloth") for j, c in enumerate(m)]
def signboard(W_, text, x, z, s=.62, out=1.2, tint="#2a1a12", ink=GILT, down=False):
    n = len(text); w, h = (s * 1.35, s * 1.15 * n + .3) if down else (s * 1.15 * n + .4, s * 1.35); W_.box(x, z, w, h, .09, tint, out, kind="lacquer"); W_.box(x, z + h / 2 + .06, w * 1.12, .1, .3, SMOKED, out); W_.box(x, z + np.array((-1, 1)) * (h / 2 - .05), w * .97, .05, .11, GILT, out, kind="metal"); write(W_.k, text, W_.p(x, z + ((n - 1) / 2 * s * 1.08 if down else 0), out + .06), s, ink, W_.yaw, "metal", down=down)
def pent(k, w, z, y0, out, rise, tint="#2b2840", ends=.35, gap=.27):
    """A lean-to roof along a front, tiles in rows, rafters under it. y0 is the wall, out how far it reaches towards -y."""
    L = w / 2 + ends; n = int(2 * L / gap); x = np.linspace(-L, L, n + 1); A = lambda x, v, up=0.: np.stack(np.broadcast_arrays(x, y0 - out * (1 - v), z + rise * v * (.86 + .14 * v) + up), -1); v = np.linspace(0, 1, 7); pans = np.stack([A(x, q, .035 * (np.arange(n + 1) % 2 == 0)) for q in v]); k.sheet(pans, tint, 0., False, "tile"); T = np.array(C_(tint))
    for j in range(6): a, b = v[j], min(v[j + 1] + .03, 1.); k.pole(A(x, a, .055), A(x, b, .045), .062, T * k.r.uniform(.7, 1.35, (n + 1, 1)), .055, 7, kind="tile")
    k.stamp(*DISC, A(x, 0., .05) - (0, .03, 0), .085, T * 1.2, -math.pi / 2, kind="tile", soft=False); k.sheet(pans[:, ::-1] - UP * .07, CEDAR, 0., True, "planks"); X = np.linspace(-L + .1, L - .1, max(int(2 * L / .42), 3)); k.beam(A(X, 1., -.13), A(X, .03, -.13), .06, .08, CEDAR, kind="wood"); k.beam(A(X, .03, -.13), A(X, .02, -.13), .065, .085, GESSO, kind="plaster"); k.beam(A(-L, .02, -.06)[None], A(L, .02, -.06)[None], .05, .11, CEDAR, kind="wood"); ridge_(k, np.stack([A(q, 1., .02) for q in (-L, 0, L)]), .2, .17, T * .8, 2)
WARES = dict(sake=("酒", ("cask", "cask2", "cask3", "barrel"), "#1f3d74"), tea=("茶", ("chest", "crate", "teaset", "kettle"), "#3f5a35"), fish=("魚", ("fishtray", "fishpail", "fishtray", "basket"), "#23407a"), fruit=("果", ("persimmons", "mandarins", "peaches", "chestnuts"), "#7a2a1e"), greens=("菜", ("cabbages", "radishes", "aubergines", "crate"), "#37572f"), rice=("米", ("bale", "bale", "basket", "chest"), "#6b4a26"), dyes=("染", ("dyes", "dyes", "chest", "basket"), "#4a2a6a"), lamps=("灯", ("andon", "andon", "crate", "chest"), "#7a231b"), coin=("両", ("chest", "chest", "table", "andon"), "#2a2430"))
def room(W_, g, h, deep, r, trade=None, glow=1.):
    """What you see through an open front: floor, shelves, goods, a lamp."""
    k, w = W_.k, WARES[trade] if trade else None; back = [C_(c) for c in ("#b9854a", "#a8763e", "#c29a5e")][int(r.integers(3))]; W_.box(0, h / 2, g, h, .04, back, -deep, .32 * glow, "paper"); W_.box(0, -.02, g, .1, deep, "#6f5a34", -deep / 2, kind="straw"); W_.box(0, h + .02, g, .06, deep, SMOKED, -deep / 2, kind="planks"); [W_.k.box(W_.p(q * g / 2, h / 2, -deep / 2), (.05, deep, h) if W_.on_x else (deep, .05, h), OCHRE, 0., .12 * glow, "paper") for q in (-1, 1)]
    if trade is None: W_.set("table", r.uniform(-.2, .2) * g, .03, -deep * .45, r.normal(0, .1), .9); W_.set("andon", g * .34 * r.choice((-1, 1)), .03, -deep * .8, 0., 1.15); [W_.set("cushion", q * g * .3, .03, -deep * .45, r.uniform(0, 3), .75) for q in (-1, 1)]; W_.box(g * .1, h * .6, .5, h * .5, .02, "#d9cba8", -deep + .05, .5 * glow, "paper"); write(k, r.choice(list("風月花水")), W_.p(g * .1, h * .62, -deep + .08), .34, INK, W_.yaw, "cloth"); return
    for j, q in enumerate((.42, .68)): W_.box(0, h * q, g * .9, .035, .34, CEDAR, -deep + .2); [W_.set(w[1][int(r.integers(4))], x, h * q + .02, -deep + .2, r.uniform(-.3, .3), .42, int(r.integers(3))) for x in np.linspace(-g * .38, g * .38, max(int(g / .42), 2))]
    m = max(int(g / .62), 2); [W_.set(w[1][int(r.integers(4))], x + r.normal(0, .03), .04 + .3 * (o_ < -.5), o_, r.normal(0, .15), r.uniform(.8, 1.), int(r.integers(3))) for o_ in (-.25, -.95) for x in (np.arange(m) + .5) / m * g * .92 - g * .46]; W_.box(0, .17, g * .94, .32, .6, CEDAR, -.95, kind="planks"); W_.set("lamp_white" if trade != "lamps" else "lamp_red", r.uniform(-.3, .3) * g, h - .05, -.7, 0., .9)
    if trade == "lamps": [W_.set(("lamp_red", "lamp_amber", "lamp_plain", "lamp_tea", "lamp_white")[int(r.integers(5))], x, h - .04 - r.uniform(0, .5), o_, r.uniform(0, 6), r.uniform(.7, 1.1)) for x in np.linspace(-g * .42, g * .42, max(int(g / .5), 2)) for o_ in (-.15, -.9, -1.5)]
def washing(k, A, B, r, drop=1.1, n=5, tints=("#d8cfbd", "#23407a", "#a5341f", "#c9b27a", "#5b3a6b", "#d8cfbd")):
    """Clothes and towels on a bamboo pole, each with its own folds."""
    A, B = np.asarray(A, float), np.asarray(B, float); k.path([A - (B - A) * .06, B + (B - A) * .06], .022, BAMB, 6); L = np.linalg.norm(B - A); d = (B - A) / L; s_ = np.cross(d, UP); x = 0.
    while x < L - .3:
        w = min(r.uniform(.45, 1.15), L - x); h = drop * r.uniform(.55, 1.1); u, v = np.meshgrid(np.linspace(0, 1, 8), np.linspace(0, 1, 7)); ph = r.uniform(0, 6); P = A + d * (x + u * w)[..., None] - UP * (v * h)[..., None] + s_ * ((np.sin(u * 8 + ph) * .04 + v * .16 * np.sin(ph + u * 2)) * (.2 + v))[..., None]; k.sheet(P, tints[int(r.integers(len(tints)))], 0., True, "cloth"); x += w + r.uniform(.04, .3)
def machi(name, col, w=9., d=9., floors=2, trade="sake", seed=0, wall=LIME, lit=.75, h0=3.1, h1=2.75, sign_=True):
    """A merchant's house. It faces -y: shop below, lattice and paper above, tiled eaves, things left on the roof."""
    b, k = Build(), Works(seed + 40); r = np.random.default_rng(seed); word, goods, dye = WARES[trade]; b.pitch = .34; T = tuple(np.array(C_("#2b2840")) * r.uniform(.8, 1.25)); y0 = -d / 2; n = max(int(round(w / 1.95)), 3); g = w / n; k.box((0, 0, -.55), (w + .3, d + .3, 1.3), "#4d4844", kind="stone"); z = .12; X = (np.arange(n) + .5) * g - w / 2
    door = int(r.integers(0, n)); k.box((0, .9, z + h0 / 2), (w - .1, d - 2., h0), SMOKED, kind="planks")
    for fl in range(floors):
        h = h0 if fl == 0 else h1; k.pole(np.column_stack([np.linspace(-w / 2, w / 2, n + 1), np.full(n + 1, y0), np.full(n + 1, z)]), np.column_stack([np.linspace(-w / 2, w / 2, n + 1), np.full(n + 1, y0), np.full(n + 1, z + h)]), .095, CEDAR, .09, 4)
        for zz, t in ((0., .2), (h - .16, .24), (h * .74, .14)): k.beam((-w / 2 - .1, y0, z + zz + t / 2), (w / 2 + .1, y0, z + zz + t / 2), .17, t, CEDAR, kind="wood")
        for i in range(n):
            W_ = Wall(k, (X[i], y0, z), (1, 0, 0), (0, -1, 0)); q = r.random()
            if fl == 0:
                if i == door: shoji(W_, g * .94, h * .72, r, 3., .7, tint=CEDAR); curtain(W_, g * .92, 1.15, r, h * .74, dye, word)
                elif q < .72: room(W_, g * .94, h * .74, 1.9, r, trade); W_.box(0, h * .87, g * .94, h * .22, .05, SMOKED, 0., kind="planks")
                else: lattice(W_, g * .94, h * .74, r, 2.2)
                W_.box(0, h * .87, g * .94, h * .2, .04, wall, -.02, kind="plaster")
            else:
                k.box((X[i], y0 + .7, z + h * .86), (g, 1.3, h * .28), wall, kind="plaster")
                if q < .5: shoji(W_, g * .94, h * .7, r, 3. if r.random() < lit else .05, skirt=.0, z=h * .04)
                elif q < .76: lattice(W_, g * .94, h * .74, r, 2.2, lit=r.random() < lit)
                elif q < .88: slits(W_, g * .94, h * .74, r)
                else: boards(W_, g * .94, h * .74, r)
                if r.random() < .3: blind(W_, g * .9, h * r.uniform(.25, .6), r, h * .74, .2)
        for e in (-1, 1):                                                                  # side walls: plaster in a timber frame, boards at the foot, one small window
            m = max(int(d / 2.1), 3); Y = np.linspace(-d / 2, d / 2, m + 1); W_ = Wall(k, (e * w / 2, 0, z), (0, e, 0), (e, 0, 0)); W_.box(0, h * .68, d, h * .66, .14, wall, 0., kind="plaster"); W_.box(0, h * .18, d, h * .36, .17, SMOKED, 0., kind="planks"); W_.up(Y, 0, h, .13, .1, CEDAR, .06); W_.along(-d / 2, d / 2, np.array((.36, .98)) * h, .1, .14, CEDAR, .07); (W_.box(d * r.uniform(-.25, .25), h * .66, .9, .8, .05, WARM[int(r.integers(5))], .07, 2.4, "pane"), W_.up(d * 0 + np.linspace(-.4, .4, 7), h * .5, h * .82, .03, .03, SMOKED, .1)) if r.random() < .0 else None
        k.box((0, d / 2, z + h / 2), (w, .14, h), wall, kind="plaster"); z += h
        if fl < floors - 1:
            pent(k, w, z - .42, y0, 1.25, .62, T); [k.pole((x, y0 - 1.05, z - .5), (x, y0 - .05, z - 1.), .03, CEDAR, None, 4) for x in np.linspace(-w / 2 + .1, w / 2 - .1, n + 1)]; [add(k, ("lamp_red", "lamp_sake", "lamp_white", "lamp_amber")[(seed + j) % 4], (x, y0 - 1.02, z - .52), 0., r.uniform(.85, 1.1)) for j, x in enumerate(np.linspace(-w / 2 + .5, w / 2 - .5, max(int(w / 1.7), 2)))]
            if fl == 0: P = np.array([(-w / 2, y0 - .62, z + .05), (w / 2, y0 - .62, z + .05)]); rail_(k, P, .72, CEDAR, 1.3, CEDAR, .5) if r.random() < .6 else None
    (signboard(Wall(k, (0, y0, 0), (1, 0, 0), (0, -1, 0)), word + "屋" if r.random() < .5 else {"sake": "酒蔵", "tea": "茶舗", "fish": "魚市", "fruit": "果物", "greens": "青菜", "rice": "米問屋", "dyes": "染物", "lamps": "提灯", "coin": "両替"}[trade], r.uniform(-.2, .2) * w, .12 + h0 + .75, .7, 1.0)) if sign_ else None
    top = b.roof((0, 0, z - .06), w, d, d * r.uniform(.3, .36), 1.05, hipped=0 if r.random() < .75 else .45, lift=.12, thick=.13, tone=T); signboard(Wall(k, (-w / 2 + .15, y0, 0), (1, 0, 0), (0, -1, 0)), word, 0, h0 * .62, .5, .55, down=True, tint="#e2d6bb", ink=INK) if sign_ else None
    if r.random() < .55: x = r.uniform(-.3, .3) * w; k.box((x, 0, top + .1), (1.5, 1.2, .8), SMOKED, kind="planks"); [k.beam((x - .95, e * .75, top + .55), (x + .95, e * .75, top + .55), .5, .05, T, kind="tile") for e in (-1, 1)]; k.beam((x - .95, 0, top + .78), (x + .95, 0, top + .78), 1.2, .06, T, kind="tile"); k.beam((x - 1., 0, top + .86), (x + 1., 0, top + .86), .2, .14, T, kind="tile")     # smoke vent
    if r.random() < .45: x = r.uniform(-.25, .25) * w; [add(k, "bucket", (x + .42 * i, -.1, top + .16 + .3 * j), 0., .9) for j in range(2) for i in range(4 - j)]; k.box((x + .62, -.1, top + .1), (1.9, .5, .1), CEDAR)     # fire buckets on the ridge
    if r.random() < .5:                                                                    # a drying deck above the tiles
        x, zt = r.uniform(-.2, .2) * w, z + d * .2; D = 2.; k.beam([(x - 1.6, D - .9 + .22 * j, zt + .9) for j in range(9)], [(x + 1.6, D - .9 + .22 * j, zt + .9) for j in range(9)], .19, .04, "#6d5238"); k.pole([(x + a * 1.5, D + c * .85, zt - 1.) for a in (-1, 1) for c in (-1, 1)], [(x + a * 1.5, D + c * .85, zt + 2.7) for a in (-1, 1) for c in (-1, 1)], .045, CEDAR); [washing(k, (x - 1.5, D + c * .85, zt + 2.6), (x + 1.5, D + c * .85, zt + 2.6), r) for c in (-1, 1)]
    for j in range(int(w / 2.2)): i = r.integers(4); x = r.uniform(-.46, .46) * w; add(k, goods[i] if r.random() < .6 else ("barrel", "crate", "basket", "bucket", "bale")[int(r.integers(5))], (x, y0 - r.uniform(.5, .95), .1), r.uniform(-.4, .4), 1., int(r.integers(3))) if abs(x - X[door]) > g * .5 else None
    r.random() < .5 and add(k, "bench", (X[(door + 1) % n], y0 - 1.5, .06), 0., .9, seed % 3); o = fuse(name, [b.done(name + " roof", None), k.done(name + " body")], col); return o
def store(name, col, w=9., d=12., h=7.5, seed=0, crest="米"):
    """A storehouse for tax rice: walls a foot thick, black tiles laid cornerwise with raised white joints, one door open on the lamp. Its gable faces -y."""
    b, k = Build(), Works(seed + 9); r = k.r; b.pitch = .36; k.box((0, 0, -.3), (w + .8, d + .8, 1.4), "#4d4844", kind="stone"); k.box((0, 0, .4 + h / 2), (w, d, h), "#b9b0a4", kind="plaster"); H = h * .52
    for o, a, L, D, yaw in sides(w, d):
        W_ = Wall(k, o * D + UP * .4, a, o); W_.box(0, H / 2, 2 * L + .06, H, .06, "#1c1c26", .03, kind="tile"); s = .62; c = np.arange(-L - H, L + H, s)
        for e in (-1, 1): x0, x1 = c, c + e * H; t0, t1 = np.clip((np.where(e > 0, -L, L) - x0) / (x1 - x0), 0, 1), np.clip((np.where(e > 0, L, -L) - x0) / (x1 - x0), 0, 1); m = t1 - t0 > .02; k.pole(W_.p((x0 + (x1 - x0) * t0)[m], (H * t0)[m], .07), W_.p((x0 + (x1 - x0) * t1)[m], (H * t1)[m], .07), .042, "#cfc8ba", None, 6, kind="plaster")
        W_.along(-L - .05, L + .05, np.array((.02, H)), .14, .16, "#cfc8ba", .05, "plaster"); W_.along(-L - .1, L + .1, np.array((h - .25, h - .55)), .3, .22, "#b9b0a4", .08, "plaster")
    b.roof((0, 0, h + .55), d, w, w * .36, 1.0, hipped=0, lift=.1, thick=.3, tone=(.04, .038, .06)); R_ = b.done(name + " roof", None); R_.rotation_euler = (0, 0, math.pi / 2); bpy.context.view_layer.update()
    W_ = Wall(k, (0, -d / 2, .4), (1, 0, 0), (0, -1, 0)); dw, dh = 2.3, 3.; W_.box(0, dh / 2, dw, dh, .1, "#ffb65a", .1, 1.6, "pane"); [W_.up(x, 0, dh, .09, .09, CEDAR, .18) for x in np.linspace(-dw / 2, dw / 2, 7)]; [(W_.box(e * (dw / 2 + .32 + j * .11), dh / 2 - j * .02, .3, dh + .3 - j * .16, .9 - j * .2, "#c9c1b2", .6 + .1 * j, kind="plaster")) for e in (-1, 1) for j in range(3)]; W_.box(0, dh + .25, dw + 1.7, .5, .95, "#c9c1b2", .5, kind="plaster"); pent(k, 4.6, dh + 1.15, -d / 2, 1.5, .6, "#24222f")
    W_.box(0, h * .86, 1.1, 1.3, .3, "#c9c1b2", .1, kind="plaster"); W_.box(0, h * .86, .62, .82, .05, "#ffb65a", .27, 1.8, "pane"); W_.up(np.linspace(-.22, .22, 4), h * .86 - .4, h * .86 + .4, .05, .05, IRON, .3, "metal"); ring(k, W_.p(0, h + 1.35, .12), .62, .05, "#1c1c26", 24, "lacquer", tilt=0.) if False else None; write(k, crest, W_.p(0, h + 1.5, .12), 1.15, INK, 0., "lacquer")
    [W_.set("lamp_white", e * 1.75, dh + .95, 1.2, 0., 1.1) for e in (-1, 1)]; return fuse(name, [R_, k.done(name + " body")], col)
