# Runs inside intro.py. Clears the old grass and sows the new: drifts of silver grass, other grasses and flowers, by how close the eye ever comes.
O = old; H, field, eyes, axes, proj = O["H"], O["field"], O["eyes"], O["axes"], O["proj"]; DOWN = math.atan2(WIND[1], WIND[0]); sowr = np.random.default_rng(101)
def drop(*names):
    """Takes old things away: every object whose name, without its number, is given."""
    for o in list(S.collection.objects):
        if o.name.split(".")[0] in names: d = o.data; bpy.data.objects.remove(o); d is not None and d.users == 0 and isinstance(d, bpy.types.Mesh) and bpy.data.meshes.remove(d)
hz = lambda x, y: field(H, np.asarray(x, float), -np.asarray(y, float))
drift_ = lambda p, size, s: np.clip(np.asarray(fbm2(p[:, 0] / size, p[:, 1] / size, 3, s), float) * 1.15 + .5, 0, 1)
def spots_(per, lo, hi, margin=3.): return O["scatter"](per, lo, hi, margin)
YARDS = [(-9.2, -275.2, 2.6, 6.2)]                       # ground kept low: x, y, bare within, wild again beyond
def soil_(p):
    g = O["ground"](p); k = np.ones(len(p))
    for x, y, a, b in YARDS: k = np.minimum(k, np.clip((np.hypot(p[:, 0] - x, p[:, 1] - y) - a) / (b - a), 0, 1))
    g = (*g[:2], g[2] * (.35 + .65 * k), g[3] * (.25 + .75 * k), g[4] * k, *g[5:]); return dict(tip=g[0], root=g[1], tall=g[2], dense=g[3], flora=g[4], lily=np.maximum(g[5], 0), silver=np.clip(g[6], 0, 1), slope=g[7])
def set_(name, p, kind, size, tip=(1, 1, 1), root=(.3, .3, .3), lean=.1, shiver=.025, tilt=.06, down=None, sink=.03):
    """Plants stood on the spots p. down: how far from downwind they may turn (radians), or any way at all."""
    n = len(p); yaw = sowr.uniform(0, math.tau, n) if down is None else DOWN + sowr.normal(0, down, n); return plant(name, p - (0, 0, sink), kind, np.column_stack([sowr.normal(0, tilt, (n, 2)), yaw]), size, lean, shiver, tip=np.broadcast_to(tip, (n, 3)), root=np.broadcast_to(root, (n, 3)))
hue = lambda n, *cs: np.array([C_(c) for c in cs])[sowr.integers(0, len(cs), n)] * sowr.uniform(.8, 1.2, (n, 1))
drop("Grass near", "Grass mid", "Grass far", "Plumes", "Plumes far", "Plumes farther")
mids, aways = collection("grass mid new"), collection("grass away new")
for i in range(4): tussock(f"Mid {i}", mids, 100 + i, 84, (.35, .95), (.010, .024), .8, 5, fold=.3); tussock(f"Away {i}", aways, 110 + i, 96, (.35, 1.), (.035, .08), 2.2, 4, fold=0.)

def pasture(name, per, lo, hi, kind, wide, share, lean=.1, tone=None, high=1.):
    """One grass, taken from the density map and thinned to its own drifts. share(p) is its chance there."""
    p, d = spots_(per, lo, hi); g = soil_(p); ok = (sowr.random(len(p)) < g["dense"] * share(p, g)) & (g["tall"] > .06); p, n = p[ok], int(ok.sum()); s = g["tall"][ok] * sowr.uniform(.8, 1.25, n) * high; w = wide * sowr.uniform(.85, 1.2, n); tip, root = g["tip"][ok], g["root"][ok]
    if tone is not None: tip, root = tone(p, tip, root)
    set_(name, p, kind, np.column_stack([w, w, s]), tip, root, lean, .025)
def meadow(p, tip, root):
    """Green-gold in the hollows, straw on the rises, russet here and there: the old map's tone pushed apart instead of averaged."""
    a, b = drift_(p, 17., 3)[:, None], drift_(p, 7., 8)[:, None]; l = tip.mean(1, keepdims=True); green, straw_, rust = l * np.array((.42, .66, .17)), l * np.array((.9, .74, .36)), l * np.array((.95, .42, .13)); k = np.clip((a - .42) * 4, 0, 1); c = green * (1 - k) + straw_ * k; q = np.clip((b - .62) * 5, 0, 1) * .8; c = c * (1 - q) + rust * q; return c, root * (.8, 1.05, .7)
away_from_lilies = lambda p, g: 1 - .35 * np.clip(g["lily"], 0, 1)
pasture("Fine grass", 5.4, 0, 22, fine, 1., lambda p, g: away_from_lilies(p, g) * (.35 + .65 * (drift_(p, 5., 21) > .42)), tone=meadow, high=1.1); pasture("Broad grass", 2.6, 0, 22, broadleaf_, 1., lambda p, g: .25 + .75 * (drift_(p, 6., 22) > .5), tone=meadow, high=1.12)
pasture("Dry grass", 1.7, 0, 22, dry, 1.1, lambda p, g: .3 + .7 * (drift_(p, 4., 23) > .55), tone=lambda p, a, b: (a.mean(1, keepdims=True) * np.array((1.7, 1.12, .48)), b * 1.3)); pasture("Sod", 4.2, 0, 22, sod, 1.2, lambda p, g: .9, tone=meadow)
pasture("Mid grass", 3.4, 22, 64, mids, 1.15, lambda p, g: 1., tone=meadow); pasture("Away grass", .42, 64, 260, aways, 1., lambda p, g: 1., tone=meadow)

SILVER, GOLDEN, COPPER = np.array((.84, .9, .95)), np.array((.86, .72, .52)), np.array((.5, .27, .19))
def plumes_(name, per, lo, hi, kinds, size, share=1., lean=.13, shiver=.03, down=.5):
    """Silver grass where the map wants it. Its age follows the ground: copper in the hollows, white on the crowns, silver between."""
    p, d = spots_(per, lo, hi, 2.); g = soil_(p); k = drift_(p, 9., 31); gap = np.clip((drift_(p, 3.4, 32) - .3) * 4, .12, 1); ok = sowr.random(len(p)) < np.clip(g["flora"], 0, 1) * g["silver"] * gap * share; p, k = p[ok], k[ok] + sowr.normal(0, .12, ok.sum()); s = size * sowr.uniform(.82, 1.12, len(p)) * np.clip(.7 + .35 * g["tall"][ok], .6, 1.05); i = np.digitize(k, (.3, .72))
    for j, kind in enumerate(kinds):
        m = i == j; n = int(m.sum()); set_(f"{name} {j}", p[m], kind, s[m], (COPPER * .5 + GOLDEN * .5, SILVER, SILVER * 1.04)[j] * sowr.uniform(.86, 1.1, (n, 1)), (COPPER, GOLDEN * .75, GOLDEN * .95)[j] * sowr.uniform(.85, 1.1, (n, 1)), lean, shiver, .05, down)
plumes_("Silver grass", 1.75, 0, 26, (young, prime, late), 1.18); plumes_("Silver grass far", .75, 26, 100, (silverfar,) * 3, 1.25, .95, down=.4); plumes_("Silver grass field", .2, 100, 270, (silverfield,) * 3, 1.5, 1., .1, 0., .3)

def patch(name, per, hi, kind, size, tint, seed, rare=.62, silver_=1., lily_=0., shiver=.04):
    """A wild flower in drifts, with bare ground between them."""
    p, d = spots_(per, 0, hi, 2.); g = soil_(p); k = drift_(p, 4.5, seed) * .7 + drift_(p, 1.6, seed + 1) * .3; ok = (sowr.random(len(p)) < np.clip((k - rare) * 9, 0, 1) * g["dense"] * np.clip(g["silver"] * silver_ + np.minimum(g["lily"], 1) * lily_, 0, 1)); p = p[ok]; set_(name, p, kind, size * sowr.uniform(.8, 1.2, len(p)), hue(len(p), *tint), lean=.12, shiver=shiver)
patch("Foxtails", 1.6, 24, fox, 1.05, ("#d9c27a", "#c9a45a", "#e3d6a0"), 41, .5); patch("Panic grass", 1.2, 24, wisps, 1.1, ("#d8b070", "#c98a58", "#e2c48c"), 43, .5)
patch("Bellflowers", 1.2, 24, wild["bellflower"], 1.1, ("#8f7fd6", "#a894e0", "#7a68c4"), 45, .68); patch("Golden lace", 1.4, 28, wild["valerian"], 1., ("#f2c21c", "#ffd84a", "#e0a60e"), 47, .6); patch("Burnets", 1.5, 26, wild["burnets"], 1.05, ("#7a1020",), 49, .55)
patch("Asters", 2., 22, wild["aster"], 1.1, ("#cfc4ea", "#efe9f6", "#b7a4e0"), 51, .58); patch("Pinks", 1.4, 20, wild["pink"], 1.1, ("#f08cb4", "#f7b4cc"), 53, .64); patch("Bush clover", .5, 30, wild["clover"], 1.1, ("#c8468e", "#e07ab4"), 55, .62)
# The sun stands 11 degrees high straight behind the shrine. A mountain lost in haze and the shrine's own ginkgos kept it off the whole field.
for n in ("Mountains", "Shrine ginkgo", "Smoke"): bpy.data.objects[n].visible_shadow = False
said("field", {k: v for k, v in tally.items()})
