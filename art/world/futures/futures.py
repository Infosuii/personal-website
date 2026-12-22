"""Futures Trading: ninety stones under the aurora. NOTES.md holds the plan."""
REGION = "futures"; WIND = (.94, .34, 0.); import os, sys
FORGE = os.environ["FORGE"]; sys.path.insert(0, FORGE)
__file__ = FORGE + "/forge.py"; exec(compile(open(FORGE + "/forge.py").read(), "forge.py", "exec"))
QUICK = "QUICK" in os.environ or "--quick" in args
for part in ("stones", "land", "gate"): exec(compile(open(f"{SHOP}/futures_{part}.py").read(), f"futures_{part}.py", "exec"), globals())
weather(snow=.8, moss=.05); said("kit")

# ================================================================ light
light((-9, 3), "#8ff0cf", .5, "#070b24", "#2c2a66", "#8a4a86", above="#20285e", below="#0d1132", fog="#23265a", mist=(.00016, .011, 0.), cloud=(.3, .5, 0.), exposure=1.15, stars=.8, shape=(1.6, 2.4, .7))
sun.rotation_quaternion = Vector(heading(46, 38)).to_track_quat("Z", "Y"); sun.data.angle = math.radians(16); sun.data.energy = .62; sun.data.color = (.36, 1., .72)
pink = bpy.data.objects.new("Afterglow", bpy.data.lights.new("Afterglow", "SUN")); S.collection.objects.link(pink); pink.data.energy = .3; pink.data.color = (1., .36, .62); pink.data.angle = math.radians(20); pink.rotation_mode = "QUATERNION"; pink.rotation_quaternion = Vector(heading(-52, 16)).to_track_quat("Z", "Y")
for name, path in dict(Main=[(-24, 7, .0, .2), (-15, 8.5, .22, .28), (-6, 11, .45, .34), (3, 11, .7, .4), (10, 9.5, 1., .44), (17, 9, 1.5, .5), (24, 10.5, 2., .56), (30, 13.5, 1.9, .56), (32, 17.5, 1.6, .5), (27, 20.5, 1.4, .5), (18, 20.5, 1.2, .5), (10, 18.5, 1., .46), (4, 19, .8, .44), (1, 22, .7, .44), (6, 26, .8, .4), (16, 28, .8, .4), (30, 30, .5, .4)], Back=[(-44, 6, .0, .2), (-30, 7, .1, .3), (-14, 6, .16, .3), (2, 7, .25, .32), (16, 6, .3, .36), (28, 7, .3, .36), (44, 9, .2, .3)]).items(): curtain(name, path)

# ================================================================ land
L = Land((-330, 250, -200, 420), 2.5 if QUICK else 1.25, ground); said("ground", L.Z.shape); alp = material("Alp", alp_()); snow = material("Snow", snow_()); L.build("Bowl", alp)
giant = mass("Volcano", "volcano", (-1180, 8300, -170), 1850, 2550, material("Giant", giant_())); g = giant.data; V = np.empty(len(g.vertices) * 3, 'f4'); g.vertices.foreach_get('co', V); V = V.reshape(-1, 3); e = V[:, 2].max() - 330; V[:, 2] = np.where(V[:, 2] > e, e + (V[:, 2] - e) * .42, V[:, 2]); g.vertices.foreach_set('co', V.ravel()); far = far_land("Ranges", material("Range", range_()), *((560, 190) if QUICK else (1300, 420)))
for o in (giant, far): o.visible_shadow = False
said("mountains")

# the lake: clear ice, and thin drifts that lie along the wind
def drift(x, y): a, b = wind2(x, y); return .2 * ss(.02, .5, fbm2(a / 24, b / 6.5, 4, 31) * .8 + fbm2(a / 6, b / 1.9, 4, 35) * .32 - .2 + .6 * ss(-2.2, -.4, L.at(x, y))) - .035
for name, box, step in (("Near", (-60, 44, 4, 74), .6 if QUICK else .3), ("Far", (-250, 130, -60, 260), 2.4 if QUICK else 1.2)):
    D = Land(box, step, drift); near = name == "Near"; hole = (D.X > -60) & (D.X < 44) & (D.Y > 4) & (D.Y < 74); D.Z = np.where(hole & (not near), -1.5, D.Z); D.build(name + " drifts", snow)
    I = Land(box, step * 2, lambda x, y: 0 * x); I.build(name + " ice", bpy.data.materials.get("Ice") or material("Ice", ice_()), {"dust": ss(-.05, .02, drift(I.X, I.Y)) * .75}, None if near else ~((I.X > -59) & (I.X < 43) & (I.Y > 5) & (I.Y < 73)))
said("lake")

# ================================================================ the ninety
def ranks(n=90, p=3.5, face=.72, wr=(.37, .2)):
    """Where every stone stands: ranked by height, turned to the lake, each as close to the next as its girth allows."""
    C = bend_(ROW, 1400); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C[:, :2], axis=0), axis=1))]; t = np.arange(n) / (n - 1); h = 2 + 28 * t ** p; w = h * (wr[0] + (wr[1] - wr[0]) * t ** .5) * np.random.default_rng(4).uniform(.88, 1.12, n); th = w * .6; s = t * l[-1]; air_ = 1.06 + .5 * ss(.9, 1., t)
    for _ in range(40): P = np.stack([np.interp(s, l, C[:, k]) for k in range(3)], 1); d = np.stack([np.interp(np.clip(s + 1, 0, l[-1]), l, C[:, k]) - np.interp(np.clip(s - 1, 0, l[-1]), l, C[:, k]) for k in range(2)], 1); d /= np.linalg.norm(d, axis=1)[:, None]; f = -P[:, :2] / np.linalg.norm(P[:, :2], axis=1)[:, None] * face + np.stack([d[:, 1], -d[:, 0]], 1) * (1 - face); f /= np.linalg.norm(f, axis=1)[:, None]; c = np.abs((f * d).sum(1)); need = (w * np.sqrt(1 - c * c) + th * c) * air_; q = np.r_[need[0] / 2, need[0] / 2 + np.cumsum((need[1:] + need[:-1]) / 2)]; s = q * l[-1] / (q[-1] + need[-1] / 2)
    said(f"stones need {q[-1] + need[-1] / 2:.0f} m of {l[-1]:.0f}"); return P, f, h, w, th
SP, SF, SH, SW, ST = ranks(); rank = 90 - np.arange(90); pick = np.r_[0, 1 + np.random.default_rng(12).permutation(len(GOODS) - 1)][:90]; goods, order = [GOODS[pick[(k - 1) % len(pick)]] for k in rank], [nth(int(k)) for k in rank]; im, at, n_ = inkwell(goods + order); slate = material("Slate", slate_(im)); said("words", len(INK), "characters")
ropes, papers = Works(1), Papers(); base = .35 + 9 * (SH / 30) ** 2.2; peak = 5 + 11 * (SH / 30)
for i in range(90):
    r = np.random.default_rng(100 + i); h, w, big = SH[i], SW[i], SH[i] / 30; nu, nv = (90, 150) if QUICK else (int(100 + 90 * big), int(170 + 230 * big)); P, face, fx, fz = block(w, ST[i], h, r, nu, nv, taper=r.uniform(.26, .5), lean=(r.normal(0, .035), r.normal(0, .02)), top=(1, 1, -.1, .9) if i == 89 else None); a, b = goods[i], order[i]; tall = min(w * .8, h * .42 / len(a)); wide = min(w * .66, tall * 1.02); small = wide * .36; top = h * .4 + tall * len(a) * .62; P, U = carve(P, face, [(a, top, wide, tall), (b, top - tall * len(a) - small * .5, small, small * 1.12)], (at, n_), w * .035); yaw = math.atan2(SF[i, 0], -SF[i, 1]); at_ = np.array((*SP[i, :2], float(L.at(*SP[i, :2])) - .1 - .02 * h)); q = P[..., 2] * 0; O = turn2(P, yaw) + at_
    skin(f"Stone {i}", O, slate, {"cav": np.clip(.5 + ((P - blur(P, 4)) * outward(P)).sum(-1) / w * 9, 0, 1), "face": face, "ink": U, "when": q + 99, "base": q + base[i], "peak": q + peak[i]}, True); skin(f"Hat {i}", hat(O, .15 * w + .06, r), snow, {"cav": q + .5}, True)
    R = w * .03 + .012; line, out, q = girth(O, at_[2] + h * .84, R * .8, w * .08); twine(ropes, line, R, closed=True, m=6); F = np.flatnonzero(np.abs(q) < .16)
    for m in np.linspace(F[0], F[-1], 4).astype(int): papers.zigzag(line[m] + out[m] * R, np.cross(UP, -out[m]), out[m], w * .12, w * .3, r)
    for m in np.linspace(F[0], F[-1], 7).astype(int)[1::2]: papers.tassel(line[m] + out[m] * R, np.cross(UP, -out[m]), out[m], w * .05, w * .22, r)
    f = np.array((*SF[i], 0.)); spot(f"Gold {i}", O[:nv, :].mean((0, 1)) + f * (ST[i] * .62 + .1), O[:nv, :].mean((0, 1)) + f * h - UP * h * .55, base[i] * wide * tall * len(a) * 9, "#ff9a35", wide, tall=tall * len(a)).visible_glossy = False
# ================================================================ gate, lanterns, tablets
YAW = math.radians(-72); G_ = np.array((12.65, 11.5, .55)); _, place, X, R_ = gate("Gate", 12., 11.6, G_, YAW, papers); footings(place, X, R_)
WAY = bend_(np.array([(8.6, 18.4, 0), (6.2, 18.7, 0), (3.5, 19.5, 0), (.8, 21, 0), (-1.8, 23.3, 0), (-3.9, 26.8, 0), (-5.4, 31.4, 0), (-6.5, 37.4, 0), (-7.8, 44.4, 0), (-9.8, 52.4, 0), (-12.4, 60.4, 0)], float), 400); l_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(WAY, axis=0), axis=1))]; q = np.linspace(0, l_[-1], 20); DAYS = np.column_stack([np.interp(q, l_, WAY[:, i]) for i in range(3)]); DAYS[:, 2] = np.maximum(drift(DAYS[:, 0], DAYS[:, 1]), 0) - .02
lan = collection("snow lanterns"); [snowlantern(f"Lantern {i}", lan, i + 1) for i in range(3)]; stand("Twenty days", DAYS, lan, kind=np.arange(20) % 3, size=np.random.default_rng(3).uniform(.94, 1.06, 20), seed=2)
for i, p in enumerate(DAYS): glowball(f"Day {i}", p + (0, 0, .82), 30, "#ff9438", .1).visible_glossy = False
tablet("Profile", "stealth-profile.webp", (5.93, 24, -.1), -.17, 6.8, 5, (0, -1, .1, .7)); tablet("Validation", "stealth-validation.webp", (15.8, 32, -.1), -.4, 5.9, 8, (1, 1, .25, .8)); said("gate")
ropes.done("Stone ropes"); papers.done("Papers"); said("stones")
look((0, 0, 5), (0, 100, 5 + 100 * math.tan(math.radians(opt("--pitch", 3.)))), opt("--lens", 25.5)); finish("futures")
