# ================================================================ the words
NUM = "一二三四五六七八九"
nth = lambda n: "第" + (NUM + "十")[n - 1] if n < 11 else "".join("〇" + NUM)[n // 10] + ("〇" + NUM)[n % 10]      # 第一 … 第十, then 一一 … 九〇
GOODS = ("米 金 銀 銅 白金 鉄 錫 鉛 亜鉛 鋼 鉄鉱 原油 軽油 灯油 重油 石炭 天然瓦斯 電力 小麦 大麦 燕麦 大豆 小豆 玉蜀黍 菜種 胡麻 豆油 豆粕 椰子油 落花生 "
         "砂糖 珈琲 可可 綿花 生糸 羊毛 麻 茶 蜜柑 胡椒 護謨 木材 紙 牛 豚 鶏卵 牛乳 乾酪 牛酪 円 元 弗 磅 株 国債 金利 塩 海運 天候 水 "
         "炭素 硝子 肥料 林檎 棗 軽銀 唐辛子 鬱金 馬鈴薯 乾繭 綿糸 毛糸 精糖 粗糖 海老 揮発油 石脳油 瀝青 曹達 高粱 亜麻 向日葵 棕櫚油 獣脂 合板 鶏 玉葱 指数 線材 骸炭").split()
EM = 72 if QUICK else 144                     # pixels to one character
INK, WIDE = {}, 1.12                          # a cell is a little wider than its character

def ink(ch):
    """How far inside a stroke every point of a character lies, in shares of its height. Negative is outside."""
    if ch not in INK:
        M = np.zeros((EM, EM), bool)
        # Font units vary by face. Fit the actual outline to the writing cell.
        outline = glyph(ch)[0].copy()
        outline *= .93 / max(np.ptp(outline, axis=0))
        outline[:, 0] += .055 * outline[:, 1] + .013 * np.sin(outline[:, 1] * 9)
        for t in outline.reshape(-1, 7, 2)[:, (0, 2, 4)] / WIDE * EM + EM / 2 - .5:
            lo, hi = np.clip(np.floor(t.min(0)).astype(int), 0, EM - 1), np.clip(np.ceil(t.max(0)).astype(int) + 1, 1, EM); x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1])); a, b = t[1] - t[0], t[2] - t[0]; s = 1 if a[0] * b[1] > a[1] * b[0] else -1; ok = np.ones(x.shape, bool)
            for p, d in zip(t, np.roll(t, -1, 0) - t): ok &= s * (d[0] * (y - p[1]) - d[1] * (x - p[0])) >= -.3 * math.hypot(*d)
            M[lo[1]:hi[1], lo[0]:hi[0]] |= ok
        i = np.arange(EM, dtype="f4"); D = np.abs(i[:, None] - i[None])
        def far(M): g = (D[:, :, None] + np.where(M, 0, 1e4).astype("f4")[None]).min(1); return np.sqrt((D[None] ** 2 + g[:, None] ** 2).min(2))
        INK[ch] = (far(~M) - far(M)) / EM * WIDE
    return INK[ch]
def inkwell(texts):
    """Every character once, side by side in one picture. Returns the picture, where each character sits, and how many stand in a row."""
    cs = sorted(set("".join(texts))); n = int(math.ceil(math.sqrt(len(cs)))); A = np.full((n * EM, n * EM), -.4, "f4"); at = {}
    for i, c in enumerate(cs): r, q = divmod(i, n); A[r * EM:(r + 1) * EM, q * EM:(q + 1) * EM] = ink(c); at[c] = (q, r)
    im = bpy.data.images.new("Ink", n * EM, n * EM, alpha=False, float_buffer=True, is_data=True); px = np.ones((n * EM, n * EM, 4), "f4"); px[..., :3] = A[..., None] + .5; im.pixels.foreach_set(px.ravel()); im.pack(); return im, at, n

# ================================================================ rough-hewn stone
outward = lambda P: -normals(P)
def hew(P, r, n, size, deep, keep=1.):
    """Knocks flat faces off a solid: every blow is a plane that shaves a flake off whatever stands beyond it."""
    Q = P.reshape(-1, 3).copy(); N = outward(P).reshape(-1, 3); keep = np.broadcast_to(keep, P.shape[:2]).ravel(); body = np.flatnonzero((np.abs(N[:, 2]) < .6) & (keep > .5))
    for i in range(n):
        j = r.choice(body); d = N[j] + r.normal(0, .3, 3) * (1, 1, 1.3); d /= np.linalg.norm(d); g = deep * r.uniform(.3, 1.); e = Q @ d - (Q[j] @ d - g); near = np.exp(-((Q - Q[j]) ** 2).sum(1) / (2 * (size * r.uniform(.5, 1.5)) ** 2)); Q -= d * (np.clip(e, 0, g * 1.6) * ss(.12, .4, near) * keep)[:, None]
    return Q.reshape(P.shape)
def block(w, d, h, r, nu, nv, top=None, taper=.3, panel=(.17, .86, .8), flat=.85, lean=(0., 0.), cuts=34, sink=.06):
    """A standing stone, front to -y, foot at the origin. Rows climb it and then close over its top.
    Returns its points, how much of each belongs to the dressed face, and each one's place across and up."""
    a = np.linspace(0, math.tau, 1441) + math.pi / 2; e = 2 / r.uniform(2.3, 4.1); X, Y = (np.sign(f(a)) * np.abs(f(a)) ** e for f in (np.cos, np.sin)); l = np.r_[0, np.cumsum(np.hypot(np.diff(X) * w, np.diff(Y) * d) * np.where((Y[1:] < -.8) & (np.abs(X[1:]) < .97), 2.2, 1.))]; u = np.interp(np.linspace(0, l[-1], nu + 1), l, np.arange(1441)); X, Y = (np.interp(u, np.arange(1441), q) for q in (X, Y))
    kind, s, p, k = (int(r.integers(4)), r.choice((-1, 1)), r.uniform(-.5, .5), r.uniform(.5, 1.)) if top is None else top; q = X * s; b = min(w / h, .3); T = (1 - .75 * b * k * (1 + q) / 2, 1 - .8 * b * k * np.abs(X - p) ** 1.3, 1 - .75 * b * k * ss(p, p + .16, q) - .16 * b * (1 + q), 1 - .55 * b * k * np.abs(X) ** 2.6 - .2 * b * (1 + q))[kind] + .05 * b * np.asarray(fbm2(X * 2.7 + 9, X * 0 + p * 50, 4, 6))
    v = np.r_[-sink, np.linspace(0, 1, nv)]; V = v[:, None]; wob = lambda i: 1 + .19 * np.asarray(fbm2(v * 2.2 + i * 9.7, v * 0 + r.uniform(0, 99), 4, i)); shape = 1 + .12 * (1 - v) ** 3 - taper * np.maximum(v, 0) ** 1.5
    L, R, B = (shape * wob(i) for i in (1, 2, 3)); P = np.stack([X[None] * np.where(X[None] > 0, R[:, None], L[:, None]) * w / 2, Y[None] * B[:, None] * d / 2 * (1 - .1 * V), V * h * T[None]], -1)
    c = np.linspace(0, 1, max(nv // 14, 7) + 1)[1:, None]; E = P[-1]; P = np.concatenate([P, np.stack([np.broadcast_to(E[:, 0], (len(c), nu + 1)), E[:, 1] * (1 - c), E[:, 2] + .06 * w * np.sqrt(np.clip(1 - (1 - c) ** 2, 0, 1)) * (1 - X ** 6)], -1)]); fx = np.broadcast_to(X[None], P.shape[:2]); fz = np.r_[V * T[None], np.broadcast_to(T[None], (len(c), nu + 1))]
    face = np.where(np.arange(len(P))[:, None] <= nv, Y[None] < -.7, False) * ss(panel[2] + .16, panel[2] - .05, np.abs(fx) + .05 * np.asarray(fbm2(fz * 9, fx * 3, 3, 5))) * ss(panel[0] - .05, panel[0] + .03, fz) * ss(panel[1] + .05, panel[1] - .03, fz)
    body = min(w,d/.6)
    chipped = hew(P,r,int(cuts*w/body),body*.42,body*.115,1-.55*face)
    P += (chipped-P)*(1-.74*ss(.74,.94,fz))[...,None]
    m = face > .6
    if m.any(): b, a_ = np.polyfit(P[..., 2][m], P[..., 1][m], 1); P[..., 1] += (a_ + .02 * body + b * P[..., 2] - P[..., 1]) * face * flat
    q = np.moveaxis(P / body + r.uniform(0, 50, 3), -1, 0); beds = q[2] * 2.6 + q[0] * r.uniform(-1.2, 1.2) + q[1] * r.uniform(-.8, .8) + 1.3 * np.asarray(fbm3(*(q * .9), 4, 7)); bed = beds - np.floor(beds); show = ss(-.05, .3, np.asarray(fbm3(*(q * 1.4), 3, 17))); D = np.asarray(fbm3(*(q * 2.6), 6, 3)) * .036 + (np.asarray(ridge3(q[0] * 5, q[1] * 5, q[2] * 2.2, 4, 9)) - .5) * .022 - (.022 * ss(.86, 1., bed) + .01 * bed) * show
    x0 = r.uniform(-.6, .6); g = np.abs(fx - x0 - r.uniform(-.3, .3) * fz - .14 * np.asarray(fbm2(fz * 7, fz * 0 + x0 * 9, 4, 3))); D -= .05 * np.exp(-(g / .028) ** 2) * ss(r.uniform(.5, .75), .97, fz)
    P = P + outward(P) * (D * body * (1 - .55 * face))[..., None]; P[..., :2] += np.multiply(lean, P[..., 2:]); return P, face, fx, fz
def carve(P, face, lines, at, deep):
    """Cuts characters into a dressed face. lines: (text, top, width, height of one) per column. Returns the points and, for the gilding, where in the inkwell each one lies."""
    at, n = at; U, cut = np.zeros(P.shape), np.zeros(P.shape[:2])
    for text, z1, sx, sz in lines:
        z = (z1 - P[..., 2]) / sz; i = np.clip(np.floor(z).astype(int), 0, len(text) - 1); x, f = np.clip((P[..., 0] - np.mean(P[..., 0], axis=1)[:, None]) / sx / WIDE + .5, 0, 1), np.clip(.5 - (z - i - .5) / WIDE, 0, 1); a, b = (np.array([at[c][k] for c in text])[i] for k in (0, 1)); here_ = (face > .05) & (z > 0) & (z < len(text)); mine = here_ & (x > .01) & (x < .99); same = mine & (np.roll(i, 1, 0) == i) & (np.roll(i, -1, 0) == i)
        # Let the empty margin of the first and last glyph extend past the cut.
        # Interpolating back to (0,0) would sample the whole atlas in one row.
        U = np.stack([(a + x) / n,(b + f) / n,same * 1.],-1)
        for k, c in enumerate(text):
            m = mine & (i == k); A = INK[c]; px, py = np.clip(x[m] * EM - .5, 0, EM - 1.01), np.clip(f[m] * EM - .5, 0, EM - 1.01); j, l = px.astype(int), py.astype(int); g, e = px - j, py - l; cut[m] = ss(-.004, .035, (A[l, j] * (1 - g) + A[l, j + 1] * g) * (1 - e) + (A[l + 1, j] * (1 - g) + A[l + 1, j + 1] * g) * e)
    P[..., 1] += cut * deep
    return P, U
def hat(P, thick, r, lo=.4, hi=.74, wind=.35, more=0.):
    """Snow lying on a solid: its own skin lifted where it faces the sky, heaped and rounded, and hidden inside the solid everywhere else."""
    N = outward(P); n = np.asarray(fbm3(*np.moveaxis(P / max(thick, .05) * .32 + r.uniform(0, 40, 3), -1, 0), 3, 5)); m = ss(lo, hi, blur(N[..., 2], 2) + n * .22 + more); t = (thick * m ** .55 * (1 + .3 * n))[..., None]; return P + UP * (t * 1.05 - .05 * thick - .012) + N * (1, 1, 0) * t * .34 + WIND * t * wind

def turn2(P, yaw): c, s = math.cos(yaw), math.sin(yaw); return np.stack([P[..., 0] * c - P[..., 1] * s, P[..., 0] * s + P[..., 1] * c, P[..., 2]], -1)
def girth(P, z, off, sag_=0.):
    """A line drawn round a stone at height z, off metres clear of it. Returns the line, the way out, and how much each point faces front."""
    z = min(z, float(P[...,2].max(axis=0).min()) - off)
    i = np.argmax(P[:, :, 2] >= z, 0); j = np.arange(P.shape[1]); a, b = P[np.maximum(i - 1, 0), j], P[i, j]; f = np.clip((z - a[:, 2]) / (b[:, 2] - a[:, 2] + 1e-6), 0, 1)[:, None]; L = a + (b - a) * f
    for _ in range(4): L[:-1] = (np.roll(L[:-1], 1, 0) + 2 * L[:-1] + np.roll(L[:-1], -1, 0)) / 4; L[-1] = L[0]
    d = np.gradient(L, axis=0); d[0] = d[-1] = L[1] - L[-2]; N = np.stack([d[:, 1], -d[:, 0], 0 * d[:, 0]], -1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; q = np.linspace(-1, 1, P.shape[1]); return L + N * off - UP * (sag_ * np.exp(-(q / .3) ** 2))[:, None], N, q

# ---------------------------------------------------------------- what the stones are made of
def slate_(im=None):
    """Black slate: beds, lichen, rime on the windward side, snow in the cracks. Where there is lettering, gold leaf in the cut and its light on the rock around it."""
    def make(t):
        P, up = where_(t); g = t.nodes.new("ShaderNodeNewGeometry"); n = E(t, g.outputs["Normal"], True); big, mid, fine = noise(t, P, .35, 5, .62), noise(t, P * (1., 1., .55), 1.7, 7, .68), noise(t, P, 11., 5, .7); cav = attr(t, "cav", out="Fac"); tall = attr(t, "tall", out="Fac"); face = attr(t, "face", out="Fac")
        c = mix(t, smooth(t, .34, .66, mid * .7 + fine * .3), C_("#0d0e16"), C_("#2b2d38")); c = mix(t, smooth(t, .52, .7, big + (fine - .5) * .3) * .5, c, C_("#43414c")); c = c * mix(t, smooth(t, .3, .62, cav), (.42, .42, .5), (1.25, 1.22, 1.2)); c = lichen(t, P * .8, c, .28)
        chis = noise(t, vec(t, P.dot((3., 3., 9.)), P.dot((9., 9., -3.)), 0.), 1., 3, .6); c = c * mix(t, face, 1., .8 + .4 * chis)
        wind = n.dot(tuple(float(-v) for v in WIND)); rime = smooth(t, .3, .8, wind + (mid - .5) * .9 + (fine - .5) * .5 - face * .5) * .19; lay = smooth(t, .5, .68, n.split()[2] * .8 + (fine - .5) * .3 + (mid - .5) * .3); white = rime.max(lay); c = mix(t, white, c, C_("#b9c6e6")); h = mid * .05 + fine * .012 + chis * face * .01 + white * .012; rough = mix(t, white, .52 + fine * .25, .8); emit_ = None
        if im:
            q = attr(t, "ink", out="Vector"); x = t.nodes.new("ShaderNodeTexImage"); x.image = im; x.interpolation = "Cubic"; x.extension = "EXTEND"; put(t, x.inputs[0], q); on = smooth(t,.88,.995,q.split()[2]); s = E(t, x.outputs[0], True).split()[0] - .5; T = now(t)["time"]; w0, k0, k1 = attr(t, "when", out="Fac"), attr(t, "base", out="Fac"), attr(t, "peak", out="Fac"); go = smooth(t, -.45, .05, T - w0) * (1. - .6 * smooth(t, .2, 3., T - w0)); k = k0 + (k1 - k0) * go
            cut = smooth(t, -.004, .008, s) * on; wear = smooth(t, .6, .72, mid * .6 + fine * .45) * .75; leaf = cut * (1. - wear * .8); c = mix(t, leaf, c * (1. - cut * .6), C_("#e8a43a")); hot = smooth(t, 0., .05, s); em = mix(t, hot, C_("#ff7a12"), C_("#ffc867")) * (leaf * (.37 + .53 * hot) + cut * .04) * k; halo = (s.min(0.) * 15.).exp() * on * (1. - cut); em = em + vec(t, 1., .42, .07) * (halo * k * .007 * (.4 + 1.1 * mid))
            # Soft northern light across the split faces, colder on the edges.
            sky = (n.dot((.55, -.65, .53))*.72 + .18).sat()
            rim = (1. - n.dot(node(t, "ShaderNodeNewGeometry", "Incoming", True)).abs()).sat() ** 2
            blue = vec(t,.028,.14,.21) * (rim * (.3+mid))
            green = vec(t,.004,.032,.028) * (sky*(.18+mid)*(.3+cav))
            emit_ = em + (blue + green) * (1. - cut)
            h = h * (1. - cut * .7) - smooth(t, -.006, .03, s) * on * .018
            rough = mix(t, leaf, rough, .38)
        return pbr(t, c, rough, h, spec=.5, emit=emit_, coat=(1. - white) * smooth(t, .55, .7, big) * .3)
    return make
def snow_(sparkle=1., scale=1.):
    """Old wind-packed snow: ripples across the wind, blue in its hollows, and here and there one crystal that catches the eye."""
    a, b = float(WIND[0]), float(WIND[1])
    def make(t):
        P, up = where_(t); q = vec(t, P.dot((a, b, 0.)), P.dot((-b, a, 0.)), P.split()[2]) * scale; big, rip, grain = noise(t, q * (.06, .16, .1), 1., 5, .6), noise(t, q * (.55, 2.3, 1.), 1., 5, .62), noise(t, P, 9., 4, .7); cav = attr(t, "cav", out="Fac"); c = mix(t, smooth(t, .3, .7, big * .6 + rip * .4), C_("#c3d0f0"), C_("#eef2ff")); h = big * .5 + rip * .11 + grain * .012
        if sparkle > 1:
            c = mix(t,attr(t,"track",out="Fac")*.77,c,C_("#385079"))
        b_ = t.nodes.new("ShaderNodeBsdfPrincipled"); put(t, b_.inputs["Base Color"], c); put(t, b_.inputs["Roughness"], .62); put(t, b_.inputs["Specular IOR Level"], .35); put(t, b_.inputs["Sheen Weight"], .25); put(t, b_.inputs["Subsurface Weight"], .35); put(t, b_.inputs["Subsurface Radius"], (.35, .5, .9)); put(t, b_.inputs["Subsurface Scale"], .12); n = t.nodes.new("ShaderNodeBump"); put(t, n.inputs["Height"], h); n.inputs["Strength"].default_value = .8; n.inputs["Distance"].default_value = 1.; t.links.new(n.outputs[0], b_.inputs["Normal"])
        if sparkle: eye = node(t, "ShaderNodeNewGeometry", "Incoming", True); far = node(t, "ShaderNodeCameraData", "View Distance"); cell = cellular(t, P, 34., out="Color").split(); d = cellular(t, P, 34.); tw = (cell[0] * 37. + eye.dot((23., 17., 29.))).fract(); put(t, b_.inputs["Emission Color"], vec(t, .75, .95, 1.) * (smooth(t, .965, 1., tw) * (1. - smooth(t, .08, .2, d)) * smooth(t, .45, .8, cell[1]) * (1. - smooth(t, 14., 45., far)) * sparkle)); b_.inputs["Emission Strength"].default_value = 1
        return b_.outputs[0]
    return make

# ---------------------------------------------------------------- straw rope and white paper
def twine(k, P, r, tint="#c9ad74", strands=3, lay=5.5, m=7, kind="straw", closed=False, thin=None):
    """Rope laid from strands that wind round one another along a path. thin gives its thickness along the way, for ropes that taper."""
    P = np.asarray(P, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(int(l[-1] / (r * 1.1)), 8); x = np.linspace(0, l[-1], n); Q = np.column_stack([np.interp(x, l, P[:, i]) for i in range(3)]); d = np.gradient(Q, axis=0)
    if closed: d[0] = d[-1] = Q[1] - Q[-2]
    d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; e = np.cross(d, UP); e /= np.linalg.norm(e, axis=1)[:, None] + 1e-9; u = np.cross(e, d); R = r * (np.ones(n) if thin is None else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(thin)), thin)); turns = round(l[-1] / (r * lay)); g = np.linspace(0, math.tau, m + 1)
    for j in range(strands):
        a = x / l[-1] * turns * math.tau + j / strands * math.tau; c = Q + (e * np.cos(a)[:, None] + u * np.sin(a)[:, None]) * (R * .52)[:, None]; k.sheet(c[:, None] + (e[:, None] * np.cos(g)[None, :, None] + u[:, None] * np.sin(g)[None, :, None]) * (R * .56)[:, None, None], tint, 0., True, kind)
class Papers:
    """All the zigzag papers and straw tassels of the place in one mesh that swings in one wind."""
    def __init__(s): s.v, s.f, s.h, s.p, s.c, s.n = [], [], [], [], [], 0
    def _put(s, V, hang, phase, tint): m = V.shape[1]; s.v.append(V.reshape(-1, 3)); s.f.append((np.arange(len(V) * m).reshape(-1, m) + s.n)); s.n += len(V) * m; s.h.append(np.asarray(hang).ravel()); s.p.append(np.full(len(V) * m, phase)); s.c.append(np.broadcast_to(C_(tint), (len(V) * m, 3)))
    def zigzag(s, at, x, out, w, H, r, flip=1):
        """at: where it is tied; x: the way along the rope; out: away from the stone."""
        n = 4; ph = r.uniform(0, 9); Q = []
        for j in range(n): x0, z0 = flip * (j * .4 - .62) * w, -j * H * .235; y = .1 * w * (j % 2); q = np.array([(x0, y, z0), (x0 + flip * w * .82, y + .16 * w, z0 - .05 * H), (x0 + flip * w * .82, y + .16 * w, z0 - .3 * H), (x0, y, z0 - .25 * H)]); Q.append(q)
        Q = np.array(Q); s._put(np.asarray(at) + Q[..., :1] * x + Q[..., 1:2] * out + Q[..., 2:] * UP, -Q[..., 2], ph, "#f4f1ea")
    def tassel(s, at, x, out, w, H, r, n=16):
        a, b = r.normal(0, .3, (n, 2)), r.normal(0, .5, (n, 2)); z = H * r.uniform(.7, 1., n); at = np.asarray(at); A, B = at + (a[:, :1] * x + a[:, 1:] * out) * w * .5, at + (b[:, :1] * x + b[:, 1:] * out) * w * .7 - UP * z[:, None]; e = np.asarray(x) * w * .06; s._put(np.stack([A - e, A + e, B + e * .5, B - e * .5], 1), np.stack([0 * z, 0 * z, z, z], 1), r.uniform(0, 9), "#b99a5e")
    def done(s, name):
        def make(t): c = attr(t, "tint"); P, up = where_(t); return surface(t, c * (.75 + .4 * noise(t, P, 6., 4, .6)), .8, spec=.2, through=.4, emit=c*(.12,.18,.23), thin=(1.05, 1., .92))
        o = mesh(name, np.concatenate(s.v), np.concatenate(s.f), material("Paper zigzags", make), False, None, {"hang": np.concatenate(s.h), "ph": np.concatenate(s.p), "tint": np.concatenate(s.c)}); g = Geo(name); T, h, p = g.T, g.at("hang"), g.at("ph"); x = g.pos.split(); gust = (T * 1.7 - x[0] * .11 - x[1] * .05).sin() * .5 + .5; k = h * (.2 + .34 * gust + .1 * (T * 6.1 + p * 3.).sin() + .05 * (T * 11.3 + p * 7.).sin()); g.move(offset=vec(g.t, float(WIND[0]), float(WIND[1]), 0.) * k + vec(g.t, 0., 0., 1.) * (k * k / (h + .02) * .45)); return g.on(o)

def circling_hawk(centre):
    """A broad-winged bird banking into a thermal, with splayed primary feathers."""
    k = Works(55)
    k.blob((0,0,0),(.21,.61,.22),"#372435",kind="cloth")
    k.blob((0,.237,.035),(.17,.206,.18),"#5c4035",kind="cloth")
    k.pole((0,.302,.024),(0,.38,-.016),.031,"#d59954",.002,6,kind="glaze")
    for sign in (-1,1):
        shoulder = np.array([[.044,.15,.035],[.32,.21,.15],[.61,.13,.17],[.76,.074,.13]])
        trailing = np.array([[.044,-.177,.02],[.32,-.225,.103],[.61,-.199,.135],[.76,-.108,.115]])
        k.sheet(np.stack([shoulder,trailing])*(sign,1.,1.),"#452b24",kind="cloth")
        for i in range(8):
            start = np.array([sign*.58,.111-.04*i,.147])
            end = np.array([sign*(.892+.075*np.sin(i*.72)),.124-.064*i,.092+.024*np.cos(i)])
            k.sheet(np.array([start,start+(0,-.066,0),end,end+(0,-.026,0)]).reshape(2,2,3),"#251c2a",kind="cloth")
    for j in range(-4,5):
        k.sheet([[(0,-.112,0),(.061,-.112,0)],[(.037*j-.03,-.523+.004*j*j,.05),(.037*j+.032,-.523+.004*j*j,.05)]],"#724633",kind="cloth")
    bird = k.done("Ridge hawk")
    orbit = bpy.data.objects.new("Thermal above the crest",None)
    S.collection.objects.link(orbit)
    orbit.location = centre
    bird.parent = orbit
    bird.location = (15,0,0)
    bird.rotation_euler = (.045,-.38,0)
    orbit.driver_add("rotation_euler",2).driver.expression = "3.48 + (frame-240)*0.019"
    bird.driver_add("location",2).driver.expression = "1.6*sin(frame*.026)"
    bird.driver_add("rotation_euler",1).driver.expression = "-.32+.12*sin(frame*.049)"

def crest_spray(x,y,z):
    """Find exposed crests in the mountain fan and blow snow from their lips."""
    columns = np.arange(x.shape[1])
    row = np.argmax((z-5)/np.maximum(1,y),axis=0)
    skyline = np.column_stack([a[row,columns] for a in (x,y,z)])
    angle = skyline[:,0]/skyline[:,1]
    height = skyline[:,2]/skyline[:,1]
    cards, paths = [], []
    rng = np.random.default_rng(14)
    for a,b in ((-.69,-.55),(-.53,-.4),(-.385,-.279),(-.26,-.2),(.29,.42),(.45,.58)):
        choices = np.flatnonzero((angle>a)&(angle<b))
        if not len(choices):
            continue
        summit = skyline[choices[height[choices].argmax()]]
        length = summit[1]*rng.uniform(.059,.105)
        path = []
        for t in np.linspace(0.,1.,9):
            p = summit+length*(np.array(WIND)*t + UP*(.24*np.sqrt(t)-.16*t*t))
            path.append(p)
            cards.append((p,length*(.19+.47*t),length*(.082+.24*t),.21*(1-t)**.7))
        paths.append(path)
    veils("Snow blown from the crags",cards,bare("Spindrift",veil_("#6675ac","#94bfd9",scale=.31,drift=8.)))
    gusts("High wind",paths,width=.49,speed=.14,color="#9fd2ec",power=.57,alpha=.38,window=.49,seed=49,curl=.22)
