# Runs inside world.py. Everything the island was missing: a castle town across the bay, a shrine on the near hill, a village in the valley,
# broadleaf woods, smoke, birds.  Places are given as (x, z) in three's axes, like the flight.
rr_ = np.random.default_rng(41); V3 = lambda x, z, y: np.array([x, -z, y], float)
def yaw_to(d): return math.atan2(d[1], d[0])          # d in Blender's axes
lamps_, _, lo = tree("Lamps", [], [("on", "NodeSocketFloat")]); lamp_on = lamps_.nodes.new("ShaderNodeValue"); lamps_.links.new(lamp_on.outputs[0], lo.inputs[0])
lamplight = lambda t: E(t, group(t, lamps_).outputs[0])

# ---------------------------------------------------------------- a builder's kit
class Build:
    """Boxes, tiled roofs and swept walls in one mesh.  kind: 0 plain, 1 roof tile, 2 fitted stone, 3 timber, 4 lit paper window."""
    def __init__(s): s.v, s.f, s.uv, s.tone, s.kind, s.n = [], [], [], [], [], 0
    def add(s, v, f, uv, tone, kind):
        v = np.asarray(v, float); s.v.append(v); s.f.append(np.asarray(f) + s.n); s.uv.append(np.asarray(uv, float)); s.tone.append(np.tile(tone, (len(v), 1))); s.kind.append(np.full(len(v), float(kind))); s.n += len(v)
    def box(s, c, size, tone, kind=0, yaw=0., taper=0.):
        x, y, z = np.array(size) / 2; v, f, uv = [], [], []
        for a, b, d_, w, h in (((1, 0, 0), (0, 0, 1), (0, -1, 0), x, z), ((0, 1, 0), (0, 0, 1), (1, 0, 0), y, z), ((-1, 0, 0), (0, 0, 1), (0, 1, 0), x, z), ((0, -1, 0), (0, 0, 1), (-1, 0, 0), y, z), ((1, 0, 0), (0, 1, 0), (0, 0, 1), x, y), ((-1, 0, 0), (0, 1, 0), (0, 0, -1), x, y)):
            a, b, d_ = np.array(a, float), np.array(b, float), np.array(d_, float); o = d_ * (abs(d_) @ (x, y, z)); n = len(v); v += [o - a * w - b * h, o + a * w - b * h, o + a * w + b * h, o - a * w + b * h]; f += [[n, n + 1, n + 2], [n, n + 2, n + 3]]; uv += [(-w, -h), (w, -h), (w, h), (-w, h)]
        v = np.array(v)
        if taper: k = 1 - taper * (v[:, 2] / size[2] + .5); v[:, 0] *= k; v[:, 1] *= k
        cs, sn = math.cos(yaw), math.sin(yaw); v = np.column_stack([v[:, 0] * cs - v[:, 1] * sn, v[:, 0] * sn + v[:, 1] * cs, v[:, 2]]); s.add(v + np.array(c), f, uv, tone, kind)
    def sheet(s, P, uv, tone, kind):
        """A grid of points as a surface; P is (rows, cols, 3)."""
        n, m = P.shape[:2]; q = grid(n, m); s.add(P.reshape(-1, 3), np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), uv.reshape(-1, 2), tone, kind)
    def roof(s, c, w, d, rise, over=1., g=None, tone=(.05, .055, .065), hipped=.5, lift=.35, thick=.2, kind=1, trim=(.42, .4, .36)):
        """A hip-and-gable roof: eaves that sweep up at the corners, slopes that sag, ridge tiles along every edge."""
        W, Dp = w / 2 + over, d / 2 + over; c = np.array(c, float); g = W - over * .9 if hipped == 0 else (W - (Dp * hipped) * 1.02 if g is None else g); g = max(g, .25)
        nv, nu = 7, 13; v = np.linspace(0, 1, nv)[:, None]; u = np.linspace(-1, 1, nu)[None]; prof = lambda q: rise * (.62 * q + .38 * q ** 2.1); k = np.clip(v / max(hipped, 1e-6), 0, 1) if hipped else np.ones_like(v)
        L = W + (g - W) * k if hipped else np.full_like(v, W); up_ = lambda uu, vv: lift * np.abs(uu) ** 3.2 * (1 - vv) ** 2
        for sg in (-1, 1):
            for dz_, tn, kd in ((0, tone, kind), (-thick, (.05, .034, .024), 3)):
                P = np.stack([L * u, sg * Dp * (1 - v) * np.ones_like(u), prof(v) + up_(u, v) + dz_], -1); uv = np.stack([P[..., 0], np.broadcast_to(v * math.hypot(Dp, rise), P.shape[:2])], -1); s.sheet(P + c, uv, tn, kd)
            e = np.stack([(L * u)[0], np.full(nu, sg * Dp * 1.), prof(0) + up_(u, np.zeros((1, 1)))[0]], -1); s.sheet(np.stack([e, e - (0, 0, thick)]) + c, np.stack([np.stack([e[:, 0], e[:, 0] * 0 + y], -1) for y in (0, .2)]), trim, 0)
        if hipped:
            vh = np.linspace(0, hipped, 5)[:, None]; Lh = W + (g - W) * vh / hipped; ug = np.linspace(-1, 1, 9)[None]
            for sg in (-1, 1):
                for dz_, tn, kd in ((0, tone, kind), (-thick, (.05, .034, .024), 3)):
                    P = np.stack([sg * Lh * np.ones_like(ug), ug * Dp * (1 - vh), prof(vh) + up_(ug, vh) + dz_], -1); uv = np.stack([P[..., 1], np.broadcast_to(vh * 5, P.shape[:2])], -1); s.sheet(P + c, uv, tn, kd)
                e = np.stack([np.full(9, sg * W), (ug * Dp)[0], up_(ug, np.zeros((1, 1)))[0]], -1); s.sheet(np.stack([e, e - (0, 0, thick)]) + c, np.stack([np.stack([e[:, 1], e[:, 1] * 0 + y], -1) for y in (0, .2)]), trim, 0)
        # gable ends, a little inside the tiles
        q = np.linspace(hipped if hipped else 0, 1, 5); gx = g * (.93 if hipped else .9)
        for sg in (-1, 1): P = np.stack([np.stack([np.full(5, sg * gx), y_ * Dp * (1 - q) * .96, prof(q) - .03], -1) for y_ in (-1, 1)]); s.sheet(P + c, np.stack([P[..., 1], P[..., 2]], -1), (.6, .56, .48), 0)
        # ridges
        r_ = max(.14, .028 * w); top = rise + r_ * .5; s.box(c + (0, 0, top), (2 * g + .3, r_ * 1.7, r_ * 2.1), tuple(np.array(tone) * .8), 0)
        for sg in (-1, 1): s.box(c + (sg * (g + .1), 0, top + r_ * .9), (r_ * 1.6, r_ * 2.1, r_ * 2.6), tuple(np.array(tone) * .8), 0)
        for sx in (-1, 1):
            for sy in (-1, 1):
                qv = np.linspace(0, hipped if hipped else 1, 6); xx = sx * (W + (g - W) * (qv / hipped if hipped else 1)) if hipped else np.full(6, sx * W * .985); P = np.stack([xx, sy * Dp * (1 - qv), prof(qv) + lift * (1 - qv) ** 2 + r_ * .35], -1); s.tube(P + c, r_ * .72, tuple(np.array(tone) * .8), 0)
                if hipped: qv = np.linspace(hipped, 1, 5); P = np.stack([np.full(5, sx * g), sy * Dp * (1 - qv), prof(qv) + r_ * .35], -1); s.tube(P + c, r_ * .72, tuple(np.array(tone) * .8), 0)
        return c[2] + rise
    def tube(s, P, r, tone, kind, m=6, taper=1.):
        n = len(P); t_ = np.gradient(P, axis=0); t_ /= np.linalg.norm(t_, axis=1)[:, None]; a = np.cross(t_, (0, 0, 1.)); bad = np.linalg.norm(a, axis=1) < 1e-3; a[bad] = (1., 0, 0); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, t_); an = np.arange(m) / m * math.tau; r = r * np.linspace(1, taper, n)[:, None, None] if np.isscalar(r) else np.asarray(r)[:, None, None]
        Q = P[:, None] + r * (a[:, None] * np.cos(an)[None, :, None] + b[:, None] * np.sin(an)[None, :, None]); i = np.arange(n - 1)[:, None] * m; j = np.arange(m)[None]; k = (j + 1) % m; f = np.concatenate([np.stack([i + j, i + k, i + m + k], -1).reshape(-1, 3), np.stack([i + j, i + m + k, i + m + j], -1).reshape(-1, 3)]); uv = np.stack([np.tile(an / math.tau * .6, n), np.repeat(np.linspace(0, 3, n), m)], -1); s.add(Q.reshape(-1, 3), f, uv, tone, kind)
    def sweep(s, poly, prof):
        """Runs a wall's section round a closed plan.  prof: (out, up, tone, kind) per band, corners mitred."""
        p = np.array(poly, float); n = len(p); d_ = np.roll(p, -1, 0) - p; d_ /= np.linalg.norm(d_, axis=1)[:, None]; nn = np.stack([d_[:, 1], -d_[:, 0]], 1); pn = np.roll(nn, 1, 0); m = nn + pn; m /= (1 + (nn * pn).sum(1))[:, None]; ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(p, -1, 0) - p, axis=1))]); hgt = 0
        for (o0, z0, _, _), (o1, z1, tone, kind) in zip(prof[:-1], prof[1:]):
            h1 = hgt + math.hypot(o1 - o0, z1 - z0)
            for i in range(n): j = (i + 1) % n; P = np.array([[[*(p[i] + m[i] * o0), z0], [*(p[j] + m[j] * o0), z0]], [[*(p[i] + m[i] * o1), z1], [*(p[j] + m[j] * o1), z1]]]); s.sheet(P, np.array([[[ln[i], hgt], [ln[i + 1], hgt]], [[ln[i], h1], [ln[i + 1], h1]]]), tone, kind)
            hgt = h1
    def done(s, name, col=None): return mesh(name, np.concatenate(s.v), np.concatenate(s.f), town_mat, False, np.concatenate(s.uv), {"tone": np.concatenate(s.tone), "sort": np.concatenate(s.kind)}, col)
def town_(t):
    tone, k = attr(t, "tone", out="Vector"), attr(t, "sort", out="Fac"); u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); P = node(t, "ShaderNodeNewGeometry", "Position", True); is_ = lambda a: 1. - ((k - a).abs() * 4.).sat(); r = rnd(t); g = noise(t, P, 1.1, 6, .65); fine = noise(t, vec(t, u * 2., v * 14., r * 9.), 1., 4)
    rolls = ((u * (math.pi / .3)).sin() * .5 + .5) ** .6; rows = (v / .32).fract(); tile_ = tone * (.55 + .75 * rolls) * (.72 + .4 * rows) * (.65 + .8 * g)
    vo = t.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; put(t, vo.inputs["Vector"], vec(t, u * .8, v * 1.25, 0.)); joint = smooth(t, .0, .09, E(t, vo.outputs[0])); vc = t.nodes.new("ShaderNodeTexVoronoi"); put(t, vc.inputs["Vector"], vec(t, u * .8, v * 1.25, 0.)); cell = E(t, vc.outputs["Color"], True).split()[0]; stone_ = tone * (.25 + .75 * joint) * (.6 + .65 * cell) * (.6 + .8 * g)
    bars = (((u * (math.pi / .13)).sin()).abs().gt(.42)) * (((v * (math.pi / .42)).sin()).abs().gt(.2)); lit_ = ((r * 7.31 + P.dot((.37, .53, 0.)) * .02).fract()).gt(.3)
    c = tone * (.72 + .5 * g); c = mix(t, is_(1.), c, tile_); c = mix(t, is_(2.), c, stone_); c = mix(t, is_(3.), c, tone * (.5 + 1. * fine)); c = mix(t, is_(5.), c, tone * (.35 + 1.1 * noise(t, vec(t, u * 9., v * .9, r * 5.), 1.5, 6, .7)) * (.6 + .7 * g)); c = mix(t, is_(4.), c, tone * (.25 + .75 * bars)); h_ = is_(1.) * (rolls * .7 + rows * .3) + is_(2.) * joint + is_(5.) * noise(t, vec(t, u * 9., v * .9, r * 5.), 1.5, 6, .7)
    return surface(t, c, .72, h_, .6, .06, spec=.3, emit=mix(t, .3 + .5 * r, (1., .36, .07), (1., .58, .2)) * (is_(4.) * bars * lit_ * lamplight(t) * 5.))
town_mat = material("Town", town_)
WHITE, DARK, STONE, TILE, PAPER = (.78, .74, .66), (.045, .03, .022), (.3, .28, .25), (.055, .062, .075), (.62, .52, .36)

houses, halls, turrets, minka = collection("houses"), collection("halls"), collection("turrets"), collection("minka")
STRAW = (.4, .27, .12)
def house(name, w, d, floors, col, tone=None, thatch=False):
    b = Build(); wall = tone or (WHITE if rr_.random() < .5 else (.3, .2, .13)); b.box((0, 0, -1.6), (w + .5, d + .5, 3.6), STONE, 2); z = .2; fh = 2.7
    for f_ in range(floors):
        k = 1 - .1 * f_; ww, dd = w * k, d * k; b.box((0, 0, z + fh / 2), (ww, dd, fh), wall)
        n = max(3, int(ww / 1.6))
        for sy in (-1, 1):
            for i in range(n + 1): b.box((-ww / 2 + ww * i / n, sy * dd / 2, z + fh / 2), (.17, .16, fh), DARK, 3)
            for h_ in (.12, .9 if f_ else .4, fh - .3): b.box((0, sy * dd / 2, z + h_), (ww + .1, .14, .14), DARK, 3)
            for i in range(n):
                if rr_.random() < .78: hh = 1.25 if f_ else 1.8; b.box((-ww / 2 + ww * (i + .5) / n, sy * (dd / 2 + .03), z + (1.55 if f_ else 1.3)), (ww / n * .82, .06, hh), PAPER, 4)
        for sx in (-1, 1):
            for i in range(4): b.box((sx * ww / 2, -dd / 2 + dd * i / 3, z + fh / 2), (.16, .17, fh), DARK, 3)
            b.box((sx * ww / 2, 0, z + fh * .62), (.14, dd, .14), DARK, 3); b.box((sx * (ww / 2 + .03), 0, z + 1.5), (.06, dd * .26, 1.1), PAPER, 4)
        z += fh
        if f_ < floors - 1: b.roof((0, 0, z - .35), ww, dd, .95, 1., g=ww / 2 * .82, hipped=.96, lift=.16, thick=.12)
    if thatch:
        top = b.roof((0, 0, z - .1), ww, dd, dd * .74, 1.05, hipped=.7, lift=.1, thick=.62, tone=STRAW, kind=5, trim=(.2, .13, .06), g=ww * .3)
        for x in np.linspace(-ww * .27, ww * .27, 6):
            for sg in (-1, 1): b.box((x, sg * .3, top - .12), (.15, 1.15, .13), DARK, 3)
        b.box((0, 0, top + .2), (ww * .64, .5, .3), (.15, .1, .06), 3)
    else: b.roof((0, 0, z - .08), ww, dd, dd * .42, 1., hipped=.45 if rr_.random() < .4 else 0, lift=.14, thick=.16, tone=tuple(np.array(TILE) * rr_.uniform(.8, 1.35)))
    return b.done(name, col)
for i, (w, d, f_) in enumerate(((8, 6, 1), (9.5, 6.5, 2), (7, 5.5, 2), (12, 7, 1), (10.5, 7, 2), (6.4, 5.4, 1), (13, 7.5, 2))): house(f"ho{i}", w, d, f_, houses)
house("mi0", 12, 8, 1, minka, thatch=True); house("mi1", 10, 7.4, 1, minka, WHITE, thatch=True); house("mi2", 14, 8.4, 1, minka, thatch=True); house("kura", 7, 6, 2, houses, WHITE); house("ha0", 15, 10, 1, halls, WHITE); house("ha1", 18, 11, 2, halls, WHITE)
for i, (w, tiers) in enumerate(((8.5, 2), (10, 3))):
    b = Build(); z = 0.
    for k in range(tiers):
        a = w * (1 - .21 * k); b.box((0, 0, z + 1.9), (a, a * .86, 3.8), WHITE); b.box((0, 0, z + .75), (a + .12, a * .86 + .12, 1.5), DARK, 3)
        for sx in (-1, 1):
            for j in (-.28, 0, .28): b.box((j * a, sx * (a * .43 + .02), z + 2.5), (.62, .08, 1.), PAPER, 4); b.box((sx * (a / 2 + .02), j * a * .86, z + 2.5), (.08, .62, 1.), PAPER, 4)
        z += 3.8; last_ = k == tiers - 1; b.roof((0, 0, z - .15), a, a * .86, a * .36 if last_ else 1.35, 1.25, g=None if last_ else a * .43, hipped=.5 if last_ else .97, lift=.42)
        z += 0 if last_ else .75
    b.done(f"tu{i}", turrets)

# ---------------------------------------------------------------- the castle mountain, out in the bay
CX, CZ = 246., 590.; TOP = 60.
def vnoise(x, z, s, seed=0.):
    from mathutils import noise as mn; return np.array([mn.fractal((a * s + seed, b * s, seed), 1., 2., 4) for a, b in zip(np.ravel(x), np.ravel(z))]).reshape(np.shape(x))
def mount(x, z, rough=True):
    dx, dz = x - CX, z - CZ; an = np.arctan2(dz, dx); r = np.hypot(dx, dz) * (1 + .1 * np.sin(an * 3 + 1.) + .06 * np.sin(an * 5 + .4)); n = vnoise(x, z, .012, 3.) if rough else 0.; f = vnoise(x, z, .05, 9.) if rough else 0.; r = r + n * 26 * ss(40, 90, r)
    body = TOP * (1 - ss(38, 176, r)) ** 1.12; coast = 5.6 - 11 * ss(-10, 34, r - 176 - n * 30) * ss(486, 520, z); return np.where(z < 505, np.maximum(body + 5.7, 5.7), body + coast) + f * 1.6 * ss(44, 70, r)
gx = np.arange(20, 480, 2.); gz = np.arange(430, 800, 2.); X, Z = np.meshgrid(gx, gz); HM = mount(X, Z); edge = np.minimum.reduce([X - 20, 478 - X, Z - 430]) / 24; HM = np.where(Z < 512, HM * 1., HM) - 1.6 * (1 - np.clip(edge, 0, 1)) - np.where(edge < .05, 1.5, 0)
def mh(x, z):
    u = (np.asarray(x) - 20) / 2; v = (np.asarray(z) - 430) / 2; i, j = np.clip(u.astype(int), 0, len(gx) - 2), np.clip(v.astype(int), 0, len(gz) - 2); f, g = u - i, v - j; return (HM[j, i] * (1 - f) + HM[j, i + 1] * f) * (1 - g) + (HM[j + 1, i] * (1 - f) + HM[j + 1, i + 1] * f) * g
def mount_(t):
    P = node(t, "ShaderNodeNewGeometry", "Position", True); z = P.split()[2]; nz = node(t, "ShaderNodeNewGeometry", "Normal", True).split()[2]; a, b = noise(t, P, .05, 6, .62), noise(t, P, .6, 6, .65)
    c = mix(t, a, (.055, .075, .022), (.42, .25, .06)) * (.5 + .9 * b); c = mix(t, smooth(t, .56, .66, a) * .7, c, (.36, .07, .02)); c = mix(t, 1. - smooth(t, .66, .82, nz + .3 * (b - .5)), c, mix(t, b, (.06, .055, .05), (.27, .24, .2))); c = mix(t, 1. - smooth(t, 1., 3., z), c, (.3, .25, .18)); return surface(t, c, .9, b, .8, .6)
mesh("Castle mountain", np.stack([X.ravel(), -Z.ravel(), HM.ravel()], 1), grid(len(gz), len(gx)), material("Castle ground", mount_))
face_ = yaw_to(np.array([88 - CX, -(231 - CZ)])); turn = face_ + math.pi / 2           # the front looks back at the last view
def plan(pts, yaw=None):
    yaw = turn + .22 if yaw is None else yaw; p = np.array(pts, float); c, s = math.cos(yaw), math.sin(yaw); return np.column_stack([p[:, 0] * c - p[:, 1] * s + CX, p[:, 0] * s + p[:, 1] * c - CZ])
def rampart(name, poly, base, top, batter, wall=True):
    b = Build(); h_ = top - base; prof = [(batter * (1 - q) ** 2.1, base + h_ * q, STONE, 2) for q in np.linspace(0, 1, 7)]
    if wall:
        z = top; prof += [(-.25, z, STONE, 2), (-.25, z + 1.1, DARK, 3), (-.3, z + 1.1, WHITE, 0), (-.3, z + 2.7, WHITE, 0), (.45, z + 2.62, DARK, 3), (.45, z + 2.78, TILE, 1), (-.62, z + 3.5, TILE, 1), (-1.7, z + 2.78, TILE, 1), (-1.7, z + 2.62, DARK, 3), (-.95, z + 2.7, WHITE, 0), (-.95, z, WHITE, 0)]
    b.sweep(poly, prof); return b.done(name)
def fill(name, poly, z): p = np.array(poly); n = len(p); c = p.mean(0); b = Build(); b.add(np.column_stack([np.vstack([p, c]), np.full(n + 1, z)]), [[i, (i + 1) % n, n] for i in range(n)], np.vstack([p, c]), (.34, .27, .18), 0); return b.done(name)
honmaru = plan([(-22, -21), (12, -21), (12, -26), (24, -26), (24, 14), (18, 14), (18, 22), (-22, 22)]); ninomaru = plan([(-46, -40), (-8, -40), (-8, -46), (38, -46), (38, -30), (46, -30), (46, 34), (-40, 34), (-40, 8), (-46, 8)]); sanno = plan([(-78, -62), (-30, -62), (-30, -72), (52, -72), (52, -60), (66, -60), (66, 30), (-62, 30), (-62, -10), (-78, -10)])
T3, T2, T1 = 78., 66.5, 54.
for nm, poly, z0, z1, bat in (("sanno", sanno, 24., T1, 8.), ("nino", ninomaru, 48., T2, 6.), ("hon", honmaru, 60., T3, 5.)): rampart(nm, poly, z0, z1, bat); fill(nm + " floor", poly, z1 - .02)
keepM = np.eye(4); c_, s_ = math.cos(turn + .22), math.sin(turn + .22); keepM[:3, :3] = np.array([[c_, -s_, 0], [s_, c_, 0], [0, 0, 1]]) * 1.42
kc = plan([(2, 2)])[0]; keepM[:3, 3] = (kc[0], kc[1], T3 - .1); place("castle", None, keepM @ C)
def stand_(name, spots, col, rot, scale, **kw): spots = np.array(spots, float); return plant(name, spots, col, np.column_stack([np.zeros((len(spots), 2)), rot]), scale, 0., 0., **kw)
corner = []
for poly, z, skip in ((honmaru, T3, (2, 3)), (ninomaru, T2, (2, 5, 8)), (sanno, T1, (2, 5, 8))):
    m = poly.mean(0)
    for i, p in enumerate(poly):
        if i not in skip: q = p + (m - p) / np.linalg.norm(m - p) * 5.2; corner.append((*q, z))
stand_("Turrets", corner, turrets, np.full(len(corner), turn + .22) + rr_.choice([0, math.pi / 2], len(corner)), rr_.uniform(.92, 1.1, len(corner)))
def inside(poly, p):
    x, y = p[:, 0], p[:, 1]; r = np.zeros(len(p), bool); a, b = poly, np.roll(poly, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b): hit = ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-12) + x0); r ^= hit
    return r
grow_ = lambda poly, k: poly.mean(0) + (poly - poly.mean(0)) * k
# palace halls inside the wards
hp = [];
for u, w, z, poly, hole in ((-34, -22, T2, ninomaru, honmaru), (30, -36, T2, ninomaru, honmaru), (-12, -33, T2, ninomaru, honmaru), (-36, 24, T2, ninomaru, honmaru), (-58, -46, T1, sanno, ninomaru), (-34, -54, T1, sanno, ninomaru), (6, -59, T1, sanno, ninomaru), (34, -61, T1, sanno, ninomaru), (-64, -24, T1, sanno, ninomaru), (56, -44, T1, sanno, ninomaru), (55, -10, T1, sanno, ninomaru)): hp.append((*plan([(u, w)])[0], z))
stand_("Halls", hp, halls, np.full(len(hp), turn + .22) + rr_.choice([0, math.pi / 2], len(hp), p=[.7, .3]), rr_.uniform(.7, .95, len(hp)))
# the town: streets that follow the slope, broken by lanes that climb to the gate
hs, hr = [], []; big_ = grow_(sanno, 1.13)
for r in np.arange(70, 205, 11.5):
    a = rr_.random(); 
    while a < math.tau + .2:
        a += rr_.uniform(9.6, 14.) / r; lane = abs(((a - face_) * 180 / math.pi + 180) % 26 - 13)
        if lane < 2.2 * 80 / r: continue
        x, y = CX + math.cos(a) * r + rr_.normal(0, .7), -CZ + math.sin(a) * r + rr_.normal(0, .7); hs.append((x, y)); hr.append(a + math.pi / 2 + (math.pi / 2 if rr_.random() < .22 else 0) + rr_.normal(0, .06))
hs, hr = np.array(hs), np.array(hr); z = mh(hs[:, 0], -hs[:, 1]); e_ = 3; sl = np.hypot(mh(hs[:, 0] + e_, -hs[:, 1]) - mh(hs[:, 0] - e_, -hs[:, 1]), mh(hs[:, 0], -hs[:, 1] + e_) - mh(hs[:, 0], -hs[:, 1] - e_)) / (2 * e_); front = np.cos(np.arctan2(hs[:, 1] + CZ, hs[:, 0] - CX) - face_); ok = ~inside(big_, hs) & (z > 2.2) & (sl < .72) & (rr_.random(len(hs)) < np.where(front > -.35, .93, .4)); hs, hr, z = hs[ok], hr[ok], z[ok]
stand_("Town", np.column_stack([hs, z + .35]), houses, hr, rr_.uniform(.86, 1.12, len(hs)))
print("town", len(hs), "houses", len(corner), "turrets")

# ---------------------------------------------------------------- broadleaf trees
def broad_(t):
    o, h_ = own(t), attr(t, "tip", "INSTANCER", "Vector"); r = rnd(t); c = h_ * mix(t, o, (.3, .22, .2), (1.25, 1.2, 1.1)); c = mix(t, smooth(t, .8, 1., noise(t, node(t, "ShaderNodeNewGeometry", "Position", True), .8, 2) + o * .35) * .5, c, h_ * (1.3, .7, .5)); return surface(t, c * (.8 + .4 * r), .5, spec=.35, through=.5, thin=(1.5, 1.45, 1.2))
broadleaf = material("Broadleaf", broad_); groves, slim = collection("grove"), collection("slim")
def limb(k, P, r0, r1, m=6):
    b = Build(); b.tube(np.array(P), np.linspace(r0, r1, len(P)), (0, 0, 0), 0, m); k.add(b.v[0], b.f[0], b.uv[0], .5)
def broad(name, h, wide, col, slim_=False, leaves=7200, leaf=.215):
    """Trunk, three orders of branch, then leaves only where a twig ends, so sky shows through the crown."""
    wd, lv = Heap(), Heap(); ends = []; bend = rr_.normal(0, .06, 2); fork = h * (.2 if not slim_ else .12)
    def grow(p, d_, l, r, order):
        n = 5; pts = [p]; 
        for i in range(n - 1): d_ = d_ + rr_.normal(0, .13, 3) + np.array([0, 0, .05 if order < 2 else -.02]); d_ = d_ / np.linalg.norm(d_); pts.append(pts[-1] + d_ * l / (n - 1))
        limb(wd, pts, r, r * .6, (8, 6, 5, 4)[order])
        if order == 3 or (order == 2 and l < h * .07): ends.append((pts[-1], d_)); return
        if order >= 2: ends.append((pts[2], d_))
        m = (6, 4, 3)[order] if not slim_ else (9, 4, 3)[order]
        for j in range(m):
            a = j / m * math.tau + rr_.normal(0, .45); f_ = (.35 + .65 * (j + rr_.random()) / m) if slim_ or order else 1.; i0 = min(n - 2, int(f_ * (n - 1))); q = pts[i0] + (pts[i0 + 1] - pts[i0]) * (f_ * (n - 1) - i0); s1 = frame(d_, a); sp_ = rr_.uniform(.55, 1.05) * (wide if order == 0 else .85); nd = d_ * math.cos(sp_) + s1[:, 0] * math.sin(sp_); grow(q, nd, l * rr_.uniform(.55, .78) * (1.25 if order == 0 and not slim_ else 1) * ((1.05 - .55 * f_) if slim_ and order == 0 else 1), r * (.52 if order else .5), order + 1)
    grow(np.array([0, 0, -.4]), np.array([*bend, 1.]), h * (.42 if not slim_ else .86), h * .028, 0); ends_ = np.array([e[0] for e in ends]); c = ends_.mean(0); ext = np.linalg.norm(ends_ - c, axis=1).max(); per = max(8, leaves // len(ends)); rad = h * (.085 if not slim_ else .07)
    n = len(ends) * per; base = np.repeat(ends_, per, 0); q = rr_.normal(size=(n, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; q *= (rr_.random(n) ** .45)[:, None]; p = base + q * rad * np.array([1.25, 1.25, .62]); z_ = q * .7 + np.array([0, 0, .8]) + rr_.normal(0, .5, (n, 3)); z_ /= np.linalg.norm(z_, axis=1)[:, None]; a = np.cross(z_, rr_.normal(size=(n, 3))); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(z_, a); l = leaf * rr_.uniform(.7, 1.25, n)[:, None]
    quad = np.stack([p - b * l, p + a * l * .62 + z_ * l * .16, p + b * l, p - a * l * .62 + z_ * l * .16], 1).reshape(-1, 3); i = np.arange(n)[:, None] * 4; f = np.concatenate([i + [0, 1, 2], i + [0, 2, 3]]); outer = np.clip(np.linalg.norm(p - c, axis=1) / ext, 0, 1); sh = np.clip(.12 + .42 * q[:, 2] * .5 + .5 * outer ** 1.4 + .28 * (p[:, 2] - c[2]) / ext + rr_.normal(0, .09, n), 0, 1)
    lv.add(quad, f, np.tile([(.5, 0), (1, .5), (.5, 1), (0, .5)], (n, 1)), np.repeat(sh, 4)); ob = join(lv.done(name, broadleaf, col, True), wd.done(name + "w", bark, None)); ob["h"] = h; return ob
for i, (h_, w_) in enumerate(((9., 1.), (8., 1.12), (10.5, .9), (7., 1.2))): broad(f"br{i}", h_, w_, groves)
for i, h_ in enumerate((12., 10.5, 13.5)): broad(f"sl{i}", h_, 1., slim, True, 7000, .2)
HUES = {"gold": (.95, .56, .05), "amber": (.95, .3, .03), "crimson": (.72, .05, .02), "scarlet": (.9, .11, .02), "moss": (.24, .27, .05), "olive": (.4, .33, .06)}
lines = [(1, 126, (16, 352), 9), (76, 126, (CX, CZ), 95), (286, 396, (CX, CZ), 120), (1, 60, (-9, 275), 9), (136, 396, (92, 248), 5)] + [(200, 396, (tw[0], -tw[1]), 7) for tw in towers]
def open_view(p, h_):
    """Drops trees that would stand in the flight's way or between the eye and what the shot is about."""
    ok = np.ones(len(p), bool)
    for e in eyes[::3]: d_ = np.hypot(p[:, 0] - e[0], p[:, 1] - e[1]); ok &= (d_ > 13 + h_ * .5) | (e[2] > p[:, 2] + h_ + 5)
    for a, b, (x, z), w in lines:
        t_ = np.array([x, -z], float)
        for i in range(a - 1, b, 15): e = eyes[i][:2]; ab = t_ - e; L = np.linalg.norm(ab); q = p[:, :2] - e; s = (q @ ab) / L ** 2; off = np.abs(q[:, 0] * ab[1] - q[:, 1] * ab[0]) / L; ok &= ~((s > .02) & (s < 1) & (off < 3.5 + h_ * .35 + w * s))
    return ok
def hue_(p, table, scale=.02):
    n = vnoise(p[:, 0], p[:, 1], scale, 5.) * .9 + .5 + rr_.normal(0, .14, len(p)); k = np.clip((n * len(table)).astype(int), 0, len(table) - 1); return np.array([HUES[t] for t in table])[k] * rr_.uniform(.75, 1.15, (len(p), 1))
def wood_at(name, p, kind, h_, sc, table, look=True):
    if look: ok = open_view(p, h_); p = p[ok]; sc = sc[ok]
    n = len(p); plant(name, p - (0, 0, .1), kind, np.column_stack([rr_.normal(0, .05, (n, 2)), rr_.random(n) * 6.28]), sc, .025, .008, tip=hue_(p, table))
# woods on the island: thick on the slopes, open in the valley
n = 9000; x, z = rr_.uniform(-130, 330, n), rr_.uniform(60, 440, n); y = field(H, x, z); cv = field(cover["kind"], x, z); mask = vnoise(x, z, .018, 21.); g_s = np.hypot(field(H, x + 3, z) - field(H, x - 3, z), field(H, x, z + 3) - field(H, x, z - 3)) / 6
ok = (y > 7.2) & (y < 80) & (g_s < 1.05) & (rr_.random(n) < np.clip((mask + .02) * 3.2 + .35 * np.clip((y - 12) / 12, 0, 1), 0, .95)) & ~((cv[:, 2] > .5) & (y < 9)) & (np.hypot(x - 2, z - 240) > 48) & ~((np.hypot(x - 88, z - 275) < 52)) & (clear_(np.column_stack([x, -z, y])) > .5)
p = np.column_stack([x, -z, y])[ok]; keep = []; cell = {}
for i, q in enumerate(p):           # no two trunks closer than 4.5 m
    k = (int(q[0] // 4.5), int(q[1] // 4.5)); near_ok = all(np.hypot(*(p[j][:2] - q[:2])) > 4.5 for a in (-1, 0, 1) for b in (-1, 0, 1) for j in cell.get((k[0] + a, k[1] + b), ()))
    if near_ok: cell.setdefault(k, []).append(i); keep.append(i)
p = p[keep]; pick_ = rr_.random(len(p)); a = pick_ < .62; wood_at("Woods", p[a], groves, 9, rr_.uniform(.7, 1.25, a.sum()), ["gold", "amber", "amber", "olive", "scarlet", "gold", "crimson"]); wood_at("Woods tall", p[~a], slim, 12, rr_.uniform(.65, 1.1, (~a).sum()), ["gold", "olive", "moss", "amber", "gold"])
# the castle's mountain: pines and maples between the roofs
n = 3400; a, r = rr_.random(n) * math.tau, np.sqrt(rr_.uniform(60 ** 2, 210 ** 2, n)); x, y = CX + np.cos(a) * r, -CZ + np.sin(a) * r; p = np.column_stack([x, y]); z = mh(x, -y); d_ = np.min(np.linalg.norm(p[:, None] - hs[None], axis=2), 1); ok = (z > 2.5) & (d_ > 5.2) & ~inside(grow_(sanno, 1.09), p); p = np.column_stack([p, z])[ok]; k = rr_.random(len(p)); a = k < .5
wood_at("City woods", p[a], groves, 9, rr_.uniform(.6, 1.05, a.sum()), ["gold", "amber", "scarlet", "crimson", "olive", "moss"], False); b = ~a; n = b.sum(); s = rr_.uniform(.4, .72, n); plant("City cedars", p[b], crowns, np.column_stack([np.zeros((n, 2)), rr_.random(n) * 6.28]), np.column_stack([s * 1.3, s * 1.3, s]), .012, .004)

# ---------------------------------------------------------------- the shrine on the near hill
def at(x, z, dy=0.): return np.array([x, -z, float(field(H, np.array([x]), np.array([z]))[0]) + dy])
def put_kit(name, x, z, yaw=0., k=1., dy=0.): M = np.eye(4); c, s = math.cos(yaw), math.sin(yaw); M[:3, :3] = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) * k; M[:3, 3] = at(x, z, dy); return place(name, None, M @ C)
put_kit("pagoda", 16, 352, math.pi + .3, 1.05, -.35); put_kit("hall", -7, 351, math.pi - .25, 1.05, -.3)
q, d_ = along(WAY, 1.); run = len(q)
for j, k in ((12, 1.15), (30, 1.), (46, .95), (60, .92), (72, .9)):
    if j < run: put_kit("torii", q[j][0], q[j][1], math.atan2(-d_[j][1], d_[j][0]) + math.pi / 2, k, -.12)
for j in range(6, run - 2, 9):
    for sg in (-1, 1): put_kit("lantern", q[j][0] + sg * -d_[j][1] * 2.15, q[j][1] + sg * d_[j][0] * 2.15, rr_.random() * .3, .95 * rr_.uniform(.92, 1.08), -.08)
flags = collection("flagstones")
for i in range(6):
    b = Build(); n = 9; an = np.arange(n) / n * math.tau + rr_.normal(0, .12, n); r = rr_.uniform(.36, .5, n); P = [np.column_stack([np.cos(an) * r * k * 1.25, np.sin(an) * r * k, np.full(n, z_)]) for k, z_ in ((1., -.25), (1.02, .05), (.9, .09))]; v = np.vstack(P + [[[0, 0, .095]]]); f = []
    for l in (0, 1): f += [[l * n + j, l * n + (j + 1) % n, l * n + n + (j + 1) % n] for j in range(n)] + [[l * n + j, l * n + n + (j + 1) % n, l * n + n + j] for j in range(n)]
    f += [[2 * n + j, 2 * n + (j + 1) % n, 3 * n] for j in range(n)]; b.add(v, f, v[:, :2], (.4, .38, .34), 0); b.done(f"fl{i}", flags)
fq, fd = along(WAY, .52); off = rr_.normal(0, .1, len(fq)) + np.where(np.arange(len(fq)) % 2, .42, -.42); fx, fz = fq[:, 0] - fd[:, 1] * off, fq[:, 1] + fd[:, 0] * off; plant("Flagstones", np.column_stack([fx, -fz, field(H, fx, fz)]), flags, np.column_stack([rr_.normal(0, .04, (len(fx), 2)), rr_.random(len(fx)) * 6.28]), rr_.uniform(.8, 1.15, len(fx)), 0, 0)
gin = np.array([(6, 357), (27, 358), (30, 343), (-17, 356), (-2, 363), (12, 366), (24, 368), (-18, 341), (2, 341)], float); wood_at("Shrine ginkgo", np.column_stack([gin[:, 0], -gin[:, 1], field(H, gin[:, 0], gin[:, 1])]), slim, 12, rr_.uniform(.8, 1.15, len(gin)), ["gold"], False)

# ---------------------------------------------------------------- the village in the valley
vill = []
for i in range(400):
    x, z = rr_.uniform(112, 172), rr_.uniform(176, 232); y = float(field(H, np.array([x]), np.array([z]))[0])
    if y < 8.6 and all(math.hypot(x - a, z - b) > 15 for a, b in vill): vill.append((x, z))
    if len(vill) == 9: break
va = np.array(vill); stand_("Village", np.column_stack([va[:, 0], -va[:, 1], field(H, va[:, 0], va[:, 1])]), minka, rr_.uniform(-.4, .4, len(va)) + rr_.choice([0, math.pi / 2], len(va), p=[.65, .35]), rr_.uniform(.9, 1.1, len(va)))

# ---------------------------------------------------------------- smoke, and mist lying at the foot of the town
def smoke_(m, thick, col_day, rise_):
    m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); a = attr(t, "fade", out="Fac"); q = now(t); u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); sd_ = attr(t, "seed", out="Fac"); x = (u - .5) * 2.
    p = vec(t, u * 1.3 + sd_ * 7., v * rise_ - q["time"] * .05 * rise_, q["time"] * .07); w_ = noise(t, p, 1.6, 3, .5, 1); d_ = noise(t, p + (w_ - .5) * .7, 2.1, 7, .6); body_a = smooth(t, .36, .8, d_ + .28 * (1. - x.abs() ** 1.6) - .08) * (1. - x.abs() ** 2.6).max(0.)
    c = mix(t, smooth(t, .3, .7, d_), q["fog"] * .75, q["above"] * col_day * .5 + q["horizon"] * .6); clear = t.nodes.new("ShaderNodeBsdfTransparent"); s_ = t.nodes.new("ShaderNodeMixShader"); put(t, s_.inputs[0], (a * body_a * thick * node(t, "ShaderNodeLightPath", "Is Camera Ray")).sat()); t.links.new(clear.outputs[0], s_.inputs[1]); t.links.new(emit(t, c, 1.), s_.inputs[2]); t.links.new(s_.outputs[0], o.inputs[0]); return m
smoke = smoke_(bpy.data.materials.new("Smoke"), .7, .8, 4.6); PN = 26
stacks = [(np.array([x, y, z_ + 6.]), rr_.uniform(34, 60), rr_.uniform(5, 9)) for (x, y), z_ in ((hs[i], z_) for i, z_ in [(i, float(mh(np.array([hs[i][0]]), np.array([-hs[i][1]]))[0])) for i in rr_.choice(np.flatnonzero(np.hypot(hs[:, 0] - 88, hs[:, 1] + 231) < 400), 9, replace=False)])]
stacks += [(at(x, z, 6.2), rr_.uniform(20, 32), rr_.uniform(2.4, 3.8)) for x, z in vill[:6]]
puffs = strip("Smoke", PN, len(stacks), smoke); puffs.data.attributes.new("seed", "FLOAT", "POINT").data.foreach_set("value", np.repeat(np.arange(len(stacks)) * 1.37, 2 * PN).astype("f4"))
def smokes(i, t_, dusk):
    u = np.linspace(0, 1, PN); paths, wide, fade = [], [], []
    for j, (o, h_, w) in enumerate(stacks):
        b = u ** 1.5 * h_ * 1.15; p = o + np.column_stack([WIND[0] * b, WIND[1] * b, h_ * (u * .95 - .22 * u ** 2)]); p[:, 0] += np.sin(u * 5 + t_ * .5 + j) * u * h_ * .03; paths.append(p); wide.append(w * (.12 + .9 * u ** .8) / (1 + np.linalg.norm(p - at(eyes, i), axis=1) * .03)); fade.append(np.clip(u * 12, 0, 1) * (1 - u) ** 1.1)
    draw(puffs, paths, wide, fade, at(eyes, i), 9.); lamp_on.outputs[0].default_value = .05 + .95 * dusk
hooks.append(smokes)

# ---------------------------------------------------------------- geese
wingm = material("Goose", lambda t: surface(t, (.05, .042, .04), .8)); flocks = [(0., (-60, 420, 62), (9.5, 1.5), 11), (1.2, (150, 330, 58), (-9., 3.), 9), (2.8, (190, 330, 52), (-10.5, -1.), 13), (9.5, (250, 395, 92), (-9.5, .6), 13), (11., (60, 420, 78), (8.2, -1.), 7)]
gb = np.array([(.55, 0, 0), (0, .09, .03), (-.5, 0, 0), (0, -.09, .03), (0, 0, -.1), (.16, .06, 0), (-.2, .06, 0), (.02, .5, 0), (-.2, .46, 0), (-.16, .98, 0), (.16, -.06, 0), (-.2, -.06, 0), (.02, -.5, 0), (-.2, -.46, 0), (-.16, -.98, 0), (.95, .0, .06)]); gf = np.array([(0, 1, 3), (1, 2, 3), (0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0), (5, 7, 8), (5, 8, 6), (7, 9, 8), (10, 13, 12), (10, 11, 13), (12, 13, 14), (15, 1, 3)])
geese = []
for f0, p0, vel, n in flocks:
    for j in range(n): k = (j + 1) // 2 * (1 if j % 2 else -1); geese.append((np.array(p0, float), np.array(vel, float), -abs(k) * 1.75 + rr_.normal(0, .35), k * 1.55 + rr_.normal(0, .3), rr_.normal(0, .4), rr_.random() * 6.28, f0, rr_.uniform(.95, 1.15)))
gm = mesh("Geese", np.tile(gb, (len(geese), 1)), np.concatenate([gf + i * len(gb) for i in range(len(geese))]), wingm, False, np.zeros((len(gb) * len(geese), 2)))
def fly(i, t_, dusk):
    out = []
    for p0, vel, back, side_, up__, ph_, f0, k in geese:
        tt_ = t_ - f0; d_ = np.array([vel[0], -vel[1], 0]); d_ /= np.linalg.norm(d_); r_ = np.array([-d_[1], d_[0], 0]); fl_ = math.sin(t_ * 15. + ph_ * .35 + abs(side_) * .5); v = gb.copy(); y = np.abs(v[:, 1]); m_ = v[:, 1] != 0; v[:, 2] += np.where(y > .3, fl_ * .42 * (y - .1) + np.where(y > .8, -.18 * fl_ - .1, .05), 0) - fl_ * .05
        o = np.array([p0[0] + vel[0] * tt_, -(p0[1] + vel[1] * tt_), p0[2] + math.sin(t_ * .6 + ph_) * .4]) + d_ * back + r_ * side_ + (0, 0, up__); out.append(o + (np.outer(v[:, 0], d_) + np.outer(v[:, 1], r_) + np.outer(v[:, 2], (0, 0, 1.))) * k)
    gm.data.vertices.foreach_set("co", np.concatenate(out).astype("f4").ravel()); gm.data.update()
hooks.append(fly)

# ---------------------------------------------------------------- small birds, put up from the hill as the eagle comes over
FN = 46; sr = np.random.default_rng(12); a = sr.uniform(0, math.tau, FN); fx, fz = 36 + np.cos(a) * sr.uniform(1, 9, FN), 292 + np.sin(a) * sr.uniform(1, 8, FN); f0_ = np.column_stack([fx, -fz, field(H, fx, fz) + .3]); fv = np.column_stack([sr.uniform(2.5, 7, FN), sr.uniform(-7, -3, FN), sr.uniform(4.2, 7, FN)]); fd_ = 3.75 + np.hypot(fx - 30, fz - 286) * .05 + sr.uniform(0, .35, FN); fp = sr.random(FN) * 6.28
small = mesh("Sparrows", np.tile(gb, (FN, 1)), np.concatenate([gf + i * len(gb) for i in range(FN)]), wingm, False, np.zeros((len(gb) * FN, 2)))
def flush(i, t_, dusk):
    out = []
    for j in range(FN):
        s_ = max(t_ - fd_[j], 0.); q = f0_[j] + fv[j] * s_ * (1, 1, 1) + np.array([.9, -1.1, -.55]) * s_ ** 2 * .5; q[:2] += np.sin(s_ * 2.2 + fp[j]) * .5 * min(s_, 1); d_ = fv[j] + np.array([.9, -1.1, -.55]) * s_; d_ = d_ * (1, 1, .5); d_ /= np.linalg.norm(d_); r_ = np.array([-d_[1], d_[0], 0]); r_ /= np.linalg.norm(r_); n_ = np.cross(d_, r_); v = gb.copy(); y = np.abs(v[:, 1]); fl_ = math.sin(t_ * 62 + fp[j]); v[:, 2] += np.where(y > .1, fl_ * .75 * y, 0); v[:, 0] *= .8
        if s_ == 0 or s_ > 7: q = q - (0, 0, 60.)
        out.append(q + (np.outer(v[:, 0], d_) + np.outer(v[:, 1], r_) + np.outer(v[:, 2], n_)) * .3)
    small.data.vertices.foreach_set("co", np.concatenate(out).astype("f4").ravel()); small.data.update(); small.hide_render = bool(t_ < fd_.min() or t_ > 12 or REST == "home")
hooks.append(flush)

# ---------------------------------------------------------------- light: gold, then a dusk that runs from orange at the sea to wine overhead
def lamp(name, at_, to_, w, h_, color): l = bpy.data.lights.new(name, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = w, h_; l.color = color; o = bpy.data.objects.new(name, l); S.collection.objects.link(o); a_, b_ = Vector(V3(*at_)), Vector(V3(*to_)); o.location = a_; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (a_ - b_).to_track_quat("Z", "Y"); o.visible_camera = o.visible_glossy = False; return o
rim = lamp("Dusk rim", (101, 272, 23), (88, 238, 6), 15, 8, (1., .36, .1)); cool = lamp("Dusk sky", (70, 214, 26), (90, 242, 6), 22, 14, (.62, .26, 1.))
fill = lamp("Dusk fill", (86.5, 225.5, 12.5), (89, 241, 6.6), 7, 4, (1., .7, .52))
LATE = {"zenith": (.022, .006, .031), "horizon": (.21, .035, .042), "glow": (1.45, .25, .03), "fog": (.125, .022, .032), "above": (.16, .055, .13), "below": (.05, .012, .02), "cloudLit": (1., .24, .08), "cloudDark": (.13, .014, .035)}
MID = {"zenith": (.05, .035, .14), "horizon": (.5, .13, .07), "glow": (1.3, .34, .07), "fog": (.15, .055, .07), "above": (.3, .19, .3), "cloudLit": (1.3, .55, .22), "cloudDark": (.3, .16, .22)}
def evening(i, t_, dusk):
    k = dusk ** 3; m = math.sin(math.pi * dusk ** 4) * .85
    for n, c in LATE.items():
        for j, s_ in enumerate(dial[n].inputs): v = s_.default_value * (1 - k) + c[j] * k; s_.default_value = v * (1 - m) + MID[n][j] * m if n in MID else v
    dial["mist"].inputs[0].default_value *= 1 - .4 * m
    if k > .01: s_ = dial["cloud"].inputs; s_[0].default_value = s_[0].default_value * (1 - k) + .45 * k; s_[1].default_value = s_[1].default_value * (1 - k) + .42 * k; s_[2].default_value = s_[2].default_value * (1 - k) + .6 * k
    rim.data.energy = 5200 * k; cool.data.energy = 1500 * k; fill.data.energy = 520 * k; fill.hide_render = rim.hide_render = cool.hide_render = bool(k < .01); blaze[0][0].data.energy *= 3.2; S.view_settings.exposure += .12 * k + .42 * math.exp(-((i - 200) / 21) ** 2) * (REST != "home")
hooks.append(evening)
def leaving(i, t_, dusk):
    """On the way out of DOOMSDAY the smoke of the five fires thickens until nothing else is left, glowing like embers."""
    if REST != "leave": return
    s = (i - END) / FPS; k = float(ss(3.4, 5.6, s)); c = (.2, .034, .018)
    for j, s_ in enumerate(dial["fog"].inputs): s_.default_value = s_.default_value * (1 - k) + c[j] * k
    dial["haze"].outputs[0].default_value += .0035 * float(ss(3.4, 5.1, s)) + .03 * float(ss(4.7, 5.6, s)) + .9 * float(ss(5.1, 6.1, s))
    out_ = float(ss(4.9, 6.1, s))                                                       # the sky and the sun go under too
    for n in ("glow", "discColor", "horizon", "zenith", "above", "cloudLit", "cloudDark"):
        for j, s_ in enumerate(dial[n].inputs): s_.default_value = s_.default_value * (1 - out_) + (0. if n in ("glow", "discColor") else c[j]) * out_
hooks.append(leaving)
