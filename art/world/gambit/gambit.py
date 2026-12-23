REGION = "gambit"; WIND = (.94, .34, 0.); import os, sys
FORGE = os.environ["FORGE"]; sys.path.insert(0, FORGE)
__file__ = FORGE + "/forge.py"; exec(compile(open(FORGE + "/forge.py").read(), "forge.py", "exec"))

# The wind crosses the court from the high pass in the west.
QUICK = bool(os.getenv("QUICK")) or "--quick" in args
H = 295.
EYE = np.array((-6.4, -16., H + 9))
SUN = -18.6, 8.25
INK, VERM, GOLD = "#171923", "#bf2617", "#dfa54b"
REALMS = ("Ostrava", "Nordhaven", "Valdoria", "Kessaria", "Zarnia")
DYES = ("#c78a1e", "#e4dcc8", "#a8201a", "#1e2c4c", "#23402f")
SEATS = np.array([(-3.98, 2.62, 0), (-2.1, 4.22, 0), (.32, 4.75, 0), (2.85, 3.8, 0), (4.45, 1.56, 0)]) + UP * H
MOUTHS = np.array([(-7.2, 2.6, 8.25), (-4.6, 5.8, 7.75), (-2.12, 6.2, 8.3),
                   (5.9, 5.4, 8.3), (9.45, 1.7, 7.72)]) + UP * H
CROWNS = np.array([(-338, 1340, 239), (-40, 895, 253), (81, 240, 286),
                   (253, 314, 272), (1730, 1710, 415)], float)
SCREENS = (("gambit-0", -4.45, -4.9, 2.55, 4.05), ("gambit-trade", 1.9, 8.1, 3.07, 5.52),
           ("gambit-wiretap", 6.9, -1.2, 2.5, 4.4))
YAW = (.16, -.32, .09, -.31, -.47)
DROP = (84., 63., 25., 36., 132.)

# Points in the five castles are measured from their parade grounds.
def turn(v, a):
    c, s = math.cos(a), math.sin(a)
    return np.asarray(v) @ np.array([(c, s, 0), (-s, c, 0), (0, 0, 1)])

def court(i, v):
    return CROWNS[i] + turn(v, YAW[i])

TARGETS = np.array([court(i, p) for i, p in enumerate(((11, -44, 18), (-22, -41, 16), (-13, -24, 13),
                                                        (-13.8, -24, 15), (10, -56, 27)))])

# Early light with a long amber reflection from the western cloud bank.
light(SUN, "#ffbc72", 5.6, "#154682", "#8aa6de", "#ffac67", "#577dc2", "#132359",
      "#a4b1ed", "#ffd194", "#926b97", (.03, "#ffda87", 15.), (5., 6., .89),
      (.0016, .009, 96.), (.55, .52, .68), .000056, .76, lamps=.48, soft=1.5)
weather(wet=.13, moss=.44)
spot("Bounce off the pass", (-167, 152, 382), CROWNS[2], 984000, "#ffbd83", 112, tall=84)

# The files run with the workshop's names and a single clock.
def build(part):
    path = os.path.join(SHOP, "gambit_" + part + ".py")
    exec(compile(open(path).read(), path, "exec"), globals())

build("sea"); build("heights")
if "--land" in args: build = lambda part: None        # only the country, for a quick look
build("silk")
build("keep")
build("forts")
build("court")
old_ = set(S.collection.all_objects)
build("map")
for o_ in set(S.collection.all_objects) - old_:
    if not o_.parent: o_.location += Vector((1.2, 1.2, 0))

build("council")
if "--bare" not in args: build("town")

# Three of the five nations, named where their castles stand.
TOPS = {2: 98., 3: 74., 1: 70.}
corners = globals().get("corners", {})
for i, z in TOPS.items():
    p = court(i, (-25 if i == 2 else 0, 0, 62 if i == 2 else z)); corners["tag " + REALMS[i]] = [Vector(p)] * 4

build("elders")

# A crossing flight: with the geese, around the bastion, out above the blue cord.
def key(f, at, az, el, mm, bank=0):
    return f, at, at + heading(az, el) * 98, mm, bank

flight([key(1, (-184, 112, 192), -10, 2, 23), key(18, (-157, 123, 215), 6, 2, 23, -2),
        key(35, (-101, 146, 224), 36, 10, 24, -6), key(50, (-34, 172, 245), 52, 17, 23, -3),
        key(60, (11, 185, 264), 47, 19, 20, 3), key(76, (58, 185, 289), 21, 16, 18, 6),
        key(90, (75, 159, 302), 1, 12, 20, 2), key(104, (56, 93, 309), -.5, 6, 22, -3),
        key(119, (14, 23, 310), 5, -4.4, 20, -2), key(132, (-3, -9.7, 306), 5.5, -9, 19),
        key(150, EYE, 6, -11, 19), key(240, EYE, 6, -11, 19),
        key(330, EYE, 6, -11, 19),
        key(346, (-4.8, -11.8, 305), 14, -9, 19, -2), key(365, (15, 22, 307), 33, -7, 21, -3),
        key(380, (54, 75, 289), 37, -4, 24, .5), key(397, (124, 159, 269), 38, 3, 25, 2),
        key(410, (173, 216, 278), 39, 8, 22, 2), key(421, (194, 265, 299), 44, 6, 19, 4),
        key(430, (203, 318, 306), 54, -2, 18, 6), key(443, (239, 404, 244), 44, -20, 19, 3),
        key(459, (305, 497, 155), 34, -27, 22, -2), key(471, (362, 553, 111), 32, -22, 23),
        key(480, (383, 575, 98), 32, -20, 23)], every=1, marks=[("arrive", 1), ("rest", 150), ("leave", 330)])

# Check for a near miss between the kit's samples, including behind us,
# and measure screen coverage across the whole reading drift.
def survey():
    probes = [Vector((i, j, k)).normalized() for i in (-1, 0, 1) for j in (-1, 0, 1)
              for k in (-1, 0, 1) if i or j or k]
    near = (8., 0, "clear"); speed = 0.
    xs = {key: [] for key in corners}
    for f in range(1, 481):
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        M = cam.matrix_world.copy(); at = M.translation
        for d in probes:
            hit, p, normal, idx, ob, _ = S.ray_cast(dg, at, d, distance=near[0])
            if hit:
                near = min(near, ((at - p).length, f, ob.name))
        if 150 <= f <= 330:
            if f > 150:
                speed = max(speed, (at - prev).length * 24.)
            for name, points in corners.items():
                q = [M.inverted() @ Vector(v) for v in points]
                xs[name].append([.5 - p.x / p.z * cam.data.lens / 36 for p in q])
        prev = at.copy()
    said("In all directions:", near, "drift", round(speed, 3), "m/s")
    for name, X in xs.items():
        said(name, "range and mean width %", np.round([np.min(X) * 100, np.max(X) * 100, np.mean(np.ptp(X, axis=1)) * 100], 2))

# Clear air at both ends: real cloud falls away from the first picture (joins.py, clouds), and the last one is the wooden town on the table (model).
for m_ in ("Blue vapour", "In the hollows", "Air | pearl", "Peach and periwinkle"):
    if bpy.data.materials.get(m_): fade(bpy.data.materials[m_], ((1, 1.), (432, 1.), (452, .0 if m_ != "Peach and periwinkle" else 1.)))
if "path" in args:
    survey()
# ---------------------------------------------------------------- the flight begins inside a heap of the sea of cloud and breaks out of its top (joins.py, clouds)
exec(compile(open(f"{FORGE}/crew/passage/vapour.py").read(), "vapour.py", "exec"))
def breakout():
    import glide; n = len(glide.ways("gambit")["in"]); w = lambda F: 150.2 - (n - F) * .4
    def look(t, p, q, g):
        eye = node(t, "ShaderNodeNewGeometry", "Incoming", True) * -1.; ahead = eye.dot(q["sun"]).max(0.) ** 5.
        c = vec(t, *C_("#ffcf96")) * (g["sun"] * (.86 + ahead * 1.5)) + vec(t, *C_("#847de0")) * (g["sky"] * .36) + vec(t, *C_("#5d46a0")) * .36 + vec(t, *C_("#e2a5bd")) * (g["low"] * .1); c = c * (.5 + noise(t, p - q["time"] * .8, 1 / 11., 4, .62) * 1.); return c + vec(t, *C_("#ffe0b0")) * (vp_glow(t, p, "Guide paper plane", 4.5) * .3)
    vapour("out", (w(1), w(420)), look, drift=(1.8, .6, 0.), deep=(w(0), w(34)))
ASK.setdefault("after", []).append(breakout)
finish("gambit")
