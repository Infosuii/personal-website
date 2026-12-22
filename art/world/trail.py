# Runs inside world.py. The wind made visible: two threads off the eagle's wingtips, and loose strokes of air that lead the way.
def air_(m):
    m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); a = attr(t, "fade", out="Fac"); q = now(t); u = uvy(t); x = node(t, "ShaderNodeUVMap", 0, True).split()[0]
    streak = smooth(t, .3, .72, noise(t, vec(t, u * 5. - q["time"] * 1.6, x * .6 + attr(t, "seed", out="Fac") * 3.7, 0.), 1.5, 4)) * .8 + .3; soft = 1. - ((x - .5) * 2.).abs() ** 2.2
    c = mix(t, .45, q["above"] * 1.4 + q["sun"] * 0. + q["horizon"] * .7, (1., .97, .92)); e = emit(t, c, .95); clear = t.nodes.new("ShaderNodeBsdfTransparent"); s_ = t.nodes.new("ShaderNodeMixShader"); put(t, s_.inputs[0], (a * streak * soft * node(t, "ShaderNodeLightPath", "Is Camera Ray")).sat()); t.links.new(clear.outputs[0], s_.inputs[1]); t.links.new(e, s_.inputs[2]); t.links.new(s_.outputs[0], o.inputs[0]); return m
wind_ = air_(bpy.data.materials.new("Wind"))
SUB, LAG = 4, 1.15                                   # points per frame, seconds of thread behind each wing
TL = int(LAG * FPS * SUB); 
def between(a, x):
    """Positions sampled between frames with a smooth curve, so threads never show corners."""
    x = np.clip(x, 0, len(a) - 1.001); i = x.astype(int); f = (x - i)[:, None]; g = lambda k: a[np.clip(i + k, 0, len(a) - 1)]; p0, p1, p2, p3 = g(-1), g(0), g(1), g(2); return .5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)
tips = np.full((N, 2, 3), np.nan); body_ = np.full((N, 3), np.nan); iL, iR = [int(np.argmin(np.abs(ep[:, 0] - s_ * ep[:, 0].max()))) for s_ in (-1, 1)]
for i, f in enumerate(F):
    if not f["eagle"]: continue
    M = conv(f["eagle"])[0]; q0 = pose(f["wing"], f["tail"])[[iL, iR]]; tips[i] = q0 @ M[:3, :3].T + M[:3, 3]; body_[i] = M[:3, 3]
first = int(np.argmax(~np.isnan(body_[:, 0]))); 
for a in (tips, body_): a[:first] = a[first]
gone = np.isnan(body_[:, 0]); last = N - 1
if gone.any(): last = int(np.argmax(gone)) - 1; tips[gone] = tips[last]; body_[gone] = body_[last]
speed_ = np.linalg.norm(np.gradient(body_, axis=0), axis=1) * FPS; speed_ = np.convolve(np.pad(speed_, 6, "edge"), np.ones(13) / 13, "valid"); show_ = np.clip((speed_ - 4) / 8, 0, 1)
kern = np.exp(-(np.arange(-40, 41) / 15.) ** 2); kern /= kern.sum(); calm = np.column_stack([np.convolve(np.pad(body_[:, a], 40, "edge"), kern, "valid") for a in range(3)])
def strip(name, n, k, mat=None):
    """k ribbons of n points each, redrawn every frame facing the camera."""
    f = np.concatenate([grid(2, n) + j * 2 * n for j in range(k)]); y = np.linspace(0, 1, n); uv = np.tile(np.concatenate([np.stack([y * 0, y], 1), np.stack([y * 0 + 1, y], 1)]), (k, 1)); ob = mesh(name, np.zeros((2 * n * k, 3)), f, mat or wind_, True, uv, {"fade": np.zeros(2 * n * k), "seed": np.repeat(np.arange(k) * 1.37, 2 * n)}); ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False; return ob
def draw(ob, paths, width, fade, eye, thin_=.00095):
    v, a = [], []
    for p, w, q_ in zip(paths, width, fade):
        d_ = p - eye; far_ = np.linalg.norm(d_, axis=1); g = np.gradient(p, axis=0); s_ = np.cross(g, d_); turn = np.linalg.norm(s_, axis=1) / (np.linalg.norm(g, axis=1) * far_ + 1e-9); q_ = q_ * np.clip(turn * 2.4 - .25, 0, 1); s_ /= np.linalg.norm(s_, axis=1)[:, None] + 1e-9; w = np.minimum(w * (1 + far_ * .035), far_ * thin_)[:, None]; q_ = q_ * np.clip((far_ - 2.) / 6., 0, 1); v += [p - s_ * w, p + s_ * w]; a += [q_, q_]
    ob.data.vertices.foreach_set("co", np.concatenate(v).astype("f4").ravel()); ob.data.attributes["fade"].data.foreach_set("value", np.concatenate(a).astype("f4")); ob.data.update()
threads = strip("Wind threads", TL, 2)
# The guiding wind: loose skeins of fine threads.  Some run beside the bird, the rest cross the field on the real wind.
from mathutils import Euler
AN, SK, AK = 110, 7, 9; strokes = strip("Wind strokes", AN, SK * AK); sw = np.random.default_rng(23); SP = []
for b in np.arange(.4, N / FPS, .55):
    i = int(min(N - 1, (b + 1.1) * FPS)); near_ = speed_[i] > 7 and sw.random() < .62; e = eyes[i]; r_, u_, f_ = axes[i]; f_ = f_ * (1, 1, 0); f_ /= np.linalg.norm(f_) + 1e-6; r_ = np.array([f_[1], -f_[0], 0]); at = e + f_ * sw.uniform(9, 34) + r_ * sw.uniform(-13, 13)
    SP.append(dict(born=b, guide=near_, side=sw.uniform(2.2, 7) * sw.choice([-1, 1]), high=sw.uniform(-2.6, 2.), at=at, rise=sw.uniform(1.3, 4.6), life=sw.uniform(2., 3.), ph=sw.random(4) * 6.28, amp=sw.uniform(.45, 1.), wide=sw.uniform(.6, 1.15), loop=0., gap=sw.uniform(.14, .3)))
if REST != "home": SP = [s for s in SP if not 4.7 < s["born"] < 7.1]   # these hung between the watchtowers like cable
Wh = WIND / np.linalg.norm(WIND); Wr = np.array([Wh[1], -Wh[0], 0])
def skein(s, t_, eye):
    u = np.linspace(1, 0, AN); age = (t_ - s["born"]) / s["life"]; out = []
    if s["guide"]:
        tt_ = t_ + .25 - u * 1.25; c = between(calm, tt_ * FPS); g = np.gradient(c, axis=0); g[:, 2] = 0; g /= np.linalg.norm(g, axis=1)[:, None] + 1e-6; r_ = np.stack([g[:, 1], -g[:, 0], 0 * g[:, 0]], 1); base = c + r_ * s["side"]; base[:, 2] += s["high"]; m = tt_ * 11.
    else:
        m = (t_ - s["born"] - s["life"] * .5) * 9.5 + (.5 - u) * 15.; r_ = np.tile(Wr, (AN, 1)); g = np.tile(Wh, (AN, 1)); base = s["at"] + Wh * m[:, None]
        if s["loop"]:
            # One turn of a coil, wide and lying in the plane of travel, the way a gust folds over itself.
            k = np.clip((m + 3.5) / 7., 0, 1); a_ = k * k * (3 - 2 * k) * math.tau; base = base + Wh * (np.sin(a_) * s["loop"])[:, None]; base[:, 2] += (1 - np.cos(a_)) * s["loop"]
        bow = m / 7.5; base = base + Wr * ((bow ** 2 - .4) * 1.5 * (1 if s["side"] > 0 else -1))[:, None]; base[:, 2] += np.sin(bow * 1.7 + s["ph"][0]) * .9; gr = field(H, base[:, 0], -base[:, 1]); gr = np.convolve(np.pad(gr, 12, "edge"), np.ones(25) / 25, "valid"); base[:, 2] += gr + s["rise"] - s["at"][2]
    for j in range(SK):
        o = (j - 3) * s["gap"] * .8; w1 = np.sin(m * .52 + s["ph"][0] + j * .34) * s["amp"] + np.sin(m * 1.1 + s["ph"][1] + j * .5) * .1; w2 = np.sin(m * .43 + s["ph"][2] + j * .3) * s["amp"] * .75; p = base + r_ * (w1 + o * (1 + .5 * np.sin(m * .4 + j)))[:, None]; p[:, 2] += w2 + o * .8
        h1, h2, h3 = [float(np.sin(s["ph"][3] * 9.1 + j * k_) * .5 + .5) for k_ in (2.4, 5.3, 8.9)]; mid_, half = 1.1 - 1.2 * (age * (.8 + .4 * h2) + (h1 - .5) * .45), .07 + .1 * h3; q_ = np.clip(1 - np.abs(u - mid_) / half, 0, 1); q_ = q_ * q_ * (3 - 2 * q_); out.append((p, (.004 + .005 * h2) * s["wide"] * (.2 + q_), q_ * math.sin(math.pi * min(max(age, 0), 1)) ** .8 * (.3 + .3 * h1)))
    return out
# Leaves caught in each skein: what the wind is carrying is what shows where it goes.
PK = 9; leafpt = np.array([(0, -.5, 0), (.16, -.2, .03), (.5, -.12, .1), (.24, .08, .04), (.36, .42, .1), (0, .22, .0), (-.36, .42, .1), (-.24, .08, .04), (-.5, -.12, .1), (-.16, -.2, .03)]); leaffc = np.array([[5, i, (i + 1) % 10] for i in range(10) if i not in (4, 5)]); LN = len(leafpt) * PK * AK
def carried(t): o = attr(t, "own", out="Fac"); c = mix(t, o, (.75, .02, .012), (1., .3, .03)); return surface(t, c, .45, spec=.4, through=.55, thin=(1.5, 1.6, 1.2))
flown = mesh("Wind leaves", np.zeros((LN, 3)), np.concatenate([leaffc + i * 10 for i in range(PK * AK)]), material("Carried", carried), False, np.zeros((LN, 2)), {"own": np.repeat(np.random.default_rng(5).random(PK * AK), 10)})
def petals_(live, t_, eye):
    out = []
    for si in range(AK):
        if si >= len(live): out.append(np.zeros((PK * 10, 3)) + eye - (0, 0, 90)); continue
        s = live[si]; r = np.random.default_rng(int(s["born"] * 100)); P = skein(s, t_, eye)[3][0]; age = (t_ - s["born"]) / s["life"]
        for k in range(PK):
            x = r.uniform(.12, .88); q = P[int(x * (AN - 1))] + r.normal(0, .38, 3) + np.array([0, 0, 1.]) * math.sin(t_ * r.uniform(2, 5) + k) * .15; w = r.uniform(.05, .085) * min(1, age * 5, (1 - age) * 5); from_ = Euler((t_ * r.uniform(-7, 7) + k, t_ * r.uniform(-6, 6), t_ * r.uniform(-4, 4) + k * 2)).to_matrix(); out.append(leafpt @ np.array(from_).T * w + q)
    flown.data.vertices.foreach_set("co", np.concatenate(out).astype("f4").ravel()); flown.data.update()
def winds(i, t_, dusk):
    eye = at(eyes, i); u = np.linspace(0, 1, TL); x = i - u * LAG * FPS; k = float(np.interp(i, np.arange(N), show_)) if i <= last + LAG * FPS else 0.; past = np.clip((95 - np.linalg.norm(at(body_, min(i, last)) - eye)) / 45, 0, 1) * np.where(x < first, 0, 1.) * np.interp(np.clip(x, 0, N - 1), np.arange(N), show_)
    # Round the banking turn the trail lies straight across the picture like a cable, so there the wind takes hold of it: it drifts and curls more the older it is, and is gone sooner.
    curl = float(ss(150, 182, i) * (1 - ss(238, 262, i))) * (REST != "home"); age = u * LAG; sway = lambda j: curl * np.stack([np.sin(x * .3 + j * 1.9) * .7, np.cos(x * .26 + j * 2.3) * .7, np.sin(x * .42 + j * 1.3 + 1) * 1.0 + .25], 1) * (age[:, None] ** .9)
    past = past * (1 - u) ** (5. * curl)
    draw(threads, [between(tips[:, j], x) + sway(j) for j in (0, 1)], [.003 + .0085 * np.sin(np.pi * np.sqrt(u))] * 2, [past * (1 - u) ** 1.2 * ss(0, .04, u) * .55] * 2, eye); threads.hide_render = bool(past.max() < .02)
    calm_ = 1 - .45 * dusk - .33 * float(np.clip((i - 262) / 24, 0, 1)); live = [s for s in SP if 0 < (t_ - s["born"]) / s["life"] < 1][:AK]; got = [x for s in live for x in skein(s, t_, eye)]; got += [(np.tile(eye - (0, 0, 80), (AN, 1)) + np.arange(AN)[:, None] * .01, np.full(AN, 1e-4), np.zeros(AN))] * (AK * SK - len(got)); strokes.hide_render = not live; petals_(live, t_, eye)
    got = [(p, w, q_ * calm_ * np.clip((62 - np.linalg.norm(p - eye, axis=1)) / 25, 0, 1)) for p, w, q_ in got]; draw(strokes, *zip(*got), eye)
hooks.append(winds)
