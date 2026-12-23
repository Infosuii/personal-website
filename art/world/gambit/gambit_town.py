"""The city below the pass, carved in wood and set on the council's table: every house, bridge and boat of it where it stands (../jane/jane_carve.py), the lake in black lacquer, a mountain in stacked layers and a paper moon.
Its units are the town's own metres; `T` makes three millimetres of each. The camera ends its flight inside it, exactly where Jane's begins (glide.py, sink)."""
import glide, re
from mathutils import kdtree
ON = glide.plans()["WAYS"]["gambit"]["out"]["onto"]; K_ = ON["scale"]; T = bpy.data.objects.new("Town on the table", None); S.collection.objects.link(T); T.location = ON["at"]; T.rotation_euler = (0, 0, math.radians(ON["turn"])); T.scale = (K_,) * 3
D = np.load(f"{FORGE}/crew/jane/out/jane/model.npz"); QUAY, MOUTH, TOWN = (float(D[k]) for k in ("quay", "mouth", "town")); MID, RX, RY = 200., 480., 640.
oval = lambda x, y: np.hypot(np.asarray(x, float) / RX, (np.asarray(y, float) - MID) / RY)
def held(o): o.parent = T; return o
# Where the camera is when the two pictures change over: what stands far away in the real one has to lie in the same direction from there
MEET = int(ON["hold"] * .13); SEEN = glide.ways("jane")["in"][MEET, :3]
def keeps(name, k):
    """What is nine kilometres off in the real picture stands two metres off here, and would grow and sink as we fly in while the real one doesn't. From the moment they change over it goes along with the camera, so that its outline stays the real one's. k: how much nearer it stands."""
    o = bpy.data.objects.new(name, None); S.collection.objects.link(o); o.parent = T; G = glide.ways("gambit")["out"]; n = len(G); a = math.radians(ON["turn"]); R = np.array([(math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1)])
    for j in range(-16, ON["hold"]): E_ = (G[n - ON["hold"] + j, :3] - np.array(ON["at"])) @ R / ON["scale"]; o.location = (E_ - SEEN) * (1 - k) * float(ss(MEET - 32, MEET + 4, j)); o.keyframe_insert("location", frame=330.2 + (n - ON["hold"] + j) * .4)
    return o
def beyond(az, el, far): return SEEN + heading(az, el) * far / math.cos(math.radians(el))

# ---------------------------------------------------------------- surfaces
def carved(t):
    """Waxed wood in three shades, darker for tiles and pale for plaster, red where the real one is painted, gold leaf where a lamp burns."""
    p = node(t, "ShaderNodeTexCoord", "Object", True); n = node(t, "ShaderNodeTexCoord", "Normal", True).split()[2]; r = rnd(t); own = attr(t, "own", out="Fac"); c = attr(t, "tint"); a, b, d = c.split(); L = a * .3 + b * .6 + d * .1; s = r * 71. + own * 9.
    x, y, z = p.split(); w = noise(t, vec(t, x * .05 + s, y * .05, z * .05), 1., 3, .6); g = noise(t, vec(t, x * .16 + s, y * 2.1 + w * 3., z * 2.1), 1., 4, .62); f = noise(t, vec(t, x * .9 + s, y * 9., z * 9.), 1., 3, .7); ring_ = ((y * .9 + z * .7 + w * 7. + s) * 1.35).fract(); late = smooth(t, .5, .95, ring_) * (1. - smooth(t, .95, 1., ring_))
    h_ = (r * 7.3).fract(); dark = mix(t, smooth(t, .3, .75, r), mix(t, h_, (.075, .034, .017), (.2, .078, .034)), mix(t, h_, (.27, .135, .058), (.4, .225, .1))); mid, pale = mix(t, h_, (.3, .15, .065), (.46, .27, .12)), mix(t, (r * 3.7).fract(), (.62, .42, .22), (.8, .6, .36))
    q = mix(t, smooth(t, .012, .075, L), dark, mid); q = mix(t, smooth(t, .12, .34, L), q, pale); red = smooth(t, 2.2, 4.2, a / (b.max(d) + .004)) * smooth(t, .05, .14, a); q = mix(t, red, q, (.42, .045, .022)); q = q * (.6 + .62 * g) * (1. - late * .3) * (.86 + .28 * f) * (.78 + .5 * own)
    gold = smooth(t, .25, .7, attr(t, "glow", out="Fac")); q = mix(t, gold, q, (1., .62, .2)); return pbr(t, q, mix(t, gold, .5 - .14 * g, .26), (g * .05 + f * .012 - late * .016) * K_, metal=gold, coat=.16 * (1. - gold), spec=.42, emit=q * (.05 + gold * .42))
def floor_(t):
    """Pale cypress in wide boards, their joints running with the canal, polished by many hands."""
    p = node(t, "ShaderNodeTexCoord", "Object", True); x, y, z = p.split(); n = (x / 62.).fract(); b = (x / 62.) - n; s = (b * .6180339).fract() * 90.; w = noise(t, vec(t, x * .012 + s, y * .006, 0.), 1., 4, .55); lines = (((x * .05 + w * 5.) + s) * 2.6).fract(); late = smooth(t, .45, .95, lines) * (1. - smooth(t, .95, 1., lines)); f = noise(t, vec(t, x * 1.4, y * .06 + s, z), 1., 4, .7); seam = 1. - smooth(t, 0., .012, n.min(1. - n))
    c = mix(t, (b * .37).fract(), (.5, .3, .13), (.62, .4, .2)) * (.72 + .5 * f) * (1. - late * .26) * (1. - seam * .8); return pbr(t, c, .42 - .1 * f, (f * .3 - late * .12 - seam * 1.5) * K_, coat=.2, spec=.45, emit=c * .045)
def layers_(t):
    """Boards glued on top of each other and cut along the contours: light and dark by turns, snow in mother-of-pearl."""
    p = node(t, "ShaderNodeTexCoord", "Object", True); x, y, z = p.split(); k = attr(t, "step", out="Fac"); snow = attr(t, "white", out="Fac"); odd = (k * .5).fract() * 2.; s = (k * .6180339).fract() * 50.; w = noise(t, vec(t, x * .02 + s, y * .02, 0.), 1., 4, .6); lines = ((x * .09 + w * 6. + s) * 2.4).fract(); late = smooth(t, .4, .95, lines) * (1. - smooth(t, .95, 1., lines)); f = noise(t, vec(t, x * .9 + s, y * .08, z * .6), 1., 4, .7)
    c = mix(t, smooth(t, .4, .6, odd), (.15, .072, .035), (.33, .17, .078)); u, v = (x + (y * .021).sin() * 9.) / 17.5, (y + (x * .017).sin() * 14.) / 41.; row = u - u.fract(); v = v + (row * .6180339).fract(); cell = ((row * 12.9898 + (v - v.fract()) * 78.233).sin() * 43758.5453).fract(); joint = 1. - smooth(t, .02, .05, u.fract().min(1. - u.fract()).min((v.fract()).min(1. - v.fract()) * 2.4)); field = smooth(t, .5, .6, attr(t, "field", out="Fac")); wood_ = mix(t, smooth(t, .3, .36, cell), mix(t, smooth(t, .66, .7, cell), (.36, .2, .085), (.62, .42, .2)), (.2, .19, .075))
    c = mix(t, field, c, wood_ * (1. - joint * .75)) * (.66 + .6 * f) * (1. - late * .28); pearl = mix(t, noise(t, p, .05, 4, .7), (.62, .72, .86), (1., .86, .8)); sixth = (1. - smooth(t, .04, .1, ((k + .02) * (1. / 6.)).fract())) * (1. - snow) * (1. - field); c = mix(t, sixth, mix(t, snow, c, pearl), (.95, .58, .18)); return pbr(t, c, mix(t, sixth, mix(t, snow, .46 + .22 * field, .2), .3), (f * .3 - late * .12) * K_, metal=sixth * .9, coat=(.15 + .5 * snow) * (1. - field), spec=.45 - .25 * field, emit=c * (.05 + .12 * snow + .05 * sixth))          # every sixth board is gilded, like the thick lines of a map
def leaf_(t):
    """Gold leaf laid in squares, each a little different, with the fine line where two overlap."""
    p = node(t, "ShaderNodeTexCoord", "Object", True); x, y, z = p.split(); u, v = (x * .93 - y * .36) / 6.2, z / 6.2; a, b = u - u.fract(), v - v.fract(); r = ((a * 12.9898 + b * 78.233).sin() * 43758.5453).fract(); lap = 1. - smooth(t, .015, .06, u.fract().min(v.fract())); f = noise(t, p, .5, 5, .7); c = mix(t, r, (.92, .56, .17), (1., .72, .3)) * (.8 + .4 * f) * (1. + .25 * lap); return pbr(t, c, .27 + .16 * r + .1 * f, (f * .1 + lap * .12) * K_, metal=1., spec=.5, emit=c * .14)
def urushi(t):
    """Black lacquer polished like water, with a current drawn in gold dust."""
    p = node(t, "ShaderNodeTexCoord", "Object", True); x, y, z = p.split(); w = noise(t, vec(t, x * .008, y * .003, 0.), 1., 4, .5); lines = ((w * 26. + x * .012).fract() - .5).abs(); on = smooth(t, .42, .6, noise(t, vec(t, x * .01 + 7., y * .0035, 0.), 1., 3, .5)); dust = noise(t, p, 1.6, 2, .8); g = (1. - smooth(t, .03, .075, lines)) * on * smooth(t, .3, .55, dust)
    return pbr(t, mix(t, g, (.006, .006, .011), (1., .6, .2)), mix(t, g, .07, .32), g * .4 * K_, metal=g, coat=1., spec=.6, emit=vec(t, .3, .17, .05) * g)
def moonpaper(t):
    """The same seas as the moon over the real town, painted on thick paper with the sun behind it."""
    p = attr(t, "face", out="Vector"); x, y, _ = p.split(); rr = (x * x + y * y) ** .5; p = vec(t, x, y, 3.7); w = noise(t, p, 1.6, 4, .6, 1); n1, n2 = noise(t, p + (w - .5) * .55, 1.35, 6, .56), noise(t, p + (w - .5) * .3, 5.2, 6, .66); sea = smooth(t, .49, .6, n1) * (.75 + .5 * n2); pit = cellular(t, p + (w - .5) * .1, 5.5); ray = (1. - smooth(t, .03, .12, pit)) * .22
    c = mix(t, (sea * .62).sat(), (1.25, .97, .7), (.82, .55, .43)) * (.8 + .4 * n2) + vec(t, ray, ray * .9, ray * .75); fibre = noise(t, vec(t, x * 9., y * 60., 0.), 1., 4, .7); edge = smooth(t, .955, .97, rr); c = c * c * (1.05, .88, .66); return pbr(t, mix(t, edge, c * .3, (1., .62, .2)), mix(t, edge, .85, .25), fibre * .0006, metal=edge, emit=c * (1. - edge) * (.52 + .2 * fibre) * (1. - .25 * rr ** 4.))
WOOD, BOARD, LAYERS, LACQ_, MOONP, LEAF_ = (material(n, f) for n, f in (("Carved wood", carved), ("Cypress boards", floor_), ("Stacked layers", layers_), ("Lacquer lake", urushi), ("Paper moon", moonpaper), ("Gold leaf clouds", leaf_)))

# ---------------------------------------------------------------- the board
def board():
    a = np.linspace(0, math.tau, 241); r = np.array([0., .3, .6, .85, 1.]); held(skin("Lacquer lake", np.stack([np.outer(r, np.cos(a)) * RX, np.outer(r, np.sin(a)) * RY + MID, np.zeros((5, 241))], -1), LACQ_, flip=False))
    k = Works(31); k.turned([(478, -1.5), (482, 3), (487, 5.4), (493, 5.4), (498, 2.4), (499.5, -3), (497, -9), (488, -13), (470, -14)], (0, MID, 0), "#271418", 240, sy=RY / RX, kind="lacquer"); held(k.done("Rim of the lacquer tray")); g = Works(32)
    for rad, z, w in ((484.4, 5., 1.1), (495.6, 4.4, .8), (479.6, .6, .7)): g.path(np.column_stack([np.cos(a) * rad, np.sin(a) * rad * RY / RX + MID, np.full(241, z)]), w, GOLD, 6, kind="gilt")
    held(g.done("Gilded lines"))
    # the ground on either side of the canal, its bank cut straight down to the water
    for e, side in ((-1, D["left"]), (1, D["right"])):
        u = np.array([0., 0., .8, 3., 12., 40., 80., 120., 160., 207.]); x = side[:, :1] + e * u[None]; y = np.repeat(side[:, 1:], len(u), 1); z = np.where(np.arange(len(u)) == 0, -1.2, QUAY + 0 * x); k_ = np.maximum(oval(x, y) / .982, 1.); x, y = x / k_, MID + (y - MID) / k_; P = np.stack([x, y, z], -1); end = P[-1:].copy(); end[..., 2] = -1.2; P = np.concatenate([P, end]); held(skin(f"Boards{e}", P, BOARD, flip=e < 0, smooth_=False))
def steps(name, x, y, z, high, white, mat):
    """A height cut into level boards of the same thickness."""
    k = np.floor(z / high); f = z / high - k; s = (k + ss(.86, 1., f)) * high; held(skin(name, np.stack([x, y, s], -1), mat, {"step": k + (f > .93), "white": white, "field": ((s > .1) & (s < high * 1.4)) * float(name == "Country")}, smooth_=False))
def country():
    """Hills, paddies and shore round the town."""
    n = 4 if QUICK else 2; x, y = np.meshgrid(np.arange(-430, 431, n), np.arange(-420, 560, n), indexing="ij"); gx, gy = D["land_x"], D["land_y"]
    def at(A): i, j = np.clip((x - gx[0]) / 4., 0, len(gx) - 1.001), np.clip((y - gy[0]) / 4., 0, len(gy) - 1.001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b; return A[b, a] * (1 - u) * (1 - v) + A[b, a + 1] * u * (1 - v) + A[b + 1, a] * (1 - u) * v + A[b + 1, a + 1] * u * v
    h, edge = at(D["land"]), at(D["edge"]); h = np.where(h > .2, h + 1.7, h); h = np.where((edge < 200) | (oval(x, y) > .975) | (y > 470), -4., h); steps("Country", x, y, h, 3.2, np.zeros_like(h), LAYERS)
board(); country()

# ---------------------------------------------------------------- everything the real town is built of
with bpy.data.libraries.load(f"{FORGE}/crew/jane/out/jane/model.blend", link=False) as (there, here): here.meshes = list(there.meshes)
SHAPES = {m.name[5:]: m for m in here.meshes}
for m in SHAPES.values(): m.materials.clear(); m.materials.append(WOOD); m.polygons.foreach_set("material_index", np.zeros(len(m.polygons), "i4"))
house = collection("Carved houses")
for n in sorted(k for k in SHAPES if re.fullmatch(r"H\d\d", k)): house.objects.link(bpy.data.objects.new("carved " + n, SHAPES[n]))
Q = D["houses"]; Q = Q[oval(Q[:, 0], Q[:, 1]) < .95]; held(stand("Carved town", Q[:, :3], house, yaw=Q[:, 3], size=Q[:, 5], kind=Q[:, 4].astype(int)))
for n, m in zip(D["names"], D["at"]):
    if n in SHAPES and oval(m[0, 3], m[1, 3]) < .95: o = held(bpy.data.objects.new("Carved " + str(n), SHAPES[str(n)])); S.collection.objects.link(o); o.matrix_basis = Matrix([*m.tolist(), (0, 0, 0, 1)])
def leaves_():
    """Trees as a carver makes them: pads for a pine, tiers for a cedar, one drooping crown for a willow."""
    col = collection("Carved trees"); r = np.random.default_rng(3); green = lambda: np.array(C_("#5a6b34")) * r.uniform(.75, 1.2)
    for i in range(3):
        k = Works(60 + i); a = np.cumsum(r.uniform(-.9, .9, 6)); k.path(np.column_stack([np.sin(a) * .8, np.cos(a) * .8, np.linspace(-.5, 9.5, 6)]), .55, "#4a2c1a", 7, r1=.25, kind="wood")
        for j in range(9): q = r.uniform(0, math.tau); h = 4. + j * .95; w = (5.2 - j * .42) * r.uniform(.75, 1.1); k.blob((math.cos(q) * w * .52, math.sin(q) * w * .52, h), (w * 1.25, w * 1.05, 1.7), green(), q, kind="wood")
        k.done(f"0{i} pine", col, WOOD)
    for i in range(2):
        k = Works(70 + i); k.pole((0, 0, -1), (0, 0, 12), 1., "#4a2c1a", .8, 8, kind="wood")
        for j in range(10): z = 6 + j * 5.4; w = 11.5 * (1 - j / 10.6); k.turned([(0, z - .5), (w, z - 1.6), (w * .96, z - .4), (w * .3, z + 6.4), (0, z + 6.6)], (0, 0, 0), green() * .8, 14, kind="wood")
        k.done(f"1{i} cedar", col, WOOD)
    k = Works(80); k.path([(0, 0, -.5), (.4, .1, 2.6), (.1, -.2, 5), (0, 0, 7.4)], .5, "#4a2c1a", 8, r1=.26, kind="wood"); u = np.linspace(0, 1, 12)
    for j in range(46):          # curled shavings, hung from the crown
        q = r.uniform(0, math.tau); reach = r.uniform(1.6, 4.6); top = r.uniform(6.6, 8.6); low = r.uniform(1.4, 3.8); w = r.uniform(.24, .4); d, e = np.array((math.cos(q), math.sin(q), 0)), np.array((-math.sin(q), math.cos(q), 0)); out = reach * np.sin(np.minimum(u * 1.5, 1) * math.pi / 2); z = top + 1.1 * np.sin(np.minimum(u * 2.4, 1) * math.pi) * (1 - u) - (top - low) * np.maximum(u - .22, 0) ** 1.25 / .78 ** 1.25; m_ = d * out[:, None] + UP * z[:, None] + e * (np.sin(u * 7 + q) * .22)[:, None]; side = (e * w)[None] * (1 - .55 * u)[:, None]; k.sheet(np.stack([m_ - side, m_ + side], 1), np.array(C_("#9aa24a")) * r.uniform(.8, 1.25), kind="wood")
    k.done("20 willow", col, WOOD); return col
TREES_ = leaves_(); r_ = np.random.default_rng(9)
P = D["trees"]; P = P[oval(P[:, 0], P[:, 1]) < .94]; held(stand("Carved pines", P[:, :3], TREES_, yaw=r_.uniform(0, 6.28, len(P)), size=P[:, 3], kind=np.where(P[:, 4] > .5, 3 + np.arange(len(P)) % 2, np.arange(len(P)) % 3)))
P = D["willows"]; held(stand("Carved willows", P[:, :3], TREES_, yaw=r_.uniform(0, 6.28, len(P)), size=P[:, 3], kind=np.full(len(P), 5)))
bead = collection("Gold beads"); k = Works(5); k.box((0, 0, .35), (.62, .62, .7), "#ffcf73", kind="gilt"); k.done("Bead", bead); P = D["lights"]; P = P[oval(P[:, 0], P[:, 1]) < .95]; held(stand("Gold lanterns", P, bead, yaw=r_.uniform(0, 6.28, len(P)), size=r_.uniform(.85, 1.25, len(P))))

# ---------------------------------------------------------------- the mountain and the moon
def mountain():
    """The real mountain's own relief (../jane/jane.py, Volcano), every point of it drawn towards the eye along the line of sight, so that from there it hides the real one line for line. It is shallower than the real one, and past its shore it comes down to the lacquer in terraces."""
    q = np.load(f"{FORGE}/data/relief/volcano.npz")["z"]; n, m = q.shape; az, k, flat = float(D["moon"][3]), .07, .25; C = heading(az, 0) * 9000; f_ = np.radians(np.linspace(az - 50, az + 50, 440 if QUICK else 1500)); F_, near = np.meshgrid(f_, np.linspace(438., 690., 126 if QUICK else 500)); R_ = np.clip(9000 + (near / k - 9000) / flat, 2600., 12600.)
    a, b = (SEEN[0] + R_ * np.sin(F_) - C[0]) / 1500, (SEEN[1] + R_ * np.cos(F_) - C[1]) / 1500; u, v = (a / 10.4 + .5) * (m - 1), (b / (10.4 * n / m) + .5) * (n - 1); there = (u >= 0) & (u < m - 1) & (v >= 0) & (v < n - 1); u, v = np.clip(u, 0, m - 1.001), np.clip(v, 0, n - 1.001); i0, j0 = u.astype(int), v.astype(int); u, v = u - i0, v - j0
    tall = np.where(there, (q[j0, i0] * (1 - u) + q[j0, i0 + 1] * u) * (1 - v) + (q[j0 + 1, i0] * (1 - u) + q[j0 + 1, i0 + 1] * u) * v, 0); x, y = SEEN[0] + near * np.sin(F_), SEEN[1] + near * np.cos(F_); up = (-80 + tall * 2250 - SEEN[2]) / R_; z = SEEN[2] + up * near
    # in front of the ridge it goes down to the lake in terraces, behind it steeply, and both ends sink before they reach the rim
    top = near[np.argmax(np.where(tall > .01, up, -1), 0), np.arange(len(f_))]; top = glide.iron(top, 21 if QUICK else 75, 3)[None]; off = np.degrees(F_) - az; down = np.maximum.reduce([ss(28., 110., top - near) ** .9, ss(16., 60., near - top), ss(-33., -46., off), ss(25., 41., off), ss(.84, .95, oval(x, y))])
    z = z * (1 - down) - 34. * down; high = 2.4; snow = ss(.55, .68, tall + .05 * fbm2(x * .06, y * .06, 4, 12)); steps("Layered mountain", x, y, z + high * .5, high, snow, LAYERS); o = bpy.data.objects["Layered mountain"]; o.visible_shadow = False; o.parent = keeps("Mountain keeps its place", k)
    # clouds cut from board, as on folding screens. They lie on the slope where haze hides the real mountain's foot
    rows_ = near[:, 0]; r_ = np.random.default_rng(77)
    def on_slope(f, h): i = int(np.clip(np.searchsorted(f_, f), 0, len(f_) - 1)); c_ = z[:, i]; j_ = np.argmax(c_ > h) if (c_ > h).any() else np.argmax(c_); return rows_[j_]
    n_ = 0
    for off_, low, many, long_ in ((-38, 6, 4, 190), (-30, 44, 3, 150), (-21, 5, 3, 170), (-13, 32, 4, 190), (-4, 6, 3, 180), (3, 50, 2, 120), (8, 24, 4, 180), (17, 5, 3, 170), (21, 40, 3, 130), (28, 16, 3, 110)):
        slide = 0.
        for i_ in range(many):
            h = 5.2; L_ = long_ * (1. - .17 * i_) * r_.uniform(.62, 1.) * .5; slide += r_.normal(0, .17) * long_; zc = low + i_ * h * 1.86; dist = np.median([on_slope(math.radians(az + off_) + (slide + q_ * L_) / 550., zc) for q_ in (-.8, 0, .8)]) - 5. - 1.2 * (i_ % 2); u_ = np.linspace(-1, 1, 41); u_ = np.sign(u_) * (1 - (1 - np.abs(u_)) ** 1.7); half_ = h * np.sqrt(np.clip(1 - np.clip((np.abs(u_) * L_ - (L_ - h)) / h, 0, 1) ** 2, 0, 1)) + .02; a_ = math.radians(az + off_) + (slide + u_ * L_) / dist
            ring = [(0., -1., 9.), (0., -1., .6), (.0, -.86, 0.), (0., .86, 0.), (0., 1., .6), (0., 1., 9.)]; P_ = np.stack([np.stack([SEEN[0] + (dist + b_) * np.sin(a_), SEEN[1] + (dist + b_) * np.cos(a_), zc + e_ * half_], -1) for _, e_, b_ in ring]); o_ = skin(f"Gold cloud {n_}", P_, LEAF_, smooth_=False); o_.parent = o.parent; o_.visible_shadow = False; n_ += 1
    see = z > 1; said("the wooden mountain", "x", np.round([x[see].min(), x[see].max()]).tolist(), "y", np.round([y[see].min(), y[see].max()]).tolist(), "summit", round(float(z.max()), 1))
def moonrise():
    az, el, rad = D["moon"][:3]; far = 770.; c = beyond(az, el, far); R = rad * far / math.cos(math.radians(el)); f = (SEEN - c) / np.linalg.norm(SEEN - c); right = np.cross(UP, f); right /= np.linalg.norm(right); up = np.cross(f, right); a = np.linspace(0, math.tau, 145); q = np.r_[0., np.linspace(.2, 1., 9)]
    face = np.stack([-np.outer(q, np.cos(a)), np.outer(q, np.sin(a)), 0 * np.outer(q, a)], -1); P = c + (face[..., :1] * -right + face[..., 1:2] * up) * R; far_ = keeps("Moon keeps its place", 0.); o = skin("Paper moon", P, MOONP, {"face": face}); o.parent = far_; o.visible_shadow = False
    k = Works(41); k.path(c + (np.cos(a)[:, None] * right + np.sin(a)[:, None] * up) * R * 1.008, 2.6, GOLD, 8, kind="gilt"); foot = c - up * R
    k.pole((c[0], c[1], 0), foot + up * 4, 3.4, "#271418", 2.6, 10, kind="lacquer")
    for s, w, z in ((0, 62, 5), (-44, 44, 3.5), (46, 40, 3.5), (-14, 40, 13), (22, 34, 12)): k.blob(c * (1, 1, 0) + right * s + UP * z + f * 5, (w, 13, 13 if z > 5 else 10), GOLD, math.atan2(right[1], right[0]), kind="gilt")
    o = k.done("Gilded ring and clouds"); o.parent = far_; o.visible_shadow = False
mountain(); moonrise()
l_ = spot("Lamp for the makers", tuple(np.array(ON["at"]) + (-1.5, -2.6, 2.6)), tuple(np.array(ON["at"]) + (-.1, .4, 0)), 125., "#ffd2a0", 1.3); l_.visible_camera = l_.visible_glossy = False
cam.data.clip_start = .004
said("the town on the table", len(Q), "houses", len(D["trees"]), "trees", len(P), "lanterns")
