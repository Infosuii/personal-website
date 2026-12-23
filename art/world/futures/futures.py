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
pink = bpy.data.objects.new("Afterglow", bpy.data.lights.new("Afterglow", "SUN")); S.collection.objects.link(pink); pink.data.energy = .12; pink.data.color = (1., .36, .62); pink.data.angle = math.radians(20); pink.rotation_mode = "QUATERNION"; pink.rotation_quaternion = Vector(heading(-52, 16)).to_track_quat("Z", "Y")
for name, path in dict(
    Main=[(-43,8,.02,.45),(-27,10,.10,.52),(-15,12,.35,.52),(-5,9,.55,.55),
          (4,8.5,.8,.55),(12,10,1.,.62),(17,14,1.15,.68),(20,15.3,1.25,.65),
          (19,13.9,.85,.55),(23,14.7,1.36,.65),(25,17,1.5,.72),
          (30,14.5,1.6,.74),(35,13,1.0,.65),(43,15,.35,.54),(55,16,0.,.42)],
    Back=[(-52,13,0.,.4),(-36,16,.1,.55),(-20,15,.17,.65),(-4,19,.25,.63),
          (10,17,.32,.6),(18,18,.56,.55),(25,22,.36,.55),(40,21,.08,.4),(54,24,0.,.3)]
).items():
    curtain(name, path, high=.47 if name == "Main" else .32, over=(19,82))


# ================================================================ land
L = Land((-330, 250, -200, 420), 2.5 if QUICK else 1.25, ground); said("ground", L.Z.shape); alp = material("Alp", alp_()); snow = material("Snow", snow_()); L.build("Bowl", alp)
giant = volcano("Volcano", material("Giant", giant_())); far = far_land("Ranges", material("Range", range_()), *((560, 190) if QUICK else (1300, 420)))
for o in (giant, far): o.visible_shadow = False
veils("High valley cloud", [((-740,4800,980),2700,540,.48), ((-515,3940,695),2600,370,.43)],
      bare("Blue distance",veil_("#4c5192","#8874ac",scale=5.,drift=4.)))
said("mountains")

# the lake: clear ice, and thin drifts that lie along the wind
def drift(x,y):
    a,b = wind2(x,y)
    comb = fbm2(a/8,b/.88,4,35)
    dust = fbm2(a/23,b/5.8,4,31)*.62 + comb*.49 + fbm2(a/2.7,b/.34,3,32)*.16
    return .135*ss(.015,.48,dust-.235+.59*ss(-2.2,-.4,L.at(x,y)))-.032
def wide_drift(x,y):
    """From above: long tongues of snow, a few broad and many thin, that wander as the wind does. By the lanterns it becomes the fine drift."""
    a,b = wind2(x,y)
    b = b + 11*fbm2(x/85,y/85,3,77)
    t = fbm2(a/70,b/17,4,31)*.8 + fbm2(a/33,b/4.3,4,35)*.5 + fbm2(a/12,b/1.7,3,32)*.17
    far = .135*ss(.0,.6,t-.3+.74*ss(-2.6,-.3,L.at(x,y)+.9*fbm2(x/19,y/19,3,12)))-.032
    out = np.hypot(np.maximum(np.maximum(-57.4-x,x-41.4),0), np.maximum(np.maximum(6.6-y,y-71.4),0))
    m = ss(17,1,out)
    return far*(1-m) + drift(x,y)*m
for name, box, step in (("Near", (-60, 44, 4, 74), .4 if QUICK else .18), ("Far", (-250, 130, -150, 260), 2.4 if QUICK else .48)):
    near = name == "Near"; lie = drift if near else wide_drift; D = Land(box, step, lie); hole = (D.X > -57.4) & (D.X < 41.4) & (D.Y > 6.6) & (D.Y < 71.4); D.Z = np.where(hole & (not near), -1.5, D.Z); D.build(name + " drifts", snow)
    I = Land(box, step * 2, lambda x, y: 0 * x - (0. if near else .02)); I.build(name + " ice", bpy.data.materials.get("Ice") or material("Ice", ice_()), {"dust": np.maximum(ss(-.05, .02, lie(I.X, I.Y)) * .75, .5 * ss(-2.4, -.5, L.at(I.X, I.Y) + 1.1 * fbm2(I.X / 9, I.Y / 9, 3, 13)))}, None if near else ~((I.X > -54) & (I.X < 38) & (I.Y > 10) & (I.Y < 68)))
bank = wind_bank(L)
said("lake")

# ================================================================ the ninety
def ranks(n=90, p=3.5, face=.72, wr=(.205, .143)):
    """Where every stone stands: ranked by height, turned to the lake, each as close to the next as its girth allows."""
    C = bend_(ROW, 1400); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C[:, :2], axis=0), axis=1))]; t = np.arange(n) / (n - 1); h = 2 + 28 * t ** p; w = h * (wr[0] + (wr[1] - wr[0]) * t ** .5) * np.random.default_rng(4).uniform(.72, 1.24, n); th = w * .6; s = t * l[-1]; air_ = 1.14 + .42 * ss(.9, 1., t)
    for _ in range(40): P = np.stack([np.interp(s, l, C[:, k]) for k in range(3)], 1); d = np.stack([np.interp(np.clip(s + 1, 0, l[-1]), l, C[:, k]) - np.interp(np.clip(s - 1, 0, l[-1]), l, C[:, k]) for k in range(2)], 1); d /= np.linalg.norm(d, axis=1)[:, None]; f = -P[:, :2] / np.linalg.norm(P[:, :2], axis=1)[:, None] * face + np.stack([d[:, 1], -d[:, 0]], 1) * (1 - face); f /= np.linalg.norm(f, axis=1)[:, None]; c = np.abs((f * d).sum(1)); need = (w * np.sqrt(1 - c * c) + th * c) * air_; q = np.r_[need[0] / 2, need[0] / 2 + np.cumsum((need[1:] + need[:-1]) / 2)]; s = q * l[-1] / (q[-1] + need[-1] / 2)
    said(f"stones need {q[-1] + need[-1] / 2:.0f} m of {l[-1]:.0f}"); return P, f, h, w, th
SP, SF, SH, SW, ST = ranks(); rank = 90 - np.arange(90); pick = np.r_[0, 1 + np.random.default_rng(12).permutation(len(GOODS) - 1)][:90]; goods, order = [GOODS[pick[(k - 1) % len(pick)]] for k in rank], [nth(int(k)) for k in rank]; im, at, n_ = inkwell(goods + order); slate = material("Slate", slate_(im)); said("words", len(INK), "characters")
ropes, papers = Works(1), Papers(); base = .052 + 2.95 * (SH / 30) ** 4.1; peak = 3 + 7 * (SH / 30)
for i in range(90):
    r = np.random.default_rng(100 + i)
    h, w, big = SH[i], SW[i], SH[i] / 30
    nu, nv = (90, 150) if QUICK else (int(100 + 90 * big), int(170 + 230 * big))
    P, face, fx, fz = block(w, ST[i], h, r, nu, nv, taper=r.uniform(.14, .39),
        lean=(np.clip(r.normal(0, .042),-.054,.054), r.normal(0, .035)), top=(0, 1, -.1, .72) if i == 89 else None,
        flat=.64, cuts=42, panel=(.09,.83,.9))
    a = goods[i] + order[i]
    tall = h * .57 / len(a)
    wide = min(w * .59, tall * .73)
    P, U = carve(P, face, [(a, h*.716, wide, tall)], (at, n_), w * .016)
    yaw = math.atan2(SF[i, 0], -SF[i, 1])
    at_ = np.array((*SP[i, :2], float(L.at(*SP[i, :2])) - .1 - .02 * h))
    q = P[..., 2] * 0
    O = turn2(P, yaw) + at_
    skin(f"Stone {i}", O, slate, {"cav": np.clip(.5 + ((P - blur(P, 4)) * outward(P)).sum(-1) / w * 9, 0, 1),
        "face": face, "ink": U, "when": q + 99, "base": q + base[i], "peak": q + peak[i]}, True)
    shoulder = O[int(nv*.82):]
    cap = hat(shoulder, .12 * w + .06, r, lo=.39, hi=.78)
    cap -= outward(shoulder) * (.025*w) * (1-ss(.01,.08,cap[...,2]-shoulder[...,2]))[...,None]
    skin(f"Hat {i}", cap, snow, {"cav": np.full(cap.shape[:2], .5)}, True)
    if i % 4 != 1 or i == 89:
        R = w*.036 + .011
        line, out, q = girth(O,at_[2]+h*.805,R*.96,w*.059)
        twine(ropes,line,R,closed=True,m=6)
        F = np.flatnonzero(np.abs(q)<.18)
        for m in np.linspace(F[0], F[-1], 3).astype(int): papers.zigzag(line[m] + out[m] * R, np.cross(UP, -out[m]), out[m], w * .11, w * .33, r)
    f = np.array((*SF[i], 0.))
    low = at_ + f * (ST[i]*.67 + .14) + UP*h*.145
    spot(f"Gold {i}", low, at_ + f*w*.7, base[i]*w*w*4.5,
         "#ff982d", w*.52, tall=h*.16).visible_glossy = False
# ================================================================ gate and lanterns
YAW = math.radians(-72); G_ = np.array((12.65, 11.5, .55)); _, place, X, R_ = gate("Gate", 12., 11.6, G_, YAW, papers); footings(place, X, R_)
WAY = bend_(np.array([(8.6, 18.4, 0), (6.2, 18.7, 0), (3.5, 19.5, 0), (.8, 21, 0), (-1.8, 23.3, 0), (-3.9, 26.8, 0), (-5.4, 31.4, 0), (-6.5, 37.4, 0), (-7.8, 44.4, 0), (-9.8, 52.4, 0), (-12.4, 60.4, 0)], float), 400); l_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(WAY, axis=0), axis=1))]; q = np.linspace(0, l_[-1], 20); DAYS = np.column_stack([np.interp(q, l_, WAY[:, i]) for i in range(3)]); DAYS[:, 2] = np.maximum(drift(DAYS[:, 0], DAYS[:, 1]), 0) - .02
lan = collection("snow lanterns")
for i in range(3):
    snowlantern(f"Lantern {i}", lan, i + 1)
sizes = np.random.default_rng(3).uniform(.96,1.05,20)
stand("Twenty days", DAYS, lan, kind=np.arange(20)%3, size=sizes, seed=2)
for i, p in enumerate(DAYS):
    pool = glowball(f"Day {i}", p + UP*.88*sizes[i], 24, "#ff8025", .31)
    pool.data.use_shadow = False
    pool.visible_glossy = False
# Nothing is shown here on purpose: the page lays its own sheets over this calm stretch of ice. These are the places kept free for them.
for i, (p_, w_, h_) in enumerate((((5.93, 24, 3.1), 6.8, 4.1), ((13.6, 27, 3.1), 5.0, 3.3))):
    e_ = np.array([math.cos(-.17), math.sin(-.17), 0.]); corners[f"free-{i}"] = [tuple(np.array(p_) + e_ * a * w_ / 2 + UP * b * h_ / 2) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
winter_hut(L)
wood_sledge()
winter_offerings()
circling_hawk((SP[-1,0],SP[-1,1],67.))
flake_col = bit("clump",fluff_("Lake crystals",.8,2.),.016)
drifting("Shore flurries",1050,flake_col,(.49,.17,-.37),box=(43,45,24),
         tints=("#e2ecff","#b0d0f9"), size=(.43,1.18), wobble=.28, spin=1.1,
         near=(3.,6.), floor=.15, seed=452)
said("gate")
ropes.done("Stone ropes"); papers.done("Papers"); said("stones")
look((0, 0, 5), (0, 100, 5 + 100 * math.tan(math.radians(opt("--pitch", 3.)))), opt("--lens", 25.5))
exec(compile(open(f"{SHOP}/futures_flight.py").read(), "futures_flight.py", "exec")); finish("futures")
