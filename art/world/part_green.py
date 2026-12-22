# Green | living wood, understorey and the river stones. Executed after forge.py.
_gr_mats, _gr_cols = {}, {}
_gr_levels = ('far', 'forest', 'hero')
_gr_cherry = ('cherry', 'weeper')
_gr_tones = { # new growth, heart of the crown
    'ginkgo': ('#ffdf20', '#c88d04'), 'maple': ('#fa4812', '#860c0c'),
    'zelkova': ('#a5ba41', '#233c1a'), 'willow': ('#b6c956', '#2d511f'),
    'cherry': ('#fffbf6', '#f6c9d4'), 'matsu': ('#617d39', '#11251d'),
    'sugi': ('#547e43', '#11251c'), 'fir': ('#456959', '#112322'),
    'bamboo': ('#92b743', '#1f4117'), 'grass': ('#c1be56', '#40501d'),
    'fern': ('#9db63b', '#27461e'), 'reed': ('#edd491', '#73632d'),
    'moss': ('#9faf40', '#364616'), 'persimmon': ('#ff8622', '#ac2406')}

# Unit directions for rows of branch, blade or surface vectors.
def _gr_unit(p): return p / np.maximum(1.e-12, np.linalg.norm(p, axis=-1, keepdims=True))

# Positive angles turn from +x towards +y.
def _gr_dir(a): return np.stack([np.cos(a), np.sin(a), np.zeros_like(a)], -1)

# Interpolate a point along each of a batch of equally sampled paths.
def _gr_at(p, u):
    p = np.asarray(p); u = np.clip(u, 0., 1.) * (p.shape[-2] - 1); i = np.minimum(u.astype(int), p.shape[-2] - 2)
    k = (np.arange(len(p)),) if p.ndim == 3 else ()
    return p[k + (i,)] + (p[k + (i + 1,)] - p[k + (i,)]) * (u - i)[..., None]

# Let one colour, an array of copies or a per-vertex wash share a sheet.
def _gr_field(a, shape):
    a = np.asarray(C_(a) if isinstance(a, str) else a, 'f4')
    if a.shape == (shape[0], *shape[2:]): a = a[:, None]
    return np.broadcast_to(a, shape)

# Use the natural palette on a loose branch or an uncoloured stand.
def _gr_dye(t, key, d):
    def colour(name, neutral, default):
        x = inst(t, name); use = x.len().gt(.0001) * (x - neutral).len().gt(.0001)
        return mix(t, use, C_(default), x)
    top, low = _gr_tones[key]; a = colour('root', .3, low); b = colour('tip', .5, top)
    c = mix(t, smooth(t, .04, .98, d), a, b)
    if key == 'cherry': c = mix(t, .78, c, mix(t, d, C_(low), C_(top)))
    return c

# Warm through-light, waxy ribs and smaller veins in leaf coordinates.
def _gr_leafmat(t, key):
    u, v, w = attr(t, 'g_uv', out='Vector').split(); d = attr(t, 'deep', out='Fac'); o = own(t)
    c = attr(t, 'g_col', out='Vector'); petal = key in ('cherry','petal','lily','lotus','iris','pampas','hydrangea')
    if key in _gr_tones: c = c * _gr_dye(t, key, d)
    if key in ('wild fern', 'wild moss'):
        key = key[5:]; top, low = _gr_tones[key]; c = mix(t, d, C_(low), C_(top))
    if key == 'tray':
        p = node(t, 'ShaderNodeTexCoord', 'Object', True); a = noise(t, p, 19., 4, .67); f = noise(t, p, 160., 2)
        return pbr(t, c * (.32 + 1.25 * a) + vec(t, .32, .18, .05) * smooth(t, .67, .74, f), .28, f * .00035, coat=.31)
    if key == 'persimmon':
        a = noise(t, node(t, 'ShaderNodeTexCoord', 'Object', True), 98., 2)
        return pbr(t, c * (.9 + .2 * a), .37 + .15 * a, a * .00035, coat=.06)
    if key == 'moss':
        f = noise(t, node(t, 'ShaderNodeTexCoord', 'Object', True), 70., 3, .65)
        return pbr(t, c * (.36 + 1.1 * f), .95, f * .006, sheen=.15)
    n = (u * (27. if petal else 43.) + o * 18. + v * 4.).sin()
    mid = 1. - smooth(t, .006, .045, u.abs()); nerve = smooth(t, .88, 1., n) * .24
    if key in ('fern', 'zelkova', 'willow', 'grass', 'maple'):
        vein = (v * 48. - u.abs() * (4. - 2. * v) + n * .12).sin()
        nerve = nerve + smooth(t, .78, 1., vein) * (.3 - .21 * u.abs())
    relief = nerve + mid * (1. - v * .7)
    if key in ('hosta','fern','iris','reedleaf','lotus','ivy','weed','grass','reed','rice','blade','clover','lily'):
        p = node(t,'ShaderNodeTexCoord','Object',True)
        mottling = noise(t,p,21.,4,.66); grain = noise(t,p,182.,2,.55)
        c = c * (.61 + .51 * mottling + .29 * grain) * (1. - .31 * smooth(t,.62,.79,mottling))
        relief = relief + .19*grain + .13*w
    c = c * ((.84 if petal else .66) + o * (.28 if petal else .59)) * (.87 + .19 * v + .23 * relief)
    if key == 'maple': c = c * mix(t, o * o, (1., .68, .64), (1.04, 4.12, .54))
    if key == 'ginkgo': c = c * mix(t, o, (1., .86, .55), (1.1, 1.38, 1.3))
    return surface(t, c, .63, relief, .32, .00036, .24, .48 if petal or key in ('ginkgo', 'maple') else .31, thin=(1.55, 1.37, 1.18))

# The same channels are cut into the bole and followed here by finer fibres.
def _gr_barkmat(t, key):
    u, v, damp = attr(t, 'g_uv', out='Vector').split(); d = attr(t, 'deep', out='Fac'); c = attr(t, 'g_col', out='Vector')
    p = node(t, 'ShaderNodeTexCoord', 'Object', True); n = node(t, 'ShaderNodeNewGeometry', 'Normal', True)
    w = noise(t, vec(t, u * 3., v * .72, 0.), 1., 4, .59)
    uv = vec(t, u + w * .074, v, own(t) * 8.)
    fib = noise(t, uv * (89., 4., 1.), 1., 3, .66); flake = noise(t, uv * (15., 2.2, 1.), 1., 4, .6)
    if key == 'cane':
        stain = noise(t, vec(t, u * 14.,v * .91,0.), 1., 5, .66); grain = noise(t, uv * (244., 8., 1.), 1., 4)
        wax = smooth(t,.53,.66,stain*.62 + grain*.38)
        return pbr(t, c * (.44 + grain * .59 + flake * .41) + vec(t,.047,.054,.039)*wax, .42 + fib * .28, grain*.0014 + w*.0005, coat=.07)
    g = noise(t, p, 2.6, 5, .63); f = noise(t, p, 63., 4, .7)
    if key == 'cedar':
        # Interleaved strips a hand wide and taller than a door. Dark gaps, silvered edges, red where one has come away.
        wander = noise(t, vec(t, u * 1.1, v * .43, own(t) * 5.), 1., 3, .6); q = vec(t, u + (wander - .5) * .42 + (w - .5) * .1, v, own(t) * 8.)
        d1 = cellular(t, q * (8.6, .57, 1.), 1., 'DISTANCE_TO_EDGE'); d2 = cellular(t, q * (27., 1.5, 1.), 1., 'DISTANCE_TO_EDGE')
        tone = cellular(t, q * (8.6, .57, 1.), 1., out='Color').split()[0]; fine = noise(t, q * (150., 3.2, 1.), 1., 3, .7)
        gap = 1. - smooth(t, .01, .13, d1 + (fine - .5) * .07); slit = 1. - smooth(t, .0, .11, d2 + (fine - .5) * .08)
        c = c * (.3 + .92 * d) * (.5 + .62 * tone) * (.4 + 1.05 * fine) * (.8 + .4 * f) * (1. - gap * .86) * (1. - slit * .5)
        c = mix(t, smooth(t, .62, .9, tone * .6 + fine * .42) * (1. - gap) * .5, c, (.23, .2, .165)); c = mix(t, smooth(t, .8, .93, 1. - tone + (fine - .5) * .2) * .55, c, (.2, .062, .02))
        h = (1. - gap) * (.011 + .013 * tone) - slit * .004 + fine * .0052 + f * .0011
        damp = damp + .25 * n.dot((-.34, -.56, .74)) + .12 * climate(t, 'moss'); moss = smooth(t, .92, 1.24, damp + (g - .5) * 1.7 + (f - .5) * .5 - gap * .12)
        c = mix(t, moss, lichen(t, p * 1.6, c, .4), mix(t, smooth(t, .28, .76, f), (.012, .021, .006), (.13, .185, .022))); wet = climate(t, 'wet')
        return pbr(t, c * (1. - .3 * wet), .84 - .42 * wet + gap * .1, h + moss * (.012 + f * .008), spec=.26, coat=.14 * wet, sheen=moss * .18)
    cleft = (1. - smooth(t, 0., .075, cellular(t, uv * (13., 1.8, 1.), 1., 'DISTANCE_TO_EDGE'))) * smooth(t, .26, .62, w)
    c = c * (.23 + 1.06 * d) * (.08 + 1.02 * flake + fib * .77) * (.67 + .7 * f) * (1. - cleft * .72)
    h = fib * .006 + flake * .024 - cleft * .011 + f * .0048
    if key == 'prunus':
        slits = (1. - smooth(t, .12, .24, cellular(t, vec(t, u * 7., v * 61. + fib * .5, w)))) * d
        c = mix(t, slits, c, (.41, .25, .15)); h = h + slits * .003
    damp = damp + .25 * n.dot((-.34, -.56, .74)) + .12 * climate(t, 'moss')
    moss = smooth(t, .86, 1.19, damp + (g - .5) * 1.5 + (f - .5) * .58)
    c = mix(t, moss, lichen(t, p * 1.6, c, .45), mix(t, smooth(t, .28, .76, f), (.014, .023, .006), (.16, .21, .022)))
    wet = climate(t, 'wet'); return pbr(t, c * (1. - .3 * wet), .87 - .4 * wet, h + moss * (.013 + f * .008), spec=.23, sheen=moss * .18)

# Shared materials are only built for parts that were requested.
def _gr_mat(key):
    if not isinstance(key, str): return key
    if key not in _gr_mats:
        def make(t):
            if key in ('bark', 'cane', 'prunus', 'cedar'): return _gr_barkmat(t, key)
            if key.startswith('ground '): return _gr_floor(t,key[7:])
            if key.startswith('stone '): return _gr_stonemat(t, key[6:])
            if key == 'solid':
                p = node(t, 'ShaderNodeTexCoord', 'Object', True); w = noise(t, p, 37., 3, .66)
                return surface(t, attr(t, 'g_col', out='Vector') * (.74 + .43 * w + .12 * own(t)), .78, w, .3, .0026, .22)
            if key == 'snow':
                f = noise(t, node(t, 'ShaderNodeTexCoord', 'Object', True), 9., 5, .66)
                return pbr(t, mix(t, f, (.55, .66, .77), (.97, .98, 1.)), .66, f * .018, sheen=.12)
            return _gr_leafmat(t, key)
        _gr_mats[key] = material('Grove / ' + key, make)
    return _gr_mats[key]


class _Gr:
    """One mixed triangle/quad mesh per specimen; copies stay cheap in Plant."""
    # Keep the pattern of the grain independent of the branching seed.
    def __init__(self, seed, lod='hero'):
        self.lod = _gr_levels.index(lod); self.seed = seed; self.r = np.random.default_rng(seed)
        self.ink = np.random.default_rng(seed + 213); self.v = []; self.f = []; self.a = []; self.mats = []; self.n = self.faces = 0

    # Lay n pieces down at once, sharing topology and local coordinates.
    def add(self, v, f, mat, c=(1., 1., 1.), d=.6, uv=(0., 0., 0.), soft=True):
        v = np.asarray(v, 'f4'); f = np.asarray(f, 'i4')
        if v.ndim == 2: v = v[None]
        n, m, _ = v.shape
        if not n or not f.size: return
        if mat not in self.mats: self.mats.append(mat)
        q = (f[None] + (self.n + np.arange(n, dtype='i4') * m)[:, None, None]).reshape(-1, f.shape[1])
        self.f.append((q, self.mats.index(mat), soft)); self.v.append(v.reshape(-1, 3))
        self.a.append((_gr_field(c, v.shape).reshape(-1, 3), _gr_field(d, (n, m)).ravel(), _gr_field(uv, v.shape).reshape(-1, 3), np.repeat(self.ink.random(n, dtype='f4'), m)))
        self.n += n * m; self.faces += len(q)

    # File a whole tree or plant under one origin. No operators or temporary objects.
    def done(self, name, col=None, scale=1., at=(0., 0., 0.)):
        v = np.concatenate(self.v); v *= scale; v += at
        me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
        q = np.concatenate([f.ravel() for f, _, _ in self.f]); me.loops.add(len(q)); me.loops.foreach_set('vertex_index', q)
        m = np.concatenate([np.full(len(f), f.shape[1], 'i4') for f, _, _ in self.f]); me.polygons.add(self.faces)
        me.polygons.foreach_set('loop_start', (np.cumsum(m) - m).astype('i4'))
        for key in self.mats: me.materials.append(_gr_mat(key))
        me.polygons.foreach_set('material_index', np.concatenate([np.full(len(f), j, 'i4') for f, j, _ in self.f]))
        for a, x in zip(('g_col', 'deep', 'g_uv', 'own'), zip(*self.a)):
            x = np.concatenate(x); vec_ = x.ndim > 1
            me.attributes.new(a, 'FLOAT_VECTOR' if vec_ else 'FLOAT', 'POINT').data.foreach_set('vector' if vec_ else 'value', x.ravel())
        me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.concatenate([np.full(len(f), s, bool) for f, _, s in self.f]))
        o = bpy.data.objects.new(name, me); (col or S.collection).objects.link(o); o['h'] = float(v[:, 2].max())
        if self.faces >= 1000: said(name, f'{self.faces:,} faces', np.round(np.ptp(v, axis=0), 2), 'm')
        return o


# A grid wrapped at its last column; outward when rows travel up the stem.
def _gr_rings(n, m):
    i = np.arange((n - 1) * m); j = i + 1 - m * (i % m == m - 1)
    return np.stack([i, j, j + m, i + m], 1)

# Parallel transport avoids the half twist at vertical bends in a root.
def _gr_axes(p):
    z = _gr_unit(np.gradient(p, axis=1)); e = np.empty_like(z); x = np.where(np.abs(z[:, 0, :1]) < .82, (1., 0., 0.), (0., 1., 0.))
    for i, d in enumerate(z.swapaxes(0, 1)):
        x = _gr_unit(x - d * np.sum(x * d, 1, keepdims=True)); e[:, i] = x
    return e, np.cross(z, e)

# Twigs, stalks and switch ends swept in a batch. Radius per path or per ring.
def _gr_stems(k, p, radius, c, m=4, mat='solid', d=.55, taper=.12):
    p = np.asarray(p, float).reshape(-1, *np.shape(p)[-2:]); n, l = p.shape[:2]
    if not n: return
    if np.ndim(radius) < 2: radius = np.asarray(radius).reshape(-1, 1) * np.linspace(1., taper, l)
    a = np.arange(m) * (math.tau / m); x, y = _gr_axes(p)
    v = p[:, :, None] + np.asarray(radius)[..., None, None] * (x[:, :, None] * np.cos(a)[:, None] + y[:, :, None] * np.sin(a)[:, None])
    k.add(v.reshape(n, -1, 3), _gr_rings(l, m), mat, c, d)

# Raised, interwoven grain. The main flutes run straight into the buttresses.
def _gr_rind(k, p, radius, m, c, roots=None, mat='bark', plait=False, damp=.2):
    p = np.asarray(p, float); n = len(p); radius = np.broadcast_to(radius, (n,)); a = np.arange(m) * (math.tau / m)
    x, y = _gr_axes(p[None]); axis = x[0, :, None] * np.cos(a)[:, None] + y[0, :, None] * np.sin(a)[:, None]
    u = np.broadcast_to(a * radius[0], (n, m)); v = np.cumsum(np.r_[0., np.linalg.norm(np.diff(p, axis=0), axis=1)])[:, None]
    R = radius[:, None]; scale = np.sqrt(radius[0] + .04); w = k.r.uniform(0, math.tau, 4)
    b = a + .09 * np.sin(v * .65 / scale + w[0] + np.sin(a * 4.)) + .05 * np.sin(v * 1.48 / scale + a * 3 + w[1])
    grain = np.sin(b * 7 + w[1]) + .55 * np.sin(b * 11 - w[0]) + .4 * np.sin(b * 3 + w[2]); flutes = 0.
    if roots is not None:
        flutes = sum(np.maximum(np.cos(a - t + v * .045 / scale), 0.) ** 31 for t in roots) * np.exp(-v / (2.65 * radius[0]))
    j = max(6, min(m // 4, int(38 * scale))); warp = b * j + np.sin(b * 5. - v / scale) * 2.
    rib = (.5 + .5 * np.sin(warp)) ** .32
    if plait: rib = np.maximum(rib * .82, (.5 + .5 * np.sin(a * (j - 6) + 1.3 * v + 2.8 * np.sin(b * 6.))) ** 1.8)
    fur = np.sin(warp * 2 + np.sin(b * 15. + w[2]) * 3. + v * 3.4 / scale)
    wet = damp + .45 * np.exp(-v / (1.85 * radius[0])) + axis[..., 2] * .27 + .12 * np.sin(b * 3 + w[0])
    h = R * (1. + grain * .054 + .57 * flutes + ((.108 if plait else .126) * (rib - .65) + .02 * fur) / (scale + .47))
    if m > 40:
        h += perlin3(np.cos(b) * j, np.sin(b) * j, v * 3 / scale, k.seed + 9) * R * .033 / scale
        band = perlin2(u * 8. / scale, v * .93 / scale, k.seed + 19)
        lean = (9.4, .62, 1.5) if mat == 'cedar' else (6., 1.5, .4); x, y = np.broadcast_arrays((u * lean[0] + band * lean[2]) / scale, (v * lean[1] - band * .22) / scale)
        d0, d1, colour = cells2(x, y, k.seed + 20)
        seam = ss(.15, 0., d1 - d0); h += R * (.026 if plait else .036) / scale * (colour - .5 - seam * 1.3); rib -= seam * .54
    Q = p[:, None] + axis * h[..., None]; uv = np.stack(np.broadcast_arrays(u, v, wet), -1)
    base = np.clip(.66 + (rib - .64) * .95 + fur * .095 + grain * .08, .03, 1.)
    k.add(Q.reshape(-1, 3), _gr_rings(n, m), mat, c, base.reshape(1, -1), uv.reshape(1, -1, 3))
    return Q

# Lobed domes, fruit and small stones, with optional longitudinal ribs.
def _gr_ovals(k, p, size, c, mat='solid', rows=6, m=8, d=.55, ribs=0, axis=None):
    p = np.asarray(p).reshape(-1, 3); n = len(p); a = np.arange(m) * math.tau / m; b = np.linspace(-1.556, 1.556, rows)
    r = np.cos(b)[:, None] * (1. + ((.037 if mat == 'persimmon' else .09) * np.cos(a * ribs) if ribs else 0.)); u = np.sin(b)[:, None] + 0 * a
    v = np.stack([r * np.cos(a), r * np.sin(a), u], -1).reshape(1, -1, 3) * np.broadcast_to(size, (n, 3))[:, None]
    if axis is not None:
        z = _gr_unit(axis); x = _gr_unit(np.cross(z, np.where(abs(z[:, :1]) < .9, (1., 0., 0.), (0., 1., 0.))))
        v = v @ np.stack([x, np.cross(z, x), z], 1)
    k.add(p[:, None] + v, _gr_rings(rows, m), mat, c, d)

# Flat or folded blade from a bent spine and full widths. Side points left.
def _gr_strip(k, p, side, width, mat, c=(1., 1., 1.), d=.7, fold=0., up=UP):
    p = np.asarray(p); n, l = p.shape[:2]; nr = 3 if fold else 2
    x = np.linspace(-1., 1., nr); u = np.linspace(0., 1., l); w = np.broadcast_to(width, (n, l)) * .5
    side = np.asarray(side).reshape(n, -1, 3); up = np.asarray(up).reshape(-1, 1, 3)
    edge = side[:, :, None] * x[:, None] + up[:, :, None] * (abs(x) * fold)[:, None]
    Q = p[:, :, None] + edge * w[..., None, None]
    uv = np.stack(np.broadcast_arrays(x, u[:, None], 0.), -1).reshape(1, -1, 3)
    if np.ndim(d) == 2: d = np.repeat(d, nr, 1)
    k.add(Q.reshape(n, -1, 3), grid(l, nr), mat, c, d, uv)

# Flared trunk, finger roots and thinner returning roots on the soil line.
def _gr_base(k, p, radius, c, kind, roots=9):
    r, l = k.r, k.lod; big = kind == 'sugi'; mat = 'prunus' if kind in _gr_cherry else ('cedar' if big else 'bark')
    a = np.arange(roots) * (math.tau / roots) + r.normal(0, .12, roots); R = radius[0]
    if not l:
        _gr_stems(k, _gr_at(p,np.linspace(0.,1.,9)), R, c, 5); return
    Q = _gr_rind(k, p, radius, (34 if not big else 54) if l == 1 else (312 if big else 176), c, a, mat, big, .31)
    for i, b in enumerate(a):
        f, s = _gr_dir(b), _gr_dir(b + math.pi / 2); v = r.uniform(3.1, 6.2) if R > .06 else r.uniform(2.4, 3.25); e = r.uniform(-.78, .78); g = r.uniform(.75, 1.23)
        path = bend_([R * q + p[0] * (1., 1., 0.) for q in (f * .03 + UP * (1.72 * g), f * .9 + UP * (.83 * g), f * 1.56 + s * e * .35 + UP * .19, f * (.55 * v) + s * e + UP * .07, f * (.84 * v) + s * e * .67 + UP * .015, f * v + s * e - UP * .31)], 10 if l == 1 else 45)
        t = np.linspace(0, 1, len(path)); rad = R * g * (.55 * (1 - t) ** 1.1 + .035) * ss(-.11, .16, t)
        _gr_rind(k, path, rad, 8 if l == 1 else (56 if big else 28), c, mat=mat, damp=.64)
        if l == 2 and R > .06:
            for flip in (-1, 1):
                q = path[r.integers(19, 31)]; z = f + s * flip * r.uniform(.45, 1.2)
                arm = bend_([q, q + z * R * .43, q + z * R - UP * .076 * R, q + (z + f) * R - UP * .42 * R], 14)
                _gr_rind(k, arm, R * np.linspace(.124, .01, len(arm)), 11, c, mat=mat, damp=.58)
    if l == 2:
        if R > .06: _gr_onwood(k, Q, R, big)
        if big: _gr_splints(k, Q)
        _gr_scar(k, Q, R, (.39,.53,.67,.785) if big else (.29,.42,.68), R < .06)
    return Q

# Broken stags and the smaller dead fork that remains below each one.
def _gr_snags(k, p, h, w, c, count=14):
    r = k.r; n = count if k.lod == 2 else count // 2; a = r.uniform(0, math.tau, n)
    b = _gr_at(p, r.uniform(.22, .95, n)); f = _gr_dir(a); s = _gr_dir(a + math.pi / 2)
    L = w * r.uniform(.067, .26, (n, 1)); end = b + L * (f + UP * r.uniform(-.72, 1.04, (n, 1)))
    path = _gr_bows(r, b, end, L * (s * .09 - UP * .14), 12, .085)
    R = np.minimum(L[:, 0] * .062, h * .0054); tip = r.uniform(.13, .52, n)
    for Q, rr, e in zip(path, R, tip):
        _gr_rind(k, Q, rr * np.interp(np.linspace(0, 1, len(Q)), (0., .22, .5, .83, 1.), (1.4, 1., .78, e, e * .84)), 10, c, damp=.35)
    _gr_ovals(k, end, (R * tip)[:, None] * (.86, .86, .45), '#ad8464', rows=4, m=7, axis=end - path[:, -2])
    if k.lod == 2:
        q = path[:, [4, 7, 9]].reshape(-1, 3); d = np.repeat(f, 3, 0) * .53 + ball(len(q), r)
        d *= np.repeat(L, 3, 0) * r.uniform(.14, .52, (len(q), 1))
        Q = _gr_bows(r, q, q + d, ball(len(q), r) * np.repeat(L, 3, 0) * .063, 6)
        _gr_stems(k, Q, np.repeat(R, 3) * .31, '#554338', 5, taper=.16)
        side, _, _ = _gr_split(k, Q, np.repeat(a, 3), 3, np.repeat(L[:, 0], 3) * .085, .59, 2.4, .85, 4)
        _gr_stems(k, side, np.repeat(R, 9) * .084, '#634d38', 3)

# Bow a set of leader paths out into elbows with a change of direction at the fork.
def _gr_bows(r, b, end, bow, n, kink=.07):
    u = np.linspace(0, 1, n)[None, :, None]; delta = (end - b)[:, None]; length = np.linalg.norm(delta, axis=2, keepdims=True)
    h = r.normal(0, kink, (len(b), 1, 3)); v = r.normal(0, kink * .46, h.shape)
    return b[:, None] + delta * u + 4 * u * (1 - u) * (bow[:, None] + length * (np.sin(u * 6.) * h + np.sin(u * 10.) * v))

# Fork an entire order of limbs, attaching the last fork to the parent's tip.
def _gr_split(k, path, angles, count, reach, rise, turn=1.15, depth=.32, n=6):
    r = k.r; b = len(path); j = np.repeat(np.arange(b), count); N = len(j); i = np.tile(np.arange(count), b)
    u = (i + r.uniform(.33, 1., N)) / count; t = np.where(i == count - 1, 1., .28 + .7 * u)
    q = _gr_at(path[j], t); a = angles[j] + np.where(i % 2, 1, -1) * r.uniform(.25, turn, N) * np.where(i == count - 1, .61, 1.)
    L = np.broadcast_to(reach, (b,))[j] * r.uniform(.66, 1.25, N) * (1.13 - .24 * t)
    end = q + (_gr_dir(a) + UP * r.normal(rise, depth, (N, 1))) * L[:, None]
    bow = (UP * r.uniform(-.1, .18, (N, 1)) + r.normal(0, .053, (N, 3))) * L[:, None]
    return _gr_bows(r, q, end, bow, n), a, L

# At ridge distance keep the big lobes of each spray and break the rims in two planes.
def _gr_cloud(k, p, L, flat, key, d):
    r = k.r; n = len(p); m = 20; L = np.broadcast_to(L, (n,)); i = np.repeat(np.arange(n), m)
    a = np.arange(len(i)) * 2.39996 + r.normal(0.,.41,len(i)); z = r.uniform(-1.1,1.2,len(i))
    f = _gr_dir(a) + z[:, None] * UP; side = _gr_dir(a + math.pi/2) + UP * r.normal(0.,.57,(len(i),1))
    x = (1. - .32 * np.abs(z))[:,None] * f * r.uniform(.68,1.35,(len(i),1))
    mid = x * .32 + ball(len(i),r) * .16; y = side * r.uniform(.24,.55,(len(i),1))
    V = np.stack([-x*.12,mid-y,x,mid+y],1) * (1.,1.,flat)
    shade = np.clip(np.asarray(d)[i] + .29*z + r.normal(0.,.15,len(i)),.07,1.)
    k.add(p[i,None] + V * L[i,None,None],[(0,1,2,3)],key,d=shade,soft=False)

# Thin petioles, a real cleft in each fan, seven tapered lobes on each maple star.
def _gr_autumn(k, p, direction, normal, length, key, d, c=(1., 1., 1.), stems=True):
    n = len(p); f = _gr_unit(direction); s = _gr_unit(np.cross(normal, f)); z = np.cross(f, s)
    m = 7 if key == 'maple' else 8; L = np.asarray(length).reshape(-1, 1, 1); stem = .27 if key == 'maple' else .31
    if stems:
        o = s * L[:, 0] * .011; e = p + f * L[:, 0] * (stem + .02)
        k.add(np.stack([p - o, e - o, e + o, p + o], 1), [(0, 1, 2, 3)], 'solid', '#a54315' if key == 'maple' else '#cd7b13')
    else: stem = 0.
    if key == 'maple':
        a = np.arange(2 * m + 1) * .302 - 2.114; R = np.array([.15, .5, .29, .81, .43, .97, .4, 1.1, .43, .92, .39, .81, .25, .46, .13]); i = np.arange(m) * 2 + 1
        q = np.stack([0 * i, i, i + 1, i + 2], 1); fold = .115 * np.cos(a * 10.4) * R - .21 * R ** 2
    else:
        a = np.linspace(-1.09, 1.09, m + 1); R = np.array([.87, .97, 1., .96, .72, 1., .98, .91, .82]); i = np.arange(m) + 1
        q = np.stack([0 * i, i, i + 1], 1); fold = np.sin(a * 10.2) * .055 + .16 * a ** 2 - .18
    x, y = np.r_[0., R * np.cos(a)], np.r_[0., R * np.sin(a)]; b = np.r_[0., fold]
    X = L * (stem + (1. - stem) * x[:, None]); Y = L * (1. - stem) * y[:, None]
    Z = L * (b[:, None] + y[:, None] * k.r.uniform(-.08, .08, (n, 1, 1))) * (.8 if stems else .36)
    V = p[:, None] + X * f[:, None] + Y * s[:, None] + Z * z[:, None]
    k.add(V, q, key, c, d, np.stack([np.r_[0., a / a[-1]], x, x * 0.], 1)[None])

# Short paired leaves emerge directly from the switches rather than a floating shell.
def _gr_spray(k, path, a, L, key, h, depth):
    r = k.r; hero = k.lod == 2; gold = key == 'ginkgo'; star = key == 'maple'
    m = (15 if gold or star else 27) if hero else 16; n = len(path) * m; j = np.repeat(np.arange(len(path)), m)
    u = np.tile(np.linspace(.08, 1., m), len(path)) + r.normal(0, .025, n); q = _gr_at(path[j], u)
    angle = a[j] + np.where(np.arange(n) % 2, 1., -1.) * r.uniform(.3, 1.84, n) * (1.3 - u * .5)
    normal = UP + r.normal(0, .56 if gold else .42, q.shape); f = _gr_dir(angle) + UP * r.normal(.035 if gold else -.075, .46 if gold else .29, (n, 1))
    length = (h * (.0091 if gold else .0155 if star else .011)) * r.uniform(.69, 1.33, n) * (1. if hero else 2.12)
    d = np.clip(depth[j] + .18 * (u - .45) + r.normal(0, .112, n), .04, 1.)
    if hero and (gold or star):
        dye = (1., 1., 1.)
        if star:
            warm = ss(.4, .87, depth[j]); dye = np.stack([.9 + warm * .18, .32 + 3.1 * warm ** 2, 1. - warm * .4], 1)
        _gr_autumn(k, q, f, normal, length, key, d, dye)
    elif hero:
        t = np.array((.0, .22, .5, .76, 1.))[None, :, None]; P = q[:, None] + length[:, None, None] * (f[:, None] * t - UP * t ** 2 * .3)
        _gr_strip(k, P, _gr_unit(np.cross(normal, f)), length[:, None] * (.012, .48, .52, .32, .01), key, d=d)
    else:
        V = leaves_(q, f, normal, length, length * (1.22 if star else 1. if gold else .64), .22)
        k.add(V, [(0, 1, 2, 3)], key, d=d, uv=[[(0, 0, 0), (1, .5, 0), (0, 1, 0), (-1, .5, 0)]])

# A second wind catches the dry leaves on the ground in scalloped drifts.
def _gr_fall(k, radius, key, n):
    r = k.r; a = r.uniform(-math.pi, math.pi, n); L = radius * (r.random(n) ** .69 * .96 + .14) * (1. + .22 * np.cos(a - .2) + .1 * np.sin(a * 7.))
    p = _gr_dir(a) * L[:, None]; p[:, 2] = r.uniform(.002, .009, n); f = _gr_dir(r.uniform(-3., 3., n)) + UP * r.uniform(.04, .19, (n, 1))
    _gr_autumn(k, p, f, UP, r.uniform(.075, .155, n), key, r.uniform(.25, 1., n), r.uniform(.53, 1., (n, 1)) * (1., .8, .43))

# The primary scaffold: uprights for ginkgo, flattened elbows for maple, a vase for zelkova.
def _gr_leaders(k, kind, h, wide, limbs):
    r, l = k.r, k.lod; gold = kind == 'ginkgo'; star = kind == 'maple'; vase = kind == 'zelkova'; rain = kind in ('weeper', 'willow')
    c = {'ginkgo':'#79604a', 'maple':'#5e4c44', 'zelkova':'#776956', 'willow':'#64523c', 'persimmon':'#574134'}.get(kind, '#513937')
    H = h * (.903 if gold else .59 if vase else .54 if rain else .7); R = h * (.033 if gold else .038 if vase else .052 if rain else .044)
    u = np.array([-.025, .045, .155, .29, .48, .75, 1.]); turn = r.uniform(-.85, .85)
    a = _gr_dir(turn); s = _gr_dir(turn + math.pi / 2); sway = h * (.025 if gold else .078 if not rain else .109)
    piv = UP * H * u[:, None] + sway * (a * np.array([0., .03, .26, .82, .69, -.11, .27])[:, None] + s * (u * np.sin(u * 7.) * .69)[:, None])
    piv[2:] += r.normal(0, .15, (5, 3)) * sway; p = bend_(piv, (16, 34, 146)[l]); v = np.linspace(0., 1., len(p))
    rad = R * np.interp(v, (0, .18, .43, .6, .78, 1), (1., .86, .81, .69, .43, .055))
    _gr_base(k, p, rad, c, kind)
    t = np.linspace(0., 1., limbs); a = np.arange(limbs) * 2.39996 + r.normal(0., .34, limbs) + turn
    start = np.clip((.33 if gold else .37 if star else .42) + t * (.67 if gold else .63) + r.uniform(-.036, .036, limbs), .3, 1.); start[-1] = 1.
    q = _gr_at(p, start); f = _gr_dir(a); s = _gr_dir(a + math.pi / 2)
    if gold: shape = .72 + .27 * np.sin(t * math.pi * 1.14) - .55 * t ** 3; z = .33 + .57 * t ** .91
    elif vase: shape = .98 - .82 * t ** 2.6; z = .55 + .32 * t ** .74
    elif rain: shape = .95 - .68 * t ** 2.1; z = .44 + .41 * t ** .74
    else: shape = .96 - .81 * t ** 2.05; z = .305 + .57 * t ** .76
    L = wide * shape * r.uniform(.56, .87, limbs); z = np.maximum(z + r.normal(0., .029 if gold else .043, limbs), q[:, 2] / h + (.015 if star else .032))
    end = q + f * L[:, None]; end[:, 2] = z * h
    bow = s * r.normal(0, .11, (limbs, 1)) + UP * r.uniform(-.12, .16, (limbs, 1))
    if vase or gold: bow -= f * (.16 if vase else .1)
    if vase: bow += s * r.normal(0., .102, (limbs, 1))
    if rain: bow += UP * .24
    b = _gr_bows(r, q, end, bow * L[:, None], (5, 9, 33)[l], .039 if gold else .054)
    B = R * (.43 - .34 * t ** 1.6) * r.uniform(.77, 1.16, limbs); B[-1] *= .49
    if l == 2:
        for arm, rr in zip(b, B):
            rad = rr * np.interp(np.linspace(0, 1, len(arm)), (0, .15, .41, .68, 1.), (1.3, .98, .82, .51, .17))
            _gr_rind(k, arm, rad, 22, c, mat='prunus' if kind in _gr_cherry else 'bark', damp=.34)
    else: _gr_stems(k, b, B, c, 4 if not l else 7)
    if l: _gr_snags(k, p, h, wide, c)
    return b, a, B, c

# Crown architecture shared by the spreading autumn species, birds' fruit and cherries.
def _gr_broad(k, kind, h, wide, limbs, litter=False, split=None):
    r, l = k.r, k.lod; gold = kind == 'ginkgo'; star = kind == 'maple'; key = 'cherry' if kind in _gr_cherry else kind
    b, a, B, c = _gr_leaders(k, kind, h, wide, limbs)
    if not l:
        m = min(5, 82 // limbs); p, a, L = _gr_split(k, b, a, m, wide * .26, .29, 1.57, .47, 3)
        if kind == 'persimmon':
            _gr_stems(k, p, wide * .009, c, 3); _gr_ovals(k, p[:, -1], .012 * h, '#f56e18', rows=3, m=4); return
        centre = p[:, -1]; flat = .48 if star else 1.21 if gold else .83
        if kind in ('weeper', 'willow'):
            flat = .72; j = np.repeat(np.arange(len(p)),4); f = ball(len(j),r) * (.14*wide,.14*wide,0.)
            foot = centre[j]; end = foot + f; end[:,2] *= r.uniform(.12,.73,len(j)); s = _gr_dir(r.uniform(0.,math.tau,len(j))) * wide*.058
            k.add(np.stack([foot,foot+f+s, end,foot+f-s-UP*.12*h],1),[(0,1,2,3)],key,d=r.uniform(.21,.76,len(j)))
        if split: wood = k.done(split + ' wood'); k = _Gr(k.seed + 7, 'far')
        _gr_cloud(k, centre, wide * r.uniform(.2, .39, len(p)), flat, key, np.clip(centre[:, 2] / h + r.normal(0, .15, len(p)), .18, .99))
        if split: return k.done(split + ' flowers'), wood
        return
    fine = l == 2; m = 6 if fine else 5; depth = .19 if star else .5 if gold else .33
    reach = wide * (.225 if gold else .27 if star else .244); rise = .51 if gold else .19 if star else .4
    b, a, L = _gr_split(k, b, a, m, reach, rise, 1.4, depth, 10 if fine else 5)
    R = np.repeat(B, m) * np.tile(np.linspace(.42, .16, m), limbs); _gr_stems(k, b, R, c, 7 if fine else 4)
    m = 5 if fine else 4; b, a, L = _gr_split(k, b, a, m, wide * .158, rise * .64, 1.68, depth * 1.24, 7 if fine else 4)
    _gr_stems(k, b, np.repeat(R, m) * .32, c, 5 if fine else 3)
    if kind == 'persimmon': _gr_fruit(k, b, a, h, c); return
    m = 9 if fine else 6; b, a, L = _gr_split(k, b, a, m, wide * (.116 if gold else .1), .07, 2.08, depth * 1.48, 4 if fine else 3)
    _gr_stems(k, b, L * .0094, '#68442b', 3)
    height = b[:, -1, 2] / h; outward = np.linalg.norm(b[:, -1, :2], axis=1) / wide
    shade = np.clip(.05 + .62 * height + .32 * outward + fbm3(*(b[:, -1].T / (wide * .42)), 3, k.seed) * .39, .07, 1.)
    if key == 'cherry': _gr_bloom(k, b, shade, h)
    else: _gr_spray(k, b, a, L, key, h, shade)
    if gold and litter: _gr_fall(k, wide * .78, key, 1750 if fine else 270)

# A tall old ginkgo; wide is crown radius. Litter assumes level ground at the foot.
def ginkgo(name, h=25., wide=8., col=None, seed=0, lod='hero', litter=True):
    k = _Gr(seed, lod); _gr_broad(k, 'ginkgo', h, wide, 16, litter); return k.done(name, col)

# Spreading Japanese maple with flattened sprays, rooted at the origin.
def mapletree(name, h=9., wide=5.6, col=None, seed=0, lod='hero'):
    k = _Gr(seed, lod); _gr_broad(k, 'maple', h, wide, 15); return k.done(name, col)

# Mature zelkova, a wide vase seen from any side.
def zelkova(name, h=22., wide=13.7, col=None, seed=0, lod='hero'):
    k = _Gr(seed, lod); _gr_broad(k, 'zelkova', h, wide, 16); return k.done(name, col)

# Overlapping rhomboid scales spiral around a tapered, woody cone. Points are stems.
def _gr_cones(k, p, axis, length, n=38):
    p = np.asarray(p).reshape(-1, 3); a = _gr_unit(np.broadcast_to(axis, p.shape)); r = k.r
    L = np.broadcast_to(length, (len(p),))[:, None]; x = _gr_unit(np.cross(a, np.where(abs(a[:, :1]) > .84, (0., 1., 0.), (1., 0., 0.))))
    _gr_ovals(k, p + a * L * .46, L * (.19, .19, .45), '#4d2c18', axis=a)
    u = np.linspace(.04, .94, n)[None, :, None]; t = np.arange(n) * 2.39996 + r.uniform(0., 6., (len(a), 1))
    f = x[:, None] * np.cos(t)[..., None] + np.cross(a, x)[:, None] * np.sin(t)[..., None]; s = np.cross(a[:, None], f)
    foot = p[:, None] + L[:, None] * (u * a[:, None] + .097 * f); w = L[:, None] * (.54 + .56 * np.sin(u * math.pi))
    Q = foot + w * (f * (.23 - .087 * u) + a[:, None] * (.085 + .1 * u)); rim = Q + w * (f * .014 + a[:, None] * .075)
    V = np.stack([foot - s * w * .04, Q - s * w * .108, Q + s * w * .108, foot + s * w * .04, rim + s * w * .077, rim - s * w * .077], 2)
    col = np.array(C_('#835634')) * r.uniform(.48, 1.38, (len(p) * n, 1)); k.add(V.reshape(-1, 6, 3), [(0, 1, 2, 3), (1, 5, 4, 2)], 'solid', col, soft=False)

# Radial brushes of rising pine needles or pendent fir combs along each side shoot.
def _gr_brush(k, path, key, length, count, width, d, mat=None):
    r = k.r; pine = key == 'matsu'; n = len(path); j = np.repeat(np.arange(n), count); N = len(j)
    u = ((np.arange(N) % count + r.random(N)) / count) ** .8; p = _gr_at(path[j], u)
    z = _gr_unit(path[:, -1] - path[:, 0]); x = _gr_unit(np.cross(z, np.where(abs(z[:, 2:]) < .94, UP, (1., 0., 0.))))
    a = r.uniform(-math.pi, math.pi, (N, 1)); spoke = x[j] * np.cos(a) + np.cross(z, x)[j] * np.sin(a)
    growth = (.22 + .75 * u[:, None] ** 2) * z[j] + spoke * r.uniform(.35, 1.18, (N, 1))
    f = _gr_unit(growth + UP * (.72 if pine else -.22)); side = _gr_unit(np.cross(f, ball(N, r)))
    L = np.broadcast_to(length, (n,))[j, None] * r.uniform(.68, 1.33, (N, 1)) * (1.08 - .25 * u[:, None])
    W = L * width * .5; tip = p + L * (f - UP * (.08 if pine else .22))
    Q = np.stack([p - side * W * .43, p + side * W * .64, tip + side * W * .27, tip - side * W * .15], 1)
    shade = np.clip(np.broadcast_to(d, (n,))[j] + u * .32 + r.normal(-.13, .14, N) + .15 * f[:, 2], 0., 1.)
    k.add(Q, [(0, 1, 2, 3)], mat or key, d=shade, uv=[[(-1., 0., 0.), (1., 0., 0.), (1., 1., 0.), (-1., 1., 0.)]], soft=False)

# A low windward kink and a long arm throwing the tree to the right.
def _gr_pine(k, h, lean, pads, fine, spread, bark_, mat, down, small=False):
    r, l = k.r, k.lod; a0 = r.uniform(-.34, .34); f = _gr_dir(a0); s = _gr_dir(a0 + math.pi / 2)
    q = np.array([-.028, .05, .175, .295, .404, .495, .645, .69, .808, .896]); x = np.array([0., -.008, .084, .44, .565, .48, .64, .91, .84, 1.])
    if small: x = np.array([0., -.1, -.42, -.29, .22, .47, .08, .06, .41, .51])
    ctrl = h * (f * (x * lean)[:, None] + UP * (q - down * q ** 2)[:, None] + s * (.044 * np.sin(x * 12.) * q)[:, None]); ctrl[2:] += r.normal(0, h * .018, (8, 3))
    p = bend_(ctrl, (22, 55, 178)[l]); t = np.linspace(0, 1, len(p)); R = h * (.064 if small else .039)
    _gr_base(k, p, R * (1. - .94 * t ** 1.22) * (1 + .055 * np.sin(7 * math.pi * t)), bark_, 'matsu', 8)
    t = np.linspace(0, 1, pads); a = np.arange(pads) * 2.39996 + a0 + r.normal(0, .26, pads)
    base = _gr_at(p, np.minimum(.379 + t * .61 + r.uniform(-.04, .04, pads), 1.)); base[-1] = p[-1]
    L = h * spread * (.44 - .325 * t) * r.uniform(.69, 1.12, pads); L[:1] *= 1.23; L[-1] = 0.
    end = base + _gr_dir(a) * L[:, None] + UP * h * r.uniform(-.067, .08, (pads, 1))
    end[0, 2] = base[0, 2] - h * .095; end[-1] = p[-1] + UP * h * .057
    bow = L[:, None] * (UP * r.uniform(-.186, .064, (pads, 1)) + _gr_dir(a + math.pi / 2) * r.uniform(-.18, .15, (pads, 1)))
    bow[0,2] *= .49
    arms = _gr_bows(r, base, end, bow, (5, 11, 39)[l], .061); radii = R * (.49 - .384 * t)
    if l == 2:
        for b, rr in zip(arms, radii): _gr_rind(k, b, np.linspace(1.1, .21, len(b)) * rr, 26, bark_, damp=.36)
    else: _gr_stems(k, arms, radii, bark_, 6 if l else 4)
    S = h * (.157 - .06 * t) * spread ** .65 * r.uniform(.76, 1.15, pads)
    if not l:
        m = min(5, 80 // pads); b, a, L = _gr_split(k, arms, a, m, S * .72, .18, 1.65, .21, 3)
        _gr_cloud(k, b[:, -1], np.repeat(S, m) * .82, .44, 'matsu', r.uniform(.21, .93, len(b))); return
    _gr_snags(k, p, h, h * .43, bark_, 8 if small else 17)
    b, a, L = _gr_split(k, arms, a, 6, S * .74, .21, 1.97, .16, 9 if l == 2 else 5)
    _gr_stems(k, b, np.repeat(radii, 6) * .34, bark_, 6 if l == 2 else 4)
    b, a, L = _gr_split(k, b, a, 6 if l == 2 else 4, L * .72, .28, 1.73, .18, 6 if l == 2 else 4)
    _gr_stems(k, b, L * .029, bark_, 4)
    if l == 2:
        pick = r.choice(len(b), max(1, len(b) // 6), replace=False); tips = b[pick, -2]
        _gr_cones(k, tips, _gr_dir(a[pick]) * .44 - UP, r.uniform(.007, .014, len(pick)) * h)
    b, a, L = _gr_split(k, b, a, 9 if l == 2 else 6, np.minimum(L * .6, h * .042), .56, 2.52, .39, 4 if l == 2 else 3)
    _gr_stems(k, b, h * .00079, '#80582e', 3)
    shade = .29 + .46 * b[:, -1, 2] / h + r.normal(0, .116, len(b))
    if l == 2:
        b, a, L = _gr_split(k, b, a, 4, h * .013, .82, 2.6, .56, 3)
        _gr_stems(k, b, h * .00043, '#816337', 3)
        _gr_brush(k, b, 'matsu', h * .0194, int(26 * np.clip(fine * 13 / pads, .24, 1.16)), .083, np.repeat(shade, 4), mat)
        p = b[::15, -1]; _gr_stems(k, np.stack([p, p + UP * h * .013, p + UP * h * .023], 1), h * .00082, '#b4a765', 4)
    else: _gr_brush(k, b, 'matsu', h * .034, int(18 * np.clip(fine * 13 / pads, .65, 1.1)), .255, shade, mat)

# A pine anchored at the foot and swept towards +x; down lets the crown hang over a cliff.
def matsu(name, h=12., seed=0, lean=.35, pads=13, col=None, fine=1., spread=1., bark_=BARK2, mat=None, down=0., lod=None):
    k = _Gr(seed, lod or ('hero' if fine >= 1. else 'forest'))
    _gr_pine(k, h, lean, pads, fine, spread, bark_, mat, down); return k.done(name, col)

# Rounded loads settle over the boughs with a thinner, ragged lip at each tip.
def _gr_snow(k, path, width, main):
    r = k.r; n, l = path.shape[:2]; m = 10 if main else 7
    if k.lod == 2:
        l += 4; t = np.linspace(0.,1.,l); path = np.stack([_gr_at(path,np.full(n,v)) for v in t],1)
    u = np.linspace(0, 1, l); a = np.arange(m) * math.tau / m
    side = _gr_unit(np.cross(UP, path[:, -1] - path[:, 0])); w = np.asarray(width)[:, None] * (np.maximum(np.sin(u * math.pi), .00001) ** .31) * r.uniform(.8, 1.21, (n, l))
    v = side[:, None] * np.cos(a)[:, None] + UP * (.57 * np.sin(a)[:, None] - .095)
    cap = path.copy(); cap[:, [0,-1]] -= UP * np.asarray(width)[:,None,None] * .29
    Q = cap[:, :, None] + w[..., None, None] * (v[:, None] + r.normal(0, .091, (n, l, m, 3)))
    k.add(Q.reshape(n, -1, 3), _gr_rings(l, m), 'snow')

# Sag, then lift the last year's growth. Branchlets hang from both sides of every rib.
def _gr_spire(k, h, wide, tiers, crown, cedar_, mat=None, snow=False):
    r, l = k.r, k.lod; key = 'sugi' if cedar_ else 'fir'; c = '#855339' if cedar_ else '#655041'
    R = 2.17 if cedar_ else h * .02; z = np.linspace(0., 1., (18, 46, 254 if cedar_ else 142)[l])
    u = z ** 1.55; p = (h * (u * 1.012 - .018))[:, None] * UP + _gr_dir(z * 8. + r.uniform(0., 5.)) * (R * z * .42)[:, None]
    Q = _gr_base(k, p, R * (.04 + .96 * (1. - u) ** .77), c, key, 11 if cedar_ else 7)
    if l: _gr_snags(k, p, h, wide * (2.2 if cedar_ else 1.), c, 41 if cedar_ else 14)
    T = 14 if not l else int(np.clip(tiers, 14, 26)); rows = np.arange(T); m = np.full(T, 5) if not l else np.maximum(6, np.round(10 - 3.45 * rows / T).astype(int))
    j = np.repeat(rows, m); n = len(j); t = np.clip((j + r.uniform(-.32, .42, n)) / T, 0., 1.)
    a = np.repeat(r.uniform(0, math.tau, T), m) + (np.arange(n) / m[j] + r.normal(0, .016, n)) * math.tau
    f, s = _gr_dir(a), _gr_dir(a + math.pi / 2); z = crown + (.996 - crown) * t
    if cedar_: z -= (1. - ss(.0, .27, t)) * r.uniform(0., .12, n)
    base = _gr_at(p, ((z + .018) / 1.012) ** (1. / 1.55)); L = wide * (1 - t) ** (.62 if cedar_ else .83)
    L = (L * r.uniform(.7, 1.18, n) + h * .006) * (.88 + .12 * np.sin(j * 2.4))
    a1 = r.uniform(-.12, .14, (n, 1)); v = np.linspace(0, 1, (4, 7, 12)[l])[None, :, None]
    bow = f[:, None] * v + s[:, None] * a1[:, None] * np.sin(v * 4.)
    lift = .45 * t ** 3.5 - (.16 if cedar_ else .12) * (1. - t) + r.normal(0, .137, n)
    path = base[:, None] + L[:, None, None] * (bow + UP * (v * lift[:, None, None] - .57 * v ** 1.3 + .41 * v ** 4))
    if not l:
        _gr_stems(k, path, L * .034, c, 3)
        for i in (1, 2, 3):
            w = np.array([.54, .48, .3])[i - 1] * L + .019 * h
            Y = path[:, i]; X = f * w[:, None]; Z = UP * w[:, None]; V = s * w[:, None] * r.uniform(.66, 1.06, (n, 1))
            k.add(np.stack([Y - X, Y - V - Z * .35, Y + X, Y + V - Z * .35, Y + Z * .51], 1), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], 'snow' if snow and i != 3 else key, d=r.uniform(.15, .9, n))
        return
    _gr_stems(k, path, L * (.027 if cedar_ else .021), c, 6 if l == 2 else 4)
    m = 16 if l == 2 else 10; idx = np.repeat(np.arange(n), m); N = len(idx)
    t0 = np.tile(np.linspace(.11, 1., m), n) + r.uniform(-.03, .03, N); side = (np.arange(N) % 2 * 2 - 1)[:, None]
    root = _gr_at(path[idx], t0); length = (L[idx] * (.51 - .27 * t0) + h * .009) * r.uniform(.69, 1.18, N)
    e = f[idx] * (.32 + .43 * t0[:, None]) + s[idx] * side * r.uniform(.45, .91, (N, 1))
    v = np.linspace(0, 1, 6 if l == 2 else 3)[None, :, None]; sag_ = r.uniform(.3, .96, (N, 1, 1))
    arms = root[:, None] + length[:, None, None] * ((e + UP * (.06 + .32 * t[idx, None]))[:, None] * v - UP * (sag_ * v ** 1.64 - .124 * v ** 5))
    shade = .19 + .33 * t0 + .22 * t[idx] + r.normal(0., .1, N)
    if l == 2:
        _gr_stems(k, arms, length * .016, '#634425', 3)
        if snow:
            _gr_snow(k, path + UP * (L * .041)[:, None, None], L * .138, True)
            pick = r.random(N) < .64; _gr_snow(k, arms[pick] + UP * (length[pick] * .101)[:, None, None], length[pick] * .261, False)
        b, a, l0 = _gr_split(k, arms, np.arctan2(e[:, 1], e[:, 0]), 5, length * .42, -.54, 1.75, .48, 3)
        _gr_stems(k, b, l0 * .016, '#414626', 3)
        count = int((368000 if cedar_ else 432000) / len(b)); size = l0 * .412 + h * .0042
        _gr_brush(k, b, key, size, count, .133 if cedar_ else .116, np.repeat(shade, 5), mat)
    else:
        if snow: _gr_snow(k, path + UP * (L * .057)[:, None, None], L * .237, False)
        _gr_brush(k, arms, key, length * .69 + h * .009, 17, .384, shade, snowed if snow else mat)
    # A dense terminal leader closes the last whorl instead of a bare spike.
    n = 78 if l == 2 else 18; u = np.linspace(.874, .999, n); a = np.arange(n) * 2.39996
    foot = _gr_at(p, u ** (1 / 1.55)); top = foot + h * (_gr_dir(a) * ((.54 if cedar_ else .251) * (1 - u[:, None]) + .001) + UP * (.012 + .087 * (1 - u[:, None])))
    path = np.stack([foot, (foot + top) * .5 - UP * .008 * h, top], 1)
    _gr_stems(k, path, h * .0014, c); _gr_brush(k, path, key, h * (.0038 + .076 * (1. - u)), 113 if l == 2 else 27, .16, .71, mat)
    if snow: _gr_snow(k, path + UP * h * .004, h * (.002 + .097 * (1. - u)), False)
    if cedar_ and l == 2: _gr_epiphytes(k, Q)

# A snow fir (default) or a green fir (mat=leafage), sized at the foot.
def fir(name, h, wide, col, mat=snowed, tiers=17, seed=0, lod='hero'):
    k = _Gr(seed, lod); _gr_spire(k, h, wide, tiers + 6, .123, False, None if mat in (leafage, snowed) else mat, mat == snowed)
    return k.done(name, col)

# One Cryptomeria with its trunk and crown attached through the same wind transform.
def _gr_cedar(name, col=None, seed=0, lod='hero', crown=.42, each=70, spread=10.):
    k = _Gr(seed, lod); _gr_spire(k, 62., spread, round(each / 3), crown, True); return k.done(name, col)

# Fern rosettes with a stiff rachis, opposing pinnae and soft rolled tips.
def _gr_fronds(k, origins, size, num=11, pairs=22, key='fern'):
    r = k.r; n = len(origins) * num; p = np.repeat(origins, num, 0); L = np.repeat(np.broadcast_to(size, (len(origins),)), num) * r.uniform(.74, 1.23, n)
    a = np.arange(n) * 2.39996 + r.normal(0., .24, n); f = _gr_dir(a); s = _gr_dir(a + math.pi / 2); z = r.uniform(.2, .83, (n, 1))
    u = np.linspace(0, 1, 16)[None, :, None]; path = p[:, None] + L[:, None, None] * (f[:, None] * u ** 1.5 * (1. - z[:, None] * .49) + UP * ((1.28 + z[:, None] * .3) * u - (1.27 - z[:, None]) * u ** 2.36))
    _gr_stems(k, path, L * .005, '#82943b', 3)
    m = pairs * 2; j = np.repeat(np.arange(n), m); t = np.clip(np.tile(np.linspace(.19, .985, m), n) + r.normal(0., .009, n*m), .18, .996); b = _gr_at(path[j], t)
    side = (np.arange(len(t)) % 2 * 2. - 1.)[:, None]; g = _gr_unit(_gr_at(path[j], t + .01) - _gr_at(path[j], t - .01))
    e = s[j] * side * r.uniform(.79,.96,(len(t),1)) * (1. - .3 * t[:,None]) + g * (.32 + .42*t[:,None] + r.normal(0., .108,(len(t),1))); w = L[j] * .112 * (.11 + .94 * np.sin((t - .12) * 3.55) ** .73) * r.uniform(.74, 1.14, len(j))
    v = np.array([0., .19, .58, 1.])[None, :, None]; Q = b[:, None] + w[:, None, None] * (e[:, None] * v + UP * (.18 * v - .39 * v ** 2))
    shade = t * .68 + .15 + r.normal(0., .11, len(t))
    if key == 'fern':
        v = np.linspace(0.,1.,10)[None,:,None]; Q = b[:,None] + w[:,None,None] * (e[:,None]*v + UP*(.18*v-.43*v**2))
        _gr_strip(k,Q,g,w[:,None]*(.043,.21,.33,.26,.31,.23,.27,.16,.143,.006),key,d=shade,fold=.47)
    else: _gr_strip(k, Q, g, w[:, None] * (.06, .3, .24, .01), key, d=shade)

# Thin ochre-edged shelves grow horizontally from the shaded part of a wound.
def _gr_brackets(k, p, f, size):
    r = k.r; n = len(p); s = np.cross(UP, f); a = np.linspace(-1.69, 1.69, 23); t = np.linspace(0., 1., 10)[:, None]
    w = np.asarray(size).reshape(n, 1, 1); edge = 1. + .054 * np.sin(a * 9. + r.uniform(0, 6., (n, 1)))
    rad = np.sin(t * 2. + .05) * edge[:, None]; h = .15 + .17 * np.cos(t * 3.3) + .052 * np.sin(t * 19.) + .037 * np.cos(a * 4.)
    Q = (f[:, None] * np.cos(a)[:, None] + s[:, None] * np.sin(a)[:, None] * 1.32)[:, None] * rad[..., None] + UP * h[..., None]
    Q = p[:, None, None] + w[..., None] * Q
    c = np.array([C_(x) for x in ('#493324', '#753923', '#97612e', '#734331', '#ab703a', '#764123', '#d59750', '#e4c598', '#ffc78c', '#c89765')])
    k.add(Q.reshape(n, -1, 3), grid(10, len(a)), 'solid', np.repeat(c, len(a), 0)[None])
    k.add(np.stack([Q[:, -1], p[:, None] + (Q[:, -1] - p[:, None]) * .03], 1).reshape(n, -1, 3), grid(2, len(a)), 'solid', '#c9ac87')

# Rounded moss pillows and tiny starry shoots that break up the silhouette.
def _gr_velvet(k, p, size, axis, hairs=24, dye='moss'):
    r = k.r; n = len(p); L = np.broadcast_to(size, (n, 1)) if np.ndim(size) != 1 else np.asarray(size)[:, None]
    d = r.uniform(.19, .61, n); _gr_ovals(k, p, L * (1., .81, .29), (1., 1., 1.), dye, 5, 8, d, 3, axis)
    z = np.repeat(axis, hairs, 0); a = _gr_unit(z + ball(len(z), r) * .89); x = _gr_unit(np.cross(a, z)); w = np.repeat(L, hairs, 0)
    base = np.repeat(p, hairs, 0) + w * (a - z * np.sum(z * a, 1, keepdims=True)) * .77
    base += w * z * (.23 * np.sum(z * a, 1, keepdims=True)); end = base + a * w * r.uniform(.067, .26, (len(z), 1)); b = (base + end) * .5
    k.add(np.stack([base, b - x * w * .09, end, b + x * w * .09], 1), [(0, 1, 2, 3)], dye, d=np.repeat(d, hairs) + .26)

# Curl fine vertical splints out of the actual cedar surface, keeping their tops attached.
def _gr_splints(k,Q):
    r = np.random.default_rng(k.seed+718); n,m = Q.shape[:2]; count = 1104
    i = r.integers(10,n//2,count); j = r.integers(0,m,count); t = np.linspace(0,1,13)
    row = i[:,None] + r.integers(3,13,(count,1)) * t; lo = row.astype(int); u = (row-lo)[...,None]
    P = Q[lo,j[:,None]]*(1.-u) + Q[lo+1,j[:,None]]*u
    x = _gr_unit(P * (1.,1.,0.)); side = np.cross(UP,x)
    w = r.uniform(.004,.048,(count,1)) * (.02+.98*np.sin(t*math.pi)**.49) * r.uniform(.66,1.22,(count,len(t)))
    P += x * (r.uniform(.009,.054,(count,1,1))*np.sin(t[:,None]*math.pi)**.5-.002)
    c = np.array(C_('#894a28')) * r.uniform(.41,1.51,(count,1)); _gr_strip(k,P,side,w,'blade',c,fold=.52,up=x[:,0])

# A broken limb heals from the rim; the centre shows dry heartwood and radial checks.
def _gr_scar(k, Q, radius, rows, small):
    r = np.random.default_rng(k.seed+1027); n,m = Q.shape[:2]; a = np.arange(32)*math.tau/32
    for i,t in enumerate(rows):
        row = int(n*t); j = int((.76 + i*.21 + r.normal(0.,.04)) * m)%m; foot = Q[row,j]
        axis = _gr_unit(foot - Q[row].mean(0)+UP*radius*.32); x = _gr_unit(np.cross(UP,axis)); y = np.cross(axis,x)
        width = radius * r.uniform(.16,.29); R = np.array([1.58,1.26,1.1,.91,.89,.67,.57,.18,.002]); H = np.array([-.74,.06,.41,.49,.35,.26,.21,.146,.145])
        w = width * (.92+.081*np.sin(3*a)+.04*np.sin(7*a)); v = x*np.cos(a)[:,None] + y*1.18*np.sin(a)[:,None]
        V = foot + R[:,None,None]*w[:,None]*v + axis*width*(H[:,None]+.029*np.cos(a*9.))[...,None]
        dye = np.array([C_(q) for q in ('#3b2c20','#62422d','#795339','#936e48','#43342b','#9d7149','#6d4428','#865d2d','#4e3926')])
        k.add(V.reshape(-1,3),_gr_rings(len(H),len(a)),'solid',np.repeat(dye,len(a),0)[None])
        if small:
            b = bend_([foot,foot+axis*width,foot+width*(axis*1.66+y),foot+width*(axis*2.3+y*1.6)],14)
            _gr_rind(k,b,width*np.linspace(.56,.03,len(b)),12,'#d4b287')

# Take actual surface samples so polypores and moss scales remain on the relief.
def _gr_onwood(k, Q, R, big):
    r = np.random.default_rng(k.seed + 554); n, m = Q.shape[:2]; z = Q[:, :, 2]
    x = Q - Q.mean(1, keepdims=True); norm = _gr_unit(x * (1, 1, 0)); y = norm[..., 1]
    i, j = np.where((z > .54 * R) & (z < 3.92 * R) & (y < -.37))
    if not len(i): return
    take = r.choice(len(i), 5 if big else int(r.random() < .52)); I, J = i[take], j[take]
    for b, a in zip(I, J):
        l = r.integers(2, 7); v = (a + r.integers(-6, 7, l)) % m; u = b + np.arange(l) - l // 2
        p = Q[u, v]; _gr_brackets(k, p, norm[u, v], np.sqrt(R) * r.uniform(.052, .14, l))
    count = 1200 if big else 380; a = r.choice(len(i), count); u, v = i[a], j[a]; keep = perlin3(*(Q[u,v].T * (.84 / R)), k.seed + 24) > .06
    u, v = u[keep], v[keep]; _gr_velvet(k, Q[u,v], r.uniform(.009, .052, len(u)) * np.sqrt(R), norm[u,v], 29, 'wild moss')

# Fern clumps between the root toes of a giant cedar.
def _gr_epiphytes(k, Q):
    r = k.r; n = 14; a = np.arange(n) * 2.4 + r.normal(0, .23, n); at = _gr_dir(a) * r.uniform(3.1, 7., (n, 1))
    _gr_fronds(k, at, r.uniform(.48, 1.12, n), 9, 18, 'wild fern')

# Footed oval ceramic tray, gravel and a moss-covered slope under a miniature tree.
def _gr_tray(k, h):
    r = k.r; a = np.arange(72) * math.tau / 72; xy = _gr_dir(a) * (.5, .337, 0.)
    prof = np.array([(.01,.031),(.74,.031),(.78,.026),(.81,.028),(.81,.039),(.87,.044),(.975,.16),(.999,.165),(1.,.177),(.979,.184),(.925,.184),(.93,.167),(.79,.052),(.01,.051)])
    V = h * (xy[None] * prof[:, None, :1] + UP * prof[:, None, 1:]); k.add(V.reshape(-1,3), _gr_rings(len(prof),len(a)), 'tray', '#27434d')
    for z, rad in ((.073, .902), (.149, .972), (.175, 1.)):
        line = h * (xy * rad + UP * z); _gr_stems(k, np.vstack([line, line[0]]), h * .0031, '#b18a51', 6, taper=1.)
    _gr_ovals(k, h * (_gr_dir(np.arange(4) * 1.57 + .78) * (.37, .24, .0) + UP * .025), h * np.array([.056,.039,.026]), '#273b40', rows=7, m=13)
    _gr_ovals(k, (0.,0.,.139*h), h * np.array([.454,.302,.059]), '#392a1b', rows=13, m=52)
    n = 620 if k.lod == 2 else 70; a = r.uniform(0,math.tau,n); w = np.sqrt(r.random((n,1)))
    p = h * (_gr_dir(a) * (.45,.302,0) * w + UP * (.139 + .059 * np.sqrt(1 - w ** 2)))
    _gr_ovals(k, p, r.uniform(.004,.015,(n,3))*h, np.array(C_('#947549')) * r.uniform(.32,1.44,(n,1)), rows=4,m=7)
    if k.lod == 2:
        keep = (w[:,0] < .86) & (np.sin(a*5.7) > -.17)
        _gr_velvet(k, p[keep], r.uniform(.013,.044,keep.sum())*h, np.tile(UP,(keep.sum(),1)), 38, 'wild moss')

# Trained miniature black pine; origin is beneath the pot, front faces -y.
def bonsai(name, h=.68, col=None, seed=0, lod='hero'):
    k = _Gr(seed, lod); _gr_pine(k, h, .46, 10, .76, .83, '#695342', None, .0, True)
    for p in k.v: p += h * np.array([-.09, 0., .189])
    if k.lod: _gr_tray(k, h)
    else:
        prof = np.array([(.36, .0),(.41,.05),(.49,.18),(.001,.19)])
        V = _gr_dir(np.arange(16)*math.tau/16)[None] * prof[:,None,:1] * (1.,.67,0.) + UP * prof[:,None,1:]
        k.add(V.reshape(-1,3)*h,_gr_rings(4,16),'solid','#2d4854')
    return k.done(name, col)

# Five cupped petals with notches, a pink throat and tiny yellow anthers.
def _gr_flowers(k, foot, radius, axis, d, mat='cherry', c=(1.,1.,1.), rich=False):
    r = k.r; z = _gr_unit(axis); n = len(foot); m = 6 if rich else 5 if k.lod == 2 else 1
    x = _gr_unit(np.cross(z, ball(n, r))); y = np.cross(z, x); R = np.broadcast_to(radius, (n,))[:, None, None]
    a = np.linspace(0., math.tau, 5 * m + 1)[:-1]; spoke = np.cos(a)[:, None] * x[:, None] + np.sin(a)[:, None] * y[:, None]
    radial = {6:(.59,.87,1.,.91,1.,.88), 5:(.54,.91,1.,1.,.9), 4:(.57,.93,.985,.91), 1:(1.,)}[m]
    w = np.tile(radial, 5) * r.uniform(.91,1.085,(n, 5*m)); h = .29 * w ** 2 + .11 * np.cos(a * 5.) + r.normal(0., .047, w.shape)
    rim = foot[:, None] + R * (spoke * w[...,None] + z[:, None] * h[...,None]); V = np.concatenate([foot[:, None], rim], 1)
    i = np.arange(5*m); q = np.stack([0*i, i+1, (i+1)%(5*m)+1], 1); v = np.r_[0., np.tile(radial,5)]
    D = np.broadcast_to(d,(n,))[:,None] * (.52 + .48 * v); uv = np.stack([np.r_[0., np.sin(a * 5.)], v, v * 0], 1)
    if mat == 'cherry': c = (1., .97, .995) * np.where(v[None,:,None] < .22, (1., .66, .7), (1., 1., 1.))
    k.add(V, q, mat, c, D, uv[None]); take = slice(None, None, 1 if rich else 4 if k.lod == 2 else 100)
    h = R[take,0]; p = foot[take]; z = z[take]; x = x[take]; y = y[take]
    _gr_ovals(k, p + z * h * .11, h * (.15,.15,.11), '#e8ae47', rows=3, m=5, axis=z)
    if rich:
        for a in np.arange(7) * .8976:
            end = p + h * (z * .4 + .26 * (x * math.cos(a) + y * math.sin(a)))
            _gr_stems(k, np.stack([p, end],1), h[:,0]*.013, '#ffe3b5', 3, taper=.8)
            _gr_ovals(k, end, h * (.042,.042,.05), '#ffc044', rows=3,m=5)

# Clusters on dark red pedicels along each flowering switch, with a few closed buds.
def _gr_bloom(k, path, shade, h, m=None, radius=None):
    r = k.r; fine = k.lod == 2; m = m or (5 if fine else 3); n = len(path) * m; j = np.repeat(np.arange(len(path)), m)
    u = (.6 + np.arange(n) % m + r.uniform(-.46, .46, n)) / m; p = _gr_at(path[j], u)
    z = _gr_unit(ball(n, r) - UP * .12); L = (radius or h * (.0064 if fine else .012)) * r.uniform(.63,1.17,n)
    q = p + z * L[:,None] * r.uniform(.51,.94,(n,1))
    if fine: _gr_stems(k, np.stack([p, q], 1), L * .026, '#8c4a40', 3, taper=.79)
    else: q = p
    d = np.clip(shade[j] + r.normal(0,.17,n),.08,1.); _gr_flowers(k, q, L, z, d)
    if fine:
        # A looser second break of colour behind the five-petal florets.
        z1 = _gr_unit(z + ball(n,r) * 1.8); x = _gr_unit(np.cross(z1, z)); y = np.cross(z1, x)
        a = np.arange(10) * (math.tau / 10); shape = .72 - .24 * np.cos(a * 5.)
        ring = (x[:,None] * np.cos(a)[:,None] + y[:,None] * np.sin(a)[:,None]) * shape[:,None] + z1[:,None] * .54
        v = np.concatenate([p[:,None], p[:,None] + L[:,None,None] * ring], 1); i = np.arange(5) * 2
        k.add(v, np.stack([i*0,i+1,i+2,(i+2)%10+1],1), 'cherry', d=d)
        pick = slice(None,None,15); _gr_ovals(k, p[pick], L[pick,None] * (.33,.33,.5), '#f8a9b7', rows=4,m=5,axis=z[pick])

# A spring cherry at full spread; crown radius is wide.
def cherry(name, h=14., wide=9., col=None, seed=0, lod='hero'):
    k = _Gr(seed, lod); _gr_broad(k, 'cherry', h, wide, 15); return k.done(name, col)

# Narrow silver-backed willow blades alternate sides along hanging green stems.
def _gr_willow(k, path, h, shade, m):
    r = k.r; j = np.repeat(np.arange(len(path)), m); n = len(j); t = (np.arange(n) % m + r.uniform(.01, .99, n)) / m
    p = _gr_at(path[j], t); a = r.uniform(0., math.tau, len(path))[j] + t * 18. + (np.arange(n) % 2) * 2.91 + r.normal(0, .25, n)
    L = h * (.018 if k.lod == 2 else .035) * r.uniform(.63, 1.28, n); f = _gr_dir(a); side = _gr_dir(a + math.pi / 2)
    u = np.linspace(0, 1, 5)[None, :, None]; Q = p[:, None] + L[:, None, None] * (f[:,None] * (.89 * u - .41 * u ** 2) - UP * (.56 * u + .47 * u ** 2) + WIND * u * .19)
    d = np.clip(shade[j] + t * .34 + r.normal(0., .15, n), .05, 1.)
    if k.lod == 2: _gr_strip(k, Q, side, L[:,None] * (.013,.162,.185,.106,.006), 'willow', d=d, fold=.28)
    else: k.add(leaves_(p, Q[:,-1] - p, f, L, L * .31, .14), [(0,1,2,3)], 'willow', d=d)

# Unequal cascades off a scalloped roof of arching secondaries, swept towards +x.
def _gr_curtain(k, name, kind, h, wide, strands, bloom, low, limbs, col, split):
    r, l = k.r, k.lod; spring = kind == 'weeper'; fine = l == 2
    if not l:
        if split: return _gr_broad(k, kind, h, wide, limbs, split=name)
        _gr_broad(k, kind, h, wide, limbs)
        return k.done(name, col)
    b, a, B, c = _gr_leaders(k, kind, h, wide, limbs); m = 7 if fine else 5
    arms, a, L = _gr_split(k, b, a, m, wide * .29, .27, 1.52, .35, 12 if fine else 6)
    _gr_stems(k, arms, np.repeat(B, m) * .33, c, 6 if fine else 4)
    n = int(np.clip(strands, 20, 810) * (1. if fine else .48)); j = np.arange(n) % len(arms); t = r.uniform(.18, 1., n) ** .57; t[:min(len(arms),n)] = 1.
    q = _gr_at(arms[j], t); angle = a[j] + r.normal(0., 1.04, n)
    open_ = np.clip(np.linalg.norm(q[:, :2], axis=1) / wide, .1, 1.)
    hang = (.24 + .76 * r.random(n) ** 1.37) * (.47 + .67 * open_)
    L = np.minimum(np.maximum(q[:, 2] - low, .15) * np.minimum(hang,1.), .72 * h)
    length = wide * r.uniform(.071, .287, n); u = np.linspace(0, 1, 21 if fine else 10)[None, :, None]
    d, s = _gr_dir(angle), _gr_dir(angle + math.pi / 2); rise = r.uniform(.21,.82,(n,1,1)); phase = r.uniform(0., 6., (n,1,1))
    bow = d[:, None] * (1. - np.exp(-7.6 * u)) + UP * rise * np.sin(u * math.pi) * np.exp(-u * 3.5) * 3.7
    bow += s[:,None] * (.107 * np.sin(u * 8. + phase) * u ** .5 + .05 * u * np.sin(u * 19.))
    path = q[:, None] + length[:,None,None] * bow + L[:,None,None] * (WIND * (.139 + .097 * np.sin(phase)) * u ** 2.1 - UP * u ** 1.48)
    _gr_stems(k, path, h * (.00068 if fine else .0018), '#6d4437' if spring else '#685930', 4 if fine else 3)
    if not spring and fine:
        off, direction, _ = _gr_split(k, path[::4], angle[::4], 3, wide * .052, -1.21, 2.14, .39, 6)
        _gr_stems(k, off, h*.00055, '#735c34', 3)
        _gr_willow(k, off, h, r.uniform(.17,.61,len(off)), 17)
    wood = k.done(name + ' wood') if split else None
    if split: k = _Gr(k.seed + 7, _gr_levels[l])
    shade = r.uniform(.18,.74,n) + .13 * np.cos(angle)
    if spring:
        count = min(56, max(4, round((18000 if fine else 4450) / n)))
        _gr_bloom(k, path, shade, h, count, bloom * (.45 if fine else .93))
        _gr_bloom(k, arms, r.uniform(.25,.84,len(arms)), h, 24 if fine else 8, bloom * (.51 if fine else 1.3))
    else:
        _gr_willow(k, path, h, shade, min(146, max(5, int((65000 if fine else 21000)/n))))
        _gr_willow(k, arms, h, r.uniform(.26,.8,len(arms)), 56 if fine else 24)
    if split:
        o = k.done(name + ' flowers'); o['tip'] = C_('#fffbf6'); o['root'] = C_('#f6c9d4'); return o, wood
    return k.done(name, col)

# Shidare-zakura; the loose form retains the original (flowers, wood) return.
def weeper(name, h=14., wide=11., strands=560, col=None, seed=0, bloom=.2, low=.6, limbs=11, lod='hero'):
    return _gr_curtain(_Gr(seed, lod), name, 'weeper', h, wide, strands, bloom, low, limbs, col, col is None)

# Canal willow. Low sets the clearance above the water at the foot.
def willow(name, h=12., wide=7., col=None, seed=0, lod='hero', strands=645, low=.17):
    return _gr_curtain(_Gr(seed, lod), name, 'willow', h, wide, strands, 0., low, 12, col, False)

# Leafless winter shoots, next year's buds, and a few four-lobed persimmons.
def _gr_fruit(k, path, a, h, c):
    r = k.r; fine = k.lod == 2; m = 6 if fine else 3; shoot, a, L = _gr_split(k, path, a, m, h * .053, .72, 1.75, .56, 9 if fine else 4)
    _gr_stems(k, shoot, L * .027, '#654431', 5 if fine else 3, taper=.2)
    if fine:
        b, _, l = _gr_split(k, shoot, a, 5, L * .38, .89, 2., .69, 5)
        _gr_stems(k, b, l * .024, '#633f2a', 3, taper=.24)
        _gr_ovals(k, b[:,-1], l[:,None] * (.018,.018,.042), '#81442b', rows=3,m=4,axis=b[:,-1]-b[:,-2])
    else:
        b, _, l = _gr_split(k, shoot, a, 2, L * .49, .78, 1.9, .67, 3)
        _gr_stems(k, b, l * .03, '#583e30', 3)
    idx = r.choice(len(shoot), int(len(shoot) * (.16 if fine else .21)), replace=False)
    p = _gr_at(shoot[idx], r.uniform(.25, .94, len(idx))); v = _gr_dir(a[idx] + r.normal(0.,.7,len(idx)))
    radius = r.uniform(.041,.071,(len(p),1)) * (1. if fine else 1.36); stem = p + radius * (v * .38 - UP * .52)
    _gr_stems(k, np.stack([p, stem],1), radius[:,0] * .084, '#664723', 5, taper=.8)
    centre = stem - UP * radius * .66; d = r.uniform(.35,1.,len(p))
    _gr_ovals(k, centre, radius * (1.,1.,.742), (1.,1.,1.), 'persimmon', 21 if fine else 6, 24 if fine else 8, d, 4)
    side = np.cross(UP, v)
    for f in (v, side, -v, -side) if fine else ():
        t = np.linspace(0, 1, 7)[None,:,None]; q = stem[:,None] + radius[:,None] * (f[:,None] * .87 * t + UP * (.106 - .17*t + .28*t**5))
        _gr_strip(k, q, np.cross(UP,f), radius * (.25,.63,.74,.61,.52,.26,.01), 'blade', '#71632c', fold=.28)

# A bare kaki in winter, with orange fruit held just below the twigs.
def persimmon(name, h=6.4, wide=3.7, col=None, seed=0, lod='hero'):
    k = _Gr(seed, lod); _gr_broad(k, 'persimmon', h, wide, 12); return k.done(name, col)

# A split sheath clasps one node and curls away with a dry, pointed tip.
def _gr_sheath(k, p, radius, a, length):
    r = k.r; t = np.linspace(0.,1.,19)[:,None]; v = np.linspace(-1.,1.,26)
    u = a + v * (1.93 * (1 - t ** 1.62) + .017) + .19 * t
    R = radius * (1.11 + .25 * t + 1.15 * t ** 4 + .04 * np.sin(13 * v + t * 3))
    h = length * (t - .24 * t ** 6 - .08 * t * v ** 2 + .03 * (v + .22) * np.sin(23 * v) * t)
    Q = p + _gr_dir(u) * R[..., None] + UP * h[...,None]
    c = np.array(C_('#b78a46')) * (.55 + .39 * t + r.uniform(.05,.46,len(v)))[...,None]
    k.add(Q.reshape(-1,3), grid(len(t),len(v))[:,::-1], 'cane', c.reshape(1,-1,3), uv=np.stack([u*radius,h,h*0.],-1).reshape(1,-1,3))

# Internodes grow longer above the foot. Each has a swollen lip and bloom of wax.
def _gr_cane(k, p, radius, dry, near, m):
    r = k.r; n = len(p) - 1; base = np.array(C_('#cca356' if dry else '#53703b')) * r.uniform(.68,1.23) * (r.uniform(.77,1.43),1.,r.uniform(.53,1.17))
    profile = [(0.,1.09,1.24),(.024,1.06,.62),(.076,1.,1.24),(.22,.98,1.),(.67,.971,.94),(.925,.992,1.),(.958,1.076,.58),(.977,1.102,1.36),(.991,1.12,1.4)]
    if not near: profile = [profile[i] for i in (0,1,3,6,7)]
    u, rho, tone = np.array(profile).T; v = (np.arange(n)[:,None] + u).ravel() / n
    b = _gr_at(p, v); R = np.interp(v, np.linspace(0,1,len(radius)), radius) * np.tile(rho,n)
    x, y = _gr_axes(b[None]); a = np.arange(m) * math.tau / m
    V = b[:,None] + R[:,None,None] * (x[0,:,None] * np.cos(a)[:,None] + y[0,:,None] * np.sin(a)[:,None]); z = V[...,2]
    bloom = np.tile(u >= .97,n); c = np.where(bloom[:,None], np.array(C_('#d6cb98')), base * np.tile(tone,n)[:,None])
    c = c[:,None] * (1. + .17 * np.sin(a + 2.) + .063 * np.cos(a*7.))[None,:,None]
    c *= (.91 + .18 * np.sin(1.6*z + a + 5*base[0]) + .18 * np.cos(z*3.4 + a*.0))[...,None]
    uv = np.stack([z*0 + a*radius[0],z,z*0],-1); k.add(V.reshape(-1,3), _gr_rings(len(b),m), 'cane',c.reshape(1,-1,3),uv=uv.reshape(1,-1,3))
    if dry:
        tip = V[-1] + UP * r.uniform(.0,.036,(m,1)); inside = b[-1] + (tip-b[-1])*.78
        Q = np.stack([V[-1],tip,inside,inside-UP*.155]); k.add(Q.reshape(-1,3),_gr_rings(4,m),'solid','#967341')
    for i in range(1, n-1):
        a = i * 2.4 + r.normal(0.,.25); f = _gr_dir(a); q = p[i]
        if i < n * .32 and r.random() < .61: _gr_sheath(k, q, radius[i], a, r.uniform(.11,.36))
        elif i < n * .54:
            _gr_stems(k, np.stack([q,q+radius[i]*(f*1.23+UP*.29),q+radius[i]*(f*1.56+UP*.96)]),radius[i]*.22,'#a18346',6,taper=.36)

# Paired branches and their hanging bamboo leaves, tapered, folded and twisted.
def _gr_canopy(k, path, leaf, leaves, fine, dry):
    r = k.r; n = len(path)-1; idx = np.repeat(np.arange(max(2, int(n*.26)),n), 2); u = idx / n
    a = np.repeat(np.arange(len(idx)//2)*2.39996,2) + np.arange(len(idx))%2 * 1.16 + r.normal(0.,.21,len(idx))
    p = path[idx]; h = path[-1,2]; L = h * (.19 - .11 * u) * r.uniform(.54,1.19,len(idx)); f = _gr_dir(a)
    end = p + L[:,None] * (f + UP * r.uniform(-.18,.63,(len(idx),1)))
    b = _gr_bows(r,p,end,L[:,None] * (UP*.125 + _gr_dir(a+1.57)*.09),10 if fine else 5,.026)
    _gr_stems(k,b,L*.009,'#938049' if dry else '#727137',6 if fine else 4)
    m = max(2,round(leaves / len(a))); q,a,L = _gr_split(k,b,a,m,L*.32,.05,1.47,.24,9 if fine else 3)
    _gr_stems(k,q,L*.014,'#766b2d',4 if fine else 3)
    if dry: return
    m = 11 if fine else 6; j = np.repeat(np.arange(len(q)),m); n = len(j); u = (.65 + np.arange(n)%m + r.uniform(-.32,.32,n))/m
    p = _gr_at(q[j],u); a = a[j] + (np.arange(n)%2 * 2-1) * r.uniform(.32,1.15,n); f = _gr_dir(a)
    ell = leaf * r.uniform(.53,1.17,n); w = ell * r.uniform(.105,.21,n); side = _gr_dir(a+math.pi/2); t = np.linspace(0,1,9 if fine else 5)
    v = t[None,:,None]; hang = r.uniform(.49,1.14,(n,1,1)); P = p[:,None] + ell[:,None,None] * (f[:,None]*(v-.31*v**2.5) + UP*(.21*v-hang*v**2))
    S = _gr_unit(side[:,None] + UP * v * r.normal(0., .76, (n,1,1)))
    _gr_strip(k,P,S,w[:,None]*np.interp(t,(0.,.24,.57,.9,1.),(.036,.81,1.,.29,.012)),'bamboo',d=np.clip(u*.25 + .24 + p[:,2]/h*.31 + r.normal(0,.16,n),0.,1.),fold=.33 if fine else .0)

# Bamboo from ground level, a single cane or a clump; dry can force a bleached stalk.
def culm(name, col, h=14., n=1, leaves=420, leaf=.34, spread=.9, seed=0, r0=.055, near=False, lod=None, dry=None):
    k = _Gr(seed, lod or ('hero' if near else 'forest')); r = k.r; l = k.lod
    for i in range(n):
        dead = (i == n - 1 if n >= 4 else n == 1 and seed % 13 == 12) if dry is None else dry
        H = h * r.uniform(.81,1.103) * (.74 if dead else 1.); a = r.uniform(0, math.tau); d = _gr_dir(a); b = np.array((*r.normal(0,spread,2),0.)) if n>1 else np.zeros(3)
        u = np.linspace(0,1,max(13, round(H/.368))) ** 1.14; e = r.uniform(.063,.231)
        p = b + d * (H * e * u ** 2.6)[:,None] + UP * (H * (u - .054*u**5 - .011))[:,None]; radius = r0 * H / 14 * (1. - (.5 if dead else .936)*u**1.63)
        if l:
            _gr_cane(k,p,radius,dead,l==2, max(16, 96//n) if l==2 else max(6, 12//n))
            if leaves: _gr_canopy(k,p,leaf,max(1,min(leaves*(3 if l==2 else 2), (1700 if l==2 else 1040)//n)),l==2,dead)
        else:
            m = max(4, 14//n); z = np.linspace(0,1,m); _gr_stems(k,_gr_at(p,z),np.interp(z,u,radius)[None], '#b6894b' if dead else '#64843b',4)
            if not dead and leaves:
                count = max(2,70//n); t = r.uniform(.31,1.,count); Q = _gr_at(p,t)
                end = Q + _gr_dir(t * 92.) * ((1.3-t[:,None]) * H * .14)
                _gr_stems(k,np.stack([Q,end],1),r0*.27,'#635d27',3)
                _gr_cloud(k,end,H*.053,.76,'bamboo',t)
    return k.done(name,col)

# Nursery: one object per selectable variation, with a shared wind origin at the root.
_gr_trees = {'ginkgo':ginkgo, 'mapletree':mapletree, 'zelkova':zelkova, 'matsu':matsu, 'sugi':_gr_cedar,
             'fir':fir, 'greenfir':fir, 'sakura':cherry, 'weeper':weeper, 'willow':willow,
             'persimmon':persimmon, 'bonsai':bonsai, 'culm':culm}

# Get a cached standable collection of trees. Additional keywords go to the maker.
def treecol(kind, lod='forest', seeds=3, seed=0, **kw):
    key = ('trees', kind, lod, seeds, seed, repr(sorted(kw.items())))
    if key not in _gr_cols:
        col = collection('Nursery / ' + kind + ' ' + lod); f = _gr_trees[kind]
        for i in range(seeds):
            args_ = kw.copy(); j = seed + i
            if f is fir:
                args_.setdefault('h', 14. + 2 * (i % 4)); args_.setdefault('wide', 3.1 + .32 * (i % 2)); args_.setdefault('mat', snowed if kind == 'fir' else leafage)
            if f is matsu: args_.setdefault('lean', (.35,.19,.48,.24)[i % 4])
            if f is ginkgo: args_.setdefault('litter', lod == 'hero')
            if f is culm and seeds >= 4 and i == seeds - 1 and args_.get('n',1) == 1: args_.setdefault('dry', True)
            f(f'{kind} {lod}.{j}', col=col, seed=j, lod=lod, **args_)
        _gr_cols[key] = col
    return _gr_cols[key]

# The legacy collections are real bpy handles. Resolve them only when a scene uses one.
def _gr_nursery(col):
    if col is pines: return treecol('matsu', seeds=4, seed=3)
    if col is firs: return treecol('fir', seeds=4)
    if col is greenfirs: return treecol('greenfir', seeds=4, seed=9)
    if col is sakura: return treecol('sakura', h=8.2, wide=5.3)
    if col is stems: return treecol('culm', seeds=4, seed=20, h=15., leaf=.3, r0=.07)
    if col is clumps: return treecol('culm', seeds=4, h=13., n=6, leaves=150, leaf=.49, spread=1.1)
    return col

if '_gr_plant0' not in globals(): _gr_plant0, _gr_stand0 = plant, stand

# Keep the workshop Plant graph, but seed the choices and phases for seeded callers.
def plant(name, at, kind, rot, scale, lean=.12, shiver=.03, seed=None, **attrs):
    col = _gr_nursery(kind); o = _gr_plant0(name, at, col, rot, scale, lean, shiver, **attrs)
    if o and seed is not None:
        r = np.random.default_rng(seed + 832); n = len(at)
        o.data.attributes['pick'].data.foreach_set('value', r.integers(0,len(col.objects),n,dtype='i4'))
        o.data.attributes['phase'].data.foreach_set('value', r.random(n,dtype='f4'))
    return o

# Static plantings can use the original collection names as well.
def stand(name, at, col, yaw=None, size=None, kind=None, to=None, pace=None, tilt=None, tip=None, root=None, light_=None, seed=0):
    return _gr_stand0(name, at, _gr_nursery(col), yaw, size, kind, to, pace, tilt, tip, root, light_, seed)

# Choose from hex colours or linear RGB triples (including a single triple).
def _gr_choose(r, colours, n):
    if isinstance(colours, str) or (np.ndim(colours) == 1 and len(colours) == 3 and not isinstance(colours[0], str)): colours = [colours]
    return np.array([C_(c) for c in colours])[r.integers(0,len(colours),n)]

# Stand rooted specimens in gusts. Preserve the original variation in size and colour.
def grow(name, at, col, tip, root=None, size=(.75,1.25), vary=.22, lean=.06, shiver=.02, seed=0):
    at = np.asarray(at,float).reshape(-1,3); n = len(at); r = np.random.default_rng(seed)
    T = _gr_choose(r,tip,n) * r.uniform(1.-vary,1.+vary,(n,1)); R = T*.4 if root is None else _gr_choose(r,root,n)
    rot = np.column_stack([r.normal(0,.03,n),r.normal(0,.03,n),r.uniform(0.,math.tau,n)])
    return plant(name,at,col,rot,r.uniform(*size,n),lean,shiver,seed=seed,tip=T,root=R,light=np.ones(n))

# Sixty-two metre grove. Crowns and buttresses now follow the same centreline and seed.
def sugi(name, at, size=None, seed=0, crown=.42, tip='#3d5a34', root='#1c2b1c', each=70, spread=10., lod=None):
    at = np.asarray(at,float).reshape(-1,3); r = np.random.default_rng(seed); n = len(at)
    if not n: return
    lod = lod or ('forest' if n > 12 else 'hero'); col = treecol('sugi',lod,min(n,3),seed,crown=crown,each=each,spread=spread)
    size = r.uniform(.72,1.15,n) if size is None else np.broadcast_to(size, (n,)); tint = r.uniform(.75,1.3,(n,1))
    rot = np.column_stack([r.normal(0,.006,(n,2)),r.uniform(0.,math.tau,n)])
    return plant(name,at,col,rot,size,.003,.001,seed=seed,tip=_gr_choose(r,tip,n)*tint,root=_gr_choose(r,root,n)*tint)

# ---------------------------------------------------------------- the near beds
_gr_tones.update(pampas=('#fff5dc','#ad8450'), lily=('#ff3815','#a0050b'), iris=('#8873ef','#30116f'),
                 hosta=('#a1ba50','#224728'), hydrangea=('#b5ceff','#4a4daf'), ivy=('#82a443','#1a3d26'),
                 lotus=('#fa83ac','#fff7ed'), clover=('#a3c84c','#30582a'), horsetail=('#a1bc5a','#485827'),
                 weed=('#dea547','#843917'), rice=('#edc059','#6e7328'), reedleaf=('#8e9f49','#34431e'))

# Corrugated leaves or petals, cut around a curved midrib with a paler outer margin.
def _gr_lamina(k, p, side, width, key, d, c=(1.,1.,1.), cup=.21, flutes=6, ribs=13, wave=.03, edge=None):
    n, l = p.shape[:2]; t = np.linspace(0,1,l)[None,:,None]; u = np.linspace(-1.,1.,ribs)[None,None]
    side = np.broadcast_to(np.asarray(side).reshape(n,-1,3),p.shape); normal = _gr_unit(np.cross(np.gradient(p, axis=1),side))
    side = _gr_unit(np.cross(normal, np.gradient(p,axis=1))); w = np.broadcast_to(width,(n,l))[:,:,None] * .5
    pleat = np.sin((u + .24*u*t) * flutes * math.pi); margin = np.abs(u) ** 3
    h = cup * u ** 2 + wave * (np.sin(t * 29. + u * 4.) * margin + .35 * pleat) - .045 * np.exp(-u**2*34.)
    U = u * (1. + wave * .5 * np.cos(t*24. + u*2.3) * margin)
    V = p[:,:,None] + (side[:,:,None] * U[...,None] + normal[:,:,None] * h[...,None]) * w[...,None]
    uv = np.stack(np.broadcast_arrays(u,t,pleat),-1).reshape(1,-1,3)
    dye = np.broadcast_to(np.asarray(C_(c) if isinstance(c,str) else c).reshape(-1,1,1,3),V.shape)
    if edge is not None: dye = np.where(margin[...,None] > .49 + .16 * pleat[...,None], edge, dye)
    if np.ndim(d) == 2: d = np.repeat(d, ribs, 1)
    k.add(V.reshape(n,-1,3), grid(l,ribs), key, dye.reshape(n,-1,3), d, uv)

# Arched clumps, yellowing outer blades lower than the new upright blades in the heart.
def _gr_blades(k, h, wide, n, key, foot=.056, turns=5, dry=.16, fold=False):
    r = k.r; a = np.arange(n) * 2.39996 + r.normal(0.,.41,n); f = _gr_dir(a); t = np.linspace(0.,1.,turns)
    lean = np.sqrt(r.random((n,1,1))); rise = h * r.uniform(.63,1.21,(n,1,1)); u = t[None,:,None]
    v = f[:,None] * (lean * foot + rise * (.52*lean + .13) * u ** 1.7) + UP * (rise * (u - .77 * lean ** 2 * u ** 3.3) - .014)
    v += WIND * rise * u ** 2.4 * .14; side = _gr_unit(_gr_dir(a + math.pi/2)[:,None] + UP * u * r.normal(0.,.81,(n,1,1)))
    w = wide * r.uniform(.57,1.27,(n,1)) * np.interp(t,(0.,.29,.62,.87,1.),(.52,1.,.84,.43,.004))
    depth = np.clip(t * r.uniform(.57,1.1,(n,1)) + r.normal(0.,.09,(n,1)),0.,1.); old = (r.random(n) < dry) & (lean[:,0,0] > .58)
    for ix,mat in ((~old,key),(old,'reed')):
        if ix.any(): _gr_strip(k,v[ix],side[ix],w[ix],mat,d=depth[ix],fold=.29 if fold else .0)

# Grass tuft variants for mass planting. Keep every tuft below three hundred faces.
def _gr_grass(k, kind):
    h, w, n, key, dry = {'grass':(.285,.012,41,'grass',.21), 'straw':(.43,.008,33,'reed',.44),
        'sedge':(.46,.017,33,'reedleaf',.18), 'short':(.113,.012,43,'fern',.26)}[kind]
    _gr_blades(k,h,w,n,key,.079,10 if kind in ('sedge','straw') else 8,dry)

# Four staggered, wind-combed stalks ending in narrow silvery panicles with individual awns.
def _gr_pampas(k):
    r = k.r; _gr_blades(k,1.28,.019,72,'grass',.164,12,.41,True); n = r.integers(3,7)
    a = np.arange(n)*2.4 + r.random(); u = np.linspace(0.,1.,13)[None,:,None]; L = r.uniform(1.14,1.71,(n,1,1))
    f = _gr_dir(a); p = f[:,None]*(.04+.43*u**2) + UP*(L*u-.014) + WIND*u**2*.25
    _gr_stems(k,p,.0057,'#bda254',6,taper=.4)
    z = _gr_unit(p[:,-1] - p[:,-2]); tip = p[:,-1]; m = 25; j = np.repeat(np.arange(n),m)
    t = np.tile(np.linspace(0.,.84,m),n)[:,None]; q = _gr_dir(np.arange(n*m)*2.4); v = np.linspace(0.,1.,8)[None,:,None]
    b = tip[:,None] + L*.227*(z[:,None]*u + (WIND*.45 - UP*.16)*u**2); _gr_stems(k,b,.0028,'#e6cd88',4)
    spine = _gr_at(b[j],t[:,0]); out = z[j] + (WIND*.8 - UP*.35)*t; length = r.uniform(.124,.245,(len(j),1,1)) * (1.15 - t[:,None]*.7)
    path = spine[:,None] + length * (out[:,None]*v + q[:,None]*.51*v**.71 + (WIND*.31-UP*.41)*v**2)
    _gr_strip(k,path,np.cross(out,q), np.array((.0006,.003,.006,.008,.008,.006,.003,.0001)), 'pampas', d=r.uniform(.16,.92,len(j)))
    a = r.integers(1,7,(len(path),23)); i = np.repeat(np.arange(len(path)),23); p = path[i,a.ravel()]
    hair = _gr_unit(out[i] + q[i] * .43 + ball(len(p),r)*.32); tip = p + r.uniform(.024,.072,(len(p),1)) * hair
    x = _gr_unit(np.cross(hair,ball(len(p),r))) * .00137; k.add(np.stack([p-x,p+x,tip],1),[(0,1,2)],'pampas',d=r.uniform(.55,1.,len(p)))

# Bare scape of Lycoris radiata with recurved tepals and a wide brush of long stamens.
def _gr_lily(k):
    r = k.r; h = r.uniform(.42,.64); t = np.linspace(0,1,13); p = UP*(h*t[:,None]-.011) + _gr_dir(r.uniform(0,6.3))*t[:,None]**2*.059
    _gr_stems(k,p,.0048,'#65752c',9,taper=.67); n = r.integers(5,8); a = np.arange(n)*math.tau/n + r.uniform(-.2,.2,n)
    f = _gr_dir(a); z = _gr_unit(f*.85 + UP*r.uniform(.36,1.19,(n,1))); tip = p[-1] + z*r.uniform(.031,.057,(n,1))
    b = _gr_bows(r,np.tile(p[-1],(n,1)),tip,UP*r.uniform(.006,.013,(n,1)),7,.023)
    _gr_stems(k,b,.0022,'#bf3722',5,taper=.53); _gr_ovals(k,tip,(.004,.004,.008),'#ae2515',axis=z)
    x = _gr_dir(a+math.pi/2); y = np.cross(z,x); j = np.repeat(np.arange(n),6); g = np.arange(n*6)*math.tau/6 + r.uniform(-.16,.16,n*6)
    radial = x[j]*np.cos(g)[:,None] + y[j]*np.sin(g)[:,None]; side = np.cross(z[j],radial)
    t = np.linspace(0,1,17); u = t[None,:,None]; phi = u * r.uniform(2.9,3.98,(len(j),1,1)); w = r.uniform(.018,.024,(len(j),1,1))
    P = tip[j,None] + w*(z[j,None]*np.sin(phi) + radial[:,None]*(1-np.cos(phi)) + UP*.44*u)
    width = .0078*(.03+.97*np.sin(t*math.pi)**.63); _gr_lamina(k,P,side,width,'lily',np.broadcast_to(.18+t*.8,(len(j),len(t))),cup=.33,flutes=3,ribs=5,wave=.22)
    N = len(j); L = r.uniform(.063,.098,(N,1,1)); down = z[j]+radial*.31 + r.normal(0.,.081,(N,3))
    stam = tip[j,None] + L*(down[:,None]*u + UP*.51*u**2.9); _gr_stems(k,stam,.00063,'#f43518',4,taper=.52)
    _gr_ovals(k,stam[:,-1],(.00081,.00084,.00215),'#f8b941',rows=4,m=6,axis=side)
    split = _gr_dir(a)*.019 - UP*.014; _gr_stems(k,np.stack([p[-1] + split*0,p[-1]+split],1),.0019,'#a77034',4)

# Basal swords, three ruffled violet falls with golden guides, and three upright standards.
def _gr_iris(k):
    r = k.r; h = r.uniform(.57,.88); a = r.uniform(0.,math.pi); x = _gr_dir(a)
    n = 13; t = np.linspace(0.,1.,21); u = t[None,:,None]; sign = (np.arange(n)%2*2.-1.)[:,None]
    p = x*sign[:,None]*(.014+u**2*r.uniform(.04,.26,(n,1,1))) + UP*(h*u*r.uniform(.48,.96,(n,1,1))-.018)
    _gr_strip(k,p,_gr_dir(a+r.normal(0,.48,n)),.032*np.interp(t,(0,.18,.7,1),(.56,1,.89,.01)),'wild fern',fold=.38)
    b = bend_([(0.,0.,-.014),(.013,.0,h*.45),(-.015,.025,h*.76),(.037,.008,h)],14); _gr_stems(k,b,.006,'#618033',7,taper=.6)
    tip = b[-1]; _gr_ovals(k,tip-UP*.012,(.009,.009,.029),'#638d42')
    for j in range(2):
        f = _gr_dir(a + np.arange(3) * math.tau/3 + j*1.05); side = np.cross(UP,f)
        Q = tip + f[:,None]*(.11*u-.03*u**3 if not j else .047*u**1.78) + UP*(.046*np.sin(3.67*u)-.021*u if not j else .104*u-.025*u**3)
        w = (.103 if not j else .054)*np.interp(t,(0,.24,.64,.82,1),(.04,.32,.98,.94,.09)); d = np.broadcast_to(.18+t*.69,(3,len(t)))
        _gr_lamina(k,Q,side,w,'iris',d, c=(1.3,1.55,1.1) if j else (1.,1.,1.),cup=.28,ribs=17,wave=.21)
        if not j:
            _gr_strip(k,Q[:,:14]+UP*.002,side,w[:14]*.34,'petal','#ffcc28',fold=.18)
            lip = Q[:,:11] + UP*np.linspace(.0,.019,11)[:,None]
            _gr_strip(k,lip,side,w[:11]*.43,'petal','#c3b7ff',fold=.42)
    P = np.stack([b[8], b[8] - x*.045 + UP*.065,b[8]-x*.061+UP*.112]); _gr_stems(k,P,.0037,'#698431',6,taper=.88)
    _gr_ovals(k,P[-1]+UP*.018,(.013,.011,.034),'#7263b9',axis=(P[-1]-P[-2])[None])

# A lobed mouth over a pale throat with a short projecting style.
def _gr_bells(k,P,c):
    n,l = P.shape[:2]; m = 24; a = np.arange(m) * math.tau/m; x,y = _gr_axes(P); u = np.linspace(0,1,l)[None,:,None]
    d = _gr_unit(P[:,-1] - P[:,-2]); w = (.0012+.019*u**2.2)*(1.+.136*np.cos(6.*a)*u**4)
    V = P[:,:,None]+w[...,None]*(x[:,:,None]*np.cos(a)[:,None]+y[:,:,None]*np.sin(a)[:,None]); V[:,-1] += d[:,None]*np.cos(a*6)[:,None]*.004
    k.add(V.reshape(n,-1,3),_gr_rings(l,m),'petal',c); end = P[:,-1] + d*.003
    _gr_stems(k,np.stack([P[:,4],end],1),.0007,'#e7c79d',4,taper=.77)
    _gr_ovals(k,end,(.0013,.0013,.0021),'#ffcf5a',rows=4,m=5)

# Broad hosta leaves open in a low bowl around a single raceme of lilac bells.
def _gr_hosta(k):
    r = k.r; n = 21; t = np.linspace(0,1,29); u = t[None,:,None]; j = np.linspace(0,1,n)[:,None,None]; a = np.arange(n) * 2.4 + r.normal(0,.21,n)
    f = _gr_dir(a); side = np.cross(UP,f); L = r.uniform(.33,.59,(n,1,1))
    p = f[:,None]*(u**1.28*(1.14 - .81*j))*L + UP*(L*(1.32*u-(1.18-.67*j)*u**2.53)-.017)
    w = L[:,0]*np.interp(t,(0.,.21,.3,.41,.56,.77,.91,1.),(.023,.032,.34,.55,.51,.32,.11,.005))
    d = np.clip(r.uniform(.13,.43,(n,1)) + .33*t,0.,1.); _gr_lamina(k,p,side,w,'hosta',d,cup=.29,flutes=7,ribs=29,wave=.14,edge=(2.84,2.0,1.21))
    z = np.linspace(-.01,.73,21); P = _gr_dir(a[0])*(z[:,None]**2*.29) + UP*z[:,None]; _gr_stems(k,P,.006,'#71903e',6)
    s = P[12:]; f = f[:len(s)]; v = np.linspace(0,1,8)[None,:,None]; Q = s[:,None] + f[:,None]*.036*v + UP*(.034*v-.064*v**2)
    _gr_bells(k,Q,'#cfafe2')

# Serrate green leaves around blue mopheads made of four-sepal florets.
def _gr_hydrangea(k):
    r = k.r; n = 7; a = np.arange(n)*2.4; f = _gr_dir(a); L = r.uniform(.25,.51,(n,1)); L[0] = .056
    end = f*L + UP*(r.uniform(.71,1.1,(n,1))-L*.31); b = _gr_bows(r,f*.043-UP*.015,end,-f*.068,13,.025)
    _gr_stems(k,b,.012,'#59602d',7,taper=.38); j = np.repeat(np.arange(n),14); t = np.linspace(0,1,17); u = t[None,:,None]
    p = _gr_at(b[j],np.tile(np.linspace(.21,.94,14),n)); q = _gr_dir(a[j]+np.arange(len(j))*2.4)
    Q = p[:,None] + r.uniform(.15,.247,(len(p),1,1))*(q[:,None]*u+UP*(.89*u-.88*u**2.3))
    w = np.interp(t,(0,.14,.35,.67,1),(.003,.012,.113,.097,.002))*(1.-.137*(np.arange(len(t))%2))
    _gr_lamina(k,Q,np.cross(UP,q),w,'wild fern',r.uniform(.09,.49,len(p)),cup=.14,ribs=9,wave=.12)
    m = 102; j = np.repeat(np.arange(n),m); z = np.tile(np.linspace(-.29,.993,m),n); a = np.arange(len(j))*2.39996
    face = _gr_unit(_gr_dir(a)*np.sqrt(1-z*z)[:,None] + UP*z[:,None] + r.normal(0,.061,(len(j),3)) )
    x = _gr_unit(np.cross(face,ball(len(j),r))); y = np.cross(face,x); centres = end[j] + face*r.uniform(.111,.159,(len(j),1))
    _gr_stems(k,np.stack([end[j],centres],1),.0016,'#7b8548',3,taper=.63)
    _gr_ovals(k,centres+face*.004,(.0038,.0038,.0038),'#dbe8c6',rows=4,m=6)
    d = np.clip(r.uniform(.19,.73,n)[j]+r.normal(.03,.16,len(j)),0.,1.); t = np.linspace(0.,1.,6); u = t[None,:,None]
    for v in (x,y,-x,-y):
        P = centres[:,None] + (v[:,None]*u + face[:,None]*(.57*u-.34*u**2))*r.uniform(.017,.032,(len(j),1,1))
        _gr_lamina(k,P,np.cross(face,v),np.array([.001,.011,.02,.024,.019,.005]),'hydrangea',d,cup=.29,ribs=4,wave=.11)

# A bank fern with new spring fiddleheads among the mature fronds.
def _gr_fern(k):
    r = k.r; _gr_fronds(k,np.zeros((1,3)),r.uniform(.38,.73),13,26)
    for i in range(3):
        f = _gr_dir(i*2.4); h = r.uniform(.19,.38); a = np.linspace(0.,7.8,26); radius = np.linspace(.028,.005,len(a))
        top = UP*(h+np.sin(a)[:,None]*radius[:,None]) + f*(.059-np.cos(a)[:,None]*radius[:,None]); b = bend_([(0.,0.,-.014),f*.009+UP*h*.58,top[0]],9)
        _gr_stems(k,np.vstack([b,top[1:]]),.004,'#879841',6,taper=.49)

# Pads with a slit and scalloped rim at water level, a cupped pink flower and its seedpod.
def _gr_lotus(k):
    r = k.r; n = 3; m = 64; t = np.linspace(.004,1.,14); a = np.linspace(.055,math.tau-.055,m)
    for i in range(n):
        f = _gr_dir(i*2.39996); b = f*r.uniform(.194,.255); z = .007 if i else .16; p = np.stack([f*.03-UP*.36,b*.68-UP*.16,b+UP*z]); _gr_stems(k,p,.007,'#406835',7,taper=.81)
        u = a + i*2.4; R = r.uniform(.162,.23); X = R*t[:,None]*(1. + .036*np.sin(7*u) + .021*np.sin(u*11.))
        H = R*(t[:,None]**2*(.11+.084*np.sin(u*4.)+.033*np.sin(14*u)) + .024*t[:,None]*np.sin(u*23.))
        if not i: H += X*.25*np.cos(u)
        Q = b + UP*(z+H[...,None]) + _gr_dir(u)*X[...,None]; uv = np.stack(np.broadcast_arrays(np.sin(a*23.),t[:,None],0.),-1)
        k.add(Q.reshape(-1,3),grid(len(t),m),'reedleaf',d=(.38+t[:,None]*.34+.11*np.sin(a*23.))[None].reshape(1,-1),uv=uv.reshape(1,-1,3))
    P = bend_([(0.,0.,-.37),(-.061,.05,.01),(.011,-.014,.235),(.02,-.006,.365)],15); _gr_stems(k,P,.006,'#526637',9,taper=.76)
    p = P[-1]; t = np.linspace(0,1,13); v = t[None,:,None]; n = 29; f = _gr_dir(np.arange(n)*2.4); u = np.linspace(.03,.98,n)[:,None,None]
    Q = p + f[:,None]*(.11 * v**.88*(1.2-.58*u)) + UP*(.12*v-.106*v**1.66*(1.-u))
    w = np.sin(t*math.pi)**.8*.073+.001; _gr_lamina(k,Q,np.cross(UP,f),w,'lotus',np.broadcast_to(t**2,(n,len(t))),cup=.49,ribs=13,wave=.059)
    g = _gr_dir(np.arange(71)*2.4); b = p + g*.004; e = p + g*r.uniform(.022,.038,(71,1)) + UP*r.uniform(.038,.059,(71,1))
    _gr_stems(k,np.stack([b,e],1),.001,'#f4ba36',4,taper=.6); _gr_ovals(k,e,(.0016,.0015,.0032),'#ffc241',rows=4,m=5)
    P = p + UP*np.linspace(.01,.059,5)[:,None]; _gr_stems(k,P,np.linspace(.011,.021,5)[None],'#d8a72b',23)
    _gr_ovals(k,P[-1],(.021,.021,.004),'#f3c440',rows=5,m=23); xy = strew(r,16,.017)
    _gr_ovals(k, P[-1] + np.column_stack([xy,np.full(len(xy),.003)]),(.002,.002,.0015),'#998534',rows=3,m=7)

# Ivy starts at a stone lip and trails down the front (-y); the other vine has bell flowers.
def _gr_vine(k, flower):
    r = k.r; n = 7; u = np.linspace(0.,1.,38)[None,:,None]; L = r.uniform(.36,1.46,(n,1,1)); phase = r.uniform(0.,6.,(n,1,1))
    p = np.concatenate([r.normal(0,.12,(n,1,1)) + u*r.normal(0.,.14,(n,1,1)) + np.sin(u*11.+phase)*.047, .014 - .12*(1-np.exp(-u*9.)) + np.sin(u*16.+phase)*.022, .018-u**1.4*L],2)
    _gr_stems(k,p,.0036,'#645426',5); j = np.repeat(np.arange(n),17); t = np.tile(np.linspace(.033,.99,17),n); q = _gr_at(p[j],t)
    f = _gr_unit(np.column_stack([(np.arange(len(j))%2*2-1)*r.uniform(.4,1.2,len(j)),r.uniform(-.73,-.07,len(j)),r.uniform(-1.1,.28,len(j))]))
    side = _gr_unit(np.cross((0.,-1.,0.),f)); z = np.cross(f,side); ell = r.uniform(.058,.14,(len(j),1))*(1.17-.53*t[:,None]); end = q + f * ell * .25
    _gr_stems(k,np.stack([q,end],1),.00134,'#68813c',3,taper=.48)
    if not flower:
        a = np.array([-2.12,-1.94,-1.55,-1.05,-.58,-.26,0.,.29,.66,1.15,1.61,1.91,2.19]); w = np.array([.16,.48,.49,.83,.54,.72,1.,.71,.48,.82,.46,.47,.19]); i = np.arange(1,len(a))
        x = np.r_[0., np.cos(a)*w]; y = np.r_[0.,np.sin(a)*w]; h = -.18*x*x + .15*y*y
        V = end[:,None] + ell[:,None]*(f[:,None]*x[:,None] + side[:,None]*y[:,None] + z[:,None]*h[:,None])
        k.add(V,np.stack([i*0,i,i+1],1),'ivy',d=t*.56+r.uniform(.1,.42,len(t)),uv=np.stack([y,x,h],1)[None])
        for m in (4,7,10): _gr_stems(k,np.stack([end,V[:,m]],1),.00074,'#9aae68',3)
    else:
        u = np.linspace(0.,1.,8)[None,:,None]; P = end[:,None] + ell[:,None]*(f[:,None]*u - UP*.47*u**2)
        _gr_lamina(k,P,side,ell*np.array([.04,.45,.56,.54,.47,.31,.19,.01]),'ivy',t*.7,cup=.16,ribs=5)
        b = q[2::7]; buds = b[:,None]+np.array([0.,-.044,-.075])*u + UP*.037*np.sin(2.4*u)
        _gr_bells(k,buds,'#dab1ff')

# Narrow leaves around cylindrical cattails, or ripe rice tillers bowing under grains.
def _gr_reed(k, rice):
    r = k.r; h = .94 if rice else 1.57; n = 6 if rice else 4; a = _gr_dir(np.arange(n)*2.4)
    _gr_blades(k,h,.015 if rice else .023,29,'rice' if rice else 'reedleaf',.075,8,.12,True)
    t = np.linspace(.0,1.,14)[None,:,None]; p = a[:,None]*t**1.42*r.uniform(.039,.139,(n,1,1)) + UP*(h*t*r.uniform(.67,1.,(n,1,1))-.022) + WIND*h*t**2*.077
    _gr_stems(k,p,.003 if rice else .007,'#938441',4 if rice else 6,taper=.7)
    if rice:
        b = p[:,-1,None] + (a[:,None]*.125 + WIND*.065)*t + UP*(.134*t-.23*t**2.9)
        _gr_stems(k,b,.0023,'#b99235',3); j = np.repeat(np.arange(n),28); q = _gr_at(b[j],np.tile(np.linspace(.07,.97,28),n))
        side = ball(len(j),r); e = q + side*.023 - UP*.029; _gr_stems(k,np.stack([q,e],1),.00088,'#cba343',3,taper=.56)
        _gr_ovals(k,e,(.0037,.0037,.0081),'#dfae44',rows=3,m=4,axis=e-q)
    else:
        d = _gr_unit(p[:,-1]-p[:,-2]); end = p[:,-1]; w = r.uniform(.12,.236,(n,1)); p = end[:,None] + d[:,None]*w[:,None]*np.array([0.,.07,.24,.84,.96,1.])[:,None]
        _gr_stems(k,p,np.broadcast_to([.004,.016,.017,.016,.014,.004],p.shape[:2]),'#673719',10)
        _gr_stems(k,np.stack([p[:,-1],p[:,-1]+d*.07],1),.0031,'#b89562',5)

# Striped horsetail stems with tiers of dark teeth and splayed green branchlets.
def _gr_horsetail(k):
    r = k.r; n = 13; m = 12; a = _gr_dir(np.arange(n)*2.4); u = np.linspace(0,1,m)[None,:,None]
    p = a[:,None]*(.038+.084*u**2) + UP*(u*r.uniform(.216,.52,(n,1,1))-.013)
    _gr_stems(k,p,.0046,'#7b913e',7,taper=.52); q = p[:,1:-1].reshape(-1,3)
    _gr_stems(k,np.stack([q-UP*.002,q,q+UP*.003],1),np.broadcast_to([.004,.0053,.0042],(len(q),3)),'#403624',7)
    b = np.repeat(q,7,0); f = _gr_dir(np.arange(len(b))*(math.tau/7)); tip = b + (f*.76+UP)*r.uniform(.017,.052,(len(b),1))
    _gr_stems(k,np.stack([b,tip],1),.0011,'#759239',3,'horsetail',.82)
    _gr_ovals(k,p[::3,-1],(.006,.006,.014),'#997639',rows=6,m=8,ribs=4)

# Heart-shaped trifoliate clover, a pale chevron on each leaflet and a few pink heads.
def _gr_clover(k):
    r = k.r; n = 26; b = np.column_stack([strew(r,n,.141), np.full(n,-.006)]); end = b + _gr_dir(np.arange(n)*2.4)*.032 + UP*r.uniform(.035,.102,(n,1))
    _gr_stems(k,np.stack([b,end],1),.001,'#64832f',3,taper=.52)
    q = np.repeat(end,3,0); a = np.arange(len(q))*2.0944 + np.repeat(r.uniform(.0,6.,n),3); f = _gr_dir(a); s = np.cross(UP,f)
    L = r.uniform(.016,.03,(len(q),1,1)); t = np.linspace(0,1,9)[None,:,None]; P = q[:,None] + L*(f[:,None]*t+UP*.35*t**1.7)
    w = L[:,0]*np.array([.023,.31,.64,.87,.98,1.,.83,.64,.06]); _gr_lamina(k,P,s,w,'clover',r.uniform(.16,.74,len(P)),cup=.43,flutes=2,ribs=5)
    for sign in (-1,1):
        v = q+L[:,0]*(f*.64+UP*.126); z = q+L[:,0]*(f*.45+s*sign*.39+UP*.216)
        _gr_stems(k,np.stack([v,z],1),.00067,'#a8bf76',3,taper=.49)
    for c in end[::11]:
        v = c+UP*.035; _gr_stems(k,np.stack([c,v]),.0013,'#667023',4,taper=.63)
        f = ball(39,r); q = v+f*.009; _gr_ovals(k,q,(.0021,.0021,.006),'#efa4ab','petal',4,5,axis=f)

# Branched autumn dock, seed wands rising above curled rusted leaves.
def _gr_weed(k):
    r = k.r; n = 6; a = np.arange(n)*2.4; t = np.linspace(0,1,11); u = t[None,:,None]
    b = _gr_dir(a)[:,None]*(.047*u+.19*u**2) + UP*(r.uniform(.31,.67,(n,1,1))*u-.015)
    _gr_stems(k,b,.0032,'#9e5a29',4); q = b[:,2:10].reshape(-1,3); v = _gr_dir(np.arange(len(q))*2.4)
    P = q[:,None] + r.uniform(.07,.16,(len(q),1,1))*(v[:,None]*u + UP*(.9*u-1.04*u**2.8))
    _gr_strip(k,P,np.cross(UP,v),np.sin(math.pi*t)*.032+.0002,'weed',d=r.uniform(.1,.78,len(q)),fold=.27)
    f,_,_ = _gr_split(k,b,a,8,.061,1.47,1.96,.45,4); _gr_stems(k,f,.0018,'#ba7343',3)
    head = np.repeat(f[:,2:],5,axis=1).reshape(-1,3); d = ball(len(head),r); _gr_ovals(k,head+d*.005,(.0037,.0037,.008),'#a95528',rows=3,m=4,axis=d)

# The mat is made of many rounded pads and tiny red sporophyte stalks.
def _gr_moss(k):
    r = k.r; n = 29; p = np.column_stack([strew(r,n,.185), np.full(n,-.003)])
    _gr_velvet(k,p,r.uniform(.037,.09,n),np.tile(UP,(n,1)),62)
    b = p[:11]; e = b + r.normal(0,.009,b.shape) + UP*.069; _gr_stems(k,np.stack([b,e],1),.00072,'#9f5023',3,taper=.83)
    _gr_ovals(k,e,(.0017,.0017,.0046),'#d59442',rows=4,m=5,axis=_gr_unit(ball(len(e),r)+UP))

_gr_beds = {'pampas':_gr_pampas, 'lily':_gr_lily, 'hydrangea':_gr_hydrangea, 'iris':_gr_iris,
            'fern':_gr_fern, 'hosta':_gr_hosta, 'ivy':lambda k: _gr_vine(k,False), 'hanging':lambda k: _gr_vine(k,True),
            'moss':_gr_moss, 'reed':lambda k: _gr_reed(k,False), 'lotus':_gr_lotus, 'horsetail':_gr_horsetail,
            'clover':_gr_clover, 'rice':lambda k: _gr_reed(k,True), 'weed':_gr_weed}

# A nursery of clumps, rooted at the origin; pad origins mark water, trailing origins the lip.
def plants(kind, seeds=3, seed=0):
    key = ('plants',kind,seeds,seed)
    if key not in _gr_cols:
        col = collection('Understorey / ' + kind)
        for i in range(seeds):
            k = _Gr(seed+i); maker = _gr_beds.get(kind)
            if maker: maker(k)
            else: _gr_grass(k,kind)
            k.done(f'{kind}.{seed+i}',col)
        _gr_cols[key] = col
    return _gr_cols[key]

# Plant many rooted clumps. Rotation accepts terrain tilts, yaw alone, or random headings.
def _gr_plant(name, p, col, size, seed, lean=.1, yaw=None, tilt=None, tip=None, root=None):
    n = len(p); r = np.random.default_rng(seed); colours = {}
    if not n: return None
    for label,c in (('tip',tip),('root',root)):
        if c is not None: colours[label] = np.broadcast_to(C_(c) if isinstance(c,str) else c,(n,3))
    rot = np.zeros((n,3)) if tilt is None else np.array(tilt,float); rot[:,2] = r.uniform(0,math.tau,n) if yaw is None else yaw
    return plant(name,p,col,rot,np.broadcast_to(size,(n,)),lean,lean*.29,seed=seed,**colours)

# Plant from the first paddy corner on +x and +y, in straight rows with slight jitter.
def rice_rows(name, at, rows=6, long=12, gap=(.34,.29), land=None, seed=0, yaw=0., tip=None, root=None):
    r = np.random.default_rng(seed); i,j = np.indices((rows,long)); xy = np.column_stack([i.ravel(),j.ravel()])*gap
    xy += r.normal(0.,.013,xy.shape); P = np.asarray(at) + xy @ _gr_dir(np.array([yaw,yaw+math.pi/2]))
    if land is not None: P[:,2] = land.at(P[:,0],P[:,1])
    return _gr_plant(name,P,plants('rice'),r.uniform(.78,1.13,len(P)),seed,.092,tip=tip,root=root)

# ---------------------------------------------------------------- stone
_gr_stones = {'granite':'#736f68','slate':'#555963','river':'#77736d','basalt':'#443f40',
              'sandstone':'#9e7756','moss':'#666156','snow':'#66676d'}

# Broken beds, mineral thread, frost pockets and a dark wet line below the lichen.
def _gr_stonemat(t, kind):
    p = node(t, 'ShaderNodeTexCoord', 'Object', True); x,y,z = p.split(); c = attr(t,'g_col',out='Vector')
    fault, wet, moss = attr(t,'g_uv',out='Vector').split(); up = node(t,'ShaderNodeNewGeometry','Normal',True).split()[2]
    cloud = noise(t,p,1.37,6,.67); chips = noise(t,p,11.,4,.66); mica = noise(t,p,124.,3,.61)
    angle = z*2.3 + x*.67 - y*.26 + cloud*.46; bed = noise(t,vec(t,x*.75,y*.61,angle*3.5),1.,4,.64)
    vein = (1.-smooth(t,.0,.036,(bed-.53).abs())) * smooth(t,.3,.69,cloud)
    grain = smooth(t,.21,.81,mica); pit = 1.-smooth(t,.09,.37,cellular(t,p,43.))
    joint = 1.-smooth(t,.007,.058,cellular(t,p+(vec(t,cloud,chips,cloud)-.5)*.127,3.7,'DISTANCE_TO_EDGE'))
    joint = joint * (1.-smooth(t,.34,.58,bed)) * (.27 if kind=='river' else .86); band = .36 if kind in ('slate','sandstone') else .16
    c = c * (.33+1.18*cloud) * (.7+.54*grain) * (1.-band+bed*band*2.) * (.82+.31*rnd(t))
    c = mix(t,vein*.49,c,vec(t,.48,.46,.37)*(.38+chips)); c = c*(1.-joint*.69)*(1.-fault*.82)*(1.-pit*.31)
    c = lichen(t,p*1.82,c,(1.-wet)*(.22 if kind=='river' else .83))
    grow = smooth(t,.34,.72,moss + (chips-.5)*.87 + (mica-.5)*.61) * (1.-wet)
    tuft = mix(t,grain,(.02,.029,.004),(.175,.224,.039)) * (.56+.98*chips)
    c = mix(t,grow,c,tuft); wet = (wet + climate(t,'wet')*.68 + (chips-.5)*.24).sat()*(1.-grow)
    rough = .88 - wet*.65 + (mica-.5)*.17; c = c * (1.-.57*wet)
    snow = smooth(t,.24,.62,up+(chips-.5)*.52) * (1. if kind=='snow' else climate(t,'snow'))
    h = chips*.013 + bed*.009 + mica*.0026 - pit*.0028 - joint*.0036 + grow*(.018 + mica*.011)
    return pbr(t,mix(t,snow,c,(.8,.85,.97)),rough*(1.-snow)+.64*snow,h+snow*cloud*.059,coat=wet*.19)

# A cube subdivided on all six sides with common edge vertices and outward faces.
def _gr_cube(n):
    key = ('cube',n)
    if key not in _gr_cols:
        q = np.arange(-n,n+1,2); a,b = np.meshgrid(q,q,indexing='ij'); V = []
        for i in range(3):
            for e in (-1,1): V.append(np.roll(np.stack([a,b*e,np.full_like(a,n*e)],-1),i,-1))
        v, index = np.unique(np.array(V).reshape(-1,3),axis=0,return_inverse=True)
        f = grid(n+1,n+1)[None]+(np.arange(6)*(n+1)**2)[:,None,None]
        _gr_cols[key] = _gr_unit(v),index.reshape(-1)[f.reshape(-1,4)]
    return _gr_cols[key]

# Intersect half-spaces, wear the edges, then cut offset faults into a continuous skin.
def _gr_block(k, size, kind, n):
    r = k.r; seed = k.seed; round_ = kind == 'river'; slate = kind == 'slate'; v,q = _gr_cube(n)
    scale = np.asarray(size,float); dims = scale if scale.ndim else scale * np.array([1.,r.uniform(.64,.95),r.uniform(.58,.91) * (.51 if round_ or slate else 1.)])
    # Support function of a slightly rounded polytope, sampled in every direction.
    normal = _gr_unit(np.r_[np.eye(3),-np.eye(3)] + r.normal(0.,.18,(6,3)))
    planes = np.r_[normal, ball(13,r)]; D = r.uniform(.88,1.25,len(planes)); D[6:] += .089
    power = 3.85 if round_ else 34. if slate else 24.
    support = np.zeros(len(v))
    for a,d in zip(planes,D): support += np.maximum(0.,np.sum(v*a,1)/d)**power
    Q = v * support[:,None]**(-1./power); X,Y,Z = Q.T
    field = fbm3(X*1.64,Y*1.64,Z*1.64,4,seed+31); lam = Z+.34*X-.13*Y+.12*field
    bed = fbm3(X*2.8,Y*2.8,lam*(14. if slate else 6.),4,seed+53)
    fine = fbm3(X*14.,Y*14.,Z*12.,3,seed+71); fault = np.zeros(len(v)); slip = fault.copy()
    for j in range(2 if round_ else 4):
        axis = _gr_unit(np.array([.86,.5,-.13])+r.normal(0.,.35,3)) if j%2==0 else _gr_unit(np.array([.32,-.13,.91])+r.normal(0.,.114,3))
        d = np.sum(Q*axis,1) - r.uniform(-.82,.83) + field*.082 + .019*bed + fine*.018
        length = ss(-.36,.19,r.choice((-1,1))*Y + field*.56 + r.uniform(-.32,.68))
        width = max(.018,1.7/n); fault = np.maximum(fault,ss(width*1.7,.0,np.abs(d))*length)
        slip += ss(-width,width,d) * length * r.uniform(-.066,.066)
    amount = .192 if round_ else 1.; pit = .074 * field + (.059 if slate else .037) * bed + .021 * fine + slip - .083 * fault ** 1.6
    Q = Q * (1. + amount * pit[:,None]); up = v[:,2]
    mask = ss(.27,.83,up + field*.47 + bed*.27 + fine*.3 + (.29 if kind=='moss' else 0.))
    mask *= ss(-.35,.27,field + .4*bed + .24*fine + (.36 if kind=='moss' else -.12))
    if round_: mask *= .25; fault *= .29
    Q[:,2] += mask*(.039+fine*.049) + (.082*ss(.12,.7,up) if kind=='snow' else 0.)
    low = Q.min(0); P = ((Q-low)/np.ptp(Q,axis=0)-(.5,.5,.229)) * dims
    wet = ss(.22,-.035,P[:,2]/dims[2]+.06*bed+.035*fine); c = np.array(C_(_gr_stones[kind])) * r.uniform(.76,1.13)
    dye = (c * np.array([1.+.19*field,1.+.14*bed,1.-.16*field]).T) * (.86 + .34*bed + .25*fine)[:,None]
    k.add(P,q,'stone '+kind,dye[None],uv=np.stack([fault,wet,mask],1)[None])
    if n > 36 and kind not in ('snow','river'):
        ix = np.flatnonzero((mask>.58)&(up>.47)&(fault<.35)); take = r.choice(ix,min(len(ix),n*4),replace=False)
        if len(take): _gr_velvet(k,P[take],r.uniform(.006,.024,len(take))*np.min(dims),v[take],41,'wild moss')

# One rock at the waterline. Size is long axis, or full (width,depth,height) including buried foot.
def boulder(name, size=2.4, kind='granite', seed=0, col=None, lod='hero'):
    k = _Gr(seed,lod); _gr_block(k,size,kind,(7,23,112)[k.lod]); return k.done(name,col)

# A few stones sharing one geological family, sized to a metre along their long axis.
def _gr_stonecol(kind, n, seed=0, variants=6):
    key = ('stones',kind,n,seed,variants)
    if key not in _gr_cols:
        col = collection('Weathered '+kind)
        for i in range(variants):
            k = _Gr(i+seed); _gr_block(k,1.,kind,n); k.done(f'{kind}.{i}',col)
        _gr_cols[key] = col
    return _gr_cols[key]

# Evaluate the chosen land patch or use explicit xyz positions as supplied.
def _gr_places(land, box, density, seed, ok=None):
    if not isinstance(land,Land):
        P = np.asarray(land,dtype=float).reshape(-1,3); return P if ok is None else P[np.asarray(ok(*P[:,:2].T),bool)]
    x0,x1,y0,y1 = box or (land.x0,land.x1,land.y0,land.y1); r = np.random.default_rng(seed)
    n = round((x1-x0)*(y1-y0)*density); x,y = r.uniform(x0,x1,n),r.uniform(y0,y1,n)
    if ok is not None:
        keep = r.random(n) < ok(x,y); x,y = x[keep],y[keep]
    return land.points(x,y)

# Orient local up along the terrain normal after turning about world z.
def _gr_tilt(land, p, yaw):
    if not isinstance(land,Land): return np.zeros_like(p)
    x,y,_ = p.T; a = land.step*.46; dx = (land.at(x+a,y)-land.at(x-a,y))/(2*a); dy = (land.at(x,y+a)-land.at(x,y-a))/(2*a)
    c,s = np.cos(yaw),np.sin(yaw); i = c*dx + s*dy; j = -s*dx+c*dy
    return np.column_stack([np.arctan2(j,np.sqrt(1.+i*i)), -np.arctan(i), yaw*0.])

# Rock fragments sorted by size, density in pieces per square metre, or one per point.
def scree(name, land, kind='slate', seed=0, box=None, density=11., size=(.037,.36), ok=None):
    r = np.random.default_rng(seed); P = _gr_places(land,box,density,seed,ok); n = len(P); x,y,_ = P.T
    coarse = np.clip(.75+fbm2(x*.64,y*.64,3,seed+71),.18,1.); scale = size[0] + (size[1]-size[0])*r.random(n)**2.3*coarse
    yaw = r.uniform(0,math.tau,n); tilt = _gr_tilt(land,P,yaw); tilt[:,:2] += r.normal(0,.12,(n,2))
    return stand(name,P,_gr_stonecol(kind,11 if size[1]>.29 else 6,seed),yaw,scale,tilt=tilt,seed=seed)

# A bar of water-rounded cobbles in three grades with dark wet shingle in the gaps.
def riverbed(name, land, seed=0, box=None, density=1., ok=None):
    if not isinstance(land,Land): return [scree(name,land,'river',seed,size=(.061,.61),ok=ok)]
    k = _Gr(seed); box = box or (land.x0,land.x1,land.y0,land.y1)
    L = Land(box,max(.093,np.sqrt((box[1]-box[0])*(box[3]-box[2])/350000)),land.at)
    X,Y = L.X,L.Y; faces = grid(*X.shape)[:,::-1]
    if ok is not None: faces = faces[np.all(np.broadcast_to(np.asarray(ok(X,Y))>0.,X.shape).ravel()[faces],axis=1)]
    if not len(faces): return []
    u = fbm2(X,Y,3,seed); L.Z += .02 + .027 * u
    k.add(np.stack([X,Y,L.Z],-1).reshape(-1,3),faces,'ground shore',uv=np.stack([u+.31,.84+u*.18,0.*u],-1).reshape(1,-1,3))
    soil = k.done(name+' silt')
    return [soil] + [scree(f'{name}.{i}',L,'river',seed+i,box,density*d,size,ok) for i,(d,size) in enumerate(((104.,(.04,.16)),(16.,(.137,.38)),(1.21,(.38,.94))))]

# Weathered ridge along +x, broken into dipping blocks and steps at its foot.
def outcrop(name, at, size=6., kind='granite', seed=0, land=None, yaw=0., lod='hero'):
    r = np.random.default_rng(seed); f = _gr_dir(yaw); side = np.cross(UP,f); objects = []
    for i, x in enumerate((-.14,.19,-.372,.391,.04)):
        c = np.asarray(at,float) + (x*f+side*r.uniform(-.103,.103))*size
        if land is not None: c[2] = land.at(*c[:2])
        dims = size * np.array([r.uniform(.27,.48),r.uniform(.36,.51),(.63,.42,.28,.16,.32)[i]])
        o = boulder(f'{name}.{i}',dims,kind,seed+i,lod=lod if i<3 else 'forest'); o.location = c; o.rotation_euler=(r.uniform(-.13,.04),.23+r.normal(0,.076),yaw+r.normal(0,.14)); objects.append(o)
    return objects

# ---------------------------------------------------------------- windfall and ground
# Small mushrooms have an ivory underside, gills, mottled rounded caps and a torn veil.
def _gr_caps(k):
    r = k.r; n = r.integers(3,7); b = np.column_stack([strew(r,n,.093),np.full(n,-.008)])
    h = r.uniform(.038,.136,(n,1)); size = h*r.uniform(.31,.71,(n,1)); p = b + UP*h + b*.23
    stalk = np.stack([b,b+UP*h*.25,b*1.22+UP*h*.69,p],1); _gr_stems(k,stalk,size*(.24,.17,.14,.19),'#c9b494',9)
    m = 36; a = np.arange(m)*math.tau/m; u = np.linspace(0.,1.,12); f = _gr_dir(a)
    w = size*(1. + .046*np.sin(6*a+r.uniform(0.,6.,(n,1)))); t = u[:,None]; h_ = .024+.65*(1.-t**2.)**.65 + .064*np.sin(4*a)*t
    Q = p[:,None,None] + w[:,None,:,None]*(f[None]*t[...,None]+UP*h_[...,None]); Q[:,0] += f*.00009
    tint = np.array(C_(('#a44822','#d48630','#8a502e')[k.seed%3])) * r.uniform(.6,1.36,(n,1))
    k.add(Q.reshape(n,-1,3),_gr_rings(len(t),m)[:,::-1],'solid',tint)
    fringe = p[:,None] + w[...,None]*(f*.61 - UP*(.088+.094*(np.arange(m)%2))[:,None]); stem = p[:,None]+size[:,None]*(f*.134 - UP*.056)
    k.add(np.stack([Q[:,-1],fringe,stem],1).reshape(n,-1,3),_gr_rings(3,m)[:,::-1],'solid','#ddc59e')
    j = np.repeat(np.arange(n),22); flecks = Q[j,r.integers(1,10,len(j)),r.integers(0,m,len(j))]
    _gr_ovals(k,flecks,r.uniform(.0006,.0019,(len(j),1))*(1.,1.,.69),'#e8b879',rows=3,m=5)

# A broken stick, little branch forks and scraps of shed bark flat on the soil.
def _gr_stick(k):
    r = k.r; p = bend_([(-.226,.03,.002),(-.13,-.033,.009),(.0,.0,.012),(.16,.017,.007),(.282,.04,.003)],15)
    _gr_rind(k,p,np.linspace(.014,.006,15),8,'#69492d')
    for j in (3,8,11):
        q = p[j]; s = np.array([.13,r.choice((-1.,1.))*.118,.004]); b = np.stack([q,q+s*.22+UP*.019,q+s*.7,q+s]); _gr_stems(k,b,.0047,'#715032',5)
    _gr_ovals(k,p[[0,-1]],(.004,.009,.009),'#b99767',rows=4,m=6)

# Groups of curled, bleached leaves, single fans, or a tangle of old needles.
def _gr_litter(k, kind):
    r = k.r; fan = kind == 'fans'; maple_ = kind == 'stars'; needles_ = kind == 'needles'; n = 34 if needles_ else 7 if fan or maple_ else 12
    p = np.column_stack([strew(r,n,.18,.112),r.uniform(.001,.008,n)]); a = r.uniform(-1.7,1.7,n)
    f = _gr_dir(a); L = r.uniform(.071,.14,n); side = np.cross(UP,f)
    if fan or maple_:
        _gr_autumn(k,p,f+UP*r.uniform(.061,.18,(n,1)),UP,L,'ginkgo' if fan else 'maple',r.uniform(.31,1.,n),r.uniform(.61,1.,(n,1))*(1.,.87,.63)); return
    t = np.linspace(0.,1.,6); u = t[None,:,None]; c = np.array([C_(x) for x in ('#5b3321','#905322','#a34512','#c3853a','#65391f','#ce9629','#4d3e21')])[r.integers(0,7,n)]
    Q = p[:,None] + L[:,None,None]*(f[:,None]*u + UP*(np.sin(math.pi*u)*.053 + u**5*r.uniform(.0,.15,(n,1,1))))
    W = L[:,None] * (np.array([.01,.44,.61,.54,.36,.006]) if not needles_ else .017)
    _gr_strip(k,Q,side,W,'blade',c,fold=.32 if not needles_ else 0.)

# A fallen cone lies on its scales, not upright on its point.
def _gr_cone(k):
    L = k.r.uniform(.077,.146); _gr_cones(k,[(-L*.47,0.,L*.278)],np.array([[1.,.0,.0]]),L,49)

_gr_beds.update(mushrooms=_gr_caps, stick=_gr_stick, cone=_gr_cone, leaves=lambda k:_gr_litter(k,'leaves'),
                needles=lambda k:_gr_litter(k,'needles'), fans=lambda k:_gr_litter(k,'fans'), stars=lambda k:_gr_litter(k,'stars'))
_gr_ground = {'meadow':('#444318','#8b7c32'),'forest':('#2c1e16','#634728'),'moss':('#243217','#636c2b'),
              'shore':('#403934','#867459'),'snow':('#b5c5dc','#fafaff'),'road':('#443427','#938168')}

# Damp humus, dark wheel grooves, flecks of grit and low soft mounds of snow.
def _gr_floor(t, kind):
    p = node(t,'ShaderNodeTexCoord','Object',True); u,v,w = attr(t,'g_uv',out='Vector').split()
    earth,light_ = map(C_,_gr_ground[kind]); cloud = noise(t,p,2.3,5,.69); f = noise(t,p,23.,4,.67); g = noise(t,p,176.,3,.62)
    grit = cellular(t,p,57.); edge = smooth(t,.21,.48,grit); cell = cellular(t,p,57.,out='Color').split()[0]
    d = smooth(t,.31,.68,cloud*.56+f*.24+u*.2); c = mix(t,d,earth,light_); wet = (v*.86 + climate(t,'wet')*.51 + .27*w + (cloud-.5)*.31).sat()
    if kind=='snow': return pbr(t,c*(.9+.18*g),.67,g*.0013 + f*.009 + cloud*.028,sheen=.15)
    c = mix(t,(1.-edge)*(.36 if kind in ('road','shore') else .17),c,mix(t,cell,(.023,.012,.008),(.32,.28,.21)))
    c = c*(.62+g*.77)*(1.-wet*.49)*(1.-.27*w)
    return pbr(t,c,.91-.64*wet,g*.0026 + f*.015 + cloud*.038 - edge*.006,spec=.33,coat=wet*.12)

# Wheel lines follow an optional centre x(y); return rut depression and open wheelway.
def _gr_ruts(x, y, path, seed):
    line = path(y) if callable(path) else float(path or 0.)
    v = np.abs(x-line-.037*np.sin(y*1.52) - .051*perlin2(y*.68,0.,seed)); rut = abs(v-.747-.021*np.sin(y*4.))
    return ss(.153,.024,rut),ss(1.55,1.06,v)

# Shallow depressions with a horizontal water surface clipped by the raised soil rim.
def _gr_pools(k, L, base, kind, seed, path, ok):
    x0,x1,y0,y1 = L.x0,L.x1,L.y0,L.y1; r = k.r; wet = np.zeros_like(L.Z); count = int((x1-x0)*(y1-y0)*(.12 if kind=='shore' else .044)) + 1
    a = np.linspace(0.,math.tau,43,endpoint=False); V = []
    for i in range(min(count,120)):
        x = r.uniform(x0,x1); y = r.uniform(y0,y1); road = kind == 'road'
        if road: x = (path(y) if callable(path) else float(path or 0.)) + r.choice((-1.,1.))*.735
        rx,ry = (r.uniform(.074,.139),r.uniform(.18,.66)) if road else (r.uniform(.14,.44),r.uniform(.12,.51))
        if x-rx*1.7<x0 or x+rx*1.7>x1 or y-ry*1.7<y0 or y+ry*1.7>y1: continue
        if ok is not None and not np.all(ok(x+rx*1.65*np.cos(a), y+ry*1.65*np.sin(a))): continue
        sy,sx = [slice(max(0,int((c-b-2*w)/L.step)),int((c-b+2*w)/L.step)+2) for c,b,w in ((y,y0,ry),(x,x0,rx))]
        X,Y = L.X[sy,sx],L.Y[sy,sx]; d = np.hypot((X-x)/rx,(Y-y)/ry) + fbm2(X*6.,Y*6.,3,seed+5)*.31
        z = L.Z[sy,sx]; inner = d<1.27
        if not np.any(inner): continue
        level = min(float(L.at(x,y))+.006,float(z[inner].max())-.003)
        if base[sy,sx][inner].max() > level-.012 or np.any(wet[sy,sx]>.4): continue
        edge = ss(1.82,1.42,d); z += edge*(level-.011+.044*ss(.69,1.19,d)-z)
        wet[sy,sx] = np.maximum(wet[sy,sx],ss(1.68,.88,d)); V.append(np.stack([x+rx*1.22*np.cos(a),y+ry*1.22*np.sin(a),level+0.*a],1))
    if V:
        layer = _gr_mats.get('pool')
        if layer is None: layer = _gr_mats['pool'] = water('Puddle / leaf tea','#261e13',.026,.11,rough=.085)
        p = np.asarray(V); i = np.arange(len(a)); k.add(np.concatenate([p,p.mean(1)[:,None]],1),np.stack([i,(i+1)%len(a),i*0+len(a)],1),layer)
    return wet

# A separate near skin over Land. Its own sampler includes the depth of both wheel grooves.
def _gr_cover(name, land, kind, box, step, seed, path, ok):
    k = _Gr(seed); x0,x1,y0,y1 = box; step = max(step,np.sqrt((x1-x0)*(y1-y0)/820000.))
    L = Land(box,step,land.at); X,Y = L.X,L.Y; base = L.Z.copy(); patch = fbm2(X*.94,Y*.94,4,seed); fine = fbm2(X*6.,Y*6.,3,seed+6)
    rut,road = _gr_ruts(X,Y,path,seed) if kind=='road' else (0.*X,0.*X)
    depth = {'meadow':.036,'forest':.051,'moss':.085,'shore':.048,'snow':.148,'road':.074}[kind]
    seam = ss(0.,.235,np.minimum.reduce((X-x0,x1-X,Y-y0,y1-Y))); h = depth*(1.+patch*.48 + fine*.29) - .054*rut
    L.Z += .0004+seam*np.maximum(.018,h)
    wet = _gr_pools(k,L,base,kind,seed,path,ok) if kind in ('forest','road','shore','meadow') else 0.*X
    if kind=='shore': wet = np.maximum(wet,.38+patch*.26)
    L.wet = wet; f = grid(*X.shape)[:,::-1]; P = np.stack([X,Y,L.Z],-1).reshape(-1,3)
    if ok is not None: f = f[np.all(np.broadcast_to(np.asarray(ok(X,Y))>0.,X.shape).ravel()[f],axis=1)]
    k.add(P,f,'ground '+kind,uv=np.stack([patch+.45,wet,rut],-1).reshape(1,-1,3))
    return L,k.done(name+' soil') if k.faces else None

# Densities per square metre at the near lens, before the patch and rut masks.
_gr_covermix = {
    'meadow': {'grass':24,'short':12,'sedge':3.3,'straw':3.1,'clover':1.3,'weed':.37,'leaves':1.4,'stick':.21,'pebbles':3.,'mushrooms':.051},
    'forest': {'short':9.,'grass':4.8,'straw':1.3,'fern':.84,'moss':2.7,'leaves':10,'needles':6,'stick':1.05,'cone':.86,'mushrooms':.32,'pebbles':8},
    'moss': {'short':7.,'grass':1.6,'moss':11.8,'fern':.57,'hosta':.13,'clover':.49,'leaves':2.3,'cone':.24,'stick':.39,'pebbles':4.,'mushrooms':.21},
    'shore': {'sedge':6.4,'short':4.,'straw':2.6,'reed':.41,'horsetail':.79,'stick':.48,'leaves':2.3,'pebbles':46.,'cobbles':3.3},
    'snow': {'straw':1.87,'short':1.9,'stick':.56,'needles':2.7,'cone':.37,'pebbles':2.3,'cobbles':.46},
    'road': {'grass':13.,'straw':4.,'sedge':2.1,'short':19.,'weed':.43,'clover':.64,'stick':.37,'leaves':3.9,'pebbles':127.,'cone':.22}}

# Dress an area or explicit xyz anchors. Obstacles are (x,y,radius); litter piles up at their edges.
def carpet(name, land, kind='meadow', seed=0, box=None, density=1., ok=None, obstacles=(), litter=None, path=None, cover=True, step=.058, tip=None, root=None):
    kind = {'forest floor':'forest','river shore':'shore','moss garden':'moss','gravel road':'road'}.get(kind,kind)
    field = isinstance(land,Land); mix_ = _gr_covermix[kind].copy(); out = {}; r = np.random.default_rng(seed)
    if litter: mix_[litter] = mix_.get(litter,0.) + 5.2
    if field and box is None: box = (land.x0,land.x1,land.y0,land.y1)
    if field and cover: land,out['soil'] = _gr_cover(name,land,kind,box,step,seed,path,ok)
    out['land'] = land; mass = sum(mix_.values()); points = None if field else _gr_places(land,box,density,seed,ok)
    choice = None if field else r.uniform(0.,mass,len(points)); split = 0.
    for i,(key,d) in enumerate(mix_.items()):
        s = seed+17*i+27; debris = key in ('leaves','fans','stars','needles','cone','stick'); stone = key in ('pebbles','cobbles')
        P = _gr_places(land,box,d*density,s,ok) if field else points[(choice>=split)&(choice<split+d)]; split += d
        if not len(P): continue
        x,y,_ = P.T; n = len(P); pockets = fbm2(x*.68,y*.68,3,seed + (7 if debris else 2)); patch = perlin2(x*1.47,y*1.47,s)
        chance = .83 + .52*pockets + .42*patch; high = .95 + .39*pockets + .32*patch
        if key in ('straw','sedge','reed','weed','fern','hosta','clover','horsetail','mushrooms'): chance = ss(-.34,.21,pockets*.67+patch)
        if debris: chance = .54 + .94*pockets + .51*patch
        if kind=='road':
            rut,road = _gr_ruts(x,y,path,seed); chance *= (1.-road*.87) if debris else (.47+.52*road-.79*rut) if stone else 1.-road
        if field and cover: chance *= 1.-ss(.55,.92,land.sample(land.wet,x,y))
        for ox,oy,rad in obstacles:
            u,v = x-ox,y-oy; dist = np.hypot(u,v)-rad; lee = np.maximum(0.,(u*WIND[0]+v*WIND[1])/(rad+.01))
            if debris: chance += ss(.54,.0,abs(dist)) * 1.63 + ss(.56,.0,abs(u*WIND[1]-v*WIND[0]))*ss(2.4,.2,dist)*lee
            chance *= ss(-.052,.086,dist)
        if field:
            ix = r.random(n) < chance; P = P[ix]; high = high[ix]; n = len(P)
        if not n: continue
        label = name+' / '+key; yaw = r.uniform(0.,math.tau,n); tilt = _gr_tilt(land,P,yaw)
        if stone:
            scale = (.15+.38*r.random(n)**1.8) if key=='cobbles' else (.013 + (.056 if kind=='road' else .136)*r.random(n)**2.4)
            P[:,2] -= scale * (.126 if kind=='snow' else .047)
            out[key] = stand(label,P,_gr_stonecol('river' if kind=='shore' else 'granite',9 if key=='cobbles' else 4),yaw,scale,tilt=tilt,seed=s); continue
        size = np.clip(high,.44,1.37) * r.uniform(.64,1.22,n)
        if kind=='snow' and not debris: size *= .46; P[:,2] -= .018
        if key in ('sedge','grass','straw','weed'): tilt *= .35
        if kind=='shore' and key=='reed': size *= .82
        if key in ('fern','hosta','mushrooms'): size *= .78
        if key in ('leaves','fans','stars','needles'): P[:,2] += .003
        if debris: size = r.uniform(.64,1.24,n)
        bend_ = .0 if debris or key in ('moss','mushrooms') else .177 if key in ('grass','straw','sedge','weed','reed') else .069
        dye = (tip,root) if key in ('grass','short','sedge') else (None,None)
        out[key] = _gr_plant(label,P,plants(key),size,s,bend_,yaw,tilt,*dye)
    return out
